# Quantum Relational Dynamics

[Revised research plan v0.2](PLAN.md) · [Experimental design review](METHODOLOGY.md)

This project studies quantum evolution on a basis of simple graphs with fixed vertex and edge counts. Its first research question is whether configuration-space flux changes connectivity conditional on the starting graph while preserving the uniform ensemble mean.

## Current status · Six-vertex symmetry reduction passed, E07 holdout closed

[Equivalence report](e07/reduction-results.md) · [Registration](e07/REDUCTION.md) · [Checkpoints](e07/E07-S01)

**All 63 reduced trajectories agreed with the full six-vertex solver.** The largest absolute error across 424,683 destination probabilities was 1.45e-13. The largest difference in the integrated largest-component fraction was 7.36e-14. The solver groups states using only permutations that fix the individual starting graph, so each preparation remains a single labeled basis state.

The total dimension across the 21 starts fell from 105,105 to 36,759 per arm. With the same four-worker schedule, elapsed time fell from 85.80 to 48.79 seconds (43.1%). These timings came from separate runs. The slowest start in each wave limits the benefit. One asymmetric graph still needs all 5,005 coordinates. Run `.venv/bin/python -m e07.reduced --verify` to replay the checks.

E07-S01 is consumed. The F02 resource limit still blocks confirmation. Next is a separately registered resource screen for the reduced solver, accounting for different start sizes, operator construction and scheduling. All 130 confirmation cells remain unstarted. A new execution registration and explicit approval are still required.

### E07-F02 · Full-wave resource limit

[Full-wave report](e07/wave-results.md) · [Registration](e07/WAVE.md) · [Synthetic records](e07/E07-F02)

**The end-to-end synthetic wave took 275.32 seconds against a 174.55-second target.** All four workers completed and passed their numerical checks. Scaling the measured wave to 33 waves with the registered allowance gives 11,357 seconds (3.15 hours), exceeding the two-hour confirmation budget. The sum of process memory peaks was 2,498 MiB against 4,096 MiB. E07-F02 is consumed with status `RESOURCE_LIMIT`. Replay the decision with `.venv/bin/python -m e07.wave --verify`.

The slow pair needed 80 forward and 64 reverse steps, twice the counts of the faster pair. This occurred on synthetic matrices. The actual seven-vertex runtime and scientific response remain unknown. All 130 confirmation cells remain unstarted and the holdout is closed.

### E07-R01 · Runner rehearsal

[Rehearsal results](e07/rehearsal-results.md) · [Protocol](e07/REHEARSAL.md) · [Checkpoints](e07/E07-R01)

**All 63 six-vertex trajectories matched the E04 archive exactly** across the zero-flux, pure-gauge and π/4 arms. The four-worker batch took 85.80 seconds. This validates the runner on development data. All 130 seven-vertex confirmation cells remain unstarted.

The runner saves each completed start separately. Tests cover worker failure, corrupted or partial output, interrupted checkpoints and timeouts. Inspect saved status with `.venv/bin/python -m e07.rehearsal --inventory` or replay the archive checks with `.venv/bin/python -m e07.rehearsal --verify`. E07-R01 is consumed. Neither command resumes an interrupted batch.

Using the slower primary arm's mean cell time in the original forecast gives **7,101 seconds**, leaving 99 seconds after the allowance. The subsequent F02 benchmark directly tested a full synthetic wave. The current operator and census size limits remain active.

### E07-F01 · Initial feasibility estimate

[Feasibility report](e07/results.md) · [Confirmation protocol](e07/PROTOCOL.md) · [Synthetic timings](e07/E07-F01/record.json)

**The E07 forecast fits the two-hour limit by 101 seconds.** The full comparison requires 65 starting graph types at each of two flux settings. E07-F01 projected 7,099 seconds with four workers and a 25% allowance, and 2.39 GiB of memory against 4 GiB. A 2% increase in the estimate would exceed the time limit. We used combinatorial counts and synthetic ring matrices. No seven-vertex graph or trajectory was generated.

