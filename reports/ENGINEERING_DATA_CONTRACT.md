# Engineering Data Contract — Design and Validation

**Current schema:** `1.1`  
**Legacy schema accepted:** `1.0`  
**Scope:** Typed installation/prototype records and their evidence metadata. Not a calculation engine.

## Purpose and scope isolation

`ElevatorInstallation` describes a user-selected general installation (`general_installation`). `PrototypeDataset` contains project-specific prototype/reference data (`project_prototype`). The record types have separate JSON scope tags and no inheritance, copying, fallback, or automatic transfer between scopes. A matching parameter identifier in both records does not make the values interchangeable.

Fields are optional. A value is `Unknown` only when represented as `value: null, status: "Unknown"`; absent fields and absent basis metadata remain unknown. The contract never inserts zero, universal defaults, or prototype values into a general record.

## V1.1 schema

Top-level document keys:

- `schema_version`: `"1.1"` for new records.
- `scope`: `general_installation` or `project_prototype`.
- `record_id`, `name`.
- `parameters`: map of stable field IDs to `ContractValue` objects.
- `conflicts`: source conflicts, possibly empty.
- `extraction_candidates`: unpromoted PDF/Excel/manual extraction candidates, possibly empty.

Each `ContractValue` stores `value`, explicit `unit`, evidence `status`, optional `source`, optional uncertainty and its unit, `user_confirmed`, `note`, and typed `basis`. Physical values accept compatible registered units while retaining the input value/unit. Categorical, text and boolean values use the explicit unit marker `not_applicable`.

## Engineering-basis metadata

`EngineeringBasis` is attached to each field; omitted or null members mean unknown, never a default:

| Metadata | Typed options/purpose |
| --- | --- |
| Operating condition | Rated, nameplate, measured rated test, measured operating, simulated, derived, unknown |
| Motor power basis | Shaft mechanical output, electrical input, unknown |
| Voltage basis | Line-to-line, line-to-neutral, phase-to-neutral, DC bus, unknown |
| Counterweight convention | Mass-only, car mass plus stated fraction of rated capacity, custom, unknown |
| Suspension | Arrangement (`1:1`, `2:1`, other, unknown), optional numerator/denominator and rope count |
| Storage capacity basis | Nameplate, usable, unknown; generic legacy `storage.capacity` requires this distinction |
| Electrical energy boundary | Grid connection, elevator supply, drive input, DC bus, motor terminals, storage terminals, other, unknown |
| Electrical flow | Import, export, or net-import-positive; field-specific consistency is validated |
| Measurement interval | Paired ISO 8601 start/end timestamps |

Basis metadata is descriptive only. It does not enable machine, reeving, converter, storage, or energy-flow calculations. `validate_engineering_basis()` reports unresolved basis issues; it does not infer or choose an interpretation. Examples include missing shaft/electrical power basis, line/phase voltage basis, counterweight convention, reeving details, generic capacity basis, and energy boundary/flow/interval.

`LINE_TO_NEUTRAL` and `PHASE_TO_NEUTRAL` denote the same line-conductor-to-neutral-conductor AC voltage. New entries should use `LINE_TO_NEUTRAL`; legacy `PHASE_TO_NEUTRAL` values remain serialized unchanged.

`elevator.counterweight_balance_fraction` is a separate optional fraction. If the explicitly selected counterweight convention depends on that fraction, a known value is required to clear the reported basis issue. It is never inferred from a counterweight mass.

`electrical.energy_import`, `electrical.energy_export`, and signed `electrical.energy_net` carry no calculation semantics by themselves. V1.1 requires explicit energy boundary, compatible flow classification, and interval before these records are considered adequately described. A measured value also needs a compatible measured condition.

## Parameter dictionary

The machine-readable authority is `engineering/contracts/parameter_dictionary.py`; see `reports/ENGINEERING_PARAMETER_DICTIONARY.md` for the full ID/definition/unit listing. Categories:

- Building/geography: identity, country/region, floor count, travel height.
- Elevator/mechanics: rated capacity/speed, car and counterweight mass, balance fraction, traction type, descriptive suspension ratio.
- Motor/drive: type, rated power, torque, shaft speed, manufacturer/model, topology.
- Electrical supply and measurements: voltage, frequency, phases, energy import/export/net.
- Traffic: trips/day, occupancy, operating hours, external trip/time-profile reference.
- Regenerative equipment and storage: installed/equipment descriptions, generic/nameplate/usable capacity, power rating.
- Tariff/geography: energy/demand charge, currency, effective date, TOU schedule reference, export compensation and restrictions.

Traffic profiles and TOU schedules are external references in this version; no distribution parser or simulation is implemented. Tariff units remain generic currency rates; currency conversion is not performed.

## Source identity and traceability

