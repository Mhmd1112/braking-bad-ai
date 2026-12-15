# Engineering Validation Report

**Purpose:** Engineering review before any software implementation.  
**Status:** Source equations and case-study pages visually reviewed; physical elevator measurements are not established by the supplied “Experimental Work and Results” PDF.  
**Scope limitation:** This is an internal consistency, units, sign and evidence audit. It is not an OEM design approval, code-compliance review, or certification.

## 1. Source documents and page references

1. `project_sources/Math Model/Braking_Bad_Methodology & Problem Formulation.pdf` — 13 pages, including displayed equations (1)–(70); rendered pages were visually reviewed.
2. `project_sources/analysis/Braking_Bad_Experimental_Work_and_Results.pdf` — 12 image-based pages; all pages were inspected visually. Page references below use the printed page number shown in the document (the cover is unnumbered; printed page 1 is PDF page 2).

The second document is titled “Experimental Work and Analysis” on its cover, but its internal content describes a **case-study analytical model and simulations**. It explicitly says on printed p. 5 that the elevator values are analytical estimates, not measurements, and that storage efficiencies are assumptions; printed p. 6 calls the traffic mix illustrative and identifies model simplifications. Therefore its elevator energy, current, voltage, speed and annual-savings outputs are **not verified physical prototype measurements**.

## 2. Executive engineering findings

- The core kinematic, force, power, induction-machine, inverter, averaged-converter, coulomb-counting and capacitor equations are mostly dimensionally consistent **under their stated idealized assumptions**.
- Several source equations require sign, boundary or applicability clarification before implementation: model Eq. 24 load-torque sign; Eq. 43 signed mass/distance; gear/reeving mapping in Eqs. 10–11 and 47; efficiency port directions in Eqs. 33–35; battery capacity time units; and the experimental report's supercapacitor converter-efficiency sign in its Eq. (18).
- The scanned “experimental” report supplies no raw elevator voltage/current/speed/load data, instrument list, calibration records or actual trip log. Thus there are **no verified measured elevator values** to report from it.
- The 48.7% “grid saving” is defined for modeled **traction-drive energy at the DC link**, under an illustrative equal-weight trip mix and assumed efficiencies. It excludes standby and auxiliary consumption and is not demonstrated grid-meter savings.
- The case-study data and the mathematical-model document are not one coherent parameter set: the case study uses balance factor `β=0.45` and 2:1 roping, while the main model states a 50%-rated counterweight and its speed/inertia relations contain no explicit reeving ratio. This is an unresolved model/configuration issue.
- Do not implement a numerical estimator until canonical signs, boundaries, model scope and at least one reproducible measured test dataset are approved.

## 3. Visual review of the 12-page results PDF

### 3.1 What the document describes

Printed p. 1 identifies a case study of an Alberto Sassi G-180 T3, 630 kg, 2:1 roping, 0.8 m/s, 10 m one-way trip, dated November 2026. It describes adding a bidirectional DC-DC converter and energy storage to the drive DC link. It does not provide an acquisition-system description or raw measurement traces. Printed pp. 5–6 explicitly describe assumed storage parameters, illustrative traffic, model simplifications and analytical—not measured—values.

### 3.2 Legible reported case-study quantities (not physical measurements)

