# Stage 3B — Manufacturer Catalogue Survey (`Catalogue_gearless_2024_01.pdf`)

- **Source file (copied read-only):** `project_sources/Manufacturer Data/Catalogue_gearless_2024_01.pdf`
- **SHA-256:** `a2bd719461cfc1cfaa2a7d560c1ea8def158b62d3690cb4d98fd96b2b2b6b74a`
- **PDF pages:** `84` (PDF pp. 1–2 unnumbered cover & legal notice; PDF pp. 3–83 printed pages `3`–`83`; PDF p84 unnumbered back cover)
- **Printed revision / code:** `REV. 1 - 01/2024` (PDF p1) / `INSE000602` (PDF p84)
- **Inspection method per page:** All 84 pages had a usable native `pypdf` text layer (zero image-only pages). PDF pages **1, 11, and 14** were additionally rendered to PNG (`pymupdf`) in an external scratch folder and visually verified.
- **Review & promotion status:** All extracted values remain `review_status = "unreviewed"` and `evidence_class_proposed = "literature-reported (manufacturer catalogue, unverified)"`. **Nothing has been promoted to `Datasheet Verified` or `Measured`.**

---

## (a) Revision/Date, Model Names Found, and `G-180 T3` Presence

- **Revision / Date printed:** `REV. 1 - 01/2024` on PDF p1 (`CATALOGO GEARLESS / GEARLESS CATALOGUE`); code `INSE000602` on PDF p84.
- **Model families printed (Index, PDF p3 / printed p3):**
  - `G-180 BS` (`G-180 B2, B3, B4`, printed p6)
  - `G-180 T` (`G-180 T2`, **`G-180 T3`**, `G-180 T4`, `G-180 T5`, printed p11)
  - `G-180 M` (`G-180 M2, M3, M4`, printed p12)
  - `G-200` (`G-200 T1, TS, TC`, printed p17)
  - `G-300 T0 · TS · TC` (printed p25) and `G-300 T1 · T2` (printed p26)
  - `G-400` (`G-400 T1, T2, T3`, printed p44)
  - `G-500` (`G-500 T1, T2`, printed p62)
  - Frames & accessories: `TELMO` (p75), `TELAI / FRAMES` (p78), `SCHEDE ELETTRONICHE / ELECTRONIC BOARDS` & `TABELLA ACCESSORI / ACCESSORIES TABLE` (p83).
- **Is `G-180 T3` present?** **YES.**
  - **PDF p11 (printed p11):** `G-180 T Dati generali / General data` — column `G-180 T3` and Dimensions row `G-180 T3`.
  - **PDF p14 (printed p14):** `G-180 T3 · M3` — full operating-point selection table and notes.

---

## (b) Extracted `G-180 T3` Values (`review_status = "unreviewed"`)

