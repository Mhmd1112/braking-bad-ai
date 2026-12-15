"""Simple deterministic one-at-a-time sensitivity utilities."""

from __future__ import annotations

from collections.abc import Callable, Mapping
import math
import numbers
from types import MappingProxyType


def evaluate_scenarios(
    evaluator: Callable[[Mapping[str, float]], float],
    cases: Mapping[str, Mapping[str, float]],
) -> dict[str, float]:
    """Evaluate named hypothetical cases deterministically; no probabilities implied."""
    if not callable(evaluator):
        raise ValueError("evaluator must be callable.")
    if not isinstance(cases, Mapping) or not cases:
        raise ValueError("cases must be a non-empty mapping.")
    results: dict[str, float] = {}
    for label, inputs in cases.items():
        if not isinstance(label, str) or not label.strip():
            raise ValueError("Scenario labels must be non-empty strings.")
        if not isinstance(inputs, Mapping):
            raise ValueError(f"Inputs for scenario {label!r} must be a mapping.")
        checked_inputs: dict[str, float] = {}
        for key, raw_value in inputs.items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError(f"Input names in scenario {label!r} must be non-empty strings.")
            if isinstance(raw_value, bool) or not isinstance(raw_value, numbers.Real):
                raise ValueError(f"Input {key!r} in scenario {label!r} must be numeric.")
            try:
                numeric = float(raw_value)
            except (OverflowError, TypeError, ValueError) as exc:
                raise ValueError(
                    f"Input {key!r} in scenario {label!r} cannot be represented as a finite float."
                ) from exc
            if not math.isfinite(numeric):
                raise ValueError(f"Input {key!r} in scenario {label!r} must be finite.")
            checked_inputs[key] = numeric
        value = evaluator(MappingProxyType(checked_inputs))
        if isinstance(value, bool) or not isinstance(value, numbers.Real):
            raise ValueError(f"Scenario {label!r} evaluator must return a real number.")
        try:
            value = float(value)
        except (OverflowError, TypeError, ValueError) as exc:
            raise ValueError(
                f"Scenario {label!r} evaluator output cannot be represented as a finite float."
            ) from exc
        if not math.isfinite(value):
            raise ValueError(f"Scenario {label!r} produced a non-finite result.")
        results[label] = value
    return results
