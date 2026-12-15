# Stage 2D — Independent Recomputation Report (Table 3 Gross Regeneration)

- **Source file:** `project_sources/Full Report/final report.pdf` (`sha256`: `262e97cf805a6294a0dc2433808ba55c758a5787c11c21ebef33c1bfae9b223f`)
- **Inputs used (exact printed values, untuned):** `Q = 630 kg`, `mc = 900 kg`, `β = 0.45`, `mw = 1,183.5 kg`, `v = 0.80 m/s`, `a = 0.32 m/s²`, `t_acc = 2.5 s` (`1.0 m`), `cruise = 8.0 m`, `t_dec = 2.5 s` (`1.0 m`), `h = 10.0 m`, `g = 9.81 m/s²` (PDF p23), `ηs = 0.85`, `ηe = 0.90`, `ηtotal = 0.765`.
- **Scope notice:** Standalone analytical verification report only. No values were written to Data Contract V1.1, SourceCatalog, or any parameter record, and nothing was promoted.

---

## 1. Roping-Ratio Treatment (2:1)

- **Report Stated 3-Phase Model (Eqs. 86–95, PDF p23):** Does **not** apply a 2:1 roping factor to translational force or mass (`Meq = mc + mw + mL`, `Fm = Meq*a + Δm*g`, `Pm = Fm*v` at car speed `v`). Rotor/sheave rotational inertia and rope friction are explicitly excluded on PDF p22.
- **Alternative A (Potential Energy Only):** Uses car-side unbalanced mass `Δm` over the `10 m` car travel distance (`2:1` roping cancels in ideal mechanical work `F*h` at car level; no rotational/sheave factor applied).
- **Alternative B (Alternative A + Deceleration Kinetic Energy):** Uses the same translational `Meq = mc + mw + mL` at car speed `v = 0.80 m/s` (no 2:1 roping adjustment or rotational inertia).

---

## 2. Per-Case Recomputation Tables (10 Load / Direction Cases)

### Method 0 — Report's Explicitly Stated 3-Phase Model (Eqs. 86–95, PDF p23)

Integrates `PDC,regen = ηtotal * max(0, -Pm)` across acceleration (`1 m`), cruise (`8 m`), and deceleration (`1 m`, Eq. 94–95).

| Load | Δm (kg) | Direction | Regenerating? | Recomputed (Wh) | Printed Table 3 (Wh) | Diff (Wh) |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| 0% | -283.5 | Up | yes | 5.9099 | 5.910 | -0.0001 |
| 0% | -283.5 | Down | no | 0.0000 | 0.000 | +0.0000 |
| 25% | -126.0 | Up | yes | 2.6266 | 2.627 | -0.0004 |
| 25% | -126.0 | Down | no | 0.0000 | 0.000 | +0.0000 |
| 45% | +0.0 | Up | yes | 0.1610 | 0.161 | -0.0000 |
| 45% | +0.0 | Down | yes | 0.1610 | 0.161 | -0.0000 |
| 75% | +189.0 | Up | no | 0.0000 | 0.000 | +0.0000 |
| 75% | +189.0 | Down | yes | 3.9399 | 3.940 | -0.0001 |
| 100% | +346.5 | Up | no | 0.0000 | 0.000 | +0.0000 |
| 100% | +346.5 | Down | yes | 7.2232 | 7.223 | +0.0002 |

### Alternative A — Potential Energy Only Over 10 m (`ηtotal * max(0, -s * Δm * g * 10) / 3600`)

| Load | Δm (kg) | Direction | Regenerating? | Recomputed (Wh) | Printed Table 3 (Wh) | Diff (Wh) |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| 0% | -283.5 | Up | yes | 5.9099 | 5.910 | -0.0001 |
| 0% | -283.5 | Down | no | 0.0000 | 0.000 | +0.0000 |
| 25% | -126.0 | Up | yes | 2.6266 | 2.627 | -0.0004 |
| 25% | -126.0 | Down | no | 0.0000 | 0.000 | +0.0000 |
| 45% | +0.0 | Up | no | 0.0000 | 0.161 | -0.1610 |
| 45% | +0.0 | Down | no | 0.0000 | 0.161 | -0.1610 |
| 75% | +189.0 | Up | no | 0.0000 | 0.000 | +0.0000 |
| 75% | +189.0 | Down | yes | 3.9399 | 3.940 | -0.0001 |
| 100% | +346.5 | Up | no | 0.0000 | 0.000 | +0.0000 |
| 100% | +346.5 | Down | yes | 7.2232 | 7.223 | +0.0002 |

