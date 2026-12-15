# Engineering Engine V1 Test Results

## Execution

Command:

```text
rtk proxy python -m unittest discover -v
```

**V1.1 final integrity-check result:** 26 tests ran; all 26 passed (0 failures, 0 errors, 0 skipped). Runtime: 0.004 s. Python `unittest` exited successfully.

The suite covers NaN/infinity and non-numeric values; huge integer float-conversion overflow; unit-registry mutation attempts; conversion overflow and underflow; inconsistent Quantity SI metadata; absolute-temperature and temperature-difference behavior; temperature below absolute zero; zero travel cases and extremely small speed; invalid provenance and uncertainty dimensions; Parameter/Provenance/Quantity immutability when retained externally; scenario input/result/comparison-view mutation attempts; duplicate scenario/input/result handling; surrounding-whitespace identifier rejection; legacy untyped result loading; mandatory result typing for new records; SI-normalized comparison; dimension and semantic result-type mismatches; and invalid sensitivity case labels, mappings, values and outputs.

No tests were skipped. No warnings were emitted by the final test run. No pytest, linter, type checker, or coverage command was run for V1.1.

## Reference calculations included

- Gravitational energy: \(1000\times9.80665\times10=98{,}066.5\ \mathrm{J}\).
- Constant-acceleration case: \(v_0=0\), \(a=0.5\ \mathrm{m/s^2}\), \(t=4\ \mathrm{s}\) gives \(x=4\ \mathrm m\), \(v_f=2\ \mathrm{m/s}\).
- Sensitivity example: \(m=100\) or \(200\ \mathrm{kg}\), \(\Delta h=2\ \mathrm m\), using standard gravity.

These are reference calculations, not experimental elevator results.

## Engineering Data Contract V1.0 historical result

Command executed from the project root:

```text
rtk proxy python -m unittest discover -v
```

**V1.0 result:** 37 tests ran; all 37 passed (0 failures, 0 errors, 0 skipped). Runtime reported by `unittest`: 0.006 s. Exit code: 0. Output contained no warnings. This was the prior data-contract implementation.

No linter, type checker, coverage tool, ingestion test, PDF/Excel parser, or physical engineering validation was run. The data-contract tests establish software validation behavior only; they do not validate an elevator design or calculate energy/savings.

## Engineering Data Contract V1.1 — Engineering Basis & Evidence

Exact command executed from the project root:

```text
rtk proxy python -m unittest discover -v
```

**Current result:** 47 tests ran; all 47 passed (0 failures, 0 errors, 0 skipped). Runtime reported by `unittest`: 0.009 s. Exit code: 0. No warnings appeared in output.

New coverage verifies typed power/voltage/counterweight/suspension/storage basis, missing/unknown basis reporting, energy boundary/direction/interval requirements, source document metadata, unresolved and explicitly resolved source conflicts, candidate preservation, extraction review without promotion, prototype/general scope isolation, and V1.0 loading/migration.

No PDF/Excel parser, ingestion workflow, type checker, linter, coverage tool, or engineering performance validation was run. Passing tests establish contract behavior only and do not establish engineering validity.

## Foundation review follow-up — 2026-12-09

Exact command executed from the project root before changes and again after implementation:

```text
rtk proxy python -m unittest discover -v
```

- **Baseline before changes:** 51 tests ran; 51 passed, 0 failed, 0 errors, 0 skipped. Runtime: 0.009 s.
- **Final after changes:** 54 tests ran; 54 passed, 0 failed, 0 errors, 0 skipped. Runtime: 0.009 s.

The three added test methods cover (1) absent versus explicitly unknown suspension configuration, (2) rejection of numeric uncertainty metadata for text/boolean fields while retaining dimension-compatible numeric uncertainty, and (3) V1.0 `PrototypeDataset` load, serialization, explicit migration, and preservation of unknown basis metadata. The full suite also reruns existing unknown-value, unit, and serialization tests.

No type checker, linter, coverage runner, or engineering-performance validation was run. Passing software tests do not constitute engineering validation.
