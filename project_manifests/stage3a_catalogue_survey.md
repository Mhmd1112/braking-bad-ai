# Stage 3A — Manufacturer Catalogue Survey (`Catalogue Gearless rev 2023_01.pdf`)

- **Source file (copied read-only):** `project_sources/Manufacturer Data/Catalogue Gearless rev 2023_01.pdf`
- **SHA-256:** `e539209e4e5c2a97a40e0b7dc64735f7613f64de884b39ebb268bef412e286b9`
- **PDF pages:** `86` (PDF p1 cover unnumbered; PDF pp. 2–85 printed pages `1`–`84`; PDF p86 back cover unnumbered)
- **Printed revision / code:** `REV 2023/01` / `INSE0000602` (PDF p1); header `2023/01` on PDF pp. 2–85; filename `rev 2023_01`
- **Review & promotion status:** All extracted values remain `review_status = "unreviewed"` and `evidence_class_proposed = "literature-reported (manufacturer catalogue, unverified)"`. **Nothing has been promoted to `Datasheet Verified` or `Measured`.**
- **Inspection method:** Native `pypdf` text layer extracted for all 86 pages (219–3,564 chars/page; no scanned image-only pages). Pages containing `G-180 T3` (**PDF pp. 7, 8, 12**) were additionally rendered to PNG via `pymupdf` in an external scratch folder and visually verified for column alignment.

---

## (a) Page Map (All 86 PDF Pages)

