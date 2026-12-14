# E06-001 · PASS

[Protocol](PROTOCOL.md) · [Decision](E06-001/summary.json) · [Hashes](E06-001/sha256.json)

## Preparation changes the response to flux

With the E04 potential, changing the flux coefficient from zero to π/4 shifted the ground-state expected largest-component fraction by **+1.176170 percentage points** relative to the uniform dynamics response. The magnitude was above the 0.1-point pilot threshold. The engineering interval of 1.176160–1.176180 points reflects the fixed numerical allowance. There is no sampling uncertainty in the full census.

Each Hamiltonian has its own ground projector. We divide by its rank before measuring graph probabilities. The dynamics comparison starts with a uniform incoherent mixture of all 5,005 labeled graphs. Unitary evolution preserves that mixture exactly, so the largest-component fraction stays at 136/143 and the probability of a connected graph stays at 3,660/5,005. Individual starting graphs can still respond to flux as in [E04](../e04/results.md).

| Potential | Flux | Largest component | Connected | Ground energy | Rank | Gap |
|---|---|---:|---:|---:|---:|---:|
| [None](E06-001/null.json) | 0 | 95.10490% | 73.12687% | 0.00000000 | 1 | 6.00000000 |
| [None](E06-001/null_flux.json) | π/4 | 95.79614% | 75.99287% | 4.68658865 | 1 | 4.71768445 |
| [E04](E06-001/zero.json) | 0 | 95.67774% | 76.76935% | 2.21715234 | 1 | 6.61164384 |
| [E04](E06-001/quarter.json) | π/4 | 96.85391% | 82.48002% | 6.76316925 | 1 | 5.59563827 |

Without the explicit potential the shift was +0.691242 points. This descriptive control retains the kinetic terms. Only the zero-flux, zero-potential cell is required to reproduce uniform ground probabilities.

This six-vertex comparison assumes ground-state preparation separately in each arm. It provides no evidence of cooling during closed evolution, a feasible preparation procedure, or emergent geometry.

## Ground probabilities by graph type

Each row sums the probabilities of all labelings of one graph type. The uniform column also gives the real-time mixture at every time.

| Mask | Labelings | Uniform | V=0, zero | V=0, π/4 | E04, zero | E04, π/4 |
|---:|---:|---:|---:|---:|---:|---:|
| 63 | 60 | 1.198801% | 1.198801% | 0.506032% | 0.716635% | 0.173703% |
| 111 | 360 | 7.192807% | 7.192807% | 3.739905% | 5.211069% | 1.680965% |
| 303 | 360 | 7.192807% | 7.192807% | 6.327781% | 5.659848% | 4.085913% |
| 4143 | 90 | 1.798202% | 1.798202% | 1.317984% | 1.439169% | 0.751235% |
| 8239 | 360 | 7.192807% | 7.192807% | 8.266187% | 6.506989% | 6.759297% |
| 2319 | 180 | 3.596404% | 3.596404% | 1.224951% | 3.375382% | 1.414688% |
| 615 | 15 | 0.299700% | 0.299700% | 0.515187% | 0.208673% | 0.276452% |
| 1127 | 360 | 7.192807% | 7.192807% | 8.007039% | 6.006215% | 5.442523% |
| 16487 | 90 | 1.798202% | 1.798202% | 0.517953% | 1.947842% | 0.811786% |
| 2215 | 120 | 2.397602% | 2.397602% | 3.552294% | 2.173540% | 2.879129% |
| 4263 | 360 | 7.192807% | 7.192807% | 9.349912% | 6.911041% | 7.949131% |
| 8359 | 720 | 14.385614% | 14.385614% | 18.118702% | 15.046339% | 18.934821% |
| 12327 | 180 | 3.596404% | 3.596404% | 4.507302% | 3.750594% | 4.740754% |
| 20519 | 360 | 7.192807% | 7.192807% | 6.182794% | 8.640460% | 8.291619% |
| 1415 | 360 | 7.192807% | 7.192807% | 8.165892% | 7.758707% | 9.055606% |
| 5255 | 60 | 1.198801% | 1.198801% | 0.467697% | 1.233446% | 0.473732% |
| 9351 | 360 | 7.192807% | 7.192807% | 7.485387% | 8.930321% | 10.486579% |
| 17543 | 180 | 3.596404% | 3.596404% | 2.961088% | 3.902624% | 3.674504% |
| 18567 | 360 | 7.192807% | 7.192807% | 7.824125% | 8.654198% | 10.544941% |
| 28707 | 10 | 0.199800% | 0.199800% | 0.091453% | 0.273194% | 0.134156% |
| 25667 | 60 | 1.198801% | 1.198801% | 0.870334% | 1.653712% | 1.438466% |

## Numerical checks

The residual is the largest absolute eigenpair residual across full-space Lanczos and both sector decompositions. Projector distance compares the two decompositions in Frobenius norm. All methods share the Hamiltonian. The final columns are the maximum absolute errors across 21 basis starts for trapezoidal time averages over 10–20 against archived spectral integrals. The V=0 flux cell uses only the analytic mixture identity for dynamics.

| Cell | Residual | Projector distance | 81 samples | 161 | 321 |
|---|---:|---:|---:|---:|---:|
| null | 1.79e-13 | 2.04e-14 | 0.000636 | 1.25e-05 | 2.64e-06 |
| null_flux | 5.11e-13 | 5.55e-15 | — | — | — |
| zero | 1.49e-13 | 8.37e-15 | 0.000357 | 4.81e-05 | 1.23e-05 |
| quarter | 3.16e-13 | 1.72e-14 | 0.000163 | 1.5e-05 | 5.18e-06 |

Registered at `f027732`. The worker completed all four cells in 16.1 seconds. No holdout data were used.
