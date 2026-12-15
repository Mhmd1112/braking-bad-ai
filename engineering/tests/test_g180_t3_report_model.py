import ast
import dataclasses
import inspect
import json
import math
import unittest
from pathlib import Path

from engineering.case_study import (
    G180_T3_REPORTED_CASES,
    G180_T3_REPORTED_INPUTS,
    MODEL_BOUNDARY,
    MODEL_EVIDENCE_CLASS,
    MODEL_SCOPE,
    CaseStudyModelInputs,
    compute_equal_weight_mean_gross_regen,
    compute_trip_gross_regen,
)
from engineering.core.validation import EngineeringInputError


REPO_ROOT = Path(__file__).resolve().parents[2]
STAGE2D_TABLE3_PATH = REPO_ROOT / "project_manifests" / "stage2d_table3_candidates.json"


def _load_printed_table3_regen() -> dict[tuple[float, str], float]:
    """Load printed Table 3 gross regeneration values from Stage 2D candidates."""
    payload = json.loads(STAGE2D_TABLE3_PATH.read_text(encoding="utf-8"))
    by_id = {item["candidate_id"]: item["value_numeric"] for item in payload["candidates"]}
    pct_keys = [(0.00, "0pct"), (0.25, "25pct"), (0.45, "45pct"), (0.75, "75pct"), (1.00, "100pct")]
    expected: dict[tuple[float, str], float] = {}
    for fraction, key in pct_keys:
        expected[(fraction, "up")] = float(by_id[f"t3-{key}-up-regen"])
        expected[(fraction, "down")] = float(by_id[f"t3-{key}-down-regen"])
    return expected


class G180T3ReportModelTests(unittest.TestCase):
    def test_ten_cases_reproduce_printed_table3_within_0_001_wh(self):
        printed = _load_printed_table3_regen()
        self.assertEqual(len(printed), 10)

        for load_fraction, direction in G180_T3_REPORTED_CASES:
            with self.subTest(load_fraction=load_fraction, direction=direction):
                result = compute_trip_gross_regen(
                    G180_T3_REPORTED_INPUTS, load_fraction, direction
                )
                self.assertLessEqual(
                    abs(result.gross_regen_wh - printed[(load_fraction, direction)]),
                    0.001,
                )

    def test_equal_weight_mean_reproduces_2_002_wh_within_rounding(self):
        mean_result = compute_equal_weight_mean_gross_regen(
            G180_T3_REPORTED_INPUTS, G180_T3_REPORTED_CASES
        )
        self.assertEqual(len(mean_result.case_results), 10)
        self.assertEqual(round(mean_result.mean_gross_regen_wh, 3), 2.002)

    def test_result_metadata_and_unresolved_decision_log_notes(self):
        single = compute_trip_gross_regen(G180_T3_REPORTED_INPUTS, 0.45, "up")
        mean = compute_equal_weight_mean_gross_regen(
            G180_T3_REPORTED_INPUTS, G180_T3_REPORTED_CASES
        )

        for result in (single, mean):
            self.assertEqual(result.evidence_class, "calculated/model output")
            self.assertEqual(result.evidence_class, MODEL_EVIDENCE_CLASS)
            self.assertEqual(result.scope, "g180_t3_case_study_reproduction")
            self.assertEqual(result.scope, MODEL_SCOPE)
            self.assertEqual(
                result.boundary,
                "drive DC link (as stated by the report; not independently verified)",
            )
            self.assertEqual(result.boundary, MODEL_BOUNDARY)
            joined = " ".join(result.assumptions_and_limitations)
            self.assertIn("DL-02", joined)
            self.assertIn("DL-03", joined)

    def test_invalid_inputs_raise_engineering_input_error(self):
        base = dataclasses.asdict(G180_T3_REPORTED_INPUTS)
        invalid_overrides = [
            {"rated_payload_kg": -10.0},
            {"rated_payload_kg": 0.0},
            {"empty_car_mass_kg": -1.0},
            {"empty_car_mass_kg": 0.0},
            {"balance_factor": -0.01},
            {"balance_factor": 1.01},
            {"rated_speed_m_s": 0.0},
            {"rated_speed_m_s": -0.5},
            {"accel_time_s": 0.0},
            {"accel_time_s": -1.0},
            {"cruise_distance_m": -0.1},
            {"shaft_efficiency": 0.0},
            {"shaft_efficiency": -0.5},
            {"shaft_efficiency": 1.01},
            {"regen_efficiency": 0.0},
            {"regen_efficiency": 1.1},
            {"gravity_m_s2": 0.0},
            {"gravity_m_s2": -9.81},
            {"rated_payload_kg": math.nan},
            {"rated_speed_m_s": math.inf},
            {"balance_factor": True},
        ]
        for override in invalid_overrides:
            with self.subTest(override=override):
                kwargs = dict(base)
                kwargs.update(override)
                with self.assertRaises(EngineeringInputError):
                    CaseStudyModelInputs(**kwargs)

        with self.assertRaises(EngineeringInputError):
            compute_trip_gross_regen(G180_T3_REPORTED_INPUTS, -0.1, "up")
        with self.assertRaises(EngineeringInputError):
            compute_trip_gross_regen(G180_T3_REPORTED_INPUTS, 1.2, "up")
        with self.assertRaises(EngineeringInputError):
            compute_trip_gross_regen(G180_T3_REPORTED_INPUTS, 0.5, "sideways")
        with self.assertRaises(EngineeringInputError):
            compute_equal_weight_mean_gross_regen(G180_T3_REPORTED_INPUTS, [])

    def test_no_case_study_defaults_on_dataclass_or_functions(self):
        for field in dataclasses.fields(CaseStudyModelInputs):
            self.assertIs(field.default, dataclasses.MISSING, f"{field.name} must not have a default")
            self.assertIs(
                field.default_factory,
                dataclasses.MISSING,
                f"{field.name} must not have a default_factory",
            )

        for fn in (compute_trip_gross_regen, compute_equal_weight_mean_gross_regen):
            sig = inspect.signature(fn)
            for name, param in sig.parameters.items():
                self.assertIs(
                    param.default,
                    inspect.Parameter.empty,
                    f"{fn.__name__}({name}) must not have a default",
                )

    def test_module_imports_nothing_from_data_contract(self):
        for rel in (
            "engineering/case_study/__init__.py",
            "engineering/case_study/g180_t3_report_model.py",
        ):
            tree = ast.parse((REPO_ROOT / rel).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertNotIn("contracts", alias.name)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn("contracts", node.module)


if __name__ == "__main__":
    unittest.main()
