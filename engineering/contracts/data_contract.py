"""Versioned, provenance-preserving data records for elevator installations.

This module validates and stores configuration data only. It does not estimate
energy, performance, savings, or financial outcomes.
"""

from __future__ import annotations

import json
import math
import numbers
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from enum import Enum
from types import MappingProxyType
from typing import Any, Mapping

from engineering.core.parameters import ParameterStatus
from engineering.core.units import convert, normalize
from engineering.contracts.parameter_dictionary import FIELD_DICTIONARY, field_definition

SCHEMA_VERSION = "1.1"
LEGACY_SCHEMA_VERSION = "1.0"

_DOCUMENT_KEYS_V1_0 = frozenset({
    "schema_version", "scope", "record_id", "name", "parameters",
})
_DOCUMENT_KEYS_V1_1 = _DOCUMENT_KEYS_V1_0 | {
    "conflicts", "extraction_candidates",
}
_PARAMETER_VALUE_KEYS_V1_0 = frozenset({
    "value", "unit", "status", "source", "uncertainty",
    "uncertainty_unit", "user_confirmed", "note",
})
_PARAMETER_VALUE_KEYS_V1_1 = _PARAMETER_VALUE_KEYS_V1_0 | {"basis"}
_SOURCE_REFERENCE_KEYS_V1_0 = frozenset({
    "source", "page", "section", "sheet", "cell_range", "record_id",
})
_SOURCE_REFERENCE_KEYS_V1_1 = _SOURCE_REFERENCE_KEYS_V1_0 | {
    "document_id", "title", "revision", "version", "source_date", "table",
}
_BASIS_KEYS = frozenset({
    "operating_condition", "motor_power_basis", "voltage_basis",
    "counterweight_convention", "suspension", "storage_capacity_basis",
    "energy_boundary", "energy_flow", "measurement_period_start",
    "measurement_period_end",
})
_SUSPENSION_KEYS = frozenset({
    "arrangement", "ratio_numerator", "ratio_denominator", "rope_count", "note",
})
_CONFLICT_KEYS = frozenset({
    "parameter_id", "candidates", "selected_candidate_id", "resolution_note",
    "resolved_by", "resolved_at",
})
_CONFLICT_CANDIDATE_KEYS = frozenset({"candidate_id", "parameter_id", "value"})
_EXTRACTION_CANDIDATE_KEYS = frozenset({
    "candidate_id", "parameter_id", "raw_text", "value", "unit", "source",
    "method", "review_status", "tool_name", "reviewer", "reviewed_at",
    "review_note",
})


class OperatingConditionBasis(str, Enum):
    """Context in which a value applies; distinct from its evidence status."""
    RATED = "rated"
    NAMEPLATE = "nameplate"
    MEASURED_RATED_TEST = "measured_rated_test"
    MEASURED_OPERATING = "measured_operating"
    SIMULATED = "simulated"
    DERIVED = "derived"
    UNKNOWN = "unknown"


class MotorPowerBasis(str, Enum):
    SHAFT_OUTPUT = "shaft_output"
    ELECTRICAL_INPUT = "electrical_input"
    UNKNOWN = "unknown"


class VoltageBasis(str, Enum):
    LINE_TO_LINE = "line_to_line"
    LINE_TO_NEUTRAL = "line_to_neutral"
    PHASE_TO_NEUTRAL = "phase_to_neutral"
    DC_BUS = "dc_bus"
    UNKNOWN = "unknown"

    def is_line_to_neutral(self) -> bool:
        """Return whether this enum value denotes an AC line-to-neutral voltage."""
        return self in {
            VoltageBasis.LINE_TO_NEUTRAL,
            VoltageBasis.PHASE_TO_NEUTRAL,
        }


class CounterweightConvention(str, Enum):
    MASS_ONLY = "mass_only"
    CAR_MASS_PLUS_BALANCE_FRACTION_OF_RATED_CAPACITY = (
        "car_mass_plus_balance_fraction_of_rated_capacity"
    )
    CUSTOM = "custom"
    UNKNOWN = "unknown"


class SuspensionArrangement(str, Enum):
    ONE_TO_ONE = "1:1"
    TWO_TO_ONE = "2:1"
    OTHER = "other"
    UNKNOWN = "unknown"


class StorageCapacityBasis(str, Enum):
    NAMEPLATE = "nameplate"
    USABLE = "usable"
    UNKNOWN = "unknown"


class EnergyBoundary(str, Enum):
    GRID_CONNECTION = "grid_connection"
    ELEVATOR_SUPPLY = "elevator_supply"
    DRIVE_INPUT = "drive_input"
    DC_BUS = "dc_bus"
    MOTOR_TERMINALS = "motor_terminals"
    STORAGE_TERMINALS = "storage_terminals"
    OTHER = "other"
    UNKNOWN = "unknown"


class EnergyFlow(str, Enum):
    IMPORT = "import"
    EXPORT = "export"
    NET_IMPORT_POSITIVE = "net_import_positive"
    UNKNOWN = "unknown"


class ExtractionMethod(str, Enum):
    PDF_TEXT = "pdf_text"
    OCR = "ocr"
    EXCEL_CELL = "excel_cell"
    MANUAL_TRANSCRIPTION = "manual_transcription"
    OTHER = "other"


class ExtractionReviewStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


@dataclass(frozen=True)
class SuspensionConfiguration:
    arrangement: SuspensionArrangement
    ratio_numerator: int | None = None
    ratio_denominator: int | None = None
    rope_count: int | None = None
    note: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.arrangement, SuspensionArrangement):
            raise ValueError("arrangement must be a SuspensionArrangement.")
        for name in ("ratio_numerator", "ratio_denominator", "rope_count"):
            value = getattr(self, name)
            if value is not None and (
                isinstance(value, bool) or not isinstance(value, int) or value < 1
            ):
                raise ValueError(f"{name} must be a positive integer or unknown.")
        if (self.ratio_numerator is None) != (self.ratio_denominator is None):
            raise ValueError("Suspension ratio numerator and denominator must appear together.")
        if self.arrangement is SuspensionArrangement.ONE_TO_ONE and (
            self.ratio_numerator is not None
            and self.ratio_numerator != self.ratio_denominator
        ):
            raise ValueError("1:1 arrangement conflicts with the declared ratio.")
        if self.arrangement is SuspensionArrangement.TWO_TO_ONE and (
            self.ratio_numerator is not None
            and self.ratio_numerator != 2 * self.ratio_denominator
        ):
            raise ValueError("2:1 arrangement conflicts with the declared ratio.")
        if self.arrangement is SuspensionArrangement.OTHER and self.ratio_numerator is not None:
            if (
                self.ratio_numerator == self.ratio_denominator
                or self.ratio_numerator == 2 * self.ratio_denominator
            ):
                raise ValueError("OTHER arrangement conflicts with a 1:1 or 2:1 ratio.")
        if self.note is not None and not isinstance(self.note, str):
            raise ValueError("Suspension note must be text or unknown.")


