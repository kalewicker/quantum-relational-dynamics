# E03-001 · Structural bias census

[Frozen design](PROTOCOL.md) · [All signed differences and squared contributions](E03-001/summary.json) · [Raw records](E03-001) · [Reused baselines](../e02/E02-001)

All 630 new trajectories and 84 archived controls passed. Native execution and checks took 586.9 seconds. Each comparison covers the same 21 labeled representatives, weighted by orbit size out of 5,005.

## Primary contrast

Under mixed Laplacian kinetics, increasing the degree coefficient from zero to 0.5 changed the time-averaged largest-component fraction by **0.5749 percentage points RMS**, above the 0.1-point pilot threshold. The signed mean was -1.50e-13 points. The RMS measures conditional movement in either direction. The weighted population average stays fixed under this preparation.

Initial components are in vertices. Averages over times 10–20 are percentages. Changes are percentage points. The last column gives each orbit’s share of the total weighted squared response.

| Orbit | Edge mask | Labelings | Largest at start | Degree 0 | Degree 0.5 | Change | Share |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 63 | 60 | 6 | 92.0828 | 93.1981 | +1.1153 | 4.51% |
| 1 | 111 | 360 | 5 | 91.4418 | 92.6312 | +1.1894 | 30.79% |
| 2 | 303 | 360 | 6 | 93.4372 | 94.0649 | +0.6276 | 8.57% |
| 3 | 4143 | 90 | 5 | 92.8234 | 93.6892 | +0.8658 | 4.08% |
| 4 | 8239 | 360 | 6 | 94.9911 | 95.0470 | +0.0559 | 0.07% |
| 5 | 2319 | 180 | 6 | 95.1587 | 95.1045 | -0.0542 | 0.03% |
| 6 | 615 | 15 | 4 | 90.2841 | 91.2806 | +0.9965 | 0.90% |
| 7 | 1127 | 360 | 5 | 92.8509 | 93.4417 | +0.5909 | 7.60% |
| 8 | 16487 | 90 | 4 | 95.1487 | 94.4401 | -0.7086 | 2.73% |
| 9 | 2215 | 120 | 6 | 94.4610 | 94.5760 | +0.1150 | 0.10% |
| 10 | 4263 | 360 | 5 | 94.0162 | 94.3575 | +0.3413 | 2.54% |
| 11 | 8359 | 720 | 6 | 96.2243 | 95.7744 | -0.4499 | 8.81% |
| 12 | 12327 | 180 | 6 | 96.2169 | 95.7507 | -0.4662 | 2.36% |
| 13 | 20519 | 360 | 6 | 97.1272 | 96.5824 | -0.5448 | 6.46% |
| 14 | 1415 | 360 | 6 | 96.2186 | 95.8700 | -0.3486 | 2.64% |
| 15 | 5255 | 60 | 5 | 94.1585 | 93.8926 | -0.2659 | 0.26% |
| 16 | 9351 | 360 | 6 | 97.0921 | 96.6716 | -0.4205 | 3.85% |
| 17 | 17543 | 180 | 6 | 96.2174 | 95.8483 | -0.3690 | 1.48% |
| 18 | 18567 | 360 | 6 | 97.0216 | 96.5613 | -0.4603 | 4.61% |
| 19 | 28707 | 10 | 3 | 82.3458 | 85.8342 | +3.4885 | 7.36% |
| 20 | 25667 | 60 | 6 | 97.2666 | 97.0012 | -0.2654 | 0.26% |

## All registered comparisons

Every entry is an RMS in percentage points. A denotes adjacency, L Laplacian. Signs on motif terms refer to coefficients in the energy. The signed response for each individual orbit is in the full summary. The decision allowance is 0.00001 percentage points. No significance tests or configuration ranking were used.

### Change one factor from the zero-potential mixed baseline

| Intervention | A | L |
|---|---:|---:|
| Switch weight 0 | 0.1291 (above) | 0.6154 (above) |
| Switch weight 1 | 0.0657 (below) | 0.7173 (above) |
| Degree 0.5 | 0.2143 (above) | 0.5749 (above) |
| Degree 2 | 2.5249 (above) | 1.4357 (above) |
| Triangle −0.5 | 0.0573 (below) | 0.2873 (above) |
| Triangle +0.5 | 0.0856 (below) | 0.2345 (above) |
| Square −0.5 | 0.0645 (below) | 0.1897 (above) |
| Square +0.5 | 0.0449 (below) | 0.1484 (above) |

