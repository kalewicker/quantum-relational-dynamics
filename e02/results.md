# E02-001 · PASS

Frozen at `ad8524180c1fe590239a3c223b4bf80d82e17af6`. [Protocol](PROTOCOL.md) · [Raw records](E02-001) · [Full precision summary](E02-001/summary.json)

## Registered contrast

Time-averaged largest-component fraction, t = 10–20. Each difference is Laplacian minus adjacency. Values below are percentage points. The threshold is 0.1 percentage points. The mixed arm is primary.

| Rule | Weighted RMS | Weighted signed mean | Threshold decision |
|---|---:|---:|---|
| R1 | 1.172933 | 3.51e-13 | above |
| R2 | 1.328123 | -1.72e-13 | above |
| mixed | 1.525368 | -8.95e-14 | above |

## Census by initial orbit

Mask uses lexicographic edge bits. Size is the number of labelings. Initial is the largest component in vertices. R2 block is the reachable labeled count under switches. Both mixed means are percentages. The three differences are percentage points.

| ID | Mask | Size | Initial | R2 block | Mixed A | Mixed L | R1 Δ | R2 Δ | Mixed Δ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 63 | 60 | 6 | 1 | 94.15681 | 92.08275 | -1.78755 | 0.00000 | -2.07405 |
| 1 | 111 | 360 | 5 | 1 | 94.57271 | 91.44182 | -2.51040 | 0.00000 | -3.13089 |
| 2 | 303 | 360 | 6 | 3 | 95.02293 | 93.43723 | -1.10210 | -0.00000 | -1.58571 |
| 3 | 4143 | 90 | 5 | 3 | 94.49921 | 92.82336 | -1.05794 | -0.00000 | -1.67585 |
| 4 | 8239 | 360 | 6 | 9 | 95.25053 | 94.99108 | -0.13284 | 0.00000 | -0.25945 |
| 5 | 2319 | 180 | 6 | 9 | 94.86022 | 95.15874 | -0.14911 | 0.00000 | 0.29852 |
| 6 | 615 | 15 | 4 | 1 | 92.31092 | 90.28406 | -3.12827 | 0.00000 | -2.02686 |
| 7 | 1127 | 360 | 5 | 3 | 94.61918 | 92.85087 | -1.60315 | -0.00000 | -1.76831 |
| 8 | 16487 | 90 | 4 | 17 | 94.04543 | 95.14866 | 0.56231 | -8.25205 | 1.10323 |
| 9 | 2215 | 120 | 6 | 6 | 95.27856 | 94.46100 | -0.48594 | 0.00000 | -0.81755 |
| 10 | 4263 | 360 | 5 | 7 | 94.70318 | 94.01616 | -0.36995 | 0.00000 | -0.68702 |
| 11 | 8359 | 720 | 6 | 17 | 95.45762 | 96.22430 | 0.51089 | -0.00353 | 0.76668 |
| 12 | 12327 | 180 | 6 | 17 | 95.19886 | 96.21692 | 0.63330 | 0.69844 | 1.01806 |
| 13 | 20519 | 360 | 6 | 36 | 95.38765 | 97.12720 | 1.43829 | 0.00000 | 1.73956 |
| 14 | 1415 | 360 | 6 | 17 | 95.44417 | 96.21858 | 0.41623 | 1.18540 | 0.77442 |
| 15 | 5255 | 60 | 5 | 7 | 94.03753 | 94.15847 | -0.36457 | 0.00000 | 0.12095 |
| 16 | 9351 | 360 | 6 | 36 | 95.44700 | 97.09206 | 1.26181 | 0.00000 | 1.64506 |
| 17 | 17543 | 180 | 6 | 17 | 95.17505 | 96.21738 | 0.76090 | 1.07091 | 1.04232 |
| 18 | 18567 | 360 | 6 | 36 | 95.61332 | 97.02158 | 1.32107 | -0.00000 | 1.40826 |
| 19 | 28707 | 10 | 3 | 70 | 93.07110 | 82.34579 | 2.72252 | -12.76021 | -10.72531 |
| 20 | 25667 | 60 | 6 | 70 | 95.61757 | 97.26659 | 2.01591 | 2.12670 | 1.64902 |

## Numerical checks

Worst absolute discrepancies in fraction units. Each grid column compares trapezoidal and projected spectral means over the same window.

| Arm | 81 | 161 | 321 | Norm | Energy | Reversal | Population | Balance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| R1-A | 0.000301 | 1.88e-05 | 4.53e-06 | 4.24e-14 | 4.53e-13 | 7.98e-12 | 1.61e-15 | 4.18e-16 |
| R1-L | 0.000113 | 2.34e-05 | 5.71e-06 | 6.54e-14 | 2.53e-12 | 8.07e-13 | 3.12e-15 | 2.1e-15 |
| R2-A | 0.00111 | 0.00028 | 6.98e-05 | 6.66e-15 | 4.06e-14 | 1.04e-13 | 1.22e-15 | 5.72e-16 |
| R2-L | 0.000495 | 0.000151 | 3.75e-05 | 9.77e-15 | 2.91e-13 | 1.88e-13 | 1.61e-15 | 8.47e-16 |
| mixed-A | 0.000144 | 4.1e-05 | 1.01e-05 | 4.77e-14 | 4.45e-13 | 2.81e-13 | 8.88e-16 | 5.33e-16 |
| mixed-L | 0.000636 | 1.25e-05 | 2.64e-06 | 6.1e-14 | 2.26e-12 | 8.2e-13 | 3.79e-15 | 2.29e-15 |

## Separate dense check

For orbit 19 (two triangles), permutations fixing the start leave 109 state groups. An independent edge-set construction and full diagonalization checked this single start in each arm. Maximum discrepancies cover all 321 observation times and 21 destination masses, plus the independently integrated primary observable.

| Arm | Orbit mass | Integrated mean |
|---|---:|---:|
| R1-A | 3.98e-14 | 1.24e-14 |
| R1-L | 6.85e-14 | 9.33e-15 |
| R2-A | 1.2e-13 | 7.77e-16 |
| R2-L | 6.79e-14 | 8.55e-15 |
| mixed-A | 3.59e-14 | 2.78e-14 |
| mixed-L | 1.92e-13 | 3.3e-14 |
