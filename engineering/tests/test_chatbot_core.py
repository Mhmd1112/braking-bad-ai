"""Offline unit tests for engineering/chatbot/ core modules."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from engineering.chatbot.cli import main as cli_main
from engineering.chatbot.knowledge import KnowledgeBase, KnowledgeItem, wrap_untrusted_evidence
from engineering.chatbot.orchestrator import ChatbotOrchestrator
from engineering.chatbot.provider import LLMResponse, MockProvider
from engineering.chatbot.tools import run_compute_g180_t3_regen

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class ChatbotCoreUnitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.kb = KnowledgeBase(PROJECT_ROOT)

    def test_knowledge_base_loads_stage3c_and_all_7_metadata_fields(self) -> None:
        self.assertEqual(len(self.kb.catalog_sources), 15)
        self.assertIn("stage3c-schneider-altivar71-catalogue-2014-04", self.kb.catalog_sources)
        self.assertIn("stage3b-alberto-sassi-gearless-catalogue-2024-01", self.kb.catalog_sources)
        self.assertGreater(len(self.kb.items), 150)

        for item in self.kb.items:
            self.assertTrue(item.source_file)
            self.assertTrue(item.sha256)
            self.assertIsNotNone(item.printed_page)
            self.assertTrue(item.evidence_class)
            self.assertNotIn(item.evidence_class.lower(), {"measured", "datasheet verified", "datasheet_verified"})
            self.assertTrue(item.review_status)
            self.assertTrue(item.boundary)

    def test_methodology_remains_separately_scoped(self) -> None:
        meth_hits = self.kb.search("50%", scope="general_methodology")
        self.assertTrue(meth_hits)
        for item in meth_hits:
            self.assertEqual(item.scope, "general_methodology")

    def test_wrap_untrusted_evidence_delimiters(self) -> None:
        item = self.kb.get_by_id("t2-payload")
        assert item is not None
        wrapped = wrap_untrusted_evidence([item])
        self.assertIn("<retrieved_evidence", wrapped)
        self.assertIn('review_status="unreviewed"', wrapped)
        self.assertIn("</retrieved_evidence>", wrapped)

    def test_tool_wrapper_single_case_and_mean_exact(self) -> None:
        single = run_compute_g180_t3_regen(
            {"mode": "single_case", "use_reported_g180_t3_inputs": True, "load_fraction": 0.0, "direction": "up"}
        )
        self.assertEqual(single["status"], "ok")
        self.assertAlmostEqual(single["gross_regen_wh"], 5.910, places=3)
        self.assertEqual(single["evidence_class"], "calculated/model output")
        self.assertIn("drive DC link", single["boundary"])

        mean_res = run_compute_g180_t3_regen(
            {"mode": "equal_weight_mean", "use_reported_g180_t3_inputs": True}
        )
        self.assertEqual(mean_res["status"], "ok")
        self.assertAlmostEqual(mean_res["mean_gross_regen_wh"], 2.0022, places=4)

    def test_tool_wrapper_rejects_missing_inputs_no_silent_defaults(self) -> None:
        err = run_compute_g180_t3_regen({"mode": "single_case", "load_fraction": 0.0, "direction": "up"})
        self.assertEqual(err["status"], "input_error")
        self.assertIn("no silent case-study defaults", err["error"])

    def test_post_check_blocks_rogue_provider_measured_claim(self) -> None:
        rogue = MockProvider(
            responder=lambda sys_p, msgs, tools: LLMResponse(
                text="The saving is measured at 48.7% and the motor is datasheet-verified.",
                provider_name="rogue-mock",
            )
        )
        orch = ChatbotOrchestrator(self.kb, rogue)
        res = orch.ask("What payload does the G-180 T3 case study use?")
        self.assertIn("NOT measured/verified", res.answer)
        self.assertIn("Guardrail notice", res.answer)

    def test_cli_single_question_mode_offline(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(["--project-root", str(PROJECT_ROOT), "--question", "What is DL-01?"])
        self.assertEqual(rc, 0)
        out = buf.getvalue()
        self.assertIn("DL-01", out)
        self.assertIn("unresolved", out.lower())


if __name__ == "__main__":
    unittest.main()
