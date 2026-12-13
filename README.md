# Quantum Relational Dynamics

[Revised research plan v0.2](PLAN.md) · [Experimental design review](METHODOLOGY.md)

This project studies quantum evolution on a basis of simple graphs with fixed vertex and edge counts. Its first research question is whether configuration-space flux changes connectivity conditional on the starting graph while preserving the uniform ensemble mean.

## Current status · M2 in progress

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

**E00 remains open.** Next implement and independently verify low eigenpairs, including degenerate subspaces. Checkpointing, quotient, dephasing and remaining analytic controls are outstanding. The volume-window helper only tests eligibility. E01 blind calibration and registration remain outstanding. No E02–E08 runs have started. The (7,7) holdout is reserved.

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