| Reported quantity | Value read from page | Conditions / reference | Evidence classification |
|---|---:|---|---|
| Rated payload `Q` | 630 kg | Case-study input; Table 2, printed p. 1 | Study input; source datasheet not included for verification |
| Empty car mass `m_c` | 900 kg | Table 2, p. 1 | Study input; no weighing record |
| Counterweight factor `β` | 0.45 | Table 2, p. 1 | Study input/assumption |
| Counterweight `m_w` | 1,183.5 kg | `900 + 0.45×630`, Table 2, p. 1 | Derived from stated inputs |
| Roping / car speed | 2:1 / 0.80 m/s | Table 2, p. 1 | Reported configuration/input; not independently verified |
| Sheave diameter / speed | 120 mm / 254.6 rpm | Table 2, p. 1 | Reported input/derived pairing; source manual and measurement absent |
| Case-study motor | Alberto Sassi G-180 T3, gearless, 20 poles; 3.5 kW and 130 N·m at selected operating point | Table 2, p. 1, cites catalog [1]; catalog itself not in the supplied source set | Datasheet-referenced, not verified here |
| Motion profile | 10 m; 2.5 s acceleration, 8 m at 0.8 m/s, 2.5 s deceleration; `a=0.32 m/s²` | Table 2, p. 1; Fig. 1, p. 2 | Analytical scenario input |
| Shaft efficiency / motor-drive regeneration efficiency | 0.85 / 0.90 | Table 2, p. 1 | Explicit study inputs, not measured |
| Aggregate `η_total` | 0.765 | `0.85×0.90`, Eq. (5), p. 2 | Calculated from assumed efficiencies |
| Traffic mix | Five loads (0, 25, 45, 75, 100% of `Q`) × two directions, equally weighted | Table 2, p. 1; limitation p. 5 | Explicitly illustrative, not observed traffic |
| Gross regenerated energy at DC link | 2.002 Wh/one-way-trip mean; 365.4 kWh/year at 500 trips/day × 365 days | Table 1, p. 1; derivation/Table 5, p. 4 | Model-derived scenario output |
| Battery-side charge energy | 1.826 Wh/trip; 333.2 kWh/year | Table 1, p. 1; Eqs. (11), (15), p. 4 | Model-derived using assumed path efficiency |
| Energy returned from storage to drive | 1.665 Wh/trip; 303.9 kWh/year | Table 1, p. 1; Eq. (12), p. 4 | Model-derived using assumed path efficiency |
| Mean DC-link draw | 3.421 Wh/trip; baseline 624.4 kWh/year at 500 trips/day | Table 3, p. 3; Table 5, p. 4 | Model-derived scenario output |
| Traction-drive saving fraction | 48.7% | Table 1, p. 1; Eq. (14), p. 4 | Calculated at DC-link traction boundary; not whole-lift/grid-meter measurement |
| Gross regeneration by payload/direction | Empty-up 5.910 Wh; 25%-up 2.627 Wh; 45%-balanced up/down 0.161 Wh each; 75%-down 3.940 Wh; full-down 7.223 Wh | Table 3, printed p. 3; one-way 10 m model trip | Analytical estimates |
| DC-link draw by payload/direction | Empty-down 10.099 Wh; 25%-down 4.488 Wh; 45%-balanced up/down 0.275 Wh each; 75%-up 6.732 Wh; full-up 12.343 Wh | Table 3, p. 3 | Analytical estimates |
| Peak regenerative DC-link power | About 2.6 kW | Printed pp. 2, 4–5; full-car stop / case study | Model-derived; not an instrument reading |
| Full-car stopping torque | 128.0 N·m for 2.5 s deceleration; 145.4 N·m for a 1.5 s stop | Printed p. 3; text compares to stated 140 N·m motor torque | Model-derived; motor rating reference is not independently verified |
| Storage-path efficiencies | DC-DC 0.95 each direction; battery 0.96 each direction; one-way path 0.912; round trip 0.832 | Table 4, p. 3 | Explicitly marked assumed |
| Trip-count scenarios | 200 / 500 / 800 trips/day; 365 days/year | Table 5, p. 4 | Scenario inputs, not measured counts |

The arithmetic in the annual table is broadly consistent with the stated assumptions (e.g. `2.002 Wh × 500 × 365 ≈ 365.4 kWh/year`). This checks arithmetic only; it does not validate the input assumptions or the physical elevator.

### 3.3 Storage model and simulation values (not elevator measurements)

| Reported quantity | Value / conditions | Reference | Classification |
|---|---|---|---|
| Proposed battery pack | 13S NMC, nominal 48 V, 80 Ah; OCV range 39.0–54.34 V; `R0/R1/R2=13/5/8 mΩ`; `C1/C2=2,000/20,000 F`; charge coulombic efficiency 0.99 | Printed p. 6, Table 6 | Assumed/model parameters; not a supplied battery datasheet |
| Battery current limits | 80 A charge (1C), 160 A discharge (2C) | Printed p. 6, Table 6 | Assumed/model limits |
| Proposed supercapacitor bank | 48 V / 165 F; 24–48 V window; series-RC ESR 6.3 mΩ | Printed p. 6, Table 6 | Assumed/model parameters |
| Three-branch supercapacitor parameters | `R0=6.5 mΩ`, `C0=80 F`, `Kv=1.2 F/V`, `R1=0.35 Ω`, `C1=25 F`, `R2=2.5 Ω`, `C2=20 F`, `RL=9.2 kΩ` | Printed p. 6, Table 6 | Assumed/model parameters |
| ESC battery-model errors | At +25°C, dynamic-discharge RMSE: static OCV 31.2 mV, 2-RC 7.0 mV, ESC 4.5 mV; CC/CV charge RMSE: 29.3 mV versus 8.9 mV ESC. At −25°C, static OCV ≈198 mV, 2-RC ≈106 mV, ESC ≈31 mV. | Printed pp. 6–7; Fig. 4, p. 7 | Reported validation metrics for cell P14 (~14.5 Ah); raw dataset, test protocol and independent reproduction not supplied |
| ESC cell cycling | Ten 60 s regenerative cycles at +25°C; stated −14.5 A sustained and −29 A spikes; SOC 60.0%→68.6%; −0.118 kW peaks; terminal voltage 3.90→4.05 V | Printed p. 7; Fig. 5 | Modelled cell scenario as presented; not elevator measurement |
| Regenerative cell acceptance envelope | 30 s pulses, 4.2 V cutoff, initial SOC 60%; reported limit about 3C above +6°C, about 1C at −10°C and below 0.4C at −25°C | Printed p. 7, Fig. 6 | Reported electro-thermal model output; cell data/model not provided for independent reproduction |
| Supercapacitor pulse comparison | +100 A for 10 s after 2 s pre-rest, then 60 s rest from 30 V; 0.64 V ESR step; three-branch model 0.74 V/s, peaks 38.0 V vs 36.7 V; redistribution −1.110 V; reported ≈33.5 kJ stored-energy gain and ≈0.5 kJ rest loss | Printed pp. 7–8, Fig. 7 | Simulated model comparison |
| HESS scenario A | Three cycles of 10 s at +10 kW regeneration, 15 s rest, 10 s at −6 kW motoring, 15 s rest; stated total 300 kJ regenerated. Battery-only peak 137.0 A (1.71C); HESS battery peak 31.5 A (0.39C); reported 77.0% peak-current reduction | Printed p. 8, Table 7 / Fig. 8 | Synthetic stress simulation, not elevator traffic or hardware test |
| HESS scenario B | Start supercapacitor 45 V; +12 kW for 10 s; clamp at 48.0 V at 0.9 s; report peak battery bus ≈4.2 kW (80 A), resistor ≈7.6 kW; SC voltage 27.1–46.6 V in scenario A | Printed pp. 8–9, Table 7 / Fig. 8 | Synthetic simulation |
| AI/protection values | MAE/RMSE definitions, BMS permit and Boolean enable conditions; thresholds explicitly not assigned | Printed pp. 9–11, Eqs. (32), (38)–(40) and text | Proposed design, not experimental evidence |

