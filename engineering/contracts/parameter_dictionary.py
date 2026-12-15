"""Canonical field identifiers for the elevator installation data contract."""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal


@dataclass(frozen=True)
class FieldDefinition:
    category: str
    definition: str
    kind: Literal["number", "text", "boolean"]
    unit: str
    dimension: str | None
    choices: tuple[str, ...] = ()
    minimum: float | None = None
    maximum: float | None = None


# Canonical units are explicit. "not_applicable" is a unit marker for
# non-physical categorical/text metadata, not a convertible physical unit.
FIELD_DICTIONARY = MappingProxyType({
    "building.name": FieldDefinition("building", "Building name or identifier.", "text", "not_applicable", None),
    "building.country": FieldDefinition("building", "Country or jurisdiction.", "text", "not_applicable", None),
    "building.region": FieldDefinition("building", "State, province, or region.", "text", "not_applicable", None),
    "building.floor_count": FieldDefinition("building", "Number of served floors.", "number", "floor", "count", minimum=1),
    "building.travel_height": FieldDefinition("building", "Vertical car travel between declared terminal levels.", "number", "m", "length", minimum=0),
    "elevator.rated_capacity": FieldDefinition("elevator", "Manufacturer-rated payload capacity.", "number", "kg", "mass", minimum=0),
    "elevator.rated_speed": FieldDefinition("elevator", "Rated car speed.", "number", "m/s", "speed", minimum=0),
    "elevator.car_mass": FieldDefinition("elevator", "Unloaded car mass, with inclusion basis documented.", "number", "kg", "mass", minimum=0),
    "elevator.counterweight_mass": FieldDefinition("elevator", "Counterweight mass; attach a typed balance convention and never infer a balance fraction.", "number", "kg", "mass", minimum=0),
    "elevator.counterweight_balance_fraction": FieldDefinition("elevator", "Payload balance fraction (fraction units only) used by the explicitly stated counterweight convention.", "number", "fraction", "operating_fraction", minimum=0, maximum=1),
    "elevator.traction_type": FieldDefinition("elevator", "Traction or lifting arrangement.", "text", "not_applicable", None, ("traction", "hydraulic", "other", "unknown")),
    "elevator.suspension_ratio": FieldDefinition("elevator", "Roping/suspension ratio as a declared categorical or numeric ratio; not used by V1.", "text", "not_applicable", None),
    "motor.type": FieldDefinition("motor", "Motor technology/type.", "text", "not_applicable", None),
    "motor.rated_power": FieldDefinition("motor", "Motor rated power; typed engineering basis distinguishes shaft output from electrical input.", "number", "kW", "power", minimum=0),
    "motor.rated_torque": FieldDefinition("motor", "Motor rated torque.", "number", "N*m", "torque", minimum=0),
    "motor.rated_speed": FieldDefinition("motor", "Motor rated shaft speed.", "number", "rpm", "angular_speed", minimum=0),
    "drive.manufacturer_model": FieldDefinition("drive", "Drive manufacturer and model.", "text", "not_applicable", None),
    "drive.topology": FieldDefinition("drive", "Drive topology or configuration.", "text", "not_applicable", None),
    "supply.voltage": FieldDefinition("electrical_supply", "Nominal supply voltage; typed engineering basis distinguishes line and phase voltage.", "number", "V", "voltage", minimum=0),
    "supply.frequency": FieldDefinition("electrical_supply", "Supply frequency.", "number", "Hz", "frequency", minimum=0),
    "supply.phases": FieldDefinition("electrical_supply", "Number of electrical phases.", "number", "count", "count", minimum=1),
    "electrical.energy_import": FieldDefinition("electrical_measurement", "Electrical energy imported across a stated boundary and measurement interval.", "number", "kWh", "energy", minimum=0),
    "electrical.energy_export": FieldDefinition("electrical_measurement", "Electrical energy exported across a stated boundary and measurement interval.", "number", "kWh", "energy", minimum=0),
    "electrical.energy_net": FieldDefinition("electrical_measurement", "Signed net electrical energy across a stated boundary and measurement interval.", "number", "kWh", "energy"),
    "traffic.daily_trips": FieldDefinition("traffic", "Trips per operating day; trip definition must be documented.", "number", "trips/day", "traffic_rate", minimum=0),
    "traffic.average_occupancy": FieldDefinition("traffic", "Average passenger/payload occupancy fraction of rated capacity; fraction units only.", "number", "fraction", "operating_fraction", minimum=0, maximum=1),
    "traffic.operating_hours_per_day": FieldDefinition("traffic", "Scheduled operating hours per day; accepts h/day or fraction as a fraction of a 24-hour day.", "number", "h/day", "operating_fraction", minimum=0, maximum=24),
    "traffic.profile_reference": FieldDefinition("traffic", "Reference to an externally stored trip-origin/destination or time profile.", "text", "not_applicable", None),
    "regeneration.installed": FieldDefinition("regeneration", "Whether regenerative equipment is installed.", "boolean", "not_applicable", None),
    "regeneration.converter_model": FieldDefinition("regeneration", "Regenerative converter manufacturer/model.", "text", "not_applicable", None),
    "regeneration.converter_topology": FieldDefinition("regeneration", "Converter topology.", "text", "not_applicable", None),
    "storage.type": FieldDefinition("energy_storage", "Storage technology.", "text", "not_applicable", None),
    "storage.capacity": FieldDefinition("energy_storage", "Legacy generic storage capacity; explicit typed capacity basis is required before interpretation.", "number", "kWh", "energy", minimum=0),
    "storage.nameplate_capacity": FieldDefinition("energy_storage", "Manufacturer-declared nameplate energy capacity.", "number", "kWh", "energy", minimum=0),
    "storage.usable_capacity": FieldDefinition("energy_storage", "Usable energy capacity over a specified operating window.", "number", "kWh", "energy", minimum=0),
    "storage.power_rating": FieldDefinition("energy_storage", "Storage charge/discharge power rating.", "number", "kW", "power", minimum=0),
    "tariff.energy_price": FieldDefinition("tariff", "Energy price; currency code and tariff period must be separately recorded.", "number", "currency/kWh", "tariff_energy", minimum=0),
    "tariff.demand_charge": FieldDefinition("tariff", "Demand charge; currency code and billing interval must be separately recorded.", "number", "currency/kW/month", "tariff_demand", minimum=0),
    "tariff.time_of_use_reference": FieldDefinition("tariff", "Reference to a time-of-use tariff schedule.", "text", "not_applicable", None),
    "tariff.currency": FieldDefinition("tariff", "ISO currency code for tariff values.", "text", "not_applicable", None),
    "tariff.effective_from": FieldDefinition("tariff", "Tariff effective-from date in ISO 8601 date format.", "text", "not_applicable", None),
    "tariff.export_compensation": FieldDefinition("tariff", "Export compensation rule/value description; no calculation is performed.", "text", "not_applicable", None),
    "tariff.grid_restrictions": FieldDefinition("tariff", "Applicable export/interconnection restrictions.", "text", "not_applicable", None),
})


def field_definition(parameter_id: str) -> FieldDefinition:
    try:
        return FIELD_DICTIONARY[parameter_id]
    except KeyError as exc:
        raise ValueError(f"Unsupported parameter identifier: {parameter_id}") from exc