### Motifs at fixed degree coefficient 0.5

Each total compares a cell with the zero-motif center. The corner interaction subtracts both single-motif responses from the joint response per orbit before computing RMS. It describes nonadditivity of the observable under evolution.

| Triangle | Square | Total A | Total L | Interaction A | Interaction L |
|---:|---:|---:|---:|---:|---:|
| −0.5 | −0.5 | 0.1794 (above) | 0.3735 (above) | 0.0827 (below) | 0.0995 (below) |
| −0.5 | 0 | 0.1114 (above) | 0.3185 (above) | — | — |
| −0.5 | +0.5 | 0.1069 (above) | 0.3300 (above) | 0.1105 (above) | 0.1085 (above) |
| 0 | −0.5 | 0.1117 (above) | 0.1712 (above) | — | — |
| 0 | +0.5 | 0.1444 (above) | 0.1316 (above) | — | — |
| +0.5 | −0.5 | 0.1192 (above) | 0.2348 (above) | 0.0600 (below) | 0.0813 (below) |
| +0.5 | 0 | 0.1982 (above) | 0.2118 (above) | — | — |
| +0.5 | +0.5 | 0.4088 (above) | 0.2601 (above) | 0.1578 (above) | 0.0684 (below) |

### Laplacian minus adjacency with no motifs

| Degree coefficient | RMS |
|---:|---:|
| 0 | 1.5254 (above) |
| 0.5 | 0.8121 (above) |
| 2 | 2.4086 (above) |

## Audit

Discrepancies below are absolute fractions. Each grid column compares trapezoidal and projected spectral averages. The dense check covers only the two-triangle start, with 109 groups under the permutations fixing that start. It compares all 321 samples across all 21 destinations and the integrated connectivity observable. The same team ran both implementations.

