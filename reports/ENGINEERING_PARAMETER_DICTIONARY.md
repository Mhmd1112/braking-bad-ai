# Elevator Engineering Parameter Dictionary — V1.1

Machine-readable field IDs and validation constraints reside in `engineering/contracts/parameter_dictionary.py`. Each parameter value has the shared V1.1 metadata envelope and typed `EngineeringBasis` where relevant. Compatible registered units may be used; canonical units below are display units. Categorical, text, and boolean values require `not_applicable`.

| ID | Definition | Canonical unit | Additional basis/validation |
| --- | --- | --- | --- |
| `building.name` | Building identifier | not_applicable | Text |
| `building.country` | Country/jurisdiction | not_applicable | Text |
| `building.region` | State/province/region | not_applicable | Text |
| `building.floor_count` | Served floors | floor | Integer-valued, ≥1 |
| `building.travel_height` | Declared terminal-to-terminal travel height | m | ≥0 |
| `elevator.rated_capacity` | Manufacturer-rated payload capacity | kg | ≥0 |
| `elevator.rated_speed` | Rated car speed | m/s | ≥0; condition metadata distinguishes nameplate/measurement |
| `elevator.car_mass` | Unloaded car mass; inclusion basis should be documented | kg | ≥0 |
| `elevator.counterweight_mass` | Counterweight mass | kg | `counterweight_convention` required for calculation readiness |
| `elevator.counterweight_balance_fraction` | Payload fraction used by a documented counterweight convention | fraction | 0–1; fraction units only; never inferred |
| `elevator.traction_type` | Traction/lifting arrangement | not_applicable | traction / hydraulic / other / unknown |
| `elevator.suspension_ratio` | Descriptive source string for reeving ratio | not_applicable | Pair with typed `basis.suspension`; this does not enable 2:1 dynamics |
| `motor.type` | Motor technology | not_applicable | Text |
| `motor.rated_power` | Rated motor power | kW | `basis.motor_power_basis`: shaft output vs electrical input; record condition |
| `motor.rated_torque` | Rated shaft torque | N·m | Record rated/measured operating condition as applicable |
| `motor.rated_speed` | Rated shaft speed | rpm | Record rated/measured operating condition as applicable |
| `drive.manufacturer_model` | Drive identity | not_applicable | Text |
| `drive.topology` | Drive topology | not_applicable | Text |
| `supply.voltage` | Electrical supply voltage | V | `basis.voltage_basis`: line-to-line, line-to-neutral, or the legacy line-to-neutral alias `phase_to_neutral`, DC bus, unknown |
| `supply.frequency` | Supply frequency | Hz | Record rated/measured condition as applicable |
| `supply.phases` | Number of phases | count | Integer-valued, ≥1 |
| `electrical.energy_import` | Imported electrical energy | kWh | Boundary, import flow, interval required for complete basis |
| `electrical.energy_export` | Exported electrical energy | kWh | Boundary, export flow, interval required for complete basis |
| `electrical.energy_net` | Signed net electrical energy | kWh | Net-import-positive convention, boundary, interval required |
| `traffic.daily_trips` | Trips per operating day; define trip | trips/day | ≥0 |
| `traffic.average_occupancy` | Average payload fraction of rated capacity | fraction | 0–1; fraction units only |
| `traffic.operating_hours_per_day` | Scheduled hours per day | h/day or fraction | 0–24 h/day; fraction is the fraction of a 24-hour day |
| `traffic.profile_reference` | External trip-origin/destination or time profile reference | not_applicable | Text/reference |
| `regeneration.installed` | Whether regenerative equipment is installed | not_applicable | Boolean; no performance implication |
| `regeneration.converter_model` | Converter identity | not_applicable | Text |
| `regeneration.converter_topology` | Converter topology | not_applicable | Text |
| `storage.type` | Storage technology | not_applicable | Text |
| `storage.capacity` | Legacy generic storage capacity | kWh | `basis.storage_capacity_basis` must distinguish nameplate/usable |
| `storage.nameplate_capacity` | Manufacturer-declared capacity | kWh | ≥0 |
| `storage.usable_capacity` | Capacity available over a specified operating window | kWh | ≥0; operating window must be documented for later use |
| `storage.power_rating` | Storage power rating | kW | ≥0 |
| `tariff.energy_price` | Energy rate | currency/kWh | Currency and tariff period are separate |
| `tariff.demand_charge` | Demand charge | currency/kW/month | Billing basis is not inferred |
| `tariff.time_of_use_reference` | External TOU schedule reference | not_applicable | Text/reference |
| `tariff.currency` | Currency code | not_applicable | Text; no conversion |
| `tariff.effective_from` | Effective date | not_applicable | ISO 8601 date |
| `tariff.export_compensation` | Export compensation description | not_applicable | Text/reference |
| `tariff.grid_restrictions` | Grid/interconnection restriction description | not_applicable | Text/reference |

## Common evidence fields

Every parameter carries value, unit, `ParameterStatus`, optional user confirmation, note, optional structured source, and `EngineeringBasis`. Numeric fields may also carry uncertainty and its unit when dimension-compatible; text and boolean fields reject numeric uncertainty metadata. Evidence statuses are not inferred from source format. Measured, Datasheet Verified, Derived, and Approved Default entries require a source reference.

## Source identity fields

`SourceReference` can preserve the original locator (`source`), document ID, title, revision, version, source date, page, section, table, sheet, cell range, and measurement record ID. Fields unavailable from the source remain `None`.

## Record-level evidence objects

- `SourceConflict` stores multiple distinct sourced candidates for the same parameter. No selected value is allowed while unresolved. Resolution requires selected candidate ID, rationale, reviewer, and ISO date/time.
- `ExtractionCandidate` preserves raw text, optional parsed value, method, source coordinates, tool name, and review status separately from installation parameters. Even an accepted extraction remains a candidate and is never automatically promoted to Measured or Datasheet Verified.

These are metadata definitions only. Values do not establish equipment suitability, validated system boundaries, or energy performance.
