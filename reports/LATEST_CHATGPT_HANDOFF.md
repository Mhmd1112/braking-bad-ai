# Engineering Data Contract V1.1 — Handoff

## 1. Task summary

Refined Data Contract V1.0 to preserve engineering interpretation bases, richer source identity, source conflicts, and future document-extraction candidates. The implementation remains a data-contract layer; it neither evaluates equipment performance nor derives engineering results.

Implemented:

- Typed basis metadata for motor power, supply voltage, rated/measured operating condition, counterweight convention, reeving, storage capacity, and electrical-energy boundary/direction/interval.
- Expanded source identity and locators.
- Explicit unresolved/resolved source conflict records.
- Separate PDF/Excel/manual extraction candidates with review state and no automatic promotion.
- Explicit V1.0 loading and V1.1 migration, updated dictionary/docs/example/tests.

Not implemented:

- PDF/Excel ingestion, user-interface, API, database, or chatbot.
- Any new mechanical/electrical equation, motor/drive/converter/storage performance model, energy recovery/savings or financial calculation.

## 2. Files created, modified, and deleted

### Modified

- `engineering/contracts/data_contract.py` — V1.1 schema models, typed bases, provenance fields, source conflicts, extraction candidates, basis diagnostics, JSON compatibility/migration.
- `engineering/contracts/parameter_dictionary.py` — clarified/added engineering fields and measurement categories; retained legacy ambiguous storage field with basis diagnostic.
- `engineering/contracts/__init__.py` — exports V1.1 contract types and diagnostics.
- `engineering/tests/test_data_contract.py` — added/updated regression coverage for V1.1 evidence and basis behavior.
- `engineering/examples/hypothetical_installation.json` — updated to V1.1; illustrative values remain explicitly hypothetical, with unknown masses and basis metadata.
- `engineering/README.md` — documented V1.1 API, migration and limitations.
- `reports/ENGINEERING_DATA_CONTRACT.md` — replaced V1.0 design with V1.1 schema/evidence/conflict/migration rules.
- `reports/ENGINEERING_PARAMETER_DICTIONARY.md` — updated field definitions, units, bases and evidence records.
- `reports/ENGINEERING_TEST_RESULTS.md` — retained historical results and recorded V1.1 final suite outcome.
- `reports/LATEST_CHATGPT_HANDOFF.md` — this handoff.

### Created / deleted

- Created: none.
- Deleted: none in the resulting workspace.
- Original research files under `project_sources/` were not modified.

## 3. Schema/version changes

New records use `schema_version: "1.1"` and include `basis` with parameter values plus record-level `conflicts` and `extraction_candidates` arrays.

V1.0 documents remain loadable and serialize as V1.0. `migrate_to_v1_1()` is explicit; old records gain no inferred fields. Their missing basis remains `None`, and `validate_engineering_basis()` surfaces needed interpretations. Unsupported schema versions are rejected.

Existing `SourceReference` positional argument order was preserved. Optional fields were appended for document ID, title, revision, version, source date and table locator.

### Engineering basis types

- `OperatingConditionBasis`: rated, nameplate, measured rated test, measured operating, simulated, derived, unknown.
- `MotorPowerBasis`: shaft output or electrical input.
- `VoltageBasis`: line-to-line, phase-to-neutral, DC bus, unknown.
- `CounterweightConvention`: mass-only, car mass plus explicit fraction of rated capacity, custom, unknown.
- `SuspensionConfiguration`: 1:1, 2:1, other, unknown, optional ratio numerator/denominator and rope count.
- `StorageCapacityBasis`: nameplate, usable, unknown.
- `EnergyBoundary`: grid connection, elevator supply, drive input, DC bus, motor terminals, storage terminals, other, unknown.
- `EnergyFlow`: import, export, net-import-positive, unknown.
- Measurement interval: paired ISO 8601 start/end fields.

`validate_engineering_basis()` reports missing or inconsistent interpretation metadata. It does not resolve these issues or run a physical model.

### Parameter categories

- Building/geography: name, country, region, floor count, travel height.
- Elevator: capacity, rated speed, car mass, counterweight mass, counterweight balance fraction, traction type, suspension ratio.
- Motor/drive: motor type, rated power/torque/speed, drive manufacturer/model and topology.
- Electrical supply/measurements: voltage, frequency, phases, energy import, export and signed net energy.
- Traffic: daily trips, average occupancy, operating hours, external profile reference.
- Regeneration/storage: installed flag and equipment descriptors; legacy generic, nameplate, and usable storage capacity; power rating.
- Tariff/geography: energy/demand price, currency, effective date, TOU reference, export compensation and restrictions.

Every known parameter continues to preserve its original unit/value, status, uncertainty, user-confirmation flag, note and optional source. Missing values are not turned into zero or defaults.

## 4. Source evidence, conflicts, and extraction

### SourceReference

Preserves a source locator and optional document identity: `document_id`, `title`, `revision`, `version`, `source_date`, `page`, `section`, `table`, `sheet`, `cell_range`, and measurement `record_id`. Unknown metadata remains `None`. Measured, Datasheet Verified, Derived, and Approved Default values still require a source reference; this is not proof of source accuracy.