### 3.4 Direct measurements and unreadable/absent evidence

**No direct elevator electrical/mechanical measurements were identifiable on any page:** no measured phase voltage/current, DC-link voltage/current trace with acquisition metadata, motor speed sensor record, payload weighing, measured trip count, utility meter data, braking resistor measurement, or storage-port energy record. Figures show plotted/modelled profiles; their axes do not establish that they were instrument-acquired. The report itself states the elevator values are analytical estimates.

The document reports cell-model validation, but no raw cell dataset, cell datasheet, sensor accuracy, sample rate, test setup or calculation notebook is supplied here. Treat the printed error metrics as **reported but unverified** until the source dataset and protocol are available. Some plot curves are legible qualitatively, but precise point values not labeled in text/table are not extracted from pixels.

## 4. System boundaries and energy accounting

The source material contains several distinct boundaries that must not be collapsed:

| Boundary | Quantity | Evidence/definition | What it does not prove |
|---|---|---|---|
| Car/mechanics | Mechanical power at car/rope or shaft; model uses `Fv` or `Tω` | Main model Eqs. (13), (16), (40); case-study Eqs. (3)–(4) | Not electrical energy delivered to the DC link |
| Motor/drive DC link | Gross regenerative energy reaching DC bus after motor/drive losses | Case-study Eqs. (5)–(9), (35)–(36); Table 1 | Not energy accepted by storage, net grid-meter reduction, or export credit |
| Converter/storage port | Energy crossing storage terminals | Case-study Eq. (37) | `∫Vstore Istore dt` is port energy; not necessarily internal chemical/electrostatic energy retained after internal losses |
| Internal storage state | Change in SOC/SoE or model stored energy | Battery Eqs. (48)–(63); supercapacitor Eqs. (64)–(70), or 3-branch Eqs. (24)–(30) in case-study report | Not equal to DC-link regenerative energy |
| Traction-drive DC-link “grid saving” | `Eret/Edraw` relative to modeled baseline draw | Case-study Eqs. (13)–(15), Table 5 | Does not include rectifier/grid AC losses, auxiliaries, standby, building loads, export compensation, or measured utility-meter energy |
| Whole elevator / utility meter | Net imported energy over matched operating periods | No actual meter boundary data supplied | Cannot be claimed from current report |

For defensible grid savings, compare baseline and recovery cases at the **same utility-meter boundary**, matching trips, traffic, auxiliaries and time period. Account separately for regenerated energy rejected/dissipated, converter loss, storage charge/discharge loss, storage self-discharge, added standby/auxiliary consumption, and export/import tariff treatment. The case-study’s one-for-one replacement of DC-link draw by returned storage energy is an explicit modeling assumption, not measured grid evidence.

## 5. Mathematical equation validation

Source: `Math Model/Braking_Bad_Methodology & Problem Formulation.pdf`; page numbers below are the printed page numbers. “Dimensionally consistent” does not imply validated against hardware. All SI unit descriptions follow the source nomenclature and dimensional review.

### 5.1 Equations (1)–(16): kinematics and elevator torque (pp. 2–4)

