# G-180 T3 Report Model Walkthrough (Stage 4B — Document Only)

- **Sources used:** `engineering/case_study/g180_t3_report_model.py`, `project_manifests/stage2d_recomputation_report.md`, and `project_manifests/stage2d_table3_candidates.json`.
- **Scope notice:** Walkthrough of the case-study-only reproduction equations (`Eqs. 86–95`). Nothing here validates physical elevator performance, resolves any item in `ENGINEER_DECISION_LOG.md`, or promotes any value to measured or approved evidence.

---

## 1. Implemented Equations, Units, and Printed Case-Study Inputs

### Printed Case-Study Inputs (`G180_T3_REPORTED_INPUTS`, for reference reproduction only)

| Symbol | Field Name | Value | Unit |
| --- | --- | ---: | --- |
| $Q$ | `rated_payload_kg` | `630.0` | `kg` |
| $m_c$ | `empty_car_mass_kg` | `900.0` | `kg` |
| $\beta$ | `balance_factor` | `0.45` | dimensionless |
| $v$ | `rated_speed_m_s` | `0.80` | `m/s` |
| $t_{\text{accel}}$ | `accel_time_s` | `2.5` | `s` |
| $d_{\text{cruise}}$ | `cruise_distance_m` | `8.0` | `m` |
| $\eta_s$ | `shaft_efficiency` | `0.85` | dimensionless |
| $\eta_e$ | `regen_efficiency` | `0.90` | dimensionless |
| $g$ | `gravity_m_s2` | `9.81` | `m/s²` |

Derived constants from these inputs:
- Counterweight mass: $m_w = m_c + \beta Q = 900.0 + 0.45 \times 630.0 = 1{,}183.5\ \text{kg}$
- Constant acceleration magnitude: $a = \dfrac{v}{t_{\text{accel}}} = \dfrac{0.80}{2.5} = 0.32\ \text{m/s}^2$
- Symmetric ramp distance (accel and decel): $d_{\text{ramp}} = \dfrac{1}{2} v \, t_{\text{accel}} = 0.5 \times 0.80 \times 2.5 = 1.0\ \text{m}$ (total trip $1.0 + 8.0 + 1.0 = 10.0\ \text{m}$)
- Aggregate efficiency: $\eta_{\text{total}} = \eta_s \eta_e = 0.85 \times 0.90 = 0.765$

### Per-Case Equations (`compute_trip_gross_regen`)

For load fraction $f \in [0, 1]$ and direction sign $s = +1$ (`up`) or $s = -1$ (`down`):

$$m_L = f Q \quad [\text{kg}], \qquad \Delta m = m_L - \beta Q \quad [\text{kg}], \qquad M_{\text{eq}} = m_c + m_w + m_L \quad [\text{kg}]$$

$$F_g = s \, \Delta m \, g \quad [\text{N}]$$

$$E_{\text{accel}} = \frac{\eta_{\text{total}}}{3600} \max\!\big(0,\ -(F_g + M_{\text{eq}} a)\, d_{\text{ramp}}\big) \quad [\text{Wh}]$$

$$E_{\text{cruise}} = \frac{\eta_{\text{total}}}{3600} \max\!\big(0,\ -F_g \, d_{\text{cruise}}\big) \quad [\text{Wh}]$$

$$E_{\text{decel}} = \frac{\eta_{\text{total}}}{3600} \max\!\big(0,\ \tfrac{1}{2} M_{\text{eq}} v^2 - F_g \, d_{\text{ramp}}\big) \quad [\text{Wh}]$$

$$E_{\text{gross}} = E_{\text{accel}} + E_{\text{cruise}} + E_{\text{decel}} \quad [\text{Wh}]$$

---

## 2. Hand-Calculation Walkthrough Tables

### Case 1 — `(0% load, up)` ($f = 0.00$, $s = +1$)

- $m_L = 0.0\ \text{kg}$, $\Delta m = -283.5\ \text{kg}$, $M_{\text{eq}} = 900.0 + 1{,}183.5 + 0.0 = 2{,}083.5\ \text{kg}$
- $F_g = (+1)(-283.5)(9.81) = -2{,}781.135\ \text{N}$
- $M_{\text{eq}} a = 2{,}083.5 \times 0.32 = 666.72\ \text{N}$, and $\tfrac{1}{2} M_{\text{eq}} v^2 = 0.5 \times 2{,}083.5 \times 0.80^2 = 666.72\ \text{J}$

| Phase | Raw Mechanical Energy Term (J) | Clipped Regenerable Energy (J) | DC-Link Regen Energy (Wh) |
| --- | --- | ---: | ---: |
| **Acceleration (`1.0 m`)** | $-(-2{,}781.135 + 666.72) \times 1.0 = +2{,}114.415$ | `2,114.415` | `0.449313` |
| **Cruise (`8.0 m`)** | $-(-2{,}781.135) \times 8.0 = +22{,}249.080$ | `22,249.080` | `4.727930` |
| **Deceleration (`1.0 m`)** | $666.72 - (-2{,}781.135) \times 1.0 = +3{,}447.855$ | `3,447.855` | `0.732669` |
| **Sum ($E_{\text{gross}}$)** | — | `27,811.350` | **`5.909912`** |
| **Printed Table 3 value** | — | — | **`5.910`** (diff `-0.000088 Wh`) |

