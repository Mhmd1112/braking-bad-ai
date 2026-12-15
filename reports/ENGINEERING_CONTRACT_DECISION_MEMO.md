# Engineering Contract Decision Memo

**Date:** 2026-12-09  
**Purpose:** Record unresolved schema/engineering-definition decisions for qualified review. This memo recommends questions and candidate mappings only; it does not change or authorize contract policy.

## 1. Engineering-basis applicability matrix for review

The current model stores `EngineeringBasis` on every `ContractValue`. The dictionary and validator give some basis members an explicit field association, but do not define a complete applicability policy. The candidate associations below are grounded in the current field descriptions and code; rows marked **Human review** must not be enforced as a new rule until approved.

| Basis member | Explicitly associated parameter IDs in current dictionary/code | Candidate applicability or unresolved question |
| --- | --- | --- |
| `operating_condition` | `elevator.rated_speed`; `motor.rated_power`, `motor.rated_torque`, `motor.rated_speed`; `supply.voltage`, `supply.frequency`; `electrical.energy_import`, `electrical.energy_export`, `electrical.energy_net`. `validate_engineering_basis()` currently checks these IDs. | **Human review:** Should the “rated” basis apply to `elevator.rated_capacity` and other rating fields? Should measured traffic, storage power/capacity, or tariff observations carry an operating condition, or do they need distinct metadata? |
| `motor_power_basis` | `motor.rated_power` — the dictionary explicitly distinguishes shaft output from electrical input. | Whether this basis applies to any drive-level power field if one is added later is outside the current dictionary and requires a future schema decision. |
| `voltage_basis` | `supply.voltage` — the dictionary explicitly describes line/phase/DC voltage interpretation. | **Human review:** Confirm whether the existing line-to-neutral and phase-to-neutral labels are distinct; see §3. |
| `counterweight_convention` | `elevator.counterweight_mass` — the dictionary says to attach a typed balance convention. The validator separately checks for a balance fraction when the selected convention requires it. | **Human review:** Decide whether convention metadata belongs only to the counterweight mass, or also to `elevator.counterweight_balance_fraction`; define how a separate car-mass inclusion basis is represented. |
| `suspension` | `elevator.suspension_ratio` — the dictionary says to pair the descriptive source string with typed suspension metadata. | **Human review:** Determine whether suspension metadata should also be attached to other mechanical fields, and define the physical meaning of its ratio and rope count before any model consumes it. |
| `storage_capacity_basis` | `storage.capacity` — explicitly generic and currently reported as needing nameplate/usable basis. `storage.nameplate_capacity` and `storage.usable_capacity` have their respective meaning in their IDs; the validator checks a supplied basis for mismatch/explicit unknown. | **Human review:** Decide whether the specific nameplate/usable IDs require duplicated typed basis, or whether field identity is sufficient; decide how basis uncertainty applies to future storage parameters. |
| `energy_boundary` | `electrical.energy_import`, `electrical.energy_export`, `electrical.energy_net` — current validator requires a boundary for populated values. | Confirm whether these three IDs are the complete set of fields to which the boundary applies; any future power/measurement fields need an explicit decision. |
| `energy_flow` | `electrical.energy_import`, `electrical.energy_export`, `electrical.energy_net` — the validator checks field-specific flow classifications. | Same scope question as `energy_boundary`; retain the current per-field checks pending review. |
| `measurement_period_start` / `measurement_period_end` | `electrical.energy_import`, `electrical.energy_export`, `electrical.energy_net` — current validator requires a period for populated values. | **Human review:** Decide whether any future instantaneous electrical measurements require a timestamp rather than a start/end interval. |

**Sources reviewed:** `engineering/contracts/data_contract.py` (`EngineeringBasis`, `validate_engineering_basis()`, and `_validate_parameters()`); `engineering/contracts/parameter_dictionary.py` (field definitions for the IDs listed above); `reports/ENGINEERING_DATA_CONTRACT.md` (“Engineering-basis metadata,” “Parameter dictionary,” and “Validation and migration”); and `reports/ENGINEERING_PARAMETER_DICTIONARY.md` (field table and common evidence fields).

No complete applicability matrix is currently enforced. In particular, the fact that a basis object can be attached to any value does not establish that every member is meaningful for that parameter.

## 2. Measurement-period timestamp policy alternatives

`EngineeringBasis` currently requires both period endpoints together and parses each with `datetime.fromisoformat()`. It does not enforce full date-time precision, timezone presence, or end-after-start. The documentation calls these paired ISO 8601 timestamps, but that wording does not settle the following choices:

1. **Date-only calendar periods** (for example, a day of aggregate readings): simple for daily summaries, but insufficient to distinguish sub-day windows or unambiguously order intervals across local-time transitions.
2. **Naive local date-times:** preserve wall-clock values but need an agreed site timezone. Without it, DST transitions can make some times ambiguous or nonexistent.
3. **Offset-aware date-times or UTC instants:** provide comparable instants and permit robust ordering, but may require retaining the source timezone/local context separately for auditability and human interpretation.

Reviewers must decide whether to accept date-only values, require a time component, require an offset or named timezone, and how to preserve the original source representation. They must also decide whether zero-duration intervals are invalid and require `end > start` after parsing/normalization. No timestamp or interval policy is selected by this memo, and validation was not changed in this stage.

## 3. Engineering decisions requiring qualified review

### Zero limits for rated physical fields

The machine-readable dictionary currently uses `minimum=0` for `elevator.rated_capacity`, `elevator.rated_speed`, `elevator.car_mass`, `elevator.counterweight_mass`, `motor.rated_power`, `motor.rated_torque`, and `motor.rated_speed` (and non-rated supply/storage fields also have their own zero minima). A reviewer must decide field by field whether zero is a valid recorded physical value, whether rated quantities require a strictly positive value, and whether an unavailable value must instead remain `Unknown` (`value=None`). Do not change bounds without an approved field-specific policy.

### Reeving-ratio meaning

`SuspensionConfiguration` stores an arrangement, optional numerator/denominator, and rope count; code checks numerical consistency with the selected `1:1` or `2:1` label. The sources do not define which physical quantities the numerator and denominator represent, their direction/order, or the rope-count convention. An elevator-mechanics reviewer must define those terms and acceptable arrangements before they are treated as comparable or used in a model. The current 2:1 consistency check is not validation of 2:1 dynamics.

### `LINE_TO_NEUTRAL` versus `PHASE_TO_NEUTRAL`

`VoltageBasis` exposes both labels, but the current documentation does not define a technical distinction. An electrical reviewer must decide whether they represent distinct measurement descriptions, synonyms, or context-dependent terms; identify the measurement terminals and supply topology relevant to each; and specify how aliases or legacy values should be handled. No enum is renamed, merged, or interpreted by this memo.

## 4. Disposition

The two software-validation changes in this stage distinguish absent suspension metadata from an explicitly unknown arrangement and reject numeric uncertainty metadata on categorical/text/boolean fields. V1.0 `PrototypeDataset` behavior is covered by compatibility tests. These changes do not resolve the engineering-definition questions above, change timestamp policy, or make the contract calculation-ready.
