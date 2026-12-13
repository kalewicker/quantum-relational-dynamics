# E04-001 · Conditional flux sensitivity

[Frozen protocol](PROTOCOL.md) · [Signed contrasts](E04-001/summary.json) · [Operator checks](E04-001/operators.json) · [Raw records](E04-001) · [Archived zero phase](../e03/E03-001/L-gridzm.gz)

## Primary comparison

For each of 21 starting graphs we averaged the expected fraction of vertices in the largest component over times 10–20. We subtracted zero phase from π/4 before taking the root mean square, weighted by label counts out of 5,005. The result was **0.27099 percentage points**, above the 0.1-point pilot threshold with a 0.00001-point numerical allowance. The signed mean was 1.09e-13 points.

The census has no start-sampling uncertainty. The numerical allowance is an engineering margin. The pilot measures sensitivity to synthetic flux at one size and one preparation ensemble. It cannot establish coherence necessity, extended geometry or replication.

## Contributions by start

Starting size is in vertices. Time averages are percentages. Changes are percentage points. Share is the fraction of the weighted squared difference. The final column marks the three largest contributions, with orbit ID breaking ties.

| Orbit | Mask | Labelings | Starting size | Zero | π/4 | Change | Share | Top three |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 63 | 60 | 6 | 93.13162 | 93.26220 | +0.13057 | 0.28% |  |
| 1 | 111 | 360 | 5 | 92.26659 | 92.88028 | +0.61369 | 36.89% | 1 |
| 2 | 303 | 360 | 6 | 94.05380 | 94.19829 | +0.14449 | 2.04% |  |
| 3 | 4143 | 90 | 5 | 93.48839 | 93.61904 | +0.13065 | 0.42% |  |
| 4 | 8239 | 360 | 6 | 95.15830 | 95.10886 | -0.04944 | 0.24% |  |
| 5 | 2319 | 180 | 6 | 95.08585 | 95.04962 | -0.03623 | 0.06% |  |
| 6 | 615 | 15 | 4 | 90.38799 | 91.58864 | +1.20065 | 5.88% |  |
| 7 | 1127 | 360 | 5 | 93.26232 | 93.57057 | +0.30825 | 9.31% | 3 |
| 8 | 16487 | 90 | 4 | 94.73228 | 94.96928 | +0.23700 | 1.38% |  |
| 9 | 2215 | 120 | 6 | 94.44902 | 94.71005 | +0.26102 | 2.22% |  |
| 10 | 4263 | 360 | 5 | 94.26256 | 94.30837 | +0.04580 | 0.21% |  |
| 11 | 8359 | 720 | 6 | 95.97291 | 95.84904 | -0.12387 | 3.01% |  |
| 12 | 12327 | 180 | 6 | 95.92554 | 95.77151 | -0.15403 | 1.16% |  |
| 13 | 20519 | 360 | 6 | 96.73542 | 96.54585 | -0.18957 | 3.52% |  |
| 14 | 1415 | 360 | 6 | 95.79733 | 95.58494 | -0.21240 | 4.42% |  |
| 15 | 5255 | 60 | 5 | 93.88822 | 94.19051 | +0.30230 | 1.49% |  |
| 16 | 9351 | 360 | 6 | 96.64781 | 96.38145 | -0.26636 | 6.95% |  |
| 17 | 17543 | 180 | 6 | 95.83717 | 95.64479 | -0.19237 | 1.81% |  |
| 18 | 18567 | 360 | 6 | 96.65502 | 96.51595 | -0.13907 | 1.89% |  |
| 19 | 28707 | 10 | 3 | 85.04565 | 82.67830 | -2.36736 | 15.25% | 2 |
| 20 | 25667 | 60 | 6 | 97.05757 | 96.74764 | -0.30994 | 1.57% |  |

## Conditional flows

Forward is the time-averaged probability of being connected when the initial graph was drawn uniformly from 1,345 disconnected graphs. Backward starts uniformly among 3,660 connected graphs and measures disconnection. Each arm uses the same 321-point grid. These are snapshot probabilities, with no intermediate measurements. The last column is the change in the forward percentage relative to zero phase.

| Arm | RMS vs zero (pp) | Forward | Backward | Forward Δ (pp) |
|---|---:|---:|---:|---:|
| Zero | 0.000000 | 62.54082% | 22.98290% | +0.00000 |
| Pure gauge | 0.000000 | 62.54082% | 22.98290% | +0.00000 |
| π/4 | 0.270988 | 64.31356% | 23.63435% | +1.77274 |
| −π/4 | 0.270605 | 64.31356% | 23.63435% | +1.77274 |
| π/2 | 0.316231 | 64.07955% | 23.54836% | +1.53873 |
| π | 0.247948 | 62.50380% | 22.96929% | -0.03702 |

Only π/4 versus zero is primary. Negative π/4 checks time reversal. The other angles are exploratory. The directional probabilities are constrained by the exact identity 1345 × forward = 3660 × backward at every time.

## Controls and numerical audit

All 105 new trajectories and 21 archived controls passed. The run took 185.6 seconds including controls and audits. Support, diagonal, transition magnitude, orientation, Hermiticity and the first two energy moments were checked across all labeled states. The π/4 intervention has a loop phase of -3.141593 radians on the directed mask sequence 63 → 126 → 366 → 111 → 123 → 63.

Pure gauge changed destination probabilities by at most 1.79e-13 and integrated fractions by 3.6e-14. The largest difference between the label-weighted joint transition array at π/4 and the transpose at −π/4 was 2.02e-15.

Entries below are maximum absolute errors in fraction units. The three grid columns compare trapezoidal averages with the projected spectral integral. The dense check uses an independent edge-set construction for the two-triangle start only. Both implementations were operated by the same team.

| Arm | 81 | 161 | 321 | Norm | Reversal | Population | Flow balance | Dense mass | Dense mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Zero | 0.000357 | 4.81e-05 | 1.23e-05 | 2.18e-14 | 7.45e-13 | 2.39e-15 | 3.91e-15 | 1.19e-13 | 1.62e-14 |
| Pure gauge | 0.000357 | 4.81e-05 | 1.23e-05 | 2.73e-14 | 8.23e-13 | 2.87e-15 | 6.41e-15 | 1.44e-13 | 3.13e-14 |
| π/4 | 0.000163 | 1.5e-05 | 5.18e-06 | 5.63e-14 | 8.44e-13 | 2.29e-15 | 3.89e-15 | 8.52e-14 | 4.11e-15 |
| −π/4 | 0.000172 | 1.17e-05 | 5.03e-06 | 2.95e-14 | 8.99e-13 | 3.28e-15 | 9.08e-15 | 8.44e-14 | 1.44e-14 |
| π/2 | 5.73e-05 | 3.15e-05 | 8.09e-06 | 4.5e-14 | 1.07e-12 | 2e-15 | 2.25e-15 | 1.72e-13 | 8.03e-14 |
| π | 4.41e-05 | 5.83e-05 | 1.46e-05 | 3.42e-14 | 8.22e-13 | 3.14e-15 | 5.38e-15 | 1.03e-13 | 8.33e-15 |
