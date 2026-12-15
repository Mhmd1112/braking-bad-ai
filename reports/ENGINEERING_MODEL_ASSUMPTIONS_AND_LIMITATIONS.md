# Engineering Model Assumptions and Limitations

**Purpose:** Define what may and may not be inferred from the current project equations and case-study report. This document records limitations; it does not correct source equations or authorize implementation.

## 1. Evidence hierarchy

1. **Measured:** requires traceable physical data, test conditions, instruments, calibration/accuracy, and processing method. The reviewed scanned results document supplies no verified physical elevator measurements.
2. **Datasheet verified:** requires the cited OEM document/revision and relevant rating conditions. The case-study report cites a motor catalog, but it was not included.
3. **Calculated/model-derived:** follows from equations and identified inputs; inherits their assumptions and uncertainty.
4. **Assumed/scenario:** chosen for analysis, not an observed installation.

The ER document explicitly labels elevator outputs as analytical estimates (printed p. 5), the traffic mix illustrative (p. 5), and storage values/efficiencies assumptions (printed pp. 3, 6). Its plots and tables are not evidence of instrumented elevator tests without raw records.

## 2. Mechanical model assumptions and limits

- MM Eqs. (1)–(6), pp. 2–3, prescribe idealized constant-acceleration/cruise/deceleration phases. They do not represent jerk limits, control transitions, rope elasticity, traction slip, guide friction, brake timing or measured trip profiles.
- MM Eqs. (7)–(11), pp. 2–4, simplify car/counterweight force and equivalent inertia. MM Eq. (8) fixes a 50% balance assumption; ER Table 2, p. 1, instead uses \(\beta=0.45\) for its case study. Neither is established for an actual prototype by weighing/as-built evidence.
- MM Eqs. (10)–(12), pp. 3–4, omit an explicit reeving factor in the displayed car/sheave/speed mapping, while ER Table 2, p. 1, states 2:1 roping. Do not apply these equations to the reported case configuration until a drawing defines rope path, pitch diameter and speed variables.
- MM Eq. (24), p. 5, has an unresolved load-torque sign definition. The source's magnitude equations do not settle the sign needed in the motor dynamic equation.
- MM Eq. (43), p. 9, has a signed mass/distance interpretation requiring clarification. Use nonnegative physical mass magnitudes in future model specifications, but do not rewrite the source equation without author approval.
- Reported case-study car mass, payload, speed and profile (ER Table 2, p. 1) are scenario inputs, not verified measurements.

## 3. Electrical-machine and power-electronic assumptions

- MM induction-machine equations (17)–(21), pp. 4–5, assume an induction-machine \(dq\) model and parameterization; the case-study motor type is not sufficiently established from the supplied catalog evidence to confirm compatibility.
- MM Eqs. (25)–(29), pp. 6–7, use ideal VSI/SVPWM relationships. Device voltage drops, switching/dead-time effects, thermal constraints and protection behavior are not validated by the supplied project measurements.
- MM Eqs. (30)–(35), pp. 7–8, use an averaged converter representation with assumptions such as continuous conduction and defined port directions. Converter topology, switching design, ratings and efficiency maps are not verified for an installed system.
- The case study's shaft 0.85 and motor/drive regenerative 0.90 factors (ER Table 2, p. 1), and DC-DC 0.95 and battery 0.96 path factors (ER Table 4, p. 3), are assumptions. They are not universal, experimentally determined efficiency maps.
- The case study appears to use the same motor/drive aggregate efficiency for motoring and regeneration (ER Eqs. (5)–(7), p. 2). Separate directional maps are needed; no evidence validates the equality.
- The separate case-study supercapacitor power-flow Eq. (18), p. 5, has a direction/efficiency concern documented in EVR §5.6. Keep it unresolved pending explicit current and port definitions and author review.

## 4. Storage-model assumptions

