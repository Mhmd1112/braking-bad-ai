# Stage 2F Visual Locator Survey — `project_sources/analysis/Braking_Bad_Experimental_Work_and_Results.pdf`

- **Source ID:** `stage1-experimental-results`
- **Relative path:** `project_sources/analysis/Braking_Bad_Experimental_Work_and_Results.pdf`
- **SHA-256 (verified):** `0c87981c841c06b6d19c8326f6685d26bab9e8483c46bd957427f3d5e57429ff`
- **Page count check:** Matches — PDF structure count (`12`) equals rendered PNG page count (`12`). PDF page 1 is an unnumbered cover graphic; PDF pages 2–12 carry printed page numbers `Page 1` through `Page 11`.
- **Inspection method:** All 12 pages rendered to PNG via `pymupdf` into an external scratch folder and visually inspected page by page.
- **Scope notice:** Locators and content types only. No numeric values, axis readings, or table cells are transcribed into this file, and nothing is promoted to measured or approved evidence.

---

## 1. Per-Page Visual Locator Table (Types Only)

| PDF Page | Printed Page | Content by Type Only | Legibility | Appears to Show Measured Data? | Instrument Names Visible | Test Conditions Stated? | Units Visible on Axes (Unit Names Only) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | none | cover page graphic, illustrative equations, conceptual icon diagram | clear | no | none | no | no (conceptual curve only) |
| 2 | 1 | title block, summary results table (Table 1), prose text, input parameter table (Table 2) | clear | no (analytical case-study model) | none | yes (analytical case-study conditions) | no (no plots) |
| 3 | 2 | prose text, equations, two time-series plots (Fig. 1a–b) | clear | no (analytical model profiles) | none | yes (analytical trip profile) | yes (`m/s`, `s`, `kW`) |
| 4 | 3 | grouped bar chart (Fig. 2), energy results table (Table 3), prose text, assumed efficiency table (Table 4) | clear | no (analytical model results) | none | yes (synthetic load/direction cases) | yes (`Wh`) |
| 5 | 4 | prose text, equations, annual energy balance table (Table 5), sensitivity line plot (Fig. 3) | clear | no (analytical model & sensitivity) | none | yes (assumed annual trip rates) | yes (`%`) |
| 6 | 5 | prose text (caveats/scope bullets), equations (HESS architecture & battery model) | clear | no (explicitly states analytical estimates, not measurements) | none | no | no (no plots) |
| 7 | 6 | prose text, equations (supercapacitor & EMS), assumed simulation parameter table (Table 6) | clear | no (simulation model equations & parameters) | none | yes (simulation solver/model assumptions) | no (no plots) |
| 8 | 7 | prose text, two grouped bar charts (Fig. 4a–b), multi-panel time-series plots (Fig. 5a–b), contour plot & line plot (Fig. 6a–b) | partly legible (main text and Fig. 4/6 clear; small sub-panel tick labels in Fig. 5 are fine-print) | unclear / cell benchmark only (Fig. 4 compares battery models on reference cell P14; Fig. 5–6 are cell simulations; no elevator measurements) | none | yes (simulation/cell temperature & pulse conditions) | yes (`mV`, `°C`, `A`, `V`, `%`, `kW`, `s`, `C`) |
| 9 | 8 | three time-series plots (Fig. 7a–b), system comparison table (Table 7), three time-series plots (Fig. 8a–b), prose text | partly legible (Table 7 and text clear; fine-print legend/axes in Fig. 7–8) | no (standalone SC & coupled HESS simulations) | none | yes (synthetic simulation scenarios) | yes (`V`, `s`, `W`, `kJ`, `A`, `kW`) |
| 10 | 9 | prose text, conceptual block diagram (Fig. 9), conceptual protection table (Table 8), enable-logic equation | clear | no (conceptual protection design) | none | no | no (no plots) |
| 11 | 10 | conceptual flowchart (Fig. 10), prose text, conceptual AI pipeline block diagram (Fig. 11), energy-accounting equations | clear | no (conceptual verification & AI pipeline) | none | no | no (no plots) |
| 12 | 11 | prose text (dataset/training/validation/fallback bullets), metric/decision equations, references list | clear | no (methodology & bibliography) | none | no | no (no plots) |

---

## 2. Assessment for Later Transcription & Missing Measurement Evidence

### Key Finding
Visual inspection confirms that this scanned/rasterized PDF contains **no physical elevator test logs, no equipment or nameplate photographs, no circuit diagrams, and no instrument readings**. It is a rasterized standalone edition of the same analytical/simulation work incorporated into Section 5 and Sections 8.2–8.3 of `Full Report/final report.pdf` (with its own standalone bibliography on PDF page 12 / printed page 11).

### Pages Potentially Worth Later Human-Reviewed Transcription (as Simulation / Model Candidates Only)
- **PDF page 8 (printed page 7) — Figs. 4–6 & Section 5.1 prose:** Cell-level Li-ion RMSE benchmark and electro-thermal charge-acceptance curves (simulation/model benchmark only, not elevator measurements).
- **PDF page 9 (printed page 8) — Figs. 7–8 & Table 7:** Standalone supercapacitor benchmark and coupled HESS vs. battery-only simulation summary.
- **PDF page 12 (printed page 11) — References list:** Standalone bibliography `[1]`–`[11]` (useful to cross-check citation numbering differences against `final report.pdf`, e.g., `DL-04`).

### What Is Missing for Any Result in This Document to Count as Measurement Evidence
1. **Equipment & prototype identity:** No verified physical elevator, motor, drive, converter, or storage nameplate photos, serial numbers, or as-built wiring drawings.
2. **Instrument identity & calibration:** No measurement instrument names/models (voltage/current sensors, power analyzers, data loggers), sampling rates, or calibration certificates.
3. **Physical test conditions:** No documented real-elevator test protocol, weighed car/counterweight masses, ambient conditions, or actual trip schedules.
4. **Synchronized timestamps & raw logs:** No time-stamped raw measurement files (`CSV`/waveform logs) with timezone/offset metadata linking mechanical motion to DC-link, storage-port, braking-resistor, and AC-supply power.
5. **Measurement uncertainty & repeatability:** No sensor accuracy specifications, uncertainty budgets, or repeated physical trial statistics.
