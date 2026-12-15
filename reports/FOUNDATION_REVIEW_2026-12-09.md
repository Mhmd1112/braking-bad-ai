# Elevator AI Foundation Review — 2026-12-09

## Scope and method

This is a read-only review of the current workspace, following the project handoff. It covers the V1.1 data contract, parameter dictionary, tests, documentation, and the source catalog including its new optional JSON persistence. Original files under `project_sources/` were not opened or modified; the directory currently contains 17 PDFs and one DOCX, so no document-to-contract mapping is claimed here. No tests were run in this review.

## Findings by priority

### High — fix before downstream consumers rely on these APIs

**FR-01 — Malformed conflict candidates can raise an incidental exception.**

In `engineering/contracts/data_contract.py`, `SourceConflict.__post_init__()` reads `candidate.candidate_id` before checking that every tuple member is a `ConflictCandidate`. An invalid member such as `None` therefore raises `AttributeError`, rather than the contract's deliberate `ValueError`. Validate member types before reading fields. Add a regression test for malformed candidate members.

### Medium — decide or document before using these fields in calculations

**FR-02 — Measurement periods accept date-only strings and do not enforce chronology or timezone policy.**

`EngineeringBasis.__post_init__()` parses each boundary with `datetime.fromisoformat()` but does not require a full timestamp, an offset, or start-before-end. The contract documentation calls these ISO 8601 timestamps. A reversed period can pass construction. Decide whether date-only values and naive timestamps are allowed, define equal-boundary behavior, and enforce/document ordering before measurement comparisons are implemented.

**FR-03 — Rated physical fields accept zero without a domain-approved policy.**

The dictionary sets `minimum=0` for rated capacity, rated speed, car mass, motor rated power/torque/speed, among others. This is a software range rule, not evidence that zero is meaningful for an installed rated property. An elevator engineer should define field-specific admissible ranges. Preserve `Unknown` for unavailable values; do not use zero as a substitute.

**FR-04 — Source catalog loading does not validate registered paths against a project root.**

`SourceCatalog.load_json()` has no `project_root` argument, and `_catalog_from_data()` constructs `SourceEntry` records whose `project_relative_path` validation checks non-empty text but not that the path is relative, canonical, or confined to a project. `register_file()` does enforce containment when initially registering a real file. A loaded catalog can therefore contain misleading absolute or parent-traversal paths. Add a root-bound validation step when a catalog is attached to a project or saved, and reject paths that escape it. Do not interpret catalog metadata as proof that a source file exists or matches the recorded hash.

**FR-05 — Several field meanings remain descriptive and not calculation-ready.**

The dictionary and contract do not define the physical convention for the suspension ratio/rope count, the field-specific zero policies, a complete traffic distribution, or a typed tariff schedule/applicability model. The documents accurately describe these limits. Obtain engineering decisions and evidence before a calculation service consumes these records; no V2 schema or calculations are recommended by this review.

### Low — maintain the documented distinctions

**FR-06 — Voltage aliases remain distinct serialized values.**

`LINE_TO_NEUTRAL` and legacy `PHASE_TO_NEUTRAL` are both accepted. The current contract documentation explicitly says they have the same meaning and recommends the former for new records while retaining the legacy label on round-trip. This is an acknowledged compatibility choice; consumers comparing values should use the shared semantic helper rather than raw enum equality.

## Prior issue report status

The older `reports/INDEPENDENT_AUDIT_ISSUES.md` is partly stale against the current source:

- Its AUD-01 concern is addressed: JSON decoding now rejects unknown keys and rejects present malformed falsey `basis` values.
- Its AUD-02 concern is addressed: `validate_engineering_basis()` now reports basis metadata on inapplicable fields.
- Its AUD-03 concern is addressed: tests cover explicit `SuspensionArrangement.UNKNOWN` diagnostics.
- Its AUD-05 concern is addressed: tests cover rejection of numeric uncertainty on categorical fields.
- Its AUD-08 concern is addressed: tests include V1.0 `PrototypeDataset` loading and explicit migration.
- Its AUD-10 concern is documented: the two line-to-neutral labels are treated as a legacy alias.
- Its AUD-11 concern remains and is restated as FR-01.
- AUD-04, AUD-06, AUD-07, and AUD-09 remain engineering-policy questions or documented calculation-readiness limits, not authorization to change the schema.

The old issue report cites a 47-test run. The referenced handoff reports a later 75-test run, but this review did not rerun the suite; neither historical count is presented here as a fresh result.

## Review conclusion and next controlled step

The current code supports a traceable data layer with separate installation/prototype scopes, explicit unknowns, strict V1.0/V1.1 JSON keys, typed evidence metadata, and opt-in source-catalog persistence. These properties do not make the records engineering-validated or ready for performance calculations.

The next software step should be a small fix and regression test for FR-01, after which a fresh full suite can be run. In parallel, an elevator engineer should decide the FR-02, FR-03, and FR-05 domain conventions. Source-document mapping should begin only through the existing explicit catalog workflow, with human-reviewed classifications and scope labels; keep the original source files unchanged.
