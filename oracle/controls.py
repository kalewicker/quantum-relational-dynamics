"""Tiny E00 references. Both controls operate in labeled sector order."""
from itertools import permutations

import numpy as np
from scipy.sparse import csr_matrix, diags, eye, kron
from scipy.sparse.linalg import expm_multiply

from .reference import census, sector


def quotient(n, m, h):
    """Return normalized orbit columns and representative-sum Hamiltonian."""
    if not 2 <= n <= 5 or not 0 <= m <= n*(n-1)//2:
        raise ValueError("tiny quotient sector required")
    graphs = sector(n, m)
    if h.shape != (len(graphs), len(graphs)):
        raise ValueError("operator dimension")
    index = {g: i for i, g in enumerate(graphs)}
    reps, sizes = zip(*census(n, m))
    columns = np.zeros((len(graphs), len(reps)))
    for j, g in enumerate(reps):
        for perm in permutations(range(n)):
            image = frozenset(tuple(sorted((perm[a], perm[b]))) for a, b in g)
            columns[index[image], j] = 1
    if not (np.array_equal(columns.sum(axis=0), sizes) and np.all(columns.sum(axis=1)==1)):
        raise ArithmeticError("invalid orbit partition")
    sums = columns.T @ h[:, [index[g] for g in reps]]
    roots = np.sqrt(sizes)
    q = columns / roots
    reduced = sums * roots[None,:] / roots[:,None]
    if not np.allclose(h @ q, q @ reduced, atol=1e-11, rtol=0):
        raise ArithmeticError("orbit subspace is not invariant")
    return q, reduced


def dephase(h, rho, gamma, time):
    """Exponential action of graph-basis Lindblad evolution, row-major vectorization."""
    d = len(h)
    if not 1 <= d <= 252 or h.shape != (d,d) or rho.shape != h.shape:
        raise ValueError("tiny density matrix required")
    if not np.isfinite([gamma,time]).all() or gamma < 0 or time < 0:
        raise ValueError("invalid channel parameters")
    if not np.allclose(h, h.conj().T, atol=1e-12, rtol=0):
        raise ValueError("non-Hermitian Hamiltonian")
    identity = eye(d, format="csr")
    a = csr_matrix(h)
    commutator = kron(a,identity,format="csr") - kron(identity,a.T,format="csr")
    damping = np.full(d*d, -float(gamma))
    damping[::d+1] = 0
    generator = -1j*commutator + diags(damping)
    return expm_multiply(time*generator, rho.ravel()).reshape(d,d)
