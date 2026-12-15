# Updated Canonical Engineering Parameter Register

**Revision purpose:** Apply the issue-resolution dispositions without altering original values or equations. Values below remain installation/scenario-specific; none should be treated as universal defaults.

## Status definitions

- **Measured:** traceable physical measurement with method/instrument evidence.
- **Calculated:** derived from stated inputs or equations.
- **Assumed:** scenario input, simplification, or unverified report value.
- **Missing:** not available from reviewed sources.
- **Requires experimental verification:** a proposed/claimed value lacking appropriate test evidence.

Confidence refers to the source transcription/classification, not to real-world representativeness.

## Canonical case-study parameters and energy outputs

| Parameter / symbol | Definition | Value | Unit | Source and location | Evidence status | Confidence / limitation |
|---|---|---:|---|---|---|---|
| Rated payload \(Q\) | Case-study rated capacity | 630 | kg | ER, Table 2, printed p. 1 | Assumed / reported input | Medium transcription; not prototype-verified |
| Empty car mass \(m_c\) | Case-study empty-car mass | 900 | kg | ER, Table 2, p. 1 | Assumed / reported input | No weighing record |
| Counterweight factor \(\beta\) | Payload fraction in case-study balance relation | 0.45 | — | ER, Table 2, p. 1 | Assumed | Conflicts with MM 0.50 assumption; do not reconcile by choosing one |
| Counterweight mass \(m_w\) | \(m_c+\beta Q\) in case study | 1,183.5 | kg | ER, Table 2, p. 1 | Calculated | Arithmetic is reproducible; inputs unverified |
| Main-model balance factor | Rated payload fraction | 0.50 | — | MM, Eq. (8), printed p. 2 | Assumed | A model convention, not evidence of actual installation |
| Roping ratio | Case-study reeving | 2:1 | — | ER, Table 2, p. 1 | Reported, unverified | Mechanical equation compatibility unresolved |
| Car speed \(v\) | Case-study nominal travel speed | 0.80 | m/s | ER, Table 2, p. 1 | Assumed / reported input | Not measured |
| Sheave diameter | Reported diameter | 120 | mm | ER, Table 2, p. 1 | Assumed / reported input | Pitch/effective diameter not specified |
| Sheave speed | Speed associated with case-study | 254.6 | rpm | ER, Table 2, p. 1 | Reported / derived pairing | Mapping to car speed unresolved for 2:1 |
| Shaft efficiency \(\eta_s\) | Case-study mechanical efficiency | 0.85 | — | ER, Table 2, p. 1 | Assumed; requires experimental verification | No measured map |
| Motor/drive regenerative efficiency \(\eta_e\) | Case-study regeneration factor | 0.90 | — | ER, Table 2, p. 1 | Assumed; requires experimental verification | Not a general motor/drive value |
| Aggregate efficiency \(\eta_{total}\) | \(\eta_s\eta_e\) | 0.765 | — | ER, Eq. (5), p. 2 | Calculated from assumptions | Arithmetic only |
| DC-DC efficiency | Charge/discharge conversion factor | 0.95 each direction | — | ER, Table 4, p. 3 | Assumed; requires experimental verification | No converter datasheet/map/test |
| Battery efficiency | Charge/discharge factor | 0.96 each direction | — | ER, Table 4, p. 3 | Assumed; requires experimental verification | No battery test evidence |
| One-way storage-path efficiency | Product \(0.95\times0.96\) | 0.912 | — | ER, Table 4, p. 3 | Calculated from assumptions | Not experimentally validated |
| Storage round-trip path efficiency | Charge and discharge path product | 0.832 | — | ER, Table 4, p. 3 | Calculated from assumptions | Not experimentally validated |
| Gross DC-link regeneration | Mean modeled regeneration | 2.002 | Wh/trip | ER, Table 1, p. 1 | Calculated scenario output | Not measured energy |
| Annual gross DC-link regeneration | 500 trips/day × 365 days in case study | 365.4 | kWh/year | ER, Table 1, p. 1; Table 5, p. 4 | Calculated scenario output | Traffic assumed |
| Battery-side charge energy | Modeled energy crossing battery-side path | 1.826 | Wh/trip | ER, Table 1, p. 1; Eqs. (11), (15), p. 4 | Calculated scenario output | Uses assumed efficiencies |
| Returned storage energy | Modeled energy delivered back to drive | 1.665 | Wh/trip | ER, Table 1, p. 1; Eq. (12), p. 4 | Calculated scenario output | Not internal stored-energy delta or measured output |
| Mean traction DC-link draw | Modeled draw per trip | 3.421 | Wh/trip | ER, Table 3, p. 3 | Calculated scenario output | Not utility input energy |
| Annual traction DC-link draw | At scenario 500 trips/day | 624.4 | kWh/year | ER, Table 5, p. 4 | Calculated scenario output | Excludes whole-elevator boundary items |
| Reported energy-reduction fraction | Returned energy / modeled traction draw per ER Eq. (14) | 48.7 | % | ER, Table 1, p. 1; Eq. (14), p. 4 | Reported calculated result | Traction/DC-link model boundary only; not measured grid savings |
| Net utility-meter savings | Matched baseline vs recovery energy reduction | Not available | kWh, % | ER, all pages; EVR §4 | Missing | Requires whole-elevator meter comparison |
| Auxiliary/standby energy | Non-traction loads and idle use | Not available | W, kWh | ER, all pages | Missing | Required for whole-elevator net impact |
| Direct elevator measurements | Traceable voltage/current/speed/load/energy data | None identified | varies | ER, all 12 pages | Missing | Report identifies analytical estimates; no raw measured elevator data |

