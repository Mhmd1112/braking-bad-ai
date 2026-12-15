# Canonical Engineering Parameter Register

**Purpose:** Evidence-controlled register for engineering validation. This is not a universal elevator specification and is not an implementation input schema.

## Status and confidence rules

- **Measured:** directly recorded by a documented instrument during a physical test. No physical elevator measurements are verified in the supplied results PDF.
- **Calculated:** arithmetic or model-derived from identified inputs; not an independent measurement.
- **Assumed:** explicitly selected for a model/scenario or illustrative case.
- **Missing:** not supplied or not verifiable from the reviewed files.
- Confidence describes confidence in the transcription/evidence classification, not confidence that a scenario represents a real installation.

Source shorthand:
- **EM** — `project_sources/analysis/Braking_Bad_Experimental_Work_and_Results.pdf` (12 scanned pages; citations below use printed page numbers).
- **MM** — `project_sources/Math Model/Braking_Bad_Methodology & Problem Formulation.pdf` (13 pages; printed page numbers).

## Case-study and prototype-related register

| Parameter / symbol | Definition | Value | Unit | Source document and page | Status | Confidence / verification |
|---|---|---:|---|---|---|---|
| Elevator make/model | Case-study elevator identifier | Alberto Sassi G-180 T3 | — | EM, Table 2, p. 1 | Assumed / reported case input | Medium transcription; source catalog not supplied |
| Motor type | Case-study drive-machine type | Gearless, 20 poles | — | EM, Table 2, p. 1 | Assumed / reported case input | Medium; not independently verified |
| Rated motor power | Reported motor rating | 3.5 | kW | EM, Table 2, p. 1 | Datasheet-referenced, unverified | Catalog cited but absent |
| Motor torque | Reported selected-point torque | 130 | N·m | EM, Table 2, p. 1 | Datasheet-referenced, unverified | Catalog and operating point absent |
| Rated payload, \(Q\) | Nominal passenger/load capacity | 630 | kg | EM, Table 2, p. 1 | Assumed / reported case input | Not a verified prototype measurement |
| Empty car mass, \(m_c\) | Mass of empty car | 900 | kg | EM, Table 2, p. 1 | Assumed / reported case input | No weighing record |
| Counterweight factor, \(\beta\) | Fraction of rated payload used in counterweight design | 0.45 | dimensionless | EM, Table 2, p. 1 | Assumed / reported case input | Conflicts with MM 50% convention; resolve configuration |
| Counterweight mass, \(m_w\) | \(m_c+\beta Q\) | 1,183.5 | kg | EM, Table 2, p. 1; derived from reported \(m_c,\beta,Q\) | Calculated | Arithmetic verified; inputs not physically verified |
| Roping ratio | Reported suspension arrangement | 2:1 | ratio | EM, Table 2, p. 1 | Assumed / reported case input | Reeving mapping in model requires clarification |
| Car speed, \(v\) | Case-study travel speed | 0.80 | m/s | EM, Table 2, p. 1 | Assumed / reported case input | Not measured |
| Sheave diameter, \(D\) | Reported sheave diameter | 120 | mm | EM, Table 2, p. 1 | Assumed / reported case input | No drawing/datasheet supplied |
| Sheave speed | Speed paired with case-study car speed | 254.6 | rpm | EM, Table 2, p. 1 | Reported / model-derived pairing | Verify reeving and effective diameter |
| One-way travel distance | Case-study motion profile distance | 10 | m | EM, Table 2, p. 1; Fig. 1, p. 2 | Assumed scenario input | Not a measured trip |
| Acceleration/deceleration time | Profile segment duration | 2.5 | s each | EM, Table 2, p. 1 | Assumed scenario input | Not measured |
| Cruise distance | Profile constant-speed segment | 8 | m | EM, Table 2, p. 1 | Assumed scenario input | Not measured |
| Linear acceleration, \(a\) | Profile acceleration magnitude | 0.32 | m/s² | EM, Table 2, p. 1 | Calculated from profile | Model input consistency only |
| Shaft efficiency, \(\eta_s\) | Case-study mechanical path efficiency | 0.85 | dimensionless | EM, Table 2, p. 1 | Assumed | No test/datasheet validation |
| Motor/drive regeneration efficiency, \(\eta_e\) | Case-study regenerative conversion efficiency | 0.90 | dimensionless | EM, Table 2, p. 1 | Assumed | No measured port data |
| Aggregate efficiency, \(\eta_{total}\) | Product \(\eta_s\eta_e\) | 0.765 | dimensionless | EM, Eq. (5), p. 2 | Calculated from assumptions | Arithmetic verified, physical value unverified |
| Traffic load fractions | Illustrative payload bins | 0, 25, 45, 75, 100% of \(Q\) | % of rated payload | EM, Table 2, p. 1; limitation p. 5 | Assumed | Equal weighting is illustrative, not observed traffic |
| Trips per day | Annualization scenario | 200 / 500 / 800 | trips/day | EM, Table 5, p. 4 | Assumed scenarios | No trip counter/log |
| Operating days | Annualization factor | 365 | days/year | EM, Table 5, p. 4 | Assumed | Scenario convention |
| Mean DC-link regenerated energy | Gross modeled regenerative energy per one-way trip | 2.002 | Wh/trip | EM, Table 1, p. 1 | Calculated | Not a measurement |
| Annual gross DC-link regeneration | At 500 trips/day and 365 days/year | 365.4 | kWh/year | EM, Table 1, p. 1 | Calculated | Not utility-meter savings |
| Battery-side charge energy | Modeled energy entering battery-side path | 1.826 | Wh/trip | EM, Table 1, p. 1; Eqs. (11), (15), p. 4 | Calculated | Uses assumed conversion efficiencies |
| Energy returned to drive | Modeled storage-to-drive energy | 1.665 | Wh/trip | EM, Table 1, p. 1; Eq. (12), p. 4 | Calculated | Not measured or equal to stored internal energy |
| Baseline traction DC-link draw | Modeled average traction draw | 3.421 | Wh/trip | EM, Table 3, p. 3 | Calculated | Does not include whole-elevator auxiliaries |
| Annual baseline traction draw | At 500 trips/day, 365 days/year | 624.4 | kWh/year | EM, Table 5, p. 4 | Calculated | Scenario output |
| Traction-drive saving fraction | \(E_{ret}/E_{draw}\) at stated model boundary | 48.7 | % | EM, Table 1, p. 1; Eq. (14), p. 4 | Calculated | Not grid-meter savings |
| Peak regenerative DC-link power | Case-study peak | about 2.6 | kW | EM, pp. 2, 4–5 | Calculated | Plot/model result; not instrument reading |
| Converter efficiency | Storage DC-DC, each direction | 0.95 | dimensionless | EM, Table 4, p. 3 | Assumed | Explicit modeling assumption |
| Battery efficiency | Battery path, each direction | 0.96 | dimensionless | EM, Table 4, p. 3 | Assumed | Explicit modeling assumption |
| One-way storage-path efficiency | Product \(0.95\times0.96\) | 0.912 | dimensionless | EM, Table 4, p. 3 | Calculated | Arithmetic verified from assumed values |
| Round-trip storage-path efficiency | Product of charge/discharge paths | 0.832 | dimensionless | EM, Table 4, p. 3 | Calculated | Arithmetic verified from assumed values |
| Battery pack | Proposed case-study pack | 13S NMC, 48 V nominal, 80 Ah | V, Ah | EM, Table 6, p. 6 | Assumed | No pack datasheet/test evidence supplied |
| Battery current limits | Charge/discharge limits in model | 80 / 160 | A | EM, Table 6, p. 6 | Assumed | Not verified against a manufacturer limit |
| Supercapacitor bank | Proposed modeled bank | 48 V / 165 F; operating window 24–48 V | V, F | EM, Table 6, p. 6 | Assumed | No hardware verification |
| Elevator electrical measurements | Phase/DC bus voltage and current under test | Not supplied | V, A | EM, all 12 pages | Missing | No instrument records or traceable readings |
| Motor speed measurement | Measured speed under test | Not supplied | rpm | EM, all 12 pages | Missing | Case-study speed is a reported scenario value |
| Payload/load measurement | Weighed car/passenger load during test | Not supplied | kg | EM, all 12 pages | Missing | Case-study load bins are illustrative |
| Utility-meter energy | Matched baseline/recovery imported energy | Not supplied | kWh | EM, all 12 pages | Missing | Required to establish grid savings |
| Auxiliary/standby energy | Door, controller, lighting, standby, etc. | Not supplied | W, kWh | EM, all 12 pages | Missing | Required for whole-elevator net savings |
| Trip direction/load distribution | Observed trip-level traffic dataset | Not supplied | trips, load fraction | EM, p. 5 | Missing | Report explicitly calls traffic mix illustrative |

