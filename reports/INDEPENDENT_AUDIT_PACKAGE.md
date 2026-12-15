# Independent Audit Package — Engineering Engine V1.1 / Data Contract V1.1

**Prepared:** 2026-12-08  
**Purpose:** Compact handoff for an independent engineering and software-architecture review.  
**Audit boundary:** Inspection and tests only. No source code was changed and no engineering-performance calculation was run.

## Architecture overview

The repository separates a general installation record from project-specific prototype/reference data:

- `ElevatorInstallation` represents a general installation and serializes with scope `general_installation`.
- `PrototypeDataset` represents project-specific reference data and serializes with scope `project_prototype`.
- Both use the shared field dictionary, but neither record type inherits from, defaults from, or automatically copies data to the other.

The contract is a data and evidence layer, not an elevator performance model. Records contain optional parameter fields; omitted values remain absent, while an explicit unknown is represented as `value=None` and `ParameterStatus.UNKNOWN`. The layer does not claim physical suitability or validate code compliance.

## Important classes and interfaces

| Type/interface | Role |
| --- | --- |
| `ContractValue` | Value, explicit unit, evidence status, optional source/uncertainty, confirmation flag, note, and `EngineeringBasis`. |
| `EngineeringBasis` | Typed context for operating condition, motor power, voltage, counterweight convention, suspension, storage capacity, energy boundary/flow, and measurement interval. |
| `SourceReference` | Source identity and locator: document metadata, page/section/table, workbook sheet/cells, or record ID. |
| `SourceConflict` / `ConflictCandidate` | Stores competing sourced values and optional explicit human resolution. |
| `ExtractionCandidate` | Keeps extracted text/value and review state separate from contract parameters; acceptance does not promote it. |
| `FIELD_DICTIONARY` / `field_definition()` | Canonical parameter IDs, definitions, units, dimensions, value kinds, choices, and numeric limits. |
| `validate_installation()` | Returns omitted dictionary fields as a data-collection coverage list; does not insert values. |
| `validate_engineering_basis()` | Reports selected interpretation gaps; does not infer or correct bases. |
| `calculation_support()` | Explicitly reports this contract layer as data-only, with no engineering calculations enabled. |

Contract records use frozen dataclasses and read-only parameter mappings. Compatible input units are retained as supplied; the contract uses unit normalization for dimensional/range checks, not to rewrite stored values into SI.

## Data flow

1. A caller creates a `ContractValue` and adds it under a supported dictionary ID.
2. `ElevatorInstallation` or `PrototypeDataset` validates parameter shape, type, range, unit dimension, evidence/source rules, and record-level conflict/extraction metadata.
3. `validate_installation()` and `validate_engineering_basis()` provide separate coverage and engineering-basis diagnostics.
4. `to_json()` serializes the record; the matching type’s `from_json()` checks scope and reconstructs typed records.
5. A V1.0 record remains V1.0 unless the caller explicitly invokes `migrate_to_v1_1()`. Migration adds no inferred engineering metadata.

## Schema compatibility

- New records default to schema `1.1`; `1.0` is accepted by both record classes.
- JSON scope is checked against the requested record type.
- V1.0 omits V1.1 bases, conflicts, and extraction candidates; extended metadata on a V1.0 record is rejected by record validation.
- `SourceReference` retains its prior positional fields and appends optional document identity fields.
- The existing regression suite tests V1.0 loading and explicit migration for `ElevatorInstallation`; it does not cover the corresponding `PrototypeDataset` legacy path.
- See **AUD-01** in `INDEPENDENT_AUDIT_ISSUES.md` for permissive handling and loss of unrecognized JSON fields.

## Data categories represented

The machine-readable dictionary currently includes:

1. Building identity/geography, floor count, and travel height.
2. Elevator rated capacity/speed, car and counterweight mass, balance fraction, traction type, and descriptive suspension ratio.
3. Motor ratings/type and drive identity/topology.
4. Supply voltage/frequency/phases and import/export/net energy records.
5. Traffic daily trips, average occupancy, operating hours, and an external profile reference.
6. Regenerative-equipment descriptors and storage type/capacity/power fields.
7. Tariff energy/demand rates, currency, effective-from date, TOU reference, export compensation, and grid restrictions.

The dictionary and docs intentionally keep several schedules/profiles as external references or free text. They are not parsed or simulated in this version.

## Known limitations for the reviewer

- Passing software tests establishes implemented contract behavior only; it is not engineering validation.
- There is no PDF/Excel ingestion parser, tariff/traffic profile parser, frontend, API, database, chatbot, or data-promotion workflow.
- No regenerative energy, motor/drive/converter/storage performance, energy savings, emissions, or financial calculations are implemented or authorized here.
- Evidence locators are not hashes or authentication; requiring a source reference does not prove its quality.
- Several engineering meanings remain descriptive or incomplete, notably car-mass inclusion, suspension ratio convention, exact meter wiring/boundary, tariff applicability, storage usable window, and detailed traffic distributions.
- Review issues include JSON round-trip integrity, basis applicability, incomplete unknown-basis diagnostics, and untested compatibility/error paths; see the ranked issue report.

## Exact inspected-file inventory

### Implementation and tests

- `engineering/contracts/data_contract.py`
- `engineering/contracts/parameter_dictionary.py`
- `engineering/contracts/__init__.py`
- `engineering/tests/test_data_contract.py`
- `engineering/core/units.py`
- `engineering/core/parameters.py`
- `engineering/core/provenance.py`

### Documentation and prior handoff

- `engineering/README.md`
- `reports/ENGINEERING_DATA_CONTRACT.md`
- `reports/ENGINEERING_PARAMETER_DICTIONARY.md`
- `reports/ENGINEERING_TEST_RESULTS.md`
- `reports/LATEST_CHATGPT_HANDOFF.md`

### Review artifacts created in this task

- `reports/INDEPENDENT_AUDIT_PACKAGE.md`
- `reports/INDEPENDENT_AUDIT_ISSUES.md`

## Recommended independent-review reading order

1. `engineering/contracts/data_contract.py`
2. `engineering/contracts/parameter_dictionary.py`
3. `engineering/tests/test_data_contract.py`
4. `engineering/core/units.py`
5. `engineering/core/parameters.py` and `engineering/core/provenance.py`
6. `reports/ENGINEERING_DATA_CONTRACT.md` and `reports/ENGINEERING_PARAMETER_DICTIONARY.md`
7. `engineering/README.md`, `reports/ENGINEERING_TEST_RESULTS.md`, and `reports/LATEST_CHATGPT_HANDOFF.md`

## Verification performed for this package

Exact command executed from the project root:

```text
rtk proxy python -m unittest discover -v
```

**Actual result:** 47 tests ran; 47 passed, 0 failures, 0 errors, 0 skipped. Exit code was 0. No warnings appeared in the output. The test suite does not establish engineering validity, and no linter, type checker, or coverage tool was run.
