"""Basic travel and constant-acceleration kinematics (no reeving dynamics)."""

from __future__ import annotations

from dataclasses import dataclass
import math

from engineering.core.validation import EngineeringInputError, require_finite_positive


@dataclass(frozen=True)
class KinematicsResult:
    displacement_m: float
    elapsed_time_s: float
    final_velocity_m_s: float
    model: str


def travel_distance(speed_m_s: float, time_s: float) -> float:
    """Distance for constant nonnegative speed: d=v t."""
    require_finite_positive("speed_m_s", speed_m_s, allow_zero=True)
    require_finite_positive("time_s", time_s, allow_zero=True)
    result = speed_m_s * time_s
    if not math.isfinite(result):
        raise EngineeringInputError("Calculated distance is not finite.")
    return result


def constant_speed_time(distance_m: float, speed_m_s: float) -> float:
    """Travel time for a specified distance at constant positive speed: t=d/v."""
    require_finite_positive("distance_m", distance_m, allow_zero=True)
    require_finite_positive("speed_m_s", speed_m_s)
    return distance_m / speed_m_s


def constant_acceleration(
    initial_velocity_m_s: float, acceleration_m_s2: float, time_s: float
) -> KinematicsResult:
    """Signed 1-D displacement and final velocity: x=v0*t+½*a*t²."""
    for name, value in (
        ("initial_velocity_m_s", initial_velocity_m_s),
        ("acceleration_m_s2", acceleration_m_s2),
        ("time_s", time_s),
    ):
        if not math.isfinite(value):
            raise EngineeringInputError(f"{name} must be finite.")
    if time_s < 0:
        raise EngineeringInputError("time_s must be non-negative.")
    displacement = initial_velocity_m_s * time_s + 0.5 * acceleration_m_s2 * time_s**2
    final_velocity = initial_velocity_m_s + acceleration_m_s2 * time_s
    if not math.isfinite(displacement) or not math.isfinite(final_velocity):
        raise EngineeringInputError("Calculated kinematics result is not finite.")
    return KinematicsResult(displacement, time_s, final_velocity, "constant acceleration, 1-D")