@dataclass(frozen=True)
class EngineeringBasis:
    """Typed interpretation metadata; None means not supplied/unknown."""
    operating_condition: OperatingConditionBasis | None = None
    motor_power_basis: MotorPowerBasis | None = None
    voltage_basis: VoltageBasis | None = None
    counterweight_convention: CounterweightConvention | None = None
    suspension: SuspensionConfiguration | None = None
    storage_capacity_basis: StorageCapacityBasis | None = None
    energy_boundary: EnergyBoundary | None = None
    energy_flow: EnergyFlow | None = None
    measurement_period_start: str | None = None
    measurement_period_end: str | None = None

    def __post_init__(self) -> None:
        expected = {
            "operating_condition": OperatingConditionBasis,
            "motor_power_basis": MotorPowerBasis,
            "voltage_basis": VoltageBasis,
            "counterweight_convention": CounterweightConvention,
            "storage_capacity_basis": StorageCapacityBasis,
            "energy_boundary": EnergyBoundary,
            "energy_flow": EnergyFlow,
        }
        for name, enum_type in expected.items():
            value = getattr(self, name)
            if value is not None and not isinstance(value, enum_type):
                raise ValueError(f"{name} must be {enum_type.__name__} or None.")
        if self.suspension is not None and not isinstance(
            self.suspension, SuspensionConfiguration
        ):
            raise ValueError("suspension must be SuspensionConfiguration or None.")
        for name in ("measurement_period_start", "measurement_period_end"):
            value = getattr(self, name)
            if value is not None and not isinstance(value, str):
                raise ValueError(f"{name} must be text or unknown.")
        if (self.measurement_period_start is None) != (self.measurement_period_end is None):
            raise ValueError("Measurement period start/end must both be supplied or both unknown.")
        for name in ("measurement_period_start", "measurement_period_end"):
            value = getattr(self, name)
            if value is not None:
                try:
                    datetime.fromisoformat(value)
                except ValueError as exc:
                    raise ValueError(f"{name} must be ISO 8601 date/time text.") from exc


@dataclass(frozen=True)
class ExtractionCandidate:
    """Unpromoted extraction output, deliberately separate from ContractValue."""
    candidate_id: str
    parameter_id: str
    raw_text: str
    value: Any | None
    unit: str
    source: "SourceReference"
    method: ExtractionMethod
    review_status: ExtractionReviewStatus = ExtractionReviewStatus.PENDING
    tool_name: str | None = None
    reviewer: str | None = None
    reviewed_at: str | None = None
    review_note: str | None = None

    def __post_init__(self) -> None:
        for name in ("candidate_id", "parameter_id", "raw_text", "unit"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required.")
        if not isinstance(self.source, SourceReference):
            raise ValueError("Extraction candidate requires a source reference.")
        if not isinstance(self.method, ExtractionMethod):
            raise ValueError("method must be an ExtractionMethod.")
        if not isinstance(self.review_status, ExtractionReviewStatus):
            raise ValueError("review_status must be an ExtractionReviewStatus.")
        if self.tool_name is not None and (
            not isinstance(self.tool_name, str) or not self.tool_name.strip()
        ):
            raise ValueError("tool_name must be non-empty text or unknown.")
        if self.review_status is ExtractionReviewStatus.PENDING:
            if any(v is not None for v in (self.reviewer, self.reviewed_at, self.review_note)):
                raise ValueError("Pending extraction candidates cannot claim review metadata.")
        elif not all(
            isinstance(v, str) and v.strip()
            for v in (self.reviewer, self.reviewed_at, self.review_note)
        ):
            raise ValueError("Reviewed extraction candidates require reviewer, time, and note.")
        if self.reviewed_at is not None:
            try:
                datetime.fromisoformat(self.reviewed_at)
            except ValueError as exc:
                raise ValueError("reviewed_at must be ISO 8601 date/time text.") from exc


@dataclass(frozen=True)
class ConflictCandidate:
    candidate_id: str
    parameter_id: str
    value: "ContractValue"

    def __post_init__(self) -> None:
        for name in ("candidate_id", "parameter_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip() or value != value.strip():
                raise ValueError(f"{name} must be non-empty text without surrounding whitespace.")


@dataclass(frozen=True)
class SourceConflict:
    """Competing sourced values; unresolved conflicts have no selected value."""
    parameter_id: str
    candidates: tuple[ConflictCandidate, ...]
    selected_candidate_id: str | None = None
    resolution_note: str | None = None
    resolved_by: str | None = None
    resolved_at: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.parameter_id, str) or not self.parameter_id.strip():
            raise ValueError("Conflict parameter_id is required.")
        if not isinstance(self.candidates, tuple) or len(self.candidates) < 2:
            raise ValueError("A source conflict requires at least two candidates.")
        if any(not isinstance(candidate, ConflictCandidate) for candidate in self.candidates):
            raise ValueError("Conflict candidates must be ConflictCandidate records.")
        ids = [candidate.candidate_id for candidate in self.candidates]
        if len(set(ids)) != len(ids):
            raise ValueError("Conflict candidate IDs must be unique.")
        for candidate in self.candidates:
            if candidate.parameter_id != self.parameter_id:
                raise ValueError("Conflict candidate parameter IDs must match.")
            if not isinstance(candidate.value, ContractValue):
                raise ValueError("Conflict candidates must retain ContractValue evidence.")
            if candidate.value.value is None or candidate.value.source is None:
                raise ValueError("Conflict candidates require known values and source references.")
        resolution = (
            self.selected_candidate_id, self.resolution_note,
            self.resolved_by, self.resolved_at,
        )
        if self.selected_candidate_id is None:
            if any(value is not None for value in resolution[1:]):
                raise ValueError("Resolution metadata requires an explicit selected candidate.")
        else:
            if self.selected_candidate_id not in ids:
                raise ValueError("Selected candidate must belong to this conflict.")
            if not all(isinstance(v, str) and v.strip() for v in resolution[1:]):
                raise ValueError("Conflict resolution requires note, reviewer, and date/time.")
            try:
                datetime.fromisoformat(self.resolved_at)
            except ValueError as exc:
                raise ValueError("resolved_at must be ISO 8601 date/time text.") from exc


@dataclass(frozen=True)
class SourceReference:
    """Evidence locator with optional bibliographic identity; absent data stays None."""
    source: str
    page: int | None = None
    section: str | None = None
    sheet: str | None = None
    cell_range: str | None = None
    record_id: str | None = None
    document_id: str | None = None
    title: str | None = None
    revision: str | None = None
    version: str | None = None
    source_date: str | None = None
    table: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.source, str) or not self.source.strip():
            raise ValueError("SourceReference.source must identify an actual source.")
        if self.page is not None and (
            isinstance(self.page, bool) or not isinstance(self.page, int) or self.page < 1
        ):
            raise ValueError("Source page must be a positive integer.")
        for name in (
            "document_id", "title", "revision", "version", "section", "table",
            "sheet", "cell_range", "record_id",
        ):
            value = getattr(self, name)
            if value is not None and (
                not isinstance(value, str) or not value.strip()
            ):
                raise ValueError(f"{name} must be non-empty text or unknown.")
        if self.source_date is not None:
            if not isinstance(self.source_date, str):
                raise ValueError("source_date must be ISO date text or unknown.")
            try:
                date.fromisoformat(self.source_date)
            except ValueError as exc:
                raise ValueError("source_date must be an ISO 8601 date.") from exc


