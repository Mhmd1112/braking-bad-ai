# Stage 2H — General Methodology Text-Layer Survey (`Braking_Bad_Methodology & Problem Formulation.pdf`)

- **Source file:** `project_sources/Math Model/Braking_Bad_Methodology & Problem Formulation.pdf`
- **SHA-256 (verified):** `29066c67d96d94e5731065b088f0059bed221ef94e28babb0e8e19ae266e5385`
- **Scope:** `general_methodology` (kept strictly separate from the G-180 T3 case study).
- **Extraction method:** `pypdf` text layer only (PDF page 1 had `0` chars and was skipped without OCR; PDF pages 2–13 had native text).
- **Review status:** `unreviewed` (nothing written to Data Contract V1.1 or SourceCatalog; nothing promoted or resolved).

---

## 1. Page Map (13 PDF Pages)

| PDF Page | Printed Page | Section / Heading | Content Type |
| ---: | --- | --- | --- |
| 1 | none | Cover / Page 1 (no text layer) | no usable text layer (0 chars; skipped, no OCR) |
| 2 | 1 | 1. Elevator Dynamics & Kinematic Modeling (1.1, 1.2, 1.2.1–1.2.2) | nomenclature table (Table 1), prose, kinematic equations (1)–(4) |
| 3 | 2 | 1.2.3; 1.3 Static Force; 1.4 Unified Motor Torque Model (1.4.1–1.4.4) | kinematic/force/inertia/torque/power equations (5)–(13), sign conventions |
| 4 | 3 | 1.4.5 Efficiency; 1.5 Motor Power; 2. Regenerative Braking (2.1) | efficiency/power equations (14)–(16), induction motor d-q equations (17)–(20) |
| 5 | 4 | 2.1 (cont. IFOC & gearbox); 2.2 Inverter Mathematical Model | IFOC/gearbox/dynamics equations (21)–(24), Figure 1 caption, VSI equations (25)–(26) |
| 6 | 5 | 2.2 (cont. SVPWM & Clarke-Park); 2.3 Bidirectional DC-DC Converter | SVPWM/Clarke-Park/AC-DC equations (27)–(29), converter equations (30)–(32) |
| 7 | 6 | 2.4 Power Flow & Efficiency Relations; 2.5 Nomenclature | Figure 2 caption, efficiency equations (33)–(35), nomenclature table (Table 2, start) |
| 8 | 7 | 2.5 (cont.); 3. Regenerative Braking Power & Energy (3.1–3.3) | nomenclature table (Table 2, cont.), regeneration condition/power/energy equations (36)–(43) |
| 9 | 8 | 3.3 (cont.); 3.4 Drive Limits & Losses; 3.5 Braking Torque; 4. ESC Cell Model (4.1, 4.1.1) | limit/loss/braking equations (44)–(47), ESC intro & SOC equation (48) |
| 10 | 9 | 4.1.1 (cont.); 4.1.2 OCV & Ohmic Drop; 4.1.3 Diffusion Polarization | Coulombic/OCV/Warburg/RC-branch equations (49)–(55) |
| 11 | 10 | 4.2 Hysteresis (4.2.1); 4.3 ESC State-Space Equations | hysteresis & state-space equations (56)–(63) |
| 12 | 11 | 5. Part II: Supercapacitor Model (5.1 Core Physics; 5.2 Sizing) | series-RC, energy, state-space, and bank-scaling equations (64)–(69) |
| 13 | 12 | 5.2 (cont. SoESC); References | SoE equation (70), bibliography [1]–[15] |

---

## 2. Symbol Inventory (As Printed)

