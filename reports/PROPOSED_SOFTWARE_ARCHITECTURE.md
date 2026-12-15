# Proposed Software Architecture

**Status:** Revised design proposal; implementation has not started.

## Product goal

Build a **General-Purpose Regenerative Elevator Engineering Consultant** for different elevators and buildings. The team's prototype and research are evidence/validation resources, not universal equipment specifications or defaults.

The system separates:

- **Layer A — Project-specific knowledge:** original research, prototype configuration, measurements, equations, datasheets and validation records with page-level provenance.
- **Layer B — General engineering engine:** versioned, parameterized models with explicit configuration applicability and validation envelopes.

No prototype parameter is silently copied into an unrelated elevator case. AI retrieves evidence and orchestrates tools; deterministic engineering functions remain the numerical authority.

## Generalized engineering modules

1. **Building Configuration** — floors, elevations, travel, served floors, elevator count, operating schedule and building context.
2. **Elevator Mechanical Model** — car/payload/counterweight, roping, sheave, gearing, inertia, friction and motion.
3. **Motor and Drive Model** — configuration-appropriate motor/drive equations, ratings, loss maps, braking and DC-link behavior.
4. **Regenerative Energy Estimation** — signed power-flow classification, per-trip integration, gross generation, recovered energy and curtailment.
5. **Electrical Conversion and Storage** — resistor, grid-feedback, converter, battery, supercapacitor or hybrid models when supported.
6. **Annual Energy Consumption** — traffic-weighted energy, standby/auxiliary loads and explicit energy boundary.
7. **Economic Feasibility** — tariff-aware cash flow, investment, maintenance, replacement, degradation, payback and optional lifecycle metrics.
8. **Environmental Impact** — operational emissions from sourced energy factors, with lifecycle claims separated.
9. **Scenario Comparison** — consistent comparison across elevator configurations, traffic and energy paths.
10. **Technical Recommendations** — conditional design options, missing inputs, component requirements and human review.
11. **Equipment Cost Database** — drives, regenerative systems, converters, storage, installation and commissioning costs; currency, country/region, cost basis, source, date, validity, inclusions/exclusions and confidence.
12. **Electricity Tariff Database** — country/region, utility/customer class, energy rates, time-of-use periods, demand charges, export compensation, grid restrictions, effective dates and sources.
13. **Elevator Traffic Simulation** — simplified trip-class aggregation or detailed time-stamped trip simulation/replay.
14. **Uncertainty and Sensitivity Analysis** — uncertainty register, justified low/central/high cases, propagation and sensitivity to tariff, traffic, load and efficiency.

## Data, provenance and status schema

Each parameter and database record includes value, native/source unit, normalized SI value, source/evidence locator, source date/version, geography and applicability where relevant, uncertainty, status, confirmation state and transformation history.

Statuses are distinct: **Measured**, **Datasheet Verified**, **User Supplied**, **Derived**, **Approved Default**, **Assumed Scenario**, and **Unknown**. Uploaded/OCR-extracted values remain candidates until checked/confirmed as needed. Unknown is not zero. User quotations remain case-private unless explicitly contributed for broader reuse.

## Cost, tariff and traffic services

### Equipment cost and quotation service

Maintain separate, scope-aware records for drive, regenerative retrofit/system, converter, storage, installation and commissioning. Record model/rating basis, currency, country/region, price type, source/quote ID, issued/observed date, validity, inclusions/exclusions, taxes/shipping treatment if known and confidence. Normalize currencies only through an explicitly selected dated conversion source. Preserve user quotation scope/date and attach it to its case; do not promote one quote to a generic market price.

### Tariff service

Key tariff schedules by country, region/utility, customer class and effective dates. Represent fixed and energy charges, time-of-use periods and local time zone, demand-charge interval/basis, export compensation and eligibility, and grid connection/export restrictions. Model self-consumption, import and export separately. Do not assume export is allowed or credited at retail rates. Expired records are not current defaults.

### Traffic simulation service

- **Simplified aggregate mode:** user-provided trip classes/counts by origin/destination or distance, direction, load/occupancy and time block. Fast screening; no trip sequencing, queues or dispatch dynamics.
- **Detailed trip mode:** replay measured logs or generate time-stamped events from origin/destination distribution, average occupancy/load distribution, daily trips, direction, peak/off-peak periods and operating hours. Evaluate trips individually; include dispatch/queueing only with a separately validated model.

Keep measured traffic and synthetic traffic separate. Generated scenarios must be labeled simulated/hypothetical and should be calibrated against observed logs where available.

## Uncertainty and sensitivity service

Register uncertain parameters with range/distribution, source, rationale, quality and correlation/dependence where known. Typical drivers include tariff, traffic/trips, occupancy/load, motor/drive/conversion efficiency, storage acceptance, export compensation and installation cost.