| PDF Page | Printed Page | Content Type | Inspection Method |
|---:|---:|---|---|
| 1 | unnumbered | Front cover (title, REV 2023/01, code INSE0000602, legal notice) | pypdf text layer |
| 2 | 1 | Table of contents / Index (Indice • Index) | pypdf text layer |
| 3 | 2 | G-180 BS (B2/B3/B4) — family summary specifications table | pypdf text layer |
| 4 | 3 | G-180 BS (B2/B3/B4) — dimensional drawing & brake/cooling table | pypdf text layer |
| 5 | 4 | G-180 BS (B2/B3/B4) — operating-point selection table & technical notes | pypdf text layer |
| 6 | 5 | G-180 BS (B2/B3/B4) — operating-point selection table & technical notes | pypdf text layer |
| 7 | 6 | G-180 (T2/T3/T4/T5) — family summary specifications table | pypdf text layer + visual PNG check (pymupdf) |
| 8 | 7 | G-180 (T2/T3/T4/T5) — dimensional drawing & brake/cooling table | pypdf text layer + visual PNG check (pymupdf) |
| 9 | 8 | G-180 M (M2/M3/M4) — family summary specifications table | pypdf text layer |
| 10 | 9 | G-180 M (M2/M3/M4) — dimensional drawing & brake/cooling table | pypdf text layer |
| 11 | 10 | G-180 T2–T5 / M2–M4 — operating-point selection table & technical notes | pypdf text layer |
| 12 | 11 | G-180 T3 • M3 — operating-point selection table & technical notes | pypdf text layer + visual PNG check (pymupdf) |
| 13 | 12 | G-180 T2–T5 / M2–M4 — operating-point selection table & technical notes | pypdf text layer |
| 14 | 13 | G-180 T2–T5 / M2–M4 — operating-point selection table & technical notes | pypdf text layer |
| 15 | 14 | G-180 T2–T5 / M2–M4 — operating-point selection table & technical notes | pypdf text layer |
| 16 | 15 | G-180 T2–T5 / M2–M4 — operating-point selection table & technical notes | pypdf text layer |
| 17 | 16 | G-200 (T1/TS/TC) — family summary specifications table | pypdf text layer |
| 18 | 17 | G-200 (T1/TS/TC) — technical specification / table | pypdf text layer |
| 19 | 18 | G-200 (T1/TS/TC) — family summary specifications table | pypdf text layer |
| 20 | 19 | G-200 (T1/TS/TC) — technical specification / table | pypdf text layer |
| 21 | 20 | G-200 (T1/TS/TC) — dimensional drawing & brake/cooling table | pypdf text layer |
| 22 | 21 | G-200 (T1/TS/TC) — operating-point selection table & technical notes | pypdf text layer |
| 23 | 22 | G-200 (T1/TS/TC) — operating-point selection table & technical notes | pypdf text layer |
| 24 | 23 | G-200 (T1/TS/TC) — operating-point selection table & technical notes | pypdf text layer |
| 25 | 24 | G-200 (T1/TS/TC) — operating-point selection table & technical notes | pypdf text layer |
| 26 | 25 | G-200 (T1/TS/TC) — ropes combination table | pypdf text layer |
| 27 | 26 | G-300 (T0/TS/TC/T1/T2) — family summary specifications table | pypdf text layer |
| 28 | 27 | G-300 (T0/TS/TC/T1/T2) — family summary specifications table | pypdf text layer |
| 29 | 28 | G-300 (T0/TS/TC/T1/T2) — technical specification / table | pypdf text layer |
| 30 | 29 | G-300 (T0/TS/TC/T1/T2) — technical specification / table | pypdf text layer |
| 31 | 30 | G-300 (T0/TS/TC/T1/T2) — dimensional drawing & brake/cooling table | pypdf text layer |
| 32 | 31 | G-300 (T0/TS/TC/T1/T2) — dimensional drawing & brake/cooling table | pypdf text layer |
| 33 | 32 | G-300 (T0/TS/TC/T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 34 | 33 | G-300 (T0/TS/TC/T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 35 | 34 | G-300 (T0/TS/TC/T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 36 | 35 | G-300 (T0/TS/TC/T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 37 | 36 | G-300 (T0/TS/TC/T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 38 | 37 | G-300 (T0/TS/TC/T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 39 | 38 | G-300 (T0/TS/TC/T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 40 | 39 | G-300 (T0/TS/TC/T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 41 | 40 | G-300 (T0/TS/TC/T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 42 | 41 | G-300 (T0/TS/TC/T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 43 | 42 | G-300 (T0/TS/TC/T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 44 | 43 | G-300 (T0/TS/TC/T1/T2) — ropes combination table | pypdf text layer |
| 45 | 44 | G-400 (T1/T2/T3) — family summary specifications table | pypdf text layer |
| 46 | 45 | G-400 (T1/T2/T3) — family summary specifications table | pypdf text layer |
| 47 | 46 | G-400 (T1/T2/T3) — technical specification / table | pypdf text layer |
| 48 | 47 | G-400 (T1/T2/T3) — technical specification / table | pypdf text layer |
| 49 | 48 | G-400 (T1/T2/T3) — technical specification / table | pypdf text layer |
| 50 | 49 | G-400 (T1/T2/T3) — dimensional drawing & brake/cooling table | pypdf text layer |
| 51 | 50 | G-400 (T1/T2/T3) — dimensional drawing & brake/cooling table | pypdf text layer |
| 52 | 51 | G-400 (T1/T2/T3) — operating-point selection table & technical notes | pypdf text layer |
| 53 | 52 | G-400 (T1/T2/T3) — operating-point selection table & technical notes | pypdf text layer |
| 54 | 53 | G-400 (T1/T2/T3) — operating-point selection table & technical notes | pypdf text layer |
| 55 | 54 | G-400 (T1/T2/T3) — operating-point selection table & technical notes | pypdf text layer |
| 56 | 55 | G-400 (T1/T2/T3) — operating-point selection table & technical notes | pypdf text layer |
| 57 | 56 | G-400 (T1/T2/T3) — operating-point selection table & technical notes | pypdf text layer |
| 58 | 57 | G-400 (T1/T2/T3) — operating-point selection table & technical notes | pypdf text layer |
| 59 | 58 | G-400 (T1/T2/T3) — operating-point selection table & technical notes | pypdf text layer |
| 60 | 59 | G-400 (T1/T2/T3) — operating-point selection table & technical notes | pypdf text layer |
| 61 | 60 | G-400 (T1/T2/T3) — ropes combination table | pypdf text layer |
| 62 | 61 | G-400 (T1/T2/T3) — ropes combination table | pypdf text layer |
| 63 | 62 | G-500 (T1/T2) — family summary specifications table | pypdf text layer |
| 64 | 63 | G-500 (T1/T2) — family summary specifications table | pypdf text layer |
| 65 | 64 | G-500 (T1/T2) — technical specification / table | pypdf text layer |
| 66 | 65 | G-500 (T1/T2) — dimensional drawing & brake/cooling table | pypdf text layer |
| 67 | 66 | G-500 (T1/T2) — dimensional drawing & brake/cooling table | pypdf text layer |
| 68 | 67 | G-500 (T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 69 | 68 | G-500 (T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 70 | 69 | G-500 (T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 71 | 70 | G-500 (T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 72 | 71 | G-500 (T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 73 | 72 | G-500 (T1/T2) — operating-point selection table & technical notes | pypdf text layer |
| 74 | 73 | G-500 (T1/T2) — ropes combination table | pypdf text layer |
| 75 | 74 | G-500 (T1/T2) — ropes combination table | pypdf text layer |
| 76 | 75 | TelMo modernisation frame-set drawings/specs (G-180/G-200/G-300) | pypdf text layer |
| 77 | 76 | TelMo modernisation frame-set drawings/specs (G-180/G-200/G-300) | pypdf text layer |
| 78 | 77 | TelMo modernisation frame-set drawings/specs (G-180/G-200/G-300) | pypdf text layer |
| 79 | 78 | Gearless frames drawings/specs (Telai con gearless G-300/G-400/G-500) | pypdf text layer |
| 80 | 79 | Gearless frames drawings/specs (Telai con gearless G-300/G-400/G-500) | pypdf text layer |
| 81 | 80 | Gearless frames drawings/specs (Telai con gearless G-300/G-400/G-500) | pypdf text layer |
| 82 | 81 | Gearless frames drawings/specs (Telai con gearless G-300/G-400/G-500) | pypdf text layer |
| 83 | 82 | Gearless frames drawings/specs (Telai con gearless G-300/G-400/G-500) | pypdf text layer |
| 84 | 83 | Ecobrake product sheet | pypdf text layer |
| 85 | 84 | Accessories table (Accessori/Accessories across G-180 to G-500, includes generic INVERTER row) | pypdf text layer |
| 86 | unnumbered | Back cover (company address, legal notice) | pypdf text layer |

---

## (b) Models Printed, `G-180 / T3` Presence, and Revision/Date

### All model families & variants printed in the catalogue
From Index (PDF p2 / printed p1) and section headers:
- **G-180 BS:** `G-180 B2`, `G-180 B3`, `G-180 B4` (PDF pp. 3–6)
- **G-180:** `G-180 T2`, **`G-180 T3`**, `G-180 T4`, `G-180 T5` (PDF pp. 7–8, 11–16)
- **G-180 M:** `G-180 M2`, `G-180 M3`, `G-180 M4` (PDF pp. 9–16)
- **G-200:** `G-200 T1`, `G-200 TS`, `G-200 TC` (PDF pp. 17–26)
- **G-300:** `G-300 T0`, `G-300 TS`, `G-300 TC`, `G-300 T1`, `G-300 T2` (PDF pp. 27–44)
- **G-400:** `G-400 T1`, `G-400 T2`, `G-400 T3` (PDF pp. 45–62)
- **G-500:** `G-500 T1`, `G-500 T2` (PDF pp. 63–75)
- **Frames & accessories:** `TelMo` modernisation frames (PDF pp. 76–78), `Telai con gearless / Gearless frames` (PDF pp. 79–83), `Ecobrake` (PDF p84), `Accessori / Accessories` (PDF p85).

### Is `G-180 / T3` present?
- **YES.** Printed explicitly as `G-180 T3` on:
  - **PDF p7 (printed p6):** `TIPO / TYPE G-180 T2 G-180 T3 G-180 T4 G-180 T5`
  - **PDF p8 (printed p7):** `Dimensioni / Dimensions [mm] G-180 T2 G-180 T3 G-180 T4 G-180 T5`
  - **PDF p12 (printed p11):** `G-180 T3• M3` (operating-point selection table and notes)

### Revision / Date Printed
- **Front cover (PDF p1):** `Catalogo Gearless / Gearless Catalogue`, `REV 2023/01`, `INSE0000602`.
- **Running header (PDF pp. 2–85):** `2023/01 ALBERTO SASSI CATALOGO GEARLESS / ALBERTO SASSI GEARLESS CATALOGUE`.
- **Legal notice (PDF p1 & p86):** `* The data are not binding. The items featured in this catalogue may be changed without previous notice.`

---

## (c) Extracted Candidates — `G-180 T3` ONLY (`review_status = "unreviewed"`)

All values below are `evidence_class_proposed = "literature-reported (manufacturer catalogue, unverified)"` and `review_status = "unreviewed"`. No values were extracted for any other model.

| Candidate ID | Label | Value (Raw) | Numeric | Unit | PDF p | Printed p | Rated-Condition Wording |
|---|---|---|---:|---|---:|---:|---|
| `cat-g180t3-power-630-0p8` | Power Output (operating point 630 kg, 2:1, 0.8 m/s) | `3,5` | 3.5 | kW | 12 | 11 | G-180 T3 • M3 table row: Roping Factor 2, Max Ropes Weight 30 kg, Duty Load 630 kg, Cabin Speed 0,8 m/s, Sheave Diameter 120 mm, Poles 20, Speed 254,6 rpm, Frequency 42,44 Hz, Shaft Efficiency 0,85, Torque 130 Nm |
| `cat-g180t3-torque-630-0p8` | Torque (operating point 630 kg, 2:1, 0.8 m/s) | `130` | 130 | Nm | 12 | 11 | G-180 T3 • M3 table row: Roping Factor 2, Duty Load 630 kg, Cabin Speed 0,8 m/s, Sheave Diameter 120 mm, Shaft Efficiency 0,85 |
| `cat-g180t3-rated-torque-p7` | Rated torque (Coppia / Rated torque) | `140` | 140 | Nm | 7 | 6 | G-180 T3 summary table: Con ventole di raffreddamento / With cooling fans |
| `cat-g180t3-cmax-p12` | Maximum torque C_Max | `140` | 140 | Nm | 12 | 11 | G-180 T3 • M3 table header/notes: C_Max [Nm] |
| `cat-g180t3-cabin-speed-range` | Range of cabin speed | `0,15 ÷ 1,60` |  | m/s | 7 | 6 | G-180 T3 summary table: With cooling fans |
| `cat-g180t3-cabin-speed-630-0p8` | Cabin Speed (operating point 630 kg, 2:1, 0.8 m/s) | `0,8` | 0.8 | m/s | 12 | 11 | G-180 T3 • M3 table row: Roping Factor 2, Duty Load 630 kg, Sheave Diameter 120 mm |
| `cat-g180t3-motor-speed-630-0p8` | Speed (operating point 630 kg, 2:1, 0.8 m/s) | `254,6` | 254.6 | rpm | 12 | 11 | G-180 T3 • M3 table row: Roping Factor 2, Duty Load 630 kg, Cabin Speed 0,8 m/s, Sheave Diameter 120 mm |
| `cat-g180t3-frequency-630-0p8` | Frequency (operating point 630 kg, 2:1, 0.8 m/s) | `42,44` | 42.44 | Hz | 12 | 11 | G-180 T3 • M3 table row: 20 Poles, Speed 254,6 rpm |
| `cat-g180t3-poles` | Poles | `20` | 20 | poles | 7 | 6 | G-180 summary table ('20 Poles') and G-180 T3 • M3 table ('Poles = 20' on PDF p12 / printed p11) |
| `cat-g180t3-shaft-efficiency` | Shaft Efficiency (operating point 630 kg, 2:1, 0.8 m/s) | `0,85` | 0.85 | dimensionless | 12 | 11 | G-180 T3 • M3 table row (Roping Factor 2); Note 4: 'Shaft efficiency includes divertor pulleys efficiency by considering: 3 divertors for roping 2:1. Values are supposed.' |
| `cat-g180t3-mass` | Weight (Peso / Weight) | `104` | 104 | kg | 7 | 6 | G-180 T3 summary table; also Note 8 on PDF p12 (printed p11): 'G-180 T3: Weight 104 kg' |
| `cat-g180t3-sheave-diameter-range` | Range sheave Ø | `120 / 140 / 160` |  | mm | 7 | 6 | G-180 T3 summary table; also 'Ø 120 - 140 - 160' on PDF p8 (printed p7) |
| `cat-g180t3-sheave-diameter-630-0p8` | Sheave Diameter (operating point 630 kg, 2:1, 0.8 m/s) | `120` | 120 | mm | 12 | 11 | G-180 T3 • M3 table row: Roping Factor 2, Duty Load 630 kg, Cabin Speed 0,8 m/s |
| `cat-g180t3-sheave-width` | Traction sheave width | `75` | 75 | mm | 7 | 6 | G-180 T3 summary table ('75 mm') and PDF p12 (printed p11) Note 7: 'G-180 T3: Traction sheave width 75 mm' |
| `cat-g180t3-static-load` | Static load (Carico statico / Static load) | `2350` | 2350 | kg | 7 | 6 | G-180 T3 summary table; also PDF p12 (printed p11) notes: 'Static Load: G-180 T3: 2350 kg' |
| `cat-g180t3-duty-load-options` | Duty load & suspension options | `300 (1/1), 450 (2/1), 525 (2/1), 630 (2/1)` |  | kg (roping) | 7 | 6 | G-180 T3 summary table: Portata / Duty load [kg] with Tiro / Suspension |
| `cat-g180t3-duty-load-630` | Duty Load (operating point 630 kg, 2:1, 0.8 m/s) | `630` | 630 | kg | 12 | 11 | G-180 T3 • M3 table row: Roping Factor 2, Cabin Speed 0,8 m/s, Sheave Diameter 120 mm |
| `cat-g180t3-roping-factor-630` | Roping Factor (operating point 630 kg, 0.8 m/s) | `2` | 2 | ratio (2:1) | 12 | 11 | G-180 T3 • M3 table row: Duty Load 630 kg, Cabin Speed 0,8 m/s |
| `cat-g180t3-max-ropes-weight-630` | Max Ropes Weight (operating point 630 kg, 2:1, 0.8 m/s) | `30` | 30 | kg | 12 | 11 | G-180 T3 • M3 table row: Roping Factor 2, Duty Load 630 kg |
| `cat-g180t3-max-ropes-combination` | Max ropes combination | `n. 6 ø 6,5` |  | mm | 7 | 6 | G-180 T3 summary table: Max combinazione n° funi / Max ropes combination [mm] |
| `cat-g180t3-brake-type` | Brake type & standard supply | `DG01 - Standard 205 V DC - Other voltages on request` |  | V DC (brake coil) | 12 | 11 | G-180 T3 • M3 notes (and 'FRENI / BRAKES: DG01' on PDF p8 / printed p7); certified per EN 81-20:2020, EN 81-50:2020, Lift Directive 2014/33/EU |
| `cat-g180t3-duty-cycle` | Duty cycle / starts per hour | `Max 90 sts/h - 20% ED without fans. Max 180 sts/h - 40% ED with fans activated by thermocontacts inside motor.` |  | sts/h, % ED | 12 | 11 | G-180 T3 • M3 Note 5 |
| `cat-g180t3-encoder` | Encoder type | `Absolute encoder with EnDat Interface or Incremental sin/cos, both with 2048 ppr` | 2048 | ppr | 12 | 11 | G-180 T3 • M3 notes: Encoder Type |
| `cat-g180t3-motor-voltage-not-found` | Rated motor electrical voltage | `NOT FOUND` |  | V | 12 | 11 | Checked PDF pp. 7, 8, 12 (printed pp. 6, 7, 11) for G-180 T3 |
| `cat-g180t3-motor-current-not-found` | Rated motor electrical current | `NOT FOUND` |  | A | 12 | 11 | Checked PDF pp. 7, 8, 12 (printed pp. 6, 7, 11) for G-180 T3 |
| `cat-g180t3-motor-efficiency-not-found` | Motor electrical efficiency | `NOT FOUND` |  | dimensionless | 12 | 11 | Checked PDF pp. 7, 8, 12 (printed pp. 6, 7, 11) for G-180 T3 |
| `cat-g180t3-inertia-not-found` | Rotor / sheave moment of inertia | `NOT FOUND` |  | kg·m^2 | 12 | 11 | Checked PDF pp. 7, 8, 12 (printed pp. 6, 7, 11) for G-180 T3 |

### Ambiguous or Missing Items for `G-180 T3`
- **Ambiguous cells:** None on PDF pp. 7, 8, 12 after visual PNG verification (all text and column alignments are clear).
- **Not found in catalogue:**
  1. **Rated motor electrical voltage** (`NOT FOUND`; only brake coil voltage `205 V DC` is printed on PDF p12).
  2. **Rated motor electrical current** (`NOT FOUND`).
  3. **Motor electrical / regeneration efficiency** (`NOT FOUND`; only `Shaft Efficiency = 0,85` is printed, explicitly labelled `Values are supposed`).
  4. **Rotor / sheave moment of inertia** (`NOT FOUND`).

---

## (d) Comparison with Report Machine Point (`stage2b` `t2-machine-*` and Table 2) — Linked to `DL-04`

No discrepancy or gap is resolved here; items below are recorded for human/engineer review under **`DL-04`**.

| Report Candidate ID | Report Value (Stage 2B, `final report.pdf`) | Catalogue Value (`G-180 T3`, `REV 2023/01`) | Status | Notes / Raw Text & Page |
|---|---|---|---|---|
| `t2-machine-poles` | `20 poles` (PDF p22 / printed p21) | `20` poles (PDF p7 / printed p6; PDF p12 / printed p11) | **MATCH** | Printed `20 Poles` on PDF p7 and `20` under `Poles` on PDF p12. |
| `t2-machine-power` | `3.5 kW` (PDF p22 / printed p21) | `3,5` kW (PDF p12 / printed p11) | **MATCH** | Printed under `Power Output [kW]` for row `630 kg, 2:1, 0,8 m/s, 120 mm`. |
| `t2-machine-torque` | `130 N·m` (PDF p22 / printed p21) | `130` Nm operating point; `140` Nm `C_Max` / `Rated torque` (PDF p7, p12) | **MATCH** | `130` Nm is the `630 kg / 2:1 / 0,8 m/s` operating-point torque on PDF p12; machine rated/max torque `C_Max` is `140 Nm`. |
| `t2-payload` | `Q = 630 kg` (PDF p22 / printed p21) | `630` kg (PDF p7, p12) | **MATCH** | `Duty Load = 630 kg` in the matching `G-180 T3 • M3` row (PDF p12). |
| `t2-roping` | `2:1` (PDF p22 / printed p21) | `2` / `2/1` (PDF p7, p12) | **MATCH** | `Roping Factor = 2` on PDF p12; `630 (2/1)` on PDF p7. |
| `t2-speed` | `0.80 m/s` (PDF p22 / printed p21) | `0,8` m/s (PDF p12 / printed p11) | **MATCH** | `Cabin Speed = 0,8 m/s` in matching row on PDF p12. |
| `t2-sheave-diameter` | `120 mm` (PDF p22 / printed p21) | `120` mm (PDF p7, p12) | **MATCH** | `Sheave Diameter = 120 mm` in matching row on PDF p12. |
| `t2-sheave-rpm` | `254.6 rpm` (PDF p22 / printed p21) | `254,6` rpm (PDF p12 / printed p11) | **MATCH** | `Speed = 254,6 rpm` in matching row on PDF p12. |
| `t2-eff-shaft` | `ηs = 0.85` (PDF p23 / printed p22) | `0,85` (PDF p12 / printed p11) | **MATCH** | Catalogue Note 4 explicitly states: `Shaft efficiency includes divertor pulleys efficiency by considering: 3 divertors for roping 2:1. Values are supposed.` |
| *(Revision check)* | Ref `[34]` cites `'rev. 1, Jan. 2024, pp. 11, 14'` (PDF p43) | `REV 2023/01` (PDF p1), G-180 T3 table on printed p11 (PDF p12) | **MISMATCH (metadata)** | Printed page 11 matches, but catalogue revision is `2023/01` (not `Jan. 2024`), and printed p14 (PDF p15) is for `G-180 T5`, not `G-180 T3`. |
| *(Missing electrical/inertia data)* | Not in Table 2 | Motor voltage, current, electrical efficiency, and inertia | **NOT FOUND** | Not printed in this general catalogue; requires a dedicated motor electrical datasheet if needed. |

### Open Questions Linked to `DL-04` (Unresolved)
1. **Catalogue revision mismatch (`DL-04`):** `final report.pdf` Reference `[34]` cites `rev. 1, Jan. 2024, pp. 11, 14`, whereas the supplied file is `REV 2023/01` (and printed p14 is `G-180 T5`). Confirm whether `REV 2023/01` is the authoritative reference for the case study.
2. **Table 2 citation `[1]` vs `[34]` (`DL-04`):** `final report.pdf` Table 2 cites `[1]` for the machine data, whereas the machine point matches Alberto Sassi's catalogue (`[34]`). Confirm that `[1]` in Table 2 is a citation typo.
3. **Missing electrical & inertia parameters (`DL-04`):** This catalogue does not list motor rated voltage, rated current, motor electrical efficiency, or rotor/sheave inertia for `G-180 T3`. Confirm whether a separate Alberto Sassi motor electrical sheet is available.
4. **Shaft efficiency is assumed in the catalogue (`DL-04`):** Catalogue Note 4 labels `0,85` as `supposed` (assuming 3 divertor pulleys for 2:1 roping). It remains an assumed/literature value, not a measured value.
5. **Altivar 71 drive datasheet still missing (`DL-04`):** This catalogue covers the Alberto Sassi traction machine only and contains no Altivar 71 data.

---

## (e) Mention of `Altivar 71` or Any Inverter

- **`Altivar 71` mentioned:** **NO** (0 occurrences across all 86 pages).
- **Any inverter mentioned:** **YES (generic only, no brand or model):**
  - **PDF pp. 55, 58, 60, 70, 73** (printed pp. 54, 57, 59, 69, 72 — G-400 / G-500 sections): `Note 4: For frequencies lower than 5 Hz, please consult your inverter supplier.`
  - **PDF p85 (printed p84 — Accessori / Accessories):** generic `INVERTER` accessory row listed across `G-180` to `G-500` with no manufacturer or model name.

