# Elevator AI ("Braking Bad") — Engineer Decision Log

**Status:** Open decision log compiled from Stage 1 and Stage 2A–2D manifests only.  
**Scope notice:** Document-only artifact. No engineering answers are invented here, no values have been written to Data Contract V1.1 or `SourceCatalog`, and nothing has been promoted to measured or approved evidence.

---

## Priority 1 — Blocking for Any Calculation (5 items)

### DL-01 — Electrical energy boundaries for Stored, Returned, Baseline draw, and Saving
- **Question:** Which exact electrical boundaries and sign conventions apply to *Stored* (`1.826 Wh`, `333.2 kWh/year`), *Returned* (`1.665 Wh`, `303.9 kWh/year`), *Baseline draw* (`624.4 kWh/year`), and *Saving* (`48.7 %`), and should whole-elevator/utility-meter savings remain excluded until metered?
- **Why it matters:** Mixing DC-link, storage-port, internal-chemical, and AC utility-meter boundaries produces invalid energy balances and misleading savings claims.
- **Source:** `stage2b_case_study_candidates.md`, `stage2c_consistency_report.md`, `final_report_locator_map.md` (`project_sources/Full Report/final report.pdf`, PDF pp. 22, 25, 26, 41).
- **Existing evidence:** Table 1 prints `"Grid saving of the traction drive"` (p. 22) and `"Energy stored in the battery"` (p. 22); Table 5 states `"at the DC link"` (p. 25); Section 5.2.2 states `"The percentage refers to the energy the traction drive needs to move the car."` (p. 26); Section 8.3 states `"the energy actually accepted by storage is measured separately at the storage port"` (p. 41).
- **What a decision unlocks:** Unambiguous `EnergyBoundary` and `EnergyFlow` definitions for any future deterministic energy-accounting module and reporting template.
- **Decision / decided by / date:** _[Blank — pending engineer decision]_
- **Methodology note (Stage 2H):** The methodology (PDF p6, p8, p9) defines regenerated power as recovered electrical power at the motor/inverter output toward the DC link, with converter storage internals outside its model and no building-meter boundary. This is consistent with the DC-link scope of the case study but does not define the boundary for Stored, Returned, or Baseline draw. Still needs engineer decision.
- **Supervisor reply (relayed verbally by the owner, 2026-12-09; supervisor name not recorded):** 'Stored is calculated theoretically without losses.' NOTE OF CONFLICT, UNRESOLVED: Stage 2C showed Stored/Gross = 0.912 = 0.95 x 0.96 (Table 4 assumed DC-DC and battery efficiencies), so the reported Stored value does include assumed constant path losses. Clarification question sent back: does 'without losses' mean 'without real measured, thermal, ageing or internal battery losses beyond the assumed constant efficiencies'? Boundary for Returned, Baseline draw and Saving not answered.
- **Supervisor clarification (relayed verbally, 2026-12-09):** Since efficiencies are stated in the report, Stored is calculated with those stated efficiencies, i.e. it includes the assumed constant path losses (Table 4: 0.95 x 0.96 = 0.912). This explains the earlier 'without losses' wording and is consistent with Stage 2C. Still unanswered: the boundary for Returned, Baseline draw and Saving.