`SourceReference` preserves the existing V1.0 positional fields (`source`, page, section, sheet, cell range, record ID) and adds optional `document_id`, title, revision, version, source date, and table. Unknown bibliographic metadata is `None`. `source` must still identify the actual source; the contract does not fabricate a source. PDF page/section/table, spreadsheet sheet/cell, or measurement-record coordinates can be retained together.

`Measured`, `Datasheet Verified`, `Derived`, and `Approved Default` field values require a source reference. This is a software integrity constraint, not proof that the cited evidence is accurate or sufficient.

## Conflicting sources

`SourceConflict` stores at least two distinct `ConflictCandidate`s, each retaining the parameter ID and complete sourced `ContractValue`. A conflict may be unresolved (`selected_candidate_id=None`) or resolved with an explicit candidate ID, rationale, reviewer, and ISO date/time. Candidate dimensions must be valid for the parameter and values must actually differ.

An unresolved conflict cannot coexist with a known selected value for the same parameter in that record. A resolved conflict cannot coexist with a known parameter value different from the explicitly selected candidate. No source ranking or automatic resolution is performed. If the available evidence cannot justify a decision, preserve the conflict unresolved.

## Future extraction representation

`ExtractionCandidate` is separate from `ContractValue`; it has no evidence status and cannot be mistaken for a measured or datasheet-verified fact. It retains candidate ID, parameter ID, verbatim `raw_text`, optional parsed value, unit, source locator, method (`pdf_text`, `ocr`, `excel_cell`, manual transcription, other), tool name if known, and review state.

Review state is pending, accepted, or rejected. Accepted/rejected candidates require reviewer, review time, and note. Acceptance does **not** move the candidate into `parameters` or promote it to Measured/Datasheet Verified. That action requires a later, explicit human-reviewed workflow. No PDF/Excel parser or promotion workflow is part of V1.1.

## Validation and migration

- `Unknown` must carry `value=None`; known statuses must carry a value.
- Values and uncertainties require valid types, finite numbers, compatible registered dimensions, and defined units; physical range/type checks are applied from the dictionary.
- Numeric uncertainty metadata is accepted only for dictionary fields of kind `number`; text and boolean fields reject either an uncertainty value or uncertainty unit.
- Numeric bounds in `FieldDefinition` are expressed in that field's declared canonical unit. Supplied numeric values are converted for validation only; the contract retains the original value and unit.
- Source and review metadata remain optional when their absence is valid; missing fields are not silently populated.
- Typed enum values reject contradictory ratios (e.g. a `2:1` arrangement paired with a `1:1` ratio).
- For a populated `elevator.suspension_ratio`, no typed suspension configuration is reported as `missing_suspension`; a supplied configuration whose arrangement is `unknown` is reported separately as `unknown_suspension_arrangement`. Neither state is inferred or repaired.
- `validate_installation()` still lists absent dictionary fields; this is a coverage report, not a mandatory-field policy.
- V1.0 documents continue to load and serialize as V1.0 without V1.1 fields. `migrate_to_v1_1()` explicitly changes the schema version and preserves all unknown basis metadata as `None`; it does not manufacture basis, source identity, conflicts, or extraction candidates.
- New records default to V1.1. Unsupported versions are rejected. Consumers should check `schema_version` and call the explicit migration method when ready.

### JSON key policy

JSON decoding is version-specific and rejects unrecognized keys with `ValueError` rather than silently dropping them:

- V1.0 documents allow `schema_version`, `scope`, `record_id`, `name`, and `parameters`. Each V1.0 parameter value allows `value`, `unit`, `status`, `source`, `uncertainty`, `uncertainty_unit`, `user_confirmed`, and `note`.
- V1.1 documents allow the V1.0 document keys plus optional `conflicts` and `extraction_candidates`. V1.1 parameter values allow the V1.0 parameter keys plus optional `basis`.
- V1.1 basis keys are `operating_condition`, `motor_power_basis`, `voltage_basis`, `counterweight_convention`, `suspension`, `storage_capacity_basis`, `energy_boundary`, `energy_flow`, `measurement_period_start`, and `measurement_period_end`.
- Nested source-reference, suspension, conflict, conflict-candidate, and extraction-candidate objects likewise reject keys not defined for their schema version.
- An omitted V1.1 `basis` continues to mean unspecified basis metadata for compatibility. If the `basis` key is present, its value must be a JSON object; `null`, arrays (including empty arrays), strings, booleans, and numbers are rejected.
- Allowed-key validation does not make optional fields mandatory. Existing field-level validation continues to check required values, types, units, and evidence rules.

## Limitations and exclusions

This contract does not validate code compliance, safety, equipment ratings, physical compatibility, or system boundaries beyond recording the typed labels. It does not establish the prototype's representativeness. It adds no equations and computes no mechanical energy, motor/drive/converter/storage performance, recovered energy, grid savings, tariff benefit, emissions, ROI, or payback. Passing software tests is not engineering validation.
