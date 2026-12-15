# Stage 2A Locator Survey — `project_sources/Full Report/final report.pdf`

- **Source ID:** `stage1-final-report`
- **Relative path:** `project_sources/Full Report/final report.pdf`
- **SHA-256 (verified):** `262e97cf805a6294a0dc2433808ba55c758a5787c11c21ebef33c1bfae9b223f`
- **Total PDF pages:** 44 (PDF page 1 is an unnumbered cover image; PDF pages 2–44 carry printed page numbers 1–43).
- **Inspection method:**
  - **PDF page 1:** Visual inspection of the embedded cover image extracted to an external scratch folder (`page01_X0.jpg`).
  - **PDF pages 2–44:** Native text-layer inspection via `pypdf` (`fitz`, `pypdfium2`, `pdf2image`, and `pdftoppm` are not installed in this environment, so full-page raster renders were not generated; embedded figure images on figure-bearing pages are flagged below).
- **Scope notice:** Locators and content types only. No engineering numeric values are transcribed into this document, and nothing is promoted to measured or approved evidence.

---

## 1. Targeted Locator Table (Items a–e)

| Item | Target Description | PDF Page Index | Printed Page | Section / Locator | Format | Legibility |
| --- | --- | --- | --- | --- | --- | --- |
| **(a)** | Input parameters table (case-study input register) | 22–23 | 21–22 | Section 5.1.1, Table 2 | table | clear (native text layer) |
| **(b)** | Assumptions list — trip profile, efficiencies, traffic mix | 23 | 22 | Section 5.1.1, Table 2 | table | clear (native text layer) |
| **(b)** | Assumptions list — storage-path efficiencies | 24 | 23 | Section 5.2.1, Table 4 | table | clear (native text layer) |
| **(b)** | Assumptions list — scope, traffic mix, model simplifications, hardware caveats | 26 | 25 | Section 5.2.2 ("How to read these results") | prose | clear (native text layer) |
| **(b)** | Assumptions list — storage & HESS simulation parameters | 27 | 26 | Section 5.3.4, Table 6 | table | clear (native text layer) |
| **(c)** | Energy results summary table (mean trip & annual summary) | 22 | 21 | Section 5, Table 1 | table | clear (native text layer) |
| **(c)** | Trip speed & DC-link power profile figure | 23 | 22 | Section 5.1.2, Fig. 1 | figure | partly legible (caption clear in text layer; embedded plot image not full-page rendered) |
| **(c)** | Per-load/direction DC-link energy figure & table | 24 | 23 | Section 5.1.2, Fig. 2 & Table 3 | figure & table | table clear; Fig. 2 partly legible (embedded plot image not full-page rendered) |
| **(c)** | Annual DC-link energy balance table & sensitivity figure | 25 | 24 | Section 5.2.2, Table 5 & Fig. 3 | table & figure | table clear; Fig. 3 partly legible (embedded plot image not full-page rendered) |
| **(c)** | Existing vs. proposed system comparison table | 38 | 37 | Section 6.3, Table 9 | table | clear (native text layer) |
| **(d)** | Battery & supercapacitor architecture, interface, and limits | 26 | 25 | Section 5.3.1 | prose | clear (native text layer) |
| **(d)** | Battery & supercapacitor parameter register | 27 | 26 | Section 5.3.4, Table 6 | table | clear (native text layer) |
| **(d)** | Proposed hybrid storage add-on implementation & block diagram | 37 | 36 | Section 6.1–6.2, Fig. 11 | prose & figure | prose/caption clear; Fig. 11 partly legible (embedded diagram not full-page rendered) |
| **(e)** | Electrical boundary statement for saving result | 25 | 24 | Section 5.2.2, Table 5 & prose | prose & table | clear (native text layer) |
| **(e)** | Electrical boundary & scope qualification ("How to read these results — Scope") | 26 | 25 | Section 5.2.2 ("Scope" bullet) | prose | clear (native text layer) |
| **(e)** | Electrical boundary limitation restatement | 38 | 37 | Section 6.3 ("Limits") | prose | clear (native text layer) |
| **(e)** | Separate DC-link vs. storage-port energy integration definitions | 41 | 40 | Section 8.3 | prose & equations | clear (native text layer) |

---

## 2. Boundary Statement (Item e — Single Allowed Quote)

