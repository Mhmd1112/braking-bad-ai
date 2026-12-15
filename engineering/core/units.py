"""Explicit, finite unit registry with validated SI normalization."""

from __future__ import annotations

import math
import numbers
from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping


class UnitValidationError(ValueError):
    """Invalid numeric value or unit metadata."""


class UnitConversionError(UnitValidationError):
    """Conversion overflow, underflow, or incompatible conversion."""


@dataclass(frozen=True)
class UnitDefinition:
    dimension: str
    scale_to_si: float
    offset_to_si: float = 0.0
    absolute_temperature: bool = False


UNITS: Mapping[str, UnitDefinition] = MappingProxyType({
    "kg": UnitDefinition("mass", 1.0), "g": UnitDefinition("mass", 0.001),
    "t": UnitDefinition("mass", 1000.0),
    "m": UnitDefinition("length", 1.0), "cm": UnitDefinition("length", 0.01),
    "mm": UnitDefinition("length", 0.001), "km": UnitDefinition("length", 1000.0),
    "s": UnitDefinition("time", 1.0), "min": UnitDefinition("time", 60.0),
    "h": UnitDefinition("time", 3600.0),
    "m/s": UnitDefinition("speed", 1.0),
    "km/h": UnitDefinition("speed", 1.0 / 3.6),
    "m/s^2": UnitDefinition("acceleration", 1.0),
    "kg*m/s^2": UnitDefinition("force", 1.0), "N": UnitDefinition("force", 1.0),
    "N*m": UnitDefinition("torque", 1.0),
    "W": UnitDefinition("power", 1.0), "kW": UnitDefinition("power", 1000.0),
    "V": UnitDefinition("voltage", 1.0), "kV": UnitDefinition("voltage", 1000.0),
    "A": UnitDefinition("current", 1.0),
    "Hz": UnitDefinition("frequency", 1.0),
    "rad/s": UnitDefinition("angular_speed", 1.0),
    "rpm": UnitDefinition("angular_speed", 2.0 * math.pi / 60.0),
    "count": UnitDefinition("count", 1.0), "floor": UnitDefinition("count", 1.0),
    "1": UnitDefinition("dimensionless", 1.0),
    "%": UnitDefinition("dimensionless", 0.01),
    "fraction": UnitDefinition("operating_fraction", 1.0),
    "h/day": UnitDefinition("operating_fraction", 1.0 / 24.0),
    "trips/s": UnitDefinition("traffic_rate", 1.0),
    "trips/day": UnitDefinition("traffic_rate", 1.0 / 86400.0),
    "currency/kWh": UnitDefinition("tariff_energy", 1.0),
    "currency/kW/month": UnitDefinition("tariff_demand", 1.0),
    "J": UnitDefinition("energy", 1.0), "Wh": UnitDefinition("energy", 3600.0),
    "kWh": UnitDefinition("energy", 3_600_000.0),
    "degC": UnitDefinition("absolute_temperature", 1.0, 273.15, True),
    "K": UnitDefinition("absolute_temperature", 1.0, 0.0, True),
    "delta_degC": UnitDefinition("temperature_difference", 1.0),
    "delta_K": UnitDefinition("temperature_difference", 1.0),
})

SI_UNITS: Mapping[str, str] = MappingProxyType({
    "mass": "kg", "length": "m", "time": "s", "speed": "m/s",
    "acceleration": "m/s^2", "force": "N", "energy": "J",
    "torque": "N*m", "power": "W", "voltage": "V", "current": "A",
    "frequency": "Hz", "angular_speed": "rad/s", "count": "count",
    "dimensionless": "1", "operating_fraction": "fraction",
    "traffic_rate": "trips/s", "tariff_energy": "currency/kWh",
    "tariff_demand": "currency/kW/month",
    "absolute_temperature": "K", "temperature_difference": "delta_K",
})


def _numeric(value: object, label: str = "Quantity") -> float:
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise UnitValidationError(f"{label} must be a real numeric value (not bool).")
    try:
        result = float(value)
    except (OverflowError, TypeError, ValueError) as exc:
        raise UnitValidationError(f"{label} cannot be represented as a finite float.") from exc
    if not math.isfinite(result):
        raise UnitValidationError(f"{label} must be finite.")
    return result


def _apply(value: float, definition: UnitDefinition, *, label: str) -> float:
    scaled = value * definition.scale_to_si
    if value != 0.0 and scaled == 0.0:
        raise UnitConversionError(f"{label} underflowed during unit conversion.")
    result = scaled + definition.offset_to_si
    if not math.isfinite(result):
        raise UnitConversionError(f"{label} overflowed during unit conversion.")
    if definition.absolute_temperature and result < 0.0:
        raise UnitValidationError("Absolute temperature cannot be below 0 K.")
    return result


def convert(value: float, from_unit: str, to_unit: str) -> float:
    """Convert registered compatible units; absolute and delta temperatures differ."""
    numeric = _numeric(value)
    if not isinstance(from_unit, str) or not isinstance(to_unit, str):
        raise UnitValidationError("Unit identifiers must be strings.")
    try:
        source, target = UNITS[from_unit], UNITS[to_unit]
    except KeyError as exc:
        missing = exc.args[0]
        raise UnitValidationError(f"Unsupported unit: {missing}") from exc
    if source.dimension != target.dimension:
        raise UnitConversionError(f"Incompatible units: {from_unit} and {to_unit}.")
    si = _apply(numeric, source, label="Input")
    shifted = si - target.offset_to_si
    if not math.isfinite(shifted):
        raise UnitConversionError("Conversion overflowed.")
    result = shifted / target.scale_to_si
    if not math.isfinite(result):
        raise UnitConversionError("Conversion overflowed.")
    if shifted != 0.0 and result == 0.0:
        raise UnitConversionError("Conversion underflowed.")
    return result


@dataclass(frozen=True)
class Quantity:
    original_value: float
    original_unit: str
    si_value: float
    si_unit: str
    dimension: str

    def __post_init__(self) -> None:
        original = _numeric(self.original_value, "original_value")
        normalized = _numeric(self.si_value, "si_value")
        if not isinstance(self.original_unit, str) or self.original_unit not in UNITS:
            raise UnitValidationError(f"Unsupported unit: {self.original_unit}")
        definition = UNITS[self.original_unit]
        if self.dimension != definition.dimension:
            raise UnitValidationError("Quantity dimension does not match original unit.")
        expected_unit = SI_UNITS[definition.dimension]
        if self.si_unit != expected_unit:
            raise UnitValidationError(f"SI unit for {definition.dimension} must be {expected_unit}.")
        expected_value = _apply(original, definition, label="Original value")
        if not math.isclose(normalized, expected_value, rel_tol=1e-12, abs_tol=0.0):
            raise UnitValidationError("SI value is inconsistent with original value and unit.")


def normalize(value: float, unit: str) -> Quantity:
    """Retain original value/unit and create internally consistent SI metadata."""
    numeric = _numeric(value)
    if not isinstance(unit, str):
        raise UnitValidationError("Unit identifier must be a string.")
    try:
        definition = UNITS[unit]
    except KeyError as exc:
        raise UnitValidationError(f"Unsupported unit: {unit}") from exc
    si_value = _apply(numeric, definition, label="Input")
    return Quantity(numeric, unit, si_value, SI_UNITS[definition.dimension], definition.dimension)