## E06-001 · Preparation and flux

[Preparation protocol](e06/PROTOCOL.md) · [Ground-state distributions and checks](e06/results.md) · [Checksummed record](e06/E06-001)

**Flux changed connectivity in the ground state.** In the six-vertex pilot with the E04 potential, increasing the flux coefficient from zero to π/4 raised the expected fraction of vertices in the largest component from 95.678% to 96.854%. The signed change of **+1.176 percentage points** exceeded the 0.1-point pilot threshold. The probability of a fully connected graph rose from 76.769% to 82.480%. With the potential removed, the largest-component change was +0.691 points.

The dynamics baseline was a uniform incoherent mixture of the 5,005 labeled graphs. Its mean stays at 95.105% under either unitary by construction. E06 assumes a separate ground-state preparation for each Hamiltonian. It does not show that the system evolves into those states. E04 measured a different quantity, the variation of the flux response across individual starting graphs.

All four ground states were nondegenerate. Full-space Lanczos agreed with two symmetry decompositions on the lowest energies. The largest eigenpair residual was 5.11e-13. Registration `f027732` is consumed. Run `.venv/bin/python -m e06.run --verify` to replay the pilot.

## E05-A02 · Exploratory dephasing analysis

[Corrected analysis registration](e05/A02.md) · [Results and all 21 starts](e05/corrected-results.md) · [Checksummed record](e05/E05-A02)

**Dephasing nearly erased the differences between starting graph types.** With six vertices and six edges, we compared coherent zero-flux evolution with graph-basis dephasing at γ = 1. The time-averaged largest-component fraction over times 10–20 changed by **1.454 percentage points RMS** across starts, above the 0.1-point pilot threshold. Weighting by label counts, the spread across starts fell from 1.454 to 0.00055 percentage points. The uniform mean stayed at 95.105%.

For two disjoint triangles the average rose from 85.046% to 95.106%. For the six-cycle it fell from 97.058% to 95.106%. At earlier times, matching the probability of being outside the starting graph type gave much smaller differences of 0.0016 and 0.0094 points RMS at 25% and 50% respectively. All 21 starts reached both targets. This early comparison cannot isolate the cause of the later change. The experiment tested dephasing at zero flux only, so it leaves open whether dephasing suppresses the E04 flux effect.

We froze A02 at `8355d8c` after synthetic tests of the corrected population check. It reproduced A01’s per-start averages exactly and matched the saved kernels within 1e-11. This is an exploratory result from existing data. It provides no independent replication. Run `.venv/bin/python -m e05.corrected --verify` to replay A02.

### Earlier E05 records

[Analysis registration](e05/REANALYSIS.md) · [Report](e05/results.md) · [Analysis record](e05/E05-A01) · [Original archive](e05/E05-001)

**E05-001 remains incomplete.** Both native workers recorded 21 completed starts. The controller left no final record by its deadline. The cause is unknown. We inventoried the surviving files afterward and registered E05-A01 at `d41443d` to analyze those same 42 trajectories under the original numerical gates. This separate analysis has its own time budget and cannot certify the original run.

**E05-A01 failed its automated checks.** The checker compared the population mean itself against the 1e-8 tolerance as well as testing its distance from 136/143. This flagged all three dephasing strengths. A read-only diagnostic found deviations below 2e-14 in all three cases. The registered failure stands. We cannot draw a conclusion about dephasing from this run.

All three E05 registrations are consumed. Run `.venv/bin/python -m e05.reanalysis --verify` to reproduce the A01 failure.

## E04-001 · Phase sensitivity

[Protocol](e04/PROTOCOL.md) · [All signed changes, controls and numerical checks](e04/results.md) · [Checksummed records](e04/E04-001)

