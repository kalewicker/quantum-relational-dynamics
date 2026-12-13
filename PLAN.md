# Quantum Relational Dynamics (QRD)
## A falsification-first research program for emergent computational physics

**Version 0.2 | December 2026 | Revised research and implementation plan**

Derived from v0.1 (SHA-256 7b9febeea4b2951cee142a361c91444e6b60824f87a229dc5031c975f6333368). Implementation status lives in README.md. Design choices below are proposals until recorded in a frozen run manifest.

**First decision** — Can synthetic flux change conditional connectivity while the uniform population mean stays fixed? The initial deliverable answers a finite-graph question. Extended spatial geometry requires a separate scale gate.

**Primary question:** Can a quantum system whose microscopic degrees of freedom describe relations, rather than points in a prescribed geometry, possess a robust low-energy or dynamical sector that behaves like relativistic spacetime and quantum matter?

**First deliverable:** a reproducible exact-diagonalization laboratory for quantum graph rewriting, together with classical graph, quantum-walk and causal-set reference models. Later stages proceed only when the relevant earlier results survive independent tests.

---

## 1. Research philosophy and scope

The hypothesis is not that a sufficiently intricate graph will become a universe. It is that a restricted family of quantum relational dynamics may have a geometric phase, that physical locality may be a property of this phase rather than of the computer running it, and that its effective dynamics might approach relativistic quantum field theory under coarse-graining.

Separate five claims that are often conflated:

1. A discrete relational basis can support ordinary quantum mechanics.
2. Its dynamics favor extended, low-dimensional geometry without a spatial embedding.
3. Its excitations obey a shared relativistic causal structure, including interactions.
4. Geometry responds dynamically to matter and has gravitational behavior.
5. The entire theory is fundamentally computable with finite or effectively specified information.

The first can be demonstrated by construction. The others are independent research problems. In particular, an exact numerical quantum simulation is not proof that physical reality is a classical program, nor is a graph Laplacian proof of gravity.

### 1.1 Design rules

- **No background geometry in the main model:** no coordinates, prescribed lattice, preferred axes, spatial embedding, or distance-dependent microscopic coupling.
- **No hidden optimization:** the Hamiltonian defines physical dynamics; evaluation metrics do not feed back into it during a run. Any search or fitting of Hamiltonians occurs outside the simulated system and is logged.
- **Quantum mechanics first:** use a Hermitian Hamiltonian and a defined inner product. Do not attach ad hoc complex weights to a classical branching tree and call it quantum evolution.
- **No forced success:** norm renormalization, deleting unwanted graphs, geometric initialization and postselection are not allowed to silently manufacture a result.
- **Distinguish three localities:** locality of primitive transformations, locality in an event partial order, and physical locality measured by operational propagation. They need not coincide.
- **Falsify claims independently:** failure to recover geometry is not a failure of quantum mechanics; successful geometry is not evidence of relativity.
- **Keep the controls:** predetermined geometries are legitimate benchmarks, not candidate emergent universes.
- **Do not optimize generic complexity:** a dense expander or an intricate random graph can have high complexity while being a terrible model of spacetime.

### 1.2 What is deliberately assumed at first

The initial Hamiltonian uses a simulation parameter t, a fixed number N of addressable vertices, fixed edge count M, and conventional complex amplitudes. These are regulators and modeling choices, not derived physics. A complete-pair address space is used to represent possible relations; it is not a spatial metric. It does permit graph-distant switches, so microscopic locality is not guaranteed. Permutation-invariant observables are required, but permutation symmetry does not itself establish diffeomorphism invariance. The initial graph is a candidate **spatial** configuration, not a Lorentzian spacetime or a causal set. The causal-set track is a separate spacetime benchmark until a correspondence is demonstrated.

### 1.3 Hypotheses and negative outcomes

| ID | Hypothesis | Evidence against it in the tested domain |
|---|---|---|
| H1 | Quantum rewriting is represented consistently and independent of implementation bookkeeping. | Non-Hermitian transitions, label-dependent observables, unresolved path-counting or convergence errors. |
| H2 | Flux changes conditional graph dynamics. Separately, dephasing changes conditional outcomes. | A sufficiently precise upper bound below the registered effect threshold for the corresponding comparison. |
| H3 | A relational model produces robust extended spatial geometry. | Dense hubs, fragmented components, small-world expansion, or geometry only at hand-picked sizes or parameters. |
| H4 | Effective excitations exhibit relativistic propagation with a common speed. | Persistent anisotropy, incompatible species speeds, nonrelativistic dispersion or uncontrolled shortcuts. |
| H5 | The relativistic sector is robust under interactions and coarse-graining. | Relevant Lorentz-breaking operators, unstable continuum fits, or continual fine tuning. |
| H6 | Geometry and matter interact through an approximately universal gravitational response. | Probe-dependent geometry, no conserved effective stress tensor, or inconsistent response with the target gravitational theory. |
| H7 | Different microscopic rules share an effective universality class. | Apparent agreement is a finite-size artifact or relies on independently fitting all observables. |

A negative simulation constrains only its specified model, parameter range, state preparation, scales and numerical error. It cannot experimentally exclude all discrete physics.

## 2. Program architecture and dependencies

```text
                     exact quantum consistency (P1)
                                  |
                  spatial geometry selection (P2)
                       /                      \
       causal histories (P3a)             relational probes (P3b)
                       \                      /
                    relativistic sector (P4)
                                  |
             interacting fields + renormalization (P5)
                                  |
                 gauge/topological excitations (P6)
                                  |
                    matter-geometry coupling (P7)
                                  |
                  universality + predictions (P8)

Independent reference tracks: causal sets, fixed-lattice QCA,
classical graph ensembles, known gauge/topological models.
```

P1 and P2 are outlined below as the initial release. P3–P8 are gated designs, not promises that any preceding stage will succeed. The reference tracks may be implemented before the corresponding research stage.

## 3. Stage P1: quantum relational rewriting laboratory

### 3.1 Choose the smallest nontrivial ontology

Let G be a simple undirected graph on the labeled vertex set {0,...,N-1}. The possible edges are indexed lexicographically by (i,j), i<j. The labeled computational basis is

$$\mathcal H_{N,M}=\operatorname{span}\{|G\rangle: |E(G)|=M\},\qquad \langle G|G'\rangle=\delta_{GG'}.$$

Its dimension is

$$D=\binom{N(N-1)/2}{M}.$$

| N | M | Labeled basis size D | Use |
|---:|---:|---:|---|
| 4 | 3 | 20 | exhaustive algebra and relabeling tests |
| 5 | 5 | 252 | exact eigensolver tests |
| 6 | 6 | 5,005 | first graph ensemble |
| 7 | 7 | 116,280 | larger mean-degree-2 sector |
| 8 | 8 | 3,108,105 | stretch goal; matrix-free or symmetry reduction |
| 7 | 10 | 352,716 | mean degree approximately 3 |

Start with all graphs in the fixed sector, including disconnected graphs. Do not remove them merely because they are unattractive. Connected-only subspaces can be added as explicit alternative models; they change the admissible transitions. Fixed M makes degree control and accounting easy, but suppresses edge-number-changing physics. Later add 0..M_max edge sectors with explicit reversible creation/annihilation terms and convergence in the cutoff.

A basis graph is not a quantum state of space in the classical sense: a general state is a coherent superposition of graphs. The exact state vector stores complex128 amplitudes; the machine representation is a numerical approximation to the defined model.

### 3.2 Rewrite operators

Implement separate rule families, each with explicit inverses:

**R1: edge relocation.** Replace occupied edge (u,v) with absent edge (u,w), distinct u,v,w. One endpoint is retained. Enumerate the moved edge, common vertex and destination; inverses are automatic. This allows changes in degrees and connectivity.

**R2: degree-preserving 2-switch.** For four distinct vertices, replace edges (a,b),(c,d) with either valid absent pairing (a,c),(b,d) or (a,d),(b,c). Count each unordered removed/added pair once. This preserves every vertex degree, and therefore cannot create a different degree sequence. Use it in a separate block or combine with R1.

**R3: wedge-conditioned relocation.** In R1, require that (v,w) is occupied in the unchanged part of the graph. The condition is the same after reversal. Compare it with unconstrained R1; it may reduce graph-distant moves but does not prove a microscopic causal bound.

All transformations conserve M and prohibit loops and duplicate edges. No rewrite may depend on the arbitrary numeric ordering of vertices except for enumeration/deduplication. The rule instances, not merely distinct endpoints, define matrix elements; inverse weights must agree. For any new rule, generate and check the inverse before use.

### 3.3 Hamiltonian

Work in units hbar=1. Let A_r be the symmetric weighted adjacency matrix of the configuration graph induced by Rr, with multiplicities from distinct physical rewrite instances. Let D_r be its row-sum diagonal. Use two kinetic conventions as separately registered model variants:

