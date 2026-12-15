# Stage 2B — Case-Study Extraction Candidates (Unreviewed)

- **Source file:** `project_sources/Full Report/final report.pdf`
- **SHA-256 (verified):** `262e97cf805a6294a0dc2433808ba55c758a5787c11c21ebef33c1bfae9b223f`
- **Extraction method:** `pypdf` text layer only (Tables 1, 2, 4, 5, 6 and Section 5.3.1 configuration values; Tables 3 & 9 and all figures skipped).
- **Review status:** `unreviewed` (standalone review artifact only; **no value has been written into Data Contract V1.1, SourceCatalog, or any parameter record, and nothing has been promoted to measured or approved evidence**).
- **Total candidates:** 88

---

## 1. Extracted Candidates Table

| `candidate_id` | Page (PDF / Printed) | Table / Section | Row Label | Label | `value_raw` | `value_numeric` | `unit_raw` | Proposed Class | Boundary Stated | Status | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `t1-gross-regen-trip` | 22 / 21 | Table 1 | Gross regenerated energy at the DC link | Mean per one-way trip | `2.002 Wh` | 2.002 | `Wh` | `calculated/model output` | at the DC link | `unreviewed` | Equal-weight traffic mix of ten load/direction cases. |
| `t1-gross-regen-annual` | 22 / 21 | Table 1 | Gross regenerated energy at the DC link | At 500 trips/day, 365 days/year | `365.4 kWh/year` | 365.4 | `kWh/year` | `calculated/model output` | at the DC link | `unreviewed` | Annualized at 500 trips/day, 365 days/year. |
| `t1-stored-trip` | 22 / 21 | Table 1 | Energy stored in the battery | Mean per one-way trip | `1.826 Wh` | 1.826 | `Wh` | `calculated/model output` | unclear: "Energy stored in the battery" | `unreviewed` | Row does not distinguish storage terminals vs internal energy change. |
| `t1-stored-annual` | 22 / 21 | Table 1 | Energy stored in the battery | At 500 trips/day, 365 days/year | `333.2 kWh/year` | 333.2 | `kWh/year` | `calculated/model output` | unclear: "Energy stored in the battery" | `unreviewed` | Printed cell: "333.2 kWh/year (0.913 kWh/day)". |
| `t1-stored-daily` | 22 / 21 | Table 1 | Energy stored in the battery | At 500 trips/day, 365 days/year (daily) | `0.913 kWh/day` | 0.913 | `kWh/day` | `calculated/model output` | unclear: "Energy stored in the battery" | `unreviewed` | Printed in parentheses in cell "333.2 kWh/year (0.913 kWh/day)". |
| `t1-returned-trip` | 22 / 21 | Table 1 | Energy returned to the drive from storage | Mean per one-way trip | `1.665 Wh` | 1.665 | `Wh` | `calculated/model output` | unclear: "Energy returned to the drive from storage" | `unreviewed` | Clarified as DC link in Table 5 and Section 5.2.2. |
| `t1-returned-annual` | 22 / 21 | Table 1 | Energy returned to the drive from storage | At 500 trips/day, 365 days/year | `303.9 kWh/year` | 303.9 | `kWh/year` | `calculated/model output` | unclear: "Energy returned to the drive from storage" | `unreviewed` | Clarified as DC link in Table 5 and Section 5.2.2. |
| `t1-saving-pct` | 22 / 21 | Table 1 | Grid saving of the traction drive | Mean per one-way trip | `48.7 %` | 48.7 | `%` | `calculated/model output` | unclear: "Grid saving of the traction drive" | `unreviewed` | Section 5.2.2 p26 clarifies this refers to traction-drive energy, not whole-building meter. |
| `t1-saving-annual-ratio` | 22 / 21 | Table 1 | Grid saving of the traction drive | At 500 trips/day, 365 days/year | `303.9 of 624.4 kWh/year` | null | `kWh/year` | `calculated/model output` | unclear: "Grid saving of the traction drive" | `unreviewed` | AMBIGUOUS compound cell (two values in one string); separated in Table 5. |
| `t1-trips-per-day-header` | 22 / 21 | Table 1 | Column header: At 500 trips/day, 365 days/year | Column header | `500 trips/day` | 500 | `trips/day` | `assumed` | not stated | `unreviewed` | Assumed operating trip rate in Table 1 column header. |
| `t1-days-per-year-header` | 22 / 21 | Table 1 | Column header: At 500 trips/day, 365 days/year | Column header | `365 days/year` | 365 | `days/year` | `assumed` | not stated | `unreviewed` | Assumed operating days per year in Table 1 column header. |
| `t2-machine-poles` | 22 / 21 | Table 2 | Traction machine | Traction machine poles | `20 poles` | 20 | `poles` | `literature-reported` | not stated | `unreviewed` | Row cites [1], which in Section 9 References is Cao et al. (2016) rather than Alberto Sassi Catalogue [34]; reference attribution is AMBIGUOUS. |
| `t2-machine-power` | 22 / 21 | Table 2 | Traction machine | Traction machine power | `3.5 kW` | 3.5 | `kW` | `literature-reported` | not stated | `unreviewed` | Printed: "3.5 kW and 130 N·m at the selected operating point [1]"; shaft vs electrical basis not stated in row; citation [1] attribution is AMBIGUOUS. |
| `t2-machine-torque` | 22 / 21 | Table 2 | Traction machine | Traction machine torque | `130 N·m` | 130 | `N·m` | `literature-reported` | not stated | `unreviewed` | Printed: "at the selected operating point [1]"; citation [1] attribution is AMBIGUOUS. |
| `t2-payload` | 22 / 21 | Table 2 | Payload / roping / speed | Payload Q | `Q = 630 kg` | 630 | `kg` | `assumed` | not stated | `unreviewed` | Case-study rated payload input. |
| `t2-roping` | 22 / 21 | Table 2 | Payload / roping / speed | Roping ratio | `2:1` | null | `ratio` | `assumed` | not stated | `unreviewed` | Descriptive roping ratio string. |
| `t2-speed` | 22 / 21 | Table 2 | Payload / roping / speed | Rated speed | `0.80 m/s` | 0.8 | `m/s` | `assumed` | not stated | `unreviewed` | Also appears as "0.8 m/s" in Trip profile row on PDF p23. |
| `t2-sheave-diameter` | 22 / 21 | Table 2 | Payload / roping / speed | Sheave diameter | `120 mm` | 120 | `mm` | `assumed` | not stated | `unreviewed` | Printed in parentheses: "(sheave diameter 120 mm, 254.6 rpm)". |
| `t2-sheave-rpm` | 22 / 21 | Table 2 | Payload / roping / speed | Sheave / motor speed | `254.6 rpm` | 254.6 | `rpm` | `assumed` | not stated | `unreviewed` | Printed in parentheses: "(sheave diameter 120 mm, 254.6 rpm)". |
| `t2-empty-car-mass` | 23 / 22 | Table 2 | Empty car, counterweight | Empty car mass mc | `mc = 900 kg` | 900 | `kg` | `assumed` | not stated | `unreviewed` | Case-study empty car mass input. |
| `t2-balance-factor` | 23 / 22 | Table 2 | Empty car, counterweight | Balance factor β | `β = 0.45` | 0.45 | `dimensionless` | `assumed` | not stated | `unreviewed` | Case-study balance factor (0.45 = 45%); distinct from methodology 50% convention. |
| `t2-counterweight-mass` | 23 / 22 | Table 2 | Empty car, counterweight | Counterweight mass mw | `1,183.5 kg` | 1183.5 | `kg` | `calculated/model output` | not stated | `unreviewed` | Printed: "mw = mc + β Q = 1,183.5 kg". |
| `t2-trip-distance` | 23 / 22 | Table 2 | Trip profile | Analytical trip distance | `10 m` | 10 | `m` | `assumed` | not stated | `unreviewed` | Printed: "10 m: 2.5 s acceleration, 8 m at 0.8 m/s, 2.5 s deceleration (a = 0.32 m/s²)". |
| `t2-accel-duration` | 23 / 22 | Table 2 | Trip profile | Acceleration duration | `2.5 s` | 2.5 | `s` | `assumed` | not stated | `unreviewed` | Acceleration phase duration. |
| `t2-cruise-distance` | 23 / 22 | Table 2 | Trip profile | Cruise distance | `8 m` | 8 | `m` | `assumed` | not stated | `unreviewed` | Cruise phase distance at 0.8 m/s. |
| `t2-cruise-speed` | 23 / 22 | Table 2 | Trip profile | Cruise speed | `0.8 m/s` | 0.8 | `m/s` | `assumed` | not stated | `unreviewed` | Cruise speed in Trip profile row. |
| `t2-decel-duration` | 23 / 22 | Table 2 | Trip profile | Deceleration duration | `2.5 s` | 2.5 | `s` | `assumed` | not stated | `unreviewed` | Deceleration phase duration. |
| `t2-acceleration` | 23 / 22 | Table 2 | Trip profile | Acceleration a | `a = 0.32 m/s²` | 0.32 | `m/s²` | `assumed` | not stated | `unreviewed` | Constant acceleration magnitude. |
| `t2-eff-shaft` | 23 / 22 | Table 2 | Efficiencies | Shaft efficiency ηs | `ηs = 0.85` | 0.85 | `dimensionless` | `assumed` | mechanical shaft | `unreviewed` | Row prints "Shaft ηs = 0.85". |
| `t2-eff-regen` | 23 / 22 | Table 2 | Efficiencies | Motor/drive regeneration efficiency ηe | `ηe = 0.90` | 0.9 | `dimensionless` | `assumed` | unclear: "motor/drive regeneration ηe = 0.90" | `unreviewed` | Assumed combined motor/drive regeneration factor. |
| `t2-eff-total` | 23 / 22 | Table 2 | Efficiencies | Aggregate efficiency ηtotal | `ηtotal = 0.765` | 0.765 | `dimensionless` | `calculated/model output` | not stated | `unreviewed` | Product ηs × ηe = 0.85 × 0.90 = 0.765. |
| `t2-traffic-mix` | 23 / 22 | Table 2 | Traffic mix | Synthetic traffic mix | `Five loads (0, 25, 45, 75, 100 % of Q) × two directions, equally weighted` | null | `% of Q` | `assumed` | not stated | `unreviewed` | Multi-value synthetic load/direction distribution; not a measured traffic log. |
| `t4-eff-dcdc` | 24 / 23 | Table 4 | Bidirectional DC-DC converter, each direction | Efficiency | `0.95` | 0.95 | `dimensionless` | `assumed` | not stated | `unreviewed` | Note column: "Assumed". |
| `t4-eff-battery` | 24 / 23 | Table 4 | Battery charge or discharge, each direction | Efficiency | `0.96` | 0.96 | `dimensionless` | `assumed` | not stated | `unreviewed` | Note column: "Assumed". |
| `t4-eff-oneway` | 24 / 23 | Table 4 | Charge path ηin = discharge path ηout | Efficiency | `0.912` | 0.912 | `dimensionless` | `calculated/model output` | not stated | `unreviewed` | Note column: "0.95 × 0.96". |
| `t4-eff-roundtrip` | 24 / 23 | Table 4 | Storage round trip ηrt = ηin·ηout | Efficiency | `0.832` | 0.832 | `dimensionless` | `calculated/model output` | not stated | `unreviewed` | Note column: "0.912 × 0.912" (exact product is 0.831744, rounded to 0.832). |
| `t5-operating-days` | 25 / 24 | Table 5 | Table 5 caption | Operating days/year (caption) | `365 operating days/year` | 365 | `days/year` | `assumed` | at the DC link | `unreviewed` | Caption: "Annual energy balance of the traction drive at the DC link (365 operating days/year)." |
| `t5-200-baseline` | 25 / 24 | Table 5 | 200 trips/day | Baseline draw (kWh/y) | `249.7` | 249.7 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-200-gross-regen` | 25 / 24 | Table 5 | 200 trips/day | Gross regen. (kWh/y) | `146.2` | 146.2 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-200-stored` | 25 / 24 | Table 5 | 200 trips/day | Stored (kWh/y) | `133.3` | 133.3 | `kWh/y` | `calculated/model output` | unclear: "Stored (kWh/y)" in DC-link table | `unreviewed` | Table caption says DC link; column header says Stored without specifying terminals vs internal energy. |
| `t5-200-returned` | 25 / 24 | Table 5 | 200 trips/day | Returned (kWh/y) | `121.6` | 121.6 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-200-grid-recovery` | 25 / 24 | Table 5 | 200 trips/day | Grid with recovery (kWh/y) | `128.2` | 128.2 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "at the DC link"; note 249.7 - 121.6 = 128.1 vs printed 128.2 (rounding). |
| `t5-200-saving` | 25 / 24 | Table 5 | 200 trips/day | Saving | `48.7 %` | 48.7 | `%` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-500-baseline` | 25 / 24 | Table 5 | 500 trips/day | Baseline draw (kWh/y) | `624.4` | 624.4 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-500-gross-regen` | 25 / 24 | Table 5 | 500 trips/day | Gross regen. (kWh/y) | `365.4` | 365.4 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-500-stored` | 25 / 24 | Table 5 | 500 trips/day | Stored (kWh/y) | `333.2` | 333.2 | `kWh/y` | `calculated/model output` | unclear: "Stored (kWh/y)" in DC-link table | `unreviewed` | Table caption says DC link; column header says Stored without specifying terminals vs internal energy. |
| `t5-500-returned` | 25 / 24 | Table 5 | 500 trips/day | Returned (kWh/y) | `303.9` | 303.9 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-500-grid-recovery` | 25 / 24 | Table 5 | 500 trips/day | Grid with recovery (kWh/y) | `320.5` | 320.5 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-500-saving` | 25 / 24 | Table 5 | 500 trips/day | Saving | `48.7 %` | 48.7 | `%` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-800-baseline` | 25 / 24 | Table 5 | 800 trips/day | Baseline draw (kWh/y) | `999.0` | 999.0 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-800-gross-regen` | 25 / 24 | Table 5 | 800 trips/day | Gross regen. (kWh/y) | `584.6` | 584.6 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-800-stored` | 25 / 24 | Table 5 | 800 trips/day | Stored (kWh/y) | `533.2` | 533.2 | `kWh/y` | `calculated/model output` | unclear: "Stored (kWh/y)" in DC-link table | `unreviewed` | Table caption says DC link; column header says Stored without specifying terminals vs internal energy. |
| `t5-800-returned` | 25 / 24 | Table 5 | 800 trips/day | Returned (kWh/y) | `486.3` | 486.3 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-800-grid-recovery` | 25 / 24 | Table 5 | 800 trips/day | Grid with recovery (kWh/y) | `512.7` | 512.7 | `kWh/y` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `t5-800-saving` | 25 / 24 | Table 5 | 800 trips/day | Saving | `48.7 %` | 48.7 | `%` | `calculated/model output` | drive DC link | `unreviewed` | Caption states "of the traction drive at the DC link". |
| `s531-batt-cells` | 26 / 25 | Section 5.3.1 | Proposed HESS battery pack | Li-ion pack cell configuration | `13S NMC` | null | `cells_series_chemistry` | `assumed` | not stated | `unreviewed` | Printed: "a 13S NMC Li-ion pack (nominal 48 V, 80 Ah)". |
| `s531-batt-vnom` | 26 / 25 | Section 5.3.1 | Proposed HESS battery pack | Li-ion pack nominal voltage | `nominal 48 V` | 48 | `V` | `assumed` | not stated | `unreviewed` | Proposed nominal voltage. |
| `s531-batt-cap` | 26 / 25 | Section 5.3.1 | Proposed HESS battery pack | Li-ion pack capacity | `80 Ah` | 80 | `Ah` | `assumed` | not stated | `unreviewed` | Nameplate vs usable basis not stated here. |
| `s531-sc-vnom` | 26 / 25 | Section 5.3.1 | Proposed HESS SC bank | Supercapacitor bank voltage | `48 V` | 48 | `V` | `assumed` | not stated | `unreviewed` | Printed: "a 48 V / 165 F supercapacitor (SC) bank". |
| `s531-sc-cap` | 26 / 25 | Section 5.3.1 | Proposed HESS SC bank | Supercapacitor bank capacitance | `165 F` | 165 | `F` | `assumed` | not stated | `unreviewed` | Printed: "a 48 V / 165 F supercapacitor (SC) bank". |
| `s531-conv-eff` | 26 / 25 | Section 5.3.1 | Bidirectional converter | Bidirectional converter efficiency | `ηconv = 0.95` | 0.95 | `dimensionless` | `assumed` | not stated | `unreviewed` | Constant efficiency assumption; note filter time and reserve ramp are in Section 5.3.4 / Table 6 (PDF p27), not 5.3.1. |
| `t6-batt-cells` | 27 / 26 | Table 6 | Li-ion pack (2-RC) | Li-ion chemistry / series count | `13S NMC` | null | `cells_series_chemistry` | `assumed` | not stated | `unreviewed` | Caption: "Assumed parameters for the standalone SC and coupled HESS simulations." |
| `t6-batt-vnom` | 27 / 26 | Table 6 | Li-ion pack (2-RC) | Li-ion nominal voltage | `nominal 48 V` | 48 | `V` | `assumed` | not stated | `unreviewed` |  |
| `t6-batt-q` | 27 / 26 | Table 6 | Li-ion pack (2-RC) | Li-ion capacity Q | `Q = 80 Ah` | 80 | `Ah` | `assumed` | not stated | `unreviewed` | Nameplate vs usable basis not stated. |
| `t6-batt-ocv` | 27 / 26 | Table 6 | Li-ion pack (2-RC) | Li-ion OCV range | `39.0–54.34 V` | null | `V` | `assumed` | not stated | `unreviewed` | Voltage range (min 39.0 V, max 54.34 V). |
| `t6-batt-r0` | 27 / 26 | Table 6 | Li-ion pack (2-RC) | Li-ion R0 | `13 mΩ` | 13 | `mΩ` | `assumed` | not stated | `unreviewed` | Printed: "R0/R1/R2 = 13/5/8 mΩ". |
| `t6-batt-r1` | 27 / 26 | Table 6 | Li-ion pack (2-RC) | Li-ion R1 | `5 mΩ` | 5 | `mΩ` | `assumed` | not stated | `unreviewed` | Printed: "R0/R1/R2 = 13/5/8 mΩ". |
| `t6-batt-r2` | 27 / 26 | Table 6 | Li-ion pack (2-RC) | Li-ion R2 | `8 mΩ` | 8 | `mΩ` | `assumed` | not stated | `unreviewed` | Printed: "R0/R1/R2 = 13/5/8 mΩ". |
| `t6-batt-c1` | 27 / 26 | Table 6 | Li-ion pack (2-RC) | Li-ion C1 | `2000 F` | 2000 | `F` | `assumed` | not stated | `unreviewed` | Printed: "C1/C2 = 2000/20000 F". |
| `t6-batt-c2` | 27 / 26 | Table 6 | Li-ion pack (2-RC) | Li-ion C2 | `20000 F` | 20000 | `F` | `assumed` | not stated | `unreviewed` | Printed: "C1/C2 = 2000/20000 F". |
| `t6-batt-eta-chg` | 27 / 26 | Table 6 | Li-ion pack (2-RC) | Li-ion charge coulombic efficiency | `ηchg = 0.99` | 0.99 | `dimensionless` | `assumed` | not stated | `unreviewed` |  |
| `t6-batt-ichg-max` | 27 / 26 | Table 6 | Li-ion limits | Li-ion max charge current | `Ichg,max = 80 A (1.0C)` | 80 | `A` | `assumed` | not stated | `unreviewed` | Also noted as 1.0C. |
| `t6-batt-idis-max` | 27 / 26 | Table 6 | Li-ion limits | Li-ion max discharge current | `Idis,max = 160 A (2.0C)` | 160 | `A` | `assumed` | not stated | `unreviewed` | Also noted as 2.0C. |
| `t6-sc-vnom` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC bank nominal voltage (row label) | `48 V` | 48 | `V` | `assumed` | not stated | `unreviewed` |  |
| `t6-sc-cap` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC bank capacitance (row label & series-RC) | `165 F` | 165 | `F` | `assumed` | not stated | `unreviewed` |  |
| `t6-sc-window` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC bank voltage window | `24–48 V` | null | `V` | `assumed` | not stated | `unreviewed` | Voltage operating range (min 24 V, max 48 V). |
| `t6-sc-series-esr` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC series-RC ESR | `6.3 mΩ` | 6.3 | `mΩ` | `assumed` | not stated | `unreviewed` | Printed: "series-RC: 6.3 mΩ, 165 F". |
| `t6-sc-3b-r0` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC three-branch R0 | `R0 = 6.5 mΩ` | 6.5 | `mΩ` | `assumed` | not stated | `unreviewed` |  |
| `t6-sc-3b-c0` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC three-branch C0 | `C0 = 80 F` | 80 | `F` | `assumed` | not stated | `unreviewed` |  |
| `t6-sc-3b-kv` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC three-branch Kv | `Kv = 1.2 F/V` | 1.2 | `F/V` | `assumed` | not stated | `unreviewed` |  |
| `t6-sc-3b-r1` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC three-branch R1 | `R1 = 0.35 Ω` | 0.35 | `Ω` | `assumed` | not stated | `unreviewed` |  |
| `t6-sc-3b-c1` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC three-branch C1 | `C1 = 25 F` | 25 | `F` | `assumed` | not stated | `unreviewed` |  |
| `t6-sc-3b-r2` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC three-branch R2 | `R2 = 2.5 Ω` | 2.5 | `Ω` | `assumed` | not stated | `unreviewed` |  |
| `t6-sc-3b-c2` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC three-branch C2 | `C2 = 20 F` | 20 | `F` | `assumed` | not stated | `unreviewed` |  |
| `t6-sc-3b-rl` | 27 / 26 | Table 6 | SC bank (48 V / 165 F) | SC three-branch RL | `RL = 9.2 kΩ` | 9.2 | `kΩ` | `assumed` | not stated | `unreviewed` |  |
| `t6-ems-eta-conv` | 27 / 26 | Table 6 | Converter and EMS | Converter efficiency ηconv | `ηconv = 0.95` | 0.95 | `dimensionless` | `assumed` | not stated | `unreviewed` |  |
| `t6-ems-tau-f` | 27 / 26 | Table 6 | Converter and EMS | EMS low-pass filter time constant τf | `τf = 60 s` | 60 | `s` | `assumed` | not stated | `unreviewed` |  |
| `t6-ems-reserve-ramp` | 27 / 26 | Table 6 | Converter and EMS | EMS SC reserve ramp | `40 V / 46 V` | null | `V` | `assumed` | not stated | `unreviewed` | Two-threshold ramp window (40 V to 46 V). |

