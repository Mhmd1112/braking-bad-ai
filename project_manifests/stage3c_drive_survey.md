# Stage 3C — Schneider Electric Altivar 71 Catalogue Survey (`Altivar71_catalogue_2014_04.pdf`)

- **Source file (copied read-only from `files.pdf`):** `project_sources/Manufacturer Data/Altivar71_catalogue_2014_04.pdf`
- **SHA-256:** `b1b826508c73d2d8cd8becd4e3c8c07529e4cf8b2b96d9229e863ed59544de45`
- **Printed revision / date:** `Catalogue — April 2014`, `Variable speed drives: Altivar 71 and Altivar 71 Plus` (`130` PDF pages)
- **Selection status:** `selected by power only, delegated by supervisor (relayed verbally), UNCONFIRMED: motor rated current not available`
- **Review & promotion status:** All extracted values remain `review_status = "unreviewed"` and `evidence_class_proposed = "literature-reported (manufacturer catalogue, unverified)"`. **Nothing has been promoted to `Datasheet Verified` or `Measured`.**
- **Inspection method:** Native `pypdf` text layer extracted for all 130 pages (`127` pages with text; PDF pp. `126–128` have `0` chars and PDF p126 was rendered to PNG confirming blank pages). Key table pages (**PDF pp. 16, 57, 59, 61, 62**) were rendered to PNG (`pymupdf`) in an external scratch folder and visually verified.

---

## (a) Page Map by Section & Revision/Date

| PDF Pages | Printed Pages | Section / Content |
|---|---|---|
| 1–3 | unnumbered, `1` | Front cover (`April 2014`), Digi-Cat info, General contents |
| 4–14 | `1/0`–`1/13` | Section 1: Altivar 71 selection guides, presentation, applications, dialogue tools, options overview |
| 15–20 | `1/14`–`1/19` | IP 20 / base-plate / water-cooled drive references (`380...480 V` IP 20 on **PDF p16 / printed `1/15`**) |
| 21–32 | `1/20`–`1/31` | Variants, mounting/conformity kits, substitution kits, HMI/dialogue tools |
| 33–44 | `1/32`–`1/43` | Drive/option combination tables and card compatibility |
| 45–56 | `1/44`–`1/55` | Encoder interface cards, I/O cards, Controller Inside, communication buses/networks |
| 57–64 | `1/56`–`1/63` | Resistance braking units (**p57**), braking resistors (**pp. 58–60**), hoist resistors (**pp. 61–62**), network braking units (**pp. 63–64**) |
| 65–68 | `1/64`–`1/67` | Option: Active Front End (4-quadrant line regeneration via common DC bus) |
| 69–86 | `1/68`–`1/85` | Harmonic reduction (DC chokes, line chokes, passive filters), EMC filters, output chokes, sinus filters |
| 87–96 | `1/86`–`1/95` | Combinations for customer assembly & motor starters |
| 97–122 | `2/0`–`2/25` | Section 2: Altivar 71 Plus floor-standing enclosures (`75–500 kW`, including LH low-harmonic 4-quadrant) |
| 123–125 | `3/0`–`3/2` | Section 3: Product reference index |
| 126–128 | unnumbered | Blank pages (`0` text chars; visually confirmed blank on PDF p126) |
| 129–130 | unnumbered | Legal notice & back cover (`Schneider Electric`) |

---

## (b) Extracted Values — `ATV71HU40N4` and `ATV71HU30N4` ONLY (`review_status = "unreviewed"`)

Source: **PDF p16 (printed `1/15`)**, table `IP 20 drives — Three-phase supply voltage: 380...480 V 50/60 Hz`.  
Rating conditions printed: Note `(1)` nominal switching frequency `4 kHz` up to `ATV71HD30N4` in continuous operation (adjustable `1...16 kHz` up to `ATV71HD75N4`; derate above `4 kHz`); Note `(2)` typical line current for indicated motor power and max prospective line `Isc`.

| Parameter | `ATV71HU40N4` (proposed, 4 kW) | `ATV71HU30N4` (neighbour, 3 kW) | Unit | PDF p | Printed p |
|---|---:|---:|---|---:|---|
| Motor power indicated on rating plate (kW) | `4` | `3` | kW | 16 | `1/15` |
| Motor power indicated on rating plate (HP) | `5` | `–` (dash) | HP | 16 | `1/15` |
| Line current at 380 V | `14.1` | `10.7` | A | 16 | `1/15` |
| Line current at 480 V | `11.5` | `9` | A | 16 | `1/15` |
| Apparent power at 380 V | `9.3` | `7` | kVA | 16 | `1/15` |
| Max. prospective line `Isc` | `5` | `5` | kA | 16 | `1/15` |
| Max. continuous current at 380 V (IEC) | `10.5` | `7.8` | A | 16 | `1/15` |
| Max. continuous current at 460 V (NEC) | `7.6` | `6.2` | A | 16 | `1/15` |
| Max. transient current for 60 s | `15.8` | `11.7` | A | 16 | `1/15` |
| Max. transient current for 2 s | `17.3` | `12.9` | A | 16 | `1/15` |
| Weight | `4.000` | `4.000` | kg | 16 | `1/15` |

- **Ambiguous cells:** None on PDF pp. 16, 59, 62 after visual PNG verification.

