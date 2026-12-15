# General-Purpose Regenerative Elevator Engineering Platform

**Status:** Design proposal for engineering approval. No software has been implemented.

## 1. Purpose and scope

The product is a **General-Purpose Regenerative Elevator Engineering Consultant**. It should assess different elevator configurations in different buildings, answer user questions about energy, savings, cost, payback, configuration comparisons and missing inputs, and explain results with traceable evidence.

The existing prototype, research, experimental measurements, mathematical models and datasheets are **reference knowledge and validation resources**. They are not default specifications for every user case, and prototype performance is not a universal commercial-elevator efficiency factor.

The product provides engineering analysis and decision support. It is not an elevator controller, safety system, code-compliance certification, or substitute for qualified engineering review and OEM approval.

## 2. Two knowledge layers

### Layer A — Project-specific knowledge base

Holds the team's:

- Prototype configuration and equipment evidence.
- Experimental measurements, test conditions, instrument metadata and uncertainty.
- Research documents, original equations and citations.
- Datasheets and project-specific validation records.

Records must retain original-file identity, version/hash, page/table/figure locator, extraction/OCR status, source type, evidence status and reviewer. OCR-derived values remain unverified until checked against page images. A project query can refer to this knowledge; a general user case cannot inherit its parameters unless the user explicitly requests a prototype-based comparison.

### Layer B — General engineering analysis engine

Holds parameterized engineering model families, their equations, input schemas, applicability envelopes, validation evidence and known limitations. It accepts case-specific user inputs, uploaded specifications and eligible approved defaults. The engine chooses a model compatible with the described elevator rather than assuming the prototype's motor, drive, converter, storage, counterweight or electrical arrangement.

Keep the layers connected by provenance references, not by implicit parameter sharing. A prototype parameter may be used in a general case only after explicit selection and clear labeling as a reference or hypothetical input.

## 3. Generalized system architecture

```text
User request / documents
          |
AI conversation and case orchestrator
          |                         \
Case input + provenance service      Layer A project knowledge retrieval
          |
Configuration and model applicability resolver
          |
Deterministic engineering calculation services (Layer B)
          |
Validation, uncertainty, scenario and boundary checks
          |
Results, explanation, citations, missing-data questions and report
```

Cross-cutting services:

- **Model registry:** versioned equations, supported configurations, required inputs, validation range and exclusions.
- **Source/default registry:** technical source, jurisdiction/geography, publication/revision date, applicability and review status for any default.
- **Audit trail:** case inputs, input status, user confirmations, transformations, model/version, warnings and output lineage.
- **Security and separation:** per-case data access and explicit separation of project-private material from user-provided case data.

Retrieval may support explanations and candidate parameter extraction. It must not directly alter an engineering case or replace deterministic calculation.

## 4. Engineering modules

1. **Building Configuration** — floor count and elevations, travel height, served floors, number of elevators, operating schedule, trip origin/destination distribution and building-load context.
2. **Elevator Mechanical Model** — car/payload/counterweight, roping and reeving, sheave, gear train, inertia, friction, speed and acceleration profiles, and mechanical losses.
3. **Motor and Drive Model** — motor family and nameplate, drive/rectifier/inverter topology, operating limits, efficiency/loss maps and braking behavior. Use a model family appropriate to the motor; do not apply induction-machine equations to a PMSM without a suitable model.
4. **Regenerative Energy Estimation** — determine time intervals with power flowing from mechanical load to electrical system; integrate per-trip gross generated energy and identify curtailment/dissipation.
5. **Electrical Conversion and Storage** — represent the actual selected path: resistor, regenerative grid interface, battery, supercapacitor or hybrid system; calculate conversion losses, power limits and storage state.
6. **Annual Energy Consumption** — aggregate trip classes and trip counts, schedule, operating days, standby and auxiliary loads, with an explicitly chosen energy boundary.
7. **Economic Feasibility** — use applicable tariff, demand charges, equipment and installation cost, maintenance, replacements, degradation, analysis horizon and financial assumptions.
8. **Environmental Impact** — estimate operational avoided emissions from net energy and a sourced, location- and time-appropriate emissions factor; avoid implying lifecycle impact unless lifecycle data is included.
9. **Scenario Comparison** — compare configurations on identical boundaries, traffic assumptions, service requirements, tariff and analysis horizon; report tradeoffs and ranges.
10. **Technical Recommendations** — state candidate architecture/components and prerequisites conditionally, with required ratings/data, limitations and human review. Recommendations are not purchase specifications or approval to modify an operating lift.
11. **Equipment Cost Database** — catalog costs for drives, regenerative systems, converters, storage, installation and commissioning. Each record carries equipment/configuration scope, currency, country/region, cost basis, source, date, validity, inclusions/exclusions and confidence. Accept user-provided quotations as case-specific inputs; do not treat them as general market prices.
12. **Electricity Tariff Database** — catalog electricity prices by country/region, customer class and effective period, including time-of-use schedules, demand charges, export compensation, grid connection/export restrictions and sources.
13. **Elevator Traffic Simulation** — generate trip sequences or aggregate trip classes from origin/destination distributions, occupancy/load distributions, direction, daily trip counts, peak/off-peak periods and operating hours. Support simplified aggregate and detailed trip/event modes.
14. **Uncertainty and Sensitivity Analysis** — identify uncertain inputs, calculate low/central/high cases where justified, and quantify sensitivity to tariff, traffic, load and efficiency. Hypothetical cases must never be presented as measured outcomes.

