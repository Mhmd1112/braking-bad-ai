# Engineering Issue Resolution Report

**Status:** Source-based engineering disposition; not design approval.  
**Source preservation:** Original research files were not modified. No application code has been written.

## Evidence reviewed

- `project_sources/Math Model/Braking_Bad_Methodology & Problem Formulation.pdf` (MM), visually reviewed, printed pp. 2–13.
- `project_sources/analysis/Braking_Bad_Experimental_Work_and_Results.pdf` (ER), visually reviewed, 12 scanned pages. Citations below use printed page numbers; the unnumbered cover is PDF page 1.
- `reports/ENGINEERING_VALIDATION_REPORT.md` (EVR), especially §§2, 3, 4, 5 and 6.
- `reports/CANONICAL_ENGINEERING_PARAMETER_REGISTER.md` (CPR), case-study register.

## Decision table

| Issue | Status | Resolution / disposition | Consequence for calculations |
|---|---|---|---|
| Load torque sign convention | **Unresolved** | MM Eq. (24), p. 5, subtracts \(T_{L,m}\), while adjacent prose describes it as signed opposite shaft rotation; MM Eq. (23), p. 5, reports torque magnitudes. Source does not define a single signed reference that reconciles these. | Do not use the source motor dynamic equation for signed torque/power or mode classification until author/engineering sign definitions are approved. |
| Signed mass and displacement | **Partially resolved** | MM Eqs. (7)–(11), pp. 2–4, use car/counterweight masses and a direction factor \(s\), but do not define negative physical mass. ER Eqs. (1)–(4), p. 2, use \(\Delta m=m_L-\beta Q\) with an upward-positive force/velocity formulation. Adopt only as a documentation convention: masses are nonnegative magnitudes; displacement/velocity carry direction; load imbalance is signed by an explicitly declared direction. This does not amend the source equations. | A future calculation must not pass signed masses into mass/inertia terms. Signed travel and signed force/torque must be mapped consistently; the source equations remain provisional where sign meaning is unclear. |
| 2:1 roping compatibility | **Unresolved** | ER Table 2, p. 1, says 2:1 roping; MM Eqs. (10)–(12), pp. 3–4, and Eqs. (22)–(23), p. 5, do not explicitly include reeving in car/sheave kinematics or reflected inertia. The reported 120 mm sheave and 0.8 m/s paired with 254.6 rpm cannot settle the issue without the definition of effective sheave diameter, speed, and what speed the table reports. | Do not combine the case-study 2:1 specification with the MM equations as-is. Obtain reeving/rope-path drawing and confirm car speed, rope speed, sheave speed, effective diameter, and transmission ratio; derive the appropriate mapping and reflected inertia, then independently check it. |
| Counterweight assumptions | **Unresolved** | MM Eq. (8), p. 2, uses \(M_{cw}=M_c+0.5m_{rated}\). ER Table 2, p. 1, uses \(\beta=0.45\), with \(m_w=900+0.45(630)=1183.5\) kg. These can represent different systems or a changed assumption; no evidence selects one for the actual prototype. | Keep each value tied to its source/scenario. Require actual counterweight mass or approved balance factor for installation-specific predictions. |
| Motor/converter/storage efficiencies | **Requires experimental verification** | ER Table 2, p. 1, assigns shaft efficiency 0.85 and motor/drive regenerative efficiency 0.90; Table 4, p. 3, assigns DC-DC 0.95 and battery 0.96 in each direction, explicitly as assumptions. MM efficiency equations (including Eqs. 14–15, pp. 3–4, and 33–35, pp. 6–7) are conceptual/directional, not measured maps. No test records establish these values. | Do not use as verified or universal defaults. Calculations may expose them as user-selected hypothetical inputs and report sensitivity; efficiency-dependent outputs remain provisional until maps or traceable measurements are available. |
| Meaning of reported 48.7% | **Partially resolved** | ER Table 1, p. 1, and Eqs. (13)–(15), p. 4, define the ratio using returned stored energy versus modeled traction/DC-link draw. The annual table uses the same traction-drive/DC-link accounting. It excludes utility-side conversion, auxiliaries/standby, and tariffs. It is an internal modeled traction-energy reduction fraction, not a utility-meter saving fraction. The exact denominator and aggregation should be reproduced from the report's trip table before quoting beyond this definition. | May be reported only as a case-study model result at its stated DC-link traction boundary and assumptions. Do not label it “grid savings” or annual bill savings. |
| Modeled recovered energy vs measured net grid savings | **Resolved** | EVR §4 separates mechanical energy, DC-link energy, storage-port energy/state change, traction energy, and whole-elevator utility-meter energy. ER pp. 1–6 explicitly characterizes elevator quantities as analytical estimates and supplies no raw elevator acquisition or utility-meter dataset. | Use “modeled gross DC-link regeneration,” “modeled storage-port charge/return,” and “modeled traction energy reduction” as distinct quantities. Net grid savings remain unavailable until matched, measured utility-boundary data exist. |

