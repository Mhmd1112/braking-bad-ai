"""12 offline tests for Phase A2 EXPERT-mode CLI & orchestrator integration."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from engineering.chatbot.cli import main as cli_main
from engineering.chatbot.expert.engine import ExpertInputs, LoadMixEntry
from engineering.chatbot.gemini_provider import GeminiProvider
from engineering.chatbot.knowledge import KnowledgeBase
from engineering.chatbot.orchestrator import ChatbotOrchestrator

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DUMMY_KEY = "expert-cli-dummy-token"
DUMMY_MODEL = "gemini-test-model"


def _sample_json_dict() -> dict:
    return {
        "rated_payload_kg": 630.0,
        "empty_car_mass_kg": 900.0,
        "balance_factor": 0.45,
        "rated_speed_m_s": 0.80,
        "accel_time_s": 2.5,
        "cruise_distance_m": 8.0,
        "shaft_efficiency": 0.85,
        "regen_efficiency": 0.90,
        "gravity_m_s2": 9.81,
        "load_mix": [
            {"load_fraction": lf, "direction": d, "weight": 0.1}
            for lf in (0.00, 0.25, 0.45, 0.75, 1.00)
            for d in ("up", "down")
        ],
        "trips_per_day": 500.0,
        "days_per_year": 365.0,
        "storage_charge_efficiency": 0.912,
        "storage_discharge_efficiency": 0.912,
        "electricity_price_per_kwh": 2.0,
        "currency": "EGP",
        "system_cost": 15000.0,
    }


class _FakeHTTPResponse:
    def __init__(self, text: str) -> None:
        self._data = json.dumps(
            {"candidates": [{"content": {"parts": [{"text": text}]}}]}
        ).encode("utf-8")

    def read(self) -> bytes:
        return self._data

    def __enter__(self) -> "_FakeHTTPResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


class ExpertCLIIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.kb = KnowledgeBase(PROJECT_ROOT)

    def test_01_default_mode_is_prototype_and_unchanged(self) -> None:
        lines: list[str] = []
        rc = cli_main(
            ["--project-root", str(PROJECT_ROOT), "-q", "What is the car speed in the case study?"],
            print_fn=lines.append,
        )
        self.assertEqual(rc, 0)
        out = "\n".join(lines)
        self.assertIn("0.80 m/s", out)
        self.assertIn("final report.pdf", out)
        self.assertIn("class=assumed", out)

    def test_02_explicit_prototype_mode_flag_matches_default(self) -> None:
        out_default: list[str] = []
        out_explicit: list[str] = []
        cli_main(["--project-root", str(PROJECT_ROOT), "-q", "What is DL-01?"], print_fn=out_default.append)
        cli_main(
            ["--project-root", str(PROJECT_ROOT), "--mode", "prototype", "-q", "What is DL-01?"],
            print_fn=out_explicit.append,
        )
        self.assertEqual(out_default, out_explicit)

    def test_03_expert_json_loading_english(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "expert.json"
            p.write_text(json.dumps(_sample_json_dict()), encoding="utf-8")
            lines: list[str] = []
            rc = cli_main(
                ["--project-root", str(PROJECT_ROOT), "--mode", "expert", "--expert-inputs", str(p), "--lang", "en"],
                print_fn=lines.append,
            )
        self.assertEqual(rc, 0)
        out = "\n".join(lines)
        self.assertIn("365.395", out)
        self.assertIn("333.240", out)
        self.assertIn("303.915", out)
        self.assertIn("EGP/year", out)
        self.assertIn("How we calculated:", out)
        self.assertIn("calculated/model output", out)

    def test_04_expert_json_loading_arabic(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "expert.json"
            p.write_text(json.dumps(_sample_json_dict()), encoding="utf-8")
            lines: list[str] = []
            rc = cli_main(
                ["--project-root", str(PROJECT_ROOT), "--mode", "expert", "--expert-inputs", str(p), "--lang", "ar"],
                print_fn=lines.append,
            )
        self.assertEqual(rc, 0)
        out = "\n".join(lines)
        self.assertIn("ملخص التحليل الهندسي", out)
        self.assertIn("كيف تم الحساب", out)
        self.assertIn("303.9", out)

    def test_05_expert_bad_json_syntax_exits_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.json"
            p.write_text("{not valid json", encoding="utf-8")
            err = io.StringIO()
            with redirect_stderr(err):
                rc = cli_main(
                    ["--project-root", str(PROJECT_ROOT), "--mode", "expert", "--expert-inputs", str(p)],
                )
        self.assertEqual(rc, 1)
        self.assertIn("Invalid JSON", err.getvalue())

    def test_06_expert_missing_json_file_exits_cleanly(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err):
            rc = cli_main(
                ["--project-root", str(PROJECT_ROOT), "--mode", "expert", "--expert-inputs", "no_such_file.json"],
            )
        self.assertEqual(rc, 1)
        self.assertIn("not found", err.getvalue().lower())

    def test_07_expert_json_missing_required_field_rejected(self) -> None:
        bad_dict = _sample_json_dict()
        del bad_dict["shaft_efficiency"]
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "missing.json"
            p.write_text(json.dumps(bad_dict), encoding="utf-8")
            err = io.StringIO()
            with redirect_stderr(err):
                rc = cli_main(
                    ["--project-root", str(PROJECT_ROOT), "--mode", "expert", "--expert-inputs", str(p)],
                )
        self.assertEqual(rc, 1)
        self.assertIn("shaft_efficiency", err.getvalue())

    def test_08_interactive_english_reask_on_invalid_input(self) -> None:
        answers = iter([
            "-50", "630",       # payload (invalid -> valid)
            "900",              # empty car
            "1.5", "0.45",      # balance (invalid -> valid)
            "0.8",              # speed
            "2.5",              # accel time
            "8",                # cruise dist
            "0.85",             # shaft eff
            "0.90",             # regen eff
            "9.81",             # g
            "0:up:0.3", "0:up:0.5, 1:down:0.5",  # load mix (bad sum -> valid)
            "500",              # trips/day
            "365",              # days/year
            "0.912",            # charge eff
            "0.912",            # discharge eff
            "2.0",              # price
            "EGP",              # currency
            "",                 # skip cost
        ])
        printed: list[str] = []
        rc = cli_main(
            ["--project-root", str(PROJECT_ROOT), "--mode", "expert", "--lang", "en"],
            input_fn=lambda prompt: next(answers),
            print_fn=printed.append,
        )
        self.assertEqual(rc, 0)
        joined = "\n".join(printed)
        self.assertGreaterEqual(joined.count("Invalid value"), 3)
        self.assertIn("EXPERT Mode Engineering Summary", joined)
        self.assertIn("How we calculated:", joined)

    def test_09_interactive_arabic_prompts_and_reask(self) -> None:
        answers = iter([
            "abc", "630",       # invalid -> valid
            "900", "0.45", "0.8", "2.5", "8", "0.85", "0.90", "9.81",
            "0:up:0.5, 1:down:0.5",
            "500", "365", "0.912", "0.912",
            "",                 # skip price
            "",                 # skip cost
        ])
        prompts_seen: list[str] = []
        printed: list[str] = []

        def fake_input(p: str) -> str:
            prompts_seen.append(p)
            return next(answers)

        rc = cli_main(
            ["--project-root", str(PROJECT_ROOT), "--mode", "expert", "--lang", "ar"],
            input_fn=fake_input,
            print_fn=printed.append,
        )
        self.assertEqual(rc, 0)
        self.assertTrue(any("الحمولة" in p for p in prompts_seen))
        joined = "\n".join(printed)
        self.assertIn("قيمة غير صالحة", joined)
        self.assertIn("ملخص التحليل الهندسي", joined)

    def test_10_expert_with_gemini_valid_phrasing_passes(self) -> None:
        good_summary = (
            "Summary (`calculated/model output`, `ENGINEER_DECISION_LOG.md`, `DL-01`, `engineering/chatbot/expert/engine.py`): "
            "annual returned energy is 303.915 kWh/year (annual gross 365.395 kWh/year, stored 333.240 kWh/year; "
            "drive DC link boundary, not whole-building savings; unresolved DL-01)."
        )
        prov = GeminiProvider(
            env={"GEMINI_API_KEY": DUMMY_KEY, "GEMINI_MODEL": DUMMY_MODEL},
            timeout_s=5.0,
            max_retries=0,
            http_opener=lambda req, timeout: _FakeHTTPResponse(good_summary),
        )
        orch = ChatbotOrchestrator(self.kb, prov)
        inp = ExpertInputs(
            rated_payload_kg=630.0, empty_car_mass_kg=900.0, balance_factor=0.45,
            rated_speed_m_s=0.80, accel_time_s=2.5, cruise_distance_m=8.0,
            shaft_efficiency=0.85, regen_efficiency=0.90, gravity_m_s2=9.81,
            load_mix=tuple(LoadMixEntry(lf, d, 0.1) for lf in (0.0, 0.25, 0.45, 0.75, 1.0) for d in ("up", "down")),
            trips_per_day=500.0, days_per_year=365.0,
            storage_charge_efficiency=0.912, storage_discharge_efficiency=0.912,
        )
        r = orch.run_expert(inp, language="en")
        self.assertFalse(r.fallback_used)
        self.assertIn("How we calculated:", r.answer)

    def test_11_expert_with_gemini_invented_number_falls_back(self) -> None:
        bad_summary = (
            "Summary (`calculated/model output`, `engineering/chatbot/expert/engine.py`, section expert): "
            "annual returned energy is 9999.0 kWh/year (unresolved DL-01)."
        )
        prov = GeminiProvider(
            env={"GEMINI_API_KEY": DUMMY_KEY, "GEMINI_MODEL": DUMMY_MODEL},
            timeout_s=5.0,
            max_retries=0,
            http_opener=lambda req, timeout: _FakeHTTPResponse(bad_summary),
        )
        orch = ChatbotOrchestrator(self.kb, prov)
        inp = ExpertInputs(
            rated_payload_kg=630.0, empty_car_mass_kg=900.0, balance_factor=0.45,
            rated_speed_m_s=0.80, accel_time_s=2.5, cruise_distance_m=8.0,
            shaft_efficiency=0.85, regen_efficiency=0.90, gravity_m_s2=9.81,
            load_mix=(LoadMixEntry(0.0, "up", 1.0),),
            trips_per_day=500.0, days_per_year=365.0,
            storage_charge_efficiency=0.912, storage_discharge_efficiency=0.912,
        )
        r = orch.run_expert(inp, language="en")
        self.assertTrue(r.fallback_used)
        self.assertIn("ungrounded_numbers", r.fallback_reasons)
        self.assertNotIn("9999", r.answer)

    def test_12_expert_with_gemini_measured_claim_falls_back(self) -> None:
        bad_summary = (
            "The returned energy is measured at 303.9 kWh/year (`calculated/model output`, `engineering/chatbot/expert/engine.py`, section expert, unresolved DL-01)."
        )
        prov = GeminiProvider(
            env={"GEMINI_API_KEY": DUMMY_KEY, "GEMINI_MODEL": DUMMY_MODEL},
            timeout_s=5.0,
            max_retries=0,
            http_opener=lambda req, timeout: _FakeHTTPResponse(bad_summary),
        )
        orch = ChatbotOrchestrator(self.kb, prov)
        inp = ExpertInputs(
            rated_payload_kg=630.0, empty_car_mass_kg=900.0, balance_factor=0.45,
            rated_speed_m_s=0.80, accel_time_s=2.5, cruise_distance_m=8.0,
            shaft_efficiency=0.85, regen_efficiency=0.90, gravity_m_s2=9.81,
            load_mix=(LoadMixEntry(0.0, "up", 1.0),),
            trips_per_day=500.0, days_per_year=365.0,
            storage_charge_efficiency=0.912, storage_discharge_efficiency=0.912,
        )
        r = orch.run_expert(inp, language="en")
        self.assertTrue(r.fallback_used)
        self.assertIn("forbidden_measured_or_verified_claim", r.fallback_reasons)


if __name__ == "__main__":
    unittest.main()
