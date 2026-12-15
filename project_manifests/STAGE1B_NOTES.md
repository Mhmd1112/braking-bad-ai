# Stage 1B Source Registration Notes

**Manifest:** `project_manifests/source_catalog_stage1b.json` (built by loading `project_manifests/source_catalog_stage1.json` and adding the 7 Stage 1B sources; total **12 sources**, **1 relationship**)  
**Registration script:** `engineering/tools/register_stage1b_sources.py`  
**Catalog format:** `elevator_ai_source_catalog` (`catalog_format_version = 1`)  
**Scope notice:** Stage 1B registered **metadata and SHA-256 content hashes only**. No text was extracted, no OCR was run, and **nothing was promoted to measured or approved evidence**.

---

## 1. Newly Registered Stage 1B Sources (7 Sources)

| `source_id` | Relative Path | Size (bytes) | PDF Pages (structure only) | SHA-256 | `source_class` | `scope` | `extraction_status` | `review_status` |
| --- | --- | ---: | ---: | --- | --- | --- | --- | --- |
| `stage1b-research-3-summary` | `project_sources/Math Model/Researches/Elevator_Paper_Main_Points_Summary research 3.pdf` | 36,481 | 4 | `9794826d6debf04fe2bc767731e3d2ea7519da778fa646671c6681a48f7dad39` | `external_research_summary` | `named_external_research` | `not_attempted` | `pending` |
| `stage1b-research-1` | `project_sources/Math Model/Researches/research 1 math model.pdf` | 1,355,520 | 19 | `90aa1d0d082b1837d7191ab011a8deb4e47d1f643bfd84d44797825a95e5beeb` | `external_research_paper` | `named_external_research` | `not_attempted` | `pending` |
| `stage1b-research-2` | `project_sources/Math Model/Researches/research 2 math model.pdf` | 502,399 | 9 | `22d28bbb1621376eec214e60ac1a4899b217aa6c75ec19bc0e2c52eb0ed2cc5d` | `external_research_paper` | `named_external_research` | `not_attempted` | `pending` |
| `stage1b-research-5` | `project_sources/Math Model/Researches/research 5 math model.pdf` | 406,966 | 9 | `e94c58806673647065c41a02bb30281d0c2af83945a4aaa1531eb0a8666c3804` | `external_research_paper` | `named_external_research` | `not_attempted` | `pending` |
| `stage1b-research-6` | `project_sources/Math Model/Researches/research 6 math model.pdf` | 1,076,990 | 12 | `a7a5c30b6c4ece784f20908cc6cfc779d086f6d86951aee99a7ce5932e59201b` | `external_research_paper` | `named_external_research` | `not_attempted` | `pending` |
| `stage1b-research-7` | `project_sources/Math Model/Researches/research 7 math model.pdf` | 1,819,990 | 14 | `38c6ad15a89328eb1f817385285b047c0afa1b8bc20bbe59bcc3848a5b766084` | `external_research_paper` | `named_external_research` | `not_attempted` | `pending` |
| `stage1b-references` | `project_sources/References/References.pdf` | 205,529 | 3 | `9fd4b4a1ae47dd9cbcfcaf60a11911adc2ed123bf350a19d267036b1fefd44d0` | `external_research_summary` | `named_external_research` | `not_attempted` | `pending` |

All 5 Stage 1 sources (`stage1-final-report`, `stage1-methodology`, `stage1-problem-definition`, `stage1-literature-review`, `stage1-experimental-results`) and the `conflicts_with` relationship between `stage1-final-report` and `stage1-methodology` are preserved unchanged inside `source_catalog_stage1b.json`.

### Conservative Enum Notes
- `SourceClass` has no `bibliography` or `reference_list` member; `project_sources/References/References.pdf` was mapped conservatively to `SourceClass.EXTERNAL_RESEARCH_SUMMARY` and `DesignScope.NAMED_EXTERNAL_RESEARCH`.
- `SourceEntry` has no dedicated `page_count` field in `catalog_format_version = 1`; structure-only page counts read via `pypdf` were recorded in each source's `ProcessingReview.reason` and in this notes file.

---

## 2. Still Excluded Files (`needs human classification / invalid`)

| File | Size (bytes) | Reason for Exclusion |
| --- | ---: | --- |
| `project_sources/Essential Files/Presentation_and_Poster_Final.pdf` | 0 | **Invalid (0 bytes)** — empty file. |
| `project_sources/Essential Files/Research_Fundamentals_Extended.pdf` | 0 | **Invalid (0 bytes)** — empty file. |
| `project_sources/Essential Files/Research_Paper_Production_Final.pdf` | 0 | **Invalid (0 bytes)** — empty file. |
| `project_sources/Essential Files/Final Report ChestQuest - Fatma Said.pdf` | 1,553,752 | **Needs human classification** — appears unrelated to the elevator study. |
| `project_sources/Essential Files/IEEE-Citation-StyleGuide.pdf` | 132,860 | **Needs human classification** — citation formatting guide, not elevator engineering evidence. |
| `project_sources/Literature Review/researches we used.docx` | 14,606 | **Needs human classification / deferred** — DOCX format (no DOCX reader installed). |

---

## 3. Open Questions Needing a Human Decision

1. **Empty (0-byte) PDFs (`DL-09`):** Recover valid copies or formally record as unavailable?
2. **Unrelated / administrative files (`DL-10`):** Permanently exclude `ChestQuest` and `IEEE-Citation-StyleGuide.pdf` from the engineering evidence set?
3. **DOCX file (`DL-11`):** Should `researches we used.docx` be inspected/registered later, or is it superseded by `Braking_Bad_literature_review.pdf` and `References.pdf`?
4. **Missing "research 4" numbering:** `Math Model/Researches/` contains files numbered `1, 2, 3, 5, 6, 7` (no `research 4`); confirm whether a fourth paper was intentionally omitted or merged.
5. **External literature metadata enrichment:** Confirm bibliographic titles, authors, publication dates, and whether any of the 6 papers should later be linked to `stage1-literature-review` via `derived_from` relationships.
