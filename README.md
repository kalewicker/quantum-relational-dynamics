# Quantum Relational Dynamics

[Revised research plan v0.2](PLAN.md) · [Experimental design review](METHODOLOGY.md)

This project studies quantum evolution on a basis of simple graphs with fixed vertex and edge counts. Its first research question is whether configuration-space flux changes connectivity conditional on the starting graph while preserving the uniform ensemble mean.

## Current status · M1

The C++20 implementation assembles a sparse Hermitian Hamiltonian and applies it to complex vectors. It aggregates overlapping moves before applying the phase and uses unphased weights for the Laplacian diagonal. The degree target is fixed at 2M/N. This small-sector backend accepts at most 5,005 states.

All ten tests pass. The native comparison covers 58 matrices, including both kinetic conventions in every sector through five vertices, plus isolated rules and phase controls. The Python oracle independently enumerates cycles and reconstructs the dense matrix. Tests compare every entry, Hermiticity and equivariance under adjacent vertex swaps to absolute tolerance 1e-12, and complex matrix-vector products to 1e-11.

**E00 remains open.** M2 begins with Krylov evolution and dense spectral comparisons. Eigenpair, quotient, dephasing, checkpoint and remaining analytic checks are pending. The volume-window helper only tests eligibility. E01 blind calibration and registration remain outstanding. No E02–E08 runs have started. The (7,7) holdout is reserved.

## Reproduce the engineering checks

Use CMake 3.20+, a C++20 compiler, uv and Python 3.12. From this directory run

```sh
uv sync --locked --python 3.12
cmake -S . -B build -DPython3_EXECUTABLE="$PWD/.venv/bin/python"
cmake --build build
ctest --test-dir build -V
.venv/bin/python -m oracle.fixtures
```

## December 13, 2026 | M0 and initial M1 work

Eight tests passed on AppleClang 17 and Python 3.12.13. The native fixture emits every state and rewrite instance for 2 through 5 vertices. The independent Python reference classifies pairs of edge sets and checks all 1,098 states, including empty and complete graphs. Separate checks reproduce the 21-orbit six-vertex census, degree shift, phase controls, analytic evolution and minimum volume windows.

The first dense test choice (4 vertices, 3 edges) failed the active triangle-flux requirement. The spanning-forest check confirms gauge equivalence there for the tested mixed dynamics. Retain that fixture as a negative control. The replacement (5,5) has active flux and six representative starts. Maximum absolute numerical error across unitarity, uniform population and signed cancellation checks was 1.33e-14 or less against tolerance 1e-10. These checks use four times and do not estimate a scientific effect.