## Mathematical-model symbols and evidence status

The following symbols are defined or used in the source equations. The equations are not measurement records. Their detailed equation-by-equation review and page references are in [ENGINEERING_VALIDATION_REPORT.md](ENGINEERING_VALIDATION_REPORT.md), section 5.

| Symbol / parameter group | Definition / unit | Source | Status / note |
|---|---|---|---|
| \(m_c,m_w,m_p\) | Car, counterweight, payload masses / kg | MM, pp. 2–4; EM, p. 1 | Model variables; installation-specific values missing or case-study assumed |
| \(Q,\beta\) | Rated payload / kg; counterweight fraction / dimensionless | MM, pp. 2–4; EM, p. 1 | Different balancing conventions/values need reconciliation |
| \(h,v,a,t\) | Vertical displacement / m; velocity / m·s⁻¹; acceleration / m·s⁻²; time / s | MM, pp. 2–4 | State/profile variables; actual prototype traces missing |
| \(g\) | Gravitational acceleration / m·s⁻² | MM, p. 2 | Physical constant; implementation should make convention explicit |
| \(r,D\) | Effective sheave radius / m; diameter / m | MM, pp. 2–4; EM, p. 1 | Geometry/configuration; effective reeving relation unresolved |
| \(T,\tau\) | Force/torque variables / N, N·m | MM, pp. 2–4 | Sign depends on chosen positive direction; source wording requires clarification |
| \(J,\omega,\alpha\) | Rotational inertia / kg·m²; angular speed / rad·s⁻¹; angular acceleration / rad·s⁻² | MM, pp. 3–4 | Machine-specific data absent; mapping to linear side depends on transmission/reeving |
| \(P,E\) | Power / W; energy / J or Wh | MM, pp. 3–5; EM, pp. 1–5 | Must declare boundary/port and sign; mechanical, DC-link, storage, and grid energies are distinct |
| \(V,I,R,C\) | Voltage / V; current / A; resistance / Ω; capacitance / F | MM, pp. 5–13; EM, pp. 6–9 | Topology and reference directions must be fixed; most prototype values not measured |
| \(L,f_s,d\) | Inductance / H; switching frequency / Hz; duty ratio / dimensionless | MM, converter sections, pp. 7–9 | Converter-specific values missing; averaged equations assume idealized continuous operation unless stated |
| \(SOC,SOE\) | State of charge / dimensionless or %; stored energy / J or Wh | MM, pp. 9–13 | Model states, not direct energy-meter readings |
| \(\eta\) | Efficiency / dimensionless | MM, pp. 4–9; EM, pp. 1–4 | Direction- and boundary-specific; values must be measured or sourced, not generalized |

## Evidence cautions

1. No row labeled **Measured** is asserted for elevator performance: the reviewed scanned report describes analytical estimates and scenarios, and provides no traceable physical elevator measurement set.
2. Values called “datasheet-referenced” remain unverified until the cited manufacturer catalog/datasheet is supplied and its exact revision/page is checked.
3. Case-study annual energy and savings values are calculated outputs conditional on illustrative traffic, assumed efficiencies, and a traction/DC-link boundary.
4. Cell-model error statistics and HESS plots in EM, pp. 6–9 are reported model/simulation results; raw datasets and protocols are absent. They are not elevator prototype measurements.
5. Do not copy these case-study parameters into a general-purpose engine as defaults. A future engine must preserve their evidence class and request installation-specific inputs.