## Issue-by-issue findings

### 1. Load torque sign convention — unresolved

MM Eq. (24), p. 5, is \(J_{eq}\,d\omega_m/dt=T_e-T_{L,m}-B_m\omega_m\). The source description says \(T_{L,m}\) is signed opposite shaft rotation, but Eq. (23), p. 5, gives \(|T_{L,m}|\) using absolute values. A signed opposing load torque subtracted in the equation can produce the wrong physical sign; a positive resisting-torque magnitude subtracted from electromagnetic torque is a different convention. Existing text does not establish which was intended.

**Required decision/evidence:** model author or responsible engineer must define positive motor rotation, positive electromagnetic torque, load torque as signed or resisting magnitude, and the sign of \(\omega_m\) in motoring and regeneration. Verify against a simple free-body diagram and at least one known operating case. Until then, retain the printed equation verbatim but disable its signed dynamic use.

### 2. Signed mass and displacement — partially resolved

MM Eq. (9), p. 2, forms \(\Delta F=(M_{cab}-M_{cw})g\); Eq. (11), p. 3, introduces direction factor \(s\); Eq. (43), p. 9, was identified in EVR as having signed-mass/distance ambiguity. ER Eqs. (1)–(4), p. 2, define \(\Delta m=m_L-\beta Q\) and use \(F_m=M_{eq}a+\Delta m g\), \(P_m=F_mv\). Their signs only have meaning after the travel-positive axis and direction of \(v,a\) are stated.

For future documentation, masses and inertias are nonnegative physical magnitudes. Direction belongs in signed position, velocity, acceleration, force, torque, or explicit direction variables—not in a negative mass. This is a convention recommendation, not a correction to any original equation. Resolve Eq. (43) with its author before reuse.

### 3. 2:1 roping — unresolved

ER Table 2, p. 1, explicitly reports 2:1 roping. MM Eq. (12), p. 4, maps \(\omega_m=|v|i/R\), and Eqs. (10)–(11), pp. 3–4, reflect translational mass through \(R/i\), without a named reeving factor. MM Eqs. (22)–(23), p. 5, likewise map car/rope force and sheave/motor quantities without explicit reeving.

The ratio cannot safely be inserted from the text alone: the drawing must establish which rope segment speed and sheave diameter are intended and how the source defines transmission ratio \(i\). Obtain the reeving drawing, drive/sheave arrangement, effective pitch diameter, and measured or nameplate speeds. Then derive velocity, acceleration, force and inertia transformations from that physical geometry. Until then, the model is not validated for the stated 2:1 case.

### 4. Counterweight mismatch — unresolved

MM Eq. (8), p. 2, prescribes a 50%-rated-payload balance as a model assumption. ER Table 2, p. 1, uses \(\beta=0.45\) for its separate 630 kg case study and calculates 1,183.5 kg from the reported 900 kg car mass. The documents do not say the case study is the same physical prototype, and no counterweight weighing record or as-built drawing was supplied.