@dataclass(frozen=True)
class ContractValue:
    """One field, including missing/unknown fields, with unit and evidence metadata."""
    value: Any
    unit: str
    status: ParameterStatus
    source: SourceReference | None = None
    uncertainty: float | None = None
    uncertainty_unit: str | None = None
    user_confirmed: bool = False
    note: str = ""
    basis: EngineeringBasis = field(default_factory=EngineeringBasis)

    def __post_init__(self) -> None:
        if not isinstance(self.unit, str) or not self.unit:
            raise ValueError("Every contract value requires an explicit unit.")
        if not isinstance(self.status, ParameterStatus):
            raise ValueError("status must be a ParameterStatus.")
        if not isinstance(self.user_confirmed, bool):
            raise ValueError("user_confirmed must be bool.")
        if self.status is ParameterStatus.UNKNOWN:
            if self.value is not None:
                raise ValueError("Unknown values must have value=None.")
            if self.uncertainty is not None:
                raise ValueError("Unknown values cannot carry numeric uncertainty.")
        elif self.value is None:
            raise ValueError("Known statuses require a value.")
        if self.source is not None and not isinstance(self.source, SourceReference):
            raise ValueError("source must be a SourceReference or None.")
        if not isinstance(self.note, str):
            raise ValueError("note must be text.")
        if not isinstance(self.basis, EngineeringBasis):
            raise ValueError("basis must be EngineeringBasis.")
        if self.uncertainty is not None:
            if isinstance(self.uncertainty, bool) or not isinstance(self.uncertainty, numbers.Real):
                raise ValueError("uncertainty must be a finite non-negative number.")
            try:
                uncertainty = float(self.uncertainty)
            except (OverflowError, TypeError, ValueError) as exc:
                raise ValueError("uncertainty must be a finite non-negative number.") from exc
            if not math.isfinite(uncertainty) or uncertainty < 0:
                raise ValueError("uncertainty must be a finite non-negative number.")
            if not isinstance(self.uncertainty_unit, str) or not self.uncertainty_unit:
                raise ValueError("uncertainty_unit is required with uncertainty.")
            if self.unit != "not_applicable":
                try:
                    value_dimension = normalize(0, self.unit).dimension
                    uncertainty_dimension = normalize(uncertainty, self.uncertainty_unit).dimension
                except ValueError as exc:
                    raise ValueError("Value and uncertainty must use supported physical units.") from exc
                if value_dimension != uncertainty_dimension:
                    raise ValueError("Uncertainty must have the same physical dimension as value.")


@dataclass(frozen=True)
class ElevatorInstallation:
    """General installation profile, independent of any project prototype."""
    installation_id: str
    name: str
    parameters: Mapping[str, ContractValue] = field(default_factory=dict)
    schema_version: str = SCHEMA_VERSION
    conflicts: tuple[SourceConflict, ...] = ()
    extraction_candidates: tuple[ExtractionCandidate, ...] = ()
    scope: str = field(default="general_installation", init=False)

    def __post_init__(self) -> None:
        _validate_identity(self.installation_id, "installation_id")
        _validate_identity(self.name, "name")
        if self.schema_version not in {SCHEMA_VERSION, LEGACY_SCHEMA_VERSION}:
            raise ValueError(f"Unsupported schema_version: {self.schema_version}")
        _validate_parameters(self.parameters, expected_scope="general_installation")
        object.__setattr__(self, "parameters", MappingProxyType(dict(self.parameters)))
        _validate_record_extensions(
            self.parameters, self.conflicts, self.extraction_candidates,
            schema_version=self.schema_version,
        )

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(_to_document(self), indent=indent, ensure_ascii=False, allow_nan=False)

    @classmethod
    def from_json(cls, content: str) -> "ElevatorInstallation":
        data = json.loads(content)
        _validate_document(data, "general_installation")
        return cls(
            data["record_id"], data["name"], _decode_parameters(
                data["parameters"], schema_version=data["schema_version"],
            ),
            data["schema_version"],
            _decode_conflicts(data.get("conflicts", [])),
            _decode_extraction_candidates(data.get("extraction_candidates", [])),
        )

    def migrate_to_v1_1(self) -> "ElevatorInstallation":
        """Explicitly upgrade a V1.0 record; absent technical bases remain unknown."""
        if self.schema_version == SCHEMA_VERSION:
            return self
        return replace(self, schema_version=SCHEMA_VERSION)


@dataclass(frozen=True)
class PrototypeDataset:
    """Project-specific measured/verified records kept outside general profiles."""
    dataset_id: str
    name: str
    parameters: Mapping[str, ContractValue] = field(default_factory=dict)
    schema_version: str = SCHEMA_VERSION
    conflicts: tuple[SourceConflict, ...] = ()
    extraction_candidates: tuple[ExtractionCandidate, ...] = ()
    scope: str = field(default="project_prototype", init=False)

    def __post_init__(self) -> None:
        _validate_identity(self.dataset_id, "dataset_id")
        _validate_identity(self.name, "name")
        if self.schema_version not in {SCHEMA_VERSION, LEGACY_SCHEMA_VERSION}:
            raise ValueError(f"Unsupported schema_version: {self.schema_version}")
        _validate_parameters(self.parameters, expected_scope="project_prototype")
        object.__setattr__(self, "parameters", MappingProxyType(dict(self.parameters)))
        _validate_record_extensions(
            self.parameters, self.conflicts, self.extraction_candidates,
            schema_version=self.schema_version,
        )

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(_to_document(self), indent=indent, ensure_ascii=False, allow_nan=False)

    @classmethod
    def from_json(cls, content: str) -> "PrototypeDataset":
        data = json.loads(content)
        _validate_document(data, "project_prototype")
        return cls(
            data["record_id"], data["name"], _decode_parameters(
                data["parameters"], schema_version=data["schema_version"],
            ),
            data["schema_version"],
            _decode_conflicts(data.get("conflicts", [])),
            _decode_extraction_candidates(data.get("extraction_candidates", [])),
        )

    def migrate_to_v1_1(self) -> "PrototypeDataset":
        """Explicitly upgrade a V1.0 record without populating unknown metadata."""
        if self.schema_version == SCHEMA_VERSION:
            return self
        return replace(self, schema_version=SCHEMA_VERSION)


