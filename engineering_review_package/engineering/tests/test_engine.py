import unittest

from engineering.core.parameters import Parameter, ParameterStatus
from engineering.core.provenance import Provenance
from engineering.core.units import convert, normalize
from engineering.core.validation import EngineeringInputError, require_parameters
from engineering.mechanical.elevator_kinematics import (
    constant_acceleration, constant_speed_time, travel_distance,
)
from engineering.mechanical.gravitational_energy import gravitational_energy_change
from engineering.scenarios.scenario_manager import Scenario, ScenarioManager
from engineering.uncertainty.sensitivity import evaluate_scenarios


class UnitTests(unittest.TestCase):
    def test_explicit_conversions(self):
        self.assertAlmostEqual(convert(630, "kg", "g"), 630000)
        self.assertAlmostEqual(convert(36, "km/h", "m/s"), 10)
        self.assertAlmostEqual(convert(1, "kWh", "J"), 3_600_000)

    def test_normalize_preserves_original(self):
        q = normalize(120, "cm")
        self.assertEqual((q.original_value, q.original_unit), (120, "cm"))
        self.assertAlmostEqual(q.si_value, 1.2)
        self.assertEqual(q.si_unit, "m")

    def test_reject_unknown_or_incompatible_unit(self):
        with self.assertRaises(ValueError):
            convert(1, "furlong", "m")
        with self.assertRaises(ValueError):
            convert(1, "kg", "m")


class MechanicalTests(unittest.TestCase):
    def test_gravitational_energy_reference(self):
        # Independent arithmetic: 1000 kg * 9.80665 m/s² * 10 m = 98,066.5 J.
        result = gravitational_energy_change(1000, 10)
        self.assertAlmostEqual(result.delta_energy_j, 98066.5)

    def test_gravity_energy_signs(self):
        self.assertGreater(gravitational_energy_change(630, 12).delta_energy_j, 0)
        self.assertLess(gravitational_energy_change(630, -12).delta_energy_j, 0)
        self.assertEqual(gravitational_energy_change(630, 0).delta_energy_j, 0)

    def test_kinematics(self):
        self.assertAlmostEqual(travel_distance(2, 5), 10)
        self.assertAlmostEqual(constant_speed_time(10, 2), 5)
        # Independent reference: x=0*4+0.5*0.5*16=4 m; vf=2 m/s.
        result = constant_acceleration(0, 0.5, 4)
        self.assertAlmostEqual(result.displacement_m, 4)
        self.assertAlmostEqual(result.final_velocity_m_s, 2)

    def test_invalid_inputs(self):
        for fn, args in (
            (gravitational_energy_change, (-1, 3)),
            (travel_distance, (2, -1)),
            (constant_speed_time, (4, 0)),
            (constant_acceleration, (0, 1, -2)),
        ):
            with self.subTest(fn=fn.__name__), self.assertRaises(ValueError):
                fn(*args)


class DataAndScenarioTests(unittest.TestCase):
    def test_missing_not_zero(self):
        unknown = Parameter(
            "payload", None, Provenance(source="not supplied"), ParameterStatus.UNKNOWN
        )
        with self.assertRaises(EngineeringInputError):
            require_parameters({"payload": unknown}, ("payload",))

    def test_parameter_validation(self):
        with self.assertRaises(ValueError):
            Parameter("bad", None, Provenance(source=""), ParameterStatus.USER_SUPPLIED)

    def test_scenario_comparison_preserves_inputs_and_results(self):
        manager = ScenarioManager()
        low, high = Scenario("low"), Scenario("high")
        low.add_input(Parameter(
            "mass", normalize(500, "kg"),
            Provenance(source="user scenario", user_confirmed=True),
            ParameterStatus.USER_SUPPLIED,
        ))
        low.record_result("ideal_energy", 49033.25, "J", "m*g*dh")
        high.record_result("ideal_energy", 98066.5, "J", "m*g*dh")
        manager.add(low)
        manager.add(high)
        self.assertEqual(manager.get("low").inputs["mass"].value.si_value, 500)
        self.assertEqual(set(manager.compare("ideal_energy")), {"low", "high"})

    def test_sensitivity_cases_are_explicit_and_deterministic(self):
        cases = {"low": {"m": 100}, "high": {"m": 200}}
        result = evaluate_scenarios(
            lambda x: x["m"] * 9.80665 * 2, cases
        )
        self.assertAlmostEqual(result["low"], 1961.33)
        self.assertAlmostEqual(result["high"], 3922.66)


if __name__ == "__main__":
    unittest.main()
