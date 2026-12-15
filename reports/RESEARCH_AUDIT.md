# Research Audit

## 1. Repository inventory

| Folder | Files | Audit finding |
|---|---:|---|
| `analysis/` | 1 PDF | Experimental work/results file; text extraction is nearly empty and needs visual/OCR verification. |
| `Essential Files/` | 5 PDFs | One unrelated `ChestQuest` report, one IEEE style guide, and three zero-byte PDFs. |
| `Full Report/` | 1 PDF | Main integrated technical report; 44 PDF pages; primary source for the current design. |
| `Literature Review/` | 1 PDF, 1 DOCX | Review plus list of eight papers/studies. |
| `Math Model/` | 1 PDF + 6 PDFs | Methodology/model plus supporting paper summaries/scans. |
| `Problem Definition/` | 1 PDF | Project motivation, scope, and objectives. |
| `References/` | 1 PDF | 43-entry bibliography used by the full report. |

All 18 files have unique SHA-256 hashes. No byte-identical duplicates were found. Several files
are content-overlapping versions or summaries rather than duplicates.

## 2. Important and potentially outdated files

### Most important

- `Full Report/final report.pdf`: current consolidated model, case study, results, proposed
  system, protection concept, and future AI direction.
- `Math Model/Braking_Bad_Methodology & Problem Formulation.pdf`: structured equations for
  elevator dynamics, SPMSM/VSI, bidirectional converter, battery, supercapacitor, EMS, and
  protection.
- `Problem Definition/Braking Bad_Problem Definition.pdf`: project objective and boundaries.
- `Literature Review/Braking_Bad_literature_review.pdf`: synthesis of external approaches.

### Needs classification before reuse

- `analysis/Braking_Bad_Experimental_Work_and_Results.pdf`: cannot be trusted as machine-readable
  evidence until its plots/tables are manually checked.
- `Essential Files/Final Report ChestQuest - Fatma Said.pdf`: appears unrelated to this elevator
  project and should not enter the engineering knowledge base.
- `Essential Files/Presentation_and_Poster_Final.pdf`,
  `Research_Fundamentals_Extended.pdf`, and `Research_Paper_Production_Final.pdf`: zero-byte
  placeholders, not usable documents.
- `Math Model/Researches/research 2/5/6/7 math model.pdf`: image/scanned or poorly extractable;
  their content must be verified from the original publications rather than inferred from blank
  extraction.

## 3. Research understanding

### Problem definition

Regenerative energy is generated when the elevator is overhauled by the load or decelerates.
Conventional systems dissipate it in braking resistors. The project aims to quantify recoverable
energy on an actual elevator, regulate it, store it, and evaluate useful energy after losses.
[Problem Definition/Braking Bad_Problem Definition.pdf, pp. 1-2]

### Literature review

The review covers active rectifiers, bidirectional buck-boost converters, batteries,
supercapacitors, hybrid storage, traffic/dispatch optimization, and emergency rescue. Reported
external values are context-specific and must not be copied into the project model without source
and boundary checks. The review itself flags an apparent duplicate summary for Dalala et al.
[Literature Review/Braking_Bad_literature_review.pdf, pp. 1-6]

### Mathematical/engineering approach

The consolidated model uses:

- a trapezoidal elevator speed profile;
- translational mass and counterweight imbalance;
- unified signed torque/power equations;
- direction-dependent motor/drive efficiency;
- SPMSM d-q/VSI equations in the broader methodology;
- averaged CCM bidirectional synchronous buck-boost converter;
- battery ESC/2-RC and supercapacitor equivalent-circuit models;
- low-pass frequency splitting between battery and supercapacitor;
- protection supervisor and resistor fallback.
[Full Report/final report.pdf, pp. 11-21, 26-36]

### Results

The main numerical results are analytical/simulation results for an assumed 10 m duty cycle and
traffic mix. The report itself states that real-elevator verification remains future work.
[Full Report/final report.pdf, pp. 21-25, 38-40]

## 4. Conflicts and interpretation

- Building/elevator energy shares vary across documents (for example 2-10%, 3-15%, and
  17-25% for high-rise contexts). These are literature ranges, not project measurements.
- Counterweight balance is 45% in the case study, while an earlier generalized methodology
  discusses 50% rated-load balance. These should remain separate parameterizations.
- The literature contains different drive types, DC-link voltages, storage sizes, and traffic
  assumptions. They are not interchangeable.
- The source report alternates between a general SPMSM/VSI model and a specific Alberto Sassi/
  Altivar case study. Software must expose model scope explicitly.
- Some literature values are reproduced as secondary summaries. The original paper and
  experimental boundary must be recorded before using them for validation.

## 5. What is not established

There is no verified real-drive wiring diagram, exact Altivar 71 model/rating, measured DC-link
voltage window, braking-resistor rating, trip log, synchronized voltage/current measurements,
validated converter/storage efficiencies, thermal data, or costed bill of materials in the
machine-readable repository.
