# Quantum Relational Dynamics v0.1 | Experimental design review

**Decision** — Proceed with the small mathematical oracle and evaluator fixtures. Revise the scientific contrasts before the first parameter screen. Treat extended geometry as a separate feasibility question. This review covers the December 2026 proposal, with line numbers referring to the original file. No QRD trajectories were run.

The strongest features are the separation of equilibrium from evolution, the pure-gauge control, explicit graph multiplicities, branch-level geometry measurements and permission to report unresolved scales. Keep all five. The main risk is that a correct simulator can produce a convincing answer to the wrong question.

## 1. Turn the proposed population effect into an exact null

**Sections 3.5, 3.7 and 4.3, lines 162–170, 184–196 and 254–265.** For the example E04 preparation, draw a labeled graph uniformly, evolve its basis state and average the expected largest-component fraction over starts. The initial ensemble is

$$
\rho_0=D^{-1}\sum_G |G\rangle\langle G|=I/D.
$$

For either Hamiltonian, unitary evolution leaves this state unchanged. The C5 projectors also give zero dissipator on it, and the C1 symmetric rates preserve uniform probabilities. Thus **every fixed graph observable has the same population mean at every time** across these arms. A linear time average preserves that equality. The result holds even with a complicated potential and nonzero loop flux. This is an instance of the [invariant-state property of bistochastic dynamics, Proposition 4 and preceding discussion](https://arxiv.org/pdf/1811.11784#page=5).

A 20-seed panel can give a nonzero signed difference from sampling alone. More seeds estimate zero more accurately. This argument does not cover the uniform coherent vector, a conditioned ensemble, ground states, or a nonlinear summary of conditional responses. C2 can move the uniform ensemble because its target measure can differ.

**Independent check.** I enumerated all six-edge subsets of the 15 possible edges on six vertices and merged connected vertex sets. Largest-component sizes 6, 5, 4 and 3 occur 3,660, 1,230, 105 and 10 times respectively. The exact mean fraction is **136/143**, already about 95.1%, even though only 73.1% of graphs are connected. Test the full distribution as well as the mean. A mean above 90% would be a particularly weak proxy for branch-level connectivity.

Under all 720 permutations the 5,005 graphs form **21 orbits**. The orbit size × number of orbits is 10×1, 15×1, 60×3, 90×2, 120×1, 180×3, 360×9 and 720×1. For invariant observables and equivariant dynamics, evolve one ordinary basis representative per orbit in the full labeled space and weight by orbit size. Do not replace that representative with a coherent orbit state. This gives an exhaustive preparation census without requiring a quotient solver.

## 2. Separate three questions in H2

| Question | Proposed primary comparison | Permitted interpretation |
|---|---|---|
| Does flux change conditional dynamics? | E04 paired flux and zero-flux runs within each starting orbit, summarized below | Sensitivity to the chosen synthetic phase |
| Does maintaining coherence affect the outcome? | E05 same Hamiltonian and initial state, zero versus specified nonzero dephasing, plus mobility diagnostics | Sensitivity to the specified channel and clock |
| Does a preparation favor connected graphs? | Signed change in connectivity for a specified nonuniform preparation versus its baseline and named controls | Selection conditional on that preparation |

**Proposed E04 pilot.** Use the example sector and couplings at lines 359–373, with eta = pi/4 versus 0. Freeze the 21 starts before viewing results. For each start i define delta_i as the difference of time-averaged expected largest-component fractions over dimensionless time [10,20]. Use the primary statistic

$$
R=\sqrt{\sum_i (s_i/5005)\,\delta_i^2}.
$$

Publish all signed differences, the largest contributions, and the exact-null check that their weighted sum vanishes within propagated numerical tolerance. A positive R indicates different conditional responses. It cannot establish net preference. If directional selection is the goal, predeclare a different primary test, for example the probability of becoming connected from the uniform disconnected stratum. Report the reverse probability too. With uniform within-stratum starts, 1345 times the forward probability must equal 3660 times the reverse probability under these unital arms at each time. Conditioning on the initial graph changes the question and must be disclosed.

**Preparation controls.** The uniform coherent vector under zero-flux Laplacian kinetics with constant potential is stationary because every row sum vanishes after subtracting the constant. Use that as another exact fixture. For a coherent start, matching basis probabilities across flux arms can still change initial energy and energy variance. Log both, define the phase reference for preparation, and transform the state in every pure-gauge check. A basis start matches the first two energy moments automatically under the proposed pairwise magnitude and diagonal match.

**Confirmation.** Determine a smallest scientifically meaningful effect before opening held-out results. Bound solver, quadrature and sampling errors separately. For a deterministic census, report a numerical interval and no seed p-value. Require its lower bound to exceed the meaningful threshold for a positive result, its upper bound to fall below it for a negligible result, otherwise report inconclusive. For sampled arms choose the preparation count from a target interval width using pilot variability. Pair starts, nest trajectory and Born sampling within starts, and avoid treating observation times as replicates. A nonsignificant difference alone cannot establish equivalence.

## 3. Remove hidden equivalences and impossible tests

**R1 and degree bias, lines 109–131.** With unit rewrite weights, vertex u offers d_u occupied neighbors and N−1−d_u absent destinations. Therefore

$$
D_1(G)=2M(N-1)-\sum_u d_u^2,\qquad
\sum_u(d_u-d_*)^2=\sum_u d_u^2-4Md_*+Nd_*^2.
$$

For R1 alone, H_L at degree coupling lambda_d equals H_A at lambda_d−J1 up to a scalar identity. At lambda_d=J1, Laplacian kinetics exactly cancels the explicit quadratic degree penalty in the adjacency representation. Changing d_* alone has no observable effect in a fixed sector. Register this as a matrix and evolution fixture. Use an algebraic test outside the main sweep if needed. Count equivalent arms once. With R2 enabled retain its additional J2 D2 diagonal separately.

**Rule-specific checks, lines 111–115 and 147.** R2 alone fixes the entire degree vector, so the degree penalty is constant within each reachable block. The flux feature b is constant there too, making the phase a pure difference of vertex potentials. R3 alone preserves the component partition because the unchanged v–w edge supplies a replacement path in both directions. Connectivity cannot respond. Tabulate reachable blocks, frozen states, invariant metrics and nontrivial flux per arm. A spanning forest plus each non-tree edge gives a complete fundamental-cycle test on small configuration graphs. Keep the Laplacian diagonal real and based on unphased weights.

**Geometry capacity, lines 236–275.** On any connected component with a usable center reaching radius 4, the radius-4 ball contains at least five vertices. Under the 25% cutoff, even the first three radii 2, 3, 4 require at least 20 vertices, and a ring needs 36. None of the listed exact sizes can pass. For connected M=N graphs the cycle rank M−N+1 is one. These sectors can study branching and a single cycle but cannot contain an extended square mesh. A connected (7,10) graph has cycle rank four. Changing from (6,6) to (7,10) also changes density. Keep fixed-mean-degree sequences separate from density interventions.

## 4. Make the controls and scale gates executable

- **E01** — Freeze the Laplacian, isolate convention, centers, radius and diffusion windows, plateau width, allowed slope drift and minimum eligible mass. Use separate calibration and blind evaluation graphs. Include tiny cases whose correct answer is unresolved. Require recovery on eligible known geometries and a bounded false-positive rate on negative families, reported by size. Include shortcut-contaminated rings and bottlenecks. Record abstentions separately so an evaluator that always abstains fails.
- **G2b** — Define a joint per-graph pass indicator. Require connectivity, usable windows and the registered geometry criteria on the same graph. Report total passing, failing and unresolved Born mass without dropping unresolved branches. For example, if the required passing mass is q, passing mass below q but passing plus unresolved mass at least q is inconclusive. Freeze q and the time aggregation before confirmation. Distinguish a snapshot from sustained behavior.
- **E05** — Specify Metropolis target, inverse temperature, proposal, rejection clock, burn-in and mixing checks. Distinguish a V-only target from one using the full Hamiltonian diagonal. Specify gamma/J_ref and a mobility measure such as expected fraction of initial edges lost. Use a prespecified common range and first crossing, report equal-time results too, and flag absent overlap. Matching on mobility can remove part of the effect. Treat it as a sensitivity analysis. Avoid matching on final degree in the primary analysis if degree change is a proposed mechanism.
- **E04–E07** — Check the observation grid independently of Krylov convergence. Compare 81, 161 and 321 samples with a fixed quadrature rule, and check against spectral time integration on small fixtures. Freeze one configuration selection rule, tie-break, holdout sector, multiplicity family, total compute cap and disposition of failed or unstarted cells. Extra seeds at the same size do not test scaling. A resource failure leaves the scientific question open.
- **Milestones** — Lines 209–215 require quotient and dephasing tests before P2, while lines 404–407 defer them. Put tiny reference implementations in E00 and defer production versions, or explicitly scope each gate to the backend it validates. Define R2-only settings separately because J1=1 in the sweep excludes them. Move a size-feasibility check ahead of E07. Keep the two permitted revision families named and bounded before the first failure.
- **Later gates** — In E13 the proposed internal mass term commutes with both graph dynamics and hopping. Its evolution factors out, so a position measurement tracing over the internal state cannot see mass-dependent transport. Use this as a negative control. In E17 a massive relativistic dispersion is quadratic to leading order near zero momentum. Require a held-out range where competing predictions differ by more than the error budget, or return unresolved even if the 5% fit criterion passes.

## Recommended first decision

Run the algebraic fixtures and blinded evaluator calibration first. Then ask whether the registered flux changes conditional connectivity in the 21-start census while all exact nulls hold. Reserve a distinct size for replication. If the effect survives, use E05 to test how it depends on coherence. If it does not, close that specific contrast. Either outcome leaves extended geometry undecided until a controlled solver reaches informative scales.