---

## (c) Technical Statements Located (Quotes < 20 Words or `NOT FOUND`)

| Topic | Status / Quote (< 20 words) | PDF p | Printed p |
|---|---|---|---|
| **Built-in dynamic brake transistor** | **FOUND:** `"ATV71H075N4…HC16N4 ... drives have a built-in dynamic brake transistor."` | 57 | `1/56` |
| **Built-in dynamic brake transistor (hoist section)** | **FOUND:** `"The internal circuits of Altivar 71 drives rated 160 kW or less have a built-in dynamic brake transistor"` | 61 | `1/60` |
| **Standard braking resistor (`HU30N4`, `HU40N4`)** | **FOUND:** Row `ATV71H075N4...HU40N4` → `VW3A7701`, IP 20, `100 Ω`, `0.05 kW` at 50°C, `1.900 kg`. | 59 | `1/58` |
| **Hoist braking resistor (`HU30N4`, `HU40N4`)** | **FOUND:** Row `ATV71HU30N4...HU55N4` → `VW3A7802`, `60 Ω`, `5.6 kW` at 50°C, qty `1`, `21.000 kg`. | 62 | `1/61` |
| **DC bus voltage (numeric V DC)** | **`NOT FOUND`** (DC bus connection & `PA/+`, `PC/-` terminals mentioned qualitatively on pp. 9, 21, 63, 65). | — | — |
| **Switching frequency** | **FOUND:** `"nominal switching frequency of 4 kHz up to ATV71HD30N4"`; `"adjustable from 1…16 kHz up to ATV71HD75N4"` | 16 | `1/15` |
| **Regeneration capability (line return)** | **FOUND (optional modules):** `"Network braking units can be used to return ... The energy from the motor"` (p63); `"Active Front End allows Altivar 71 drives to return energy to the line supply"` (p65). Standalone drive dissipates braking energy in resistor (p57). | 57, 63, 65 | `1/56`, `1/62`, `1/64` |
| **Drive efficiency (%)** | **`NOT FOUND`** for `HU30N4`/`HU40N4` (no % efficiency or loss value printed for these drives). | — | — |

---

## (d) Comparison vs. Report Drive Description (`final report.pdf`) — Linked to `DL-04`

| Report Description | Catalogue Finding (`Altivar71_catalogue_2014_04.pdf`) | Status | Notes / Page |
|---|---|---|---|
| Altivar 71 family reference | Altivar 71 `380...480 V` IP 20 family present (`ATV71HU40N4` = `4 kW`, `ATV71HU30N4` = `3 kW`) | **MATCH (family only)** | Exact drive reference is NOT stated in `final report.pdf`; `ATV71HU40N4` is **UNCONFIRMED** (selected by power only; motor rated current is missing). PDF p16 (`1/15`). |
| `3.5 kW` machine power coverage | `ATV71HU40N4` covers `4 kW` (`10.5 A` IEC at 380 V); `ATV71HU30N4` is `3 kW` (`7.8 A` IEC) | **UNCONFIRMED (power only)** | **Motor rated current is NOT available** in the Alberto Sassi catalogue, so current-based drive sizing cannot be confirmed (`DL-04`). |
| DC-link / braking resistor architecture | Built-in dynamic brake transistor (`≤160 kW`, pp. 57, 61); DC bus terminals `PA/+`, `PC/-` (p63); hoist resistor `VW3A7802` (p62) | **MATCH (qualitative)** | Numeric DC-bus voltage and drive regeneration efficiency (`0.90` assumed in report) are **`NOT FOUND`** in this catalogue. |

### Open Questions Linked to `DL-04` (Unresolved)
1. **Unconfirmed drive reference (`DL-04`):** `ATV71HU40N4` was selected by power only (`4 kW ≥ 3.5 kW`) following supervisor delegation; because **G-180 T3 motor rated current is missing**, current-based drive selection (including overload/hoist duty and 42.44 Hz / 20-pole PMSM operation) is **not confirmed**.
2. **Missing DC-bus voltage & drive efficiency (`DL-04`):** This catalogue does not state nominal/max DC-bus voltage or drive electrical/regeneration efficiency (to check the report's assumed `η_regen = 0.90`).
3. **PMSM / synchronous-motor compatibility (`DL-04`):** Confirm from the Altivar 71 programming/installation manual whether `ATV71HU40N4` supports the 20-pole synchronous gearless machine (`G-180 T3`) with the required encoder card (`EnDat` or `sin/cos` 2048 ppr).
4. **External storage connection to `PA/+`, `PC/-` (`DL-04`):** Connecting a DC-DC converter / HESS to the Altivar 71 DC bus requires OEM review and protection approval; this catalogue documents only Schneider's braking resistors, network braking units, and Active Front End.

---

## Note on `SQD-ATV71HC25N4.pdf`

- `SQD-ATV71HC25N4.pdf` is **not present** in this project repository, and nothing was read from it.
- In this registered Altivar 71 catalogue (PDF p16 / printed `1/15`), reference **`ATV71HC25N4`** is a **`220 kW / 350 HP` (and `250 kW / 400 HP`)**, `207.000 kg`, `427–481 A` floor/cabinet-class drive — a **much larger reference class** unrelated to the `3.5 kW` G-180 T3 case-study machine.