| Candidate ID | Label | Value (Raw) | Numeric | Unit | PDF p | Printed p | Rated-Condition Wording |
|---|---|---|---:|---|---:|---:|---|
| `cat2024-g180t3-power-630-0p8` | Power Output (operating point 630 kg, 2:1, 0.8 m/s) | `3,5` | 3.5 | kW | 14 | 14 | G-180 T3 · M3 table row: Roping 2, Max Ropes Weight 30 kg, Duty Load 630 kg, Cabin Speed 0,8 m/s, Sheave Diameter 120 mm, Poles 20, Speed 254,6 rpm, Frequency 42,44 Hz, Shaft Efficiency 0,85, Torque 130 Nm |
| `cat2024-g180t3-torque-630-0p8` | Torque (operating point 630 kg, 2:1, 0.8 m/s) | `130` | 130 | Nm | 14 | 14 | G-180 T3 · M3 table row: Roping 2, Duty Load 630 kg, Cabin Speed 0,8 m/s, Sheave Diameter 120 mm, Shaft Efficiency 0,85 |
| `cat2024-g180t3-rated-torque-p11` | Rated torque (Coppia / Rated torque) | `140` | 140 | Nm | 11 | 11 | G-180 T General data table (G-180 T3 column, With cooling fans) |
| `cat2024-g180t3-cmax-p14` | Maximum torque (table footer) | `max 140` | 140 | Nm | 14 | 14 | G-180 T3 · M3 Torque [Nm] column footer |
| `cat2024-g180t3-poles` | Poles | `20` | 20 | poles | 11 | 11 | G-180 T General data table ('Poli / Poles: 20') and G-180 T3 · M3 table ('Poles: 20' on PDF p14) |
| `cat2024-g180t3-duty-load-630` | Duty Load (operating point 630 kg, 2:1, 0.8 m/s) | `630` | 630 | kg | 14 | 14 | G-180 T3 · M3 table row: Roping 2, Cabin Speed 0,8 m/s, Sheave Diameter 120 mm |
| `cat2024-g180t3-roping-630` | Roping (operating point 630 kg, 0.8 m/s) | `2` | 2 | ratio (2:1) | 14 | 14 | G-180 T3 · M3 table row: Duty Load 630 kg, Cabin Speed 0,8 m/s |
| `cat2024-g180t3-cabin-speed-630-0p8` | Cabin Speed (operating point 630 kg, 2:1, 0.8 m/s) | `0,8` | 0.8 | m/s | 14 | 14 | G-180 T3 · M3 table row: Roping 2, Duty Load 630 kg, Sheave Diameter 120 mm |
| `cat2024-g180t3-sheave-diameter-630-0p8` | Sheave Diameter (operating point 630 kg, 2:1, 0.8 m/s) | `120` | 120 | mm | 14 | 14 | G-180 T3 · M3 table row: Roping 2, Duty Load 630 kg, Cabin Speed 0,8 m/s |
| `cat2024-g180t3-sheave-rpm-630-0p8` | Speed (operating point 630 kg, 2:1, 0.8 m/s) | `254,6` | 254.6 | rpm | 14 | 14 | G-180 T3 · M3 table row: Roping 2, Duty Load 630 kg, Cabin Speed 0,8 m/s, Sheave Diameter 120 mm |
| `cat2024-g180t3-frequency-630-0p8` | Frequency (operating point 630 kg, 2:1, 0.8 m/s) | `42,44` | 42.44 | Hz | 14 | 14 | G-180 T3 · M3 table row: 20 Poles, Speed 254,6 rpm |
| `cat2024-g180t3-shaft-efficiency` | Shaft Efficiency (operating point 630 kg, 2:1, 0.8 m/s) | `0,85` | 0.85 | dimensionless | 14 | 14 | G-180 T3 · M3 table row; Note 3: 'Shaft efficiency includes divertor pulleys efficiency by considering: 3 divertors for roping 2:1. Values are supposed.' |
| `cat2024-g180t3-brake-data` | Brake type & standard supply | `DG01 - Standard 205 V DC - Other voltages on request` |  | V DC (brake coil) | 14 | 14 | G-180 T3 · M3 Notes (and 'Freno / Brake: DG01' on PDF p11); DGXY certified brake against Overspeed in upward direction and as UCM (EN 81-20:2020, EN 81-50:2020) with reference to Lift Directive 2014/33/EU |
| `cat2024-g180t3-weight` | Weight (Peso / Weight) | `104` | 104 | kg | 11 | 11 | G-180 T General data table (G-180 T3 column) |
| `cat2024-g180t3-static-load` | Static load (Carico statico / Static load) | `2350` | 2350 | kg | 11 | 11 | G-180 T General data table (G-180 T2 / G-180 T3 shared column) |
| `cat2024-g180t3-max-ropes-weight` | Max Ropes Weight (operating point 630 kg, 2:1, 0.8 m/s) | `30` | 30 | kg | 14 | 14 | G-180 T3 · M3 table row: Roping 2, Duty Load 630 kg |
| `cat2024-g180t3-encoder` | Encoder type | `Absolute encoder with EnDat Interface or Incremental sin/cos, both with 2048 ppr` | 2048 | ppr | 14 | 14 | G-180 T3 · M3 Notes: Encoder Type |
| `cat2024-g180t3-duty-cycle` | Duty cycle / starts per hour | `Max 90 sts/h - 20% ED without fans. Max 180 sts/h - 40% ED with fans activated by thermocontacts inside motor.` |  | sts/h, % ED | 14 | 14 | G-180 T3 · M3 Notes: Duty-cicle |
| `cat2024-g180t3-motor-voltage-not-found` | Rated motor electrical voltage | `NOT FOUND` |  | V | 14 | 14 | Checked PDF pp. 11 and 14 (printed pp. 11 and 14) for G-180 T3 |
| `cat2024-g180t3-motor-current-not-found` | Rated motor electrical current | `NOT FOUND` |  | A | 14 | 14 | Checked PDF pp. 11 and 14 (printed pp. 11 and 14) for G-180 T3 |
| `cat2024-g180t3-motor-efficiency-not-found` | Motor electrical efficiency | `NOT FOUND` |  | dimensionless | 14 | 14 | Checked PDF pp. 11 and 14 (printed pp. 11 and 14) for G-180 T3 |
| `cat2024-g180t3-inertia-not-found` | Rotor / sheave moment of inertia | `NOT FOUND` |  | kg·m^2 | 14 | 14 | Checked PDF pp. 11 and 14 (printed pp. 11 and 14) for G-180 T3 |

- **Ambiguous cells:** None on PDF pp. 1, 11, 14 after visual PNG verification.
- **Shaft efficiency note:** Still explicitly marked **`Values are supposed.`** (assumed, not measured) under `Note 3` on PDF p14 (printed p14).

---

## (c) Comparison: `REV 2023/01` (Stage 3A) vs. `REV. 1 - 01/2024` (Stage 3B)

