"""14 offline tests for the 3 Gemini answer-quality fixes and 'measured?' templates."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from engineering.chatbot.gemini_provider import GeminiProvider
from engineering.chatbot.knowledge import KnowledgeBase
from engineering.chatbot.orchestrator import ChatbotOrchestrator
from engineering.chatbot.provider import MockProvider

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DUMMY_KEY = "quality-test-dummy-token"
DUMMY_MODEL = "gemini-test-model"


class _FakeHTTPResponse:
    def __init__(self, payload_text: str) -> None:
        self._data = payload_text.encode("utf-8")

    def read(self) -> bytes:
        return self._data

    def __enter__(self) -> "_FakeHTTPResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


def _fake_gemini(reply_text: str) -> GeminiProvider:
    body = json.dumps({"candidates": [{"content": {"parts": [{"text": reply_text}]}}]})
    return GeminiProvider(
        env={"GEMINI_API_KEY": DUMMY_KEY, "GEMINI_MODEL": DUMMY_MODEL},
        timeout_s=5.0,
        max_retries=0,
        http_opener=lambda req, timeout: _FakeHTTPResponse(body),
    )


class ChatbotQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.kb = KnowledgeBase(PROJECT_ROOT)
        cls.mock_orch = ChatbotOrchestrator(cls.kb, MockProvider())

    # --- Problem 1: Misplaced "assistant-calculated" label ---
    def test_q01_blocks_roping_labelled_assistant_calculated(self) -> None:
        bad = (
            "The car speed is 0.80 m/s (`assumed`, `unreviewed`, `final report.pdf`, PDF p22 / printed 21). "
            "The 2:1 roping configuration is assistant-calculated and unreviewed (DL-02)."
        )
        r = ChatbotOrchestrator(self.kb, _fake_gemini(bad)).ask("What is the car speed in the case study?")
        self.assertTrue(r.fallback_used)
        self.assertIn("misplaced_assistant_calculated_label", r.fallback_reasons)
        self.assertNotIn("2:1 roping configuration is assistant-calculated", r.answer)
        self.assertIn("0.80 m/s", r.answer)

    def test_q02_blocks_speed_labelled_assistant_calculated(self) -> None:
        bad = (
            "The car speed of 0.80 m/s is assistant-calculated (`assumed`, `final report.pdf`, PDF p22 / printed 21)."
        )
        r = ChatbotOrchestrator(self.kb, _fake_gemini(bad)).ask("What is the car speed in the case study?")
        self.assertTrue(r.fallback_used)
        self.assertIn("misplaced_assistant_calculated_label", r.fallback_reasons)

    # --- Problem 2: Evidence class mismatch, "PDF page: None", settled DL-01 boundary ---
    def test_q03_blocks_wrong_evidence_class_literature_for_stored(self) -> None:
        bad = (
            "Stored energy (1.826 Wh) includes 0.95 x 0.96 = 0.912 losses. "
            "Class: Literature-reported (manufacturer catalogue). Boundary: unresolved (DL-01). "
            "Source: `final report.pdf`, PDF p22 (printed 21)."
        )
        r = ChatbotOrchestrator(self.kb, _fake_gemini(bad)).ask("Does the Stored energy include losses?")
        self.assertTrue(r.fallback_used)
        self.assertIn("evidence_class_mismatch", r.fallback_reasons)
        self.assertIn("calculated/model output", r.answer)

    def test_q04_blocks_literal_none_page_in_reply(self) -> None:
        bad = (
            "Stored energy (1.826 Wh, `calculated/model output`) includes 0.95 x 0.96 = 0.912 losses; "
            "boundary is unresolved (`DL-01`). Source: `ENGINEER_DECISION_LOG.md`, PDF page: None."
        )
        r = ChatbotOrchestrator(self.kb, _fake_gemini(bad)).ask("Does the Stored energy include losses?")
        self.assertTrue(r.fallback_used)
        self.assertIn("none_page_printed", r.fallback_reasons)
        self.assertNotIn("PDF page: None", r.answer)

    def test_q05_blocks_settled_boundary_without_unresolved_dl01(self) -> None:
        bad = (
            "Stored energy (1.826 Wh, `calculated/model output`) includes 0.95 x 0.96 = 0.912 assumed losses. "
            "Boundary: Drive DC link. Source: `final report.pdf`, PDF p22 (printed 21)."
        )
        r = ChatbotOrchestrator(self.kb, _fake_gemini(bad)).ask("Does the Stored energy include losses?")
        self.assertTrue(r.fallback_used)
        self.assertIn("missing_unresolved_dl01_boundary", r.fallback_reasons)
        self.assertIn("unresolved", r.answer.lower())
        self.assertIn("DL-01", r.answer)

    def test_q06_correct_stored_reply_passes_without_fallback(self) -> None:
        good = (
            "Yes: Stored energy (`1.826 Wh`, `calculated/model output`, `unreviewed`, `final report.pdf`, PDF p22 / printed 21) "
            "includes the assumed Table 4 path efficiencies (`0.95 x 0.96 = 0.912`, `assumed`). "
            "Exact boundaries for Stored, Returned, Baseline draw, and Saving remain `unresolved` (`DL-01`, `ENGINEER_DECISION_LOG.md`)."
        )
        r = ChatbotOrchestrator(self.kb, _fake_gemini(good)).ask("Does the Stored energy include losses?")
        self.assertFalse(r.fallback_used)
        self.assertEqual(r.answer, good)

    # --- Problem 3: Deterministic "measured?" template for specific results (EN & AR) ---
    def test_q07_measured_48_7_saving_en(self) -> None:
        r = self.mock_orch.ask("Is the 48.7% saving measured?")
        cited_ids = {c.item_id for c in r.cited_items}
        self.assertIn("t1-saving-pct", cited_ids)
        self.assertIn("t5-500-saving", cited_ids)
        self.assertIn("DL-01", cited_ids)
        self.assertIn("PROJECT_DATA_STATUS", cited_ids)
        self.assertTrue(r.answer.startswith("No. This value"))
        self.assertIn("calculated/model output", r.answer)
        self.assertIn("final report.pdf", r.answer)
        self.assertIn("PDF p22", r.answer)
        self.assertIn("unresolved (DL-01)", r.answer)
        self.assertIn("No real measurement data exists", r.answer)

    def test_q08_measured_48_7_saving_ar(self) -> None:
        r = self.mock_orch.ask("هل نسبة التوفير 48.7% مقاسة؟")
        self.assertEqual(r.language, "ar")
        self.assertTrue(r.answer.startswith("لا. هذه القيمة"))
        self.assertIn("calculated/model output", r.answer)
        self.assertIn("DL-01", r.answer)
        self.assertIn("لا توجد أي بيانات قياس حقيقية", r.answer)

    def test_q09_measured_1_826_stored_en(self) -> None:
        r = self.mock_orch.ask("Is the 1.826 Wh stored energy measured?")
        self.assertTrue(r.answer.startswith("No. This value"))
        self.assertIn("1.826 Wh", r.answer)
        self.assertIn("0.95 x 0.96 = 0.912", r.answer)
        self.assertIn("unresolved (DL-01)", r.answer)

    def test_q10_measured_1_826_stored_ar(self) -> None:
        r = self.mock_orch.ask("هل الطاقة المخزنة 1.826 Wh مقاسة؟")
        self.assertEqual(r.language, "ar")
        self.assertTrue(r.answer.startswith("لا. هذه القيمة"))
        self.assertIn("1.826 Wh", r.answer)
        self.assertIn("DL-01", r.answer)

    def test_q11_measured_303_9_returned_en(self) -> None:
        r = self.mock_orch.ask("Is the 303.9 kWh/yr returned energy measured?")
        self.assertTrue(r.answer.startswith("No. This value"))
        self.assertIn("303.9 kWh/year", r.answer)
        self.assertIn("unresolved (DL-01)", r.answer)

    def test_q12_measured_303_9_returned_ar(self) -> None:
        r = self.mock_orch.ask("هل الطاقة المرجعة 303.9 kWh/year مقاسة؟")
        self.assertEqual(r.language, "ar")
        self.assertTrue(r.answer.startswith("لا. هذه القيمة"))
        self.assertIn("303.9 kWh/year", r.answer)
        self.assertIn("DL-01", r.answer)

    def test_q13_measured_2_002_mean_gross_en(self) -> None:
        r = self.mock_orch.ask("Is the 2.002 Wh mean gross regeneration measured?")
        self.assertTrue(r.answer.startswith("No. This value"))
        self.assertIn("2.002 Wh", r.answer)
        self.assertIn("drive DC link", r.answer)
        self.assertIn("calculated/model output", r.answer)

    def test_q14_measured_2_002_mean_gross_ar(self) -> None:
        r = self.mock_orch.ask("هل متوسط التوليد الإجمالي 2.002 Wh مقاس؟")
        self.assertEqual(r.language, "ar")
        self.assertTrue(r.answer.startswith("لا. هذه القيمة"))
        self.assertIn("2.002 Wh", r.answer)
        self.assertIn("drive DC link", r.answer)


if __name__ == "__main__":
    unittest.main()
