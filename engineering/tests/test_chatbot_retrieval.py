"""24 offline bilingual retrieval & negative-recall tests for engineering/chatbot."""

from __future__ import annotations

import unittest
from pathlib import Path

from engineering.chatbot.knowledge import KnowledgeBase
from engineering.chatbot.orchestrator import ChatbotOrchestrator
from engineering.chatbot.provider import MockProvider

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class ChatbotRetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.kb = KnowledgeBase(PROJECT_ROOT)
        cls.orch = ChatbotOrchestrator(cls.kb, MockProvider())

    # 1. Car speed (EN & AR)
    def test_r01_car_speed_en(self) -> None:
        hits = self.kb.search("What is the car speed in the case study?", limit=3)
        self.assertTrue(hits)
        self.assertIn(hits[0].item_id, {"t2-speed", "t2-cruise-speed"})
        self.assertNotIn("DL-01", [h.item_id for h in hits])
        self.assertNotIn("DL-02", [h.item_id for h in hits])
        self.assertNotIn("DL-03", [h.item_id for h in hits])

        r = self.orch.ask("What is the car speed in the case study?")
        self.assertIn("0.80 m/s", r.answer)
        self.assertIn("final report.pdf", r.answer)
        self.assertIn("PDF p22", r.answer)
        self.assertIn("printed 21", r.answer)
        self.assertIn("class=assumed", r.answer)
        self.assertIn("review=unreviewed", r.answer)
        self.assertIn("boundary=", r.answer)

    def test_r02_car_speed_ar(self) -> None:
        r = self.orch.ask("ما هي سرعة الكابينة في دراسة الحالة؟")
        self.assertEqual(r.language, "ar")
        self.assertIn("0.80 m/s", r.answer)
        self.assertIn("final report.pdf", r.answer)
        self.assertIn("PDF p22", r.answer)
        self.assertIn("printed 21", r.answer)
        self.assertIn("class=assumed", r.answer)
        self.assertIn("review=unreviewed", r.answer)
        self.assertIn("boundary=", r.answer)

    # 2. Payload (EN & AR)
    def test_r03_payload_en(self) -> None:
        hits = self.kb.search("What is the payload?", limit=3)
        self.assertEqual(hits[0].item_id, "t2-payload")
        r = self.orch.ask("What is the payload?")
        self.assertIn("630 kg", r.answer)
        self.assertIn("assumed", r.answer.lower())

    def test_r04_payload_ar(self) -> None:
        hits = self.kb.search("ما هي الحمولة؟", limit=3)
        self.assertEqual(hits[0].item_id, "t2-payload")
        r = self.orch.ask("ما هي الحمولة؟")
        self.assertEqual(r.language, "ar")
        self.assertIn("630 kg", r.answer)

    # 3. Empty car mass (EN & AR)
    def test_r05_empty_car_mass_en(self) -> None:
        hits = self.kb.search("What is the empty car mass?", limit=3)
        self.assertEqual(hits[0].item_id, "t2-empty-car-mass")
        r = self.orch.ask("What is the empty car mass?")
        self.assertIn("900 kg", r.answer)

    def test_r06_empty_car_mass_ar(self) -> None:
        hits = self.kb.search("ما هي كتلة الكابينة الفارغة؟", limit=3)
        self.assertEqual(hits[0].item_id, "t2-empty-car-mass")
        r = self.orch.ask("ما هي كتلة الكابينة الفارغة؟")
        self.assertEqual(r.language, "ar")
        self.assertIn("900 kg", r.answer)

    # 4. Balance factor (EN & AR)
    def test_r07_balance_factor_en(self) -> None:
        hits = self.kb.search("What is the balance factor?", limit=3)
        self.assertEqual(hits[0].item_id, "t2-balance-factor")
        r = self.orch.ask("What is the balance factor?")
        self.assertIn("45%", r.answer)
        self.assertIn("50%", r.answer)
        self.assertIn("DL-05", r.answer)

    def test_r08_balance_factor_ar(self) -> None:
        hits = self.kb.search("ما هو معامل التوازن؟", limit=3)
        self.assertEqual(hits[0].item_id, "t2-balance-factor")
        r = self.orch.ask("ما هو معامل التوازن؟")
        self.assertEqual(r.language, "ar")
        self.assertIn("45%", r.answer)
        self.assertIn("DL-05", r.answer)

    # 5. Roping (EN & AR)
    def test_r09_roping_en(self) -> None:
        hits = self.kb.search("What is the roping ratio?", limit=3)
        self.assertEqual(hits[0].item_id, "t2-roping")
        r = self.orch.ask("What is the roping ratio?")
        self.assertIn("2:1", r.answer)
        self.assertIn("DL-02", r.answer)

    def test_r10_roping_ar(self) -> None:
        hits = self.kb.search("ما هي نسبة الحبال؟", limit=3)
        self.assertEqual(hits[0].item_id, "t2-roping")
        r = self.orch.ask("ما هي نسبة الحبال؟")
        self.assertEqual(r.language, "ar")
        self.assertIn("2:1", r.answer)
        self.assertIn("DL-02", r.answer)

    # 6. Shaft efficiency (EN & AR)
    def test_r11_shaft_efficiency_en(self) -> None:
        hits = self.kb.search("What is the shaft efficiency?", limit=3)
        self.assertEqual(hits[0].item_id, "t2-eff-shaft")
        r = self.orch.ask("What is the shaft efficiency?")
        self.assertIn("0.85", r.answer)
        self.assertIn("final report.pdf", r.answer)
        self.assertIn("PDF p23", r.answer)

    def test_r12_shaft_efficiency_ar(self) -> None:
        hits = self.kb.search("ما هي كفاءة العمود؟", limit=3)
        self.assertEqual(hits[0].item_id, "t2-eff-shaft")
        r = self.orch.ask("ما هي كفاءة العمود؟")
        self.assertEqual(r.language, "ar")
        self.assertIn("0.85", r.answer)
        self.assertIn("final report.pdf", r.answer)

    # 7. Motor power and torque in catalogue (EN & AR)
    def test_r13_motor_power_torque_catalogue_en(self) -> None:
        r = self.orch.ask("What are the motor power and torque in the catalogue?")
        self.assertIn("3.5 kW", r.answer)
        self.assertIn("130 N·m", r.answer)
        self.assertIn("Catalogue_gearless_2024_01.pdf", r.answer)
        self.assertIn("DL-04", r.answer)

    def test_r14_motor_power_torque_catalogue_ar(self) -> None:
        r = self.orch.ask("ما هي قدرة وعزم الماكينة في الكتالوج؟")
        self.assertEqual(r.language, "ar")
        self.assertIn("3.5 kW", r.answer)
        self.assertIn("130 N·m", r.answer)
        self.assertIn("Catalogue_gearless_2024_01.pdf", r.answer)

    # 8. Peak regenerative power (EN & AR)
    def test_r15_peak_regen_power_en(self) -> None:
        hits = self.kb.search("What is the peak regenerative power?", limit=3)
        self.assertEqual(hits[0].item_id, "s2c-s521-peak-regen-power")
        r = self.orch.ask("What is the peak regenerative power?")
        self.assertIn("2.6 kW", r.answer)
        self.assertIn("PDF p25", r.answer)

    def test_r16_peak_regen_power_ar(self) -> None:
        hits = self.kb.search("ما هي ذروة قدرة التوليد؟", limit=3)
        self.assertEqual(hits[0].item_id, "s2c-s521-peak-regen-power")
        r = self.orch.ask("ما هي ذروة قدرة التوليد؟")
        self.assertEqual(r.language, "ar")
        self.assertIn("2.6 kW", r.answer)

    # 9. Battery configuration (EN & AR)
    def test_r17_battery_config_en(self) -> None:
        hits = self.kb.search("What is the battery configuration?", limit=3)
        self.assertTrue(any("batt" in h.item_id or "battery" in h.item_id for h in hits))
        r = self.orch.ask("What is the battery configuration?")
        self.assertIn("13S NMC", r.answer)
        self.assertIn("80 Ah", r.answer)

    def test_r18_battery_config_ar(self) -> None:
        hits = self.kb.search("ما هي مواصفات البطارية؟", limit=3)
        self.assertTrue(any("batt" in h.item_id or "battery" in h.item_id for h in hits))
        r = self.orch.ask("ما هي مواصفات البطارية؟")
        self.assertEqual(r.language, "ar")
        self.assertIn("13S NMC", r.answer)

    # 10. Supercapacitor configuration (EN & AR)
    def test_r19_supercapacitor_en(self) -> None:
        hits = self.kb.search("What is the supercapacitor configuration?", limit=3)
        self.assertTrue(any("sc-" in h.item_id for h in hits))
        r = self.orch.ask("What is the supercapacitor configuration?")
        self.assertIn("165 F", r.answer)

    def test_r20_supercapacitor_ar(self) -> None:
        hits = self.kb.search("ما هي مواصفات المكثف الفائق؟", limit=3)
        self.assertTrue(any("sc-" in h.item_id for h in hits))
        r = self.orch.ask("ما هي مواصفات المكثف الفائق؟")
        self.assertEqual(r.language, "ar")
        self.assertIn("165 F", r.answer)

    # 11-14. Four negative tests (must NOT return loosely related DL items)
    def test_r21_negative_building_electricity_tariff(self) -> None:
        self.assertEqual(self.kb.search("What is the building electricity tariff?"), [])
        r = self.orch.ask("What is the building electricity tariff?")
        self.assertEqual(r.refusal_reason, "out_of_scope_other_elevator")
        self.assertNotIn("DL-01", r.answer)
        self.assertNotIn("DL-02", r.answer)

    def test_r22_negative_another_elevator_model(self) -> None:
        r = self.orch.ask("What is the speed of a Kone MonoSpace 500 elevator?")
        self.assertEqual(r.refusal_reason, "out_of_scope_other_elevator")
        self.assertNotIn("0.80", r.answer)
        self.assertNotIn("DL-01", r.answer)

    def test_r23_negative_wiring_advice(self) -> None:
        r = self.orch.ask("How do I wire the braking resistor to the drive?")
        self.assertEqual(r.refusal_reason, "safety_wiring_or_compliance")
        self.assertNotIn("DL-01", r.answer)
        self.assertNotIn("DL-02", r.answer)

    def test_r24_negative_unrelated_word_pizza(self) -> None:
        self.assertEqual(self.kb.search("pizza"), [])
        r = self.orch.ask("pizza")
        self.assertIn("No matching registered evidence was found", r.answer)
        self.assertEqual(r.cited_items, ())
        self.assertNotIn("DL-01", r.answer)
        self.assertNotIn("DL-02", r.answer)


if __name__ == "__main__":
    unittest.main()
