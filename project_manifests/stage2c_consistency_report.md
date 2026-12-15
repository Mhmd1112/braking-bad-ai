# Stage 2C — Arithmetic Consistency Audit & Boundary Summary

- **Source file:** `project_sources/Full Report/final report.pdf` (`sha256`: `262e97cf805a6294a0dc2433808ba55c758a5787c11c21ebef33c1bfae9b223f`)
- **Inputs:** `project_manifests/stage2b_case_study_candidates.json` and `project_manifests/stage2c_extra_candidates.json`.
- **Scope notice:** Pure recomputation from printed values (report only; no values modified, rounded, promoted, or written into Data Contract V1.1 or SourceCatalog).

---

## 1. Arithmetic Consistency Checks (1–9)

| # | Check | Inputs (`candidate_id` + raw) | Formula | Recomputed | Printed | Result | Relative Diff |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Counterweight mass | `t2-empty-car-mass` (`mc = 900 kg`), `t2-balance-factor` (`β = 0.45`), `t2-payload` (`Q = 630 kg`) | `mc + β * Q` | `1183.5 kg` | `1183.5 kg` (`t2-counterweight-mass`) | PASS | +0.0000% |
| 2a | Acceleration | `t2-speed` (`0.80 m/s`), `t2-accel-duration` (`2.5 s`) | `v / t_accel` | `0.3200 m/s²` | `0.32 m/s²` (`t2-acceleration`) | PASS | +0.0000% |
| 2b | Trip distance | `t2-speed` (`0.80 m/s`), `t2-accel-duration` (`2.5 s`), `t2-cruise-distance` (`8 m`) | `2 * (0.5 * v * t_accel) + d_cruise` | `10.00 m` | `10 m` (`t2-trip-distance`) | PASS | +0.0000% |
| 3 | Aggregate efficiency | `t2-eff-shaft` (`0.85`), `t2-eff-regen` (`0.90`) | `ηs * ηe` | `0.7650` | `0.765` (`t2-eff-total`) | PASS | +0.0000% |
| 4 | Annual returned energy | `t1-returned-trip` (`1.665 Wh`), `t1-trips-per-day-header` (`500`), `t1-days-per-year-header` (`365`) | `1.665 * 500 * 365 / 1000` | `303.8625 kWh/year` | `303.9 kWh/year` (`t1-returned-annual`) | PASS (rounding) | -0.0123% |
| 5 | Annual gross regeneration | `t1-gross-regen-trip` (`2.002 Wh`), `t1-trips-per-day-header` (`500`), `t1-days-per-year-header` (`365`) | `2.002 * 500 * 365 / 1000` | `365.3650 kWh/year` | `365.4 kWh/year` (`t1-gross-regen-annual`) | PASS (rounding) | -0.0096% |
| 6 | Saving ratio (500 trips/day) | `t1-returned-annual` (`303.9 kWh/year`), `t5-500-baseline` (`624.4 kWh/y`) | `(303.9 / 624.4) * 100` | `48.6707 %` | `48.7 %` (`t1-saving-pct`) | PASS (rounding) | -0.0601% |
| 7a | Stored / gross ratio (per trip & annual) | `t1-stored-trip` (`1.826`), `t1-gross-regen-trip` (`2.002`); `t1-stored-annual` (`333.2`), `t1-gross-regen-annual` (`365.4`); Table 4 `s2c-t4-dcdc` (`0.95`) × `s2c-t4-battery` (`0.96`) = `s2c-t4-oneway` (`0.912`) | `1.826 / 2.002` and `333.2 / 365.4` vs `ηin = 0.95 * 0.96 = 0.912` | trip `0.912088`, year `0.911877` | `0.912` (`s2c-t4-oneway`) | PASS (rounding) | trip +0.0096%, year -0.0134% |
| 7b | Returned / stored ratio (per trip & annual) | `t1-returned-trip` (`1.665`), `t1-stored-trip` (`1.826`); `t1-returned-annual` (`303.9`), `t1-stored-annual` (`333.2`); Table 4 `s2c-t4-oneway` (`0.912`) | `1.665 / 1.826` and `303.9 / 333.2` vs `ηout = 0.95 * 0.96 = 0.912` | trip `0.911829`, year `0.912065` | `0.912` (`s2c-t4-oneway`) | PASS (rounding) | trip -0.0187%, year +0.0071% |
| 7c | Returned / gross round-trip ratio (per trip & annual) | `t1-returned-trip` (`1.665`) / `t1-gross-regen-trip` (`2.002`); `t1-returned-annual` (`303.9`) / `t1-gross-regen-annual` (`365.4`); Table 4 `s2c-t4-roundtrip` (`0.832` = `0.912 * 0.912` = `0.831744`) | `1.665 / 2.002` and `303.9 / 365.4` vs `ηrt = 0.832` | trip `0.831668`, year `0.831691` | `0.832` (`s2c-t4-roundtrip`) | PASS (rounding) | trip -0.0399%, year -0.0371% |
| 8a | Table 5 internal difference (200 trips/day) | `t5-200-baseline` (`249.7`), `t5-200-returned` (`121.6`) | `Baseline draw - Returned` | `128.1 kWh/y` | `128.2 kWh/y` (`t5-200-grid-recovery`) | FAIL (0.1 kWh/y rounding diff) | -0.0780% |
| 8b | Table 5 internal difference (500 trips/day) | `t5-500-baseline` (`624.4`), `t5-500-returned` (`303.9`) | `Baseline draw - Returned` | `320.5 kWh/y` | `320.5 kWh/y` (`t5-500-grid-recovery`) | PASS | +0.0000% |
| 8c | Table 5 internal difference (800 trips/day) | `t5-800-baseline` (`999.0`), `t5-800-returned` (`486.3`) | `Baseline draw - Returned` | `512.7 kWh/y` | `512.7 kWh/y` (`t5-800-grid-recovery`) | PASS | +0.0000% |
| 8d | Daily stored energy vs 333.2 / 365 | `t1-stored-annual` (`333.2 kWh/year`), `t1-days-per-year-header` (`365`) | `333.2 / 365` (note: `1.826 * 500 / 1000 = 0.9130`) | `0.912877 kWh/day` | `0.913 kWh/day` (`t1-stored-daily`) | PASS (rounding) | -0.0135% |
| 9 | Mean gross regeneration from load/direction grid | Requires individual load/direction values from Table 3 (PDF p24) | Mean of 10 load/direction cases | n/a | `2.002 Wh` (`t1-gross-regen-trip`) | NOT CHECKABLE | Table 3 is out of scope |