## 5. Input parameters and units

Internally normalize to SI. For every input preserve the entered/source value, original unit, normalized value, conversion, source locator, status, uncertainty, timestamp and confirmation state.

| Parameter group | Examples | Canonical units |
|---|---|---|
| Building / geometric | floor count; floor elevations; travel height; served-floor set; number of lifts | count; m |
| Mechanical | empty car mass; rated payload; counterweight mass; suspension ratio; sheave radius; gear ratio; inertia; friction/efficiency | kg; dimensionless; m; kg·m²; N, N·m; fraction |
| Motion / operation | speed; acceleration; jerk; trip distance/time; direction; load distribution; trips by trip class; operating days | m/s; m/s²; m/s³; m; s; kg; trips/day; days/year |
| Motor / drive | motor type; rated power, voltage, current, speed, torque; pole pairs; drive rating; DC-link voltage; resistor rating | W; V; A; rpm or rad/s; N·m; count; Ω |
| Converter | topology; voltage/current/power limits; inductance; resistance; capacitance; switching frequency; efficiency/loss map | V; A; W; H; Ω; F; Hz; fraction |
| Storage | technology; capacity; voltage window; charge/discharge power and current; SOC/SoE; ESR; temperature range and cycle limits | Wh or J; V; W; A; fraction; Ω; °C |
| Economic | energy tariff; demand charge; installation/capital cost; maintenance; replacement; lifetime; discount rate | currency/kWh; currency/kW; currency; years; fraction/year |
| Environmental | emissions factor and applicability period | kg CO₂e/kWh |
| Equipment cost records | equipment category/model; quotation or listed cost; installation/commissioning scope; country/region; currency; source and quote date; validity and inclusions | currency; ISO currency code; country/region; date |
| Tariff records | customer class; energy rate; time-of-use periods; demand charge; export compensation/restrictions; effective dates and source | currency/kWh; currency/kW; local time zone; dates |
| Traffic | origin/destination distribution; average occupancy/load distribution; daily trips; trips per period/direction; operating hours; peak/off-peak definitions | probability/fraction; kg or % rated load; trips/day; hours; local time |
| Uncertainty | interval/distribution; confidence/quality; correlation where known; source and rationale | parameter's native unit; distribution metadata |

The model may require additional fields depending on topology and requested result. Examples: motor efficiency map, grid export permission/compensation, storage charge acceptance, brake-resistor duty, trip-pair distribution, traffic profile and auxiliary demand. These cannot be presumed from floor count or rated capacity alone.

## 6. Input status and missing-data handling

Use explicit, non-interchangeable statuses:

- **Measured** — observed value with measurement channel, condition and instrument evidence.
- **Datasheet Verified** — matched to the correct equipment/model and cited datasheet revision/page.
- **User Supplied** — stated by the user but not independently verified.
- **Derived** — calculated from identified inputs and equation/version.
- **Approved Default** — source-backed, applicable to the stated configuration and jurisdiction/date, explicitly displayed.
- **Assumed Scenario** — illustrative value chosen for a named hypothetical scenario, never presented as measured.
- **Unknown** — not supplied or validated.

For each request, the model resolver produces a calculation-specific required-input list. The assistant should ask for high-impact missing items first, preferably grouped into a short follow-up. It can offer:

1. Wait for the missing specification or uploaded datasheet.
2. Proceed with a narrower calculation supported by known inputs, clearly describing what it omits.
3. Run an explicitly hypothetical scenario with visible assumptions and sensitivity ranges.

Unknown is not zero. Conflicting sources remain visible and should trigger clarification or parallel-case comparison. Extracted datasheet/OCR values should include page locators and require confirmation when model numbers, units or table association are ambiguous.