| Symbol | Raw Definition | Unit (as printed) | PDF Page | Printed Page | Location |
| --- | --- | --- | ---: | --- | --- |
| `𝑀𝑐` | Mass of the empty cabin | `kg` | 2 | 1 | Table 1 |
| `𝑚` | Passenger/payload mass in the cabin | `kg` | 2 | 1 | Table 1 |
| `𝑚rated` | Rated (nominal) load | `kg` | 2 | 1 | Table 1 |
| `𝑀cab` | Total cabin mass (cabin + payload) | `kg` | 2 | 1 | Table 1 |
| `𝑀cw` | Counterweight mass | `kg` | 2 | 1 | Table 1 |
| `𝑔` | Gravitational acceleration (9.81) | `m/s²` | 2 | 1 | Table 1 |
| `𝑎max` | Maximum acceleration/deceleration magnitude | `m/s²` | 2 | 1 | Table 1 |
| `𝑣max` | Rated (maximum) cabin speed | `m/s` | 2 | 1 | Table 1 |
| `𝑅` | Traction sheave radius | `m` | 2 | 1 | Table 1 |
| `𝑖` | Gear ratio (motor speed / sheave speed) | `–` | 2 | 1 | Table 1 |
| `𝜂𝑚` | Mechanical efficiency of the drive train | `–` | 2 | 1 | Table 1 |
| `𝐽rotor` | Motor rotor inertia | `kg·m²` | 2 | 1 | Table 1 |
| `𝐽sheave` | Traction sheave inertia | `kg·m²` | 2 | 1 | Table 1 |
| `𝐽eq` | Total equivalent inertia referred to the motor shaft | `kg·m²` | 2 | 1 | Table 1 |
| `𝑠` | Direction indicator: +1 upward, −1 downward | `–` | 2 | 1 | Table 1 |
| `𝑇ideal` | Ideal (lossless) shaft torque | `N·m` | 2 | 1 | Table 1 |
| `𝑃ideal` | Ideal (lossless) shaft power | `W` | 2 | 1 | Table 1 |
| `𝑇𝑚` | Motor torque | `N·m` | 2 | 1 | Table 1 |
| `𝜔𝑚` | Motor angular speed | `rad/s` | 2 | 1 | Table 1 |
| `𝑃𝑚` | Motor mechanical power | `W` | 2 | 1 | Table 1 |
| `𝑣𝑑𝑠, 𝑣𝑞𝑠` | Stator d-q voltages | `V` | 7 | 6 | Table 2 |
| `𝑖𝑑𝑠, 𝑖𝑞𝑠` | Stator d-q currents | `A` | 7 | 6 | Table 2 |
| `𝜆𝑑𝑠, 𝜆𝑞𝑠` | Stator flux linkages | `Wb` | 7 | 6 | Table 2 |
| `𝜆′𝑑𝑟, 𝜆′𝑞𝑟` | Rotor flux linkages | `Wb` | 7 | 6 | Table 2 |
| `𝑅𝑠, 𝑅′𝑟` | Stator / referred rotor resistance | `Ω` | 7 | 6 | Table 2 |
| `𝐿𝑠, 𝐿′𝑟, 𝐿𝑚` | Self / mutual inductance | `H` | 7 | 6 | Table 2 |
| `𝜔𝑒, 𝜔𝑟, 𝜔𝑠𝑙` | Electrical, rotor, slip speed | `rad/s` | 7 | 6 | Table 2 |
| `𝑝` | Pole pairs | `-` | 7 | 6 | Table 2 |
| `𝑇𝑒, 𝑇𝐿,𝑚` | Electromagnetic / motor-side load torque | `N·m` | 7 | 6 | Table 2 |
| `𝐽𝑒𝑞, 𝐵𝑚` | Equivalent inertia / viscous coefficient | `not stated in Table 2` | 7 | 6 | Table 2 |
| `𝑖𝑔, 𝜂𝑔` | Gear ratio / efficiency | `-` | 7 | 6 | Table 2 |
| `𝑇𝑠ℎ, 𝜔𝑠` | Sheave torque (N·m) / speed (rad/s) | `N·m / rad/s` | 7 | 6 | Table 2 |
| `𝑅𝑠ℎ, 𝐽𝑠` | Radius (m) / inertia (kg·m²) | `m / kg·m²` | 7 | 6 | Table 2 |
| `𝛼𝑠, 𝛼𝑚` | Sheave / motor angular acceleration | `rad/s²` | 7 | 6 | Table 2 |
| `𝑇𝑐𝑎𝑟, 𝑇𝑐𝑤` | Car / counterweight rope tension | `N` | 7 | 6 | Table 2 |
| `𝑃𝑎𝑐, 𝑃𝑠ℎ` | AC / sheave power | `W` | 7 | 6 | Table 2 |
| `𝑆𝑎, 𝑆𝑏, 𝑆𝑐` | Upper-switch states | `-` | 7 | 6 | Table 2 |
| `𝑎` | Space-vector operator, e^(j2π/3) | `not stated` | 7 | 6 | Table 2 |
| `𝑈𝑑𝑐, 𝐼𝑖𝑛𝑣` | DC-link voltage (V) / inverter current (A) | `V / A` | 7 | 6 | Table 2 |
| `𝑣𝑎𝑛, 𝑣𝑏𝑛, 𝑣𝑐𝑛` | VSI phase-to-neutral voltages | `V` | 7 | 6 | Table 2 |
| `𝑇𝑠, 𝑇1, 𝑇2, 𝑇0` | PWM period / vector dwell times | `s` | 8 | 7 | Table 2 |
| `𝜃𝑒, 𝐯ref` | Electrical angle / reference vector | `not stated in Table 2` | 8 | 7 | Table 2 |
| `𝐿, 𝑅𝐿, 𝑖𝐿` | Converter inductance / resistance / current | `not stated in Table 2` | 8 | 7 | Table 2 |
| `𝑑` | Upper-switch duty ratio | `-` | 8 | 7 | Table 2 |
| `𝐶𝑑𝑐, 𝐼𝑠𝑟𝑐` | Capacitance (F) / source current (A) | `F / A` | 8 | 7 | Table 2 |
| `𝐼𝑐𝑜𝑛𝑣, 𝑈𝑠𝑡𝑜𝑟𝑎𝑔𝑒` | Converter current (A) / storage voltage (V) | `A / V` | 8 | 7 | Table 2 |
| `𝑃regen` | Recovered electrical power | `W` | 8 | 7 | Section 3.2 |
| `𝜂regen` | Generating efficiency for the motor and inverter (0–1; commonly 0.6–0.85) | `–` | 8 | 7 | Section 3.2 |
| `𝐸regen` | Regenerated energy per trip | `J (divide by 3.6×10⁶ for kWh)` | 8 | 7 | Section 3.3 |
| `𝑧(𝑡), 𝑄` | Battery SOC fraction in [0,1] / total cell capacity | `fraction / Ah or C` | 9 | 8 | Section 4 |
| `𝐶, 𝑅𝑠, 𝑅𝐿, SoESC` | Supercapacitor capacitance, ESR, leakage resistance, normalized State of Energy | `not stated inline` | 12 | 11 | Section 5 |

