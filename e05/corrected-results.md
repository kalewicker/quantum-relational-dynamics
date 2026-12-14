# E05-A02 · PASS

[Registration](A02.md) · [Protocol](PROTOCOL.md) · [Manifest](manifest.json) · [Numerical record](E05-A02/summary.json) · [Stored kernels](E05-A01/kernels.npz)

Exploratory analysis of [E05-001](E05-001), which remains incomplete. No new trajectories.

[E05-A01](results.md) failed because its checker also applied the residual limit to the raw population mean. This reanalysis uses the same public data. Its decision cannot independently confirm the effect.

The largest absolute deviation from 136/143 was 1.08e-14 across the three dephasing strengths. The limit was 1e-8.

## Primary comparison

For each start, subtract the coherent zero-flux mean from the mean with γ = 1. Both means measure the fraction of vertices in the largest component over times 10–20. Weight the 21 squared differences by their counts among all 5,005 labelings.

The resulting **1.453761 percentage points RMS** is above the 0.1-point pilot threshold. The engineering interval is 1.453661–1.453861 points. The signed mean is -1.36e-13 points. The deterministic calculation has no trajectory sampling error. The interval reflects the registered numerical allowance, not a statistical confidence level or a rigorous error bound.

### Comparators

All RMS values are percentage points. The last column is a descriptive measure of how much the time averages vary across starts, computed around each arm’s own weighted mean. Only γ = 1 versus zero is primary. C2 averages integer proposal attempts 10 through 20 including rejections. Its clock differs from Hamiltonian time.

| Arm | Population mean | RMS vs C3 | Spread across starts |
|---|---:|---:|---:|
| C0 uniform | 95.104895% | — | — |
| Symmetric rates | 95.104895% | 1.454247 | 0.000000 |
| Metropolis | 97.631173% | 2.906074 | 0.021353 |
| Coherent, zero flux | 95.104895% | — | 1.454247 |
| Coherent, π/4 | 95.104895% | 0.270988 | 1.278700 |
| γ = 0.1 | 95.104895% | 0.925597 | 0.532455 |
| γ = 1 | 95.104895% | 1.453761 | 0.000547 |
| γ = 10 | 95.104895% | 1.454247 | 0.000000 |

The V-only Metropolis equilibrium expectation is 97.647394%. The maximum total variation distance over starting orbits from the respective stationary orbit distribution was 2.16e-13 for C1 at time 20, 0.00296 for C2 at attempt 20 and 2.73e-13 for C2 at attempt 4,096.

### Primary signed changes

The last column gives each orbit’s share of the total squared response. The edge mask uses lexicographic edge bits. Percentages in the two mean columns are time averages.

| Orbit | Mask | Labelings | C3 | γ = 1 | Change (pp) | Share |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 63 | 60 | 93.13162% | 95.10373% | +1.97211 | 2.21% |
| 1 | 111 | 360 | 92.26659% | 95.10387% | +2.83728 | 27.40% |
| 2 | 303 | 360 | 94.05380% | 95.10433% | +1.05053 | 3.76% |
| 3 | 4143 | 90 | 93.48839% | 95.10434% | +1.61594 | 2.22% |
| 4 | 8239 | 360 | 95.15830% | 95.10477% | -0.05353 | 0.01% |
| 5 | 2319 | 180 | 95.08585% | 95.10477% | +0.01892 | 0.00% |
| 6 | 615 | 15 | 90.38799% | 95.10354% | +4.71555 | 3.15% |
| 7 | 1127 | 360 | 93.26232% | 95.10424% | +1.84192 | 11.55% |
| 8 | 16487 | 90 | 94.73228% | 95.10529% | +0.37301 | 0.12% |
| 9 | 2215 | 120 | 94.44902% | 95.10460% | +0.65557 | 0.49% |
| 10 | 4263 | 360 | 94.26256% | 95.10462% | +0.84206 | 2.41% |
| 11 | 8359 | 720 | 95.97291% | 95.10513% | -0.86778 | 5.13% |
| 12 | 12327 | 180 | 95.92554% | 95.10522% | -0.82033 | 1.15% |
| 13 | 20519 | 360 | 96.73542% | 95.10565% | -1.62977 | 9.04% |
| 14 | 1415 | 360 | 95.79733% | 95.10506% | -0.69227 | 1.63% |
| 15 | 5255 | 60 | 93.88822% | 95.10465% | +1.21644 | 0.84% |
| 16 | 9351 | 360 | 96.64781% | 95.10553% | -1.54229 | 8.10% |
| 17 | 17543 | 180 | 95.83717% | 95.10513% | -0.73203 | 0.91% |
| 18 | 18567 | 360 | 96.65502% | 95.10552% | -1.54950 | 8.17% |
| 19 | 28707 | 10 | 85.04565% | 95.10601% | +10.06035 | 9.57% |
| 20 | 25667 | 60 | 97.05757% | 95.10599% | -1.95158 | 2.16% |