| Eq. | Visually verified source expression / meaning | Units / dimensional check | Status and applicability |
|---|---|---|---|
| 1 | `a(t)=+a_max`, acceleration phase | m/s² | Consistent; constant acceleration, no jerk limit |
| 2 | `v(t)=a_max t` | (m/s²)s=m/s | Consistent if initial speed is zero |
| 3 | `a(t)=0`, cruise | m/s² | Consistent |
| 4 | `v(t)=v_max` | m/s | Consistent |
| 5 | `a(t)=−a_max`, deceleration | m/s² | Consistent with direction-relative speed convention |
| 6 | `v(t)=v_max−a_max(t−t₂)` | m/s | Continuous at `t₂`; trip-time/distance feasibility and jerk are not handled |
| 7 | `M_cab=M_c+m` | kg | Consistent; empty car plus payload |
| 8 | `M_cw=M_c+0.5m_rated` | kg | Consistent algebra; assumes 50% balance, not universal or verified |
| 9 | `ΔF=(M_cab−M_cw)g=(m−0.5m_rated)g` | kg·m/s²=N | Consistent for stated 50% counterweight and 1:1 force model |
| 10 | `J_eq=J_rotor+J_sheave/i²+(M_cab+M_cw)(R/i)²` | kg·m² throughout | Dimensionally consistent for `i=ω_motor/ω_sheave` and car speed `Rω_sheave`; no explicit reeving ratio |
| 11 | `T_ideal(t)=s ΔF R/i + J_eq a(t)i/R` | N·m | Dimensionally consistent; signs rely on `s=+1` up/`−1` down and acceleration defined along travel. Torque mapping is not generalized for reeving ratio |
| 12 | `ω_m(t)=|v(t)|i/R` | s⁻¹ = rad/s | Consistent for 1:1 sheave-to-car speed mapping; needs reeving factor for 2:1 |
| 13 | `P_ideal=T_ideal ω_m` | N·m·s⁻¹=W | Consistent under source’s travel-relative torque and speed-magnitude conventions |
| 14 | `T_m=T_ideal/η_m` if `P_ideal≥0` | N·m | Motoring loss approximation; requires `0<η≤1` and motoring map |
| 15 | `T_m=T_ideal η_m` if `P_ideal<0` | N·m | Generating approximation; separate generating efficiency is preferable; standstill boundary is not fully defined |
| 16 | `P_m=T_m ω_m` | W | Consistent if `ω_m` is nonnegative magnitude and torque sign is travel-relative; source states zero torque at standstill unless holding torque modeled |

### 5.2 Equations (17)–(35): induction machine, VSI/SVPWM and converter (pp. 4–7)

| Eq. | Visually verified source expression / meaning | Units / dimensional check | Status and applicability |
|---|---|---|---|
| 17 | `v_ds=R_s i_ds+dλ_ds/dt−ω_e λ_qs`; `v_qs=R_s i_qs+dλ_qs/dt+ω_e λ_ds` | V on all terms (`Ω·A`; Wb/s; rad/s·Wb) | Consistent synchronous `dq` induction-machine convention |
| 18 | `0=R'_r i'_dr+dλ'_dr/dt−ω_sl λ'_qr`; `0=R'_r i'_qr+dλ'_qr/dt+ω_sl λ'_dr` | V on all terms | Consistent for short-circuited referred rotor; no saturation/temperature variation represented |
| 19 | `λ_ds=L_s i_ds+L_m i'_dr`; `λ_qs=L_s i_qs+L_m i'_qr`; `λ'_dr=L'_r i'_dr+L_m i_ds`; `λ'_qr=L'_r i'_qr+L_m i_qs` | Wb = H·A | Consistent linear magnetic-circuit model |
| 20 | `T_e=(3/2)p(L_m/L'_r)(λ'_dr i_qs−λ'_qr i_ds)` | N·m | Consistent for stated transform scaling; requires pole-pair and flux/current definitions |
| 21 | Under rotor-flux orientation `λ'_qr=0`: `T_e=(3/2)p(L_m/L'_r)λ'_dr i_qs`; `ω_sl=(R'_r L_m/(L'_r λ'_dr))i_qs`; `ω_e=ω_r+ω_sl` | N·m; rad/s | Structurally consistent for rotor-flux-oriented IFOC; parameter and flux-estimation validity not established |
| 22 | `T_sh=(T_car−T_cw)R_sh+J_sh α_s`; `P_sh=T_sh ω_s`; `i_g=ω_m/ω_s`; `ω_m=i_gω_s`; `α_m=i_gα_s` | N·m; W; dimensionless ratio; rad/s; rad/s² | Consistent dimensions; rope tension and sheave sign convention needs definition; no explicit reeving factor |
| 23 | `|T_L,m|=|T_sh|/(i_gη_g)` for `P_sh>0`; `|T_L,m|=η_g|T_sh|/i_g` for `P_sh<0` | N·m | Magnitude mapping is plausible by power-flow direction, but absolute values omit the signed torque needed by Eq. 24 |
| 24 | `J_eq dω_m/dt=T_e−T_L,m−B_mω_m` | N·m | Dimensionally consistent, **sign-definition conflict**: text says `T_L,m` is signed opposite shaft rotation, while the equation subtracts it. Define positive resisting magnitude or change algebra only after author review |
| 25 | `v_an=(U_dc/3)(2S_a−S_b−S_c)` and cyclic `v_bn,v_cn` | V | Consistent ideal two-level VSI phase-neutral voltages; complementary switches, no dead time/device drops |
| 26 | `v_αβ=(2/3)U_dc(S_a+aS_b+a²S_c)`, `a=e^{j2π/3}` | V | Consistent space-vector expression with the source’s Clarke scaling |
| 27 | SVPWM: `V_ref T_s=V_kT_1+V_{k+1}T_2+V_0T_0`; `T_1=(√3T_s|V_ref|/U_dc)sin(π/3−θ)`; `T_2=(√3T_s|V_ref|/U_dc)sinθ`; `T_0=T_s−T_1−T_2` | V·s on vector equation; dwell times s | Consistent within linear modulation range and sector-angle definition; overmodulation/saturation omitted |
| 28 | Clarke transform `(2/3)[[1,−1/2,−1/2],[0,√3/2,−√3/2]]`, then Park `[cosθ_e sinθ_e;−sinθ_e cosθ_e]` | V or A preserved in output dimensions | Transform scaling and angle sign must be fixed consistently with Eqs. 17, 20 and 29 |
| 29 | `P_ac=(3/2)(v_ds i_ds+v_qs i_qs)=U_dc I_inv`; source defines `I_inv>0` DC-link-to-inverter, regenerative `I_inv<0` | W | Consistent for stated transform scaling and instantaneous power convention |
| 30 | `L di_L/dt=dU_dc−U_storage−R_L i_L` | H·A/s=V; all RHS V | Averaged CCM half-bridge relation; depends on inductor orientation and upper-switch duty definition |
| 31 | `C_dc dU_dc/dt=I_src−I_inv−d i_L` | F·V/s=A | Consistent KCL if `I_src` enters link and `I_inv`, `d i_L` leave; sign directions must be enforced |
| 32 | `I_conv=d i_L`; ideal steady-state `d₀=U_storage/U_dc` | A; dimensionless | Plausible averaged port relation for specified topology/CCM; `d₀` is not a universal bidirectional-converter law outside this topology |
| 33 | `η_m=P_mech,out/P_elec,in` | W/W | Dimensionless; port magnitudes and motoring direction need definition; reverse generation needs its own ratio |
| 34 | `η_inv=P_ac/P_dc` | W/W | Dimensionless; signed powers can produce misleading/negative efficiency unless positive port magnitudes by mode are defined |
| 35 | `η_dc-dc=P_out/P_in` | W/W | Dimensionless; direction-specific input/output ports required |