---

## 3. Equation Inventory (Grouped by Topic)

| Topic | Equation(s) | PDF Page | Printed Page | Raw Equation Summary |
| --- | --- | ---: | --- | --- |
| kinematics | Eq. (1)-(2) | 2 | 1 | `a(t) = +a_max; v(t) = a_max * t (0 <= t < t1)` |
| kinematics | Eq. (3)-(4) | 2 | 1 | `a(t) = 0; v(t) = v_max (t1 <= t < t2)` |
| kinematics | Eq. (5)-(6) | 3 | 2 | `a(t) = -a_max; v(t) = v_max - a_max*(t - t2) (t2 <= t <= t3)` |
| kinematics | Eq. (12) | 3 | 2 | `omega_m(t) = |v(t)| * i / R` |
| kinematics | Eq. (47) | 9 | 8 | `v = r * omega_m; a = r * alpha` |
| mechanical load | Eq. (7)-(9) | 3 | 2 | `M_cab = M_c + m; M_cw = M_c + 0.5*m_rated; Delta_F = (M_cab - M_cw)*g` |
| mechanical load | Eq. (10) | 3 | 2 | `J_eq = J_rotor + J_sheave/i^2 + (M_cab + M_cw)*(R/i)^2` |
| mechanical load | Eq. (11) | 3 | 2 | `T_ideal(t) = s*Delta_F*R/i + J_eq*a(t)*i/R` |
| mechanical load | Eq. (13) | 3 | 2 | `P_ideal(t) = T_ideal(t) * omega_m(t)` |
| mechanical load | Eq. (22) | 5 | 4 | `T_sh = (T_car - T_cw)*R_sh + J_s*alpha_s; omega_m = i_g*omega_s; alpha_m = i_g*alpha_s` |
| mechanical load | Eq. (24) | 5 | 4 | `J_eq * d(omega_m)/dt = T_e - T_{L,m} - B_m*omega_m` |
| mechanical load | Eq. (36)-(39) | 8 | 7 | `m_car = m_c + m_p; Delta_m = m_car - m_w; F_g = -Delta_m*g; F_g * v > 0` |
| mechanical load | Eq. (46) | 9 | 8 | `Sigma_T = J_eq * alpha; alpha = (omega_f - omega_i) / t_d` |
| efficiency | Eq. (14)-(15) | 4 | 3 | `T_m(t) = T_ideal(t)/eta_m (P_ideal >= 0); T_m(t) = T_ideal(t)*eta_m (P_ideal < 0)` |
| efficiency | Eq. (23) | 5 | 4 | `|T_{L,m}| = |T_sh|/(i_g*eta_g) (P_sh > 0); |T_{L,m}| = eta_g*|T_sh|/i_g (P_sh < 0)` |
| efficiency | Eq. (33)-(35) | 7 | 6 | `eta_m = P_mech,out/P_elec,in; eta_inv = P_AC/P_DC; eta_dc-dc = P_out/P_in` |
| efficiency | Inline (Sec 3.4) | 9 | 8 | `eta_overall = eta_motor * eta_inverter * eta_storage` |
| motor/drive | Eq. (16) | 4 | 3 | `P_m(t) = T_m(t) * omega_m(t)` |
| motor/drive | Eq. (17)-(21) | 4 | 3 | `Geared induction motor d-q stator/rotor voltage, flux, torque T_e, and IFOC slip (p4-5)` |
| motor/drive | Eq. (25)-(29) | 5 | 4 | `Two-level VSI phase voltages, space vector, SVPWM dwell times, Clarke-Park, P_ac = U_dc * I_inv (p5-6)` |
| motor/drive | Eq. (30)-(32) | 6 | 5 | `Bidirectional buck-boost converter L*di_L/dt = d*U_dc - U_storage - R_L*i_L; C_dc*dU_dc/dt = I_src - I_inv - d*i_L; I_conv = d*i_L; d0 = U_storage/U_dc` |
| regeneration | Eq. (40)-(41) | 8 | 7 | `P_mech = T*omega or F*v; P_regen = eta_regen * max(0, -P_mech)` |
| regeneration | Eq. (42)-(43) | 8 | 7 | `E_regen = integral(P_regen(t) dt); E_regen approx eta_regen * Delta_m * g * v * t_c = eta_regen * Delta_m * g * h` |
| regeneration | Eq. (44)-(45) | 9 | 8 | `P_available = min(P_motor,max, P_drive,max, P_storage,max); P_actual <= P_available; P_loss = P_generated - P_actual` |
| braking resistor | Prose only (Sec 1.5) | 4 | 3 | `NOT FOUND as equation; Sec. 1.5 prose notes regenerated energy is 'either fed back to the grid or dissipated in a braking resistor'.` |
| storage | Eq. (48)-(55) | 9 | 8 | `ESC battery SOC Coulomb counting, Coulombic efficiency, OCV-R0 drop, Warburg/RC diffusion branches (p9-10)` |
| storage | Eq. (56)-(63) | 11 | 10 | `ESC dynamic & instantaneous hysteresis and discrete state-space model (p11)` |
| storage | Eq. (64)-(70) | 12 | 11 | `Supercapacitor series-RC, ESR loss, usable energy 0.5*C*(Vmax^2-Vmin^2), state-space, bank scaling, sizing bound, SoESC (p12-13)` |