### Case 2 — `(45% load, up)` ($f = 0.45$, $s = +1$)

- $m_L = 0.45 \times 630.0 = 283.5\ \text{kg}$, $\Delta m = 283.5 - 283.5 = 0.0\ \text{kg}$, $M_{\text{eq}} = 900.0 + 1{,}183.5 + 283.5 = 2{,}367.0\ \text{kg}$
- $F_g = 0.0\ \text{N}$
- $M_{\text{eq}} a = 2{,}367.0 \times 0.32 = 757.44\ \text{N}$, and $\tfrac{1}{2} M_{\text{eq}} v^2 = 0.5 \times 2{,}367.0 \times 0.80^2 = 757.44\ \text{J}$

| Phase | Raw Mechanical Energy Term (J) | Clipped Regenerable Energy (J) | DC-Link Regen Energy (Wh) |
| --- | --- | ---: | ---: |
| **Acceleration (`1.0 m`)** | $-(0.0 + 757.44) \times 1.0 = -757.440$ (motoring) | `0.000` | `0.000000` |
| **Cruise (`8.0 m`)** | $-(0.0) \times 8.0 = 0.000$ | `0.000` | `0.000000` |
| **Deceleration (`1.0 m`)** | $757.44 - 0.0 = +757.440$ | `757.440` | `0.160956` |
| **Sum ($E_{\text{gross}}$)** | — | `757.440` | **`0.160956`** |
| **Printed Table 3 value** | — | — | **`0.161`** (diff `-0.000044 Wh`) |

---

## 3. Observations for the Engineer

These are factual observations from the implemented equations and questions for engineering review — not error claims or design recommendations:

1. **Per-phase `max(0, .)` clipping (no netting across phases):**
   - Each trip phase (`accel`, `cruise`, `decel`) is clipped independently with `max(0, .)` rather than netted over the full trip.
   - In the balanced `45%` cases, the car draws energy to accelerate (`757.44 J` mechanical, clipped to `0 Wh` in `E_accel`) and then returns `0.161 Wh` during deceleration (`E_decel`), whereas in the four overhauling cases (`0% up`, `25% up`, `75% down`, `100% down`) all three phases are regenerating so the `-0.5 * M_eq * v²` acceleration term and `+0.5 * M_eq * v²` deceleration term cancel exactly in `E_gross`.
   - *Question for engineer:* Is per-phase gross regeneration at the DC link (with no low-speed cutoff) the intended definition for balanced-trip accounting, or should low-speed stator/brake cutoff losses be required before reporting balanced-trip recovery?
2. **`2:1` roping ratio absent from all equations:**
   - Although the case study states `2:1` roping, no `2:1` factor appears in $M_{\text{eq}}$, $F_g$, $a$, or $E_{\text{gross}}$; all equations operate strictly on translational car/counterweight/payload mass at car speed $v$.
   - *Question for engineer:* How should `2:1` roping (rope speed, sheave speed, and motor torque/inertia reflection) be incorporated when moving beyond this simplified translational-mass reproduction?
3. **Uniform aggregate efficiency (`0.765`) across all regenerated energy:**
   - The constant factor $\eta_{\text{total}} = 0.85 \times 0.90 = 0.765$ multiplies every regenerating phase equally regardless of load, speed, torque, or deceleration ramp.
   - *Question for engineer:* Under what operating-point ranges (especially low-speed stopping and partial loads) is a constant aggregate factor acceptable, versus requiring speed/load-dependent motor and drive loss maps?
4. **Absence of friction and rotational inertia:**
   - Guide-rail friction, rope/sheave bending losses, bearing losses, and rotational inertias ($J_{\text{rotor}}$, $J_{\text{sheave}}$) do not appear in `Eqs. 86–95`.
   - *Question for engineer:* Which mechanical loss and rotational-inertia terms are material enough to require explicit measurement or OEM data before Stage 4 general modeling?

---

## 4. Proposed Addendum Text for DL-03 (For Human Paste Only — Not Applied)

> **Proposed addendum for `DL-03` in `project_manifests/ENGINEER_DECISION_LOG.md`:**
> - **Walkthrough note (Stage 4B):** Per-phase evaluation of `Eqs. 86–95` confirms that in the `45%` balanced cases (`Δm = 0`), `E_accel = 0.000 Wh` (motoring phase clipped by `max(0, .)`), `E_cruise = 0.000 Wh`, and `E_decel = 0.765 × 0.5 × 2,367.0 × 0.80² / 3600 = 0.160956 Wh` (printed `0.161 Wh`). Because phases are clipped rather than netted and no friction, rotational inertia, or low-speed cutoff is modeled, an engineer decision is needed on whether this `0.161 Wh` term should be retained as an idealized upper bound or excluded until low-speed stopping losses are characterized.