| Item | `2023_01` Value (Stage 3A) | `2024_01` Value (Stage 3B) | Status | Pages (`2023_01` → `2024_01`) |
|---|---|---|---|---|
| Printed revision | `REV 2023/01` (`86` PDF pp.) | `REV. 1 - 01/2024` (`84` PDF pp.) | **DIFFERENT** | PDF p1 → PDF p1 |
| Operating-point Power Output (`630 kg, 2:1, 0.8 m/s, 120 mm`) | `3,5 kW` | `3,5 kW` | **SAME** | PDF p12 (pr. 11) → PDF p14 (pr. 14) |
| Operating-point Torque (`630 kg, 2:1, 0.8 m/s, 120 mm`) | `130 Nm` | `130 Nm` | **SAME** | PDF p12 (pr. 11) → PDF p14 (pr. 14) |
| Rated / Max Torque (`C_Max`) | `140 Nm` | `140 Nm` (`max 140`) | **SAME** | PDF p7, p12 → PDF p11, p14 |
| Poles | `20` | `20` | **SAME** | PDF p7, p12 → PDF p11, p14 |
| Duty Load (matching row) | `630 kg` | `630 kg` | **SAME** | PDF p7, p12 → PDF p11, p14 |
| Roping | `2` / `2/1` | `2` / `2/1` | **SAME** | PDF p7, p12 → PDF p11, p14 |
| Cabin Speed (matching row) | `0,8 m/s` | `0,8 m/s` | **SAME** | PDF p12 (pr. 11) → PDF p14 (pr. 14) |
| Sheave Diameter (matching row) | `120 mm` (width `75 mm`) | `120 mm` (width `75 mm`) | **SAME** | PDF p7, p12 → PDF p11, p14 |
| Sheave / Motor Speed (matching row) | `254,6 rpm` (`42,44 Hz`) | `254,6 rpm` (`42,44 Hz`) | **SAME** | PDF p12 (pr. 11) → PDF p14 (pr. 14) |
| Shaft Efficiency | `0,85` (Note 4: `Values are supposed.`) | `0,85` (Note 3: `Values are supposed.`) | **SAME** (note # changed) | PDF p12 (pr. 11) → PDF p14 (pr. 14) |
| Brake Data | `DG01`, `205 V DC`, EN 81-20/50:2020 | `DG01`, `205 V DC`, EN 81-20/50:2020 | **SAME** | PDF p8, p12 → PDF p11, p14 |
| Weight / Static Load | `104 kg` / `2350 kg` | `104 kg` / `2350 kg` | **SAME** | PDF p7, p12 → PDF p11 |
| Motor voltage, current, electrical eff., inertia | `NOT FOUND` | `NOT FOUND` | **NOT FOUND** | Checked G-180 T3 pages in both |

---

## (d) Report Reference `[34]` Page Check (`rev. 1, Jan. 2024, pp. 11, 14`)

- **Printed page 11 (PDF p11):** `G-180 T2`, **`G-180 T3`**, `G-180 T4`, `G-180 T5` (*G-180 T General data & Dimensions*).
- **Printed page 14 (PDF p14):** **`G-180 T3`**, `G-180 M3` (*G-180 T3 · M3 operating-point selection table & notes*).
- **Finding:** `Catalogue_gearless_2024_01.pdf` (`REV. 1 - 01/2024`) matches the exact revision, date (`01/2024`), and page numbers (`pp. 11, 14`) cited in `final report.pdf` Reference `[34]`.

---

## (e) Comparison vs. Report Machine Point (`final report.pdf` Table 2) — Linked to `DL-04`

| Report Machine Point (`stage2b`) | Report Value | `2024_01` Catalogue (`G-180 T3`) | Status | Page |
|---|---|---|---|---|
| `t2-machine-power` | `3.5 kW` | `3,5 kW` (`Power Output`) | **MATCH** | PDF p14 (printed p14) |
| `t2-machine-torque` | `130 N·m` | `130 Nm` operating point (`max 140 Nm`) | **MATCH** | PDF p11, p14 (printed p11, p14) |
| `t2-machine-poles` | `20 poles` | `20` poles | **MATCH** | PDF p11, p14 (printed p11, p14) |

### Open Questions Linked to `DL-04` (Unresolved)
1. **Selection table vs. installed unit (`DL-04`):** Although `Catalogue_gearless_2024_01.pdf` matches ref `[34]` (`rev. 1, Jan. 2024, pp. 11, 14`) and all Table 2 machine inputs, it is a general manufacturer catalogue (and carries a non-binding notice on PDF p2), not a nameplate/order confirmation or measurement of an installed lift. Human sign-off is required before any status promotion.
2. **Table 2 `[1]` citation typo (`DL-04`):** `final report.pdf` Table 2 still prints `[1]` instead of `[34]` next to the machine point.
3. **Missing electrical & inertia parameters (`DL-04`):** Motor rated voltage, rated current, motor electrical efficiency, and rotor/sheave inertia remain `NOT FOUND` in `REV. 1 - 01/2024`.
4. **Shaft efficiency remains assumed (`DL-04`):** `0,85` is still explicitly marked `Values are supposed.` in Note 3 (PDF p14).
5. **Relationship between `2023_01` and `2024_01` (`DL-04`):** Both editions are now registered in `source_catalog_stage3b.json` with identical `G-180 T3` technical values; an owner/engineer should decide whether `2024_01` supersedes `2023_01` in `SourceCatalog`.

