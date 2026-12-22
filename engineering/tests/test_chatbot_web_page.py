"""8 offline HTTP tests for the Phase E2 single-window chat web page."""

from __future__ import annotations

import http.client
import json
import re
import threading
import unittest
from pathlib import Path
from typing import Any

from engineering.chatbot.web.server import LOOPBACK_HOST, create_server

PROJECT_ROOT = Path(__file__).resolve().parents[2]
INDEX_HTML_PATH = PROJECT_ROOT / "engineering" / "chatbot" / "web" / "static" / "index.html"
DUMMY_KEY = "page-test-dummy-secret-token"
DUMMY_MODEL = "gemini-page-test-model"
DUMMY_ENV = {"GEMINI_API_KEY": DUMMY_KEY, "GEMINI_MODEL": DUMMY_MODEL}


class _FakeHTTPResponse:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    def read(self) -> bytes:
        return self._bytes

    def __enter__(self) -> _FakeHTTPResponse:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


def _make_scripted_opener(script: list[dict[str, Any]]):
    queue = list(script)

    def _opener(req, timeout_s: float):
        del req, timeout_s
        return _FakeHTTPResponse(queue.pop(0))

    return _opener


class ChatbotWebPageTests(unittest.TestCase):
    def _start_server(self, *, env: dict[str, str] | None = None, conversation_http_opener=None):
        srv = create_server(
            project_root=PROJECT_ROOT,
            host=LOOPBACK_HOST,
            port=0,
            env=env if env is not None else {},
            conversation_http_opener=conversation_http_opener,
        )
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return srv, srv.server_address[1]

    def _get_raw(self, port: int, path: str):
        conn = http.client.HTTPConnection(LOOPBACK_HOST, port, timeout=5)
        try:
            conn.request("GET", path)
            resp = conn.getresponse()
            body = resp.read().decode("utf-8")
            headers = {k.lower(): v for k, v in resp.getheaders()}
            return resp.status, headers, body
        finally:
            conn.close()

    def _post_json(self, port: int, path: str, payload: dict[str, Any]):
        conn = http.client.HTTPConnection(LOOPBACK_HOST, port, timeout=5)
        try:
            raw = json.dumps(payload).encode("utf-8")
            conn.request("POST", path, body=raw, headers={"Content-Type": "application/json"})
            resp = conn.getresponse()
            text = resp.read().decode("utf-8")
            return resp.status, text, json.loads(text)
        finally:
            conn.close()

    def test_01_root_and_index_serve_html_with_csp(self) -> None:
        _, port = self._start_server(env={})
        for path in ("/", "/index.html"):
            status, headers, body = self._get_raw(port, path)
            self.assertEqual(status, 200)
            self.assertIn("text/html", headers.get("content-type", ""))
            self.assertEqual(headers.get("x-content-type-options"), "nosniff")
            self.assertIn("default-src 'self'", headers.get("content-security-policy", ""))
            self.assertIn("<!DOCTYPE html>", body)
            self.assertIn("<title>", body)

    def test_02_no_tabs_no_provider_dropdown_no_mode_selection(self) -> None:
        html = INDEX_HTML_PATH.read_text(encoding="utf-8")
        self.assertNotIn('id="tab-chat"', html)
        self.assertNotIn('id="tab-expert"', html)
        self.assertNotIn('id="tab-simple"', html)
        self.assertNotIn('role="tablist"', html)
        self.assertNotIn('id="provider-select"', html)
        self.assertNotIn("<select", html.lower())

    def test_03_uses_no_external_urls(self) -> None:
        html = INDEX_HTML_PATH.read_text(encoding="utf-8")
        self.assertNotIn("http://", html.lower())
        self.assertNotIn("https://", html.lower())
        self.assertNotIn("//cdn", html.lower())
        self.assertIsNone(re.search(r"<script\b[^>]*\bsrc=", html, re.IGNORECASE))
        for m in re.finditer(r'<link\b[^>]*\bhref=["\']([^"\']+)["\']', html, re.IGNORECASE):
            self.assertTrue(
                m.group(1).startswith("/static/"),
                f"Unexpected non-local <link href=...>: {m.group(1)!r}",
            )

    def test_04_uses_no_innerhtml_anywhere(self) -> None:
        html = INDEX_HTML_PATH.read_text(encoding="utf-8")
        self.assertNotIn("innerhtml", html.lower())
        self.assertNotIn("outerhtml", html.lower())
        self.assertNotIn("document.write", html.lower())
        self.assertIn("textContent", html)

    def test_05_contains_chat_ui_controls_and_bilingual_auto_detect(self) -> None:
        html = INDEX_HTML_PATH.read_text(encoding="utf-8")
        self.assertIn('id="chat-log"', html)
        self.assertIn('id="chat-input"', html)
        self.assertIn('id="typing-indicator"', html)
        self.assertIn('id="btn-new-chat"', html)
        self.assertIn('id="lang-toggle"', html)
        self.assertIn('ev.key === "Enter"', html)
        self.assertIn("/api/chat", html)
        self.assertIn("session_id", html)
        self.assertIn("autoDetectLanguage", html)
        self.assertIn('"rtl"', html)
        self.assertIn("العربية", html)

    def test_06_clean_assistant_bubble_no_clutter_and_per_bubble_rtl(self) -> None:
        html = INDEX_HTML_PATH.read_text(encoding="utf-8")
        # Badges, estimate_notice, and collapsible details panels are NOT rendered in the DOM
        self.assertNotIn('document.createElement("details")', html)
        self.assertNotIn("data.badges", html)
        self.assertNotIn("data.estimate_notice", html)
        self.assertNotIn("Sources and details", html)
        self.assertNotIn("How we calculated", html)
        # Per-bubble RTL / LTR alignment for Arabic and English
        self.assertIn("applyBubbleDirection", html)
        self.assertIn('bubble.dir = "rtl"', html)
        self.assertIn('bubble.style.textAlign = "right"', html)
        self.assertIn('bubble.dir = "ltr"', html)
        self.assertIn('bubble.style.textAlign = "left"', html)

    def test_07_chat_flow_through_test_server_with_fake_provider(self) -> None:
        opener = _make_scripted_opener(
            [
                {"candidates": [{"content": {"role": "model", "parts": [{"text": "Hello! How can I help you today?"}]}}]},
                {
                    "candidates": [
                        {
                            "content": {
                                "role": "model",
                                "parts": [
                                    {"functionCall": {"name": "search_evidence", "args": {"query": "car speed"}}}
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
                                            "The G-180 T3 case-study car speed is 0.80 m/s "
                                            "(assumed, final report.pdf, PDF p. 22). This is an analytical estimate."
                                        )
                                    }
                                ],
                            }
                        }
                    ]
                },
            ]
        )
        _, port = self._start_server(env=DUMMY_ENV, conversation_http_opener=opener)

        st_html, _, html = self._get_raw(port, "/")
        self.assertEqual(st_html, 200)
        self.assertIn('id="chat-form"', html)

        st1, raw1, d1 = self._post_json(port, "/api/chat", {"message": "Hi!"})
        self.assertEqual(st1, 200)
        self.assertEqual(d1["status"], "ok")
        self.assertIn("Hello!", d1["reply"])
        self.assertTrue(d1["session_id"])
        self.assertNotIn(DUMMY_KEY, raw1)
        self.assertNotIn(DUMMY_MODEL, raw1)

        st2, raw2, d2 = self._post_json(
            port,
            "/api/chat",
            {"message": "What is the car speed?", "session_id": d1["session_id"]},
        )
        self.assertEqual(st2, 200)
        self.assertEqual(d2["status"], "ok")
        self.assertEqual(d2["session_id"], d1["session_id"])
        self.assertIn("0.80 m/s", d2["reply"])
        self.assertIn("assumed", d2["badges"])
        self.assertTrue(d2["details"]["sources"])
        self.assertTrue(d2["estimate_notice"])
        self.assertNotIn(DUMMY_KEY, raw2)

    def test_08_chat_unavailable_without_env_returns_friendly_json(self) -> None:
        _, port = self._start_server(env={})
        st, _, d = self._post_json(port, "/api/chat", {"message": "Hello"})
        self.assertEqual(st, 200)
        self.assertEqual(d["status"], "unavailable")
        self.assertIn("unavailable", d["reply"].lower())


if __name__ == "__main__":
    unittest.main()
