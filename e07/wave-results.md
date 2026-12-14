# E07-F02 · RESOURCE_LIMIT

[Registration](WAVE.md) · [Summary](E07-F02/summary.json) · [Checksums](E07-F02/sha256.json) · [Earlier estimate](results.md)

Frozen at `78e7f35`. The seven-vertex holdout is closed. The four workers used shuffled circulant matrices with 116,280 rows and 62 off-diagonal entries per row. No target graph or Hamiltonian was generated.

## Budget decision

| Quantity | Measured or projected | Budget |
|---|---:|---:|
| One supervised wave | 275.32 s | 174.55 s with allowance |
| 33 waves before allowance | 9,086 s | 7,200 s |
| 33 waves with 25% allowance | 11,357 s (3.15 h) | 7,200 s |
| Sum of six process peaks | 2498.2 MiB | 4096 MiB |

The earlier forecast was 7,099 seconds. F01 scaled six-vertex timings using the largest of three ratios. F02 times a complete synthetic wave on a different matrix, including adaptive projection counts, then charges the full wave even for the last two cells. Neither calculation measures the target solver on held-out graphs.

## Timing breakdown

All durations are seconds. Forward includes reachability, observation output and spectral integration. Reverse includes the return to the starting vector. Elapsed includes native startup, validation and compressed output through flush.

| Root, phase switch | Build | Operator audit | Forward | Reverse | Elapsed | Steps forward / back | Peak MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0, 0 | 0.96 | 0.74 | 158.77 | 114.69 | 275.21 | 80 / 64 | 631.3 |
| 0, 1 | 0.98 | 0.72 | 85.72 | 57.97 | 145.44 | 40 / 32 | 600.1 |
| 1, 0 | 0.95 | 0.68 | 158.58 | 114.62 | 274.88 | 80 / 64 | 620.3 |
| 1, 1 | 0.98 | 0.75 | 86.16 | 57.64 | 145.57 | 40 / 32 | 591.0 |

Workers ran concurrently. The wave finished 0.12 seconds after accounting for the longest cell duration. This remainder includes controller startup, scheduling, checkpoint publication, readback and shutdown. Each process peak may occur at a different time and shared memory can be counted twice.

## Why the wave missed the budget

Both phase-off cells took twice as many forward and reverse steps as the phase-on cells. Building and checking the matrix together took under two seconds per cell. Evolution and reversal accounted for most of the time. These synthetic step counts do not predict a physical effect or the target step counts.

As a post-run diagnostic, even perfect load balancing at the observed mean cell duration would project 8,542 seconds for 130 cells on four workers with the same 25% allowance. This assumes unchanged cell times and no other costs. Scheduling alone would still miss the limit under those assumptions.

All four native RSS peaks exceeded the F01 per-worker allocation estimate of 483.4 MiB. The six-process sum stayed under the memory cap. Revisit the worker estimate before increasing concurrency.

## Validation and limits

All four cells passed the [output checks](E07-F02/audit.json). Maximum norm drift was 1.64e-14 and maximum reversal error was 1.22e-12. The synthetic observable only exercises the integration and reporting path.

This single wave does not establish run-to-run variation, sustained throughput, graph-specific audit costs or target convergence. Sparse row construction, Hermiticity checks and synthetic bins stand in for the graph-specific operations. The workload does not include the full 130-cell population analysis. No budget or scientific threshold was changed.

Run `.venv/bin/python -m e07.wave --verify` for read-only replay.
