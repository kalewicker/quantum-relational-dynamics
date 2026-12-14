# E07-F01 · Within estimate, limited headroom

[Protocol](PROTOCOL.md) · [Confirmation settings](confirmation.json) · [Timings and calculation](E07-F01/record.json) · [Checksum](E07-F01/sha256.json)

The synthetic screen projects **7,099 seconds against 7,200** on this machine. Memory appears less restrictive at **2.39 GiB against 4 GiB**. All 130 scientific cells remain unstarted. The seven-vertex holdout is closed. No replication decision is available.

## Workload

These counts come from permutation cycles and counts of allowed edge replacements. They require no seven-vertex graph enumeration.

| Quantity | Six vertices | Seven vertices |
|---|---:|---:|
| Labeled states | 5,005 | 116,280 |
| Starting types | 21 | 65 |
| Cells for two arms | 42 | 130 |
| Directed slides | 154,440 | 5,697,720 |
| Directed switches | 29,700 | 1,299,480 |
| Sparse entries including diagonal | 189,145 | 7,113,480 |

At six vertices the native operator and the E05 ordered-pair calculation reproduce the entry count and the symmetry count respectively. The fixed E04 contrast recalculated by mask with integer labeling weights also reproduces the archived RMS and signed mean.

## Time and memory

The slower archived arm took 96.096 seconds for 21 starts. At 4.576 seconds per start and 33 waves of up to four workers, the three projections before the 25% allowance were as follows.

| Scaling assumption | Factor | Projected seconds |
|---|---:|---:|
| Vector length | 23.233 | 3,508 |
| Same-size synthetic ring timings | 32.552 | 4,916 |
| Sparse entry count | 37.609 | 5,679 |

The registered rule uses the largest projection. Worker medians ranged from 0.0665 to 0.0678 seconds at length 5,005 and 2.158 to 2.173 seconds at length 116,280. The synthetic kernel times a single projection and eight observation steps. It does not measure a seven-vertex Hamiltonian, convergence, integration, reversal or end-to-end throughput. Matching dimension and approximate row width cannot capture irregular memory access. Worker slots are paired by submission order, without CPU affinity.

The estimate allows 506,840,064 bytes per worker plus 512 MiB for the controller. This is an allocation model. The maximum child RSS in the record includes earlier preflight children and cannot measure simultaneous peak memory.

## What could change the decision

Only 101 seconds remain **after** the registered allowance. A 2% increase in the underlying estimate with the same allowance would take the projection to 7,241 seconds. This sensitivity calculation leaves the registered classification unchanged. Both archived primary arms used 40 forward projections per start. More frequent step subdivision could consume the available margin.

The next engineering task is to validate the production runner and its timeout, checkpoint and failure accounting against six-vertex records before seeking confirmation approval. The current census executable limits inputs to six vertices and 21 starts. Its operator also enforces a 5,005-state ceiling. These guards remain in place.

If the native runner proves infeasible, the aggregate dimension for one vector per starting type could fall from 7,558,200 to 2,772,161 using permutations that preserve each starting graph. This count alone says nothing about speed or equivalence. Such a backend would need separate validation and a new resource screen.

The engineering registration at `9692757` is consumed. Run `.venv/bin/python -m e07.preflight --verify` in the locked environment to check sources, replay the parent audits and recompute the forecast from saved timings.