At six vertices and six edges, adding the preselected synthetic flux (π/4) changed the time-averaged largest-component fraction by **0.271 percentage points RMS** across the 21 starting graph types. This exceeded the 0.1-point pilot threshold. We weighted each type by its number of labelings. The signed differences canceled to numerical precision, leaving the uniform population mean at 136/143.

The secondary connectivity measure helps explain the cancellation. Over times 10–20, initially disconnected graphs were connected with average probability 64.31% under flux versus 62.54% at zero. Initially connected graphs were disconnected with average probability 23.63% versus 22.98%. Those changes balance after weighting by stratum size. These are probabilities at observation times, not counts of transitions.

All 105 new trajectories and the 21 archived E03 L-gridzm controls passed the frozen checks. Diagonal energies, transition magnitudes and the first two energy moments of every basis start matched. A nontrivial loop verified the intervention. Pure rephasing reproduced integrated fractions within 3.6e-14. A separate dense implementation checked the two-triangle start in every arm. The six-vertex result establishes phase sensitivity for this Hamiltonian. Both primary arms are coherent, so this comparison alone cannot establish a need for coherence or the emergence of spatial geometry.

The registration was frozen at `4bb393c` and is consumed. Use `.venv/bin/python -m e04.run --verify` to check hashes and reconstruct the measurements.

## E03-001 · Structural biases

[Protocol](e03/PROTOCOL.md) · [All 43 comparisons](e03/results.md) · [Checksummed records](e03/E03-001)

The six-vertex pilot tested whether explicit degree and cycle terms change connectivity conditional on the initial graph. Under mixed Laplacian kinetics, raising the degree coefficient from zero to 0.5 changed the time-averaged largest-component fraction by **0.575 percentage points RMS**, above the 0.1-point exploratory threshold. The signed population change canceled to numerical precision. Starting from two triangles, the mean rose from 82.35% to 85.83%. Starting from the six-cycle, it fell from 97.27% to 97.00%.

The degree penalty partly closed the gap between adjacency and Laplacian kinetics at 0.5. At 2 the difference exceeded its zero-penalty value. The RMS gaps were 1.525, 0.812 and 2.409 percentage points respectively. Mixed kinetics retains a switch-mobility diagonal, so the R1-only algebraic cancellation does not apply.

All four isolated triangle or square interventions at zero degree penalty exceeded the threshold under Laplacian kinetics. None did under adjacency kinetics. At fixed degree coefficient 0.5, **three of eight** corner interaction contrasts exceeded it. These interactions describe the connectivity response to combining two additive energy terms. They do not establish a new microscopic interaction.

The protocol was frozen at `e6a5934`. The pilot took 587 seconds. All 630 new trajectories passed, plus 84 reused E02 controls. The maximum discrepancy from the separate dense two-triangle calculation across 34 arms was 7.77e-14 in integrated fraction units. That check covers one start per arm. The 36 Python tests and native diamond fixture passed. Run `.venv/bin/python -m e03.run --verify` to check the raw record and recompute the summaries in the locked environment. Both E02 and E03 registrations are consumed.

## E02-001 · Kinetic census

[Protocol](e02/PROTOCOL.md) · [Results and every signed comparison](e02/results.md) · [Checksummed record](e02/E02-001)

With six vertices and six edges, adding the rewrite-mobility diagonal changed how connected the system was **conditional on the start**. Under the registered mixed rule the weighted RMS difference in time-averaged largest-component fraction was **1.525 percentage points**, above the 0.1-point pilot threshold. The corresponding signed mean canceled to numerical precision. The uniform labeled population mean stayed at 136/143 (95.105%) under both conventions. These calculations use the 21 starting orbits weighted by all 5,005 labelings. There is no sampling error over starts.

For two disconnected triangles, the mixed-rule mean fell from 93.07% to 82.35%. For the six-cycle it rose from 95.62% to 97.27%. Both graphs have degree two everywhere. The two-triangle orbit represents just 10 labelings and accounts for 9.88% of the mixed squared contrast. These examples describe the census and do not define new tests.

