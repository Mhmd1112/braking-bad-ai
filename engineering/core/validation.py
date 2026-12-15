"""Input validation helpers; missing data is never silently coerced."""

from __future__ import annotations

import math
import numbers
from typing import Mapping

from engineering.core.parameters import Parameter, ParameterStatus


class EngineeringInputError(ValueError):
    """Invalid or incomplete engineering input."""


def finite_real(name: str, value: object) -> float:
    """Return a finite float or raise the package's documented input exception."""
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise EngineeringInputError(f"{name} must be a real number.")
    try:
        result = float(value)
    except (OverflowError, TypeError, ValueError) as exc:
        raise EngineeringInputError(f"{name} cannot be represented as a finite float.") from exc
    if not math.isfinite(result):
        raise EngineeringInputError(f"{name} must be finite.")
    return result


def require_parameters(parameters: Mapping[str, Parameter], required: tuple[str, ...]) -> None:
    missing = [
        name for name in required
        if name not in parameters
        or parameters[name].status is ParameterStatus.UNKNOWN
        or parameters[name].value is None
    ]
    if missing:
        raise EngineeringInputError("Missing required parameters: " + ", ".join(missing))


def require_finite_positive(
    name: str, value: float, *, allow_zero: bool = False
) -> float:
    value = finite_real(name, value)
    if value < 0 or (value == 0 and not allow_zero):
        qualifier = "non-negative" if allow_zero else "positive"
        raise EngineeringInputError(f"{name} must be {qualifier}.")
    return value


def require_unit_dimension(actual: str, expected: str, name: str) -> None:
    if actual != expected:
        raise EngineeringInputError(
            f"{name} has dimension {actual!r}; expected {expected!r}."
        )
