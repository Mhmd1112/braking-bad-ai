"""Small explicit SI conversion registry; unsupported units are rejected."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class UnitDefinition:
    dimension: str
    scale_to_si: float
    offset_to_si: float = 0.0


UNITS: dict[str, UnitDefinition] = {
    "kg": UnitDefinition("mass", 1.0),
    "g": UnitDefinition("mass", 0.001),
    "t": UnitDefinition("mass", 1000.0),
    "m": UnitDefinition("length", 1.0),
    "cm": UnitDefinition("length", 0.01),
    "mm": UnitDefinition("length", 0.001),
    "km": UnitDefinition("length", 1000.0),
    "s": UnitDefinition("time", 1.0),
    "min": UnitDefinition("time", 60.0),
    "h": UnitDefinition("time", 3600.0),
    "m/s": UnitDefinition("speed", 1.0),
    "km/h": UnitDefinition("speed", 1.0 / 3.6),
    "kg*m/s^2": UnitDefinition("force", 1.0),
    "N": UnitDefinition("force", 1.0),
    "J": UnitDefinition("energy", 1.0),
    "Wh": UnitDefinition("energy", 3600.0),
    "kWh": UnitDefinition("energy", 3_600_000.0),
    "degC": UnitDefinition("temperature", 1.0, 273.15),
    "K": UnitDefinition("temperature", 1.0),
}


@dataclass(frozen=True)
class Quantity:
    original_value: float
    original_unit: str
    si_value: float
    si_unit: str
    dimension: str


SI_UNITS = {
    "mass": "kg", "length": "m", "time": "s", "speed": "m/s",
    "acceleration": "m/s^2", "force": "N", "energy": "J",
    "temperature": "K",
}


def convert(value: float, from_unit: str, to_unit: str) -> float:
    """Convert between registered units of the same dimension."""
    if not math.isfinite(value):
        raise ValueError("Quantity must be finite.")
    try:
        source, target = UNITS[from_unit], UNITS[to_unit]
    except KeyError as exc:
        raise ValueError(f"Unsupported unit: {exc.args[0]}") from exc
    if source.dimension != target.dimension:
        raise ValueError(f"Incompatible units: {from_unit} and {to_unit}.")
    si = value * source.scale_to_si + source.offset_to_si
    return (si - target.offset_to_si) / target.scale_to_si


def normalize(value: float, unit: str) -> Quantity:
    """Retain original value/unit and return its normalized SI representation."""
    if unit not in UNITS:
        raise ValueError(f"Unsupported unit: {unit}")
    definition = UNITS[unit]
    si_value = value * definition.scale_to_si + definition.offset_to_si
    if not math.isfinite(value) or not math.isfinite(si_value):
        raise ValueError("Quantity must be finite.")
    return Quantity(value, unit, si_value, SI_UNITS[definition.dimension], definition.dimension)