---

## 2. Cross-Check Against Handoff Numbers (Report Only)

| Handoff Item | Result | Location | Raw Printed Text / Note |
| --- | --- | --- | --- |
| payload 630 kg | **MATCH** | PDF p22 (printed p21), Table 2 | `Q = 630 kg` |
| empty car 900 kg | **MATCH** | PDF p23 (printed p22), Table 2 | `mc = 900 kg` |
| balance factor 45% | **MATCH** | PDF p23 (printed p22), Table 2 | `balance factor β = 0.45` (fraction notation for 45%) |
| counterweight mass 1183.5 kg | **MATCH** | PDF p23 (printed p22), Table 2 | `mw = mc + β Q = 1,183.5 kg` |
| roping 2:1 | **MATCH** | PDF p22 (printed p21), Table 2 | `2:1` |
| speed 0.80 m/s | **MATCH** | PDF p22 (printed p21), Table 2 | `0.80 m/s` (also `0.8 m/s` on PDF p23 Trip profile) |
| trip distance 10 m | **MATCH** | PDF p23 (printed p22), Table 2 | `10 m` |
| 2.5 s accel / 8 m cruise / 2.5 s decel | **MATCH** | PDF p23 (printed p22), Table 2 | `2.5 s acceleration, 8 m at 0.8 m/s, 2.5 s deceleration` |
| acceleration 0.32 m/s2 | **MATCH** | PDF p23 (printed p22), Table 2 | `a = 0.32 m/s²` |
| shaft efficiency 0.85 | **MATCH** | PDF p23 (printed p22), Table 2 | `Shaft ηs = 0.85` |
| regen efficiency 0.90 | **MATCH** | PDF p23 (printed p22), Table 2 | `motor/drive regeneration ηe = 0.90` |
| aggregate 0.765 | **MATCH** | PDF p23 (printed p22), Table 2 | `ηtotal = 0.765` |
| machine point 3.5 kW / 130 N.m | **MATCH** | PDF p22 (printed p21), Table 2 | `3.5 kW and 130 N·m at the selected operating point [1]` (citation `[1]` mismatch noted below) |
| mean gross regeneration 2.002 Wh/trip | **MATCH** | PDF p22 (printed p21), Table 1 | `2.002 Wh` (`Mean per one-way trip`) |
| stored 1.826 Wh | **MATCH** | PDF p22 (printed p21), Table 1 | `1.826 Wh` (`Mean per one-way trip`) |
| returned 1.665 Wh | **MATCH** | PDF p22 (printed p21), Table 1 | `1.665 Wh` (`Mean per one-way trip`) |
| 303.9 kWh/yr | **MATCH** | PDF p22 (printed p21), Table 1; PDF p25 (printed p24), Table 5 | `303.9 kWh/year` (Table 1); `303.9` (`Returned (kWh/y)` at 500 trips/day, Table 5) |
| 48.7% | **MATCH** | PDF p22 (printed p21), Table 1; PDF p25 (printed p24), Table 5 | `48.7 %` |
| peak regen power about 2.6 kW | **NOT FOUND IN SCOPE** | Not in Tables 1, 2, 4, 5, 6 or Section 5.3.1 | Outside Stage 2B scope (appears in Section 5.2.1 prose on PDF p25 / printed p24) |
| 13S NMC 48 V 80 Ah | **MATCH** | PDF p26 (printed p25), Sec. 5.3.1; PDF p27 (printed p26), Table 6 | `13S NMC Li-ion pack (nominal 48 V, 80 Ah)` / `13S NMC, nominal 48 V; Q = 80 Ah` |
| 48 V / 165 F supercapacitor | **MATCH** | PDF p26 (printed p25), Sec. 5.3.1; PDF p27 (printed p26), Table 6 | `48 V / 165 F supercapacitor (SC) bank` / `SC bank (48 V / 165 F)` |
| 60 s filter | **MATCH** | PDF p27 (printed p26), Table 6 | `τf = 60 s` (in Table 6 & Sec. 5.3.4, not Sec. 5.3.1) |
| 40-46 V reserve ramp | **MATCH** | PDF p27 (printed p26), Table 6 | `reserve ramp 40 V / 46 V` (in Table 6 & Sec. 5.3.4, not Sec. 5.3.1) |
| load fractions 0/25/45/75/100% | **MATCH** | PDF p23 (printed p22), Table 2 | `Five loads (0, 25, 45, 75, 100 % of Q) × two directions, equally weighted` |
| 500 trips/day | **MATCH** | PDF p22 (printed p21), Table 1; PDF p25 (printed p24), Table 5 | `At 500 trips/day, 365 days/year` / `500` |
| 365 days/year | **MATCH** | PDF p22 (printed p21), Table 1; PDF p25 (printed p24), Table 5 | `365 days/year` / `365 operating days/year` |

