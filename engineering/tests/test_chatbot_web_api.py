"""14 offline HTTP tests for engineering/chatbot/web/server.py (127.0.0.1 random port)."""

from __future__ import annotations

import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path

from engineering.chatbot.gemini_provider import GeminiProvider
from engineering.chatbot.web.server import LOOPBACK_HOST, MAX_BODY_BYTES, create_server
from engineering.tests.test_chatbot_expert_cli import _sample_json_dict
from engineering.tests.test_chatbot_simple import _fake_defaults_dict

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DUMMY_KEY = "web-test-dummy-secret-token"
DUMMY_MODEL = "gemini-web-test-model"


class ChatbotWebAPITests(unittest.TestCase):
    def _start_server(
        self,
        *,
        env: dict[str, str] | None = None,
        defaults_path: Path | None = None,
        gemini_factory=None,
    ):
        srv = create_server(
            project_root=PROJECT_ROOT,
            host=LOOPBACK_HOST,
            port=0,
            env=env if env is not None else {},
            defaults_path=defaults_path,
            gemini_provider_factory=gemini_factory,
        )
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return srv, srv.server_address[1]

    def _request(self, port: int, method: str, path: str, body: dict | bytes | None = None):
        conn = http.client.HTTPConnection(LOOPBACK_HOST, port, timeout=5)
        try:
            headers = {}
            payload = None
            if isinstance(body, dict):
                payload = json.dumps(body).encode("utf-8")
                headers["Content-Type"] = "application/json"
            elif isinstance(body, bytes):
                payload = body
                headers["Content-Type"] = "application/json"
            conn.request(method, path, body=payload, headers=headers)
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8")
            return resp.status, raw, json.loads(raw)
        finally:
            conn.close()

    def test_01_refuses_non_loopback_bind(self) -> None:
        with self.assertRaisesRegex(ValueError, "non-loopback"):
            create_server(project_root=PROJECT_ROOT, host="0.0.0.0", port=0, env={})

    def test_02_config_without_env_and_with_env_never_leaks_values(self) -> None:
        srv1, p1 = self._start_server(env={})
        self.assertEqual(srv1.server_address[0], LOOPBACK_HOST)
        st1, raw1, d1 = self._request(p1, "GET", "/api/config")
        self.assertEqual(st1, 200)
        self.assertTrue(d1["providers"]["mock"])
        self.assertFalse(d1["providers"]["gemini"])

        _, p2 = self._start_server(env={"GEMINI_API_KEY": DUMMY_KEY, "GEMINI_MODEL": DUMMY_MODEL})
        st2, raw2, d2 = self._request(p2, "GET", "/api/config")
        self.assertEqual(st2, 200)
        self.assertTrue(d2["providers"]["gemini"])
        self.assertNotIn(DUMMY_KEY, raw2)
        self.assertNotIn(DUMMY_MODEL, raw2)

    def test_03_ask_english_returns_standardized_json(self) -> None:
        _, port = self._start_server(env={})
        st, _, d = self._request(port, "POST", "/api/ask", {"question": "What is the car speed in the case study?"})
        self.assertEqual(st, 200)
        self.assertEqual(d["status"], "ok")
        self.assertIn("0.80 m/s", d["short_answer"])
        self.assertIn("assumed", d["badges"])
        self.assertTrue(d["details"]["sources"])
        self.assertTrue(d["estimate_notice"])

    def test_04_ask_arabic_returns_arabic_notice(self) -> None:
        _, port = self._start_server(env={})
        st, _, d = self._request(port, "POST", "/api/ask", {"question": "ما هي سرعة الكابينة في دراسة الحالة؟"})
        self.assertEqual(st, 200)
        self.assertEqual(d["language"], "ar")
        self.assertIn("0.80 m/s", d["short_answer"])
        self.assertIn("تقدير", d["estimate_notice"])

    def test_05_escapes_injected_script_tag(self) -> None:
        _, port = self._start_server(env={})
        st, raw, d = self._request(
            port,
            "POST",
            "/api/ask",
            {"question": "<script>alert(1)</script> What is the car speed?"},
        )
        self.assertEqual(st, 200)
        self.assertNotIn("<script>", raw.lower())
        self.assertNotIn("<script>", d["short_answer"].lower())

        # Also test escaping in error message when invalid provider contains <script>
        st2, raw2, d2 = self._request(
            port,
            "POST",
            "/api/expert",
            {"rated_payload_kg": "<script>x</script>", "language": "en"},
        )
        self.assertEqual(st2, 400)
        self.assertNotIn("<script>", raw2.lower())

    def test_06_gemini_error_falls_back_deterministically_without_secret_leak(self) -> None:
        def failing_factory(env):
            return GeminiProvider(
                env=env,
                max_retries=0,
                http_opener=lambda req, timeout: (_ for _ in ()).throw(TimeoutError(f"down {DUMMY_KEY}")),
            )

        _, port = self._start_server(
            env={"GEMINI_API_KEY": DUMMY_KEY, "GEMINI_MODEL": DUMMY_MODEL},
            gemini_factory=failing_factory,
        )
        st, raw, d = self._request(
            port,
            "POST",
            "/api/ask",
            {"question": "What is the car speed in the case study?", "provider": "gemini"},
        )
        self.assertEqual(st, 200)
        self.assertTrue(d["fallback_used"])
        self.assertIn("0.80 m/s", d["short_answer"])
        self.assertNotIn(DUMMY_KEY, raw)

    def test_07_expert_valid_english(self) -> None:
        _, port = self._start_server(env={})
        payload = _sample_json_dict()
        payload["language"] = "en"
        st, _, d = self._request(port, "POST", "/api/expert", payload)
        self.assertEqual(st, 200)
        self.assertEqual(d["mode"], "expert")
        self.assertIn("365.395", d["short_answer"])
        self.assertIn("303.915", d["short_answer"])
        self.assertIn("calculated/model output", d["badges"])
        self.assertTrue(d["estimate_notice"])

    def test_08_expert_validation_error_in_arabic(self) -> None:
        _, port = self._start_server(env={})
        bad = _sample_json_dict()
        bad["rated_payload_kg"] = -10
        bad["language"] = "ar"
        st, _, d = self._request(port, "POST", "/api/expert", bad)
        self.assertEqual(st, 400)
        self.assertEqual(d["status"], "error")
        self.assertIn("خطأ في مدخلات وضع الخبير", d["error"])

    def test_09_simple_incomplete_slots_returns_next_question(self) -> None:
        _, port = self._start_server(env={})
        st, _, d = self._request(port, "POST", "/api/simple", {"persons": 8, "language": "ar"})
        self.assertEqual(st, 200)
        self.assertEqual(d["status"], "needs_input")
        self.assertEqual(d["next_slot"], "floors")
        self.assertIn("أدوار", d["short_answer"])

    def test_10_simple_real_defaults_returns_defaults_missing_json_not_error_page(self) -> None:
        missing_dict = _fake_defaults_dict(
            override_status={"rated_load_kg_per_person": "NEEDS_SOURCE"},
            nullify={"rated_load_kg_per_person"},
        )
        with tempfile.TemporaryDirectory() as td:
            miss_p = Path(td) / "missing_defaults.json"
            miss_p.write_text(json.dumps(missing_dict), encoding="utf-8")
            _, port = self._start_server(env={}, defaults_path=miss_p)
            st, _, d = self._request(
                port,
                "POST",
                "/api/simple",
                {
                    "persons": 8,
                    "floors": 6,
                    "usage_level": "medium",
                    "lift_status": "new",
                    "electricity_price_per_kwh": "2 EGP",
                    "system_cost": "skip",
                    "language": "en",
                },
            )
            self.assertEqual(st, 200)
            self.assertEqual(d["status"], "defaults_missing")
            self.assertTrue(d["missing_default_ids"])
            self.assertIn("approved source", d["short_answer"])

        # Real owner-approved simple_mode_defaults.json computes a range
        _, port_real = self._start_server(env={})
        st_r, _, d_r = self._request(
            port_real,
            "POST",
            "/api/simple",
            {
                "persons": 8,
                "floors": 8,
                "usage_level": "medium",
                "lift_status": "new",
                "electricity_price_per_kwh": "2 EGP",
                "system_cost": 15000,
                "language": "en",
            },
        )
        self.assertEqual(st_r, 200)
        self.assertEqual(d_r["status"], "ok")
        self.assertEqual(len(d_r["details"]["ranges"]["annual_usable_kwh"]), 2)

    def test_11_simple_with_fake_defaults_returns_range_en_and_ar(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fake_p = Path(td) / "fake_defaults.json"
            fake_p.write_text(json.dumps(_fake_defaults_dict()), encoding="utf-8")
            _, port = self._start_server(env={}, defaults_path=fake_p)

            base_body = {
                "persons": 8,
                "floors": 8,
                "usage_level": "medium",
                "lift_status": "new",
                "electricity_price_per_kwh": "2 EGP",
                "system_cost": 15000,
            }
            st_en, _, d_en = self._request(port, "POST", "/api/simple", {**base_body, "language": "en"})
            self.assertEqual(st_en, 200)
            self.assertEqual(d_en["status"], "ok")
            self.assertEqual(len(d_en["details"]["ranges"]["annual_usable_kwh"]), 2)
            self.assertIn("approximate estimate", d_en["estimate_notice"])

            st_ar, _, d_ar = self._request(port, "POST", "/api/simple", {**base_body, "language": "ar"})
            self.assertEqual(st_ar, 200)
            self.assertEqual(d_ar["status"], "ok")
            self.assertIn("تقدير تقريبي", d_ar["estimate_notice"])

    def test_12_simple_unsupported_hydraulic_returns_400_json(self) -> None:
        _, port = self._start_server(env={})
        st, _, d = self._request(
            port,
            "POST",
            "/api/simple",
            {"lift_status": "hydraulic lift", "language": "en"},
        )
        self.assertEqual(st, 400)
        self.assertIn("Unsupported lift type", d["error"])

    def test_13_oversized_body_over_50kb_rejected_with_413(self) -> None:
        _, port = self._start_server(env={})
        big = json.dumps({"question": "a" * (MAX_BODY_BYTES + 1024)}).encode("utf-8")
        st, _, d = self._request(port, "POST", "/api/ask", big)
        self.assertEqual(st, 413)
        self.assertIn("50 KB", d["error"])

    def test_14_unknown_route_returns_json_404(self) -> None:
        _, port = self._start_server(env={})
        st, _, d = self._request(port, "GET", "/api/does-not-exist")
        self.assertEqual(st, 404)
        self.assertEqual(d["status"], "error")


if __name__ == "__main__":
    unittest.main()
