"""Input validation helpers; missing data is never silently coerced."""

from __future__ import annotations

import math
from typing import Mapping

from engineering.core.parameters import Parameter, ParameterStatus


class EngineeringInputError(ValueError):
    """Invalid or incomplete engineering input."""


def require_parameters(parameters: Mapping[str, Parameter], required: tuple[str, ...]) -> None:
    missing = [
        name for name in required
        if name not in parameters
        or parameters[name].status is ParameterStatus.UNKNOWN
        or parameters[name].value is None
    ]
    if missing:
        raise EngineeringInputError("Missing required parameters: " + ", ".join(missing))


def require_finite_positive(name: str, value: float, *, allow_zero: bool = False) -> None:
    if not math.isfinite(value):
        raise EngineeringInputError(f"{name} must be finite.")
    if value < 0 or (value == 0 and not allow_zero):
        qualifier = "non-negative" if allow_zero else "positive"
        raise EngineeringInputError(f"{name} must be {qualifier}.")


def require_unit_dimension(actual: str, expected: str, name: str) -> None:
    if actual != expected:
        raise EngineeringInputError(
            f"{name} has dimension {actual!r}; expected {expected!r}."
        )