### Open Questions for a Human Decision

1. **Peak regenerative power (`~2.6 kW`):** Not present in Tables 1, 2, 4, 5, 6 or Section 5.3.1 (flagged `NOT FOUND IN SCOPE`); appears in Section 5.2.1 prose on PDF p25 (printed p24). Confirm whether prose extraction should be scoped in a later pass.
2. **Table 2 citation mismatch (`[1]` vs `[34]`/`[35]`):** Table 2 (PDF p22) cites `[1]` for the Alberto Sassi G-180 T3 operating point (`3.5 kW`, `130 N·m`), whereas Reference `[1]` (PDF p42) is Cao et al. (2016) and the Alberto Sassi Catalogue is `[34]` (PDF p44, cited as `[35]` in Section 5 intro). Confirm authoritative OEM datasheet before verification.
3. **Table 1 compound cell (`303.9 of 624.4 kWh/year`):** Recorded as `AMBIGUOUS` (`value_numeric = null`) because two values share one cell; confirm mapping to separate returned/baseline records in Table 5.
4. **Table 5 rounding discrepancy (200 trips/day row):** `249.7 - 121.6 = 128.1`, while the table prints `128.2 kWh/y`. Retained verbatim as printed (`128.2`).
5. **Missing engineering basis metadata:** Table 2 does not state whether `3.5 kW` is shaft output or electrical input, and Table 6 / Section 5.3.1 do not state whether `80 Ah` is nameplate or usable capacity.