All 126 registered trajectories completed in 96.2 seconds under the 1,800-second cap. The largest 321-grid discrepancy from spectral integration was 0.00698 percentage points. A separate dense calculation using the subgroup fixing two triangles checked this one start across all six arms. Its integrated means agreed within 3.4e-14 in fraction units. This internal check uses an independent operator construction. It does not independently verify every start.

The two conventions differ by a diagonal term that depends on available moves. Both used zero flux and zero explicit potential. The result establishes a kinetic baseline for this finite model. It does not establish a coherence advantage, net geometric preference or spatial dimension.

Run `.venv/bin/python -m e02.run --verify` to verify the raw hashes and recompute the summary in the locked environment, and `.venv/bin/python -m e02.audit` for the separate dense check.

## M3 · Reference validation passed

[Registered protocol](e01/PROTOCOL.md) · [Per-family results](e01/E01-001/report.md) · [Graph-level observations](e01/E01-001/graphs.jsonl)

E01-001 evaluated 1,146 classical graphs under rules frozen at commit ea374d4. The evaluator received only unweighted graph topology with scrambled labels. The same team controlled generation and scoring. This is an internal engineering benchmark.

| Panel | Outcome |
|---|---|
| Fixed reference geometries | 11/11 correct across paths, rings and square, triangular and cubic tori |
| Tiny rings | 5/5 unresolved as required |
| Negative controls | 0/970 candidate calls, 322 explicit rejections and 648 abstentions |
| One added edge on a ring, diagnostic only | 160/160 still classified as one-dimensional |

The distinction between abstention and rejection matters. In 646 negatives the volume curve saturated too early. Two had tied largest components. Neighborhood variation rejected 320 trees and shortcut rings, and the bridge test rejected two bottlenecks. The benchmark establishes a low observed false-call rate under these rules. It does not show that scaling distinguishes every small-world graph. One added edge can change transport without changing this label. The homogeneity filter may also exclude irregular geometries.

The only 3D shape was a 4,096-vertex cubic torus. Its full volume slope was 2.538, its later slope 2.722 and its mean heat slope 3.105. Only the later slope agrees with the heat slope within 0.5, as specified before validation. This is a finite-size classification, with no evidence of a scale-invariant phase.

The full Release suite passed 29 Python tests and the native diamond fixture. Use `.venv/bin/python -m e01.run --verify` to check output hashes and reproduce the report without generating new graphs. The frozen panel is retired from future validation.

## M2 · Engineering fixtures passed

### E00 · Low-energy spectrum and reference controls

The C++ solver builds a fully reorthogonalized block Krylov space, diagonalizes its Hermitian projection with LAPACK ZHEEV and restarts with the lowest Ritz vectors. It checks each residual against 1e-10 times max(1, |energy|). The independent dense oracle recovered the same five lowest energies for three (5,5) fixtures with a 40-vector capacity. All three needed four restarts. The largest independently scaled residual was 2.72e-11 against the E00 limit of 1e-8.

The (4,3) switch-only Laplacian has 14 ground directions and a gap of 2. Retaining 15 directions with capacity 16 initially exhausted 24 restarts because the basis expanded in energy order. Expanding the largest residuals first recovered the rank-14 projector in four restarts. The two tested ground projectors differed from the dense reference by less than 6e-15 in Frobenius norm. Solver seeds test numerical consistency only.

Ground probabilities are the normalized diagonal of the cluster projector. The fixture uses absolute cluster resolution 1e-8. It rejects unresolved boundaries and partial spectra with no separated level. A completely flat full spectrum has no excitation gap. Small residuals alone cannot establish completeness beyond the verified fixtures.

The Python controls check orbit projection on invariant starts, labeled dephasing, the three-state chain, basis rephasing and the singlet CHSH reference. The checkpoint bridge stores little-endian complex128 amplitudes, time, version and hashes of caller-supplied model and basis descriptors under a SHA-256 checksum. It publishes by a same-directory hard link to prevent overwrites. Tests cover native resume, interrupted publication, corruption and incompatible metadata. This bridge requires hard-link support and does not yet implement a campaign runner.