### Alternative B — Alternative A + Decelerating Kinetic Energy (`+ ηtotal * 0.5 * Meq * v² / 3600` without Accel KE Offset)

| Load | Δm (kg) | Direction | Regenerating? | Recomputed (Wh) | Printed Table 3 (Wh) | Diff (Wh) |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| 0% | -283.5 | Up | yes | 6.0516 | 5.910 | +0.1416 |
| 0% | -283.5 | Down | no | 0.0000 | 0.000 | +0.0000 |
| 25% | -126.0 | Up | yes | 2.7790 | 2.627 | +0.1520 |
| 25% | -126.0 | Down | no | 0.0000 | 0.000 | +0.0000 |
| 45% | +0.0 | Up | yes | 0.1610 | 0.161 | -0.0000 |
| 45% | +0.0 | Down | yes | 0.1610 | 0.161 | -0.0000 |
| 75% | +189.0 | Up | no | 0.0000 | 0.000 | +0.0000 |
| 75% | +189.0 | Down | yes | 4.1137 | 3.940 | +0.1737 |
| 100% | +346.5 | Up | no | 0.0000 | 0.000 | +0.0000 |
| 100% | +346.5 | Down | yes | 7.4077 | 7.223 | +0.1847 |

---

## 3. Equal-Weight Mean Comparison (vs. Printed 2.002 Wh)

| Quantity / Method | Equal-Weight Mean (Wh) | Printed Mean (Wh) | Abs Diff (Wh) | Rel Diff |
| --- | ---: | ---: | ---: | ---: |
| Equal-weight mean of printed Table 3 values | `2.0022` | `2.002` | `+0.0002` | `+0.0100%` |
| **Report Stated 3-Phase Model (Eqs. 86–95)** | `2.0022` | `2.002` | `+0.0002` | `+0.0081%` |
| **Alternative A (PE over 10 m only)** | `1.9700` | `2.002` | `-0.0320` | `-1.5999%` |
| **Alternative B (Alt A + decel KE, no accel offset)** | `2.0674` | `2.002` | `+0.0654` | `+3.2668%` |

---

## 4. Verdicts per Method

- **Report Stated 3-Phase Model (Eqs. 86–95):** **reproduces printed values within 0.01%** (exact to all 3 printed decimal places on every one of the 10 cases; max per-case abs diff `0.0004 Wh`, mean `2.0022 Wh` vs printed `2.002 Wh`, rel diff `+0.0081%`).
- **Alternative A (PE only):** **does not reproduce** all 10 cases — matches the 4 overhauling cases (`0% Up`, `25% Up`, `75% Down`, `100% Down`) to 3 decimal places, but yields `0.000 Wh` instead of `0.161 Wh` on the 2 balanced (`45%`) cases (mean `1.9700 Wh`, rel diff `-1.5999%`).
- **Alternative B (PE + decel KE without accel offset):** **does not reproduce** — matches the 2 balanced (`45%`) cases (`0.161 Wh`), but over-predicts all 4 overhauling cases by `+0.142` to `+0.185 Wh` because it adds deceleration kinetic energy without subtracting the equal kinetic energy absorbed during acceleration (mean `2.0674 Wh`, rel diff `+3.2668%`).

---

## 5. What Is Missing to Make the Model Physically & Engineering-Reproducible

Although the report's simplified translational arithmetic (Eqs. 86–95) is internally reproducible from its printed assumptions, the following evidence is still missing before this model can represent a real elevator:
1. **Actual physical elevator & drive verification:** Verified as-built car mass, counterweight mass (weighed), roping geometry (2:1 sheave/rope speed mapping), rotor/sheave rotational inertias (`J_rotor`, `J_sheave`), and guide/bearing friction.
2. **OEM equipment & efficiency maps:** Exact Alberto Sassi G-180 T3 and Altivar 71 part numbers, datasheets, and separate motoring vs. generating efficiency maps (replacing the single assumed constant `ηtotal = 0.765` used in both directions).
3. **Measured motion & traffic profiles:** Synchronized trip logs (direction, payload, speed, jerk, acceleration, stopping profile, daily trip distribution) replacing the synthetic 10-case equal-weight grid.
4. **Measured electrical boundaries:** Synchronized DC-link, storage-port, braking-resistor, and AC utility-meter measurements with instrument calibration and uncertainty budgets.
5. **Original simulation source code & datasets:** The repository does not contain the MATLAB/Simscape scripts or raw output datasets behind Sections 5.1–5.4.
