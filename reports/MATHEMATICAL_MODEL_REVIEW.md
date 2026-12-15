# Mathematical Model Review

## Review policy

Equations are preserved conceptually and are not silently corrected. Text extraction corrupts
several mathematical glyphs, so the original PDF must remain the authoritative rendering. The
equation number and source location are retained below. Any engineering concern is explicitly
labelled.

Primary sources: `Math Model/Braking_Bad_Methodology & Problem Formulation.pdf` (printed
pp. 2-13) and `Full Report/final report.pdf` (PDF pp. 11-22, printed pp. 10-21).

## Equation inventory

| Original ID/range | Original relationship (transcribed) | Meaning / units | Assumptions and limits |
|---|---|---|---|
| (1)-(6) | Trapezoidal profile: acceleration, constant-speed, and deceleration pieces; `t1=vmax/amax`, `t2=t1+tc`, `t3=t2+vmax/amax`; `v(t)` and `a(t)` are piecewise. | Car speed m/s, acceleration m/s², time s. | Symmetric acceleration/deceleration; ideal prescribed profile. Full Report, pp. 11-12. |
| (7)-(9) | `mcar=mc+mp`; `Fcab=mcar g`; net rope/weight force from cabin and counterweight; `Δm=mcar-mcw`. | Mass kg, force N. | Lumped translational masses; upward-positive convention. |
| (10) | `Jeq=Jrotor+Jsheave/i²+(mcab+mcw)(r/i)²`. | Equivalent motor-shaft inertia kg·m². | Reflected inertia; rope/sheave ratio `i` and radius `r` required. |
| (11) | `Tideal(t)=s Δm g r/i + Jeq a(t) r/i`. | Ideal shaft torque N·m. | Direction sign `s=+1` up, `-1` down; lossless torque. |
| (12)-(13) | `ωm(t)=|v(t)| i/r`; `Pideal=Tideal ωm`. | Angular speed rad/s, power W. | Magnitude speed with signed torque preserves power sign. |
| (14)-(15) | `Tm=Pideal/ωm` for motoring; `Tm=Pideal ηm` for regeneration. | Motor torque N·m. | Direction-dependent efficiency; standstill requires special handling. |
| (16) | `Pm=Tm ωm`. | Mechanical motor power W. | `Pm>0` motoring, `Pm<0` generating. |
| (17)-(24) | Electrical speed and SPMSM d-q voltage/flux/torque equations; `ωe=pωm`; `vd`, `vq`, `ψd`, `ψq`, electromagnetic torque; SPMSM simplification `id*=0`. | V, A, Wb, rad/s, N·m. | Surface PMSM, balanced sinusoidal model, FOC, known rotor angle/parameters. Full Report, pp. 13-14. |
| (25)-(29) | Clarke/Park current-voltage transforms and AC/DC power relation `Pdc=3/2(vdid+vqiq)=Teωm`; negative DC-link sign denotes returned regenerative power. | Three-phase electrical variables. | Ideal/averaged transformations; sign convention must be consistent. |
| (30)-(38) | Averaged CCM bidirectional synchronous buck-boost: inductor differential equation, DC-link capacitor current balance, duty ratio, converter current/voltage ratio, buck/boost flow. | Duty ratio dimensionless; V, A, H, F. | CCM, complementary switches, averaged model; switching ripple omitted. |
| (36)-(43) | `mcar=mc+mp`; `Δm=mcar-mcw`; regeneration condition from opposite signs of imbalance and velocity; `Eregen=∫Pregen dt≈ΣPregen Δt`; steady case `E≈ηregen |Δm| g h`. | Energy J/Wh, power W. | Only positive recoverable power counted; efficiency aggregate. |
| (44)-(45) | `Pactual≤Pavailable`; `Ploss=Pgenerated-Pactual`. | Power W. | Converter, storage, and drive limits are hard bounds. |
| (46)-(51) | Braking torque/speed-control relations and stopping threshold; stopping can regenerate even for balanced or motoring trips if inertial braking exceeds gravitational imbalance. | Torque N·m, force N. | Deceleration profile and torque rating constrain result. Full Report, pp. 16-18. |
| (52)-(59) | Stopping mechanical/electrical power, phase energy integration, and total trip recovery as acceleration + cruise + stopping. | W and J/Wh. | Piecewise profile; low-speed cutoff and drive losses matter. |
| (60)-(81) | Battery SOC/coulomb counting, OCV/ohmic drop, polarization RC branches, charge/discharge efficiency, and ESC hysteresis state. | SOC fraction, Ah, V, A, Ω, F, s. | Battery parameters are temperature/SOC dependent; many are illustrative or assumed. |
| (82)-(85) | Supercapacitor voltage/state relation and bank scaling; minimum capacitance `Cbank ≥ 2E/(Vmax²−Vmin²)`; normalized SoE. | F, V, J, dimensionless SoE. | Series/parallel scaling and ESR must be included for power sizing. |
| (86)-(101) | Case-study mass imbalance, equivalent moving mass, force/power, DC-link efficiency, stored/returned energy, grid draw and saving fraction. | kg, N, W, Wh, fraction. | `ηs=.85`, `ηe=.90`, converter/battery path assumptions; equal-weight traffic mix. Full Report, pp. 21-25. |
| (102)-(118) | HESS battery/supercapacitor dispatch, converter limits, low-pass filter with `τf=60 s`, reserve ramp, and protection logic. | W, V, A, s, SOC. | Fixed filter is a baseline, not adaptive AI. Full Report, pp. 26-36. |
| (119)-(120) | AI feature-vector and measured-energy accounting definitions. | Data vector and energy. | Future supervisory layer; not validated or safety-critical. Full Report, pp. 39-40. |