$$H_A=V-\sum_r J_r A_r,\qquad H_L=V+\sum_r J_r(D_r-A_r).$$

The adjacency convention can reward high rewrite mobility even when V=0; the Laplacian convention controls for that through a compensating diagonal. Do not interpret differences as purely phase effects. For a fair phase intervention, keep the same diagonal, transition support, and |H_GG'|.

Proposed permutation-invariant diagonal potential:

$$V(G)=\lambda_d\sum_v(d_v-d_*)^2+\lambda_\triangle C_3(G)+\lambda_4 C_4(G).$$

C_k counts simple undirected cycles of length k (each counted once), d_* is fixed by the experiment, and couplings can have either sign except lambda_d >=0 in the main sweep. For simple graphs C3=tr(A_G^3)/6. Compute C4 via common-neighbor pairs: (1/2) sum over unordered u<v of binomial(|N(u) intersect N(v)|,2). Validate with explicit cycle enumeration. No component penalty, dimension reward, target graph overlap, or coordinate term in the primary model. Such terms may appear only in explicitly marked engineered-geometry positive controls. A square-cycle term is already a structural inductive bias; any success must be reported as conditional on that bias and tested by ablation.

Define J_ref>0 as the energy unit; publish all couplings relative to J_ref. For scaling, record both raw per-instance J and a predeclared normalization by an upper bound on possible moves per graph, since move counts can grow with N. Do not confuse a changed energy normalization with a physical continuum limit.

### 3.3.1 Required equivalence tests

**R1 and degree bias.** With unit rewrite weights, vertex u offers d_u occupied neighbors and N−1−d_u absent destinations. Therefore

$$
D_1(G)=2M(N-1)-\sum_u d_u^2,\qquad
\sum_u(d_u-d_*)^2=\sum_u d_u^2-4Md_*+Nd_*^2.
$$

For R1 alone, H_L at degree coupling lambda_d equals H_A at lambda_d−J1 up to a scalar identity. At lambda_d=J1, Laplacian kinetics exactly cancels the explicit quadratic degree penalty in the adjacency representation. Changing d_* alone has no observable effect in a fixed sector. Register this as a matrix and evolution fixture. Use an algebraic test outside the main sweep if needed. Count equivalent arms once. With R2 enabled retain its additional J2 D2 diagonal separately.

**Rule-specific checks.** R2 alone fixes the entire degree vector, so the degree penalty is constant within each reachable block. The flux feature b is constant there too, making the phase a pure difference of vertex potentials. R3 alone preserves the component partition because the unchanged v–w edge supplies a replacement path in both directions. Connectivity cannot respond. Tabulate reachable blocks, frozen states, invariant metrics and nontrivial flux per arm. A spanning forest plus each non-tree edge gives a complete fundamental-cycle test on small configuration graphs. Keep the Laplacian diagonal real and based on unphased weights.
### 3.4 Coherent phase structure

A real Hamiltonian already produces interference through unitary evolution. The additional question is whether nontrivial phase structure on the configuration graph changes selection.

For a graph transition G->G', define

$$H_{G'G}=-J_r e^{i\phi(G',G)},\quad \phi(G,G')=-\phi(G',G).$$

For multiple instances sum their amplitudes before computing transition magnitudes. The first phase experiments must use one symmetric real weight per graph pair (aggregate all enabled instances first) so the magnitude-matched comparison is exact.

Implement three controls:

1. Zero phase, H0, real off-diagonal weights.
2. Pure gauge phase phi(G',G)=theta(G')-theta(G), with theta determined by permutation-invariant features. This is a basis rephasing. Transform the initial state too; diagonal observables must agree. It is a mandatory negative control for spurious phase effects.
3. Nontrivial flux: define two invariant integer features a(G)=triangle count, b(G)=sum_v binomial(d_v,2); set phi(G',G)=eta[a(G)b(G')-a(G')b(G)]. Check orientation and Hermiticity. Measure loop flux arg(product of directed phase factors) around configuration-space cycles. If every tested cycle is trivial or if the features are constant in a sector, label this intervention degenerate and do not claim a phase test. Extend features only under a new registered variant.

This phase is a deliberately synthetic, possibly globally defined interaction, not a derived physical gauge field. Local motif-conditioned phases are a follow-up. A phase on a single edge or a tree of configuration states has no gauge-invariant loop flux.

### 3.5 Evolution and preparations

$$|\psi(t)\rangle=e^{-iHt}|\psi(0)\rangle,\quad P(G,t)=|\psi_G(t)|^2.$$

Implement:

- Dense spectral evolution for D<=1,000 as an oracle (lower limit allowed on constrained hardware).
- Matrix-free Lanczos/Krylov exponential action for larger D; estimate residual and test timestep subdivision and Krylov dimension convergence.
- Lowest eigenpairs via a restarted Hermitian Lanczos solver; independently verify residuals and degeneracy. Ground-state observables are distinct from real-time dynamics.
- Optional thermal expectations for tiny D via the full spectrum. A classical Boltzmann graph ensemble is not the same as a quantum Gibbs state.

Preparations:

- basis graph chosen uniformly from the labeled sector using seeded sampling;
- orbit-symmetrized graph state, uniform over all distinct labelings of a chosen graph;
- uniform coherent superposition over the entire sector;
- reference ring, random regular or fragmented state where the sector permits; explicitly tag geometric seeds;
- incoherent mixture of the same graph probabilities for small density-matrix controls.

Under unitary dynamics the system does not generically relax to the ground state. Report time-averaged observables, fluctuations, and dependence on preparation separately from equilibrium/ground-state analysis. No cooling, measurement, or reweighting in the primary closed-system trajectories. If introducing a bath or adiabatic preparation later, specify it as a new model.

### 3.6 Vertex identity and permutation symmetry

The labeled basis is a tractable regulator. For every permutation p, require H U_p=U_p H and O U_p=U_p O for invariant observables (O diagonal in the graph basis here). A labeled basis state and its relabeling are related but not literally the same vector. Run equivalent preparations under relabeling and test equality of invariant predictions.

A later quotient solver may use normalized orbit states

$$|[G]\rangle=\frac{1}{\sqrt{|[G]|}}\sum_{g\in[G]}|g\rangle.$$

For permutation-invariant H, the quotient matrix is the orbit-state projection of H. If r_ij is the sum of transition matrix elements into orbit j from one representative of orbit i, then Hbar_ji=sqrt(s_i/s_j) r_ij where s_i=|orbit i|. Include intra-orbit transitions on the diagonal. Test against the labeled solver and use canonical labeling with exact automorphism group sizes; do not equate deduplicated graph counts with physical amplitudes. Quotienting restricts the state space to the invariant sector and is not equivalent to arbitrary labeled initial states. Marks/probe degrees of freedom must participate in the permutation action in later stages. A graph-ID hash is not a physical identity.

### 3.7 Quantum versus classical comparison

Implement matched controls, preserving model distinctions:

| Control | Dynamics | What it establishes |
|---|---|---|
| C0 | Uniform graph sampling at fixed N,M | combinatorial baseline |
| C1 | Classical symmetric rate process q(G->G')=|H_G'G|/J_ref per unit dimensionless time | effect of configuration connectivity without coherence |
| C2 | Metropolis-Hastings using symmetric proposal or full proposal-ratio correction and V | classical diagonal-energy selection |
| C3 | Unitary H0 | coherence without extra flux |
| C4 | Unitary H_flux, same diagonal and magnitudes | dependence on gauge-invariant phases |
| C5 | Lindblad dephasing of graph basis with rate gamma | progressive removal of coherence in the same Hamiltonian |
| C6 | Ground state / tiny-D Gibbs state | equilibrium selection, not dynamical relaxation |

For C5 use L_G=sqrt(gamma)|G><G|, giving off-diagonal damping -gamma rho_GG'. Implement exact tiny-D density-matrix evolution or converged quantum trajectories. Check trace, Hermiticity, positivity and gamma=0 recovery. Strong dephasing can freeze dynamics (quantum Zeno regime); do not compare only equal clock times and mistake slower mobility for geometry. Compare over time and at matched accessible transition activity where feasible. Dephasing is a label-basis operation; if using orbit sectors redefine the channel and label the change. Classical rates are chosen baselines, not the universal classical limit. Exact ground state versus classical thermal ensemble are different preparation regimes; report independently.

### 3.7.1 Population null and representative starts

For E04, draw a labeled graph uniformly, evolve its basis state and average the expected largest-component fraction over starts. The initial ensemble is

$$
\rho_0=D^{-1}\sum_G |G\rangle\langle G|=I/D.
$$

For either Hamiltonian, unitary evolution leaves this state unchanged. The C5 projectors also give zero dissipator on it, and the C1 symmetric rates preserve uniform probabilities. Thus **every fixed graph observable has the same population mean at every time** across these arms. A linear time average preserves that equality. The result holds even with a complicated potential and nonzero loop flux. This is an instance of the [invariant-state property of bistochastic dynamics, Proposition 4 and preceding discussion](https://arxiv.org/pdf/1811.11784#page=5).

A 20-seed panel can give a nonzero signed difference from sampling alone. More seeds estimate zero more accurately. This argument does not cover the uniform coherent vector, a conditioned ensemble, ground states, or a nonlinear summary of conditional responses. C2 can move the uniform ensemble because its target measure can differ.

**Independent check.** The reference enumeration covers all six-edge subsets of the 15 possible edges on six vertices with connectivity measured by component size. Largest-component sizes 6, 5, 4 and 3 occur 3,660, 1,230, 105 and 10 times respectively. The exact mean fraction is **136/143**, already about 95.1%, even though only 73.1% of graphs are connected. Test the full distribution as well as the mean. A mean above 90% would be a particularly weak proxy for branch-level connectivity.

Under all 720 permutations the 5,005 graphs form **21 orbits**. The orbit size × number of orbits is 10×1, 15×1, 60×3, 90×2, 120×1, 180×3, 360×9 and 720×1. For invariant observables and equivariant dynamics, evolve one ordinary basis representative per orbit in the full labeled space and weight by orbit size. Do not replace that representative with a coherent orbit state. This gives an exhaustive preparation census without requiring a quotient solver.
### 3.8 Unit tests and hard gates (P1)

| Fixture | Expected result |
|---|---|
| Two-state H=J sigma_x, initial basis state 0 | P1(t)=sin²(Jt) |
| Three-state chain | dense eigensolver reference |
| Four-state diamond with two equal paths and pi flux | target amplitude cancels by symmetry; zero-flux case transfers |
| Pure gauge conjugation | invariant observable differences <=1e-10 in tiny exact cases |
| Nontrivial cycle flux | Wilson loop phase invariant under basis rephasing |
| Enumerated graphs N<=5 | exact basis count, unique ranks, rewrite inverse and degree checks |
| Permuted states/graphs | identical invariant predictions, H equivariance |
| Labeled vs quotient invariant states | matching projected Hamiltonian and observables |
| Dephasing channel | trace 1, PSD within tolerance, correct gamma=0 limit |
| Bell reference circuit (separate two-qubit test) | singlet, standard CHSH settings give abs(S)=2sqrt(2), local marginals 1/2 |

For the diamond use edges 0-1, 0-2, 1-3, 2-3 with equal |J|, no diagonal, and exactly one negative edge for pi flux. For CHSH use A0=Z, A1=X, B0=(Z+X)/sqrt(2), B1=(Z-X)/sqrt(2). This is a quantum software sanity test, not emergent Bell nonlocality in graph space.

**Acceptance:** relative Hermiticity residual <=1e-12 on materialized small matrices; matrix-free random-vector bilinear adjoint checks <=1e-10; norm drift <=1e-9 over the registered evolution window; dense versus Krylov observable discrepancy <=1e-7; reversal error ||U(-t)U(t)psi-psi||<=1e-7; eigenpair relative residual <=1e-8. Use absolute checks near zero and specify denominator scales. No routine silent renormalization. Failures produce a diagnostic report and block P2 scientific runs. These are numerical engineering thresholds, not experimental physics constraints.

## 4. Stage P2: emergence of spatial geometry

### 4.1 Evaluator (reusable library)

Evaluate **each sampled basis graph** and then aggregate using Born probabilities. For diagonal O, E[O]=sum_G P(G)O(G). Do not compute a dimension on the probability-averaged adjacency matrix and interpret it as the geometry of a typical quantum branch. The latter can be saved as a separately labeled diagnostic. Exact expectations at small D; at large D use seeded samples with uncertainty estimates. Cache metrics by graph and settings. Keep graph-level distributions, not only means.

| Metric | Definition and precautions |
|---|---|
| Component fraction | largest connected component / N; report all-component size distribution |
| Degree statistics | mean, variance, max, quantiles; fixed M makes mean redundant as a success metric |
| Diameter / distances | within giant component, with disconnected pairs accounted for separately |
| Volume growth | B_v(r)=number of vertices within r hops; fit log B vs log r away from r=0 and saturation |
| Spectral dimension | d_s(tau)=-2 d log P(tau)/d log tau; use continuous-time heat kernel of normalized or combinatorial Laplacian with convention declared |
| Spectral gap | second eigenvalue of declared Laplacian; compare scaling with N |
| Bottlenecks | conductance estimates; distinguish true low-dimensional scaling from two dense clusters with one bridge |
| Motifs | triangles, squares, clustering and graphlet distribution |
| Manifold diagnostics | local link structure when a simplicial complex is available; never infer a unique manifold from graph dimension |
| Transport | propagation/return probabilities, front anisotropy where directions have been independently defined |

For spectral dimension use P(tau)=tr(exp(-tau L))/n on the connected component or declare the all-component convention; the late plateau from zero modes is not a physical dimension. For large sparse graphs, stochastic trace estimation and polynomial/Lanczos heat kernel methods require convergence tests. For volume scaling exclude windows dominated by single hops or >25% of component saturation; report local slopes, window length, uncertainty and fraction of graphs with usable windows. If fewer than three distinct radii survive, return `UNRESOLVED`, not an invented dimension. A convincing scaling claim needs much larger systems than the exact P1 ensembles.

**Geometry capacity.** On any connected component with a usable center reaching radius 4, the radius-4 ball contains at least five vertices. Under the 25% cutoff, even the first three radii 2, 3, 4 require at least 20 vertices, and a ring needs 36. None of the listed exact sizes can pass. For connected M=N graphs the cycle rank M−N+1 is one. These sectors can study branching and a single cycle but cannot contain an extended square mesh. A connected (7,10) graph has cycle rank four. Changing from (6,6) to (7,10) also changes density. Keep fixed-mean-degree sequences separate from density interventions.

- **E01** — Freeze the Laplacian, isolate convention, centers, radius and diffusion windows, plateau width, allowed slope drift and minimum eligible mass. Use separate calibration and blind evaluation graphs. Include tiny cases whose correct answer is unresolved. Require recovery on eligible known geometries and a bounded false-positive rate on negative families, reported by size. Include shortcut-contaminated rings and bottlenecks. Record abstentions separately so an evaluator that always abstains fails.
- Use the combinatorial Laplacian on the largest connected component, with all centers and a mean ball-size curve. Return unresolved for tied largest components in the primary fit. Retain consecutive radii starting at 2 up to 25% saturation. Report singletons separately. Require three radii at minimum.
- Calibrate on public fixtures. Before fresh blind validation, freeze diffusion windows, slope and fit criteria, family eligibility, sample counts and generator hashes. Proposed acceptance per eligible size and family is at least 90% correct positives within 0.5 dimension units and at most 5% false geometry calls per negative family. Count abstentions against positive recovery. Tiny fixtures must abstain. Disclose counts and uncertainty. Never reuse opened validation cases for a new gate.
### 4.2 Reference geometry library

- Paths and rings (d=1); 2D square and triangular tori; 3D cubic tori.
- Random regular graphs, ER G(N,M), degree-preserving randomizations, Watts–Strogatz small-world graphs, trees, stars, cliques, disconnected unions and barbell graphs.
- Match N, M and degree sequence whenever applicable. Where matching is impossible, report the mismatch, not a misleading comparison.
- Run reference scaling at N from 64 to >=4096 where practical, with several aspect ratios and no evaluator access to coordinates except in designated ground-truth diagnostics. Use periodic boundaries when possible.
- Independent causal sets are not passed through spatial graph dimension functions without a declared construction.

### 4.3 P2 run matrix

Each experiment has a machine-readable manifest, configuration hashes and a report, even when it fails. Seeds below are identifiers, not desired random outcomes.

| ID | Experiment | Default setup | Key question |
|---|---|---|---|
| E00 | Algebra fixtures | N<=5, analytic models | Are we simulating the defined theory? |
| E01 | Geometry evaluator fixtures | N=64..4096 reference graphs | Does the evaluator distinguish dimension from small-world structure? |
| E02 | Kinetic census | (6,6), V=0, R1 only (1,0), R2 only (0,1), mixed (1,0.5), both conventions, zero flux | What changes by start and block? |
| E03 | Degree and cycle bias | (6,6) development only, remove equivalent arms | Which biases explain the effect? |
| E04 | Flux intervention | matched H0/Hflux, same initial states; eta=0, pi/4, pi/2, pi | Does nontrivial interference affect geometric statistics? |
| E05 | Classical/dephased comparison | C0–C5; density matrices for N<=5; trajectories for larger feasible N | Does coherence matter beyond slower/faster mobility? |
| E06 | Equilibrium | E04 primary settings and V=0 null, ground projector versus dynamics | Is the response preparation dependent? |
| E07 | Conditional replication | Reserve (7,7) for the same census contract, scale preflight first | Does conditional sensitivity replicate? |
| E08 | Symmetry-reduced scaling | only after quotient equivalence passes | Can the effect be studied at larger N? |
| E09 | Hypergraph pilot | bounded arity, explicit inverse moves; see §7 | Does higher-order relation structure add a measurable capability? |

**E03 exploratory design, subject to a capped manifest:** J1=1; J2/J1 in {0,0.5,1}; lambda_d/J_ref in {0,0.5,2}; lambda_triangle/J_ref and lambda4/J_ref in {-0.5,0,0.5}. Set d_*=2M/N for initial sectors. First run a one-factor-at-a-time screen around the all-zero potential plus a degree-only baseline, then a full 3x3 triangle/square grid at fixed lambda_d=0.5, J2/J1=0.5. Do not launch the full Cartesian product indiscriminately. Use each kinetic convention and the basis census only; separate pilot from confirmation. For initial dynamics use J_ref t in [0,20] with 81 observation times. Check numerical convergence and register extensions separately. Do not change the window solely to capture a favorable transient.

### 4.3.1 Primary contrasts and confirmation

| Question | Proposed primary comparison | Permitted interpretation |
|---|---|---|
| Does flux change conditional dynamics? | E04 paired flux and zero-flux runs within each starting orbit, summarized below | Sensitivity to the chosen synthetic phase |
| Does maintaining coherence affect the outcome? | E05 same Hamiltonian and initial state, zero versus specified nonzero dephasing, plus mobility diagnostics | Sensitivity to the specified channel and clock |
| Does a preparation favor connected graphs? | Signed change in connectivity for a specified nonuniform preparation versus its baseline and named controls | Selection conditional on that preparation |

**Proposed E04 pilot.** Use the example sector and couplings in §5.5, with eta = pi/4 versus 0. Freeze the 21 starts before viewing results. For each start i define delta_i as the flux arm minus the zero-phase arm for time-averaged expected largest-component fractions over dimensionless time [10,20]. Use the primary statistic

$$
R=\sqrt{\sum_i (s_i/5005)\,\delta_i^2}.
$$

Publish all signed differences, the largest contributions, and the exact-null check that their weighted sum vanishes within propagated numerical tolerance. A positive R indicates different conditional responses. It cannot establish net preference. A separate, secondary directional test measures the probability of becoming connected from the uniform disconnected stratum. Report the reverse probability too. With uniform within-stratum starts, 1345 times the forward probability must equal 3660 times the reverse probability under these unital arms at each time. Conditioning on the initial graph changes the question and must be disclosed.

**Preparation controls.** The uniform coherent vector under zero-flux Laplacian kinetics with constant potential is stationary because every row sum vanishes after subtracting the constant. Use that as another exact fixture. For a coherent start, matching basis probabilities across flux arms can still change initial energy and energy variance. Log both, define the phase reference for preparation, and transform the state in every pure-gauge check. A basis start matches the first two energy moments automatically under the proposed pairwise magnitude and diagonal match.

**Confirmation.** Determine a smallest scientifically meaningful effect before opening held-out results. Bound solver, quadrature and sampling errors separately. For a deterministic census, report a numerical interval and no seed p-value. Require its lower bound to exceed the meaningful threshold for a positive result, its upper bound to fall below it for a negligible result, otherwise report inconclusive. For sampled arms choose the preparation count from a target interval width using pilot variability. Pair starts, nest trajectory and Born sampling within starts, and avoid treating observation times as replicates. A nonsignificant difference alone cannot establish equivalence.

Use J_ref=1, d_*=2M/N and the same dimensionless couplings at replication. Replace 5005 with the sector dimension in the replication statistic. Only pi/4 versus zero is primary. Other angles are exploratory. For each grid use composite trapezoidal averages with both endpoints. Report absolute changes under refinement. Require a prespecified quadrature error budget and independent spectral checks before accepting the grid. Grid agreement alone is insufficient to rule out aliasing.

- **E05** — Specify Metropolis target, inverse temperature, proposal, rejection clock, burn-in and mixing checks. Distinguish a V-only target from one using the full Hamiltonian diagonal. Specify gamma/J_ref and a mobility measure such as expected fraction of initial edges lost. Use a prespecified common range and first crossing, report equal-time results too, and flag absent overlap. Matching on mobility can remove part of the effect. Treat it as a sensitivity analysis. Avoid matching on final degree in the primary analysis if degree change is a proposed mechanism.
- **E04–E07** — Check the observation grid independently of Krylov convergence. Compare 81, 161 and 321 samples with a fixed quadrature rule, and check against spectral time integration on small fixtures. Freeze one configuration selection rule, tie-break, holdout sector, multiplicity family, total compute cap and disposition of failed or unstarted cells. Extra seeds at the same size do not test scaling. A resource failure leaves the scientific question open.
- For E05 start with gamma/J_ref = 0, 0.1, 1, 10, primary 1 versus 0 under H0. Use continuous symmetric C1 rates and a C2 chain proposing uniformly among all single occupied/absent edge exchanges, rejecting forbidden moves and retaining self-loops. Restrict this C2 proposal to R1-only comparisons. For mixed rules use uniform proposal over neighbors with the Hastings degree correction. Use beta J_ref = 1 and V as the primary target. Verify equilibrium against exact block sums on tiny instances. Report proposal attempts separately from Hamiltonian time.
- Development seeds 0–7 apply only to stochastic diagnostics. Never use a seed split in place of the exhaustive census. Reserve a fresh stream starting at 100 for sampled confirmation with a frozen count. Use Holm correction for registered secondary hypothesis tests. Record paired +/-10% perturbations one nonzero coupling at a time and ablate degree and cycle terms separately.
- No configuration promotion by observed rank. Replicate the fixed primary pair only. Freeze numerical budgets, meaningful effect, total cost and exclusions before scientific runs. Record every planned cell including unstarted cells. Missing census cells block the full result. No outcome-dependent replacements. If a scale or resource preflight fails, preserve the holdout unopened.


### 4.4 Decision gates and classifications

Use statuses `NUMERICAL_FAIL`, `UNRESOLVED_SCALE`, `FRAGMENTED`, `SMALL_WORLD`, `DENSE_HUB`, `GEOMETRY_CANDIDATE`, `ROBUST_GEOMETRY`, and `MODEL_FALSIFIED_IN_DOMAIN`. These labels are explanatory, not scalar rewards. Always save underlying observables. Thresholds are defaults to freeze before confirmation; document changes using a new manifest.

**G2a: conditional response.** Require P1, an active flux witness, all exact nulls and the interval decision in §4.3.1. Report sensitivity separately from directional selection. Require E07 for replication.

**G2b: extended spatial geometry.** At least three increasing sizes, ideally a factor >=4 from smallest to largest; >90% of vertices in the giant component for the dominant Born-weighted configurations; evidence of finite-dimensional volume growth and a spectral-dimension plateau over increasing usable windows; comparison against matched random regular/small-world and bottleneck controls; no reliance on a geometric seed. Predeclare target range (initially d=1..3, not necessarily 3) and uncertainty. As a heuristic require agreement of volume and spectral slopes within 0.5 for ordinary homogeneous reference-like phases, but do not reject anomalous diffusion models solely by this criterion; classify them separately. A graph ring forced by degree two and connectivity is a useful sanity check, not an independent discovery of 1D space.

- **G2b** — Define a joint per-graph pass indicator. Require connectivity, usable windows and the registered geometry criteria on the same graph. Report total passing, failing and unresolved Born mass without dropping unresolved branches. For example, if the required passing mass is q, passing mass below q but passing plus unresolved mass at least q is inconclusive. Freeze q and the time aggregation before confirmation. Distinguish a snapshot from sustained behavior. Proposed q = 0.90 at each size for the registered second-half time average. Use the same branch criteria and actual time weights across arms.
**G2c: robustness.** Repeat with independent seeds, held-out sizes, degree-matched controls, coupling perturbations of +/-10%, and ablation of structural biases. Record which biases are necessary. If no sufficiently large controlled solver is available, G2b/G2c remain unresolved even if small systems look wonderful.

If geometry only appears in ground states, continue on equilibrium branch and investigate preparation separately. If classical controls meet preregistered equivalence margins for the same geometry, retain the geometry mechanism but reject a claim that coherence is necessary in that tested regime. If no phase survives scaling, change one architectural assumption at a time (degree constraint, motif term, move family, or relation arity), not the metric. The two allowed revisions are replacing R1 by R3 with R2 unchanged, then separately testing the bounded arity extension of §7 against the original baseline. Register each before use and check endpoint reachability. After both fail, stop the primary branch and publish the negative result.

## 5. Engineering implementation of P1–P2

### 5.1 Language and hardware

Default to C++20 and CMake, with a small Python 3/SciPy oracle and analysis package. This is a proposed stack, not a requirement of the physics. It is consistent with the desire for reusable native simulation modules and modest build artifacts. First target an Apple M1 Pro with CPU parallelism and Accelerate where useful; keep the core portable to Linux. No GPU dependency at v0.1. Use Eigen for small dense matrices or call LAPACK through a thin adapter; use a verified restarted Lanczos implementation or library for large eigenproblems. Avoid custom dense complex linear algebra. A Python oracle is deliberately independent of the C++ indexing and rewrite implementation.

The main scalability problem is Hilbert-space dimension, not drawing or graph matching speed. A complex128 vector needs 16D bytes, so m stored Krylov vectors need about 16Dm bytes, excluding all overhead. For N=7,M=7, 40 vectors need about 71 MiB; for N=8,M=8 they need about 1.85 GiB. If a CSR matrix has 100 entries per row and 16-byte complex values plus 4-byte indices, it adds roughly 20*100*D bytes (about 5.8 GiB at N=8,M=8), plus row pointers. These are illustrative memory estimates, not benchmark results. Rule multiplicity, index width and workspace can change them substantially.

Set a configurable memory cap (default 4 GiB or 40% of physical RAM, whichever is smaller) and a per-run time cap (default 30 minutes for pilots, 2 hours for explicitly approved confirmation batches). Estimate allocations before executing; checkpoint and classify `RESOURCE_LIMIT` rather than silently pruning amplitudes. Do not automatically launch the largest sector. First benchmark matvec throughput on E02. A run of order N=8 may still be too slow even if its vectors fit.

### 5.2 Repository layout

```text
qrd/
  CMakeLists.txt
  cmake/
  configs/{fixtures,pilot,confirm,reference}/
  include/qrd/
    basis/{graph_bits,combinadic,orbit_basis}.hpp
    rules/{rule,relocate,two_switch,conditioned}.hpp
    quantum/{hamiltonian,linear_operator,krylov,eigensolver}.hpp
    eval/{geometry,spectrum,statistics,decision}.hpp
    reference/{classical,qwalk,causalset}.hpp
    io/{manifest,checkpoint,report}.hpp
  src/                   # implementations, CLI and backend adapters
  tests/{unit,property,integration,golden}/
  oracle/                # NumPy/SciPy implementation and reference fixtures
  analysis/              # independent post-processing, figures, comparisons
  docs/{theory,metric_contracts,experiment_registry}/
  runs/                  # gitignored immutable run directories
```

Keep the physics kernel, evaluator and experiment controller separate. The evaluator never changes graph dynamics. A controller may issue a suggested next experiment from the registered matrix, but automatic parameter optimization is off. The same geometry library should accept graph objects exported from unrelated artificial-life or hypergraph projects. Causal-set and spatial metrics use separate typed interfaces so inappropriate metrics cannot be applied accidentally.

### 5.3 Core data structures and contracts

```cpp
using StateIndex = std::uint64_t;
using Complex = std::complex<double>;
struct GraphBits { std::uint64_t edges; std::uint16_t n; };
struct Move { GraphBits target; std::uint16_t rule_id; double weight; };
struct LinearOperator {
    virtual std::uint64_t size() const = 0;
    virtual void apply(std::span<const Complex> x,
                       std::span<Complex> y) const = 0;
    virtual ~LinearOperator() = default;
};
```

For N<=11, a uint64 holds the edge mask; larger N requires an explicitly different storage representation. Fixed-popcount ranking uses the combinatorial number system: for sorted occupied edge indices e_0<...<e_{M-1}, rank=sum_j binomial(e_j,j+1). Check rank/unrank on exhaustive small sectors, checked integer arithmetic, and overflow before allocation. Use dense vectors indexed by rank rather than a hash table of floating amplitudes. Rule enumeration yields deterministic, sorted, aggregated target indices and weights. For the quotient solver replace ranking with verified canonical representatives and orbit-size accounting.

### 5.4 Main matvec algorithm

Use a gather implementation to avoid atomics: each worker owns a contiguous row range and writes only its own y entries. Hermiticity gives the incoming coefficient by conjugating the outgoing coefficient for the same pair. Do not assume it is real when flux is enabled.

```text
apply(x, y):
    parallel for i in disjoint contiguous row ranges:
        G = basis.unrank(i)
        neighbors = aggregate_rewrite_instances(G)
        diagonal = V(G) + kinetic_diagonal(neighbors)
        acc = diagonal * x[i]
        for (j, outgoing_Hji) in neighbors:
            acc += conjugate(outgoing_Hji) * x[j]
        y[i] = acc
```

Start with CSR for tiny matrices, cache only inexpensive graph features, then compare against matrix-free enumeration. Parallelize independent experiment runs only after memory accounting; do not oversubscribe BLAS and worker pools. Deterministic reductions for reference runs; log thread count and reduction mode. Benchmark 1,2,4,8 workers as hardware permits. Consider Metal only after profiling: irregular gather and rewrite enumeration may be memory-bandwidth limited; a GPU backend is a performance experiment, not a prerequisite. No amplitude dropping or stochastic truncation in the exact backend.

### 5.5 Numerical and data formats

- Input: versioned TOML or JSON with explicit units, model version, rule set, kinetic convention, sector, coupling values, phase definition, initial state, seed, solver tolerances, time samples and caps.
- Manifest: resolved config, git revision, compiler flags, library versions, hardware, RNG algorithm, seed, hash of basis/rules, experiment ID and parent experiment ID if relevant.
- Checkpoints: versioned little-endian binary amplitude vector plus JSON metadata and checksum; atomic write/rename; include exact model hash and current time. Do not resume under incompatible model or basis. Test round-trip and interrupted writes.
- `observables.csv`: time, norm, energy, probabilities and registered metrics with uncertainties; `graph_samples.csv`: sample ID, graph ID, sampling probability metadata, metrics; `solver.csv`: errors, residuals, iterations, wall time and peak memory; `summary.json`: typed gates and reasons; `report.md`: consolidated scientific interpretation.
- Ground states: energy, residual, degeneracy/gap estimate, chosen vector/ensemble convention, distribution of observables. When ground states are degenerate, report projector-averaged results or explicit preparation dependence rather than arbitrary eigensolver outputs.
- Causal/spatial metrics that do not apply emit null plus a reason; never replace null with zero.

Illustrative single E04 arm. The E00 fixture schema is separate from the future versioned scientific runner schema. This example alone cannot authorize a batch.

```json
{
  "schema_version": 1,
  "experiment_id": "E04",
  "sector": {"vertices": 6, "edges": 6},
  "rules": {"relocate": 1.0, "two_switch": 0.5, "conditioned": 0.0},
  "kinetic": "laplacian",
  "potential": {"degree_target": 2.0, "degree": 0.5, "triangle": 0.0, "square": -0.5},
  "phase": {"kind": "motif_flux", "eta": 0.7853981633974483},
  "initial": {"kind": "uniform_random_basis", "seed": 0},
  "evolution": {"t_max": 20.0, "samples": 81, "norm_tol": 1e-9, "krylov_max": 40},
  "limits": {"memory_mib": 4096, "wall_seconds": 1800},
  "metrics": "geometry_v1"
}
```

Use a paired zero-phase config identical except for phase settings. The runner rejects unknown keys and invalid parameter combinations; enforce the cap by hardware-aware preflight even if the config requests more memory. Krylov maximum is not a guarantee of convergence: subdivide or fail with a diagnostic. E04 is not confirmation until the contrast is frozen.

### 5.6 CLI and workflow

Proposed CLI (to implement, not commands that already exist):

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j 8
ctest --test-dir build --output-on-failure
python -m oracle.fixtures --output tests/golden
./build/qrd validate configs/pilot/e02.json
./build/qrd estimate configs/pilot/e02.json
./build/qrd run configs/pilot/e02.json --out runs/E02_seed0
./build/qrd batch configs/pilot/manifest.json --max-jobs 1
./build/qrd report runs/E02_seed0
python -m analysis.compare --manifest configs/confirm/manifest.json
```

Every run must be replayable from resolved config, code version and seed. Batch is restartable and never overwrites previous results. Report generator recomputes summaries from saved raw data and verifies consistency with the manifest. Maintain a single markdown report per batch that lists every attempted configuration, including resource failures.

### 5.7 Implementation milestones and first execution order

| Milestone | Implementation | Acceptance / runs |
|---|---|---|
| M0 | Theory and metric contracts, E00 fixture schema, independent Python oracle | Exact algebra, orbit census, null and scale fixtures |
| M1 | graph masks, rank/unrank, R1/R2/R3, V, sparse Hamiltonian | exhaustive N<=5 and permutation tests; E00 |
| M2 | dense oracle bridge, Krylov, eigensolver, checkpointing, tiny quotient and dephasing references | convergence, reversibility, diamond and flux tests; E00 |
| M3 | geometry evaluator, reference generators, reporting | E01 with deliberately pathological controls |
| M4 | real-time and ground-state runner, classical controls | E02, E03 pilots |
| M5 | phase controls, density matrices and comparison pipeline | E04, E05, E06 pilots and confirmation freeze and E07 feasibility |
| M6 | held-out confirmation, resource profiling | E07; write positive or negative report |
| M7 | orbit backend and scaling checks | E08 only if P1 equivalence and useful P2 signal |
| M8 | higher-order pilot | E09 only if a concrete limitation motivates it |

**First thing to build:** the exact small-state Hamiltonian oracle and the graph evaluator, not a new general-purpose GPU hypergraph engine. Run E00 and E01 before any search. If the first build fails a test, issue a patch with the exact fixture, expected value, fix and explicit experiments to rerun. Do not move forward because the visualization looks encouraging.

## 6. P3: causal histories and operational locality

This stage consists of two independent branches. A successful spatial graph phase is not yet a Lorentzian spacetime.

### 6.1 P3a — causal-set geometry benchmark

Implement finite Poisson sprinklings in causal diamonds in 1+1 and 2+1 dimensional Minkowski spacetime; add 3+1 when the evaluator is validated. Sample uniformly in spacetime volume (rejection sampling with known bounding box is acceptable); construct causal order by future time and timelike/null separation in units c=1. Store transitive closure in bitsets and a transitive reduction separately. Supply only the order to the evaluator; coordinates remain in the ground-truth module. Include curved examples only once the flat controls pass.

Negative controls: random layered posets, chains, antichains, transitive random DAGs and Kleitman–Rothschild-like layered orders. Do not compare a Hasse-diagram degree directly with spatial degree. A causal set can have large link valency even if the continuum limit is local.

Observables:

- Ordering fraction r = 2R/[n(n-1)], R = number of comparable unordered pairs. For a uniformly sprinkled Minkowski interval, the continuum expectation is f(d)=Gamma(d+1)Gamma(d/2)/(2 Gamma(3d/2)). Numerically invert f for Myrheim–Meyer dimension, report sampling uncertainty, and use only appropriate intervals. For d=2, f=1/2.
- Longest chain length as a proper-time proxy, calibrated with interval size and density; count interval volumes and compare joint distance/volume scaling.
- Interval abundance histogram: number of ordered comparable pairs whose open interval has exactly k events. Test shape against known sprinklings; no single histogram establishes manifoldlikeness.
- Discrete scalar wave operator and retarded propagator, beginning with a documented causal-set construction in known dimensions. Use the correct dimensional constants, nonlocality scale, boundary corrections and convergence against continuum plane-wave or compact-support references. Do not improvise a graph Laplacian and call it the d'Alembertian.

**E10:** verify synthetic causal sets against analytic ordering fraction and chain scaling across sizes and densities. Transform coordinates and the entire sampling region under boosts; relation matrices must agree up to numerical boundary tolerance. Also sample independently in transformed diamonds and compare ensemble distributions. This checks code and statistical covariance, not proof that an emergent model is Lorentz invariant.

**E11:** implement a small-poset history/path-sum study using a documented causal-set action (e.g. the Benincasa–Dowker action in the chosen dimension). First enumerate labeled natural orders and correct their weights for linear-extension multiplicity if the intended measure is unlabeled; explicitly state whether automorphism weighting is used. Fix a finite boundary and a normalization convention. Compare phase-weighted sums against random-phase, magnitude-only and classical Boltzmann counterparts; report average phase and cancellation uncertainty. An oscillatory amplitude sum is not a probability distribution over individual histories. Define coarse-grained history classes, their decoherence functional or boundary transition amplitudes before using probabilistic language. Suppressing a class of layered orders is not enough to establish an emergent continuum. Stop if sign cancellations defeat precision; do not replace complex weights with absolute values and keep the same physical interpretation.

### 6.2 P3b — probes coupled to quantum graphs

Extend the basis to |G,v,s>, where v is a marked vertex and s is a two-state internal probe label. First use a single-particle probe: H_total=H_graph tensor I + sum_G |G><G| tensor H_probe(G). A simplest probe is H_probe(G)=-g A_G tensor I + m I tensor sigma_x. This is an adjacency quantum walk and generally nonrelativistic; it is a negative/control starting point, not the final Dirac mechanism. Rewrites preserve vertex marks under simultaneous relabeling. Probe-dependent backreaction is absent or limited by this initial ansatz; explicitly calculate whether terms entangle probe and graph.

**E12:** fixed graph propagation: rings, lattices, expanders, random graphs and graphs drawn from P2. Compare spectral, geometric and propagation distances. Compute response to localized probe preparations, front arrival threshold sensitivity, and shortcut effects. Quantum continuous-time walks have tails outside a nominal front; distinguish an approximate Lieb–Robinson bound from strict relativistic microcausality.

**E13:** evolve graph and probe jointly, vary J_graph/g over {0,0.1,1,10}. Compare graph-conditional probe distributions and the reduced probe density matrix. Test if the notion of distance changes too quickly to support coherent transport. Record entanglement and probe-induced graph changes rather than collapsing the graph at every observation.

In E13 the proposed internal mass term commutes with both graph dynamics and hopping. Its evolution factors out, so a position measurement tracing over the internal state cannot see mass-dependent transport. Use this as a negative control.
**E14:** add a second distinguishable probe (then exchange-symmetric probes later); test whether independently defined probe species reconstruct similar distances and causal cones. Avoid assuming a tensor factor for an emergent region until its operational algebra is specified.

### 6.3 Scheduling and relational time

The ordering of numerical Hamiltonian terms is not a physical foliation. Compare Trotter orderings only in their converged limit; noncommuting local moves can have genuine order effects. For disjoint commuting moves, verify [H_A,H_B]=0 in exact fixtures. For history models, define independent events by their supports and causal dependencies, then compare amplitudes under reorderings of the same partial order while avoiding double-counting linear extensions. A commuting-square fixture is not proof of full refoliation invariance.

**E15:** prototype a constrained clock model with H_constraint=H_clock+H_system (or a discrete history-state construction), and recover conditional system dynamics using an explicit clock observable. This is a test of one relational time construction, not a derivation that all physical time emerges. Later propose a genuine constraint algebra with independently defined lapse-like operations and test closure. Do not label the external t from P1 as physical proper time without an operational map.

**Gate G3:** validated causal-set controls; an explicit map from the candidate model's events and observables to causal and geometric relations; stable probe-defined effective locality. If the graph-to-causal-set map is absent, report two unrelated successful toy models, not a unified theory. Clock and refoliation claims remain unresolved until the constraint/history model is validated.

## 7. Higher-order relations and hypergraph branch

Hypergraphs are not introduced solely because they are more expressive. Introduce them if the graph model demonstrably lacks a needed structural or interaction capability.

### 7.1 Minimal extension (E09)

Use bounded arity k=2,3, a fixed vertex set and edge counts M2,M3. Store canonical unordered hyperedges as vertex masks. The Hilbert dimension before symmetry reduction is C(C(N,2),M2)*C(C(N,3),M3). For example N=5,M2=3,M3=2 gives 120*45=5,400 states. Define each basis as a set of distinct hyperedges; incidence and relation types are explicit. Restrict first to replacing one endpoint of one occupied hyperedge while preserving its arity and to reversible pair switches. A 3-edge is not automatically a filled triangular face: simplicial closure is a separately registered model restriction. If later using oriented faces, carry orientation and define operators accordingly.

Compare true incidence metrics with clique-projected graphs, which can introduce shortcuts or manufacture triangles. Use the incidence bipartite graph and a declared hypergraph Laplacian or boundary operators; record projection conventions. Compare to pairwise graph baselines with similar incidence count or interaction budget. Use hyperedges as primitive many-body terms for probes, and test whether any new effect cannot be reproduced by a matched pairwise model with auxiliary degrees of freedom.

### 7.2 Variable-size rewriting

Add vertex/edge creation only after fixed-size Hamiltonians work. New sectors need a defined Hilbert space, inner product, conserved quantities if any, label/automorphism treatment and explicit adjoint creation/annihilation rules. Use finite cutoffs, compute boundary occupation and verify convergence when increasing them. Do not simply append vertices to a vector and drop amplitudes in overflowing states. Distinguish arbitrary naming from creation of physical identity. Recursive hypergraphs and rule-valued degrees of freedom are separate long-term extensions; avoid introducing them until a concrete missing mechanism has been identified.

## 8. P4: relativistic effective dynamics

### 8.1 Benchmark Dirac quantum walk (E16)

Implement a one-dimensional two-component discrete-time unitary walk on a ring. In dimensionless lattice units, choose

$$U(k)=\begin{pmatrix}n e^{-ik}&-im\\-im&n e^{ik}\end{pmatrix},\quad n=\sqrt{1-m^2},\quad 0\le m\le1.$$

The eigenphases obey cos(omega)=n cos(k). For small m and k, omega^2≈m^2+k^2. Test the full exact dispersion first, then the long-wavelength approximation. The quasi-energy is periodic; extra high-momentum modes must be tracked rather than erased. Build wavepacket propagation, group velocity and mass recovery tests. The regular lattice and imposed coin are positive controls, not emergent physical laws.

### 8.2 Candidate emergent Dirac sector (E17–E18)

Transfer the mechanism to a geometric candidate phase using relationally defined orientation, internal port/coin degrees of freedom or a graph spectral operator. The existence of globally compatible ports is itself a hypothesis. A graph eigenvalue is not automatically a physical momentum. On nonperiodic graphs, use independently reconstructed charts and mode localization diagnostics, with uncertainty and out-of-sample verification; avoid defining a momentum variable by fitting the desired dispersion.

- E17: test massless and massive sectors against held-out low-momentum data; compare relativistic E^2=m_eff^2 c_eff^4 + c_eff^2 p^2 to quadratic, gapped and anisotropic alternatives. Report residuals and the usable scale window. Start with 1+1D, not the Standard Model.
- E18: test multiple probe species, propagation directions, inertial/boost-like operational transformations and conservation laws. Fit one shared c_eff; separate species-specific fits are a negative result for universal Lorentz behavior. For interaction experiments measure commutators or retarded response outside the inferred cone. Mere isotropy in one frame is insufficient.

In E17 a massive relativistic dispersion is quadratic to leading order near zero momentum. Require a held-out range where competing predictions differ by more than the error budget, or return unresolved even if the 5% fit criterion passes.
**Gate G4:** reproducible relativistic dispersion and common limiting speed across multiple scales, independently defined momenta, absence or controlled scaling of extra low-energy modes, and operational causal tests. Pre-register pilot tolerances (e.g. <5% shared-speed mismatch and <5% held-out relative dispersion error over a stated low-energy window, with absolute residual near zero). These are exploratory engineering criteria many orders of magnitude weaker than real physical bounds. Full Lorentz invariance, chirality and no-signalling are additional claims, not automatic consequences of this gate.

## 9. P5: interacting quantum matter and renormalization

**E19:** add two-probe scattering and simple contact or graph-mediated interactions. Verify unitary evolution and compare the free limit to P4. Benchmark an established interacting 1+1D model (e.g. a lattice Thirring-type or transverse-field Ising model) with known continuum behavior. The Ising critical point is useful as a universality reference, not as a candidate for full particle physics.

**E20:** construct a coarse-graining map using a defined isometry, real-space blocking, spectral truncation with error bounds, or tensor-network renormalization. Fit effective couplings to a fixed training subset of correlation functions; predict held-out correlation functions, scattering or spectral observables. Track discarded weight and stability under alternate coarse-graining choices. Compare at equal physical ratios, not merely equal vertex numbers.

Track dimensionless couplings, correlation length in cutoff units, critical exponents, scaling collapse, and operator content. Specifically test symmetry-breaking terms in the effective action: unequal time/space derivative coefficients, direction-dependent dispersion, different limiting speeds, relevant Lorentz-violating operators, and their flow under interactions. A small free-particle discretization error is not sufficient: radiative corrections can regenerate large low-energy violations [R4].

**E21:** replicate fixed-point or scaling behavior across two independently parameterized microdynamics, then perturb a relevant and an irrelevant coupling as identified by the candidate flow. Determine whether tuning to a critical surface is required. Distinguish attractive universality from a fine-tuned isolated model.

**Gate G5:** controlled scale separation and predictive coarse-graining with quantified truncation; symmetry-breaking operators flow away or are protected by an identified symmetry/mechanism. If no controlled RG map exists, do not extrapolate a few small graph sizes to Planck-scale physics.

## 10. P6: gauge and topological excitations

Start with reference systems with known algebraic structure, then investigate relational versions. Gauge redundancy and fermionic statistics cannot be inferred solely from persistent patterns.

- **E22 (benchmark):** implement toric-code Hamiltonian on a small periodic cell complex, H=-J_e sum_v A_v-J_m sum_p B_p, where A_v is product of X on incident edges and B_p product of Z around a face. Check commutation, charge constraints, Wilson loops, ground-space structure, and the appropriate anyonic braiding phase. A 2D toric code is not the 3+1D electromagnetic field.
- **E23 (relational transfer):** attach quantum link states or derive them from a candidate relational sector; define face incidence and compatible rewrites that preserve or dynamically respect gauge constraints. Test whether gauge structure was imposed or arises in an effective subspace. Use Wilson loops, charge conservation, confinement/deconfinement diagnostics, topological stability, and correct exchange/braiding operations.
- **E24 (chiral challenge):** analyze low-energy mode multiplicities and symmetry/anomaly consistency. Benchmark a known lattice fermion construction (e.g. overlap or domain-wall) before trying to derive chiral modes. Nielsen–Ninomiya-type obstructions apply under specified assumptions; enumerate which assumption the proposed escape changes. Do not claim chiral Standard Model matter from a single relativistic dispersion curve.

**Gate G6:** gauge-invariant observable algebra, explicit charge constraints, verified excitation statistics and robust effective sector. If the algebra is inserted microscopically, claim a realization on a dynamical graph, not emergence of gauge symmetry from nothing. A route to anomaly-free chiral matter remains a major open obstacle.

## 11. P7: matter–geometry coupling and emergent gravity

Extend the joint graph/matter model with a Hermitian reciprocal coupling, not a one-way geometric reward. For an illustrative interaction term H_int = g sum_v Q_v tensor O_v, Q_v is a permutation-covariant local structural operator and O_v a matter observable; both must be Hermitian, and the sum invariant. Choose operator support and coupling signs explicitly. A matter-dependent graph penalty is an engineered coupling; its physical interpretation must be derived from observables.

- **E25:** measure how a localized matter excitation changes graph observables and how those changes affect independent probe trajectories. Compare reciprocal dynamics to frozen-geometry and one-way controls. Conserve total energy in the closed Hamiltonian model and quantify measurement effects.
- **E26:** reconstruct an operational effective metric from multiple matter species using propagation and clock observables. Test universal coupling rather than mere graph attraction. Compare independently calibrated curvature and stress-like quantities, and quantify gauge/coordinate ambiguity.
- **E27:** in a 3+1 dimensional or otherwise appropriate gravitational sector, test weak-field behavior, constraint consistency and response to multiple source configurations against the target theory. Do not demand a Newtonian inverse-square law in 1+1D; 2+1D pure GR has no local propagating graviton. A lower-dimensional target must be specified separately (e.g. a defined dilaton-gravity model if studying 1+1D gravity). Only test massless spin-2 modes where they are physically appropriate. Address the assumptions of Weinberg–Witten-type restrictions, and establish an effective gauge redundancy or another consistent escape rather than ignoring the theorem.

**Gate G7:** a predictive effective matter-geometry relation, common metric for probes, conservation/constraint tests and nontrivial held-out response consistent with a defined gravitational theory. Without a derivation of the correct degrees of freedom and equations, call the outcome adaptive geometry, not gravity.

## 12. P8: universality, strict computability and novel predictions

**E28:** compare at least three independent microscopic families (e.g. graph, bounded hypergraph and an independently formulated relational operator model) under a common coarse-graining contract. Freeze the observable dictionary before comparing. A shared universality class requires matching scaling behavior and relevant operator content, not just a similar dimension.

**E29:** distinguish computable amplitudes from a finite state ontology. Restrict a discrete-time variant to a finite universal gate alphabet with algebraically specified entries; compare its effective predictions to the continuous-Hamiltonian numerical model. Finite circuits may yield a countable dense subset of states, while limits can still have subtle computability properties. Exact finite-basis simulations with floating-point arithmetic do not establish that nature has finite information capacity. Evaluate precision resources and error accumulation; do not mistake approximate numerical simulability for exact efficient computability.

**E30:** derive an effective observable correction only after the model reproduces the relevant conventional prediction. Candidates include modified dispersion, polarization-dependent propagation, deviations from universal speed, or constrained correlation effects. Define units and match emergent parameters to measured scales with independent calibration. Include uncertainty, degeneracies with astrophysical/systematic effects and comparison to current experimental literature. Do not select a Planck-scale mapping solely to evade constraints. A model that predicts excessive Lorentz violation should be rejected in that parameter regime, rather than redefining the detector observable afterward.

**Gate G8:** a consistent effective theory with a quantitative, independently checkable prediction that distinguishes it from at least one existing model. Until that point QRD is a laboratory for mechanisms of emergence, not experimentally established new physics.

## 13. Scaling and risk management across the program

| Risk | Detection | Response |
|---|---|---|
| Combinatorial Hilbert explosion | preflight dimension, matvec timing, peak RSS | orbit projection, fixed sectors, sparse/matrix-free operations; stop at cap |
| Canonical labeling erases quantum multiplicity | quotient disagrees with labeled oracle | fix orbit normalization; keep labeled reference |
| Artificial geometry from bias | cycle/degree ablation, matched nulls | report engineered features honestly; search for weaker mechanisms |
| No relaxation under unitarity | energy conserved, preparation dependence | separate equilibrium and dynamics; explicitly define bath if used |
| False dimension plateau | narrow fit window, saturation, bottleneck controls | return unresolved; scale size before claiming continuum |
| Externally inserted time or coordinates | manifest and observable provenance audit | isolate benchmark assumptions; relational-clock track |
| Quantum approximations erase coherence | flux fixtures, discarded-weight/observable errors | converge against exact small systems; reject unvalidated backend |
| Sign problem for histories | average phase decays, cancellation error dominates | exact finite enumeration, analytic resummation where available, stop rather than phase-quenched substitution |
| Emergent relativity fails with interactions | speed mismatch, relevant operators | investigate protecting symmetry or abandon tested model |
| Chiral/gauge/gravity no-go obstruction | mode counts, anomaly and constraint tests | identify theorem assumptions and explicit escape; no cosmetic relabeling |
| Research becomes endless parameter search | registry of hypotheses and negative results | fixed pilot budgets, two revision families per failed gate, written go/no-go decisions |

### 13.1 Approximate backends (not part of the first implementation)

Consider symmetry reduction first. A tensor-network approximation requires an explicit factorization, e.g. potential edge qubits, and a contraction ordering; a changing graph does not automatically provide an efficient tensor network. Complete-pair edge indexing creates long-range terms in many natural tensor orderings. Benchmark MPS/TTN or variational approaches against exact overlap, energy, phase-sensitive observables and geometric distributions. Ground-state approximation methods may fail for real-time volume-law entanglement. Never treat a sampled classical trajectory ensemble as an approximation to complex interference unless an unbiased estimator and error analysis are established.

Use a separate large-N classical graph ensemble to develop metrics and identify candidate Hamiltonian biases. It cannot establish that the corresponding quantum model is geometric. Use rental CPU/GPU resources only after profiling shows an actual speed or memory bottleneck and projected scientific benefit. Report maximum validated sizes, not hypothetical capacity.

### 13.2 Reporting contract

Each batch report contains:

1. Hypothesis and exact model version; changed assumptions since last run.
2. Full experiment list and attempted parameter/seed configurations.
3. Fixture results, numerical errors, resource limits and reproducibility hashes.
4. Registered primary contrasts and effect sizes, uncertainty and all null controls.
5. Finite-size and sensitivity analysis, including unresolved metrics.
6. Interpretation split into directly observed results, plausible mechanisms, and unsupported claims.
7. Gate decision (`PASS`, `FAIL`, `UNRESOLVED`, `RESOURCE_LIMIT`) with criteria and reason.
8. Exact next run IDs and configs, or a stop decision. Record patch history without deleting failures.

The output is intended to be a portable research diary rather than a success narrative. Never merge data across different Hamiltonians or measurement regimes without marking the change.

## 14. Initial experiment checklist and go/no-go tree

```text
M0–M2 / E00 algebra and numerical checks → M3 / E01 blind calibration
  failure → preserve, diagnose, version and rerun affected fixtures
  pass → E02 census and bounded E03 development → E04 primary pair
    exact null fails → stop and diagnose
    no loop flux → degenerate intervention
    E05 channel comparison and E06 equilibrium comparison → separate decisions
    E07 feasibility → held-out conditional replication or resource limit
    E08 scaling → G2b and G2c only at eligible sizes
      unresolved scale → stop geometric inference
      robust signature → P3, then G3 before candidate P4
      resolved failure → bounded registered revisions or close branch
```

**Priority order for the next coding session:** M0 -> M1 -> M2 -> M3, followed by E02 on N=6,M=6. Keep E09 and later physics disabled by default. The primary decision follows §4.3.1.

## 15. Literature and relationship to existing work

The program synthesizes existing research directions; neither quantum graphity nor quantum graph dynamics is a new invention here. The particular initial Hamiltonian, phase intervention, controls and experimental gates are proposed for this laboratory and are not claimed to have been validated in the literature. The following primary papers and reviews were used as conceptual anchors; this is a focused reading list, not an exhaustive systematic review.

- **[R1]** T. Konopka, F. Markopoulou, S. Severini, *Quantum graphity: A model of emergent locality*, Phys. Rev. D 77, 104029 (2008). https://doi.org/10.1103/PhysRevD.77.104029 — dynamic relations and low-energy geometric phases; nearest conceptual antecedent to P1–P2.
- **[R2]** P. Arrighi, S. Martiel, *Quantum causal graph dynamics*, Phys. Rev. D 96, 024026 (2017). https://doi.org/10.1103/PhysRevD.96.024026 — rigorous unitary and causal graph dynamics; useful when extending beyond the exploratory Hamiltonian.
- **[R3]** L. Bombelli, J. Henson, R. D. Sorkin, *Discreteness without symmetry breaking: a theorem* (2009). https://arxiv.org/abs/gr-qc/0605006 — Lorentz-invariant sprinkling and restrictions on finite-valency graph extraction.
- **[R4]** J. Collins et al., *Lorentz invariance and quantum gravity: An additional fine-tuning problem?*, Phys. Rev. Lett. 93, 191301 (2004). https://doi.org/10.1103/PhysRevLett.93.191301 — motivates interacting rather than merely kinematic Lorentz tests.
- **[R5]** S. Surya, *The causal set approach to quantum gravity*, Living Reviews in Relativity 22, 5 (2019). https://doi.org/10.1007/s41114-019-0023-1 — causal geometry, dynamics and continuum challenges.
- **[R6]** S. Carlip, *Causal sets and an emerging continuum*, Gen. Relativ. Gravit. 56, 95 (2024). https://doi.org/10.1007/s10714-024-03281-1 — path-integral suppression of large non-manifoldlike classes; not yet a continuum proof.
- **[R7]** A. Bisio, G. M. D'Ariano, A. Tosini, *Quantum field as a quantum cellular automaton: the Dirac free evolution in one dimension*. https://arxiv.org/abs/1212.2839 — explicit reference for P4.
- **[R8]** G. M. D'Ariano, P. Perinotti, *Quantum cellular automata and free quantum field theory*, Front. Phys. 12, 120301 (2017). https://doi.org/10.1007/s11467-016-0616-z — relativistic limits of quantum automata, including higher-dimensional controls.
- **[R9]** M. Levin, X.-G. Wen, *String-net condensation: A physical mechanism for topological phases*, Phys. Rev. B 71, 045110 (2005). https://doi.org/10.1103/PhysRevB.71.045110 — emergence of gauge bosons and fermions in suitable quantum systems.
- **[R10]** B. Hensen et al., *Loophole-free Bell inequality violation using electron spins separated by 1.3 kilometres*, Nature 526, 682–686 (2015). https://doi.org/10.1038/nature15759 — benchmark experimental reason to avoid Bell-local measurement-independent hidden-variable models.
- **[R11]** P. Arrighi, M. Christodoulou, A. Durbec, *On quantum superpositions of graphs, no-signalling and covariance*, J. Phys. A (2025). https://doi.org/10.1088/1751-8121/adc881 — graph naming, covariance and no-signalling issues relevant to later extensions.
- **Further literature tasks:** consult the original Nielsen–Ninomiya lattice-fermion literature and modern reviews before implementing E24. Likewise, consult the original Weinberg–Witten theorem and its precise assumptions before E27. These are future stage literature tasks rather than verified implementation specifications.

## 16. Summary of decisions and limitations

- Chosen C++20 + Python oracle, CPU-first, exact small-sector quantum graph dynamics. These choices can be revised without changing the scientific questions.
- Start with graphs, not arbitrary recursive hypergraphs, so quantum consistency and geometry selection can be independently debugged. Fixed edge/vertex count, global evolution parameter, and the synthetic flux intervention are explicit compromises.
- Record implementation and execution status separately. Engineering thresholds and budgets are provisional until frozen. No fixture result establishes a physical effect.
- Exact quantum scaling is likely to be the biggest blocker. If only tiny graphs are reachable, publish selection effects without asserting geometric emergence. A successful P1 is not even a partial derivation of general relativity by itself.
- The later stages contain substantial unsolved mathematical physics. They are designed to make these obstacles visible, not to presume that a succession of coding milestones will solve them.

The guiding principle is to make the simplest claim that survives the harshest available test. The desired outcome is not necessarily a single miraculous rule; a robust class of relational quantum dynamics, or a precise demonstration of why that class fails, would both constitute meaningful progress.