Do not choose or average these factors. For a specific installation obtain the counterweight mass from verified drawings or weighing and the actual empty-car mass/rated load. Treat \(\beta\) as a derived descriptor only if those masses and rated capacity support it.

### 5. Efficiencies — requires experimental verification

ER Table 2, p. 1, lists 0.85 shaft and 0.90 motor/drive regenerative efficiency; Eq. (5), p. 2, multiplies them. ER Table 4, p. 3, states 0.95 converter and 0.96 battery efficiencies by direction and labels these assumptions. ER p. 5 further distinguishes analytical estimates from measurements. MM Eqs. (14)–(15), pp. 3–4, use a simplified motor efficiency in motoring/generation; it is not a measured four-quadrant efficiency map.

No source supports applying these values to another lift, nor establishes them for the physical prototype. The source's use of a regenerative efficiency for motoring is not verified. Obtain synchronized input/output power data across relevant load, speed, direction, temperature and DC/storage operating points, with instrument accuracy and integration method documented. Until then values are scenario assumptions only.

### 6. 48.7% boundary — partially resolved

ER Table 1, p. 1, reports 48.7%; Eqs. (13)–(15), p. 4, define recovered/returned energy against modeled energy draw and the associated traction energy fraction. The annualization in Table 5, p. 4, is based on trip counts and modeled traction draw. EVR §4 classifies this as traction/DC-link-level accounting, not a whole-lift meter boundary.

Thus “48.7% modeled traction-drive/DC-link energy reduction under the stated assumptions” is the defensible description. It is not net utility import reduction, export credit, or bill saving. Reproduction should preserve the report’s exact trip weighting, energy numerator and denominator. If these are not independently recomputed from source tables, describe the 48.7% as “reported by the case study,” not independently verified.

### 7. Recovered energy vs grid savings — resolved as an evidence distinction

The results PDF contains modeled energy values, not documented elevator measurements. No AC utility meter, matched baseline/recovery operating periods, auxiliary loads, rejected regeneration, or export/import accounting is supplied (ER, all pages; EVR §§3–4). Therefore no measured net grid savings can be claimed.

For future verification, record synchronized three-phase utility input energy at the elevator supply boundary, define whether auxiliaries are included, and compare baseline and regenerative modes over matched trips, traffic, schedule and environmental conditions. Separately meter DC-link and storage ports to explain losses and energy routing. Report net import reduction and any export separately.

## Required engineering inputs/decisions before model release

1. Approved signed-coordinate and torque/power convention, with free-body diagram and test cases.
2. As-built rope/reeving and drive train drawing; confirmation of sheave pitch diameter and car/rope/sheave/motor speed mapping.
3. Verified car, payload, and counterweight masses; explicit decision whether the 50% and 45% cases refer to distinct systems.
4. Motor and drive identity, machine type, ratings, parameter set, and direction/load-dependent conversion-efficiency evidence.
5. Converter topology, ratings and efficiency maps; storage datasheets, BMS limits, temperature/SOC envelope, and charge/discharge efficiency evidence.
6. Definition of each reported energy port and a reproducible 48.7% calculation from source tables.
7. Matched whole-elevator utility-boundary measurements, trip/traffic data, auxiliary/standby measurements, and instrument calibration/uncertainty records.

## Implementation gate

**Conditional GO** for a first software version limited to transparent unit conversion, user-entered geometry/mass bookkeeping, and clearly labeled ideal gravitational/kinematic scenario calculations after the sign and reeving interface is explicitly declared and reviewed. The calculations must not be presented as validated prototype performance.

**NO-GO** for releasing source-model signed motor dynamics, 2:1 case-study mechanical predictions, universal efficiency defaults, storage sizing/dispatch claims, 48.7% as grid savings, annual net grid/bill savings, or experimental validation claims. Keep these disabled or explicitly provisional until the evidence/decisions above are closed. This is a gate recommendation, not authorization to begin implementation.