---

## 4. Located Statements (Short Quotes <= 20 Words or NOT FOUND)

| Topic | Page(s) | Statement / Quote |
| --- | --- | --- |
| **Counterweight / balance convention (50%)** | PDF p3 (printed p2) | "The counterweight therefore balances the cabin at 50 % of rated load" (11 words; Eq. 8: `M_cw = M_c + 0.5 m_rated`). |
| **Roping ratio treatment** | NOT FOUND | No 1:1 or 2:1 roping ratio appears anywhere; uses gear ratio `i`/`i_g` and sheave radius `R`/`r` directly (PDF pp. 2–5, 9). |
| **Sign convention for regenerative power** | PDF p4, p6, p8 | "P_m(t)<0 — generator (regenerative) mode: the system returns energy" (p4); "I_inv<0 denotes regenerative power returned... to the DC link." (p6); "P_mech<0 means the load drives the motor." (p8). |
| **System boundary for energy** | PDF p6, p8, p9 | "P_regen is recovered electrical power (W). η_regen is generating efficiency for the motor and inverter" (p8); converter notes "internal storage dynamics are outside this model" (p6); no explicit utility-meter boundary. |
| **Efficiency treatment** | PDF p4, p5, p7, p8, p9 | Directional mechanical efficiency `1/η_m` vs `*η_m` (Eqs. 14–15, p4) and `η_g` (Eq. 23, p5); separate `η_m, η_inv, η_dc-dc` (p7); `η_regen` "commonly 0.6–0.85" (p8); `η_overall = η_motor η_inverter η_storage` (p9). |
| **Friction** | PDF p5, p9 | Viscous damping `−B_m ω_m` in Eq. (24) (p5); prose mentions "mechanical friction" in Sec. 3.4–3.5 (p9); no separate guide/Coulomb friction equation. |
| **Rotational inertia** | PDF p3, p5, p9 | "Equivalent motor-shaft inertia includes rotating components and the reflected cabin and counterweight masses." (13 words, p3; Eq. 10 includes `J_rotor` and `J_sheave`; Eq. 22 includes `J_s`). |
| **Accel/decel phases netted or separate** | PDF p8 | Evaluated instantaneously with clipping (`P_regen = η_regen max(0, −P_mech)` integrated in Eq. 42) — NOT netted: "The max() term excludes motoring power." (6 words, p8). |