def _validate_identity(value: Any, name: str) -> None:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{name} must be non-empty text without surrounding whitespace.")


def _validate_parameters(parameters: Mapping[str, ContractValue], *, expected_scope: str) -> None:
    if not isinstance(parameters, Mapping):
        raise ValueError("parameters must be a mapping.")
    for key, item in parameters.items():
        definition = field_definition(key)
        if not isinstance(item, ContractValue):
            raise ValueError(f"{key} must be a ContractValue.")
        if key in {
            "elevator.counterweight_balance_fraction",
            "traffic.average_occupancy",
        } and item.unit != "fraction":
            raise ValueError(f"{key} requires fraction units; h/day is not valid.")
        if definition.kind != "number" and (
            item.uncertainty is not None or item.uncertainty_unit is not None
        ):
            raise ValueError(f"{key} does not support numeric uncertainty.")
        if item.value is None:
            if item.status is not ParameterStatus.UNKNOWN:
                raise ValueError(f"{key}: missing value must have Unknown status.")
            if definition.dimension is None:
                if item.unit != definition.unit:
                    raise ValueError(f"{key} requires unit marker {definition.unit!r}.")
            elif normalize(0, item.unit).dimension != definition.dimension:
                raise ValueError(f"{key} has an incompatible or unsupported unit.")
            continue
        if definition.kind == "number":
            if isinstance(item.value, bool) or not isinstance(item.value, numbers.Real):
                raise ValueError(f"{key} must have a numeric value.")
            try:
                value = float(item.value)
            except (OverflowError, TypeError, ValueError) as exc:
                raise ValueError(f"{key} must be representable as a finite number.") from exc
            if not math.isfinite(value):
                raise ValueError(f"{key} must be finite.")
            if definition.dimension is not None:
                quantity = normalize(value, item.unit)
                if quantity.dimension != definition.dimension:
                    raise ValueError(f"{key} has inconsistent physical dimension.")
                # FieldDefinition limits are expressed in its declared canonical
                # unit. Compare there without changing the stored value/unit.
                value_in_field_unit = convert(value, item.unit, definition.unit)
            else:
                if item.unit != definition.unit:
                    raise ValueError(f"{key} requires unit marker {definition.unit!r}.")
                value_in_field_unit = value
            if key in {"building.floor_count", "supply.phases"} and not value_in_field_unit.is_integer():
                raise ValueError(f"{key} must be an integer count.")
            if definition.minimum is not None and value_in_field_unit < definition.minimum:
                raise ValueError(f"{key} must be >= {definition.minimum} {definition.unit}.")
            if definition.maximum is not None and value_in_field_unit > definition.maximum:
                raise ValueError(f"{key} must be <= {definition.maximum} {definition.unit}.")
            if item.uncertainty is not None and definition.dimension is not None:
                normalized_uncertainty = normalize(item.uncertainty, item.uncertainty_unit or "")
                if normalized_uncertainty.dimension != definition.dimension:
                    raise ValueError(f"{key} uncertainty has incompatible dimension.")
        elif definition.kind == "text":
            if item.unit != definition.unit:
                raise ValueError(f"{key} requires unit marker {definition.unit!r}.")
            if not isinstance(item.value, str) or not item.value.strip():
                raise ValueError(f"{key} must be non-empty text.")
            if definition.choices and item.value not in definition.choices:
                raise ValueError(f"{key} must be one of {definition.choices}.")
            if key.endswith("effective_from"):
                try:
                    date.fromisoformat(item.value)
                except ValueError as exc:
                    raise ValueError(f"{key} must be an ISO 8601 date.") from exc
        elif definition.kind == "boolean":
            if item.unit != definition.unit:
                raise ValueError(f"{key} requires unit marker {definition.unit!r}.")
            if not isinstance(item.value, bool):
                raise ValueError(f"{key} must be boolean.")
        if item.status in {
            ParameterStatus.MEASURED,
            ParameterStatus.DATASHEET_VERIFIED,
            ParameterStatus.DERIVED,
            ParameterStatus.APPROVED_DEFAULT,
        } and item.source is None:
            raise ValueError(f"{key}: {item.status.value} status requires a source reference.")


def _validate_candidate_value(parameter_id: str, value: Any, unit: str) -> None:
    definition = field_definition(parameter_id)
    if not isinstance(unit, str) or not unit:
        raise ValueError(f"{parameter_id} candidate requires an explicit unit.")
    if parameter_id in {
        "elevator.counterweight_balance_fraction",
        "traffic.average_occupancy",
    } and unit != "fraction":
        raise ValueError(f"{parameter_id} candidate requires fraction units; h/day is not valid.")
    if value is None:
        if definition.dimension is None:
            if unit != definition.unit:
                raise ValueError(f"{parameter_id} requires unit marker {definition.unit!r}.")
        elif normalize(0, unit).dimension != definition.dimension:
            raise ValueError(f"{parameter_id} candidate has an incompatible unit.")
        return  # unreadable/unparsed extraction remains a candidate, not a value
    if definition.kind == "number":
        if isinstance(value, bool) or not isinstance(value, numbers.Real):
            raise ValueError(f"{parameter_id} extracted candidate must be numeric.")
        try:
            numeric = float(value)
        except (OverflowError, TypeError, ValueError) as exc:
            raise ValueError(f"{parameter_id} candidate is not representable.") from exc
        if not math.isfinite(numeric):
            raise ValueError(f"{parameter_id} candidate must be finite.")
        if definition.dimension is not None:
            if normalize(numeric, unit).dimension != definition.dimension:
                raise ValueError(f"{parameter_id} candidate has incompatible dimensions.")
            value_in_field_unit = convert(numeric, unit, definition.unit)
        else:
            if unit != definition.unit:
                raise ValueError(f"{parameter_id} candidate requires unit {definition.unit!r}.")
            value_in_field_unit = numeric
        if parameter_id in {"building.floor_count", "supply.phases"} and not value_in_field_unit.is_integer():
            raise ValueError(f"{parameter_id} candidate must be integer-valued.")
        if definition.minimum is not None and value_in_field_unit < definition.minimum:
            raise ValueError(
                f"{parameter_id} candidate is below its allowed minimum "
                f"of {definition.minimum} {definition.unit}."
            )
        if definition.maximum is not None and value_in_field_unit > definition.maximum:
            raise ValueError(
                f"{parameter_id} candidate is above its allowed maximum "
                f"of {definition.maximum} {definition.unit}."
            )
    elif unit != definition.unit:
        raise ValueError(f"{parameter_id} requires unit marker {definition.unit!r}.")
    elif definition.kind == "text":
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{parameter_id} candidate must be non-empty text.")
        if definition.choices and value not in definition.choices:
            raise ValueError(f"{parameter_id} candidate is not an allowed choice.")
    elif definition.kind == "boolean" and not isinstance(value, bool):
        raise ValueError(f"{parameter_id} candidate must be boolean.")


