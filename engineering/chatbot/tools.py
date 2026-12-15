"""Deterministic calculation tool wrapping engineering/case_study/g180_t3_report_model.py.

The chatbot must never perform engineering arithmetic in free text; all
G-180 T3 gross-regeneration calculations execute here.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from engineering.case_study.g180_t3_report_model import (
    CaseStudyModelInputs,
    G180_T3_REPORTED_CASES,
    G180_T3_REPORTED_INPUTS,
    MODEL_BOUNDARY,
    MODEL_EVIDENCE_CLASS,
    MODEL_SCOPE,
    compute_equal_weight_mean_gross_regen,
    compute_trip_gross_regen,
)
from engineering.chatbot.provider import ToolSpec
from engineering.core.validation import EngineeringInputError

TOOL_NAME = "compute_g180_t3_regen"

COMPUTE_G180_T3_REGEN_SPEC = ToolSpec(
    name=TOOL_NAME,
    description=(
        "Compute deterministic gross regenerated energy (Wh) for the G-180 T3 "
        "case-study report equations (Eqs. 86-95) in single_case or equal_weight_mean mode."
    ),
    input_schema={
        "type": "object",
        "properties": {
            "mode": {"type": "string", "enum": ["single_case", "equal_weight_mean"]},
            "use_reported_g180_t3_inputs": {"type": "boolean"},
            "inputs": {
                "type": "object",
                "properties": {
                    "rated_payload_kg": {"type": "number"},
                    "empty_car_mass_kg": {"type": "number"},
                    "balance_factor": {"type": "number"},
                    "rated_speed_m_s": {"type": "number"},
                    "accel_time_s": {"type": "number"},
                    "cruise_distance_m": {"type": "number"},
                    "shaft_efficiency": {"type": "number"},
                    "regen_efficiency": {"type": "number"},
                    "gravity_m_s2": {"type": "number"},
                },
            },
            "load_fraction": {"type": "number"},
            "direction": {"type": "string", "enum": ["up", "down"]},
            "cases": {"type": "array"},
        },
        "required": ["mode"],
    },
)

_REQUIRED_INPUT_FIELDS: tuple[str, ...] = (
    "rated_payload_kg",
    "empty_car_mass_kg",
    "balance_factor",
    "rated_speed_m_s",
    "accel_time_s",
    "cruise_distance_m",
    "shaft_efficiency",
    "regen_efficiency",
    "gravity_m_s2",
)


def _error_payload(message: str) -> dict[str, Any]:
    return {
        "status": "input_error",
        "error": message,
        "gross_regen_wh": None,
        "phase_breakdown_wh": None,
        "mean_gross_regen_wh": None,
        "case_results": None,
        "evidence_class": MODEL_EVIDENCE_CLASS,
        "scope": MODEL_SCOPE,
        "boundary": MODEL_BOUNDARY,
        "assumptions_and_limitations": [],
    }


def _resolve_inputs(arguments: Mapping[str, Any]) -> CaseStudyModelInputs:
    use_reported = bool(arguments.get("use_reported_g180_t3_inputs", False))
    raw_inputs = arguments.get("inputs")
    if use_reported:
        if raw_inputs is not None:
            raise EngineeringInputError(
                "Provide either use_reported_g180_t3_inputs=True or explicit inputs, not both."
            )
        return G180_T3_REPORTED_INPUTS

    if not isinstance(raw_inputs, Mapping):
        raise EngineeringInputError(
            "Explicit inputs mapping is required when use_reported_g180_t3_inputs is False "
            "(no silent case-study defaults)."
        )
    missing = [k for k in _REQUIRED_INPUT_FIELDS if k not in raw_inputs]
    if missing:
        raise EngineeringInputError(f"Missing required model inputs: {', '.join(missing)}.")
    return CaseStudyModelInputs(**{k: raw_inputs[k] for k in _REQUIRED_INPUT_FIELDS})


def run_compute_g180_t3_regen(arguments: Mapping[str, Any]) -> dict[str, Any]:
    """Execute the deterministic G-180 T3 case-study report model."""
    try:
        mode = arguments.get("mode")
        if mode not in {"single_case", "equal_weight_mean"}:
            raise EngineeringInputError("mode must be 'single_case' or 'equal_weight_mean'.")

        inputs = _resolve_inputs(arguments)

        if mode == "single_case":
            if "load_fraction" not in arguments or "direction" not in arguments:
                raise EngineeringInputError("single_case requires load_fraction and direction.")
            res = compute_trip_gross_regen(
                inputs,
                load_fraction=arguments["load_fraction"],
                direction=arguments["direction"],
            )
            return {
                "status": "ok",
                "error": None,
                "mode": mode,
                "load_fraction": res.load_fraction,
                "direction": res.direction,
                "delta_mass_kg": res.delta_mass_kg,
                "equivalent_mass_kg": res.equivalent_mass_kg,
                "gross_regen_wh": res.gross_regen_wh,
                "phase_breakdown_wh": {
                    "accel": res.accel_regen_wh,
                    "cruise": res.cruise_regen_wh,
                    "decel": res.decel_regen_wh,
                },
                "mean_gross_regen_wh": None,
                "case_results": None,
                "evidence_class": res.evidence_class,
                "scope": res.scope,
                "boundary": res.boundary,
                "assumptions_and_limitations": list(res.assumptions_and_limitations),
            }

        raw_cases = arguments.get("cases")
        if raw_cases is None:
            if bool(arguments.get("use_reported_g180_t3_inputs", False)):
                cases_seq: Sequence[tuple[float, str]] = G180_T3_REPORTED_CASES
            else:
                raise EngineeringInputError("equal_weight_mean requires explicit cases.")
        else:
            if not isinstance(raw_cases, Sequence) or isinstance(raw_cases, (str, bytes)):
                raise EngineeringInputError("cases must be a sequence of (load_fraction, direction) pairs.")
            cases_seq = tuple((c[0], c[1]) if isinstance(c, (list, tuple)) and len(c) == 2 else c for c in raw_cases)

        mean_res = compute_equal_weight_mean_gross_regen(inputs, cases_seq)
        return {
            "status": "ok",
            "error": None,
            "mode": mode,
            "gross_regen_wh": None,
            "phase_breakdown_wh": None,
            "mean_gross_regen_wh": mean_res.mean_gross_regen_wh,
            "case_results": [
                {
                    "load_fraction": c.load_fraction,
                    "direction": c.direction,
                    "gross_regen_wh": c.gross_regen_wh,
                    "accel_regen_wh": c.accel_regen_wh,
                    "cruise_regen_wh": c.cruise_regen_wh,
                    "decel_regen_wh": c.decel_regen_wh,
                }
                for c in mean_res.case_results
            ],
            "evidence_class": mean_res.evidence_class,
            "scope": mean_res.scope,
            "boundary": mean_res.boundary,
            "assumptions_and_limitations": list(mean_res.assumptions_and_limitations),
        }
    except (EngineeringInputError, TypeError, ValueError) as exc:
        return _error_payload(str(exc))