---

## 5. Comparison vs. Case-Study Equations (`stage2d_recomputation_report.md`)

| Concept | Present in Methodology | Comparison vs. Case Study | Pages & Suggested DL Link |
| --- | --- | --- | --- |
| **Mass balance** | yes (Eq. 8, p3: `0.5 m_rated`) | **different** (`50%` general convention vs. `45%` G-180 T3 case-study input) | Methodology p3 vs. Case Study `final report.pdf` p23 (`DL-05`) |
| **Roping ratio** | no (NOT FOUND; geared `i`/`i_g` only) | **not comparable** (methodology models geared induction motor with no roping factor; case study states `2:1` gearless but omits `2:1` in Eqs. 86–95) | Methodology pp. 2–5 vs. Case Study pp. 22–23 (`DL-02`) |
| **Phase energies (accel / cruise / decel)** | ambiguous (continuous integral Eq. 42 + cruise-only Eq. 43; no closed-form stop Eq.) | **different** (case study uses explicit 3-phase split with Eq. 94–95 stopping KE; methodology has no stopping-energy closed form) | Methodology p8 vs. Case Study p23 (`DL-03`) |
| **Clipping (`max(0, .)`) / no netting** | yes (Eq. 41, p8: `max(0, −P_mech)`) | **same as case study** (instantaneous/per-phase clipping excludes motoring power rather than netting across trip) | Methodology p8 vs. Case Study p23 (`DL-03`) |
| **Efficiency** | yes (directional `η_m`/`η_g`, `η_regen` 0.6–0.85, chain `η_overall`) | **different** (methodology defines separate motor/inverter/converter/storage terms; case study uses one constant `η_total = 0.765` in both directions) | Methodology pp. 4–9 vs. Case Study p23 (`DL-04`) |
| **Energy boundary** | ambiguous (motor/inverter electrical output in Eq. 41; DC link in Eq. 29/31; no utility meter) | **not comparable / partially aligned** (both focus on drive/DC-link level and omit utility-meter/auxiliary loads; neither resolves storage-port vs. internal energy) | Methodology pp. 6–9 vs. Case Study pp. 22, 25, 26, 41 (`DL-01`) |
| **Rotational inertia & friction** | yes (`J_rotor`, `J_sheave`, `J_s`, viscous `B_m ω_m`) | **different** (explicitly included in methodology Eqs. 10, 22, 24; explicitly excluded in case study Section 5.1.1) | Methodology pp. 3, 5 vs. Case Study pp. 22–23 (`DL-02`, `DL-03`) |
| **Motor family** | yes (geared squirrel-cage induction motor, Sec. 2, p4) | **different** (case study is gearless Alberto Sassi G-180 T3 / SPMSM in `final report.pdf`) | Methodology p4 vs. Case Study p22 (`DL-04`) |