## 7. Model selection, boundaries and limitations

Treat a case as composable components, not a fixed reference elevator. Candidate configuration dimensions include:

- Geared or gearless mechanical drive; counterweight present or absent; configurable counterweight ratio and suspension/reeving.
- Supported motor families (e.g. induction or PMSM only where an appropriate validated model and parameters exist).
- Conventional resistor dissipation, grid-regenerative drive, storage-connected DC link, or supported combinations.
- Battery, supercapacitor or hybrid storage only when topology and ratings are specified.
- Measured trip profiles or explicitly labeled parameterized motion profiles.

Each model must declare:

- Required inputs and accepted units.
- Applicable topology/configuration and operating range.
- Calibration and independent validation evidence.
- Assumptions and excluded effects.
- Validity checks and uncertainty treatment.

The existing project model is a candidate source for the configuration it describes. It does not on its own establish a general model for every motor type or elevator topology. If a requested configuration is unsupported, the platform must explain why and not return a false-precision point estimate. It may report a bounded partial result only if system boundary and omitted losses are explicit.

### Required energy boundaries

Always state whether reported energy is measured/calculated at:

- Mechanical shaft or rope.
- Motor electrical terminals.
- Drive/DC link.
- Converter storage port.
- Storage after charge/discharge losses.
- Utility meter / building boundary.

Do not label gross generated energy as net energy saved. Annual savings should account for energy actually reused/exported, losses, clipping/curtailment, traffic, standby loads and the selected boundary.

### Equipment cost database and quotations

Maintain separate records for drive, regenerative-system, converter, storage, installation and commissioning costs. Each record should identify the equipment or scope, rating/capacity basis, country/region, currency, source or quote identifier, issue/observation date, validity/expiry, inclusions/exclusions, tax/shipping treatment if known, and whether the amount is a budget estimate or firm quotation.

Attach user quotations to the relevant case. Preserve their date, scope, currency and validity; they are not generalized prices and must not silently overwrite market records. Compare or aggregate costs only when the scope and capacity basis are compatible. Any currency conversion must use an explicitly selected, dated exchange-rate source and disclose the conversion date.

### Electricity tariff database

Key tariff records by country, region/utility, customer class and effective dates. Store energy rates, time-of-use periods and local time zone, demand-charge basis/interval, fixed charges if modeled, export compensation, eligibility conditions, grid connection/export restrictions, and source/version.

Annual economics must map energy imports, self-consumption and export to the applicable tariff periods and rules. Do not assume exported energy is allowed or compensated at the retail import rate. If location, customer class or current tariff is unknown, ask for a bill/tariff schedule or show explicitly hypothetical tariff scenarios. Historical analysis may use expired records only when their historical period is appropriate.

### Elevator traffic simulation

- **Simplified aggregate mode:** calculate trip classes from supplied origin/destination or distance bins, direction, load/occupancy classes and trip counts per period. It is suitable for screening but does not represent trip sequencing, queues, dispatch or congestion.
- **Detailed trip/event mode:** replay measured logs or generate a time-stamped sequence using origin/destination distributions, occupancy/load distribution, daily trips, direction, peak/off-peak periods and operating hours. Evaluate each event with the selected elevator model. Dispatch and queueing are included only when a separately validated model and its inputs are available.

Keep measured traffic logs separate from synthetic traffic. Synthetic schedules, distributions and sequences are simulated/hypothetical and labeled as such. Report how traffic assumptions affect annual energy, demand peaks and economics; do not treat a synthetic profile as a measured building record.

### Uncertainty and sensitivity

Track material uncertainties including trip counts/traffic, load distribution, mechanical and conversion efficiency, storage charge acceptance, tariff, export compensation and installed cost. Store the basis and provenance for each range or distribution.

Calculate low, central and high scenarios only when bounds are justified by measurements, datasheets, sourced ranges or user-approved assumptions. State how each scenario was constructed. Use probabilistic propagation only when distributions and dependencies are defensible; otherwise use transparent interval or scenario analysis. Show sensitivity to tariff, traffic, load and efficiency, and propagate it to recovered energy, annual savings and payback. Do not label scenario bounds as statistical confidence intervals without a valid statistical basis.

Every output is identified as measured, calculated from measured inputs, source/default based, or hypothetical scenario. Low/central/high estimates involving assumed inputs remain scenario results—not measured results. Never choose uncertainty bounds to favor a desired savings or payback result.

## 8. AI tool-calling workflow