### 5.3 Equations (36)–(47): regeneration, trip energy and braking (pp. 8–9)

| Eq. | Visually verified source expression / meaning | Units / dimensional check | Status and applicability |
|---|---|---|---|
| 36 | `m_car=m_c+m_p` | kg | Consistent |
| 37 | `Δm=m_car−m_cw` | kg | Consistent; upward-positive section convention follows |
| 38 | `F_g=−Δm g` | N | Consistent upward-positive gravitational force |
| 39 | `F_g·v>0` | W | Correct condition that gravity drives motion at steady speed; during acceleration inertia must be included |
| 40 | `P_mech=Tω` or `P_mech=Fv`; `ω=2πn/60` for rpm `n` | W; rad/s | Dimensionally consistent; torque/force and speed must be signed consistently |
| 41 | `P_regen=η_regen max(0,−P_mech)` | W | Consistent if `P_mech>0` is motoring and `η` is generation efficiency in [0,1]; source’s “commonly 0.6–0.85” is generic, not a verified project value |
| 42 | `E_regen=∫[t₀,t₁]P_regen(t)dt ≈ ΣP_regen(t_k)Δt` | J | Correct time integration; sampling and quadrature error need accounting |
| 43 | `E_regen≈η_regen Δm g v t=η_regen Δm g h` | J | **Clarification required:** `Δm` is signed in Eq. 37 but `v/h` are not explicitly signed here. Formula becomes negative for a light car ascending. It is valid only as a magnitude under a stated overhauling condition; do not silently replace signs |
| 44 | `P_available=min(P_motor,max,P_drive,max,P_storage,max)`; `P_actual≤P_available` | W | Constraint form consistent for nonnegative magnitudes; storage term omitted when no storage |
| 45 | `η_overall=η_motorη_inverterη_storage`; `P_loss=P_generated−P_actual` | dimensionless; W | Product valid for a defined serial path; loss balance requires generated/actual at same boundary and storage loss not double-counted |
| 46 | `ΔT=J_eq α`, `α=(ω_f−ω_i)/t_d` | N·m | Dimensionally consistent as net inertial torque; not total braking torque unless gravity/load/friction terms are included separately |
| 47 | `v=Rω_m/i_g`, `a=Rα_m/i_g` | m/s; m/s² | Consistent only for 1:1 traction mapping; explicit reeving ratio is absent |

