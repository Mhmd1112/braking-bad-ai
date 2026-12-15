# Missing Information and Verification Plan

## Critical blockers before real deployment

1. Obtain the exact elevator and Altivar 71 nameplates, manuals, wiring diagrams, DC-link
   voltage limits, braking-resistor terminals, and OEM integration approval.
2. Confirm whether the proposed storage branch can be connected without invalidating lift
   certification, functional safety, EMC, or braking protection.
3. Log real trips with synchronized timestamps: direction, payload/load estimate, speed,
   acceleration, DC-link voltage/current, AC input power, braking-resistor activity, and
   storage voltage/current/temperature.
4. Replace the equal-weight traffic mix with a statistically representative trip distribution
   by time of day, direction, payload, and operating mode.
5. Measure or obtain certified efficiencies for motor, drive, converter, battery charging and
   discharging, and supercapacitor path.

## Important model uncertainties

- Balance factor and counterweight may differ from the analytical 0.45 case.
- The report's selected 130 N·m machine point and 140 N·m rating need nameplate confirmation.
- The 2.6 kW peak is model-specific; peak current and voltage depend on the real drive and
  stopping profile.
- Battery thermal behaviour and cold-weather acceptance are not validated for the proposed pack.
- The 13S NMC/80 Ah and 48 V/165 F choices are proposed configurations, not installed hardware.
- Whole-elevator energy is unknown because standby, doors, lighting, ventilation, and controls are
  outside the traction-only baseline.
- AI inputs, labels, forecast horizon, retraining policy, and acceptance criteria are not defined.

## Conflicts to preserve in the data model

Do not collapse these into a single value:

- balance factor: generalized methodology discusses 50%; case study uses 45%;
- elevator/building energy share: several literature ranges;
- gearless PMSM, induction, DC motor, and active-rectifier examples from different papers;
- 220 V, 650 V, 500-800 V, 48 V, and 12 V values from different systems;
- analytical case-study results versus external literature results versus experimental claims.

## Recommended evidence workflow

For each parameter, store:

`parameter -> value -> unit -> source file -> page/section/table -> provenance
(measured/assumed/literature/calculated) -> uncertainty -> validation status`.

The first acceptance test should compare measured DC-link energy and storage-port energy for
individual trips against the physics model. Only after this passes should annual savings,
economic value, or AI optimization be reported.

## Experimental PDF status

`analysis/Braking_Bad_Experimental_Work_and_Results.pdf` is present and non-empty, but text
extraction returned only 267 characters for 12 pages. This is not evidence that the file is empty;
it indicates image/scanned content or an extraction problem. Its plots, axes, units, sample counts,
and tables must be visually reviewed/OCR'd and manually transcribed with page references.