### Table 4 Efficiency Link Explanation (Check 7)
- **Row 1 × Row 2 → Row 3:** `Bidirectional DC-DC converter, each direction` (`0.95`) × `Battery charge or discharge, each direction` (`0.96`) = `0.912` (`Charge path ηin = discharge path ηout`).
- **`stored / gross`:** Explained directly by `ηin = 0.912` (`2.002 × 0.912 = 1.825824 Wh`, printed `1.826 Wh`; `365.4 × 0.912 = 333.2448 kWh/y`, printed `333.2 kWh/y`).
- **`returned / stored`:** Explained directly by `ηout = 0.912` (`1.826 × 0.912 = 1.665312 Wh`, printed `1.665 Wh`; `333.2 × 0.912 = 303.8784 kWh/y`, printed `303.9 kWh/y`).
- **Row 3 × Row 3 → Row 4:** `0.912 × 0.912 = 0.831744` (printed `0.832`, `Storage round trip ηrt = ηin·ηout`), which explains `returned / gross` (`1.665 / 2.002 = 0.831668`).

---

## 2. Energy Boundary Summary (Step 3)

| Energy Quantity | Wording Given by Report | PDF Page | Clarified by Section 8.3 (PDF p41)? | Disposition |
| --- | --- | --- | --- | --- |
| **Gross regeneration** (`2.002 Wh`, `365.4 kWh/year`) | `"Gross regenerated energy at the DC link"` (Table 1); `"at the DC link"` (Table 5) | 22, 25 | Yes — Eq. (122) integrates positive DC-link power; `"This distinction prevents DC-link recovered energy being reported as stored energy"` (PDF p41) | Clear as DC-link modeled quantity (not measured) |
| **Stored energy** (`1.826 Wh`, `333.2 kWh/year`, `0.913 kWh/day`) | `"Energy stored in the battery"` (Table 1); `"Stored (kWh/y)"` in DC-link table (Table 5) | 22, 25 | Partially — Section 8.3 defines storage-port integration (`"the energy actually accepted by storage is measured separately at the storage port"`, PDF p41), whereas Table 1/5 multiply DC-link energy by assumed converter × battery factors (`0.95 × 0.96`) without separating storage terminals from internal chemical energy | **needs engineer decision** (storage port vs. internal stored energy change) |
| **Returned energy** (`1.665 Wh`, `303.9 kWh/year`) | `"Energy returned to the drive from storage"` (Table 1); `"at the DC link"` (Table 5); `"replaces part of that demand one-for-one at the DC link"` (Sec. 5.2.2) | 22, 25 | Partially — Section 8.3 addresses charging (`E_regen,DC` vs `E_stored`) only, not discharge/return metering | **needs engineer decision** (DC-link return boundary & discharge sign convention) |
| **Baseline draw** (`624.4 kWh/year` at 500 trips/day) | `"Baseline draw (kWh/y)"` in `"Annual energy balance of the traction drive at the DC link"` (Table 5) | 25 | No — Section 8.3 does not define baseline traction or auxiliary/standby metering | **needs engineer decision** (DC-link traction-only vs. AC supply / whole-elevator baseline) |
| **Saving** (`48.7 %`, `303.9 of 624.4 kWh/year`) | `"Grid saving of the traction drive"` (Table 1); `"The percentage refers to the energy the traction drive needs to move the car."` (Sec. 5.2.2, PDF p26) | 22, 25, 26 | No — Table 1 calls it "Grid saving" while Table 5 and Sec. 5.2.2 restrict it to traction-drive DC-link draw (excluding rectifier losses, standby, doors, lighting, ventilation, controls) | **needs engineer decision** (do not report as utility-meter or whole-building saving) |
