"""Deterministic EXPERT-mode calculation engine.

Reuses ``engineering/case_study/g180_t3_report_model.py`` (per-case Eqs. 86-95)
and ``EngineeringInputError`` from ``engineering/core/validation.py``.

No case-study values are used as defaults: every physical, traffic, and
storage-path input is explicitly required.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from engineering.case_study.g180_t3_report_model import (
    CaseGrossRegenResult,
    CaseStudyModelInputs,
    compute_trip_gross_regen,
)
from engineering.core.validation import (
    EngineeringInputError,
    finite_real,
    require_finite_positive,
)

EXPERT_EVIDENCE_CLASS = "calculated/model output"
EXPERT_SCOPE = "expert_user_supplied_model"
EXPERT_BOUNDARY = (
    "drive DC link (simplified translational Eqs. 86-95; storage-port/saving "
    "boundaries per user-supplied path efficiencies; NOT whole-building or utility-meter savings)"
)
EXPERT_LIMITATIONS: tuple[str, ...] = (
    "Outputs are calculated/model outputs from user-supplied inputs; NOT real measurements or Datasheet Verified.",
    "Simplified translational model (Eqs. 86-95) excludes mechanical friction, rotor/sheave rotational inertia, standby/auxiliary loads, HVAC effects, battery aging, and grid-export restrictions.",
    "Open project decision-log caveats remain unresolved: DL-01 (storage/saving boundaries), DL-02 (2:1 roping torque/inertia), DL-03 (0.161 Wh balanced deceleration clipping), DL-04 (unverified hardware), DL-05 (45% vs 50% balance scope).",
    "Not a formal feasibility study; qualified elevator engineering and OEM review are required before procurement or installation.",
)

_WEIGHT_SUM_TOL = 1e-6


def _require_unit_interval(name: str, value: float, *, allow_zero: bool) -> float:
    numeric = finite_real(name, value)
    lower_bad = numeric < 0.0 if allow_zero else numeric <= 0.0
    if lower_bad or numeric > 1.0:
        bracket = "[0, 1]" if allow_zero else "(0, 1]"
        raise EngineeringInputError(f"{name} must be within {bracket}.")
    return numeric


@dataclass(frozen=True)
class LoadMixEntry:
    """One weighted (load_fraction, direction) entry in an expert load mix."""

    load_fraction: float
    direction: str
    weight: float

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "load_fraction",
            _require_unit_interval("load_fraction", self.load_fraction, allow_zero=True),
        )
        if not isinstance(self.direction, str):
            raise EngineeringInputError("direction must be 'up' or 'down'.")
        norm_dir = self.direction.strip().lower()
        if norm_dir not in {"up", "down"}:
            raise EngineeringInputError("direction must be 'up' or 'down'.")
        object.__setattr__(self, "direction", norm_dir)
        object.__setattr__(
            self,
            "weight",
            require_finite_positive("weight", self.weight, allow_zero=False),
        )


@dataclass(frozen=True)
class ExpertInputs:
    """Explicit required inputs for EXPERT mode (zero case-study defaults)."""

    rated_payload_kg: float
    empty_car_mass_kg: float
    balance_factor: float
    rated_speed_m_s: float
    accel_time_s: float
    cruise_distance_m: float
    shaft_efficiency: float
    regen_efficiency: float
    gravity_m_s2: float
    load_mix: tuple[LoadMixEntry, ...]
    trips_per_day: float
    days_per_year: float
    storage_charge_efficiency: float
    storage_discharge_efficiency: float
    electricity_price_per_kwh: float | None = None
    currency: str = "EGP"
    system_cost: float | None = None

    def __post_init__(self) -> None:
        # Validate mechanical/trip inputs via CaseStudyModelInputs (reuses report-model validation)
        model_inputs = CaseStudyModelInputs(
            rated_payload_kg=self.rated_payload_kg,
            empty_car_mass_kg=self.empty_car_mass_kg,
            balance_factor=self.balance_factor,
            rated_speed_m_s=self.rated_speed_m_s,
            accel_time_s=self.accel_time_s,
            cruise_distance_m=self.cruise_distance_m,
            shaft_efficiency=self.shaft_efficiency,
            regen_efficiency=self.regen_efficiency,
            gravity_m_s2=self.gravity_m_s2,
        )
        object.__setattr__(self, "rated_payload_kg", model_inputs.rated_payload_kg)
        object.__setattr__(self, "empty_car_mass_kg", model_inputs.empty_car_mass_kg)
        object.__setattr__(self, "balance_factor", model_inputs.balance_factor)
        object.__setattr__(self, "rated_speed_m_s", model_inputs.rated_speed_m_s)
        object.__setattr__(self, "accel_time_s", model_inputs.accel_time_s)
        object.__setattr__(self, "cruise_distance_m", model_inputs.cruise_distance_m)
        object.__setattr__(self, "shaft_efficiency", model_inputs.shaft_efficiency)
        object.__setattr__(self, "regen_efficiency", model_inputs.regen_efficiency)
        object.__setattr__(self, "gravity_m_s2", model_inputs.gravity_m_s2)

        # Validate load_mix
        if isinstance(self.load_mix, (str, bytes)) or not isinstance(self.load_mix, Sequence) or not self.load_mix:
            raise EngineeringInputError("load_mix must be a non-empty sequence of LoadMixEntry items.")
        normalized_mix: list[LoadMixEntry] = []
        for idx, item in enumerate(self.load_mix):
            if not isinstance(item, LoadMixEntry):
                raise EngineeringInputError(f"load_mix[{idx}] must be a LoadMixEntry instance.")
            normalized_mix.append(item)
        total_weight = sum(entry.weight for entry in normalized_mix)
        if not math.isclose(total_weight, 1.0, rel_tol=0.0, abs_tol=_WEIGHT_SUM_TOL):
            raise EngineeringInputError(
                f"load_mix weights must sum to 1.0 (got {total_weight:.6f})."
            )
        object.__setattr__(self, "load_mix", tuple(normalized_mix))

        # Traffic & storage efficiencies
        object.__setattr__(
            self,
            "trips_per_day",
            require_finite_positive("trips_per_day", self.trips_per_day, allow_zero=False),
        )
        days = require_finite_positive("days_per_year", self.days_per_year, allow_zero=False)
        if days > 366.0:
            raise EngineeringInputError("days_per_year must be within (0, 366].")
        object.__setattr__(self, "days_per_year", days)

        object.__setattr__(
            self,
            "storage_charge_efficiency",
            _require_unit_interval("storage_charge_efficiency", self.storage_charge_efficiency, allow_zero=False),
        )
        object.__setattr__(
            self,
            "storage_discharge_efficiency",
            _require_unit_interval("storage_discharge_efficiency", self.storage_discharge_efficiency, allow_zero=False),
        )

        # Optional economics
        if self.electricity_price_per_kwh is not None:
            object.__setattr__(
                self,
                "electricity_price_per_kwh",
                require_finite_positive(
                    "electricity_price_per_kwh",
                    self.electricity_price_per_kwh,
                    allow_zero=True,
                ),
            )
        if self.system_cost is not None:
            object.__setattr__(
                self,
                "system_cost",
                require_finite_positive("system_cost", self.system_cost, allow_zero=False),
            )
        if not isinstance(self.currency, str) or not self.currency.strip():
            raise EngineeringInputError("currency must be a non-empty string.")
        object.__setattr__(self, "currency", self.currency.strip())

    def to_model_inputs(self) -> CaseStudyModelInputs:
        return CaseStudyModelInputs(
            rated_payload_kg=self.rated_payload_kg,
            empty_car_mass_kg=self.empty_car_mass_kg,
            balance_factor=self.balance_factor,
            rated_speed_m_s=self.rated_speed_m_s,
            accel_time_s=self.accel_time_s,
            cruise_distance_m=self.cruise_distance_m,
            shaft_efficiency=self.shaft_efficiency,
            regen_efficiency=self.regen_efficiency,
            gravity_m_s2=self.gravity_m_s2,
        )


@dataclass(frozen=True)
class WeightedCaseResult:
    entry: LoadMixEntry
    case_result: CaseGrossRegenResult


@dataclass(frozen=True)
class ExpertAnalysisResult:
    inputs: ExpertInputs
    case_results: tuple[WeightedCaseResult, ...]
    weighted_mean_gross_wh: float
    annual_gross_kwh: float
    annual_stored_kwh: float
    annual_returned_kwh: float
    annual_money_saved: float | None
    simple_payback_years: float | None
    evidence_class: str = EXPERT_EVIDENCE_CLASS
    scope: str = EXPERT_SCOPE
    boundary: str = EXPERT_BOUNDARY
    limitations: tuple[str, ...] = EXPERT_LIMITATIONS

    def to_dict(self) -> dict[str, Any]:
        return {
            "evidence_class": self.evidence_class,
            "scope": self.scope,
            "boundary": self.boundary,
            "weighted_mean_gross_wh": round(self.weighted_mean_gross_wh, 4),
            "annual_gross_kwh": round(self.annual_gross_kwh, 3),
            "annual_stored_kwh": round(self.annual_stored_kwh, 3),
            "annual_returned_kwh": round(self.annual_returned_kwh, 3),
            "annual_money_saved": round(self.annual_money_saved, 2) if self.annual_money_saved is not None else None,
            "currency": self.inputs.currency,
            "simple_payback_years": round(self.simple_payback_years, 2) if self.simple_payback_years is not None else None,
            "trips_per_day": self.inputs.trips_per_day,
            "days_per_year": self.inputs.days_per_year,
            "storage_charge_efficiency": self.inputs.storage_charge_efficiency,
            "storage_discharge_efficiency": self.inputs.storage_discharge_efficiency,
            "electricity_price_per_kwh": self.inputs.electricity_price_per_kwh,
            "system_cost": self.inputs.system_cost,
            "limitations": list(self.limitations),
        }


def compute_expert_analysis(inputs: ExpertInputs) -> ExpertAnalysisResult:
    """Run deterministic EXPERT-mode energy & optional economic calculation."""
    if not isinstance(inputs, ExpertInputs):
        raise EngineeringInputError("inputs must be an ExpertInputs instance.")

    model_inputs = inputs.to_model_inputs()
    weighted_results: list[WeightedCaseResult] = []
    weighted_mean_wh = 0.0

    for entry in inputs.load_mix:
        res = compute_trip_gross_regen(model_inputs, entry.load_fraction, entry.direction)
        weighted_results.append(WeightedCaseResult(entry=entry, case_result=res))
        weighted_mean_wh += res.gross_regen_wh * entry.weight

    annual_gross_kwh = weighted_mean_wh * inputs.trips_per_day * inputs.days_per_year / 1000.0
    annual_stored_kwh = annual_gross_kwh * inputs.storage_charge_efficiency
    annual_returned_kwh = annual_stored_kwh * inputs.storage_discharge_efficiency

    annual_money_saved: float | None = None
    if inputs.electricity_price_per_kwh is not None:
        annual_money_saved = annual_returned_kwh * inputs.electricity_price_per_kwh

    simple_payback_years: float | None = None
    if (
        inputs.system_cost is not None
        and annual_money_saved is not None
        and annual_money_saved > 0.0
    ):
        simple_payback_years = inputs.system_cost / annual_money_saved

    return ExpertAnalysisResult(
        inputs=inputs,
        case_results=tuple(weighted_results),
        weighted_mean_gross_wh=weighted_mean_wh,
        annual_gross_kwh=annual_gross_kwh,
        annual_stored_kwh=annual_stored_kwh,
        annual_returned_kwh=annual_returned_kwh,
        annual_money_saved=annual_money_saved,
        simple_payback_years=simple_payback_years,
    )


_REQUIRED_JSON_FIELDS: tuple[str, ...] = (
    "rated_payload_kg",
    "empty_car_mass_kg",
    "balance_factor",
    "rated_speed_m_s",
    "accel_time_s",
    "cruise_distance_m",
    "shaft_efficiency",
    "regen_efficiency",
    "gravity_m_s2",
    "load_mix",
    "trips_per_day",
    "days_per_year",
    "storage_charge_efficiency",
    "storage_discharge_efficiency",
)


def expert_inputs_from_mapping(data: Mapping[str, Any]) -> ExpertInputs:
    """Parse and validate ExpertInputs from a JSON-decoded dict."""
    if not isinstance(data, Mapping):
        raise EngineeringInputError("Expert inputs JSON must be an object.")
    missing = [k for k in _REQUIRED_JSON_FIELDS if k not in data]
    if missing:
        raise EngineeringInputError(f"Missing required expert input fields: {', '.join(missing)}.")

    raw_mix = data["load_mix"]
    if not isinstance(raw_mix, list) or not raw_mix:
        raise EngineeringInputError("load_mix must be a non-empty JSON list.")
    entries: list[LoadMixEntry] = []
    for idx, item in enumerate(raw_mix):
        if not isinstance(item, Mapping):
            raise EngineeringInputError(f"load_mix[{idx}] must be an object with load_fraction, direction, weight.")
        for key in ("load_fraction", "direction", "weight"):
            if key not in item:
                raise EngineeringInputError(f"load_mix[{idx}] missing required key '{key}'.")
        entries.append(
            LoadMixEntry(
                load_fraction=item["load_fraction"],
                direction=item["direction"],
                weight=item["weight"],
            )
        )

    return ExpertInputs(
        rated_payload_kg=data["rated_payload_kg"],
        empty_car_mass_kg=data["empty_car_mass_kg"],
        balance_factor=data["balance_factor"],
        rated_speed_m_s=data["rated_speed_m_s"],
        accel_time_s=data["accel_time_s"],
        cruise_distance_m=data["cruise_distance_m"],
        shaft_efficiency=data["shaft_efficiency"],
        regen_efficiency=data["regen_efficiency"],
        gravity_m_s2=data["gravity_m_s2"],
        load_mix=tuple(entries),
        trips_per_day=data["trips_per_day"],
        days_per_year=data["days_per_year"],
        storage_charge_efficiency=data["storage_charge_efficiency"],
        storage_discharge_efficiency=data["storage_discharge_efficiency"],
        electricity_price_per_kwh=data.get("electricity_price_per_kwh"),
        currency=data.get("currency", "EGP"),
        system_cost=data.get("system_cost"),
    )


def load_expert_inputs_json(path: str | Path) -> ExpertInputs:
    """Read and validate an ExpertInputs JSON file."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"Expert inputs JSON file not found: {file_path}")
    try:
        parsed = json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise EngineeringInputError(f"Invalid JSON in {file_path}: {exc.msg}") from None
    return expert_inputs_from_mapping(parsed)
