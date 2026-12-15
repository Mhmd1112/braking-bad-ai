# Stage 1 Source Registration Notes

**Manifest:** `project_manifests/source_catalog_stage1.json`  
**Registration script:** `engineering/tools/register_stage1_sources.py`  
**Catalog format:** `elevator_ai_source_catalog` (`catalog_format_version = 1`)  
**Scope notice:** Stage 1 registered **metadata and SHA-256 content hashes only**. No text was extracted, no OCR was run, no values were read from PDFs, and **nothing was promoted to measured or datasheet-verified evidence**.

---

## 1. Registered Stage 1 Allowlist (5 Sources)

| `source_id` | Relative Path | Size (bytes) | PDF Pages (structure only) | SHA-256 | `source_class` | `scope` | `extraction_status` | `review_status` |
| --- | --- | ---: | ---: | --- | --- | --- | --- | --- |
| `stage1-final-report` | `project_sources/Full Report/final report.pdf` | 2,706,559 | 44 | `262e97cf805a6294a0dc2433808ba55c758a5787c11c21ebef33c1bfae9b223f` | `primary_project_document` | `g180_t3_case_study` | `not_attempted` | `pending` |
| `stage1-methodology` | `project_sources/Math Model/Braking_Bad_Methodology & Problem Formulation.pdf` | 972,035 | 13 | `29066c67d96d94e5731065b088f0059bed221ef94e28babb0e8e19ae266e5385` | `primary_project_document` | `general_methodology` | `not_attempted` | `pending` |
| `stage1-problem-definition` | `project_sources/Problem Definition/Braking Bad_Problem Definition.pdf` | 268,309 | 3 | `dfbeb538a5e124c5867b84114626dc26968d453dd5734bc37f76b8248f50630f` | `primary_project_document` | `project_documentation` | `not_attempted` | `pending` |
| `stage1-literature-review` | `project_sources/Literature Review/Braking_Bad_literature_review.pdf` | 472,363 | 6 | `ed03bee2ab8117531f02f8baf1ff77c000d74ded714b9233c6c6e4cf290a0bce` | `external_research_summary` | `named_external_research` | `not_attempted` | `pending` |
| `stage1-experimental-results` | `project_sources/analysis/Braking_Bad_Experimental_Work_and_Results.pdf` | 7,721,408 | 12 | `0c87981c841c06b6d19c8326f6685d26bab9e8483c46bd957427f3d5e57429ff` | `primary_project_document` | `unknown` | `ocr_needed` | `pending` |

### Recorded Relationships
- `stage1-final-report` `conflicts_with` `stage1-methodology`: preserves the unresolved scope distinction between the G-180 T3 case study's **45%** counterweight balance input and the general methodology's **50%** counterweight convention without merging or resolving them.

### Conservative Enum & Schema Notes
- `ReviewStatus` has no `quarantined` member; `stage1-experimental-results` uses `ExtractionStatus.OCR_NEEDED` + `ReviewStatus.PENDING`, which enforces quarantine in `SourceCatalog` (attempting to mark text or evidence as `ReviewStatus.REVIEWED` raises `ValueError`).
- `stage1-experimental-results` uses `DesignScope.UNKNOWN` conservatively until visual review confirms whether it describes the G-180 T3 analytical case, a physical prototype, or another test setup.
- `DesignScope` has no `project_context` or `external_research_context` members; `project_documentation` was used for Problem Definition and `named_external_research` (paired with `SourceClass.EXTERNAL_RESEARCH_SUMMARY`) for Literature Review.
- `SourceEntry` has no dedicated `page_count` field in `catalog_format_version = 1`; structure-only page counts read via `pypdf` were recorded in each source's `ProcessingReview.reason` and in this notes file without altering the catalog schema.

---

## 2. Explicitly Excluded Files (Not Registered)

### Inside `project_sources/`
| File | Size (bytes) | Reason for Exclusion |
| --- | ---: | --- |
| `project_sources/Essential Files/Presentation_and_Poster_Final.pdf` | 0 | 0-byte empty/invalid file. |
| `project_sources/Essential Files/Research_Fundamentals_Extended.pdf` | 0 | 0-byte empty/invalid file. |
| `project_sources/Essential Files/Research_Paper_Production_Final.pdf` | 0 | 0-byte empty/invalid file. |
| `project_sources/Essential Files/Final Report ChestQuest - Fatma Said.pdf` | 1,553,752 | Not part of the elevator evidence set; **needs human classification**. |
| `project_sources/Essential Files/IEEE-Citation-StyleGuide.pdf` | 132,860 | Administrative citation guide, not elevator engineering evidence; **needs human classification**. |
| `project_sources/Literature Review/researches we used.docx` | 14,606 | No DOCX reader installed; deferred. |
| `project_sources/Math Model/Researches/Elevator_Paper_Main_Points_Summary research 3.pdf` | 36,481 | External research summary/paper; deferred to a later stage. |
| `project_sources/Math Model/Researches/research 1 math model.pdf` | 1,355,520 | External research paper; deferred to a later stage. |
| `project_sources/Math Model/Researches/research 2 math model.pdf` | 502,399 | External research paper; deferred to a later stage. |
| `project_sources/Math Model/Researches/research 5 math model.pdf` | 406,966 | External research paper; deferred to a later stage. |
| `project_sources/Math Model/Researches/research 6 math model.pdf` | 1,076,990 | External research paper; deferred to a later stage. |
| `project_sources/Math Model/Researches/research 7 math model.pdf` | 1,819,990 | External research paper; deferred to a later stage. |
| `project_sources/References/References.pdf` | 205,529 | Reference list; deferred to a later stage. |

### Outside `project_sources/` (Not Primary Evidence)
- `engineering_review_package/` and `engineering_review_package.zip` — packaged snapshots, not primary evidence.
- `Elevator_AI_review_files.zip` — archive copy, not primary evidence.
- `_audit_text/` — generated extraction mirrors, not independent primary evidence.
- `reports/` and `reports/_phase2_review/` — generated engineering reports and page-render review artifacts, not independent primary evidence.
- `phase2_render.py` and `engineering/` — software and test fixtures, not primary engineering evidence.

---

## 3. Open Questions Needing a Human Decision

1. **Empty (0-byte) PDFs:** Should valid copies of `Presentation_and_Poster_Final.pdf`, `Research_Fundamentals_Extended.pdf`, and `Research_Paper_Production_Final.pdf` be recovered from team archives, or should they be formally recorded as missing/unavailable?
2. **Non-elevator / administrative files:** Confirm disposition of `Final Report ChestQuest - Fatma Said.pdf` (appears unrelated to the elevator study) and `IEEE-Citation-StyleGuide.pdf` (formatting guide) — exclude permanently from engineering evidence or archive separately?
3. **Deferred research papers & DOCX:** When should the 6 papers in `Math Model/Researches/`, `References/References.pdf`, and `Literature Review/researches we used.docx` be reviewed and explicitly registered as `external_research_paper` / `external_research_summary`?
4. **Scanned experimental PDF (`Braking_Bad_Experimental_Work_and_Results.pdf`):** Remains quarantined (`ocr_needed` / `pending`, `scope = unknown`). Requires human visual review of all 12 pages before confirming its true scope (`g180_t3_case_study` vs. `physical_prototype`) or transcribing any figures/tables as candidates.
5. **Catalog schema enhancements (future decision):** Decide whether a future catalog version should add an explicit `page_count` field on `SourceEntry` or a dedicated `quarantined` status, or whether the current `catalog_format_version = 1` representation (`OCR_NEEDED` + `PENDING` + audited `ProcessingReview.reason`) is sufficient.
