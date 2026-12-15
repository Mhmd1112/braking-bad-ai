"""Offline unit tests for engineering/chatbot/expert/engine.py."""

from __future__ import annotations

import dataclasses
import unittest

from engineering.chatbot.expert.engine import (
    EXPERT_EVIDENCE_CLASS,
    ExpertInputs,
    LoadMixEntry,
    compute_expert_analysis,
)
from engineering.core.validation import EngineeringInputError


def _g180_t3_explicit_inputs(
    *,
    price: float | None = None,
    cost: float | None = None,
) -> ExpertInputs:
    """Explicit G-180 T3 test inputs (supplied by caller, never defaults)."""
    equal_mix = tuple(
        LoadMixEntry(load_fraction=lf, direction=d, weight=0.1)
        for lf in (0.00, 0.25, 0.45, 0.75, 1.00)
        for d in ("up", "down")
    )
    return ExpertInputs(
        rated_payload_kg=630.0,
        empty_car_mass_kg=900.0,
        balance_factor=0.45,
        rated_speed_m_s=0.80,
        accel_time_s=2.5,
        cruise_distance_m=8.0,
        shaft_efficiency=0.85,
        regen_efficiency=0.90,
        gravity_m_s2=9.81,
        load_mix=equal_mix,
        trips_per_day=500.0,
        days_per_year=365.0,
        storage_charge_efficiency=0.912,
        storage_discharge_efficiency=0.912,
        electricity_price_per_kwh=price,
        currency="EGP",
        system_cost=cost,
    )


class ExpertEngineUnitTests(unittest.TestCase):
    def test_no_case_study_defaults_on_required_fields(self) -> None:
        required_names = {
            "rated_payload_kg",
            "empty_car_mass_kg",
            "balance_factor",
            "rated_speed_m_s",
            "accel_time_s",
            "cruise_distance_m",
            "shaft_efficiency",
            "regen_efficiency",
            "gravity_m_s2",
            "load_mix",
            "trips_per_day",
            "days_per_year",
            "storage_charge_efficiency",
            "storage_discharge_efficiency",
        }
        for f in dataclasses.fields(ExpertInputs):
            if f.name in required_names:
                self.assertIs(f.default, dataclasses.MISSING)
                self.assertIs(f.default_factory, dataclasses.MISSING)

    def test_reproduces_case_study_annual_chain(self) -> None:
        res = compute_expert_analysis(_g180_t3_explicit_inputs())
        self.assertAlmostEqual(res.weighted_mean_gross_wh, 2.0022, places=4)
        self.assertAlmostEqual(res.annual_gross_kwh, 365.4, places=1)
        self.assertAlmostEqual(res.annual_stored_kwh, 333.2, places=1)
        self.assertAlmostEqual(res.annual_returned_kwh, 303.9, places=1)
        self.assertIsNone(res.annual_money_saved)
        self.assertIsNone(res.simple_payback_years)
        self.assertEqual(res.evidence_class, EXPERT_EVIDENCE_CLASS)
        self.assertIn("drive DC link", res.boundary)

    def test_economics_with_price_and_cost(self) -> None:
        res = compute_expert_analysis(_g180_t3_explicit_inputs(price=2.0, cost=6078.0))
        self.assertIsNotNone(res.annual_money_saved)
        assert res.annual_money_saved is not None
        self.assertAlmostEqual(res.annual_money_saved, res.annual_returned_kwh * 2.0, places=4)
        self.assertIsNotNone(res.simple_payback_years)
        assert res.simple_payback_years is not None
        self.assertAlmostEqual(res.simple_payback_years, 6078.0 / res.annual_money_saved, places=4)

    def test_rejects_weights_not_summing_to_one(self) -> None:
        with self.assertRaisesRegex(EngineeringInputError, "sum to 1.0"):
            ExpertInputs(
                rated_payload_kg=630.0,
                empty_car_mass_kg=900.0,
                balance_factor=0.45,
                rated_speed_m_s=0.80,
                accel_time_s=2.5,
                cruise_distance_m=8.0,
                shaft_efficiency=0.85,
                regen_efficiency=0.90,
                gravity_m_s2=9.81,
                load_mix=(LoadMixEntry(0.0, "up", 0.4), LoadMixEntry(1.0, "down", 0.4)),
                trips_per_day=500.0,
                days_per_year=365.0,
                storage_charge_efficiency=0.912,
                storage_discharge_efficiency=0.912,
            )

    def test_rejects_empty_mix_and_invalid_efficiencies_and_negative_mass(self) -> None:
        with self.assertRaises(EngineeringInputError):
            ExpertInputs(
                rated_payload_kg=630.0,
                empty_car_mass_kg=900.0,
                balance_factor=0.45,
                rated_speed_m_s=0.80,
                accel_time_s=2.5,
                cruise_distance_m=8.0,
                shaft_efficiency=0.85,
                regen_efficiency=0.90,
                gravity_m_s2=9.81,
                load_mix=(),
                trips_per_day=500.0,
                days_per_year=365.0,
                storage_charge_efficiency=0.912,
                storage_discharge_efficiency=0.912,
            )

        with self.assertRaises(EngineeringInputError):
            ExpertInputs(
                rated_payload_kg=-100.0,
                empty_car_mass_kg=900.0,
                balance_factor=0.45,
                rated_speed_m_s=0.80,
                accel_time_s=2.5,
                cruise_distance_m=8.0,
                shaft_efficiency=0.85,
                regen_efficiency=0.90,
                gravity_m_s2=9.81,
                load_mix=(LoadMixEntry(0.0, "up", 1.0),),
                trips_per_day=500.0,
                days_per_year=365.0,
                storage_charge_efficiency=0.912,
                storage_discharge_efficiency=0.912,
            )

        with self.assertRaises(EngineeringInputError):
            ExpertInputs(
                rated_payload_kg=630.0,
                empty_car_mass_kg=900.0,
                balance_factor=0.45,
                rated_speed_m_s=0.80,
                accel_time_s=2.5,
                cruise_distance_m=8.0,
                shaft_efficiency=0.85,
                regen_efficiency=0.90,
                gravity_m_s2=9.81,
                load_mix=(LoadMixEntry(0.0, "up", 1.0),),
                trips_per_day=500.0,
                days_per_year=365.0,
                storage_charge_efficiency=1.2,
                storage_discharge_efficiency=0.912,
            )


if __name__ == "__main__":
    unittest.main()
