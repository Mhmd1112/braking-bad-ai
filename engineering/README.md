# Engineering Engine V1

Deterministic Python foundations for general-purpose elevator scenario calculations. This is a limited calculation library, **not** a complete application or validated regenerative-drive estimator.

## Implemented

- Versioned elevator data contract V1.1 under `engineering/contracts/` for general installations and separate prototype datasets. It stores and validates configuration/evidence metadata only; see `reports/ENGINEERING_DATA_CONTRACT.md`.
- Explicit unit conversion and SI normalization while retaining original value/unit; rejects non-finite, overflow/underflow, unsupported and dimension-incompatible conversions.
- Absolute temperatures (`degC`, `K`) are distinct from temperature differences (`delta_degC`, `delta_K`); below-absolute-zero inputs are rejected.
- Typed parameter and provenance records with evidence statuses and optional uncertainty.
- Required-input validation; unknown values cannot be silently treated as zero.
- Ideal gravitational potential-energy change:
  \[
  \Delta E = m g \Delta h
  \]
  `mass_kg` is a positive mass magnitude; `delta_height_m` is signed and upward-positive. Positive energy means gravitational potential energy increases. This is not regenerated electrical energy.
- Basic constant-speed travel and one-dimensional constant-acceleration kinematics.
- Scenario storage/comparison and deterministic evaluation of explicitly supplied sensitivity cases.

## Kinematics equations

- Constant speed: \(d=vt\), \(t=d/v\), with nonnegative distance/speed/time and strictly positive speed for distance-to-time.
- Constant acceleration: \(x=v_0t+\frac12at^2\), \(v_f=v_0+at\). Signed \(v_0,a,x\) use one consistent one-dimensional axis; elapsed time must be nonnegative.

## Parameter provenance

`Parameter` stores a normalized, self-consistent `Quantity` (which retains original value and unit), required traceable `Provenance` (source, note, user confirmation and optional non-negative uncertainty), and a `ParameterStatus`: Measured, Datasheet Verified, User Supplied, Derived, Approved Default, Assumed Scenario, or Unknown. Parameter uncertainty must use the same dimension as its value. User-input provenance must be supplied by the caller; the library does not invent a source.

## V1.1 API contracts

- `UNITS` and `SI_UNITS` are read-only mappings; each `UnitDefinition` is frozen. Conversions retain the existing unit names and factors.
- Unit/numeric metadata errors raise `UnitValidationError`; incompatible or non-representable conversions raise `UnitConversionError`. Both derive from `ValueError`. Inputs that cannot be represented as finite floats (including extremely large integers) fail with these documented exceptions.
- Engineering calculation input errors raise `EngineeringInputError`, also a `ValueError` subclass.
- `Scenario` keeps the original constructor argument order. Its `inputs`, `results`, and `assumptions` properties expose read-only views/copies. Update scenario content only with `add_input()` and `record_result()`; duplicate keys are rejected.
- `Scenario.record_result(name, value, unit, equation, *, result_type=None)` retains the old call shape but now raises `ValueError` unless a non-empty caller-supplied semantic `result_type` is provided. The optional default exists only to produce a clear validation error for legacy callers; newly recorded results must be typed.
- Legacy untyped result records can still be loaded through the `Scenario(..., results=...)` constructor and remain readable. They cannot be compared until migrated/re-recorded with a semantic type.
- `ScenarioManager.compare()` returns read-only mappings and SI-normalized comparison values. It rejects both dimension mismatches and semantic result-type mismatches.
- Scenario, result, and scenario-input identifiers reject leading/trailing whitespace rather than silently normalizing it. This avoids visually indistinguishable duplicate names.
- `Parameter`, `Provenance`, and `Quantity` are frozen records. Scenario input snapshots retain those immutable objects; an external reference cannot mutate an input indirectly after it has been added.
- `Scenario` is a regular class rather than a dataclass in V1.1. Constructor argument order is retained, but generated dataclass equality/repr/asdict behavior is not.
- Sensitivity input mappings are read-only while supplied to the evaluator. Inputs and evaluator outputs must be representable finite numbers. Evaluation is deterministic, with no probabilities implied.

## Limitations and exclusions