| Arm | 81 | 161 | 321 | Norm | Reversal | Population | Dense mass | Dense mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A-base | 0.000144 | 4.1e-05 | 1.01e-05 | 4.77e-14 | 2.81e-13 | 8.88e-16 | 3.59e-14 | 2.78e-14 |
| A-j0 | 0.000301 | 1.88e-05 | 4.53e-06 | 4.24e-14 | 7.98e-12 | 1.61e-15 | 3.98e-14 | 1.24e-14 |
| A-j1 | 0.000141 | 1.55e-05 | 3.77e-06 | 4.86e-14 | 3.59e-13 | 9.71e-16 | 3.52e-14 | 4.25e-14 |
| A-degree | 0.000104 | 3.08e-05 | 7.21e-06 | 3.22e-14 | 2.39e-13 | 8.88e-16 | 2.92e-14 | 1.55e-15 |
| A-strong | 0.00017 | 1.52e-05 | 3.94e-06 | 4.6e-14 | 9.63e-13 | 4.15e-15 | 6.07e-14 | 2.14e-14 |
| A-trianglem | 0.000139 | 3.55e-05 | 8.5e-06 | 4.13e-14 | 4.73e-13 | 1.05e-15 | 2.66e-14 | 9.1e-15 |
| A-squarem | 0.000165 | 1.14e-05 | 3.76e-06 | 3.41e-14 | 3.88e-13 | 8.33e-16 | 2.49e-14 | 3.23e-14 |
| A-trianglep | 0.000197 | 4.33e-05 | 8.77e-06 | 4.49e-14 | 3.24e-13 | 8.33e-16 | 3.13e-14 | 2.58e-14 |
| A-squarep | 0.000261 | 1.78e-05 | 4.04e-06 | 4.6e-14 | 2.7e-13 | 9.71e-16 | 2.73e-14 | 5.11e-15 |
| L-base | 0.000636 | 1.25e-05 | 2.64e-06 | 6.1e-14 | 8.2e-13 | 3.79e-15 | 1.92e-13 | 3.3e-14 |
| L-j0 | 0.000113 | 2.34e-05 | 5.71e-06 | 6.54e-14 | 8.07e-13 | 3.12e-15 | 6.85e-14 | 9.33e-15 |
| L-j1 | 0.000751 | 1.86e-05 | 4.59e-06 | 4.39e-14 | 2.75e-12 | 5.7e-15 | 4.63e-13 | 7.76e-14 |
| L-degree | 0.000875 | 5.74e-06 | 1.47e-06 | 4.82e-14 | 8.77e-13 | 3.86e-15 | 1.14e-13 | 2.44e-15 |
| L-strong | 0.000105 | 6.47e-06 | 1.55e-06 | 3.13e-14 | 7.13e-13 | 2.53e-15 | 7.19e-14 | 2.85e-14 |
| L-trianglem | 0.000358 | 1.12e-05 | 3.91e-06 | 4.27e-14 | 2.01e-12 | 4.22e-15 | 3.03e-13 | 7.43e-14 |
| L-squarem | 0.000314 | 1.33e-05 | 5.02e-06 | 3.02e-14 | 7.33e-13 | 3.82e-15 | 1.14e-13 | 1.43e-14 |
| L-trianglep | 0.000365 | 2.26e-05 | 2.43e-06 | 5.93e-14 | 8.55e-13 | 2.23e-15 | 1.85e-13 | 3.34e-14 |
| L-squarep | 0.000535 | 6.62e-05 | 1.51e-05 | 3.25e-14 | 6.37e-13 | 3.89e-15 | 1.3e-13 | 2.8e-14 |
| A-gridmm | 0.000436 | 8.99e-06 | 2.24e-06 | 4.71e-14 | 4.02e-13 | 7.49e-16 | 2.93e-14 | 3.85e-14 |
| A-gridmz | 0.000353 | 1.13e-05 | 2.71e-06 | 2.62e-14 | 2.23e-13 | 2.75e-15 | 3.13e-14 | 1.27e-14 |
| A-gridmp | 0.000218 | 2.39e-05 | 5.93e-06 | 3.28e-14 | 3.11e-13 | 1.28e-15 | 3.46e-14 | 2.15e-14 |
| A-gridzm | 0.000504 | 9.94e-06 | 2.32e-06 | 3.97e-14 | 2.69e-13 | 6.11e-16 | 2.63e-14 | 2.22e-16 |
| A-gridzp | 0.000754 | 2.8e-05 | 5.95e-06 | 5.06e-14 | 4.48e-13 | 1.03e-15 | 3.28e-14 | 5.65e-14 |
| A-gridpm | 0.000534 | 1.88e-05 | 4.51e-06 | 5.62e-14 | 2.44e-13 | 1.05e-15 | 2.52e-14 | 2.22e-15 |
| A-gridpz | 0.000547 | 7.72e-06 | 1.83e-06 | 3.26e-14 | 3.02e-13 | 1.05e-15 | 2.56e-14 | 3.63e-14 |
| A-gridpp | 0.000215 | 7.15e-05 | 1.77e-05 | 5.27e-14 | 2.26e-13 | 1.86e-15 | 4.93e-14 | 6.95e-14 |
| L-gridmm | 0.000231 | 2.83e-05 | 6.08e-06 | 4.04e-14 | 1.32e-12 | 4.55e-15 | 2.27e-13 | 6.83e-14 |
| L-gridmz | 0.000791 | 0.000124 | 2.93e-05 | 3.73e-14 | 1.94e-12 | 2.04e-15 | 2.34e-13 | 2.42e-14 |
| L-gridmp | 0.000134 | 1.73e-05 | 4.25e-06 | 5.63e-14 | 1.29e-12 | 4.18e-15 | 1.37e-13 | 5.97e-14 |
| L-gridzm | 0.000357 | 4.81e-05 | 1.23e-05 | 2.18e-14 | 7.45e-13 | 2.39e-15 | 1.38e-13 | 1.35e-14 |
| L-gridzp | 0.00181 | 0.000105 | 2.34e-05 | 3.04e-14 | 8.87e-13 | 3.32e-15 | 1.38e-13 | 3.72e-14 |
| L-gridpm | 0.00287 | 2.31e-05 | 5.7e-06 | 2.82e-14 | 1.19e-12 | 2.11e-15 | 1.87e-13 | 7.99e-15 |
| L-gridpz | 0.00102 | 6.4e-06 | 1.6e-06 | 2.9e-14 | 1.09e-12 | 3.75e-15 | 2.64e-13 | 7.13e-14 |
| L-gridpp | 0.000984 | 1.21e-05 | 3.03e-06 | 2.21e-14 | 8.9e-13 | 2.26e-15 | 1.12e-13 | 7.77e-15 |

All arms use real, zero-flux Hamiltonians in one finite sector. The census cannot establish a preferred geometry, a coherence advantage or generalization. The next comparison remains the preselected E04 phase pair in the plan.
