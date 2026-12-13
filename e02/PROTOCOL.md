# E02-001 · Kinetic census

This is a development pilot after E00 and E01. Freeze this commit before any trajectory. No quantum runs outside (6,6), no E03, no flux, no Hamiltonian selection. J_ref = 1. Use V = 0, R3 off and weights and conventions in manifest.json. A uses minus the weighted adjacency, L adds the unphased row sum to that diagonal.

## Question and denominator

Does the mobility diagonal change the conditional largest-component fraction over t = 10 through 20? The mixed rule is primary. R1 and R2 are descriptive mechanism checks. The convention contrast cannot identify a coherence effect. The R1 diagonal includes an implicit negative degree-variance term. R2 preserves each degree vector and can have disconnected or frozen blocks.

Use all 21 ordinary basis starts in each of six arms. Representatives are lexicographically first edge sets, weighted by distinct label count divided by 5005. Never evolve coherent orbit starts. Report the reachable labeled block size, signed L minus A deltas and weighted RMS of the 21 deltas, retaining zeros. The practical pilot threshold is 0.001 in fraction units (0.1 percentage points). Require RMS minus 1e-7 above it or RMS plus 1e-7 below it, else unresolved. This allowance is a numerical engineering margin, not a confidence interval. No p-values. No positive result establishes spatial dimension or net selection.

## Numerical checks

Use full native CSR and 40-vector reorthogonalized Lanczos, stopping on invariant subspaces. Begin with half-unit steps. Halve to at least 1/16 to meet a 1e-10 total estimated absolute error budget allocated by step length. Use direct spectral integration of the projected trajectory on each step for the primary mean, including all cross terms. Check against composite trapezoidal averages at 81, 161 and 321 grid points on [0,20] using only [10,20]. Require maximum absolute 321-grid discrepancy at most 0.001. Report all refinements. A separate five-vertex test checks the integral against full dense spectral integration. The probability of connectivity is a secondary grid diagnostic only.

Save the exact Born mass per destination orbit at all 321 times. Check all 21 uniform populations and pairwise detailed balance at every time, R2 degree variance, weighted integrated mean 136/143, absolute norm drift, energy error, estimated truncation and full state reversal. Limits are in the manifest. No normalization. No tuning after opening. Any missing cell or failed check blocks interpretation. Preserve all available output, including completed starts and the unfinished remainder. No retries. The native executable flushes each completed start. This short pilot uses no trajectory resume.

## Resources and audit

One arm per process, at most six workers, 1800 seconds shared wall budget for native execution, conservative preflight below min(4096 MiB, 40% physical RAM). Benchmark 100 scaled matvecs before evolution. An earlier timing-only trial overflowed after repeatedly applying H without scaling. Its output was discarded before registration. Record peak RSS and timing. Each arm file contains 21 consecutive records in starts.json order, each with 321 rows of tick, norm deviation, absolute energy error and 21 masses, then block size, steps, estimate, integrated mean and reversal error. Verify hashes and reconstruct the summary from raw files before interpreting it. Compare with an independent numerical audit. Stop after E02 and review.
