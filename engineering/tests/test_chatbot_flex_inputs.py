"""10 offline tests for flexible Simple-mode inputs (height, hours, one-shot) and Braking Bad AI branding/logo."""

from __future__ import annotations

import http.client
import json
import threading
import unittest
from pathlib import Path
from typing import Any

from engineering.chatbot.conversation.agent import (
    CONVERSATION_SYSTEM_PROMPT,
    ConversationAgent,
    SessionStore,
)
from engineering.chatbot.conversation.tools import ConversationToolbox
from engineering.chatbot.knowledge import KnowledgeBase
from engineering.chatbot.simple.session import (
    SimpleSession,
    derive_floors_from_height,
    map_operating_hours_to_usage,
)
from engineering.chatbot.web.server import LOOPBACK_HOST, create_server
from engineering.core.validation import EngineeringInputError

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULTS_PATH = PROJECT_ROOT / "project_manifests" / "simple_mode_defaults.json"
INDEX_HTML_PATH = PROJECT_ROOT / "engineering" / "chatbot" / "web" / "static" / "index.html"
DUMMY_ENV = {"GEMINI_API_KEY": "flex-test-dummy-token", "GEMINI_MODEL": "gemini-flex-test"}


class _FakeHTTPResponse:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    def read(self) -> bytes:
        return self._bytes

    def __enter__(self) -> _FakeHTTPResponse:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


class ChatbotFlexInputsAndBrandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.kb = KnowledgeBase(PROJECT_ROOT)
        cls.toolbox = ConversationToolbox(cls.kb, DEFAULTS_PATH)

    def _start_server(self):
        srv = create_server(project_root=PROJECT_ROOT, host=LOOPBACK_HOST, port=0, env={})
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return srv, srv.server_address[1]

    def _get_bytes(self, port: int, path: str):
        conn = http.client.HTTPConnection(LOOPBACK_HOST, port, timeout=5)
        try:
            conn.request("GET", path)
            resp = conn.getresponse()
            data = resp.read()
            headers = {k.lower(): v for k, v in resp.getheaders()}
            return resp.status, headers, data
        finally:
            conn.close()

    def test_01_full_single_message_extraction_computes_immediately(self) -> None:
        expected = self.toolbox.execute(
            "simple_estimate",
            {
                "persons": 8,
                "building_height_m": 26.4,
                "operating_hours_per_day": 8,
                "lift_status": "new",
                "electricity_price_per_kwh": "2",
                "language": "en",
            },
        )
        self.assertEqual(expected["status"], "ok")
        u_lo, u_hi = expected["ranges"]["annual_usable_kwh"]

        script = [
            {
                "candidates": [
                    {
                        "content": {
                            "role": "model",
                            "parts": [
                                {
                                    "functionCall": {
                                        "name": "simple_estimate",
                                        "args": {
                                            "persons": 8,
                                            "building_height_m": 26.4,
                                            "operating_hours_per_day": 8,
                                            "lift_status": "new",
                                            "electricity_price_per_kwh": "2",
                                            "language": "en",
                                        },
                                    }
                                }
                            ],
                        }
                    }
                ]
            },
            {
                "candidates": [
                    {
                        "content": {
                            "role": "model",
                            "parts": [
                                {
                                    "text": (
                                        f"Derived 8 floors from 26.4 m and mapped 8 hours/day to medium usage. "
                                        f"Usable energy: {u_lo} to {u_hi} kWh/year."
                                    )
                                }
                            ],
                        }
                    }
                ]
            },
        ]

        def _opener(req, timeout_s: float):
            del req, timeout_s
            return _FakeHTTPResponse(script.pop(0))

        agent = ConversationAgent(
            self.toolbox,
            env=DUMMY_ENV,
            sessions=SessionStore(),
            http_opener=_opener,
            max_retries=0,
        )
        res = agent.chat(
            "8 persons lift, 26.4 m building height, operates 8 hours/day, new lift, electricity 2 EGP/kWh."
        )
        self.assertEqual(res.status, "ok")
        self.assertFalse(res.post_check_replaced)
        self.assertEqual(res.tool_calls_made, ["simple_estimate"])
        self.assertIn(str(u_lo), res.reply)
        self.assertIn("8 floors", res.reply)

    def test_02_building_height_m_derives_floors_using_defaults_3_3m(self) -> None:
        self.assertEqual(derive_floors_from_height(26.4, 3.3), 8)
        self.assertEqual(derive_floors_from_height(5.0, 3.3), 2)
        s = SimpleSession()
        floors = s.set_building_height(19.8, floor_height_m=3.3)
        self.assertEqual(floors, 6)
        self.assertEqual(s.slots["floors"].value, 6)
        self.assertTrue(any("6 floors" in n for n in s.derived_notes))

    def test_03_building_height_m_rejects_invalid_values(self) -> None:
        with self.assertRaises(EngineeringInputError):
            derive_floors_from_height(0, 3.3)
        with self.assertRaises(EngineeringInputError):
            derive_floors_from_height(-10, 3.3)
        with self.assertRaises(EngineeringInputError):
            derive_floors_from_height(500, 3.3)

    def test_04_operating_hours_mapping_low_medium_high(self) -> None:
        self.assertEqual(map_operating_hours_to_usage(2.0), "low")
        self.assertEqual(map_operating_hours_to_usage(4.0), "low")
        self.assertEqual(map_operating_hours_to_usage(4.5), "medium")
        self.assertEqual(map_operating_hours_to_usage(10.0), "medium")
        self.assertEqual(map_operating_hours_to_usage(10.5), "high")
        self.assertEqual(map_operating_hours_to_usage(16.0), "high")

    def test_05_operating_hours_rejects_out_of_range(self) -> None:
        with self.assertRaises(EngineeringInputError):
            map_operating_hours_to_usage(0.0)
        with self.assertRaises(EngineeringInputError):
            map_operating_hours_to_usage(-1.0)
        with self.assertRaises(EngineeringInputError):
            map_operating_hours_to_usage(25.0)

    def test_06_simple_estimate_tool_combines_height_and_hours(self) -> None:
        out = self.toolbox.execute(
            "simple_estimate",
            {
                "persons": 6,
                "building_height_m": 20.0,
                "operating_hours_per_day": 12.0,
                "lift_status": "existing",
                "electricity_price_per_kwh": "2.5",
                "language": "en",
            },
        )
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["ranges"]["currency"], "EGP")
        self.assertEqual(len(out["conversions"]), 2)
        self.assertTrue(any("6 floors" in c for c in out["conversions"]))
        self.assertTrue(any("high" in c for c in out["conversions"]))

    def test_07_system_prompt_contains_flex_rules_and_branding(self) -> None:
        self.assertIn("Braking Bad AI", CONVERSATION_SYSTEM_PROMPT)
        self.assertIn("FULL CASE IN ONE MESSAGE", CONVERSATION_SYSTEM_PROMPT)
        self.assertIn("building_height_m", CONVERSATION_SYSTEM_PROMPT)
        self.assertIn("operating_hours_per_day", CONVERSATION_SYSTEM_PROMPT)

    def test_08_web_server_serves_logo_png_with_proper_content_type(self) -> None:
        _, port = self._start_server()
        status, headers, data = self._get_bytes(port, "/static/logo.png")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("content-type"), "image/png")
        self.assertEqual(headers.get("x-content-type-options"), "nosniff")
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_09_web_server_rejects_static_path_traversal_and_non_image_files(self) -> None:
        _, port = self._start_server()
        for bad_path in (
            "/static/../server.py",
            "/static/%2e%2e/server.py",
            "/static/..%5cserver.py",
            "/static/index.html",
        ):
            status, _, _ = self._get_bytes(port, bad_path)
            self.assertEqual(status, 403, f"Expected 403 for {bad_path}, got {status}")

    def test_10_index_html_has_braking_bad_ai_branding_and_logo_with_fallback(self) -> None:
        html = INDEX_HTML_PATH.read_text(encoding="utf-8")
        self.assertIn("<title>Braking Bad AI — Chat</title>", html)
        self.assertIn("Braking Bad AI", html)
        self.assertIn('src="/static/logo.png"', html)
        self.assertIn("--logo-bg: #ffffff;", html)
        self.assertIn("--logo-bg: transparent;", html)
        self.assertIn("brightness(1.25)", html)
        self.assertIn("object-fit: contain;", html)
        self.assertIn('id="brand-logo-fallback"', html)
        self.assertNotIn("innerhtml", html.lower())

    def test_11_rounded_tool_floats_pass_grounding(self) -> None:
        from engineering.chatbot.conversation.agent import validate_conversational_reply

        ok, reasons = validate_conversational_reply(
            "Savings are roughly 123 to 123.5 or 123.46 kWh/year.",
            user_messages_text="Estimate my lift",
            tool_results_text='{"annual_usable_kwh": [123.456, 123.456]}',
        )
        self.assertTrue(ok, f"Expected rounded numbers to pass, got {reasons}")

    def test_12_thousands_separators_and_arabic_indic_digits_pass_grounding(self) -> None:
        from engineering.chatbot.conversation.agent import validate_conversational_reply

        ok_en, reasons_en = validate_conversational_reply(
            "Annual savings: 1,496 EGP/year.",
            user_messages_text="My lift",
            tool_results_text='{"annual_money_saved": [168.29, 1496.12]}',
        )
        self.assertTrue(ok_en, f"Expected thousands-separated number to pass, got {reasons_en}")

        ok_ar, reasons_ar = validate_conversational_reply(
            "الوفر السنوي من ١٦٨ إلى ١٬٤٩٦ جنيه مصري والطاقة القابلة للاستخدام ٨٤٫١ كيلوواط/ساعة.",
            user_messages_text="مصعدي",
            tool_results_text='{"annual_usable_kwh": [84.15, 748.06], "annual_money_saved": [168.29, 1496.12]}',
        )
        self.assertTrue(ok_ar, f"Expected Arabic-Indic digits to pass, got {reasons_ar}")

    def test_13_derived_conversion_numbers_pass_in_arabic_full_case(self) -> None:
        expected = self.toolbox.execute(
            "simple_estimate",
            {
                "persons": 8,
                "building_height_m": 30,
                "operating_hours_per_day": 7,
                "lift_status": "new",
                "electricity_price_per_kwh": "2.5",
                "system_cost": "25000",
                "language": "ar",
            },
        )
        self.assertEqual(expected["status"], "ok")
        g_lo, g_hi = expected["ranges"]["annual_gross_kwh"]
        u_lo, u_hi = expected["ranges"]["annual_usable_kwh"]
        m_lo, m_hi = expected["ranges"]["annual_money_saved"]
        p_lo, p_hi = expected["ranges"]["payback_years"]

        script = [
            {
                "candidates": [
                    {
                        "content": {
                            "role": "model",
                            "parts": [
                                {
                                    "functionCall": {
                                        "name": "simple_estimate",
                                        "args": {
                                            "persons": 8,
                                            "building_height_m": 30,
                                            "operating_hours_per_day": 7,
                                            "lift_status": "new",
                                            "electricity_price_per_kwh": "2.5",
                                            "system_cost": "25000",
                                            "language": "ar",
                                        },
                                    }
                                }
                            ],
                        }
                    }
                ]
            },
            {
                "candidates": [
                    {
                        "content": {
                            "role": "model",
                            "parts": [
                                {
                                    "text": (
                                        f"تم احتساب 9 أدوار من ارتفاع 30 متر وتصنيف 7 ساعات كاستخدام متوسط.\n\n"
                                        f"- الطاقة المسترجعة السنوية: {round(g_lo)} إلى {round(g_hi)} كيلوواط/ساعة\n"
                                        f"- الطاقة القابلة للاستخدام: {round(u_lo)} إلى {round(u_hi)} كيلوواط/ساعة\n"
                                        f"- الوفر المالي السنوي: {round(m_lo):,} إلى {round(m_hi):,} جنيه مصري\n"
                                        f"- فترة استرداد التكلفة: {p_lo:.1f} إلى {p_hi:.1f} سنوات"
                                    )
                                }
                            ],
                        }
                    }
                ]
            },
        ]

        def _opener(req, timeout_s: float):
            del req, timeout_s
            return _FakeHTTPResponse(script.pop(0))

        agent = ConversationAgent(
            self.toolbox,
            env=DUMMY_ENV,
            sessions=SessionStore(),
            http_opener=_opener,
            max_retries=0,
        )
        res = agent.chat("30 متر، 8 أشخاص، 7 ساعات، مصعد جديد، 2.5 جنيه، تكلفة 25000 جنيه")
        self.assertEqual(res.status, "ok")
        self.assertFalse(res.post_check_replaced)
        self.assertNotIn("تم حجبها", res.reply)
        self.assertIn("9 أدوار", res.reply)

    def test_14_truly_invented_numbers_still_blocked(self) -> None:
        from engineering.chatbot.conversation.agent import validate_conversational_reply

        ok1, r1 = validate_conversational_reply(
            "You will save 7777 EGP per year.",
            user_messages_text="8 persons",
            tool_results_text='{"annual_money_saved": [200.0, 1500.0]}',
        )
        self.assertFalse(ok1)
        self.assertIn("ungrounded_numbers", r1)

        ok2, r2 = validate_conversational_reply(
            "Balance factor is 0.90.",
            user_messages_text="Check balance",
            tool_results_text='{"balance_factor": 0.45}',
        )
        self.assertFalse(ok2)
        self.assertIn("ungrounded_numbers", r2)

    def test_15_deterministic_tool_fallback_returns_real_calculation_not_blocked_message(self) -> None:
        script = [
            {
                "candidates": [
                    {
                        "content": {
                            "role": "model",
                            "parts": [
                                {
                                    "functionCall": {
                                        "name": "simple_estimate",
                                        "args": {
                                            "persons": 8,
                                            "building_height_m": 30,
                                            "operating_hours_per_day": 7,
                                            "lift_status": "new",
                                            "electricity_price_per_kwh": "2.5",
                                            "system_cost": "25000",
                                            "language": "ar",
                                        },
                                    }
                                }
                            ],
                        }
                    }
                ]
            },
            {
                "candidates": [
                    {
                        "content": {
                            "role": "model",
                            "parts": [
                                {
                                    "text": "الطاقة المسترجعة هي 99999 كيلوواط/ساعة وهذا الرقم is measured."
                                }
                            ],
                        }
                    }
                ]
            },
        ]

        def _opener(req, timeout_s: float):
            del req, timeout_s
            return _FakeHTTPResponse(script.pop(0))

        agent = ConversationAgent(
            self.toolbox,
            env=DUMMY_ENV,
            sessions=SessionStore(),
            http_opener=_opener,
            max_retries=0,
        )
        res = agent.chat("30 متر، 8 أشخاص، 7 ساعات، مصعد جديد، 2.5 جنيه، 25000 جنيه")
        self.assertEqual(res.status, "ok")
        self.assertTrue(res.post_check_replaced)
        self.assertNotIn("تم حجبها", res.reply)
        self.assertNotIn("99999", res.reply)
        self.assertIn("الطاقة المسترجعة السنوية:", res.reply)
        self.assertIn("الطاقة القابلة للاستخدام:", res.reply)
        self.assertIn("جنيه مصري", res.reply)
        self.assertIn("فترة استرداد التكلفة:", res.reply)

    def test_16_web_server_serves_logo_light_png(self) -> None:
        _, port = self._start_server()
        status, headers, data = self._get_bytes(port, "/static/logo_light.png")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("content-type"), "image/png")
        self.assertEqual(headers.get("x-content-type-options"), "nosniff")
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_17_index_html_swaps_light_and_dark_logos_and_hides_model_code(self) -> None:
        html = INDEX_HTML_PATH.read_text(encoding="utf-8")
        self.assertIn("/static/logo_light.png", html)
        self.assertIn("/static/logo.png", html)
        self.assertIn("updateLogoImages", html)
        self.assertIn('id="empty-logo"', html)
        self.assertNotIn("G-180 T3", html)
        self.assertNotIn("G180T3", html)
        self.assertNotIn("G-180T3", html)

    def test_18_agent_sanitizes_model_code_in_en_and_ar_replies(self) -> None:
        opener_script = [
            {
                "candidates": [
                    {
                        "content": {
                            "role": "model",
                            "parts": [
                                {"text": "In the G-180 T3 case study and G180T3 report, no real measurements exist."}
                            ],
                        }
                    }
                ]
            },
            {
                "candidates": [
                    {
                        "content": {
                            "role": "model",
                            "parts": [
                                {"text": "في دراسة الحالة G-180 T3 وفي ملف G-180T3 لا توجد قياسات حقيقية."}
                            ],
                        }
                    }
                ]
            },
        ]

        def _opener(req, timeout_s: float):
            del req, timeout_s
            return _FakeHTTPResponse(opener_script.pop(0))

        agent = ConversationAgent(
            self.toolbox,
            env=DUMMY_ENV,
            sessions=SessionStore(),
            http_opener=_opener,
            max_retries=0,
        )
        r_en = agent.chat("Tell me about the study")
        self.assertNotIn("G-180 T3", r_en.reply)
        self.assertNotIn("G180T3", r_en.reply)
        self.assertIn("the case study", r_en.reply)

        r_ar = agent.chat("أخبرني عن الدراسة")
        self.assertNotIn("G-180 T3", r_ar.reply)
        self.assertNotIn("G-180T3", r_ar.reply)
        self.assertIn("دراسة الحالة", r_ar.reply)

    def test_19_deterministic_fallback_never_contains_model_code(self) -> None:
        script = [
            {
                "candidates": [
                    {
                        "content": {
                            "role": "model",
                            "parts": [
                                {
                                    "functionCall": {
                                        "name": "compute_case_study",
                                        "args": {"load_fraction": 0.0, "direction": "up"},
                                    }
                                }
                            ],
                        }
                    }
                ]
            },
            {
                "candidates": [
                    {
                        "content": {
                            "role": "model",
                            "parts": [{"text": "G-180 T3 gives 99999 Wh which is measured."}],
                        }
                    }
                ]
            },
        ]

        def _opener(req, timeout_s: float):
            del req, timeout_s
            return _FakeHTTPResponse(script.pop(0))

        agent = ConversationAgent(
            self.toolbox,
            env=DUMMY_ENV,
            sessions=SessionStore(),
            http_opener=_opener,
            max_retries=0,
        )
        res = agent.chat("Compute empty car up")
        self.assertTrue(res.post_check_replaced)
        self.assertNotIn("G-180 T3", res.reply)
        self.assertNotIn("G180T3", res.reply)
        self.assertIn("case study", res.reply.lower())

    def test_20_resolve_bind_host_and_port_local_and_cloud_defaults(self) -> None:
        from engineering.chatbot.web.server import resolve_bind_host_and_port

        # Local default (no PORT, no HOST) -> 127.0.0.1:8765
        self.assertEqual(resolve_bind_host_and_port({}), ("127.0.0.1", 8765, False))
        # Cloud environment (PORT set, HOST unset) -> 0.0.0.0:$PORT
        self.assertEqual(resolve_bind_host_and_port({"PORT": "10000"}), ("0.0.0.0", 10000, True))
        # Explicit HOST override honored
        self.assertEqual(
            resolve_bind_host_and_port({"PORT": "10000", "HOST": "127.0.0.1"}),
            ("127.0.0.1", 10000, True),
        )
        self.assertEqual(resolve_bind_host_and_port({"HOST": "0.0.0.0"}), ("0.0.0.0", 8765, True))

    def test_21_create_server_cloud_bind_and_missing_dotenv_safe(self) -> None:
        from engineering.chatbot.web.server import resolve_bind_host_and_port

        host, _port, allow = resolve_bind_host_and_port({"PORT": "10000"})
        self.assertEqual(host, "0.0.0.0")
        self.assertTrue(allow)
        # Bind on random port (0) with empty env (no .env required)
        srv = create_server(
            project_root=PROJECT_ROOT,
            host=host,
            port=0,
            env={},
            allow_non_loopback=allow,
        )
        try:
            self.assertGreater(srv.server_address[1], 0)
            self.assertFalse(srv.context.gemini_available())
        finally:
            srv.server_close()

    def test_22_app_py_cloud_and_internal_ports_and_proxy_routing(self) -> None:
        import app

        self.assertEqual(app.DEFAULT_CLOUD_PORT, 7860)
        self.assertEqual(app.DEFAULT_CLOUD_HOST, "0.0.0.0")
        self.assertEqual(app.INTERNAL_BACKEND_PORT, 8765)
        self.assertTrue(app._is_gradio_internal_path("/gradio_api/call"))
        self.assertTrue(app._is_gradio_internal_path("/queue/join"))
        self.assertTrue(app._is_gradio_internal_path("/heartbeat/1"))
        self.assertFalse(app._is_gradio_internal_path("/"))
        self.assertFalse(app._is_gradio_internal_path("/api/chat"))
        self.assertFalse(app._is_gradio_internal_path("/static/logo.png"))


if __name__ == "__main__":
    unittest.main()
