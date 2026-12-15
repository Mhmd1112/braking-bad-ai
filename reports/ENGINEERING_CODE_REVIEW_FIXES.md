# Engineering Engine V1 — Code Review Fixes

## Scope

Focused validation and code-quality pass only. No engineering capability or equation was added or changed. Original research files remain untouched.

## Changes

### Units and quantities

- Centralized numeric checks for finite real numbers; booleans and non-numeric values are rejected.
- Detects non-finite conversion outputs and representational overflow/underflow.
- `Quantity` validates supported source units, matching dimensions, expected SI unit, finite values, and consistency of normalized SI value against original value/unit.
- Absolute temperature (`degC`, `K`) is represented separately from temperature difference (`delta_degC`, `delta_K`). Absolute temperatures below 0 K are rejected; temperature differences may be negative.
- Unsupported unit identifiers remain explicit errors.

### Kinematics

- Ensures calculated distance, time, displacement, and final velocity are finite; overflow and underflow are reported as engineering input errors.
- Positive distance at zero speed is rejected. Zero distance returns zero time, including the zero-speed/zero-distance case. Zero speed and/or zero elapsed time in the distance function returns zero distance.
- Tiny positive speeds are accepted only if the resulting travel time remains representable and finite.
- Docstrings define signed 1-D velocity/acceleration on a shared axis and retain the existing idealized model limitations.

### Parameters and provenance

- Requires a non-empty caller-supplied source label, valid parameter name/status, and consistent status/value combinations.
- Uncertainty must be a normalized, finite, non-negative `Quantity` with the same dimension as the associated parameter. Unknown parameters cannot have uncertainty values.
- No provenance is invented for user inputs; the calling user/system must identify the actual origin.

### Scenarios and sensitivity

- Rejects duplicate scenario names, duplicate scenario inputs and duplicate result names instead of silently replacing data.
- Scenario result values are normalized/validated at capture; comparisons expose SI comparison values and reject incompatible dimensions while permitting equivalent units.
- Scenario outputs remain classified as hypothetical scenario calculations.
- Sensitivity analysis validates evaluator, non-empty labels, mappings, input names/values, and finite numeric evaluator output. Evaluators receive read-only case mappings.
- Evaluation remains deterministic and makes no probabilistic uncertainty claims.

## Verification

Command:

```text
python -m unittest discover -s engineering/tests -v
```

Observed result: **21 tests passed, 0 failures, 0 errors**. Full details and coverage summary are in [ENGINEERING_TEST_RESULTS.md](ENGINEERING_TEST_RESULTS.md).

## Restrictions retained

No regenerative-energy calculation, motor/converter efficiency, battery performance estimate, 2:1 mechanical dynamics, grid/financial calculation, or modification to the approved engineering equations was introduced.