### 5.4 Equations (48)–(63): battery ESC model (pp. 9–12)

| Eq. | Visually verified source expression / meaning | Units / dimensional check | Status and applicability |
|---|---|---|---|
| 48 | `ż=−i/Q`; `z(t)=z(t₀)−(1/Q)∫i(τ)dτ` | 1/s; integral charge / charge | Consistent for discharge-positive current. If `Q` is Ah, time must be in hours; if seconds are used, `Q` must be coulombs |
| 49 | `η_Q=Charge Out/Charge In`, `0<η_Q≤1` | dimensionless | Definition is dimensionless; operational charging/discharging convention follows Eq. 50 |
| 50 | `ż=−η(i)i/Q`; `z[k+1]=z[k]−η[k]i[k]Δt/Q` | 1/s; fraction | Consistent with discharge-positive sign and charge coulombic efficiency when units align |
| 51 | `v(t)=OCV(z(t))−i(t)R₀`; `P_loss=i²R₀` | V; W | Correct ohmic sign for discharge-positive current. Text says OCV depends on temperature but displayed function omits `T`; OCV(T,SOC) data are missing |
| 52 | `Z_W(jω)=A_W/√(jω) ≈ Σ[j=1..N_RC] R_j/(1+jωR_jC_j)` | Ω | Warburg approximation structurally valid; `A_W` units and fitted bandwidth/values need specification |
| 53 | `di_Rj/dt=−i_Rj/(R_jC_j)+i/(R_jC_j)`, with `v_Cj=R_j i_Rj` | A/s | Consistent KCL for resistor-current state |
| 54 | Under zero-order-hold input, `i_R[k+1]=A_RC i_R[k]+B_RC i[k]` | A | Consistent exact discretization when `A_RC=e^(−Δt/τ)` and `B_RC=1−A_RC` |
| 55 | Vector RC update: diagonal `e^(−Δt/(R_jC_j))` plus corresponding `(1−e^(−Δt/(R_jC_j)))i[k]` | A | Consistent under independent branches and zero-order-hold input |
| 56 | `A_h[k]=exp(−|η[k]i[k]|Δt/Q)` | dimensionless | Exponent dimensionless if charge units match; clarify whether coulombic efficiency belongs in hysteresis throughput |
| 57 | `h[k+1]=A_h[k]h[k]+(A_h[k]−1)sgn(i[k])` | dimensionless | Internally plausible with source’s chosen hysteresis orientation; parameter/data validation absent |
| 58 | `s[k]=sgn(i[k])` if `|i[k]|>0`, otherwise `s[k]=s[k−1]` | dimensionless | Consistent state update; zero-current handling defined |
| 59 | `x[k]=[z[k], i_R[k]^T, h[k]]^T` | mixed states | State vector definition; each component’s units must be retained |
| 60 | `u[k]=[i[k], sgn(i[k])]^T` | A and dimensionless | Input vector definition |
| 61 | `x[k+1]=A[k]x[k]+B[k]u[k]` with SOC, RC and hysteresis updates | mixed | Valid compact representation only if matrices preserve units/state equations shown on p. 11 |
| 62 | `v[k]=OCV(z,T)+M₀s[k]+Mh[k]−ΣR_j i_Rj[k]−R₀i[k]` | V | Correct discharge-positive drop structure; hysteresis terms and temperature map require cell-specific calibration |
| 63 | `x[k+1]=A[k]x[k]+B[k]u[k]`, `v[k]=f(x[k],u[k])` | state-dependent | Generic nonlinear/state-space restatement; not an additional independently validated physical law |

### 5.5 Equations (64)–(70): supercapacitor model (pp. 12–13)

| Eq. | Visually verified source expression / meaning | Units / dimensional check | Status and applicability |
|---|---|---|---|
| 64 | `q=Cv_c`; `i=C dv_c/dt` | C; A | Correct for constant capacitance and charging-positive current |
| 65 | `v_t=v_c+R_s i`; `P_ESR=i²R_s` | V; W | Correct under current entering positive terminal |
| 66 | `E(v_c)=½Cv_c²`; `E_usable=½C(V_max²−V_min²)` | J | Correct ideal capacitor relation; excludes ESR, converter loss and voltage dependence |
| 67 | `ẋ=−x/(R_L C)+u/C`; `y=x+R_su` | V/s; V | Consistent first-order leakage model if `x=v_c`, `u=i`, `y=v_t` |
| 68 | `C_bank=(N_p/N_s)C_cell`; `R_bank=(N_s/N_p)R_cell` | F; Ω | Correct for identical matched cells |
| 69 | `C_bank≥2E_store,req/(V_max²−V_start²)` | F | Correct ideal bound for `V_max>V_start`; usable design must add losses, margin, balancing and ratings |
| 70 | `SoE_SC=(V_c²−V_min²)/(V_max²−V_min²)` | dimensionless | Correct normalized energy for constant C and fixed voltage limits |