def _validate_record_extensions(
    parameters: Mapping[str, ContractValue],
    conflicts: tuple[SourceConflict, ...],
    extraction_candidates: tuple[ExtractionCandidate, ...],
    *,
    schema_version: str,
) -> None:
    if not isinstance(conflicts, tuple) or not isinstance(extraction_candidates, tuple):
        raise ValueError("conflicts and extraction_candidates must be immutable tuples.")
    if schema_version == LEGACY_SCHEMA_VERSION and (conflicts or extraction_candidates):
        raise ValueError("V1.0 records cannot contain V1.1 conflict/extraction metadata.")
    if schema_version == LEGACY_SCHEMA_VERSION:
        default_basis = EngineeringBasis()
        for item in parameters.values():
            source = item.source
            if item.basis != default_basis or (
                source is not None and any((
                    source.document_id, source.title, source.revision, source.version,
                    source.source_date, source.table,
                ))
            ):
                raise ValueError("Migrate the record to V1.1 before storing extended metadata.")
    seen_conflicts: set[str] = set()
    for conflict in conflicts:
        if not isinstance(conflict, SourceConflict):
            raise ValueError("Every conflict must be a SourceConflict.")
        field_definition(conflict.parameter_id)
        if conflict.parameter_id in seen_conflicts:
            raise ValueError(f"Duplicate source conflict for {conflict.parameter_id}.")
        seen_conflicts.add(conflict.parameter_id)
        for candidate in conflict.candidates:
            _validate_parameters({candidate.parameter_id: candidate.value}, expected_scope="")
        canonical_values = []
        definition = field_definition(conflict.parameter_id)
        for candidate in conflict.candidates:
            value = candidate.value.value
            if definition.kind == "number":
                value = normalize(value, candidate.value.unit).si_value
            canonical_values.append(value)
        if len({(type(v).__name__, repr(v)) for v in canonical_values}) == 1:
            raise ValueError("SourceConflict candidates do not contain competing values.")
        selected = next(
            (c for c in conflict.candidates if c.candidate_id == conflict.selected_candidate_id),
            None,
        )
        current = parameters.get(conflict.parameter_id)
        if conflict.selected_candidate_id is None and current is not None and current.value is not None:
            raise ValueError(
                f"Unresolved conflict for {conflict.parameter_id} cannot coexist with a selected parameter value."
            )
        if selected is not None and current is not None and current.value is not None:
            if current != selected.value:
                raise ValueError(
                    f"{conflict.parameter_id} value differs from the explicitly selected conflict candidate."
                )
    suspension_value = parameters.get("elevator.suspension_ratio")
    if suspension_value is not None and suspension_value.value is not None:
        declared = str(suspension_value.value).strip()
        typed = suspension_value.basis.suspension
        if declared in {"1:1", "2:1"} and typed is not None:
            expected = (
                SuspensionArrangement.ONE_TO_ONE if declared == "1:1"
                else SuspensionArrangement.TWO_TO_ONE
            )
            if typed.arrangement is not expected:
                raise ValueError("Suspension text and typed arrangement conflict.")
    candidate_ids: set[str] = set()
    for candidate in extraction_candidates:
        if not isinstance(candidate, ExtractionCandidate):
            raise ValueError("Every extraction candidate must be an ExtractionCandidate.")
        field_definition(candidate.parameter_id)
        if candidate.candidate_id in candidate_ids:
            raise ValueError("Extraction candidate IDs must be unique within a record.")
        candidate_ids.add(candidate.candidate_id)
        _validate_candidate_value(candidate.parameter_id, candidate.value, candidate.unit)


def validate_installation(installation: ElevatorInstallation) -> tuple[str, ...]:
    """Return absent required-for-coverage fields; no defaults are inserted."""
    if not isinstance(installation, ElevatorInstallation):
        raise ValueError("Expected ElevatorInstallation.")
    return tuple(key for key in FIELD_DICTIONARY if key not in installation.parameters)


def calculation_support(installation: ElevatorInstallation) -> Mapping[str, str]:
    """State supported scope honestly: this contract layer has no equipment models."""
    if not isinstance(installation, ElevatorInstallation):
        raise ValueError("Expected ElevatorInstallation.")
    return MappingProxyType({
        "status": "data_only_no_engineering_calculations",
        "reason": (
            "Schema validation does not certify physical suitability. No elevator "
            "configuration, including prototype-like or conventional systems, is "
            "enabled for regenerative or performance calculations by this layer."
        ),
    })


@dataclass(frozen=True)
class BasisIssue:
    parameter_id: str
    issue: str
    message: str