## Activity sensitivity

Within each start, compare the largest-component fraction when each arm first reaches the specified probability of being outside the starting graph’s isomorphism class. Crossings are linearly interpolated. A graph can leave and return, or change labels, so this metric does not count moves. The early crossings and the late-time primary window answer different questions. C2 uses neighboring proposal counts.

| Target | Arm vs C3 | Paired starts | Retained weight | RMS (pp) | Coarser RMS (pp) | Missing IDs |
|---:|---|---:|---:|---:|---:|---|
| 25% | Symmetric rates | 21/21 | 100.00% | 0.054062 | 0.051496 | — |
| 25% | Metropolis | 21/21 | 100.00% | 0.374627 | — | — |
| 25% | Coherent, π/4 | 21/21 | 100.00% | 0.109457 | 0.109522 | — |
| 25% | γ = 0.1 | 21/21 | 100.00% | 0.000162 | 0.000172 | — |
| 25% | γ = 1 | 21/21 | 100.00% | 0.001582 | 0.001670 | — |
| 25% | γ = 10 | 21/21 | 100.00% | 0.011703 | 0.011546 | — |
| 50% | Symmetric rates | 21/21 | 100.00% | 0.178793 | 0.177106 | — |
| 50% | Metropolis | 21/21 | 100.00% | 0.863209 | — | — |
| 50% | Coherent, π/4 | 21/21 | 100.00% | 0.372518 | 0.372493 | — |
| 50% | γ = 0.1 | 21/21 | 100.00% | 0.000971 | 0.001019 | — |
| 50% | γ = 1 | 21/21 | 100.00% | 0.009350 | 0.009318 | — |
| 50% | γ = 10 | 21/21 | 100.00% | 0.038105 | 0.037827 | — |

## Numerical checks

Both fine unitary kernels include 5,121 times per start. The split channel summed all measurement histories at four resolutions. The separate adjoint calculation evolved 36,759 ordered-pair groups using the same Hamiltonian, checking all 21 starts at five times. The same team ran both implementations. Errors below are absolute fractions. Grid columns compare simple trapezoids with each reference mean. The final column compares four-level and finest-three-level extrapolated means.

| Arm | 81 points | 161 | 321 | Max adjoint error | Refinement |
|---|---:|---:|---:|---:|---:|
| Coherent, zero flux | 0.000357 | 4.81e-05 | 1.23e-05 | 6.01e-14 | — |
| Coherent, π/4 | 0.000163 | 1.5e-05 | 5.18e-06 | — | — |
| γ = 0.1 | 0.000292 | 1.83e-05 | 4.6e-06 | 1.39e-14 | 8.66e-15 |
| γ = 1 | 2.7e-08 | 6.79e-09 | 1.7e-09 | 2.68e-14 | 1.11e-16 |
| γ = 10 | 4.94e-13 | 1.36e-13 | 7.02e-14 | 1.02e-12 | 2e-15 |

The separate analysis took 69.1 seconds. No seven-vertex data were used. Dephasing acted on the zero-flux Hamiltonian only. The comparisons cannot establish coherence necessity, suppression of the E04 flux effect, or spatial geometry.
