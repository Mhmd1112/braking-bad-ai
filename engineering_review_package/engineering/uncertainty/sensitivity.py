"""Simple deterministic one-at-a-time sensitivity utilities."""

from __future__ import annotations

from collections.abc import Callable, Mapping
import math


def evaluate_scenarios(
    evaluator: Callable[[Mapping[str, float]], float],
    cases: Mapping[str, Mapping[str, float]],
) -> dict[str, float]:
    """Evaluate explicitly supplied hypothetical cases; no distributions implied."""
    results: dict[str, float] = {}
    for label, inputs in cases.items():
        value = evaluator(inputs)
        if not math.isfinite(value):
            raise ValueError(f"Scenario {label!r} produced a non-finite result.")
        results[label] = value
    return results
