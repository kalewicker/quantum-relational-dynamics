# E06-001 · Preparation and flux

Six vertices, six edges, full 5,005-dimensional labeled space. Use E04's verified mixed Laplacian (R1=1, R2=0.5, R3 off), zero gauge and the same phase orientation. Freeze four cells in order.

| Cell | Potential | Flux coefficient |
|---|---|---|
| null | 0 | 0 |
| null_flux | 0 | π/4 |
| zero | E04 | 0 |
| quarter | E04 | π/4 |

E04 potential is half the summed squared degree deviation from two minus half the square count. Remove exactly this diagonal for the first pair. Only null is an exact uniform ground-state control. The second cell checks whether response persists without the explicit potential.

## Estimand

For each cell let G be expected largest-component fraction in the normalized ground projector. D is the corresponding time average over 10–20 for a uniform incoherent mixture of all labeled basis starts. The mixture is identity/5005 and invariant under every unitary here, hence D = 136/143 exactly. Use that identity throughout. Cross-check with archived E02 mixed-L, E03 L-gridzm and E04 quarter spectral averages for null, zero and quarter. Report max per-start errors at 81/161/321 observations against projected integrals, require final error ≤0.001 and ensemble and orbit population errors ≤1e-9. E04 parent replay includes the independent spectral fixture. No simulated time grid for null_flux. Its D follows analytically.

The only primary statistic is signed (G−D) at quarter minus (G−D) at zero. Report its sign and magnitude. Use absolute magnitude ±1e-7 in fraction units, lower endpoint floored at zero. Above if lower >0.001, below if upper <0.001, otherwise unresolved. This allowance is an engineering convention, with no sampling inference or certified bound. Report the V=0 pair, connectivity probability and all 21 orbit masses descriptively. No ranked promotion. This compares preparation-specific flux responses. It cannot imply relaxation, a preparation procedure, geometry, or a change of the uniform population under unitary dynamics.

## Numerics and stop rules

Use full-space restarted Lanczos on the realification (seed 417, 40 vectors, tol 1e-12, maxiter 500) for the minimum. Independently diagonalize all six Fourier sectors of a six-cycle with LAPACK evr and repeat with disjoint three- and two-cycles using evx. These checks share the Hamiltonian. Retain the lowest 12 eigenpairs or whole smaller block. Require Hermiticity and permutation symmetry to 1e-12 and complete dimension. Include all levels within 1e-9 of minimum. Require a next level more than 1e-6 higher and the last retained level in each truncated block no lower than that level minus 1e-9. Average uniformly over the ground space. Report multiplicity and gap.

Require absolute residuals and energy/gap agreement ≤1e-9, orthogonality error ≤1e-10, equal ranks and projector Frobenius difference ≤1e-8. Check total mass and uniformity within each orbit to 1e-10. Require null row sums ≤1e-12, rank one, zero energy and uniform orbit weights to 1e-9. Validate against full tiny matrices and a degenerate fixture before launch.

After parent verification, consume on directory creation. One sequential worker, 1800 seconds total analysis, 2 GiB estimated against min(4 GiB, 40% physical RAM). Store the log, cell files, status of all four cells and hashes. Any failure or missing cell blocks interpretation. No retries or new time evolutions. No seven-vertex access.
