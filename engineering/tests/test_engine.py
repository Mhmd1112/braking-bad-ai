import unittest
from dataclasses import FrozenInstanceError

from engineering.core.parameters import Parameter, ParameterStatus
from engineering.core.provenance import Provenance
from engineering.core.units import Quantity, SI_UNITS, UNITS, convert, normalize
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

    def test_rejects_nan_infinity_bool_and_non_numeric_values(self):
        for value in (float("nan"), float("inf"), -float("inf"), True, "2"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                normalize(value, "m")
        with self.assertRaises(ValueError):
            convert(float("nan"), "m", "cm")

    def test_conversion_overflow_and_underflow(self):
        with self.assertRaises(ValueError):
            convert(1e308, "kWh", "J")
        with self.assertRaises(ValueError):
            convert(5e-324, "g", "kg")
        with self.assertRaises(ValueError):
            normalize(1e308, "kWh")
        with self.assertRaises(ValueError):
            normalize(10**10000, "m")

    def test_unit_registry_is_read_only_and_behavior_is_preserved(self):
        self.assertAlmostEqual(convert(36, "km/h", "m/s"), 10)
        with self.assertRaises(TypeError):
            UNITS["m"] = UNITS["km"]
        with self.assertRaises(TypeError):
            del UNITS["kg"]
        with self.assertRaises(FrozenInstanceError):
            UNITS["m"].dimension = "time"
        with self.assertRaises(TypeError):
            SI_UNITS["length"] = "km"
        self.assertAlmostEqual(convert(36, "km/h", "m/s"), 10)

    def test_quantity_rejects_inconsistent_si_metadata(self):
        with self.assertRaises(ValueError):
            Quantity(100, "cm", 100, "m", "length")
        with self.assertRaises(ValueError):
            Quantity(1, "kg", 1, "m", "length")
        with self.assertRaises(ValueError):
            Quantity(1, "kg", 2, "kg", "mass")

    def test_absolute_temperature_and_temperature_differences_are_distinct(self):
        self.assertAlmostEqual(convert(0, "degC", "K"), 273.15)
        self.assertAlmostEqual(convert(-273.15, "degC", "K"), 0)
        self.assertAlmostEqual(convert(25, "delta_degC", "delta_K"), 25)
        with self.assertRaises(ValueError):
            convert(10, "degC", "delta_K")
        with self.assertRaises(ValueError):
            convert(-274, "degC", "K")
        with self.assertRaises(ValueError):
            normalize(-1, "K")

    def test_absolute_temperature_round_trip_and_delta_negative(self):
        self.assertAlmostEqual(convert(convert(21.5, "degC", "K"), "K", "degC"), 21.5)
        self.assertEqual(convert(-5, "delta_degC", "delta_K"), -5)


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
        with self.assertRaises(ValueError):
            gravitational_energy_change(10**10000, 1)

    def test_zero_cases_and_tiny_speed(self):
        self.assertEqual(travel_distance(0, 0), 0)
        self.assertEqual(constant_speed_time(0, 0), 0)
        self.assertEqual(constant_speed_time(0, 1e-300), 0)
        with self.assertRaises(ValueError):
            constant_speed_time(1, 1e-320)
        with self.assertRaises(ValueError):
            constant_speed_time(1, 0)
        self.assertEqual(constant_acceleration(3, -2, 0).displacement_m, 0)
        with self.assertRaises(ValueError):
            constant_acceleration(float("inf"), 0, 1)
        with self.assertRaises(ValueError):
            travel_distance(1e308, 1e308)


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
        with self.assertRaises(ValueError):
            Provenance(source="  ")

    def test_parameter_provenance_and_quantity_are_immutable_in_scenario(self):
        parameter = Parameter(
            "mass", normalize(100, "kg"),
            Provenance(source="user supplied", note="scenario input"),
            ParameterStatus.USER_SUPPLIED,
        )
        scenario = Scenario("parameter immutability")
        scenario.add_input(parameter)
        # Retained external references cannot mutate the value or provenance.
        with self.assertRaises(FrozenInstanceError):
            parameter.name = "changed"
        with self.assertRaises(FrozenInstanceError):
            parameter.provenance.source = "different source"
        with self.assertRaises(FrozenInstanceError):
            parameter.value.si_value = 0
        self.assertEqual(scenario.inputs["mass"].value.si_value, 100)
        self.assertEqual(scenario.inputs["mass"].provenance.source, "user supplied")

    def test_uncertainty_validation(self):
        with self.assertRaises(ValueError):
            Provenance(source="manual", uncertainty=normalize(-1, "kg"))
        with self.assertRaises(ValueError):
            Parameter(
                "height", normalize(2, "m"),
                Provenance(source="survey", uncertainty=normalize(1, "kg")),
                ParameterStatus.MEASURED,
            )
        with self.assertRaises(ValueError):
            Parameter(
                "unknown", None,
                Provenance(source="not provided", uncertainty=normalize(1, "m")),
                ParameterStatus.UNKNOWN,
            )


    def test_scenario_comparison_preserves_inputs_and_results(self):
        manager = ScenarioManager()
        low, high = Scenario("low"), Scenario("high")
        low.add_input(Parameter(
            "mass", normalize(500, "kg"),
            Provenance(source="user scenario", user_confirmed=True),
            ParameterStatus.USER_SUPPLIED,
        ))
        low.record_result(
            "ideal_energy", 49033.25, "J", "m*g*dh",
            result_type="ideal_gravitational_potential_energy_change",
        )
        high.record_result(
            "ideal_energy", 98066.5, "J", "m*g*dh",
            result_type="ideal_gravitational_potential_energy_change",
        )
        manager.add(low)
        manager.add(high)
        self.assertEqual(manager.get("low").inputs["mass"].value.si_value, 500)
        self.assertEqual(set(manager.compare("ideal_energy")), {"low", "high"})
        self.assertEqual(manager.compare("ideal_energy")["low"]["comparison_unit"], "J")
        with self.assertRaises(ValueError):
            low.record_result("ideal_energy", 1, "J", "duplicate must not overwrite",
                              result_type="ideal_gravitational_potential_energy_change")
        with self.assertRaises(ValueError):
            low.record_result("bad", float("nan"), "J", "invalid result")
        with self.assertRaises(ValueError):
            low.record_result("untyped", 2, "J", "new record needs semantic type")
        with self.assertRaises(ValueError):
            low.record_result("padded_type", 2, "J", "type must be exact",
                              result_type=" energy ")
        with self.assertRaises(ValueError):
            low.add_input(low.inputs["mass"])

    def test_scenario_comparison_rejects_incompatible_units(self):
        manager = ScenarioManager()
        energy, distance = Scenario("energy"), Scenario("distance")
        energy.record_result("value", 3, "J", "test", result_type="energy")
        distance.record_result("value", 3, "m", "test", result_type="distance")
        manager.add(energy)
        manager.add(distance)
        with self.assertRaises(ValueError):
            manager.compare("value")
        with self.assertRaises(ValueError):
            manager.add(Scenario("energy"))
        equivalent = Scenario("equivalent energy")
        equivalent.record_result(
            "value", 3 / 3_600_000, "kWh", "same energy in another unit",
            result_type="energy",
        )
        energy_manager = ScenarioManager()
        energy_manager.add(energy)
        energy_manager.add(equivalent)
        compared = energy_manager.compare("value")
        self.assertAlmostEqual(compared["energy"]["comparison_value"], 3)
        self.assertAlmostEqual(compared["equivalent energy"]["comparison_value"], 3)

    def test_scenario_views_are_read_only_and_constructor_inputs_are_copied(self):
        parameter = Parameter(
            "mass", normalize(10, "kg"), Provenance(source="user"),
            ParameterStatus.USER_SUPPLIED,
        )
        source_inputs = {"mass": parameter}
        scenario = Scenario("immutable", inputs=source_inputs)
        source_inputs.clear()
        self.assertIn("mass", scenario.inputs)
        with self.assertRaises(TypeError):
            scenario.inputs["other"] = parameter
        scenario.record_result("energy", 3, "J", "test", result_type="energy")
        with self.assertRaises(TypeError):
            scenario.results["other"] = scenario.results["energy"]
        with self.assertRaises(TypeError):
            scenario.results["energy"]["si_value"] = 0
        with self.assertRaises(AttributeError):
            scenario.name = "renamed"
        manager = ScenarioManager()
        manager.add(scenario)
        comparison = manager.compare("energy")
        with self.assertRaises(TypeError):
            comparison["other"] = comparison["immutable"]
        with self.assertRaises(TypeError):
            comparison["immutable"]["comparison_value"] = 0

    def test_comparison_rejects_semantic_mismatch_and_missing_type(self):
        one, two = Scenario("one"), Scenario("two")
        one.record_result("reading", 3, "J", "same dimension, one meaning",
                          result_type="potential_energy_change")
        two.record_result("reading", 3, "J", "same dimension, other meaning",
                          result_type="electrical_energy_at_grid")
        manager = ScenarioManager()
        manager.add(one)
        manager.add(two)
        with self.assertRaises(ValueError):
            manager.compare("reading")

        legacy = Scenario(
            "legacy",
            results={"reading": {"value": 3, "unit": "J", "equation": "legacy result"}},
        )
        self.assertEqual(legacy.results["reading"]["value"], 3)
        self.assertIsNone(legacy.results["reading"]["result_type"])
        legacy_manager = ScenarioManager()
        legacy_manager.add(legacy)
        with self.assertRaises(ValueError):
            legacy_manager.compare("reading")

    def test_scenario_and_result_identifiers_reject_surrounding_whitespace(self):
        with self.assertRaises(ValueError):
            Scenario(" lift ")
        scenario = Scenario("lift")
        with self.assertRaises(ValueError):
            scenario.record_result(" energy ", 1, "J", "test", result_type="energy")
        with self.assertRaises(ValueError):
            Scenario("initial results", results={
                " result ": {"value": 1, "unit": "J", "equation": "legacy"}
            })
        manager = ScenarioManager()
        manager.add(scenario)
        with self.assertRaises(ValueError):
            manager.get(" lift")
        with self.assertRaises(ValueError):
            manager.compare("energy ")

    def test_sensitivity_rejects_invalid_labels_mappings_inputs_and_outputs(self):
        with self.assertRaises(ValueError):
            evaluate_scenarios(None, {"case": {}})
        with self.assertRaises(ValueError):
            evaluate_scenarios(lambda x: 1, {" ": {}})
        with self.assertRaises(ValueError):
            evaluate_scenarios(lambda x: 1, {"case": []})
        for invalid in (float("nan"), float("inf"), True, "1"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                evaluate_scenarios(lambda x: 1, {"case": {"mass": invalid}})
        with self.assertRaises(ValueError):
            evaluate_scenarios(lambda x: 1, {"case": {"mass": 10**10000}})
        for invalid_output in (float("nan"), float("inf"), True, "1"):
            with self.subTest(invalid_output=invalid_output), self.assertRaises(ValueError):
                evaluate_scenarios(lambda x: invalid_output, {"case": {}})
        with self.assertRaises(ValueError):
            evaluate_scenarios(lambda x: 10**10000, {"case": {}})

    def test_sensitivity_input_mapping_is_read_only(self):
        with self.assertRaises((TypeError, AttributeError)):
            evaluate_scenarios(lambda values: values.__setitem__("x", 2) or 1,
                               {"case": {"x": 1}})

    def test_sensitivity_cases_are_explicit_and_deterministic(self):
        cases = {"low": {"m": 100}, "high": {"m": 200}}
        result = evaluate_scenarios(
            lambda x: x["m"] * 9.80665 * 2, cases
        )
        self.assertAlmostEqual(result["low"], 1961.33)
        self.assertAlmostEqual(result["high"], 3922.66)


if __name__ == "__main__":
    unittest.main()