def validate_engineering_basis(
    record: ElevatorInstallation | PrototypeDataset,
) -> tuple[BasisIssue, ...]:
    """Report unresolved interpretations; never infer or repair an engineering basis."""
    if not isinstance(record, (ElevatorInstallation, PrototypeDataset)):
        raise ValueError("Expected ElevatorInstallation or PrototypeDataset.")
    issues: list[BasisIssue] = []

    basis_applicability = {
        "motor_power_basis": ("motor.rated_power",),
        "voltage_basis": ("supply.voltage",),
        "counterweight_convention": ("elevator.counterweight_mass",),
        "suspension": ("elevator.suspension_ratio",),
        "storage_capacity_basis": (
            "storage.capacity",
            "storage.nameplate_capacity",
            "storage.usable_capacity",
        ),
        "energy_boundary": (
            "electrical.energy_import",
            "electrical.energy_export",
            "electrical.energy_net",
        ),
        "energy_flow": (
            "electrical.energy_import",
            "electrical.energy_export",
            "electrical.energy_net",
        ),
    }
    for parameter_id, item in record.parameters.items():
        for attr, applicable_ids in basis_applicability.items():
            value = getattr(item.basis, attr)
            if value is not None and parameter_id not in applicable_ids:
                issues.append(BasisIssue(
                    parameter_id,
                    f"unexpected_{attr}",
                    f"{attr} is not applicable to {parameter_id}.",
                ))
        if (
            (item.basis.measurement_period_start is not None
             or item.basis.measurement_period_end is not None)
            and parameter_id not in {
                "electrical.energy_import",
                "electrical.energy_export",
                "electrical.energy_net",
            }
        ):
            issues.append(BasisIssue(
                parameter_id,
                "unexpected_measurement_period",
                f"Measurement-period metadata is not applicable to {parameter_id}.",
            ))

    def require(parameter_id: str, attr: str, description: str) -> None:
        item = record.parameters.get(parameter_id)
        if item is None or item.value is None:
            return
        value = getattr(item.basis, attr)
        if value is None or (
            isinstance(value, Enum) and value.value == "unknown"
        ):
            issues.append(BasisIssue(parameter_id, f"missing_{attr}", description))

    require(
        "motor.rated_power", "motor_power_basis",
        "Specify whether motor power is shaft output or electrical input.",
    )
    require(
        "supply.voltage", "voltage_basis",
        "Specify line-to-line, line/phase-to-neutral, or DC-bus voltage basis.",
    )
    require(
        "elevator.counterweight_mass", "counterweight_convention",
        "Specify the counterweight mass/balance convention; do not infer a fraction.",
    )
    require(
        "elevator.suspension_ratio", "suspension",
        "Specify typed suspension/reeving arrangement, or mark it explicitly unknown.",
    )
    require(
        "storage.capacity", "storage_capacity_basis",
        "Specify whether generic storage capacity is nameplate or usable.",
    )
    energy_flow_expected = {
        "electrical.energy_import": EnergyFlow.IMPORT,
        "electrical.energy_export": EnergyFlow.EXPORT,
        "electrical.energy_net": EnergyFlow.NET_IMPORT_POSITIVE,
    }
    for parameter_id, expected_flow in energy_flow_expected.items():
        item = record.parameters.get(parameter_id)
        if item is None or item.value is None:
            continue
        if item.basis.energy_boundary is None or item.basis.energy_boundary is EnergyBoundary.UNKNOWN:
            issues.append(BasisIssue(
                parameter_id, "missing_energy_boundary",
                "Specify where the energy measurement is taken (grid, supply, drive, DC bus, motor, or storage).",
            ))
        elif item.basis.energy_boundary is EnergyBoundary.OTHER and not item.note.strip():
            issues.append(BasisIssue(
                parameter_id, "undescribed_other_boundary",
                "Describe the custom energy measurement boundary in the parameter note.",
            ))
        if item.basis.energy_flow is None or item.basis.energy_flow is EnergyFlow.UNKNOWN:
            issues.append(BasisIssue(
                parameter_id, "missing_energy_flow",
                "Specify import, export, or net-import-positive flow convention.",
            ))
        elif item.basis.energy_flow is not expected_flow:
            issues.append(BasisIssue(
                parameter_id, "energy_flow_mismatch",
                f"This field requires flow classification {expected_flow.value!r}.",
            ))
        if not item.basis.measurement_period_start or not item.basis.measurement_period_end:
            issues.append(BasisIssue(
                parameter_id, "missing_measurement_period",
                "Specify both start and end of the energy measurement interval.",
            ))
    condition_sensitive = {
        "elevator.rated_speed",
        "motor.rated_power", "motor.rated_torque", "motor.rated_speed",
        "supply.voltage", "supply.frequency",
        "electrical.energy_import", "electrical.energy_export", "electrical.energy_net",
    }
    for parameter_id in condition_sensitive:
        item = record.parameters.get(parameter_id)
        if item is not None and item.value is not None:
            condition = item.basis.operating_condition
            if condition is None or condition is OperatingConditionBasis.UNKNOWN:
                issues.append(BasisIssue(
                    parameter_id, "missing_operating_condition",
                    "Identify the rated/nameplate, measured-test, measured-operating, or simulated condition.",
                ))
            elif (
                item.status is ParameterStatus.MEASURED
                and condition not in {
                    OperatingConditionBasis.MEASURED_RATED_TEST,
                    OperatingConditionBasis.MEASURED_OPERATING,
                }
            ):
                issues.append(BasisIssue(
                    parameter_id, "evidence_condition_mismatch",
                    "Measured status requires a measured rated-test or measured-operating condition.",
                ))
            elif (
                item.status is ParameterStatus.DATASHEET_VERIFIED
                and condition not in {
                    OperatingConditionBasis.RATED,
                    OperatingConditionBasis.NAMEPLATE,
                }
            ):
                issues.append(BasisIssue(
                    parameter_id, "evidence_condition_mismatch",
                    "Datasheet Verified status requires a rated or nameplate condition.",
                ))
    counterweight = record.parameters.get("elevator.counterweight_mass")
    if (
        counterweight is not None
        and counterweight.value is not None
        and counterweight.basis.counterweight_convention
        is CounterweightConvention.CAR_MASS_PLUS_BALANCE_FRACTION_OF_RATED_CAPACITY
        and (
            "elevator.counterweight_balance_fraction" not in record.parameters
            or record.parameters["elevator.counterweight_balance_fraction"].value is None
        )
    ):
        issues.append(BasisIssue(
            "elevator.counterweight_balance_fraction",
            "missing_balance_fraction",
            "The selected counterweight convention references a balance fraction, but that parameter is unknown.",
        ))
    if counterweight is not None and counterweight.value is not None:
        if (
            counterweight.basis.counterweight_convention is CounterweightConvention.CUSTOM
            and not counterweight.note.strip()
        ):
            issues.append(BasisIssue(
                "elevator.counterweight_mass", "undescribed_custom_convention",
                "Describe the custom counterweight convention in the parameter note.",
            ))
    suspension_value = record.parameters.get("elevator.suspension_ratio")
    if suspension_value is not None and suspension_value.value is not None:
        suspension = suspension_value.basis.suspension
        if suspension is not None:
            if suspension.arrangement is SuspensionArrangement.UNKNOWN:
                issues.append(BasisIssue(
                    "elevator.suspension_ratio",
                    "unknown_suspension_arrangement",
                    "Suspension arrangement is explicitly unknown; verify and record it before interpreting reeving.",
                ))
            elif (
                suspension.arrangement is SuspensionArrangement.OTHER
                and not (suspension.note or "").strip()
            ):
                issues.append(BasisIssue(
                    "elevator.suspension_ratio", "undescribed_other_suspension",
                    "Describe the nonstandard suspension arrangement in its note.",
                ))
    for parameter_id, expected_basis in (
        ("storage.nameplate_capacity", StorageCapacityBasis.NAMEPLATE),
        ("storage.usable_capacity", StorageCapacityBasis.USABLE),
    ):
        item = record.parameters.get(parameter_id)
        if item is not None and item.value is not None:
            basis = item.basis.storage_capacity_basis
            if basis is not None and basis not in {expected_basis, StorageCapacityBasis.UNKNOWN}:
                issues.append(BasisIssue(
                    parameter_id, "storage_capacity_basis_mismatch",
                    f"Field identity conflicts with storage basis {basis.value!r}.",
                ))
            if basis is StorageCapacityBasis.UNKNOWN:
                issues.append(BasisIssue(
                    parameter_id, "unknown_storage_capacity_basis",
                    "Storage capacity basis is explicitly marked unknown.",
                ))
    return tuple(issues)