- No rope/sheave/motor torque dynamics and no unsupported 2:1 reeving model.
- No motor, drive, converter, battery or supercapacitor efficiency estimate.
- No recovered electrical energy prediction, grid savings, annual energy/bill savings, ROI or payback.
- No traffic simulation, tariff database, cost database, front end or AI/chatbot.
- Kinematics are ideal 1-D relations; they do not model jerk limits, friction, rope elasticity, traction, braking, machine dynamics, control delays, or rated operating limits.
- SI registry is intentionally finite; unsupported or incompatible units are rejected.
- Scenario result comparisons normalize to SI and reject dimensionally incompatible results; duplicate scenarios, inputs, and results are rejected rather than overwritten.
- Scenario comparisons also require matching explicit semantic result types; same-dimension quantities are not presumed equivalent.
- Public scenario data and unit maps are read-only. Use the documented scenario methods for updates.
- Sensitivity cases are deterministic hypothetical evaluations, not probability distributions or uncertainty claims.
- The library does not imply that any source case-study parameter is a universal default.

### Data contract API

- `ContractValue` requires a value/unit/status envelope; unknown is explicitly `value=None` with `ParameterStatus.UNKNOWN`.
- `ElevatorInstallation` is the user/general installation record. `PrototypeDataset` is a separate, explicit project-specific record; neither is used to seed the other.
- New `to_json()` records use schema `1.1`; V1.0 records still load and remain V1.0 until explicit `migrate_to_v1_1()`. Migration preserves unknown metadata as unknown and does not resolve ambiguity.
- `EngineeringBasis` distinguishes motor shaft output/electrical input power, line/phase/DC voltage basis, rated/nameplate/measured/simulated conditions, counterweight convention, typed reeving, storage capacity basis, and electrical energy boundary/flow/period.
- `validate_engineering_basis()` reports unresolved interpretation gaps; for a populated suspension-ratio field it distinguishes a missing typed configuration from an explicitly unknown arrangement. It does not infer or correct a basis. There are still no performance calculations.
- `SourceReference` optionally identifies document ID/title/revision/version/date plus PDF page/section/table, workbook sheet/cells, or measurement record. Measured, Datasheet Verified, Derived, and Approved Default values require a source reference.
- `SourceConflict` retains competing sourced values and only records a resolution when a specific candidate, rationale, reviewer and date/time are explicit.
- `ExtractionCandidate` separates raw PDF/Excel/manual extraction output and review status from contract parameters. Even accepted extraction candidates are not automatically promoted to Measured or Datasheet Verified.
- Parameter mappings are immutable snapshots; conflict and extraction records retain their own declared installation/prototype scope.
- `validate_installation()` lists omitted dictionary fields for data collection; the list is not a set of mandatory fields and no values are inserted.
- Compatible registered measurement units are accepted while original values and units are retained. Categorical/text/boolean fields use `not_applicable` and cannot carry numeric uncertainty metadata.
- The parameter dictionary currently supports scalar fields and external references for detailed traffic profiles. It does not parse uploaded documents or interpret equipment suitability.

### Local source catalog

`engineering/source_catalog.py` provides an in-memory, metadata-only catalog for explicitly
registered local files. It reads files only to compute size and SHA-256; it does not persist
document contents, crawl directories, extract text, or modify source files. Source identity is
separate from content-version identity, and duplicate bytes do not merge source records or scopes.
Content versions are immutable SHA-256/size identities; changed bytes append a version while
processing and text-review updates are recorded as per-version history. Re-registering the same
file state is idempotent. Explicit `rename_source()` and `enrich_metadata()` operations preserve
the source ID and append reviewer/reason audit records; metadata enrichment only fills unknown
fields. Source class, design scope, and design ID cannot be reclassified under the same ID; use a
distinct source ID when those identities differ.
The catalog keeps the G-180 T3 case study separate from a physical prototype and keeps evidence
locations/classifications separate from V1.1 parameter values. OCR-needed and unreadable content
cannot be marked as reviewed source text. This module is not a new engineering data-contract
version and does not approve or promote engineering values.

Persistence is opt-in through `save_json(path, project_root=...)` and `load_json(path)`. The JSON
catalog has its own `catalog_format_version`, currently `1`, independent of Contract V1.1. Saving
writes atomically to the explicitly selected catalog path and refuses to overwrite any registered
source path. The JSON contains catalog metadata and hashes, not document bytes; loading does not
re-read or verify source files. Re-register a source file to detect changed contents. The JSON
file is editable and is not a tamper-proof audit log; keep appropriate backups and access controls.

Run the complete test suite from the repository root:

```powershell
python -m unittest discover -v
```