## Parameter-definition and model-governance register

| Parameter / symbol | Canonical definition for future documentation | Unit | Source reference | Status / decision |
|---|---|---|---|---|
| Physical masses \(m_c,m_w,m_p\) | Nonnegative mass magnitudes; direction is not encoded by negative mass | kg | MM, Eqs. (7)–(9), pp. 2–3; ER, Eqs. (1)–(4), p. 2 | Convention recommendation; do not alter original equations; clarify Eq. (43) with author |
| Signed vertical coordinate \(z\) | A declared upward- or downward-positive coordinate; velocity and acceleration follow the same axis | m | MM, Eqs. (1)–(6), pp. 2–3; ER, Fig. 1, p. 2 | Direction convention must be explicitly selected before signed calculations |
| Reeving ratio | Physical rope-path relationship among car, rope, sheave and motor speeds/forces | dimensionless ratio(s) | ER, Table 2, p. 1; MM, Eqs. (10)–(12), pp. 3–4 | Missing mapping/drawing; 2:1 case is not approved for current equations |
| \(T_{L,m}\) | Motor-side load torque with declared signed reference, or positive resisting magnitude—one definition only | N·m | MM, Eqs. (23)–(24), p. 5 | Unresolved; signed dynamic equation must remain disabled |
| \(\omega_m\) | Motor angular velocity with declared sign, not magnitude, where torque/power sign is evaluated | rad/s | MM, Eqs. (12), (16), (24), pp. 4–5 | Source uses magnitude in some mappings; author decision needed for unified signed use |
| Electrical/mechanical efficiency maps | Direction-, operating-point-, temperature- and boundary-specific conversion ratios | dimensionless | MM, Eqs. (14)–(15), pp. 3–4; ER, Tables 2 and 4, pp. 1, 3 | Assumed values only; obtain datasheets and experimental validation |
| Gross mechanical regenerative energy | Mechanical energy available at a specified shaft/rope/car boundary | J or Wh | MM, Eqs. (13), (16); ER, Eqs. (3)–(9), pp. 2–3 | Model quantity, not DC-link energy |
| Gross DC-link regenerative energy | Energy crossing the DC bus toward the storage/braking branches | J or Wh | ER, Eqs. (5)–(9), pp. 2–3; Eqs. (35)–(36), p. 10 | Modeled case-study output; no instrument trace |
| Storage-port energy | Signed integral at declared storage voltage/current ports | J or Wh | ER, Eq. (37), p. 10 | Port transfer; not necessarily internal retained energy |
| Stored-energy change | Change in battery electrochemical state estimate or capacitor energy, after defining state model | J or Wh | MM, Eqs. (48)–(70), pp. 9–13 | Model-dependent; battery/SC values not hardware-validated |
| Traction DC-link energy reduction | Difference in modeled traction energy at DC-link boundary | J or Wh, % | ER, Eqs. (13)–(15), p. 4 | 48.7% belongs here only, subject to case-study assumptions |
| Net grid energy saving | Difference in imported energy at defined utility meter over matched conditions, accounting for exports consistently | kWh | Not available in reviewed sources | Missing; must be measured |

## Register governance

1. Preserve source-value, source-unit, page, evidence class, and any conversion/derivation as separate fields in any later data system.
2. Do not silently replace the MM 0.50 balance factor with ER's 0.45, or vice versa.
3. Do not call reported scenario outputs measured, even where arithmetic is reproducible.
4. No current source provides a verified measured parameter for elevator electrical energy recovery or net grid savings.