### SourceConflict

Stores two or more distinct `ConflictCandidate` records for the same parameter; each keeps its complete sourced `ContractValue`. An unresolved conflict has no selected candidate and cannot coexist with a known parameter value for that field. Resolution requires an explicit candidate ID, rationale, reviewer, and date/time. A stored known value must equal the selected candidate. No automatic source ranking or winner selection is implemented.

### ExtractionCandidate

Stores raw extracted text, optional parsed value, source locator, method (PDF text, OCR, Excel cell, manual transcription, other), tool name and pending/accepted/rejected review metadata. It is intentionally not a `ContractValue` and has no measured/datasheet status. Even an accepted candidate remains separate from `parameters`; no ingestion or promotion workflow exists.

## 5. Important implementation decisions and remaining ambiguities

- Typed basis fields describe what a value means; evidence `status` separately describes how that value is supported.
- `None`/`unknown` basis metadata is retained and reported, never guessed.
- The legacy `storage.capacity` identifier remains for compatibility but requires explicit nameplate/usable basis before engineering use. New namespaced `storage.nameplate_capacity` and `storage.usable_capacity` are clearer alternatives.
- Electrical energy records are only data. The contract requires explicit boundary, matching import/export/net convention and measurement interval for a complete basis; no arithmetic is performed.
- Counterweight convention and balance fraction are separate. A convention that depends on a fraction cannot clear basis diagnostics while that fraction is missing.
- The descriptive `elevator.suspension_ratio` field is cross-checked against typed `SuspensionConfiguration` when it explicitly says 1:1 or 2:1. This does not implement or validate 2:1 mechanics.
- Source document fields are optional because the source may not expose them. `source` itself must identify an actual source; no source identity is fabricated.
- Scope remains separated by `ElevatorInstallation` vs `PrototypeDataset` and serialized scope tag. Nothing is copied between them.
- Hypothetical example values are not real-world specifications and are not measurements.
- Remaining engineering ambiguities include detailed definitions for car-mass inclusion, counterweight design rules, measured-condition protocols, exact electrical meter wiring/boundary, energy sign convention at each system boundary, storage usable window, and interpretation of manufacturer ratings. Those require domain-specific review before any calculation can consume these fields.

## 6. Testing and verification

Exact command run from the project root:

```powershell
rtk proxy python -m unittest discover -v
```

Final actual result: **47 tests run; 47 passed, 0 failed, 0 errors, 0 skipped**. Runtime reported by `unittest`: 0.009 s. Exit code: 0. Output contained no warnings.

New tests cover basis values and missing/unknown metadata, source document identity/date/locators and legacy positional compatibility, source conflict retention and explicit resolution, conflict/value consistency, extraction review and non-promotion, prototype/general scope isolation, energy boundary/flow/interval, and V1.0 loading/migration.

During implementation, intermediate suite runs exposed an import error, an outdated basis expectation, and a missing source fixture. Each was corrected before the final passing run. No tests were skipped. No type checker, linter, coverage runner, document parser, or real-world engineering validation was run.

## 7. Known limitations

- No document ingestion parser is included; candidate classes only define a safe target representation.
- No candidate promotion workflow or approval audit log beyond the candidate review metadata exists.
- Source references are locators, not file hashes or proof of authenticity.
- Basis diagnostics flag gaps but do not certify compliance, accuracy, or physical compatibility.
- Traffic distributions, tariff schedules, and measurement intervals beyond simple boundary metadata are not fully modeled.
- Legacy V1.0 records may load without basis details; they must be reviewed and migrated before future calculations.
- Passing software tests is not engineering validation.

## 8. Critical API excerpts

Explicit legacy migration preserves the record and does not fill missing basis:

```python
def migrate_to_v1_1(self) -> "ElevatorInstallation":
    """Explicitly upgrade a V1.0 record; absent technical bases remain unknown."""
    if self.schema_version == SCHEMA_VERSION:
        return self
    return replace(self, schema_version=SCHEMA_VERSION)
```

Conflict validation prevents silent selection:

```python
if conflict.selected_candidate_id is None and current is not None and current.value is not None:
    raise ValueError(
        f"Unresolved conflict for {conflict.parameter_id} cannot coexist "
        "with a selected parameter value."
    )
if selected is not None and current is not None and current.value is not None:
    if current != selected.value:
        raise ValueError(
            f"{conflict.parameter_id} value differs from the explicitly "
            "selected conflict candidate."
        )
```

## 9. Approval and next safe phase

- **Ready for review:** schema V1.1, typed engineering bases, source identity, source conflict model, extraction candidate representation, migration behavior, docs/example and automated tests.
- **Requires engineering approval:** precise application-specific basis conventions and any later decision to select among conflicting source values.
- **Not approved by this work:** performance calculations, prototype extrapolation, or treating extracted candidates as facts.
- **Next safe phase:** engineering/domain review of the field basis vocabulary and conflict-resolution policy, then a separate approval for any future parser or calculation module. Do not begin performance calculations based only on this schema work.

**Explicit confirmation:** no regenerative-energy, motor, drive, converter, storage performance, savings, ROI or payback calculations were added.