### M2 · Real-time evolution

Native real-time evolution uses Hermitian Lanczos with two reorthogonalization passes and LAPACK DSteV on the real tridiagonal projection. CSR and matrix-free backends share the same row generator. Both retain the 5,005-state guard. The fixture executable is restricted to five vertices.

Each step estimates absolute truncation error using the smaller of the final residual coupling times |dt| and the product of all m couplings times |dt|^m/m!, scaled by the input norm. This follows by integrating the tridiagonal tail equations successively, starting from unit norm. The estimate excludes floating-point error. The solver halves the time step and its error budget together, reports subdivisions and matvec counts, and rejects exhausted budgets or excessive norm drift. It never renormalizes the output.

### December 13, 2026 · E00 evolution checks

All 15 Python tests and the native diamond test passed in a Release build with Accelerate. The two (5,5) fixtures compare 80 forward steps of 0.25 against independent dense spectral evolution, then reverse by 20. The adjacency case starts from a basis state and the Laplacian case from a seeded complex state. These are engineering fixtures with different inputs.

| Maximum absolute error | Adjacency, zero phase | Laplacian, pi/4 |
|---|---:|---:|
| State vector L2 | 6.93e-14 | 2.43e-13 |
| Norm drift | 6.22e-15 | 2.78e-15 |
| Energy drift | 1.20e-13 | 2.34e-13 |
| Expected largest-component fraction | 9.74e-15 | 5.80e-15 |
| Reversal L2 | 7.21e-14 | 1.41e-11 |

Separate tests check Krylov dimensions 16 and 32, uneven time subdivision, matrix-free agreement, random-vector adjoint symmetry, invariant states, and rejection of a deliberately inadequate step budget. The adjoint test scales the absolute discrepancy by the larger of 1 and the two inner-product magnitudes.

## M1 · Sparse Hamiltonian

The C++20 implementation assembles a sparse Hermitian Hamiltonian and applies it to complex vectors. It aggregates overlapping moves before applying the phase and uses unphased weights for the Laplacian diagonal. The degree target is fixed at 2M/N. This small-sector backend accepts at most 5,005 states.

The initial ten tests passed. The native comparison covers 58 matrices, including both kinetic conventions in every sector through five vertices, plus isolated rules and phase controls. The Python oracle independently enumerates cycles and reconstructs the dense matrix. Tests compare every entry, Hermiticity and equivariance under adjacent vertex swaps to absolute tolerance 1e-12, and complex matrix-vector products to 1e-11.

## Reproduce the engineering checks

Use CMake 3.20+, a C++20 compiler, LP64 LAPACK (Accelerate on macOS), uv and Python 3.12. From this directory run

```sh
uv sync --locked --python 3.12
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DPython3_EXECUTABLE="$PWD/.venv/bin/python"
cmake --build build
ctest --test-dir build -V
.venv/bin/python -m oracle.fixtures
```

## December 13, 2026 | M0 and initial M1 work

Eight tests passed on AppleClang 17 and Python 3.12.13. The native fixture emits every state and rewrite instance for 2 through 5 vertices. The independent Python reference classifies pairs of edge sets and checks all 1,098 states, including empty and complete graphs. Separate checks reproduce the 21-orbit six-vertex census, degree shift, phase controls, analytic evolution and minimum volume windows.

The first dense test choice (4 vertices, 3 edges) failed the active triangle-flux requirement. The spanning-forest check confirms gauge equivalence there for the tested mixed dynamics. Retain that fixture as a negative control. The replacement (5,5) has active flux and six representative starts. Maximum absolute numerical error across unitarity, uniform population and signed cancellation checks was 1.33e-14 or less against tolerance 1e-10. These checks use four times and do not estimate a scientific effect.