---

## 3. Energy Boundary Labels

| Location | Energy Quantity | Attached Boundary | Exact Text / Phrase (< 20 words) |
| --- | --- | --- | --- |
| Table 1 (PDF p22) | Gross regenerated energy at the DC link (`2.002 Wh`, `365.4 kWh/year`) | **drive DC link** | `Gross regenerated energy at the DC link` |
| Table 1 (PDF p22) | Energy stored in the battery (`1.826 Wh`, `333.2 kWh/year`, `0.913 kWh/day`) | **unclear** | `Energy stored in the battery` |
| Table 1 (PDF p22) | Energy returned to the drive from storage (`1.665 Wh`, `303.9 kWh/year`) | **unclear** | `Energy returned to the drive from storage` |
| Table 1 (PDF p22) | Grid saving of the traction drive (`48.7 %`, `303.9 of 624.4 kWh/year`) | **unclear** | `Grid saving of the traction drive` |
| Table 5 (PDF p25) | Baseline draw (`249.7`, `624.4`, `999.0 kWh/y`) | **drive DC link** | `Annual energy balance of the traction drive at the DC link` |
| Table 5 (PDF p25) | Gross regen. (`146.2`, `365.4`, `584.6 kWh/y`) | **drive DC link** | `Annual energy balance of the traction drive at the DC link` |
| Table 5 (PDF p25) | Stored (`133.3`, `333.2`, `533.2 kWh/y`) | **unclear** | `Stored (kWh/y)` inside DC-link table; terminals vs internal energy not stated |
| Table 5 (PDF p25) | Returned (`121.6`, `303.9`, `486.3 kWh/y`) | **drive DC link** | `Annual energy balance of the traction drive at the DC link` |
| Table 5 (PDF p25) | Grid with recovery (`128.2`, `320.5`, `512.7 kWh/y`) | **drive DC link** | `Annual energy balance of the traction drive at the DC link` |
| Table 5 (PDF p25) | Saving (`48.7 %` across all rows) | **drive DC link** | `Annual energy balance of the traction drive at the DC link` |

---

## 4. Correction to Stage 2A

In `project_manifests/final_report_locator_map.md` (Stage 2A), figures (**Figs. 1, 2, 3, 11** and other embedded figures) were labeled `partly legible`. Because those figures were **not** rendered or visually inspected, their legibility label should read **`not visually inspected`**, not `partly legible`. (`final_report_locator_map.md` was left unmodified in Stage 2B per the no-edit rule.)
