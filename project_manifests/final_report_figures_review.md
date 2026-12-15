# Stage 2G Visual Review of Figures 1, 2, 3, and 11 — `project_sources/Full Report/final report.pdf`

- **Source file:** `project_sources/Full Report/final report.pdf`
- **SHA-256 (verified):** `262e97cf805a6294a0dc2433808ba55c758a5787c11c21ebef33c1bfae9b223f`
- **Inspection method:** PDF pages 23, 24, 25, and 37 rendered to PNG via `pymupdf` in an external scratch folder and visually inspected.
- **Stage 2A Correction:** The legibility labels for **Figs. 1, 2, 3, and 11** in `project_manifests/final_report_locator_map.md` (Stage 2A) — previously `partly legible` (and noted as `not visually inspected` in Stage 2B) — are **superseded by this review**. All four figures are visually **`clear`**.
- **Scope notice:** Visual inspection and qualitative observations only. No numeric values were read off any curve, nothing was written to any catalog or contract, and nothing was promoted to measured or approved evidence.

---

## 1. Figure Review Summary Table

| Figure | PDF Page | Printed Page | Caption (< 20 words) | Figure Type | Legibility | Axis Names & Units Visible (Names Only) | Curves / Series | Consistent with Caption & Neighbouring Text? |
| --- | ---: | ---: | --- | --- | --- | --- | --- | --- |
| **Fig. 1** | 23 | 22 | "Car speed and DC-link power for three representative cases. Positive power is returned to the DC link." | Two side-by-side time-series plots (panels a and b) | **clear** | Panel (a): `Time` (`s`), `Car speed` (`m/s`); Panel (b): `Time` (`s`), `DC-link power` (`kW`) | Panel (a): 1 speed curve; Panel (b): 3 power curves (`Full car, down`, `Empty car, up`, `Balanced, up`) | **Yes** — matches Section 5.1.2 description of three-phase speed profile and positive-returned DC-link power |
| **Fig. 2** | 24 | 23 | "Gross energy returned to, and drawn from, the DC link for each load and direction (10 m trip)." | Grouped bar chart | **clear** | X-axis: categorical load/direction cases (`Up`/`Down` across five load levels); Y-axis: `Energy per trip` (`Wh`) | 2 series (`Gross regenerated (to DC link)`, `Drawn from DC link`) across 10 cases | **Yes** — matches Section 5.1.2 and neighbouring Table 3 categories and pattern |
| **Fig. 3** | 25 | 24 | "Sensitivity of the grid saving to the storage round-trip efficiency and the motor/drive efficiency." | Multi-line parametric sensitivity plot | **clear** | X-axis: `Storage round-trip efficiency` (`%`); Y-axis: `Grid saving` (`%`) | 3 sloped lines (three motor/drive efficiency levels) plus 1 vertical dashed reference line | **Yes** — matches Section 5.2.2 sensitivity discussion |
| **Fig. 11** | 37 | 36 | "Block diagram of the proposed system. The storage branch (green) is added to the DC link..." | Conceptual system architecture & power-flow block diagram | **clear** | None (block diagram, no axes) | 5 colour-coded arrow/flow types (`motoring`, `regeneration and reuse`, `OEM braking path`, `power references (EMS)`, `limits / inhibit (protection)`) | **Yes** — matches Section 6.1–6.2 text showing added DC-link storage branch and retained OEM braking resistor |

---

## 2. Qualitative Observations (Visual Observation Only — NOT Evidence)

### Fig. 1 (PDF p. 23, printed p. 22)
- *Visual observation, not evidence:* Panel (a) shows a symmetric trapezoidal speed profile: linear ramp up (`accel.`), flat plateau (`constant speed`), and linear ramp down (`decel.`).
- *Visual observation, not evidence:* Panel (b) shows both overhauling cases (`Full car, down` and `Empty car, up`) remaining positive throughout acceleration, cruise, and deceleration, stepping up at the start of cruise, spiking upward at the start of deceleration, and ramping linearly down to zero at standstill.
- *Visual observation, not evidence:* The `Balanced, up` curve is negative (motoring draw) during acceleration, flat at zero during cruise, and shows a small positive triangular pulse during deceleration.

### Fig. 2 (PDF p. 24, printed p. 23)
- *Visual observation, not evidence:* Four cases (`Empty Up`, `25% Up`, `75% Down`, `Full Down`) show prominent regeneration bars with no visible draw bars; four opposite cases (`Empty Down`, `25% Down`, `75% Up`, `Full Up`) show prominent draw bars with no visible regeneration bars.
- *Visual observation, not evidence:* Both balanced cases (`45% bal. Up` and `45% bal. Down`) display very small bars for both regeneration and draw, with draw slightly taller than regeneration.

### Fig. 3 (PDF p. 25, printed p. 24)
- *Visual observation, not evidence:* All three sensitivity lines increase linearly and monotonically from left to right as storage round-trip efficiency increases, stacked vertically by motor/drive efficiency with the higher motor/drive efficiency curve positioned above the lower ones.
- *Visual observation, not evidence:* A vertical dashed reference line marks the assumed baseline storage round-trip efficiency across all three curves.

### Fig. 11 (PDF p. 37, printed p. 36)
- *Visual observation, not evidence:* The main horizontal chain runs from `Grid` → `Elevator drive` → `Traction motor` → `Car + counterweight` with unidirectional motoring arrows and a reverse regeneration arrow from motor back to drive.
- *Visual observation, not evidence:* Below the drive, the dashed `OEM braking path` (`Braking resistor`) is retained in parallel with a bidirectional `DC link` connection down into the dashed `ADDED STORAGE BRANCH` box (`Bidirectional DC-DC converter` connected bidirectionally to `Li-ion battery` and `Supercapacitor`).
- *Visual observation, not evidence:* Separate `Energy management` and `Independent protection` blocks send dashed control/reference and limit/inhibit signals into the bidirectional converter without altering the main drive-to-resistor fallback path.
