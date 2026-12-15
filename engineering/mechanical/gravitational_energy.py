"""Ideal gravitational potential-energy change."""

from __future__ import annotations

from dataclasses import dataclass
import math

from engineering.core.validation import (
    EngineeringInputError, finite_real, require_finite_positive,
)

STANDARD_GRAVITY_M_S2 = 9.80665


@dataclass(frozen=True)
class GravitationalEnergyResult:
    mass_kg: float
    delta_height_m: float
    gravity_m_s2: float
    delta_energy_j: float
    reference_direction: str
    interpretation: str


def gravitational_energy_change(
    mass_kg: float,
    delta_height_m: float,
    gravity_m_s2: float = STANDARD_GRAVITY_M_S2,
) -> GravitationalEnergyResult:
    """Calculate ΔE=m g Δh, with upward-positive height.

    Positive ΔE is an increase in gravitational potential energy; negative ΔE
    is a decrease. This is not recovered electrical energy.
    """
    mass_kg = require_finite_positive("mass_kg", mass_kg)
    gravity_m_s2 = require_finite_positive("gravity_m_s2", gravity_m_s2)
    delta_height_m = finite_real("delta_height_m", delta_height_m)
    energy = mass_kg * gravity_m_s2 * delta_height_m
    if not math.isfinite(energy):
        raise EngineeringInputError("Calculated energy is not finite.")
    return GravitationalEnergyResult(
        mass_kg, delta_height_m, gravity_m_s2, energy, "upward-positive",
        "Ideal change in gravitational potential energy; not electrical recovery.",
    )