### DL-02 — Meaning and treatment of the 2:1 roping ratio in the report equations
- **Question:** How should the stated `2:1` roping ratio be modeled mechanically (rope/sheave speed ratio, effective inertia, torque, and traction-sheave mapping), given that the report's Section 5.1 equations (`Eqs. 86–95`) omit any `2:1` factor?
- **Why it matters:** Applying 1:1 translational equations to a 2:1 roped lift without verified sheave/rope geometry can misstate motor torque, speed, and rotational inertia.
- **Source:** `stage2b_case_study_candidates.md`, `stage2d_recomputation_report.md` (`final report.pdf`, PDF pp. 22–23).
- **Existing evidence:** Table 2 lists `"Q = 630 kg / 2:1 / 0.80 m/s (sheave diameter 120 mm, 254.6 rpm)"` (p. 22), while Section 5.1.1 uses `Meq = mc + mw + mL` and `Fm = Meq*a + Δm*g` without rotor/sheave inertia or a `2:1` multiplier (p. 23).
- **What a decision unlocks:** Safe specification of mechanical/kinematic equations and `SuspensionConfiguration` semantics before any torque or dynamics module is implemented.
- **Decision / decided by / date:** _[Blank — pending engineer decision]_
- **Methodology note (Stage 2H):** No roping ratio (1:1 or 2:1) was found in the methodology text layer; it uses a gear ratio and sheave radius instead. The methodology therefore does not answer this item.
- **Supervisor reply (relayed verbally, 2026-12-09):** The remaining inputs and conventions were assumptions; no real data is available. This item is therefore treated as a case-study assumption, not an answered engineering question. The 2:1 treatment stays as defined by the report equations.
- **Catalogue note and unreviewed hand-check (Stage 3A):** The Alberto Sassi catalogue (REV 2023/01, G-180 T3 row, PDF p12) lists roping 2:1 and sheave speed 254.6 rpm, which equals 2 x 0.8 m/s / (pi x 0.120 m). A hand-check by the assistant (calculated, NOT reviewed) gives a peak torque of about 128 N.m (full load, down, start of deceleration, force 4267 N halved by 2:1, radius 0.06 m) versus the 130 N.m in the report, and a peak DC-link power of about 2.6 kW (4267 N x 0.8 m/s x 0.765). Without the 2:1 factor the torque would be about 256 N.m. Interpretation to confirm by an engineer: the 2:1 ratio enters shaft speed and torque but cancels in car-level energy, so its absence from Eqs. 86-95 may be consistent. Item stays open.

