# Engineering Engine V1 Test Results

## Execution

Command:

```text
python -m unittest discover -s engineering/tests -v
```

**Result:** 11 tests ran; all 11 passed (0 failures, 0 errors). Runtime: 0.001 s. Python `unittest` exited successfully.

## Reference calculations included

- Gravitational energy: \(1000\times9.80665\times10=98{,}066.5\ \mathrm{J}\).
- Constant-acceleration case: \(v_0=0\), \(a=0.5\ \mathrm{m/s^2}\), \(t=4\ \mathrm{s}\) gives \(x=4\ \mathrm m\), \(v_f=2\ \mathrm{m/s}\).
- Sensitivity example: \(m=100\) or \(200\ \mathrm{kg}\), \(\Delta h=2\ \mathrm m\), using standard gravity.

These are reference calculations, not experimental elevator results.