- MM battery equations (48)–(63), pp. 9–12, are model forms, not a validated pack model for an elevator. Parameter identification, chemistry, temperature, SOC range, ageing, BMS limits and data are installation-specific.
- ER's proposed 13S NMC pack and parameters (Table 6, p. 6) are assumed; the source does not provide a validating pack datasheet or test record.
- Cell P14 RMSE/charge/regeneration results (ER, pp. 6–7) are reported cell-model results, not elevator measurements. Raw cell data, test protocol, calibration and reproducible fitting evidence are absent.
- MM capacitor equations (64)–(70), pp. 12–13, include ideal constant-capacitance relationships; ESR, voltage dependence, balancing, thermal limits and converter losses affect practical usable energy.
- ER's 48 V/165 F supercapacitor and three-branch parameters (Table 6, p. 6) are assumed/model parameters. ER's HESS scenarios (pp. 8–9) are synthetic simulations and do not establish hardware performance.

## 5. Energy boundaries and claims

Keep these quantities separate:

1. Mechanical energy available at car/rope/shaft.
2. Electrical energy delivered by the motor/drive to the DC link.
3. Energy crossing the converter/storage port.
4. Change in internal battery or capacitor stored energy.
5. Energy returned from storage to the traction drive.
6. Net imported energy at the elevator utility connection.

ER Eqs. (35)–(37), p. 10, define DC-link and storage-port integrals, but port energy is not automatically internal stored-energy change. The reported 48.7% in ER Table 1, p. 1, and Eq. (14), p. 4, is a modeled traction/DC-link energy fraction based on returned energy and modeled traction draw. It does not establish a 48.7% reduction in grid imports or bills.

The sources do not provide utility-boundary import/export measurements, auxiliary/standby energy, rejected/braking-resistor energy, matched baseline/recovery periods, or tariff settlement. Net grid savings and financial savings therefore remain unavailable.

## 6. Permitted and restricted uses

### Permitted only as explicitly labeled scenario calculations

- Unit conversion and transparent arithmetic.
- Ideal gravitational potential-energy difference for user-entered masses and vertical displacement, if sign/coordinate convention is declared.
- Ideal constant-acceleration kinematics with stated initial conditions and profile inputs.
- Sensitivity calculations over user-specified assumptions, showing provenance and low/central/high scenarios as hypothetical.
- Reproduction of the case-study arithmetic while preserving its inputs and labeling outputs model-derived.

These permitted categories do not imply validation of the source's disputed torque or reeving equations.

### Must remain disabled or provisional

- Signed motor/load-torque dynamics using MM Eq. (24) until convention is approved.
- Applying MM mechanical mappings to a 2:1 roping lift until reeving geometry and ratios are reconciled.
- Selecting one counterweight factor as the actual prototype value.
- Using fixed efficiencies as verified defaults, or extrapolating prototype/case-study efficiency to other elevators.
- Battery/SC sizing, dispatch or protection claims based on assumed parameters without validated component models and safety review.
- Calling the reported 48.7% utility-grid savings, annual net savings, export revenue, or bill savings.
- Claiming experimental validation or model accuracy for a full elevator from the supplied case-study and cell simulations.

## 7. Minimum evidence to reduce limitations

- Signed-coordinate and torque convention approved with free-body diagrams and independently checked operating cases.
- As-built elevator/drive/reeving drawings and verified masses, effective sheave diameter, speed ratios and motion profile.
- Motor, inverter and converter identity, OEM data, operating-point efficiency maps, and synchronized electrical/mechanical measurements.
- Storage datasheets, BMS constraints, temperature/SOC characterization, cycling and port-energy measurements.
- Raw trip-level data including direction, payload, speed, DC-link voltage/current, storage-port voltage/current and auxiliary loads.
- Matched utility-meter import/export data for baseline and regenerative operation under comparable traffic and schedule.
- Instrument calibration, sample rate, synchronization, uncertainty budget, and reproducible data-reduction procedure.

Until these are supplied, conclusions must remain bounded to ideal equations or explicitly hypothetical case-study scenarios.