- **PDF page index:** 26 (printed page 25, Section 5.2.2, "How to read these results — Scope")
- **Quote (14 words):**
  > "The percentage refers to the energy the traction drive needs to move the car."

---

## 3. Complete 44-Page Locator Map (Types Only)

| PDF Page | Printed Page | Section / Heading | Inspection Method | Content Types |
| --- | --- | --- | --- | --- |
| 1 | none | Cover Page | visual image (extracted to scratch) | cover page graphic, title, authors, supervisor |
| 2 | 1 | Table of Contents (part 1) | native text (`pypdf`) | table of contents |
| 3 | 2 | Table of Contents (part 2) | native text (`pypdf`) | table of contents |
| 4 | 3 | Table of Contents (part 3) | native text (`pypdf`) | table of contents |
| 5 | 4 | List of Symbols | native text (`pypdf`) | symbol/nomenclature table |
| 6 | 5 | 1. Abstract; 2. Problem Definition (2.1) | native text (`pypdf`) | abstract, keywords, background prose |
| 7 | 6 | 2.1 (cont.); 2.2; 2.3 Research Problem | native text (`pypdf`) | background prose, classification bullets, problem statement |
| 8 | 7 | 2.3 (cont.); 2.4 Objectives; 3. Literature Review | native text (`pypdf`) | objectives prose, literature review prose |
| 9 | 8 | 3. Literature Review (cont.) | native text (`pypdf`) | literature review prose (paper summaries) |
| 10 | 9 | 3. Literature Review (cont.) | native text (`pypdf`) | literature review prose (paper summaries, duplicate note) |
| 11 | 10 | 3. Literature Review (cont.); 3.1 Summary Comparison | native text (`pypdf`) | literature prose, literature comparison table |
| 12 | 11 | 4. Methods & Mathematical Modeling (4.1, 4.1.1–4.1.3) | native text (`pypdf`) | kinematic equations, static force equations, modeling prose |
| 13 | 12 | 4.1.3–4.1.5; 4.2 Heading | native text (`pypdf`) | sign conventions, torque/efficiency/power equations |
| 14 | 13 | 4.2.1 Motor Mathematical Model | native text (`pypdf`) | motor d-q equations, FOC prose, mechanical coupling equations |
| 15 | 14 | 4.2.1 (cont.); 4.2.2 Inverter Mathematical Model | native text (`pypdf`) | motor dynamics equations, inverter/SVPWM/Clarke-Park equations |
| 16 | 15 | 4.2.3 DC-DC Converter; 4.2.4 Efficiency; 4.3, 4.3.1 | native text (`pypdf`) | converter equations, efficiency definitions, regeneration condition equations |
| 17 | 16 | 4.3.1 (cont.); 4.3.2–4.3.4 | native text (`pypdf`) | regenerative power/energy equations, stopping threshold equations |
| 18 | 17 | 4.3.4 (cont.) | native text (`pypdf`) | stopping power/energy equations, stator power balance, cutoff equations |
| 19 | 18 | 4.3.4 (cont.); 4.3.5–4.3.6; 4.4 Battery ESC Model | native text (`pypdf`) | trip total equation, drive limit/loss equations, braking dynamics, ESC intro prose |
| 20 | 19 | 4.4.1 Building Blocks of the ESC Model | native text (`pypdf`) | SOC/Coulombic/OCV/RC-branch battery equations |
| 21 | 20 | 4.4.2–4.4.3; 4.5, 4.5.1 Supercapacitor Model | native text (`pypdf`) | hysteresis & state-space battery equations, series-RC supercapacitor equations |
| 22 | 21 | 4.5.1–4.5.2; 5. Analytical & Experimental Work; 5.1, 5.1.1 | native text (`pypdf`) | bank scaling equations, key results table (Table 1), case-study input parameter table (Table 2, start) |
| 23 | 22 | 5.1.1 (cont.); 5.1.2 Single Trip Regeneration | native text (`pypdf`) | case-study input parameter/assumptions table (Table 2, cont.), model equations, trip profile figure (Fig. 1) |
| 24 | 23 | 5.1.2 (cont.); 5.2, 5.2.1 Energy Stored in Battery | native text (`pypdf`) | DC-link energy figure (Fig. 2), per-trip energy results table (Table 3), prose, assumed storage-path efficiency table (Table 4) |
| 25 | 24 | 5.2.1 (cont.); 5.2.2 Grid-Electricity Saving | native text (`pypdf`) | storage/saving equations, annual DC-link energy balance table (Table 5), sensitivity figure (Fig. 3) |
| 26 | 25 | 5.2.2 (cont. "How to read these results"); 5.3, 5.3.1–5.3.2 | native text (`pypdf`) | boundary/assumptions caveat bullets, HESS architecture & sign-convention equations, battery model equations |
| 27 | 26 | 5.3.2 (cont.); 5.3.3 Supercapacitor; 5.3.4 Frequency-Split EMS | native text (`pypdf`) | three-branch supercapacitor equations, EMS filter equations, assumed storage/HESS parameter table (Table 6) |
| 28 | 27 | 5.4 Simulation Results; 5.4.1 Li-ion Cell Validation | native text (`pypdf`) | battery validation prose, RMSE comparison figure (Fig. 4a) |
| 29 | 28 | 5.4.1 (cont.) | native text (`pypdf`) | RMSE figure (Fig. 4b), repetitive duty-cycle prose, current/voltage figures (Fig. 5a–b) |
| 30 | 29 | 5.4.1 (cont.) | native text (`pypdf`) | battery simulation figures (Fig. 5c–g) with captions |
| 31 | 30 | 5.4.1 (cont.) | native text (`pypdf`) | thermal charge-acceptance prose, contour & limit figures (Fig. 6a–b) |
| 32 | 31 | 5.4.2 Supercapacitor Model Benchmark | native text (`pypdf`) | supercapacitor benchmark prose, transient/thermal figure (Fig. 7) |
| 33 | 32 | 5.4.3 Coupled HESS vs. Battery-Only System | native text (`pypdf`) | scenario comparison prose, system-level comparison table (Table 7), power allocation figure (Fig. 8a) |
| 34 | 33 | 5.4.3 (cont.) | native text (`pypdf`) | HESS simulation figures (Fig. 8b–d) with captions |
| 35 | 34 | 5.4.3 (cont.); 5.5 Protection System Design | native text (`pypdf`) | case-study relation prose, protection architecture figure (Fig. 9), protection functions table (Table 8), enable-logic equation |
| 36 | 35 | 5.5 (cont.) | native text (`pypdf`) | protection decision-flow figure (Fig. 10), verification plan prose, standards & safety boundary prose |
| 37 | 36 | 6. Proposed System (6.1–6.2) | native text (`pypdf`) | implementation steps prose, system block diagram figure (Fig. 11), power-flow bullets |
| 38 | 37 | 6.2 (cont.); 6.3 Comparison; 6.4 Fit with Building Goals | native text (`pypdf`) | power-flow bullets, existing-vs-proposed comparison table (Table 9), limits prose, literature comparison prose |
| 39 | 38 | 7. Conclusion | native text (`pypdf`) | conclusion summary prose |
| 40 | 39 | 8. Future Work (8.1–8.3) | native text (`pypdf`) | future work bullets, AI supervisory pipeline figure (Fig. 12), feature-vector equation |
| 41 | 40 | 8.3 (cont.) | native text (`pypdf`) | energy-boundary integration equations, dataset/training/validation/fallback prose |
| 42 | 41 | 9. References (part 1) | native text (`pypdf`) | bibliography / references list |
| 43 | 42 | 9. References (part 2) | native text (`pypdf`) | bibliography / references list |
| 44 | 43 | 9. References (part 3) | native text (`pypdf`) | bibliography / references list |

---

## 4. Legibility & Inspection Notes

- All text, tables, headings, equation labels, and figure captions across PDF pages 2–44 were **clear** in the native PDF text layer.
- PDF page 1 has no text layer (`0` characters) and was verified visually from its embedded JPEG cover image; it is **clear**.
- Embedded plots and diagrams (Figs. 1–12 across PDF pages 23–25, 28–37, 40) were **not** full-page raster-rendered because no PDF-to-image renderer (`fitz`, `pypdfium2`, `pdf2image`, `pdftoppm`) is installed in this environment; they are therefore marked **partly legible** (captions and surrounding tables/prose are clear, while plotted axes/curves require visual rendering if ever needed).