### 5.6 Additional equations in the visually reviewed case-study report

These are a separate equation set in `analysis/Braking_Bad_Experimental_Work_and_Results.pdf`; numbering restarts and must not be confused with the model PDF.

| Case-study equation(s) | Review |
|---|---|
| (1)–(4), printed p. 2: `Δm=m_L−βQ`; `M_eq=m_c+m_w+m_L`; `F_m=M_eq a+Δm g`; `P_m=F_m v` | Dimensionally consistent for its translational, upward-positive case model. It omits rotor/sheave inertia, friction and separate machine dynamics by its own statement. |
| (5)–(7), p. 2: `η_total=η_sη_e`; `P_DC,regen=η_total(−P_m)` for `P_m<0`; `P_DC,draw=P_m/η_total` for `P_m>0` | Directional formula is reasonable only with correct path efficiencies. The report labels `η_e` motor/drive regeneration efficiency but also uses the same product for motoring draw; motoring efficiency is not independently supplied. |
| (8)–(9), p. 2: stopping-energy expression and `E_DC,stop=η_total max(E_abs,stop,0)` | Units are joules. Formula assumes constant deceleration, stopping distance `v₀t_d/2`, and signed direction `s`; rotational inertia/brake/drive limits are simplified. |
| (10)–(15), pp. 3–4: equal-weight average, storage-path efficiencies, `E_grid=E_draw−E_ret`, saving ratio and annual scaling | Algebra is dimensionally consistent, but average/annual results inherit illustrative traffic, assumed efficiencies and DC-link traction-only boundary. Equation (15) must identify which per-trip energy is annualized. |
| (16)–(19), p. 5: battery/SC limits and bus power balance | Eq. (19) is a conservation equation only if all terms are signed consistently and `P_regen,net` means source-side power supplied to these sinks. Battery current is discharge-positive; SC current is charge-positive. **Eq. (18) appears inconsistent:** for SC current positive into storage, bus input power should exceed terminal charging power for `η_conv<1`; the printed `η_conv` multiplier reduces it. Confirm current/port definitions and efficiency exponent with author; preserve original pending clarification. |
| (20)–(23), p. 5: battery SOC, RC polarization states, terminal voltage and resistor loss | Dimensionally consistent with discharge-positive battery current. `Q` must use units consistent with `dt`; `η=0.99` on charge is assumed. |
| (24)–(30), p. 6: three-branch SC KCL, branch ODEs, voltage-dependent capacitance, stored energy, heat and SoE | Dimensional structure is consistent: `K_v` must have F/V; Eq. (28)'s cubic term has units J. Parameters are assumed. |
| (31), p. 6: `τ_f dP_f/dt+P_f=P_regen,net`; battery reference `P_Batt,ref=P_f`, SC reference `P_SC,ref=P_regen,net−P_f` | Power dimensions consistent. Sign allocation, saturation, SOC/current limits and behavior when the residual changes sign require explicit control specification. |
| (32), p. 9: Boolean `Enable_store=V_dc,ok ∧ i_L,ok ∧ T_store,ok ∧ SOC_ok ∧ H_s` | Logical relation, not a protection design. Source says thresholds are not assigned; no safety validation is established. |
| (33)–(34), p. 10: feature vector and learned estimate `Ê_regen,k=fθ(x_k)` | Feature vector mixes physical units and requires scaling/metadata; learned equation has no trained model or validated dataset supplied. |
| (35)–(37), p. 10: DC-link power/energy and storage-port energy integrals | Units W and J are consistent. Eq. (37) measures positive energy crossing the storage port; calling it energy “stored” overstates internal energy retained unless storage losses/state change are also accounted. |
| (38)–(39), p. 11: energy MAE/RMSE | Units equal the energy-label unit. Requires independent held-out trips and measured labels; none are supplied for elevator trips. |
| (40), p. 11: bounded charging-power reference | Dimensionally W if `Ê_regen/t_ch` is used. Requires `t_ch>0`, nonnegative prediction, declared sign and BMS permission; the equation is conceptual and not a verified controller. |

## 6. Assumptions and applicability limits

1. The main model’s 50% counterweight relation is an assumption; the case-study report instead uses `β=0.45`. Confirm the actual balance factor and mass.
2. Main-model rope/sheave equations map car speed to sheave speed without an explicit reeving ratio. The case study states 2:1 roping. Add/verify reeving kinematics and reflected inertia before applying Eqs. 10–12, 22–23 or 47 to that case.
3. The main model uses a trapezoidal profile with constant acceleration and no jerk, rope elasticity, guide friction, traction slip, brake timing or elevator control transitions. The case-study report explicitly omits rotor/sheave inertia and friction.
4. Induction-machine dq equations assume a squirrel-cage induction motor and referred rotor quantities. The case-study motor is reported as a gearless, 20-pole machine, but its electrical machine type/parameters are not established by a supplied motor datasheet. Do not assume it is the modeled induction motor.
5. The averaged converter equations assume the specified synchronous half-bridge and CCM; not switching, dead time, semiconductor losses, saturation or transient protection.
6. Battery OCV/RC/ESC parameters are chemistry/cell/temperature-specific. The proposed 13S NMC pack and P14 cell validation do not have supporting raw data/datasheets in the source set.
7. Supercapacitor constant-C equations and the separate voltage-dependent three-branch model are different fidelity levels. Their parameter sets must not be mixed silently.
8. Assumed constant efficiencies are not measured maps; efficiency is mode-, load-, speed-, temperature- and operating-point-dependent.

