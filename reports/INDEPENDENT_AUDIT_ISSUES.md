# Independent Audit Issues — Engineering Engine V1.1 / Data Contract V1.1

**Prepared:** 2026-12-08  
**Finding basis:** Static inspection of the files listed in `INDEPENDENT_AUDIT_PACKAGE.md`, plus the executed unit suite and the explicitly noted non-mutating probes. These are recommendations only; no fixes were implemented.

## Findings by priority

### High

#### AUD-01 — Deserialization can silently accept malformed metadata and discard unknown fields

- **Location:** `engineering/contracts/data_contract.py`: `_validate_document()` (960–971), `_decode_parameters()` (973–989), `_decode_basis()` (992–1023), `_value_document()` / `_to_document()` (895–925).
- **Evidence:** `_decode_parameters()` uses `data.get("basis") or {}`, so a falsey but non-object value such as `[]` becomes empty basis metadata. `_validate_document()` checks required top-level shape but does not reject extra keys. The parameter and basis decoders read known fields without preserving unknown properties.
- **Observed behavior:** A V1.1 document containing `basis: []`, an unknown root property, and an unknown parameter property loaded successfully. Serializing the loaded record omitted the malformed basis content and both unknown properties.
- **Risk:** A typo or forward-added evidence field can be silently lost on a read/write round trip. The record may appear valid while important metadata was not retained.
- **Recommended correction:** Define strict unknown-key behavior for each schema version: reject malformed container types and unknown keys, or explicitly preserve extension data. Add round-trip and malformed-document regression tests. Do not silently coerce malformed basis data to empty metadata.

#### AUD-02 — Engineering-basis metadata is not checked for applicability to its parameter

- **Location:** `engineering/contracts/data_contract.py`: `ContractValue.__post_init__()` (349–387), `_validate_parameters()` (483–546), `validate_engineering_basis()` (692–855).
- **Evidence:** `EngineeringBasis` validates that each member has the correct enum type, but `_validate_parameters()` does not map basis members to allowed parameter IDs. Its `expected_scope` argument is unused. `validate_engineering_basis()` checks selected required members but does not flag irrelevant extra members.
- **Observed behavior:** A `building.name` text field accepted `motor_power_basis=SHAFT_OUTPUT`, as well as measurement-period metadata unrelated to that field.
- **Risk:** Incorrectly attached metadata can survive validation and serialization; a later consumer could mistake a well-typed but semantically misplaced basis for applicable evidence.
- **Recommended correction:** Define allowed basis members per parameter (or per parameter category) and reject or explicitly report inapplicable metadata. Add negative tests for cross-parameter basis assignment. Keep scope rules distinct from basis applicability.

### Medium

#### AUD-03 — Explicitly unknown suspension arrangement is not reported as unresolved

- **Location:** `engineering/contracts/data_contract.py`: `validate_engineering_basis()` `require()` helper and suspension check (700–708, 723–725, 826–837).
- **Evidence:** The generic check considers the `SuspensionConfiguration` object present and therefore satisfied; it does not inspect `suspension.arrangement`. A nested `SuspensionArrangement.UNKNOWN` is consequently not treated like an unknown enum basis.
- **Risk:** `validate_engineering_basis()` can report no missing-suspension issue even when the configuration explicitly says the arrangement is unknown.
- **Recommended correction:** Inspect the nested arrangement and report `UNKNOWN` consistently with other typed basis enums. Add a regression case for an explicitly unknown nested arrangement and for an unknown arrangement paired with descriptive text.

#### AUD-04 — Measurement intervals accept date-only and reversed periods

- **Location:** `engineering/contracts/data_contract.py`: `EngineeringBasis.__post_init__()` (176–188); interval checks in `validate_engineering_basis()` (759–763).
- **Evidence:** The docs describe paired ISO 8601 timestamps (`reports/ENGINEERING_DATA_CONTRACT.md`, 40), but `datetime.fromisoformat()` accepts date-only strings. The model checks that both values exist and parse, but does not ensure start precedes end or define a timezone policy.
- **Observed behavior:** A basis with start `2026-01-02` and end `2026-01-01` constructed successfully.
- **Risk:** An interval can be syntactically accepted but temporally impossible or ambiguous for measurement comparison.
- **Recommended correction:** Decide and document whether full timestamps and timezone offsets are required; validate interval ordering; add date-only, reversed, equal, and timezone test cases.

#### AUD-05 — Numeric uncertainty can be attached to categorical/text values

- **Location:** `engineering/contracts/data_contract.py`: `ContractValue.__post_init__()` (369–387) and `_validate_parameters()` text/boolean branches (522–538).
- **Evidence:** `ContractValue` skips uncertainty dimension checking when the value unit is `not_applicable`; record validation does not reject uncertainty for nonnumeric field kinds.
- **Observed behavior:** A `building.country` string with `uncertainty=1` and `uncertainty_unit="kg"` was accepted.
- **Risk:** The value record can carry dimensionally meaningless uncertainty metadata, contrary to a clear parameter/evidence contract.
- **Recommended correction:** Permit uncertainty only for numeric fields (unless a separately defined categorical uncertainty model is introduced). Add tests for text, boolean, and nonphysical fields.

#### AUD-06 — Several rated/physical fields accept zero without a documented zero-value policy

- **Location:** `engineering/contracts/parameter_dictionary.py`: `elevator.rated_capacity`, `elevator.rated_speed`, `elevator.car_mass`, `motor.rated_power`, `motor.rated_torque`, and `motor.rated_speed` definitions (30–40).
- **Evidence:** These definitions use `minimum=0`; the validator accepts zero for them. This differs from missing/unknown, which the data contract represents separately.
- **Risk:** A known zero can be accepted for a field named as a rated physical property and later be confused with a usable rating or passed into a calculation.
- **Recommended correction:** Obtain engineering approval for field-specific admissible ranges. If a real installed elevator rating must be strictly positive, encode that constraint while retaining `None`/`Unknown` for missing data. Do not change limits without an explicit domain decision.