### Open Questions for a Human Decision (Suggested DL Links)
1. **Counterweight balance (`DL-05`):** Methodology fixes `50%` (`Eq. 8`, p3) vs. case study `45%` (`final report.pdf` p23); keep strictly separated by scope.
2. **Motor family & gearing (`DL-02`, `DL-04`):** Methodology models a geared squirrel-cage induction motor with gear ratio `i`/`i_g` and no roping factor, whereas the case study describes a gearless `2:1` Alberto Sassi G-180 T3 machine.
3. **Rotational inertia & friction (`DL-02`, `DL-03`):** Methodology includes `J_rotor`, `J_sheave`, `J_s`, and viscous `B_m ω_m` (pp. 3, 5), whereas case study Section 5.1.1 omits them.
4. **Stopping-phase energy & clipping (`DL-03`):** Methodology integrates clipped instantaneous `P_regen = η_regen max(0, -P_mech)` without a closed-form stopping equation, whereas the case study evaluates `Eqs. 94–95` explicitly.
5. **Efficiency & energy boundary (`DL-01`, `DL-04`):** Methodology distinguishes directional mechanical/gearbox and separate motor/inverter/converter/storage efficiencies, whereas the case study applies one constant `0.765` at the DC link.

---

## 6. AMBIGUOUS Cells & Text-Layer Anomalies

| ID | PDF Page | Printed Page | Description |
| --- | ---: | --- | --- |
| `amb-p01-no-text` | 1 | none | Page 1 has 0 extractable characters (cover/graphic without text layer); skipped without OCR. |
| `amb-p04-missing-eqs` | 4 | 3 | Two display equations in Sec. 1.5 after 'Eqs. (11) and (14) give:' and 'Eq. (15) applies; the system operates in generator mode:' are absent from the pypdf text layer. |
| `amb-p05-eq24-sign` | 5 | 4 | Eq. (23) gives only magnitude `|T_{L,m}|` while Eq. (24) `J_eq d(omega_m)/dt = T_e - T_{L,m} - B_m*omega_m` requires signed `T_{L,m}`. |
| `amb-p07-08-table2-units` | 7 | 6–7 | Table 2 omits explicit units for `J_eq, B_m`, `a`, `theta_e, v_ref`, and `L, R_L, i_L`. |
| `amb-p08-eq43-sign` | 8 | 7 | Eq. (43) `E_regen approx eta_regen * Delta_m * g * v * t_c = eta_regen * Delta_m * g * h` omits direction sign `s` and `max(0, .)`. |
| `amb-p09-dup-para` | 9 | 8 | Paragraph 'P_regen is recovered electrical power (W)...' at bottom of Sec. 3.5 is duplicated verbatim from Sec. 3.2 (p8). |
| `amb-p10-racing-stray` | 10 | 9 | Sec. 4.1.3 states 'A second-order (2RC) model is typical for racing:' — apparent copy-paste artifact from automotive literature. |