## 7. Unverified or unreadable findings

- **Verified measured elevator quantities from the supplied results PDF: none.**
- The case-study numerical tables/plots are readable, but are model-derived scenarios.
- Cell P14 validation claims have legible RMSE/SOC/voltage figures, but are not independently verified because raw cell data, instruments, protocol and parameter-fit details are absent.
- No actual annual trip count, measured traffic distribution, tariff, cost quotation, whole-lift meter energy or grid export record was found in the inspected pages.
- Product/catalog and drive-manual citations are listed, but the referenced equipment documents were not supplied with the results PDF; the reported nameplate values are therefore not independently datasheet-verified here.

## 8. Missing parameters before an engineering calculation is reliable

- Actual elevator type, motor type/nameplate, drive model/rating, rectifier/regenerative capability, DC-link and resistor ratings.
- Measured empty car and counterweight masses; payload distribution; reeving ratio and complete kinematics.
- Calibrated per-trip position/speed/acceleration, load, motor/shaft power, AC-side power, DC-link V/I, resistor power and storage-port V/I.
- Motor and drivetrain loss/efficiency maps in motoring and generating quadrants.
- Converter topology-specific inductance/resistance/capacitance, switch ratings, control law, thermal limits and measured efficiency.
- Storage product datasheet, usable voltage/SOC range, charge acceptance vs temperature/SOC, internal resistance/RC characterization, BMS limits and cycle data.
- Tariff, export permissions/compensation, trip/traffic logs, auxiliaries and matched grid-meter baseline/recovery data for savings.
- For claimed statistical/AI performance: measured labeled dataset, train/validation/test split by trip or time, sample count and error analysis.

## 9. Recommended additional experiments

1. **Identify the physical system:** photograph and record nameplates, drive topology, motor type, pulley/reeving, counterweight, resistor and DC-link details; obtain matching manuals/datasheets.
2. **Mass/balance test:** weigh empty car and counterweight; use known certified test loads to determine the balance point. Do not infer counterweight factor from an assumed convention.
3. **Synchronized trip logging:** collect calibrated car position/speed, load, direction, motor speed/torque where available, three-phase AC power, DC-link voltage/current, resistor power, storage-port voltage/current, SOC/temperature and utility-meter power. Record sample rate, time synchronization and sensor uncertainty.
4. **Matched operating cases:** repeat both directions at several measured payloads and trip distances; include acceleration, cruise, deceleration and stopping, with replicated runs and thermal state recorded.
5. **Energy balance:** integrate signed power at each boundary over aligned windows; reconcile shaft/mechanical, DC-link, converter, storage and grid-meter energy, including auxiliary loads and resistor dissipation.
6. **Separate motoring/regeneration efficiency maps:** measure across relevant torque, speed, temperature and DC-link conditions rather than using one assumed scalar.
7. **Storage/converter bench test:** characterize each direction, power levels, SOC/voltage and temperature; record converter loss, storage-terminal energy and internal state change. Verify saturation, no-charge, fault and OEM-braking fallback behavior through qualified design review.
8. **Model validation:** calibrate on a subset of runs; validate against held-out trips/periods; report bias, MAE/RMSE, uncertainty and operating envelope. Keep simulated profiles separate from measured records.

## 10. Critical issues to resolve before implementation

1. Resolve motor load torque sign in main-model Eq. 24.
2. Resolve signed-vs-magnitude convention in main-model Eq. 43.
3. Define reeving ratio explicitly and reconcile the case-study 2:1 arrangement with main-model kinematic/inertia equations.
4. Reconcile 50% counterweight Eq. 8 with case-study `β=0.45`; verify actual masses.
5. Verify experimental-report Eq. (18) SC conversion-efficiency direction and all bus-power signs in Eqs. (16)–(19).
6. Separate motoring and regenerative efficiency in case-study Eqs. (5)–(7).
7. Establish whether any reported elevator case is a real prototype measurement. Current PDF describes analytical estimates/synthetic simulations, not measured elevator results.
8. Establish energy boundaries and acquire matched AC utility-meter data before claiming grid savings.
9. Obtain the cited motor/drive/storage datasheets and raw test datasets; otherwise labels remain study inputs or unknowns.

**Implementation recommendation:** Pause engineering calculation software until issues 1–8 have owner-reviewed dispositions and a reproducible measurement protocol/data package is available.
