"""Basic travel and constant-acceleration kinematics (no reeving dynamics)."""

from __future__ import annotations

from dataclasses import dataclass
import math
import numbers

from engineering.core.validation import EngineeringInputError, require_finite_positive


@dataclass(frozen=True)
class KinematicsResult:
    displacement_m: float
    elapsed_time_s: float
    final_velocity_m_s: float
    model: str


def travel_distance(speed_m_s: float, time_s: float) -> float:
    """Distance for constant nonnegative speed: d=v*t.

    Zero speed and/or zero duration are valid and return zero distance.
    """
    speed_m_s = require_finite_positive("speed_m_s", speed_m_s, allow_zero=True)
    time_s = require_finite_positive("time_s", time_s, allow_zero=True)
    result = speed_m_s * time_s
    if not math.isfinite(result):
        raise EngineeringInputError("Calculated distance is not finite.")
    return result


def constant_speed_time(distance_m: float, speed_m_s: float) -> float:
    """Travel time t=d/v; zero distance returns zero, even if speed is zero.

    Extremely small positive speeds are accepted only when the computed time
    remains representable and finite; overflow is reported as invalid input.
    """
    distance_m = require_finite_positive("distance_m", distance_m, allow_zero=True)
    speed_m_s = require_finite_positive("speed_m_s", speed_m_s, allow_zero=True)
    if distance_m == 0.0:
        return 0.0
    if speed_m_s == 0.0:
        raise EngineeringInputError("Positive distance cannot be traveled at zero speed.")
    try:
        result = distance_m / speed_m_s
    except (OverflowError, ZeroDivisionError) as exc:
        raise EngineeringInputError("Calculated travel time is not representable.") from exc
    if not math.isfinite(result):
        raise EngineeringInputError("Calculated travel time is not finite.")
    if distance_m > 0.0 and result == 0.0:
        raise EngineeringInputError("Calculated travel time underflowed.")
    return result


def constant_acceleration(
    initial_velocity_m_s: float, acceleration_m_s2: float, time_s: float
) -> KinematicsResult:
    """Signed 1-D motion: x=v0*t+½*a*t² and vf=v0+a*t.

    ``initial_velocity_m_s`` and ``acceleration_m_s2`` are signed on the same
    declared axis; positive elapsed time is required. The model assumes
    constant acceleration and has no elevator-specific dynamics.
    """
    numeric_values: dict[str, float] = {}
    for name, value in (
        ("initial_velocity_m_s", initial_velocity_m_s),
        ("acceleration_m_s2", acceleration_m_s2),
        ("time_s", time_s),
    ):
        if isinstance(value, bool) or not isinstance(value, numbers.Real):
            raise EngineeringInputError(f"{name} must be a real number.")
        try:
            value = float(value)
        except (OverflowError, TypeError, ValueError) as exc:
            raise EngineeringInputError(
                f"{name} cannot be represented as a finite float."
            ) from exc
        if not math.isfinite(value):
            raise EngineeringInputError(f"{name} must be finite.")
        numeric_values[name] = value
    initial_velocity_m_s = numeric_values["initial_velocity_m_s"]
    acceleration_m_s2 = numeric_values["acceleration_m_s2"]
    time_s = numeric_values["time_s"]
    if time_s < 0:
        raise EngineeringInputError("time_s must be non-negative.")
    try:
        displacement = initial_velocity_m_s * time_s + 0.5 * acceleration_m_s2 * time_s**2
        final_velocity = initial_velocity_m_s + acceleration_m_s2 * time_s
    except OverflowError as exc:
        raise EngineeringInputError("Calculated kinematics result overflowed.") from exc
    if not math.isfinite(displacement) or not math.isfinite(final_velocity):
        raise EngineeringInputError("Calculated kinematics result is not finite.")
    return KinematicsResult(displacement, time_s, final_velocity, "constant acceleration, 1-D")