def _source_document(source_ref: SourceReference, *, extended: bool) -> dict[str, Any]:
    source = {
        "source": source_ref.source, "page": source_ref.page,
        "section": source_ref.section, "sheet": source_ref.sheet,
        "cell_range": source_ref.cell_range, "record_id": source_ref.record_id,
    }
    if extended:
        source.update({
            "document_id": source_ref.document_id, "title": source_ref.title,
            "revision": source_ref.revision, "version": source_ref.version,
            "source_date": source_ref.source_date, "table": source_ref.table,
        })
    return source


def _basis_document(basis: EngineeringBasis) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for name in (
        "operating_condition", "motor_power_basis", "voltage_basis",
        "counterweight_convention", "storage_capacity_basis", "energy_boundary",
        "energy_flow",
    ):
        value = getattr(basis, name)
        result[name] = value.value if value is not None else None
    suspension = basis.suspension
    result["suspension"] = None if suspension is None else {
        "arrangement": suspension.arrangement.value,
        "ratio_numerator": suspension.ratio_numerator,
        "ratio_denominator": suspension.ratio_denominator,
        "rope_count": suspension.rope_count,
        "note": suspension.note,
    }
    result["measurement_period_start"] = basis.measurement_period_start
    result["measurement_period_end"] = basis.measurement_period_end
    return result


def _value_document(item: ContractValue, *, extended: bool) -> dict[str, Any]:
    source = None if item.source is None else _source_document(item.source, extended=extended)
    result = {
        "value": item.value, "unit": item.unit, "status": item.status.value,
        "source": source, "uncertainty": item.uncertainty,
        "uncertainty_unit": item.uncertainty_unit,
        "user_confirmed": item.user_confirmed, "note": item.note,
    }
    if extended:
        result["basis"] = _basis_document(item.basis)
    return result


def _to_document(record: ElevatorInstallation | PrototypeDataset) -> dict[str, Any]:
    extended = record.schema_version == SCHEMA_VERSION
    document = {
        "schema_version": record.schema_version, "scope": record.scope,
        "record_id": record.installation_id if isinstance(record, ElevatorInstallation) else record.dataset_id,
        "name": record.name,
        "parameters": {
            key: _value_document(value, extended=extended)
            for key, value in record.parameters.items()
        },
    }
    if extended:
        document["conflicts"] = [_conflict_document(conflict) for conflict in record.conflicts]
        document["extraction_candidates"] = [
            _extraction_candidate_document(candidate)
            for candidate in record.extraction_candidates
        ]
    return document


def _conflict_document(conflict: SourceConflict) -> dict[str, Any]:
    return {
        "parameter_id": conflict.parameter_id,
        "candidates": [{
            "candidate_id": c.candidate_id,
            "parameter_id": c.parameter_id,
            "value": _value_document(c.value, extended=True),
        } for c in conflict.candidates],
        "selected_candidate_id": conflict.selected_candidate_id,
        "resolution_note": conflict.resolution_note,
        "resolved_by": conflict.resolved_by,
        "resolved_at": conflict.resolved_at,
    }


def _extraction_candidate_document(candidate: ExtractionCandidate) -> dict[str, Any]:
    return {
        "candidate_id": candidate.candidate_id,
        "parameter_id": candidate.parameter_id,
        "raw_text": candidate.raw_text,
        "value": candidate.value,
        "unit": candidate.unit,
        "source": _source_document(candidate.source, extended=True),
        "method": candidate.method.value,
        "review_status": candidate.review_status.value,
        "tool_name": candidate.tool_name,
        "reviewer": candidate.reviewer,
        "reviewed_at": candidate.reviewed_at,
        "review_note": candidate.review_note,
    }


def _validate_document(data: Any, expected_scope: str) -> None:
    if not isinstance(data, dict):
        raise ValueError("Invalid contract document; expected a JSON object.")
    schema_version = data.get("schema_version")
    if not isinstance(schema_version, str) or schema_version not in {
        SCHEMA_VERSION, LEGACY_SCHEMA_VERSION,
    }:
        raise ValueError("Invalid contract document or unsupported schema_version.")
    allowed_keys = (
        _DOCUMENT_KEYS_V1_0
        if schema_version == LEGACY_SCHEMA_VERSION
        else _DOCUMENT_KEYS_V1_1
    )
    _reject_unrecognized_keys(data, allowed_keys, "contract document")
    if data.get("scope") != expected_scope:
        raise ValueError(f"Expected document scope {expected_scope!r}.")
    if not isinstance(data.get("record_id"), str) or not isinstance(data.get("name"), str):
        raise ValueError("Contract document requires record_id and name.")
    if not isinstance(data.get("parameters"), dict):
        raise ValueError("Contract document parameters must be an object.")


def _reject_unrecognized_keys(
    data: Mapping[str, Any],
    allowed_keys: frozenset[str],
    context: str,
) -> None:
    unrecognized = set(data) - allowed_keys
    if unrecognized:
        names = ", ".join(sorted(str(key) for key in unrecognized))
        raise ValueError(f"{context} contains unrecognized key(s): {names}.")


def _decode_source_reference(
    raw: Any,
    *,
    schema_version: str,
) -> SourceReference:
    if not isinstance(raw, dict):
        raise ValueError("source metadata must be a JSON object.")
    allowed_keys = (
        _SOURCE_REFERENCE_KEYS_V1_0
        if schema_version == LEGACY_SCHEMA_VERSION
        else _SOURCE_REFERENCE_KEYS_V1_1
    )
    _reject_unrecognized_keys(raw, allowed_keys, "source metadata")
    if "source" not in raw:
        raise ValueError("source metadata requires the 'source' key.")
    return SourceReference(**raw)


