"""Case-study-only reproduction of the G-180 T3 report equations (Eqs. 86-95).

This module reproduces the simplified translational-mass arithmetic documented
in ``project_manifests/stage2d_recomputation_report.md`` and
``project_manifests/stage2d_table3_candidates.json``. It is NOT a general
elevator model, NOT a validated regenerative-energy estimator, and NOT a
substitute for qualified engineering or OEM review.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from engineering.core.validation import (
    EngineeringInputError,
    finite_real,
    require_finite_positive,
)

MODEL_EVIDENCE_CLASS = "calculated/model output"
MODEL_SCOPE = "g180_t3_case_study_reproduction"
MODEL_BOUNDARY = "drive DC link (as stated by the report; not independently verified)"

DEFAULT_ASSUMPTIONS_AND_LIMITATIONS: tuple[str, ...] = (
    "Case-study-only reproduction of Eqs. 86-95 as recorded in Stage 2D manifests; not a general elevator model.",
    "Pure translational mass Meq = mc + mw + mL at car speed v; excludes rotor/sheave inertia, friction, rope elasticity, and brake timing.",
    "Uses a single constant aggregate efficiency eta_total = eta_shaft * eta_regen without operating-point efficiency maps.",
    "Unresolved DL-01: electrical energy boundaries for Stored, Returned, Baseline draw, and Saving remain pending engineer decision.",
    "Unresolved DL-02: 2:1 roping ratio treatment is not applied in Eqs. 86-95 and remains pending engineer decision.",
    "Unresolved DL-03: origin and modeling treatment of the 0.161 Wh deceleration kinetic-energy recovery in 45% balanced cases remain pending engineer decision.",
    "Unresolved DL-04: machine ratings (3.5 kW / 130 N*m) and OEM datasheets remain unverified.",
    "Unresolved DL-05: 45% case-study balance factor remains separately scoped from the 50% general-methodology convention.",
)


def _require_unit_interval(name: str, value: float, *, allow_zero: bool) -> float:
    numeric = finite_real(name, value)
    lower_invalid = numeric < 0.0 if allow_zero else numeric <= 0.0
    if lower_invalid or numeric > 1.0:
        bracket = "[0, 1]" if allow_zero else "(0, 1]"
        raise EngineeringInputError(f"{name} must be within {bracket}.")
    return numeric


@dataclass(frozen=True)
class CaseStudyModelInputs:
    """Explicit required inputs for the G-180 T3 report equations (no defaults)."""

    rated_payload_kg: float
    empty_car_mass_kg: float
    balance_factor: float
    rated_speed_m_s: float
    accel_time_s: float
    cruise_distance_m: float
    shaft_efficiency: float
    regen_efficiency: float
    gravity_m_s2: float

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "rated_payload_kg",
            require_finite_positive("rated_payload_kg", self.rated_payload_kg, allow_zero=False),
        )
        object.__setattr__(
            self,
            "empty_car_mass_kg",
            require_finite_positive("empty_car_mass_kg", self.empty_car_mass_kg, allow_zero=False),
        )
        object.__setattr__(
            self,
            "balance_factor",
            _require_unit_interval("balance_factor", self.balance_factor, allow_zero=True),
        )
        object.__setattr__(
            self,
            "rated_speed_m_s",
            require_finite_positive("rated_speed_m_s", self.rated_speed_m_s, allow_zero=False),
        )
        object.__setattr__(
            self,
            "accel_time_s",
            require_finite_positive("accel_time_s", self.accel_time_s, allow_zero=False),
        )
        object.__setattr__(
            self,
            "cruise_distance_m",
            require_finite_positive("cruise_distance_m", self.cruise_distance_m, allow_zero=True),
        )
        object.__setattr__(
            self,
            "shaft_efficiency",
            _require_unit_interval("shaft_efficiency", self.shaft_efficiency, allow_zero=False),
        )
        object.__setattr__(
            self,
            "regen_efficiency",
            _require_unit_interval("regen_efficiency", self.regen_efficiency, allow_zero=False),
        )
        object.__setattr__(
            self,
            "gravity_m_s2",
            require_finite_positive("gravity_m_s2", self.gravity_m_s2, allow_zero=False),
        )

    @property
    def counterweight_mass_kg(self) -> float:
        return self.empty_car_mass_kg + self.balance_factor * self.rated_payload_kg

    @property
    def acceleration_m_s2(self) -> float:
        return self.rated_speed_m_s / self.accel_time_s

    @property
    def aggregate_efficiency(self) -> float:
        return self.shaft_efficiency * self.regen_efficiency


@dataclass(frozen=True)
class CaseGrossRegenResult:
    """Single load/direction gross regeneration result at the stated report boundary."""

    load_fraction: float
    direction: str
    delta_mass_kg: float
    equivalent_mass_kg: float
    accel_regen_wh: float
    cruise_regen_wh: float
    decel_regen_wh: float
    gross_regen_wh: float
    evidence_class: str = MODEL_EVIDENCE_CLASS
    scope: str = MODEL_SCOPE
    boundary: str = MODEL_BOUNDARY
    assumptions_and_limitations: tuple[str, ...] = DEFAULT_ASSUMPTIONS_AND_LIMITATIONS


@dataclass(frozen=True)
class MeanGrossRegenResult:
    """Equal-weight mean gross regeneration over an explicit list of cases."""

    mean_gross_regen_wh: float
    case_results: tuple[CaseGrossRegenResult, ...]
    evidence_class: str = MODEL_EVIDENCE_CLASS
    scope: str = MODEL_SCOPE
    boundary: str = MODEL_BOUNDARY
    assumptions_and_limitations: tuple[str, ...] = DEFAULT_ASSUMPTIONS_AND_LIMITATIONS


def _validate_inputs(inputs: object) -> CaseStudyModelInputs:
    if not isinstance(inputs, CaseStudyModelInputs):
        raise EngineeringInputError("inputs must be a CaseStudyModelInputs instance.")
    return inputs


def _normalize_direction(direction: object) -> tuple[str, int]:
    if not isinstance(direction, str):
        raise EngineeringInputError("direction must be 'up' or 'down'.")
    normalized = direction.strip().lower()
    if normalized == "up":
        return "up", 1
    if normalized == "down":
        return "down", -1
    raise EngineeringInputError("direction must be 'up' or 'down'.")


def compute_trip_gross_regen(
    inputs: CaseStudyModelInputs,
    load_fraction: float,
    direction: str,
) -> CaseGrossRegenResult:
    """Compute per-case gross regenerated energy (Wh) using Eqs. 86-95.

    Equations (from ``project_manifests/stage2d_recomputation_report.md`` and
    ``project_manifests/stage2d_table3_candidates.json``):
      - mw = mc + beta * Q
      - mL = load_fraction * Q
      - delta_m = mL - beta * Q
      - Meq = mc + mw + mL
      - a = v / t_accel; d_accel = d_decel = 0.5 * v * t_accel
      - eta_total = eta_shaft * eta_regen
      - s = +1 (up), -1 (down)
      - E_accel = eta_total * max(0, -(s * delta_m * g + Meq * a) * d_accel) / 3600
      - E_cruise = eta_total * max(0, -(s * delta_m * g) * d_cruise) / 3600
      - E_decel = eta_total * max(0, 0.5 * Meq * v^2 - s * delta_m * g * d_decel) / 3600
      - E_gross = E_accel + E_cruise + E_decel
    """
    validated = _validate_inputs(inputs)
    fraction = _require_unit_interval("load_fraction", load_fraction, allow_zero=True)
    dir_label, sign = _normalize_direction(direction)

    payload_kg = fraction * validated.rated_payload_kg
    delta_m = payload_kg - validated.balance_factor * validated.rated_payload_kg
    m_eq = validated.empty_car_mass_kg + validated.counterweight_mass_kg + payload_kg
    accel = validated.acceleration_m_s2
    d_ramp = 0.5 * validated.rated_speed_m_s * validated.accel_time_s
    eta_total = validated.aggregate_efficiency
    grav_force = sign * delta_m * validated.gravity_m_s2

    e_accel_wh = eta_total * max(0.0, -(grav_force + m_eq * accel) * d_ramp) / 3600.0
    e_cruise_wh = eta_total * max(0.0, -grav_force * validated.cruise_distance_m) / 3600.0
    e_decel_wh = (
        eta_total
        * max(0.0, 0.5 * m_eq * (validated.rated_speed_m_s ** 2) - grav_force * d_ramp)
        / 3600.0
    )
    gross_wh = e_accel_wh + e_cruise_wh + e_decel_wh

    return CaseGrossRegenResult(
        load_fraction=fraction,
        direction=dir_label,
        delta_mass_kg=delta_m,
        equivalent_mass_kg=m_eq,
        accel_regen_wh=e_accel_wh,
        cruise_regen_wh=e_cruise_wh,
        decel_regen_wh=e_decel_wh,
        gross_regen_wh=gross_wh,
    )


def compute_equal_weight_mean_gross_regen(
    inputs: CaseStudyModelInputs,
    cases: Sequence[tuple[float, str]],
) -> MeanGrossRegenResult:
    """Compute equal-weight mean gross regenerated energy (Wh) over explicit cases."""
    validated = _validate_inputs(inputs)
    if isinstance(cases, (str, bytes)) or not isinstance(cases, Sequence) or not cases:
        raise EngineeringInputError("cases must be a non-empty sequence of (load_fraction, direction) pairs.")

    results: list[CaseGrossRegenResult] = []
    for index, item in enumerate(cases):
        if not isinstance(item, tuple) or len(item) != 2:
            raise EngineeringInputError(
                f"Case at index {index} must be a (load_fraction, direction) tuple."
            )
        load_fraction, direction = item
        results.append(compute_trip_gross_regen(validated, load_fraction, direction))

    mean_wh = sum(r.gross_regen_wh for r in results) / len(results)
    return MeanGrossRegenResult(
        mean_gross_regen_wh=mean_wh,
        case_results=tuple(results),
    )


# Separately named reported case-study constant set (for tests/examples only;
# never used as default arguments for any other installation).
G180_T3_REPORTED_INPUTS = CaseStudyModelInputs(
    rated_payload_kg=630.0,
    empty_car_mass_kg=900.0,
    balance_factor=0.45,
    rated_speed_m_s=0.80,
    accel_time_s=2.5,
    cruise_distance_m=8.0,
    shaft_efficiency=0.85,
    regen_efficiency=0.90,
    gravity_m_s2=9.81,
)

G180_T3_REPORTED_CASES: tuple[tuple[float, str], ...] = (
    (0.00, "up"),
    (0.00, "down"),
    (0.25, "up"),
    (0.25, "down"),
    (0.45, "up"),
    (0.45, "down"),
    (0.75, "up"),
    (0.75, "down"),
    (1.00, "up"),
    (1.00, "down"),
)