#### AUD-07 — Tariff and traffic structures are too sparse for later calculation use

- **Location:** `engineering/contracts/parameter_dictionary.py`: traffic definitions (49–52) and tariff definitions (61–67); limitations in `reports/ENGINEERING_DATA_CONTRACT.md` (58–60).
- **Evidence:** Traffic is represented by aggregate daily trips, average occupancy, operating hours, and a free-form external profile reference. Tariffs have a generic currency rate plus free-form schedule/export/restriction fields; the tariff currency, jurisdiction, rate period, effective end, and export rule are not structurally tied or validated together.
- **Risk:** Records can be valid as descriptive inputs but remain insufficient to represent time-varying traffic, tariff periods, demand billing, export eligibility, or jurisdiction-specific applicability.
- **Recommended correction:** Before any traffic, energy, or financial calculation is authorized, design typed profile/tariff records with explicit interval, direction/load distributions, currency/jurisdiction, validity period, and export constraints. Keep the current fields descriptive until then.

#### AUD-08 — V1.0 compatibility coverage does not exercise both record types

- **Location:** `engineering/tests/test_data_contract.py`: `test_v1_0_load_and_explicit_migration_preserve_unknown_basis()` (417–437); `PrototypeDataset.from_json()` and `migrate_to_v1_1()` in `data_contract.py` (460–475).
- **Evidence:** The V1.0 test covers only `ElevatorInstallation`. The implementation also claims V1.0 support for `PrototypeDataset`, but no corresponding legacy fixture, round trip, or migration assertion is present in the inspected tests.
- **Risk:** Compatibility claims for prototype records, legacy serialization, and rejection of unsupported/mismatched schema/scope combinations are less well evidenced than the general-installation path.
- **Recommended correction:** Add tests for V1.0 `PrototypeDataset` load/migration/round trip, V1.0 serialization before migration, unsupported versions, wrong scope, and extended V1.1 metadata attached to a V1.0 record.

#### AUD-09 — Reeving ratio vocabulary does not define numerator/denominator meaning

- **Location:** `engineering/contracts/data_contract.py`: `SuspensionConfiguration` (105–141); dictionary entry `elevator.suspension_ratio` in `parameter_dictionary.py` (36).
- **Evidence:** The schema stores `ratio_numerator` and `ratio_denominator` and checks `2:1` as numerator equals twice denominator, but does not define which physical quantities the ratio relates or the direction convention. `rope_count` is also only a count.
- **Risk:** Two sources using opposite ratio conventions could be represented with the same descriptive “2:1” label and appear comparable.
- **Recommended correction:** Have an elevator-mechanics reviewer define the ratio convention and the meaning of rope count before any mechanical model consumes these fields. Preserve unknown/ambiguous source terminology rather than normalizing it without evidence.

### Low

#### AUD-10 — Voltage basis contains potentially overlapping labels

- **Location:** `engineering/contracts/data_contract.py`: `VoltageBasis` (43–49); documentation `reports/ENGINEERING_DATA_CONTRACT.md` (32–35) and `reports/ENGINEERING_PARAMETER_DICTIONARY.md` (25).
- **Evidence:** Both `LINE_TO_NEUTRAL` and `PHASE_TO_NEUTRAL` are selectable values, while the docs do not define a distinction between them.
- **Risk:** Equivalent or near-equivalent terminology may fragment otherwise comparable voltage records.
- **Recommended correction:** Confirm the intended distinction with an electrical engineer; define each term precisely or consolidate only after an approved schema decision.

#### AUD-11 — Invalid conflict-candidate types may raise an incidental exception

- **Location:** `engineering/contracts/data_contract.py`: `SourceConflict.__post_init__()` (260–276).
- **Evidence:** Candidate IDs are read at line 265 before each candidate is checked with `isinstance()` at lines 268–270.
- **Risk:** Malformed API input such as a tuple containing `None` can raise `AttributeError` rather than the deliberate validation error used for other bad contract records.
- **Recommended correction:** Validate candidate types before dereferencing them and add malformed-candidate tests.

## Test coverage and documentation alignment

- The requested full suite ran successfully: **47 passed, 0 failed, 0 errors, 0 skipped**. Existing coverage exercises core status/unit/range checks, typed bases, source conflicts, extraction separation, scope tags, and one V1.0 general-installation migration.
- The suite does not test the observed malformed-basis coercion/unknown-key loss, basis-to-field applicability, unknown nested suspension diagnostics, chronology of intervals, uncertainty on categorical values, or zero policies.
- Tariff and traffic values are only lightly represented by the scalar dictionary; no schedule/profile parser or semantic linkage test exists. Documentation accurately states that those richer profiles are external references and that no calculations are enabled.
- `reports/ENGINEERING_TEST_RESULTS.md` and `reports/LATEST_CHATGPT_HANDOFF.md` both report 47 passing tests; the current run reproduced that result. These reports correctly caution that passing tests are not engineering validation.

## Audit disposition

No Critical issue was identified because this phase contains no authorized performance calculator and the audit found no such calculation path in the inspected contract code. **Do not treat the data contract as calculation-ready.** Address High findings AUD-01 and AUD-02, resolve the domain questions in AUD-06 and AUD-09, and obtain engineering review of the remaining Medium findings before a future calculation module consumes these records. No code changes or engineering-performance calculations were made for this audit-preparation task.