def _decode_parameters(
    raw: dict[str, Any],
    *,
    schema_version: str,
) -> dict[str, ContractValue]:
    result: dict[str, ContractValue] = {}
    allowed_value_keys = (
        _PARAMETER_VALUE_KEYS_V1_0
        if schema_version == LEGACY_SCHEMA_VERSION
        else _PARAMETER_VALUE_KEYS_V1_1
    )
    for key, data in raw.items():
        if not isinstance(data, dict):
            raise ValueError(f"{key} must be a parameter object.")
        _reject_unrecognized_keys(data, allowed_value_keys, f"{key} parameter value")
        source_raw = data.get("source")
        source = (
            _decode_source_reference(source_raw, schema_version=schema_version)
            if source_raw is not None else None
        )
        if "basis" in data:
            basis_raw = data["basis"]
            if not isinstance(basis_raw, dict):
                raise ValueError(f"{key} basis metadata must be a JSON object.")
        else:
            # V1.1 retains the prior optional-basis behavior; V1.0 does not
            # allow the V1.1 basis key at all.
            basis_raw = {}
        result[key] = ContractValue(
            value=data.get("value"), unit=data.get("unit"),
            status=ParameterStatus(data.get("status")), source=source,
            uncertainty=data.get("uncertainty"),
            uncertainty_unit=data.get("uncertainty_unit"),
            user_confirmed=data.get("user_confirmed", False), note=data.get("note", ""),
            basis=_decode_basis(basis_raw),
        )
    return result


def _decode_basis(raw: Mapping[str, Any]) -> EngineeringBasis:
    if not isinstance(raw, dict):
        raise ValueError("basis metadata must be a JSON object.")
    _reject_unrecognized_keys(raw, _BASIS_KEYS, "basis metadata")
    enum_fields = {
        "operating_condition": OperatingConditionBasis,
        "motor_power_basis": MotorPowerBasis,
        "voltage_basis": VoltageBasis,
        "counterweight_convention": CounterweightConvention,
        "storage_capacity_basis": StorageCapacityBasis,
        "energy_boundary": EnergyBoundary,
        "energy_flow": EnergyFlow,
    }
    values = {
        name: enum_type(raw[name]) if raw.get(name) is not None else None
        for name, enum_type in enum_fields.items()
    }
    suspension_raw = raw.get("suspension")
    if suspension_raw is not None and not isinstance(suspension_raw, dict):
        raise ValueError("suspension metadata must be a JSON object or null.")
    if suspension_raw is not None:
        _reject_unrecognized_keys(suspension_raw, _SUSPENSION_KEYS, "suspension metadata")
        if "arrangement" not in suspension_raw:
            raise ValueError("suspension metadata requires the 'arrangement' key.")
    suspension = (
        None if suspension_raw is None else SuspensionConfiguration(
            arrangement=SuspensionArrangement(suspension_raw["arrangement"]),
            ratio_numerator=suspension_raw.get("ratio_numerator"),
            ratio_denominator=suspension_raw.get("ratio_denominator"),
            rope_count=suspension_raw.get("rope_count"),
            note=suspension_raw.get("note"),
        )
    )
    return EngineeringBasis(
        **values,
        suspension=suspension,
        measurement_period_start=raw.get("measurement_period_start"),
        measurement_period_end=raw.get("measurement_period_end"),
    )


def _decode_conflicts(raw: Any) -> tuple[SourceConflict, ...]:
    if not isinstance(raw, list):
        raise ValueError("conflicts must be a JSON array.")
    conflicts = []
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError("Invalid source conflict record.")
        _reject_unrecognized_keys(item, _CONFLICT_KEYS, "source conflict")
        if not {"parameter_id", "candidates"} <= item.keys() or not isinstance(
            item.get("candidates"), list
        ):
            raise ValueError("Source conflict requires parameter_id and a candidates array.")
        for candidate in item["candidates"]:
            if not isinstance(candidate, dict):
                raise ValueError("Source conflict candidates must be JSON objects.")
            _reject_unrecognized_keys(
                candidate, _CONFLICT_CANDIDATE_KEYS, "source conflict candidate",
            )
            if not {"candidate_id", "parameter_id", "value"} <= candidate.keys():
                raise ValueError(
                    "Source conflict candidates require candidate_id, parameter_id, and value."
                )
        candidates = tuple(
            ConflictCandidate(
                candidate_id=candidate["candidate_id"],
                parameter_id=candidate["parameter_id"],
                value=_decode_parameters(
                    {candidate["parameter_id"]: candidate["value"]},
                    schema_version=SCHEMA_VERSION,
                )[candidate["parameter_id"]],
            )
            for candidate in item["candidates"]
        )
        conflicts.append(SourceConflict(
            parameter_id=item["parameter_id"],
            candidates=candidates,
            selected_candidate_id=item.get("selected_candidate_id"),
            resolution_note=item.get("resolution_note"),
            resolved_by=item.get("resolved_by"),
            resolved_at=item.get("resolved_at"),
        ))
    return tuple(conflicts)


def _decode_extraction_candidates(raw: Any) -> tuple[ExtractionCandidate, ...]:
    if not isinstance(raw, list):
        raise ValueError("extraction_candidates must be a JSON array.")
    candidates = []
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError("Invalid extraction candidate record.")
        _reject_unrecognized_keys(
            item, _EXTRACTION_CANDIDATE_KEYS, "extraction candidate",
        )
        required_keys = {"candidate_id", "parameter_id", "raw_text", "unit", "source", "method"}
        if not required_keys <= item.keys():
            raise ValueError(
                "Extraction candidate requires candidate_id, parameter_id, raw_text, "
                "unit, source, and method."
            )
        candidates.append(ExtractionCandidate(
            candidate_id=item["candidate_id"],
            parameter_id=item["parameter_id"],
            raw_text=item["raw_text"],
            value=item.get("value"),
            unit=item["unit"],
            source=_decode_source_reference(item["source"], schema_version=SCHEMA_VERSION),
            method=ExtractionMethod(item["method"]),
            review_status=ExtractionReviewStatus(item.get("review_status", "pending")),
            tool_name=item.get("tool_name"),
            reviewer=item.get("reviewer"),
            reviewed_at=item.get("reviewed_at"),
            review_note=item.get("review_note"),
        ))
    return tuple(candidates)
