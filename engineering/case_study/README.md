# G-180 T3 Case-Study Report Reproduction Module

## What this is
`engineering/case_study/g180_t3_report_model.py` is a deterministic, case-study-only Python reproduction of the simplified 3-phase translational-mass equations (**Eqs. 86–95**) recorded in `project_manifests/stage2d_recomputation_report.md` and `project_manifests/stage2d_table3_candidates.json`.

Every parameter on `CaseStudyModelInputs` is required with explicit units in the field name (no case-study defaults). The reported case-study inputs are stored separately in `G180_T3_REPORTED_INPUTS` for tests and reference reproduction only.

## What this is NOT
- **Not** a general-purpose elevator regenerative-energy model.
- **Not** validated against physical elevator measurements, OEM datasheets, or field tests.
- **Not** an energy-savings, battery/supercapacitor, tariff, or payback estimator.
- **Not** coupled to Engineering Data Contract V1.1 (`engineering/contracts/`) or `SourceCatalog`.

## Unresolved Decision Log Items
This module preserves the report's equations as printed and resolves **none** of the open engineering decisions in `project_manifests/ENGINEER_DECISION_LOG.md`, including:
- **DL-01:** Electrical energy boundaries for Stored, Returned, Baseline draw, and Saving.
- **DL-02:** Physical meaning and modeling treatment of the `2:1` roping ratio (omitted in Eqs. 86–95).
- **DL-03:** Origin and admissibility of the `0.161 Wh` deceleration kinetic-energy recovery in `45%` balanced cases.
- **DL-04:** Authoritative OEM datasheets and rating bases for the machine (`3.5 kW / 130 N·m`) and drive.
- **DL-05:** Scope separation between the `45%` case-study balance input and the `50%` general-methodology convention.

## Meaning of Passing Tests
Passing unit tests confirm only that the Python implementation faithfully reproduces the report's printed arithmetic (`Table 3` and `2.002 Wh` mean). They do **not** validate physical accuracy, hardware suitability, safety, or real-world elevator performance.
