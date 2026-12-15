# E07-S01 · PASS

[Registration](REDUCTION.md) · [Numerical checks](E07-S01/measurements.json) · [Cell inventory](E07-S01/summary.json) · [Checksums](E07-S01/sha256.json)

## Numerical equivalence

The six-vertex comparison used all 21 ordinary starts at zero phase, pure gauge and π/4. A permutation may group two labeled graphs only if it also fixes the chosen start. The start itself always occupies a single coordinate. Each block uses a normalized uniform vector over its members.

| Maximum absolute error | Observed | Limit |
|---|---:|---:|
| Operator identity HP = PB | 5.33e-15 | 1e-12 |
| Reduced Hermiticity | 1.78e-15 | 1e-12 |
| Destination probability | 1.45e-13 | 1e-10 |
| Integrated largest-component fraction | 7.36e-14 | 1e-10 |

The comparison covered 424,683 destination probabilities and 63 integrated means. The reduced solver reproduced the [full solver](rehearsal-results.md) RMS of 0.270988 percentage points. Both solvers share the full Hamiltonian and evolution routine. This is an engineering check on existing data.

## Cost

| Quantity | Full R01 | Reduced S01 | Decrease |
|---|---:|---:|
| Coordinates summed over starts per arm | 105,105 | 36,759 | 65.0% |
| Sum of cell durations (s) | 287.32 | 98.18 | 65.8% |
| Supervised elapsed time (s) | 85.80 | 48.79 | 43.1% |

The two runs used the same four-worker schedule at different times. Each reduced cell still constructs the full sparse operator and checks every row. A wave waits for its slowest worker. For example, the two-triangle start has 109 coordinates while the asymmetric start retains all 5,005.

In a post-run scheduling calculation, summing the longest recorded cell in each wave gives 38.14 seconds in the original order. Sorting starts by decreasing dimension within each stage gives 28.85 seconds if individual times remain fixed. This omits setup outside cells and possible changes to resource contention. The second schedule was not run.

## Per-start checks

Each row reports the worst error across the three arms. Order counts the vertex permutations fixing that start. Dimension counts reduced coordinates.

| Start | Mask | Order | Dimension | Probability error | Mean error |
|---:|---:|---:|---:|---:|---:|
| 0 | 63 | 12 | 528 | 5.02e-14 | 1.05e-14 |
| 1 | 111 | 2 | 2641 | 2.41e-14 | 1.18e-14 |
| 2 | 303 | 2 | 2641 | 1.42e-14 | 2.12e-14 |
| 3 | 4143 | 8 | 720 | 4.42e-14 | 4.55e-15 |
| 4 | 8239 | 2 | 2641 | 1.43e-14 | 1.2e-14 |
| 5 | 2319 | 4 | 1406 | 2.01e-14 | 2.92e-14 |
| 6 | 615 | 48 | 164 | 5.24e-14 | 7.36e-14 |
| 7 | 1127 | 2 | 2641 | 1.59e-14 | 1.47e-14 |
| 8 | 16487 | 8 | 762 | 5.42e-14 | 5.71e-14 |
| 9 | 2215 | 6 | 870 | 2.61e-14 | 1.07e-14 |
| 10 | 4263 | 2 | 2535 | 1.6e-14 | 3.2e-14 |
| 11 | 8359 | 1 | 5005 | 0 | 0 |
| 12 | 12327 | 4 | 1406 | 2.72e-14 | 1.94e-14 |
| 13 | 20519 | 2 | 2641 | 3.14e-14 | 1.27e-14 |
| 14 | 1415 | 2 | 2535 | 1.03e-14 | 3.13e-14 |
| 15 | 5255 | 12 | 528 | 3.9e-14 | 1.62e-14 |
| 16 | 9351 | 2 | 2641 | 3.4e-14 | 1.75e-14 |
| 17 | 17543 | 4 | 1353 | 1.56e-14 | 1.59e-14 |
| 18 | 18567 | 2 | 2535 | 2.29e-14 | 2.14e-14 |
| 19 | 28707 | 72 | 109 | 1.45e-13 | 4.88e-14 |
| 20 | 25667 | 12 | 457 | 4.67e-14 | 1.37e-14 |

Frozen at `7b03fce`. Run `.venv/bin/python -m e07.reduced --verify` to check both archives. The F02 resource limit stands. All seven-vertex confirmation cells remain unstarted. A separate resource screen must account for the distribution of reduced dimensions, full operator construction, adaptive subdivision and wave waits.