1. **Classify intent:** energy estimate, annual savings, cost/payback, comparison, component explanation, or data-gap assessment.
2. **Select/create case:** capture building/elevator identity, configuration and analysis boundary; do not silently select the team's prototype.
3. **Gather inputs:** ask targeted conversational questions and accept structured data or documents.
4. **Extract with evidence:** propose values from nameplates/datasheets/measurements with exact locator and confidence; preserve raw material and request confirmation when uncertain.
5. **Resolve required data:** use the requested calculations and candidate model to identify missing/contradictory/high-impact inputs; ask before proceeding if material.
6. **Resolve model applicability:** select a compatible registered model and disclose its envelope, assumptions and exclusions.
7. **Run deterministic tools:** invoke typed, unit-aware calculations and scenario/economic tools. The language model is not the numeric source of truth.
8. **Validate outputs:** check physical bounds, sign consistency, energy balance, limits, provenance, uncertainty and out-of-domain conditions.
9. **Explain and cite:** return values with units, statuses, boundary, method, source evidence, uncertainty, missing data and next steps. Clearly distinguish general references from project-specific validation.

For a simple prompt such as “10-floor building,” the AI should not infer elevator speed, car mass, payload distribution, traffic or drive topology. It should ask for material inputs or offer a scenario whose assumed values and outputs are labeled hypothetical.

For annual-cost requests, also resolve country/region, customer class, tariff effective date and export rules; retrieve dated cost evidence only for a compatible scope or request quotations. For annual-energy requests, select simplified or detailed traffic mode and distinguish observed logs from generated scenarios. Before low/central/high analysis, disclose the basis and status of uncertain inputs.

## 9. Prototype validation and generalization

The prototype is a **validation dataset**, not a universal template. Validation must first determine what is actually present in the prototype and which values are measured, calculated, simulated or assumed.

Recommended validation sequence:

1. Verify equipment identity, sensors, calibration, raw records, test conditions and sign conventions.
2. Match each model output to the same physical measurement boundary and time interval.
3. Compare trip-level power/energy, storage energy and losses where observed; report residuals, bias, error metrics and measurement uncertainty.
4. Separate parameter fitting/calibration records from held-out validation runs.
5. Document the validated ranges of load, direction, speed, trip length, temperature and operating mode.
6. Maintain a validation record by model version and prototype configuration.

Do not extrapolate prototype efficiency, measured energy, converter response, storage behavior or annual savings to other commercial systems. For another elevator, require its own specifications and select an applicable model; any transfer of parameters must be justified, explicitly confirmed and sensitivity-tested.

## 10. Verification and quality controls

- Dimensional/unit checking and explicit conversions at import/export.
- Golden cases and independent hand calculations for supported equations.
- Tests for positive/negative travel, motoring/regeneration, load balance, acceleration, zero speed, and each power-conversion direction.
- Energy conservation checks at every defined boundary; report unaccounted residual rather than hiding it.
- Bounds and model-domain checks for speed, torque, voltage, current, temperature, SOC/SoE and component ratings.
- Reproducible scenario runs with input/model versions, source references and calculation lineage.
- Human engineering review of canonical equation transcriptions, defaults and model releases.

## 11. Limitations and human review

The platform should identify outputs as estimates, not guarantees. Site-specific energy results require credible operational data; financial results require local cost/tariff inputs; emissions require a valid factor; equipment selection requires ratings and installation constraints. Applicable standards, safety codes, grid interconnection, fire protection and OEM requirements need separate, qualified review. The platform must not command a live elevator or bypass the OEM braking/protection path.

## 12. Proposed delivery gates

1. **Engineering foundation:** validate prototype evidence, transcribe canonical equations, establish units/signs/system boundaries, and approve model applicability records.
2. **General case and data layer:** define reusable building/elevator schemas, provenance/status handling, document intake and missing-input dialogue.
3. **Baseline analysis:** implement only broadly supported, independently checked mechanical and energy equations with clear boundaries.
4. **Configuration-specific models:** add motor/drive and converter/storage families as evidence, parameters and tests become available.
5. **Cost and tariff services:** add dated, geography-specific cost/tariff records and case-level quotation support.
6. **Traffic simulation:** add simplified trip aggregation, then detailed event simulation only where inputs and models are validated.
7. **Uncertainty and sensitivity:** add justified low/central/high cases and sensitivity outputs with clear scenario labels.
8. **Annual/economic/environmental analysis:** add only with explicit traffic, tariff, cost and emissions inputs.
9. **AI consultant:** enable retrieval-grounded explanations and tool calling after deterministic tools and review gates are established.

**Approval requested before implementation.**
