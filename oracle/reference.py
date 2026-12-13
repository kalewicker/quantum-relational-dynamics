"""Small, deliberately direct edge-set oracle. No native indexing or move generator."""
from itertools import combinations, permutations

import numpy as np


def sector(n, m):
    return [frozenset(g) for g in combinations(combinations(range(n), 2), m)]


def components(n, g):
    groups = [{v} for v in range(n)]
    for a, b in g:
        x, y = groups[a], groups[b]
        for v in x | y:
            groups[v] = x | y
    return frozenset(map(frozenset, groups))


def features(n, g):
    d = tuple(sum(i in e for e in g) for i in range(n))
    # Count cycles by traversing all orderings, dividing by rotations and reversals.
    def cycles(k):
        return sum(all(tuple(sorted((p[i-1], p[i]))) in g for i in range(k))
                   for p in permutations(range(n), k)) // (2*k)
    return d, cycles(3), cycles(4)


def rules(g, h):
    removed, added = g-h, h-g
    if len(removed) == len(added) == 1:
        ends = set(next(iter(removed))) ^ set(next(iter(added)))
        if len(ends) == 2:
            return (1, 3) if tuple(sorted(ends)) in g else (1,)
    if len(removed) == len(added) == 2:
        vertices = set.union(*(set(e) for e in removed))
        if len(vertices) == 4 and vertices == set.union(*(set(e) for e in added)):
            return (2,)
    return ()


def census(n, m):
    remaining = set(sector(n, m))
    while remaining:
        g = min(remaining, key=lambda h: sorted(h))
        orbit = {frozenset(tuple(sorted((p[a], p[b]))) for a, b in g)
                 for p in permutations(range(n))}
        remaining.difference_update(orbit)
        yield g, len(orbit)


def hamiltonian(n, m, weights=(1, .5, 0), potential=(0, 0, 0), lap=True, eta=0):
    if not 2 <= n <= 5 or not 0 <= m <= n*(n-1)//2:
        raise ValueError("dense oracle restricted to valid sectors through N=5")
    graphs = sector(n, m)
    size = len(graphs)
    adjacency = np.zeros((size, size))
    for i, j in combinations(range(size), 2):
        adjacency[i,j] = adjacency[j,i] = sum(weights[k-1] for k in rules(graphs[i], graphs[j]))
    d, triangles, squares = zip(*(features(n, g) for g in graphs))
    degrees = np.array(d)
    a = np.array(triangles)
    b = (degrees*(degrees-1)//2).sum(axis=1)
    # Row = target, column = source. Aggregate before applying the phase.
    phase = eta*(np.outer(b, a) - np.outer(a, b))
    diagonal = np.array(potential) @ np.array([((degrees-2*m/n)**2).sum(axis=1), a, squares])
    if lap:
        diagonal += adjacency.sum(axis=1)
    return np.diag(diagonal) - adjacency*np.exp(1j*phase)


def conditional_response(delta, sizes):
    weights = np.asarray(sizes)/sum(sizes)
    return weights @ delta, np.sqrt(weights @ np.square(delta))


def loop_residual(zero, flux):
    """Maximum chord distance from trivial relative flux on a fundamental cycle."""
    if (not np.array_equal(zero != 0, flux != 0)
            or not np.allclose(abs(zero), abs(flux), atol=1e-12, rtol=0)
            or not np.allclose(zero.diagonal(), flux.diagonal(), atol=1e-12, rtol=0)):
        raise ValueError("unmatched Hamiltonians")
    # Transport a phase along each spanning tree. Remaining edges close cycles.
    phases = {}
    residual = 0.
    for root in range(len(zero)):
        if root in phases:
            continue
        phases[root] = 1.
        stack = [root]
        while stack:
            i = stack.pop()
            for j in np.flatnonzero(zero[:,i]):
                if i == j:
                    continue
                value = phases[i]*flux[j,i]/zero[j,i]
                if j in phases:
                    residual = max(residual, abs(phases[j]-value))
                else:
                    phases[j] = value
                    stack.append(j)
    return float(residual)