Compute low/central/high cases only when bounds have a defensible basis (measurement, datasheet, cited source or user-approved scenario). Otherwise ask for data or label an illustrative hypothetical case. Use statistical propagation only when distributions/dependencies are justified; otherwise use interval/scenario analysis. Rank sensitivities and propagate effects to trip/annual energy, cost savings and payback. Do not report scenario bounds as confidence intervals unless supported statistically.

Every result is tagged as measured, calculated from measured inputs, source/default based, or hypothetical scenario. Assumed cases are never displayed as experimental measurements.

## AI tool-calling workflow

1. Classify the question and identify requested outputs and boundary.
2. Create/select an elevator/building case, separate from project prototype records.
3. Collect conversational inputs and uploaded specifications; extract candidate values with source locators.
4. Resolve the selected model's required inputs, conflicts, unit validity and applicability; ask targeted questions for material gaps.
5. For cost/economics, resolve country/region, customer class, tariff period, export rules and cost scope; retrieve applicable dated records or request user quotations.
6. For annual energy, select simplified or detailed traffic mode; identify observed versus synthetic profiles.
7. Select a registered model family and disclose its assumptions, validation range and exclusions.
8. Call deterministic, unit-aware calculation tools; run physical bounds, sign, energy-balance and out-of-domain checks.
9. Run requested scenarios/sensitivity with each uncertain input's status visible.
10. Return results, units, boundary, citations, inputs/statuses, assumptions, uncertainty, missing information and next question. AI cannot invent inputs or override a calculation/protection check.

## Model applicability and safety boundaries

Support only model families with documented inputs, configuration envelope, validation evidence and exclusions. The project's induction motor model must not be forced onto PMSM or other motors without a suitable model. The selected energy path must reflect the actual or explicitly hypothetical topology. If information or model coverage is insufficient, ask, provide a qualified partial result, or decline a numerical estimate rather than imply false precision.

State whether energy is measured/calculated at the mechanical shaft/rope, motor terminals, DC link, converter/storage port, storage after losses, or utility/building meter. Gross generated energy is distinct from net energy saved. Grid export and compensation require tariff and interconnection evidence.

No live elevator actuation, safety-system modification, bypass of OEM braking/protection, or claim of code compliance is in scope.

## Prototype validation and generalization

Validate the prototype only within its confirmed equipment and operating range. Verify measurement channels/calibration, operating conditions, equations and boundaries; compare modeled and measured values at matching interfaces; report residuals, uncertainty and held-out validation. Maintain validation results per model version and configuration.

Do not extrapolate prototype efficiency, converter response, storage behavior, trip energy or annual savings to all elevators. Other cases require case-specific parameters, compatible validated models and explicit uncertainty.

## Architecture components

- **AI conversation/orchestrator:** intent classification, case state, adaptive questions and tool routing.
- **Case/configuration service:** per-building/elevator records, scenario versions and input provenance.
- **Layer A project knowledge service:** source ingestion, OCR/image review, citations, measurements and prototype validation.
- **Layer B model registry:** equations, parameter schemas, applicability, validation range and exclusions.
- **Cost and tariff data services:** dated/geographic records, user quotations and source tracking.
- **Traffic simulation service:** observed trip-log replay or labeled synthetic scenarios.
- **Deterministic engineering services:** mechanical, motor/drive, regeneration, conversion/storage, annual energy, economic, environmental and comparison calculations.
- **Uncertainty service:** interval/distribution management, scenario generation, sensitivity and propagation.
- **Results/audit service:** reproducible calculations, citations, warnings and report export.

## Delivery gates

1. Validate research/prototype evidence, equations, sign/units conventions, boundaries and model applicability.
2. Establish case schemas, provenance/status workflow and Layer A/Layer B separation.
3. Implement only independently checked baseline engineering models.
4. Add motor/drive and conversion/storage configurations as data and validation become available.
5. Add versioned cost/tariff services and case-level quotation support.
6. Add simplified traffic aggregation, then validated detailed traffic simulation.
7. Add uncertainty/sensitivity, economics and environmental reporting with explicit input bases.
8. Add AI tool orchestration and conversational missing-data collection.
9. Expand only through reviewed validation gates, including security, privacy and qualified engineering review.

## Acceptance principles

- Every material result has reproducible inputs, model version, boundary and provenance.
- Cost/tariff records are date-, currency-, geography- and scope-aware.
- Measured and synthetic traffic are never conflated.
- Hypothetical or assumed scenarios are visibly labeled in all result views and exports.
- Sensitivity ranges have a stated evidential basis and are not presented as measured results.
- Unsupported configurations trigger a limitation or follow-up, not a misleading precise number.