### DL-03 — Origin and modeling treatment of the `0.161 Wh` in the 45% balanced cases
- **Question:** Should future deterministic trip models include deceleration kinetic-energy recovery for balanced cars (`0.161 Wh` in Table 3 via `Eqs. 94–95`), and what low-speed cutoff, friction, and brake-timing losses must be defined before doing so?
- **Why it matters:** Potential-energy-only models yield `0.000 Wh` at 45% balance, whereas ideal kinetic-energy recovery yields `0.161 Wh` only by omitting friction, rotational inertia, and low-speed cutoff losses.
- **Source:** `stage2d_table3_candidates.md`, `stage2d_recomputation_report.md` (`final report.pdf`, PDF pp. 23–24).
- **Existing evidence:** Table 3 prints `0.161` Wh for both `Up` and `Down` at `45 % Q (balanced)` (p. 24), reproduced by `Eqs. 94–95` (`0.5 * Meq * v² * 0.765 / 3600 = 0.1610 Wh`) using `Meq = 2367.0 kg` and `v = 0.80 m/s` (p. 23).
- **What a decision unlocks:** Approved trip-phase integration rules (acceleration, cruise, deceleration, and stopping cutoff) for Stage 4 physics modeling.
- **Decision / decided by / date:** _[Blank — pending engineer decision]_
- **Walkthrough note (Stage 4B):** Per-phase evaluation of `Eqs. 86–95` confirms that in the `45%` balanced cases (`Δm = 0`), `E_accel = 0.000 Wh` (motoring phase clipped by `max(0, .)`), `E_cruise = 0.000 Wh`, and `E_decel = 0.765 × 0.5 × 2,367.0 × 0.80² / 3600 = 0.160956 Wh` (printed `0.161 Wh`). Because phases are clipped rather than netted and no friction, rotational inertia, or low-speed cutoff is modeled, an engineer decision is needed on whether this `0.161 Wh` term should be retained as an idealized upper bound or excluded until low-speed stopping losses are characterized.
- **Methodology note (Stage 2H):** The methodology applies max(0, -P_mech) to instantaneous mechanical power (Eq. 41, PDF p8), excluding motoring power. This suggests the per-phase clipping in the case-study equations may be a definition of GROSS regenerated energy, with motoring energy accounted separately (the report's Fig. 2 has a 'Drawn from DC link' series), rather than an omission of netting. Question for the engineer: is the 0.161 Wh in the 45% cases legitimate gross regeneration, and does the 48.7% saving net the drawn energy against the same baseline? The methodology also includes rotor/sheave inertia and viscous friction terms that the case-study equations do not, and uses direction-dependent efficiencies, whereas the case study applies one constant 0.765.
- **Supervisor reply (relayed verbally, 2026-12-09):** The remaining inputs and conventions were assumptions; no real data is available. This item is therefore treated as a case-study assumption, not an answered engineering question. The per-phase clipping and the 0.161 Wh stay as defined by the report equations.

### DL-04 — Authoritative source and engineering basis for machine and storage ratings
- **Question:** What are the exact OEM part numbers, datasheets, and rating bases for the Alberto Sassi G-180 T3 (`3.5 kW` shaft output vs. electrical input; `130 N·m`), the Altivar 71 drive, and the proposed `13S NMC / 80 Ah` pack (nameplate vs. usable capacity), and how should the Table 2 `[1]` citation mismatch be resolved?
- **Why it matters:** Without verified OEM datasheets and power/capacity bases, equipment ratings cannot be marked `Datasheet Verified` or used in efficiency and protection calculations.
- **Source:** `stage2b_case_study_candidates.md` (`final report.pdf`, PDF pp. 22, 26, 27, 42, 44).
- **Existing evidence:** Table 2 prints `"3.5 kW and 130 N·m at the selected operating point [1]"` (p. 22), while Reference `[1]` (p. 42) is Cao et al. (2016) and the Alberto Sassi catalogue is `[34]` (p. 44, cited as `[35]` on p. 22); neither `3.5 kW` power basis nor `80 Ah` nameplate/usable basis is stated.
- **What a decision unlocks:** Validated `EngineeringBasis` metadata (`motor_power_basis`, `storage_capacity_basis`) and verified OEM datasheet registration in `SourceCatalog`.
- **Decision / decided by / date:** _[Blank — pending engineer decision]_
- **Supervisor reply (relayed verbally, 2026-12-09):** The source for the drive/machine data is Alberto Sassi. Interpretation to confirm: this refers to the traction machine (3.5 kW / 130 N.m), whose catalogue the report lists as [34]/[35], not reference [1]. No datasheet file exists in the repository, so these remain reported case-study values, not datasheet-verified. The Altivar 71 drive data source was not addressed.
- **Catalogue note (Stage 3A):** The supplied catalogue (Catalogue Gearless rev 2023_01.pdf, sha256 e539209e4e5c2a97a40e0b7dc64735f7613f64de884b39ebb268bef412e286b9, REV 2023/01) contains G-180 T3, and its selection row (PDF p12) matches the report Table 2 machine inputs (630 kg, 2:1, 0.8 m/s, 120 mm sheave, 254.6 rpm, 3.5 kW, 20 poles, 130 N.m operating point; rated torque 140 N.m on PDF p7). This is a manufacturer selection table, not a measurement or proof of the installed unit, so values remain literature-reported and unverified. The catalogue marks the shaft efficiency 0.85 as supposed (assumed). Report ref [34] cites rev. 1, Jan. 2024, pp. 11 and 14, but the supplied revision is REV 2023/01 and its printed p14 is G-180 T5: edition mismatch to clarify. Not in the catalogue: motor voltage, current, electrical efficiency, inertia, and any Altivar 71 data.
- **Catalogue edition note (Stage 3B):** The newer catalogue (Catalogue_gearless_2024_01.pdf, sha256 a2bd719461cfc1cfaa2a7d560c1ea8def158b62d3690cb4d98fd96b2b2b6b74a, printed REV. 1 - 01/2024) lists G-180 T3 on printed pp. 11 and 14, matching the edition and pages cited by report ref [34]. This resolves the edition mismatch noted in Stage 3A as far as the cited source is concerned. G-180 T3 values are the same as in REV 2023/01 (3.5 kW, 130 N.m operating point, 140 N.m maximum, 20 poles, 630 kg, 2:1, 0.8 m/s, 120 mm sheave, 254.6 rpm); the 0.85 shaft efficiency is still marked supposed. Still not in the catalogue: motor voltage, current, electrical efficiency, inertia. Values remain literature-reported and unverified (manufacturer selection table, not a measurement or proof of the installed unit). Decision field stays blank.
- **Drive selection (Stage 3C, owner instruction 2026-12-10):** The drive model ATV71HU40N4 (4 kW, 380-480 V class; neighbour ATV71HU30N4, 3 kW) was selected from the supplied Altivar 71 catalogue (Altivar71_catalogue_2014_04.pdf, sha256 b1b826508c73d2d8cd8becd4e3c8c07529e4cf8b2b96d9229e863ed59544de45, April 2014) by power only, as delegated by the supervisor (relayed verbally). The CHOICE is an 'assumed' project input, UNCONFIRMED because the motor rated current is not available (HU40N4 maximum continuous current 10.5 A at 380 V, PDF p16). The printed catalogue values stay literature-reported and unverified. The drive must never be described as confirmed, installed or datasheet-verified.
- **Braking resistor (Stage 3C):** The catalogue lists a standard resistor (VW3A7701, 100 ohm, 0.05 kW) and a hoist resistor (VW3A7802, 60 ohm, 5.6 kW) for this drive class (PDF p59, p62). The report does not state which is used: open question. Not in the catalogue for these references: numeric DC-bus voltage and drive efficiency. Returning energy to the line needs an optional network braking unit or Active Front End (PDF p63, p65); the standalone drive dissipates it in the resistor.
- **Open question for the supervisor:** motor rated current (or voltage) of the G-180 T3, to confirm or replace the drive assumption.

### DL-05 — Scope separation between the 45% case-study balance input and the 50% methodology convention
- **Question:** Confirm that the G-180 T3 case study's `45%` (`β = 0.45`) balance factor and the general methodology's `50%` convention remain permanently separated across scopes, and clarify what counterweight balance applies to any physical prototype or general installation.
- **Why it matters:** Silently substituting `50%` for `45%` (or vice versa) changes mass imbalance `Δm` and every downstream regeneration figure.
- **Source:** `STAGE1_NOTES.md`, `source_catalog_stage1.json`, `stage2b_case_study_candidates.md` (`final report.pdf`, PDF p. 23; `Braking_Bad_Methodology & Problem Formulation.pdf`).
- **Existing evidence:** Table 2 uses `"balance factor β = 0.45"` (p. 23); Stage 1 recorded `conflicts_with` between `stage1-final-report` (`g180_t3_case_study`) and `stage1-methodology` (`general_methodology`) without resolving it.
- **What a decision unlocks:** Clear scope-isolation rules for `ElevatorInstallation` vs. `PrototypeDataset` and explicit `counterweight_convention` enforcement.
- **Decision / decided by / date:** _[Blank — pending engineer decision]_
- **Methodology note (Stage 2H):** The 50% counterweight convention is stated in the methodology (PDF p3, Eq. 8) as a general convention. The case study input is 0.45. The two remain separately scoped and unmerged.
- **Supervisor reply (relayed verbally, 2026-12-09):** The remaining inputs and conventions were assumptions; no real data is available. This item is therefore treated as a case-study assumption, not an answered engineering question. Both 45 percent (case study) and 50 percent (methodology convention) remain separately scoped assumptions.

---

## Priority 2 — Needed Before Measurement Review (3 items)

### DL-06 — Scanned experimental PDF review plan and PDF-to-image tool authorization
- **Question:** How should the quarantined 12-page scanned PDF (`project_sources/analysis/Braking_Bad_Experimental_Work_and_Results.pdf`) be visually reviewed and scoped (`g180_t3_case_study` vs. `physical_prototype`), and does the owner authorize installing a PDF-to-image renderer (e.g., `pypdfium2` or `PyMuPDF`)?
- **Why it matters:** No experimental plots or tables from this file can be treated as evidence until visually inspected, and no PDF-to-image renderer is currently installed in `C:\Python313`.
- **Source:** `STAGE1_NOTES.md`, `source_catalog_stage1.json`, `final_report_locator_map.md`.
- **Existing evidence:** Registered as `stage1-experimental-results` with `scope = unknown`, `extraction_status = ocr_needed`, `review_status = pending`, 12 pages read from PDF structure only; no values extracted.
- **What a decision unlocks:** Authorized visual inspection, manual transcription into unpromoted `ExtractionCandidate` records, and scope confirmation for Stage 2 measurement readiness.
- **Decision / decided by / date:** _[Blank — pending engineer/owner decision]_

### DL-07 — Missing simulation source code and raw datasets
- **Question:** Are the original MATLAB/Simscape scripts, input files, and raw numeric datasets behind Sections 5.1–5.4 available to be archived as verifiable project sources?
- **Why it matters:** Without the original simulation scripts and raw datasets, cell-model RMSE, supercapacitor three-branch transients, and coupled HESS stress tests cannot be independently reproduced.
- **Source:** `stage2d_recomputation_report.md` and project handoff (`ENGINEERING_DATA_INVENTORY.md`).
- **Existing evidence:** The repository contains PDF reports only; no simulation scripts, tabular datasets, or raw measurement logs are present.
- **What a decision unlocks:** Reproducible verification of Section 5.3–5.4 storage/HESS results and Stage 5 calibration/validation records.
- **Decision / decided by / date:** _[Blank — pending engineer decision]_

### DL-08 — Visual inspection of unrendered figures (`Figs. 1, 2, 3, 11` and others)
- **Question:** Do `Figs. 1, 2, 3, 11` (and the remaining embedded figures in `final report.pdf`) need full-page visual inspection, or are the text-layer tables and prose sufficient for the case-study baseline?
- **Why it matters:** Those figures were not rendered or visually inspected in Stage 2A (corrected to `not visually inspected` in Stage 2B), so no plotted curve or diagram detail from them is verified.
- **Source:** `final_report_locator_map.md`, `stage2b_case_study_candidates.md` (`final report.pdf`, PDF pp. 23, 24, 25, 37).
- **Existing evidence:** Captions and surrounding tables are clear in the `pypdf` text layer, while the embedded images themselves were not rendered.
- **What a decision unlocks:** Either closure of the Stage 2A visual-inspection gap (if authorized with a renderer) or formal exclusion of uninspected figure data from evidence extraction.
- **Decision / decided by / date:** _[Blank — pending engineer decision]_

---

## Priority 3 — Housekeeping (4 items)

### DL-09 — Disposition of 0-byte empty PDFs
- **Question:** Should valid copies of the three 0-byte PDFs (`Presentation_and_Poster_Final.pdf`, `Research_Fundamentals_Extended.pdf`, `Research_Paper_Production_Final.pdf`) be recovered, or should they be formally recorded as unavailable/excluded?
- **Why it matters:** Empty 0-byte files cannot be registered in the Stage 1 allowlist and create ambiguity about whether project deliverables are missing.
- **Source:** `STAGE1_NOTES.md` (`project_sources/Essential Files/`).
- **Existing evidence:** All three files measure `0` bytes and were explicitly excluded from `source_catalog_stage1.json`.
- **What a decision unlocks:** A clean, finalized primary-source inventory with no unexplained empty files.
- **Decision / decided by / date:** _[Blank — pending owner decision]_

### DL-10 — Classification of `Final Report ChestQuest - Fatma Said.pdf` and `IEEE-Citation-StyleGuide.pdf`
- **Question:** Should `Final Report ChestQuest - Fatma Said.pdf` and `IEEE-Citation-StyleGuide.pdf` be permanently excluded from the elevator engineering evidence set as unrelated/administrative files?
- **Why it matters:** Leaving non-elevator files unclassified risks accidental inclusion in future retrieval or evidence indexes.
- **Source:** `STAGE1_NOTES.md` (`project_sources/Essential Files/`).
- **Existing evidence:** Both files were excluded from Stage 1 and flagged as `"needs human classification"`.
- **What a decision unlocks:** Finalized exclusion rules for any future RAG/source-allowlist pipeline.
- **Decision / decided by / date:** _[Blank — pending owner decision]_

### DL-11 — Schedule and scope for deferred research papers, references, and DOCX
- **Question:** When and under what scope (`external_research_paper` / `external_research_summary`) should the 6 papers in `Math Model/Researches/`, `References/References.pdf`, and `Literature Review/researches we used.docx` be registered?
- **Why it matters:** Deferring these without a disposition leaves external literature outside the tracked SHA-256 catalog and leaves the `.docx` uninspected.
- **Source:** `STAGE1_NOTES.md` (`project_sources/Math Model/Researches/`, `References/`, `Literature Review/`).
- **Existing evidence:** All 8 files were explicitly deferred in Stage 1; no DOCX reader is installed.
- **What a decision unlocks:** Controlled Stage 1B/Stage 2 expansion of the external-literature catalog if needed for retrieval.
- **Decision / decided by / date:** _[Blank — pending owner decision]_

### DL-12 — Table 5 rounding note (`128.1` vs. printed `128.2 kWh/y`)
- **Question:** Confirm that the `0.1 kWh/y` difference in Table 5's `200 trips/day` row (`249.7 - 121.6 = 128.1` vs. printed `128.2 kWh/y`) is accepted as a display-rounding artifact of unrounded intermediate values rather than an arithmetic error.
- **Why it matters:** Preserving the printed value verbatim while documenting the rounding note prevents false failure flags in downstream audits.
- **Source:** `stage2b_case_study_candidates.md`, `stage2c_consistency_report.md` (`final report.pdf`, PDF p. 25).
- **Existing evidence:** Stage 2C Check 8a recorded `249.7 - 121.6 = 128.1 kWh/y` vs. printed `128.2 kWh/y` (`-0.0780%` relative difference), while the `500` and `800 trips/day` rows match exactly (`0.0000%`).
- **What a decision unlocks:** Closure of the single rounding discrepancy flagged in Stage 2C.
- **Decision / decided by / date:** _[Blank — pending engineer decision]_

---

## Verified Consistent (Internal Consistency Only, NOT Validation)

The following checks passed pure arithmetic recomputation from the report's printed inputs and equations in Stages 2C and 2D. **Passing internal consistency checks confirms only that the report's printed arithmetic follows its stated simplified equations; it does NOT validate physical accuracy, hardware suitability, OEM compliance, or real-elevator performance.**

- **Stage 2C (Checks 1–8):** Counterweight mass (`900 + 0.45 × 630 = 1,183.5 kg`, exact); acceleration (`0.80 / 2.5 = 0.32 m/s²`, exact) and trip distance (`2 × 1.0 + 8 = 10 m`, exact); aggregate efficiency (`0.85 × 0.90 = 0.765`, exact); annual gross (`365.365` vs. `365.4 kWh/y`), annual returned (`303.8625` vs. `303.9 kWh/y`), daily stored (`0.9129` vs. `0.913 kWh/day`), and saving ratio (`48.67%` vs. `48.7%`) all match within 1-decimal rounding; Table 4 efficiencies (`0.95 × 0.96 = 0.912`, `0.912² = 0.831744 ≈ 0.832`) explain the `stored/gross`, `returned/stored`, and `returned/gross` ratios; Table 5 `500` and `800 trips/day` rows satisfy `Baseline - Returned = Grid with recovery` exactly.
- **Stage 2D (Table 3 Recomputation):** The report's explicitly stated 3-phase translational model (`Eqs. 86–95`, `g = 9.81 m/s²`, `ηtotal = 0.765`, no `2:1` roping factor) reproduces all 10 printed Table 3 gross-regeneration values to 3 decimal places (`max abs diff = 0.0004 Wh`) and reproduces the printed `2.002 Wh` mean (`2.0022 Wh`, `+0.0100%`).

---

## Project data status (supervisor reply, 2026-12-09)

No real measurement data exists for this project. All values are assumptions, calculations, or simulation outputs. No value may be labelled Measured. The project is an analytical/simulation study; any model built on it must label its outputs as assumption-based.