## Physical interpretation

The model follows the energy chain:

`elevator mechanics -> motor/generator -> VSI/DC link -> bidirectional converter ->
battery/supercapacitor -> later DC-link reuse`.

The sign convention is central: positive returned power is defined at the DC link in the case
study. The model correctly distinguishes gross generated energy from energy stored and from energy
later returned to the drive.

## Engineering issues to flag separately

1. **Real interface is unresolved.** The model assumes a compatible DC-link connection, but the
   exact Altivar 71 variant, DC-link voltage window, resistor terminals, protections, and
   manufacturer permissions are missing. This is an integration blocker, not a software defect.
2. **Assumed efficiencies drive the headline saving.** The 48.7% estimate uses assumed converter
   and battery efficiencies. Replace with datasheets and measurements before claiming performance.
3. **Power and energy boundaries differ.** The 10 m case study is traction-drive-only and excludes
   standby, lighting, door, ventilation, and controller loads. Do not call it whole-elevator
   saving without extending the boundary.
4. **Traffic mix is synthetic.** Five loads x two directions, equally weighted, is not a trip log.
   A field dataset is required for representative annual energy.
5. **Battery model parameters are not all project measurements.** Temperature-dependent charge
   acceptance, ESC parameters, and storage ratings need traceable datasheets/test data.
6. **Low-speed and standstill behaviour need explicit implementation.** `ωm=0` creates a
   division/holding-torque edge case; the source text notes a special standstill treatment.
7. **Safety fallback is essential.** Storage inhibition must leave the OEM braking resistor and
   certified lift protections available. AI must not issue direct safety commands.

## Numerical results tied to equations

For the case study, the source reports 2.002 Wh mean gross regeneration, 1.826 Wh stored,
1.665 Wh returned, and 48.7% traction-drive saving at the assumed traffic mix. It also reports a
2.6 kW peak regenerative DC-link power and a 128.0 N·m full-car stop torque for the 2.5 s ramp,
inside the stated 140 N·m rating.
[Full Report/final report.pdf, printed pp. 21-24 and PDF pp. 23-25]

These are model results, not experimental validation.
