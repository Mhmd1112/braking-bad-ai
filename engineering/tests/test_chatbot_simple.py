"""26 offline tests for Phase B1 SIMPLE mode using a FAKE defaults file in a temp dir."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from engineering.chatbot.simple.defaults import load_defaults_table
from engineering.chatbot.simple.engine import (
    CAVEAT_AR,
    CAVEAT_EN,
    PENDING_NOTE_AR,
    PENDING_NOTE_EN,
    compute_simple_analysis,
    format_simple_report,
)
from engineering.chatbot.simple.session import SLOT_ORDER, SimpleSession
from engineering.core.validation import EngineeringInputError

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _fake_defaults_dict(*, override_status: dict[str, str] | None = None, nullify: set[str] | None = None) -> dict:
    """Synthetic test-only defaults table (NEVER real engineering defaults)."""
    override_status = override_status or {}
    nullify = nullify or set()
    mix_low = [
        {"load_fraction": 0.0, "direction": "up", "weight": 0.25},
        {"load_fraction": 0.45, "direction": "up", "weight": 0.25},
        {"load_fraction": 0.50, "direction": "down", "weight": 0.25},
        {"load_fraction": 1.0, "direction": "down", "weight": 0.25},
    ]
    mix_high = [
        {"load_fraction": 0.0, "direction": "up", "weight": 0.4},
        {"load_fraction": 0.25, "direction": "up", "weight": 0.1},
        {"load_fraction": 0.75, "direction": "down", "weight": 0.1},
        {"load_fraction": 1.0, "direction": "down", "weight": 0.4},
    ]
    rows = [
        {"id": "rated_load_kg_per_person", "value": 75, "low": 70, "high": 80, "unit": "kg/person", "source": "FAKE_TEST_STD p1", "status": "APPROVED"},
        {"id": "empty_car_mass_ratio_to_payload", "value": 1.3, "low": 1.2, "high": 1.4, "unit": "ratio", "source": "FAKE_TEST_STD p2", "status": "APPROVED"},
        {"id": "balance_factor", "value": 0.50, "low": 0.45, "high": 0.50, "unit": "fraction", "source": "FAKE_TEST_STD p3", "status": "APPROVED"},
        {"id": "rated_speed_m_s", "value": 1.0, "low": 0.8, "high": 1.2, "unit": "m/s", "source": "FAKE_TEST_STD p4", "status": "APPROVED"},
        {"id": "accel_time_s", "value": 2.0, "low": 2.5, "high": 1.5, "unit": "s", "source": "FAKE_TEST_STD p5", "status": "APPROVED"},
        {"id": "floor_height_m", "value": 3.0, "low": 2.8, "high": 3.2, "unit": "m/floor", "source": "FAKE_TEST_STD p6", "status": "APPROVED"},
        {"id": "average_trip_floors_fraction", "value": 0.5, "low": 0.4, "high": 0.6, "unit": "fraction", "source": "FAKE_TEST_STD p7", "status": "APPROVED"},
        {"id": "trips_per_day_low", "value": 150, "low": 100, "high": 200, "unit": "trips/day", "source": "FAKE_TEST_STD p8", "status": "APPROVED"},
        {"id": "trips_per_day_medium", "value": 400, "low": 300, "high": 500, "unit": "trips/day", "source": "FAKE_TEST_STD p8", "status": "APPROVED"},
        {"id": "trips_per_day_high", "value": 800, "low": 600, "high": 1000, "unit": "trips/day", "source": "FAKE_TEST_STD p8", "status": "APPROVED"},
        {"id": "days_per_year", "value": 365, "low": 300, "high": 365, "unit": "days/year", "source": "FAKE_TEST_STD p9", "status": "APPROVED"},
        {"id": "load_mix", "value": mix_low, "low": mix_low, "high": mix_high, "unit": "mix", "source": "FAKE_TEST_STD p10", "status": "APPROVED"},
        {"id": "shaft_efficiency", "value": 0.85, "low": 0.80, "high": 0.90, "unit": "dimensionless", "source": "FAKE_TEST_STD p11", "status": "APPROVED"},
        {"id": "regen_efficiency", "value": 0.88, "low": 0.82, "high": 0.92, "unit": "dimensionless", "source": "FAKE_TEST_STD p12", "status": "APPROVED"},
        {"id": "storage_charge_efficiency", "value": 0.90, "low": 0.85, "high": 0.93, "unit": "dimensionless", "source": "FAKE_TEST_STD p13", "status": "APPROVED"},
        {"id": "storage_discharge_efficiency", "value": 0.90, "low": 0.85, "high": 0.93, "unit": "dimensionless", "source": "FAKE_TEST_STD p13", "status": "APPROVED"},
        {"id": "gravity_m_s2", "value": 9.81, "low": 9.81, "high": 9.81, "unit": "m/s^2", "source": "FAKE_TEST_STD p14", "status": "APPROVED"},
    ]
    for r in rows:
        if r["id"] in override_status:
            r["status"] = override_status[r["id"]]
        if r["id"] in nullify:
            r["value"] = None
            r["low"] = None
            r["high"] = None
    return {"schema_version": 1, "rows": rows}


def _filled_session(*, usage: str = "medium", cost: str | float | None = 15000.0) -> SimpleSession:
    s = SimpleSession()
    s.set_slot("persons", 8)
    s.set_slot("floors", 8)
    s.set_slot("usage_level", usage)
    s.set_slot("lift_status", "new")
    s.set_slot("electricity_price_per_kwh", "2 EGP")
    s.set_slot("system_cost", cost)
    return s


class SimpleModeOfflineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.td = tempfile.TemporaryDirectory()
        self.tmp = Path(self.td.name)

    def tearDown(self) -> None:
        self.td.cleanup()

    def _write_defaults(self, data: dict, name: str = "fake_defaults.json") -> Path:
        p = self.tmp / name
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    # --- Slot interview flow (01..06) ---
    def test_01_next_question_follows_slot_order_en(self) -> None:
        s = SimpleSession()
        seen = []
        values = [8, 6, "medium", "new", "2 EGP", "I don't know"]
        for expected_slot, val in zip(SLOT_ORDER, values):
            nxt = s.next_question(language="en")
            self.assertIsNotNone(nxt)
            assert nxt is not None
            self.assertEqual(nxt[0], expected_slot)
            seen.append(nxt[1])
            s.set_slot(expected_slot, val)
        self.assertIsNone(s.next_question(language="en"))
        self.assertTrue(s.is_ready())
        self.assertEqual(len(seen), 6)

    def test_02_next_question_arabic_plain_text(self) -> None:
        s = SimpleSession()
        slot, q = s.next_question(language="ar")  # type: ignore[misc]
        self.assertEqual(slot, "persons")
        self.assertIn("شخص", q)
        self.assertNotIn("DC-link", q)

    def test_03_unknown_handling_on_optional_and_defaultable_slots(self) -> None:
        s = SimpleSession()
        s.set_slot("persons", 6)
        s.set_slot("floors", 5)
        s.set_slot("usage_level", "I don't know")
        s.set_slot("lift_status", "لا أعرف")
        s.set_slot("electricity_price_per_kwh", 2.0)
        s.set_slot("system_cost", "skip")
        self.assertTrue(s.is_ready())
        self.assertEqual(s.slots["usage_level"].status, "unknown")
        self.assertEqual(s.slots["lift_status"].status, "unknown")
        self.assertEqual(s.slots["system_cost"].status, "unknown")

    def test_04_required_slots_reject_unknown(self) -> None:
        s = SimpleSession()
        for req in ("persons", "floors", "electricity_price_per_kwh"):
            with self.assertRaises(EngineeringInputError):
                s.set_slot(req, "I don't know")

    def test_05_arabic_usage_and_lift_status_accepted(self) -> None:
        s = SimpleSession()
        s.set_slot("usage_level", "مرتفع")
        s.set_slot("lift_status", "قائم")
        self.assertEqual(s.slots["usage_level"].value, "high")
        self.assertEqual(s.slots["lift_status"].value, "existing")

    def test_06_currency_extracted_from_price_string(self) -> None:
        s = SimpleSession()
        s.set_slot("electricity_price_per_kwh", "2.5 EGP")
        self.assertEqual(s.slots["electricity_price_per_kwh"].value, 2.5)
        self.assertEqual(s.currency, "EGP")

    # --- Validation errors & refusals (07..12) ---
    def test_07_rejects_non_positive_persons(self) -> None:
        s = SimpleSession()
        with self.assertRaises(EngineeringInputError):
            s.set_slot("persons", 0)
        with self.assertRaises(EngineeringInputError):
            s.set_slot("persons", -4)

    def test_08_rejects_floors_below_two(self) -> None:
        s = SimpleSession()
        with self.assertRaises(EngineeringInputError):
            s.set_slot("floors", 1)

    def test_09_rejects_invalid_usage_level(self) -> None:
        s = SimpleSession()
        with self.assertRaises(EngineeringInputError):
            s.set_slot("usage_level", "extreme")

    def test_10_rejects_negative_price_and_non_positive_cost(self) -> None:
        s = SimpleSession()
        with self.assertRaises(EngineeringInputError):
            s.set_slot("electricity_price_per_kwh", -1.0)
        with self.assertRaises(EngineeringInputError):
            s.set_slot("system_cost", 0)

    def test_11_rejects_hydraulic_and_escalator_inputs(self) -> None:
        s = SimpleSession()
        with self.assertRaisesRegex(EngineeringInputError, "Unsupported lift type"):
            s.set_slot("lift_status", "hydraulic lift")
        with self.assertRaisesRegex(EngineeringInputError, "Unsupported lift type"):
            s.set_slot("lift_status", "escalator")

    def test_12_rejects_arabic_hydraulic_input(self) -> None:
        s = SimpleSession()
        with self.assertRaisesRegex(EngineeringInputError, "Unsupported lift type"):
            s.set_slot("lift_status", "مصعد هيدروليكي")

    # --- Range outputs & payback (13..18) ---
    def test_13_range_output_has_low_less_than_high(self) -> None:
        defaults = load_defaults_table(self._write_defaults(_fake_defaults_dict()))
        res = compute_simple_analysis(_filled_session(), defaults)
        self.assertEqual(res.status, "ok")
        assert res.annual_gross_kwh_range is not None
        assert res.annual_usable_kwh_range is not None
        assert res.annual_money_saved_range is not None
        self.assertLess(res.annual_gross_kwh_range[0], res.annual_gross_kwh_range[1])
        self.assertLess(res.annual_usable_kwh_range[0], res.annual_usable_kwh_range[1])
        self.assertLess(res.annual_money_saved_range[0], res.annual_money_saved_range[1])

    def test_14_payback_computed_when_cost_given(self) -> None:
        defaults = load_defaults_table(self._write_defaults(_fake_defaults_dict()))
        res = compute_simple_analysis(_filled_session(cost=15000.0), defaults)
        self.assertIsNotNone(res.payback_years_range)
        assert res.payback_years_range is not None
        self.assertLess(res.payback_years_range[0], res.payback_years_range[1])
        txt = format_simple_report(res, language="en")
        self.assertIn("Estimated payback: roughly", txt)

    def test_15_payback_omitted_when_cost_skipped(self) -> None:
        defaults = load_defaults_table(self._write_defaults(_fake_defaults_dict()))
        res = compute_simple_analysis(_filled_session(cost="I don't know"), defaults)
        self.assertIsNone(res.payback_years_range)
        txt = format_simple_report(res, language="en")
        self.assertIn("add a supplier system cost quote", txt)

    def test_16_higher_usage_increases_energy_range(self) -> None:
        defaults = load_defaults_table(self._write_defaults(_fake_defaults_dict()))
        low_u = compute_simple_analysis(_filled_session(usage="low"), defaults)
        high_u = compute_simple_analysis(_filled_session(usage="high"), defaults)
        assert low_u.annual_usable_kwh_range is not None and high_u.annual_usable_kwh_range is not None
        self.assertLess(low_u.annual_usable_kwh_range[1], high_u.annual_usable_kwh_range[1])

    def test_17_unknown_usage_falls_back_to_medium(self) -> None:
        defaults = load_defaults_table(self._write_defaults(_fake_defaults_dict()))
        res_unk = compute_simple_analysis(_filled_session(usage="I don't know"), defaults)
        res_med = compute_simple_analysis(_filled_session(usage="medium"), defaults)
        self.assertEqual(res_unk.annual_usable_kwh_range, res_med.annual_usable_kwh_range)

    def test_18_incomplete_session_returns_incomplete_status(self) -> None:
        defaults = load_defaults_table(self._write_defaults(_fake_defaults_dict()))
        s = SimpleSession()
        s.set_slot("persons", 8)
        res = compute_simple_analysis(s, defaults)
        self.assertEqual(res.status, "incomplete_session")
        self.assertIsNone(res.annual_usable_kwh_range)

    # --- defaults_missing & allow_pending gates (19..22) ---
    def test_19_needs_source_returns_defaults_missing_and_computes_nothing(self) -> None:
        data = _fake_defaults_dict(override_status={"rated_speed_m_s": "NEEDS_SOURCE"}, nullify={"rated_speed_m_s"})
        defaults = load_defaults_table(self._write_defaults(data))
        res = compute_simple_analysis(_filled_session(), defaults, allow_pending=True)
        self.assertEqual(res.status, "defaults_missing")
        self.assertIn("rated_speed_m_s", res.missing_default_ids)
        self.assertIsNone(res.annual_gross_kwh_range)

    def test_20_pending_blocked_when_allow_pending_false(self) -> None:
        data = _fake_defaults_dict(override_status={"shaft_efficiency": "PENDING_OWNER_APPROVAL"})
        defaults = load_defaults_table(self._write_defaults(data))
        res = compute_simple_analysis(_filled_session(), defaults, allow_pending=False)
        self.assertEqual(res.status, "defaults_missing")
        self.assertIn("shaft_efficiency", res.missing_default_ids)

    def test_21_allow_pending_true_permits_and_labels_output_en_and_ar(self) -> None:
        data = _fake_defaults_dict(override_status={"shaft_efficiency": "PENDING_OWNER_APPROVAL"})
        defaults = load_defaults_table(self._write_defaults(data))
        res = compute_simple_analysis(_filled_session(), defaults, allow_pending=True)
        self.assertEqual(res.status, "ok")
        self.assertTrue(res.used_pending_defaults)
        en = format_simple_report(res, language="en")
        ar = format_simple_report(res, language="ar")
        self.assertIn(PENDING_NOTE_EN, en)
        self.assertIn(PENDING_NOTE_AR, ar)

    def test_22_real_repo_defaults_file_blocks_with_defaults_missing(self) -> None:
        # Missing defaults file still blocks cleanly with defaults_missing
        missing_data = _fake_defaults_dict(
            override_status={"rated_load_kg_per_person": "NEEDS_SOURCE", "regen_efficiency": "NEEDS_SOURCE"},
            nullify={"rated_load_kg_per_person", "regen_efficiency"},
        )
        missing_defaults = load_defaults_table(self._write_defaults(missing_data, "missing_defaults.json"))
        res_missing = compute_simple_analysis(_filled_session(), missing_defaults, allow_pending=True)
        self.assertEqual(res_missing.status, "defaults_missing")
        self.assertIn("rated_load_kg_per_person", res_missing.missing_default_ids)
        self.assertIn("regen_efficiency", res_missing.missing_default_ids)

        # Real owner-approved repo defaults file now computes a valid range
        real_defaults = load_defaults_table(PROJECT_ROOT / "project_manifests" / "simple_mode_defaults.json")
        res_real = compute_simple_analysis(_filled_session(), real_defaults, allow_pending=False)
        self.assertEqual(res_real.status, "ok")
        assert res_real.annual_usable_kwh_range is not None
        self.assertLess(res_real.annual_usable_kwh_range[0], res_real.annual_usable_kwh_range[1])

    # --- Honesty, caveat, jargon-free, no Measured/Verified (23..26) ---
    def test_23_english_output_has_caveat_and_how_calculated_and_no_jargon(self) -> None:
        defaults = load_defaults_table(self._write_defaults(_fake_defaults_dict()))
        res = compute_simple_analysis(_filled_session(), defaults)
        txt = format_simple_report(res, language="en")
        self.assertIn(CAVEAT_EN, txt)
        self.assertIn("How we calculated:", txt)
        self.assertIn("FAKE_TEST_STD", txt)
        self.assertIn("not a formal feasibility study", txt)
        self.assertNotIn("DL-01", txt)
        self.assertNotIn("DC-link", txt)

    def test_24_arabic_output_has_caveat_and_how_calculated(self) -> None:
        defaults = load_defaults_table(self._write_defaults(_fake_defaults_dict()))
        res = compute_simple_analysis(_filled_session(), defaults)
        txt = format_simple_report(res, language="ar")
        self.assertIn(CAVEAT_AR, txt)
        self.assertIn("كيف تم الحساب:", txt)
        self.assertIn("ليست دراسة جدوى رسمية", txt)

    def test_25_output_never_contains_measured_or_verified_wording(self) -> None:
        defaults = load_defaults_table(self._write_defaults(_fake_defaults_dict()))
        res = compute_simple_analysis(_filled_session(), defaults)
        txt = format_simple_report(res, language="en")
        self.assertNotIn("Measured", txt)
        self.assertNotIn("Datasheet Verified", txt)
        self.assertNotIn("guaranteed", txt.lower())

    def test_26_invalid_defaults_json_status_rejected(self) -> None:
        bad = _fake_defaults_dict(override_status={"gravity_m_s2": "INVENTED_STATUS"})
        p = self._write_defaults(bad, "bad_defaults.json")
        with self.assertRaises(EngineeringInputError):
            load_defaults_table(p)


if __name__ == "__main__":
    unittest.main()
