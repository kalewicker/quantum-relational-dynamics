"""Compare the native sparse operator with the independent dense edge-set oracle."""
from itertools import combinations
import os
import subprocess
import unittest

import numpy as np
from numpy.testing import assert_allclose

from oracle.reference import features, hamiltonian, sector


def relabelings(n, graphs):
    # Adjacent transpositions generate all vertex permutations.
    index = {g: i for i, g in enumerate(graphs)}
    for v in range(n-1):
        p = list(range(n))
        p[v], p[v+1] = p[v+1], p[v]
        yield [index[frozenset(tuple(sorted((p[a], p[b]))) for a, b in g)]
               for g in graphs]


class NativeMatrix(unittest.TestCase):
    def compare(self, cases):
        args = [" ".join(map(str, (n, m, *w, *potential, int(lap), eta)))
                for n, m, w, potential, lap, eta in cases]
        lines = iter(subprocess.check_output(
            os.environ.get("QRD_MATRIX", "build/qrd-matrix"),
            text=True, input="\n".join(args)+"\n").splitlines())
        for n, m, w, potential, lap, eta in cases:
            graphs = sector(n, m)
            edges = list(combinations(range(n), 2))
            by_mask = {sum(1 << edges.index(e) for e in g): k for k, g in enumerate(graphs)}
            order = [by_mask[mask] for mask in sorted(by_mask)]
            ref = hamiltonian(n, m, w, potential, lap, eta)[np.ix_(order, order)]
            actual = np.zeros_like(ref)
            y = np.zeros(len(graphs), complex)
            for i, k in enumerate(order):
                mask, tri, sq, wedge, penalty, yr, yi, *row = next(lines).split()
                self.assertEqual(by_mask[int(mask)], k)
                d, a, c = features(n, graphs[k])
                self.assertEqual((int(tri), int(sq), int(wedge)),
                                 (a, c, sum(t*(t-1)//2 for t in d)))
                self.assertAlmostEqual(float(penalty), sum((t-2*m/n)**2 for t in d))
                y[i] = complex(float(yr), float(yi))
                last = -1
                for col, real, imag in zip(*[iter(row)]*3, strict=True):
                    j = int(col)
                    self.assertGreater(j, last)
                    last = j
                    actual[i,j] = complex(float(real), float(imag))
                    self.assertNotEqual(actual[i,j], 0)
            with self.subTest(n=n, m=m, lap=lap, weights=w):
                assert_allclose(actual, ref, atol=1e-12, rtol=0)
                assert_allclose(actual, actual.conj().T, atol=1e-12, rtol=0)
                idx = np.arange(len(graphs))
                x = (idx % 7 - 3) + 1j*(idx % 11 - 5)
                assert_allclose(y, ref @ x, atol=1e-11, rtol=0)
                for p in relabelings(n, [graphs[k] for k in order]):
                    assert_allclose(actual[np.ix_(p,p)], actual, atol=1e-12, rtol=0)
        self.assertIsNone(next(lines, None))

    def test_all_tiny_sectors(self):
        self.compare([(n, m, (1, .5, .25), (.5, -.25, .75), lap, .43)
                      for n in range(2, 6) for m in range(n*(n-1)//2+1)
                      for lap in (False, True)])

    def test_isolated_rules_and_phase_pair(self):
        self.compare([(5, 5, w, (0, 0, 0), True, eta)
                      for w in [(0,0,0), (1,0,0), (0,1,0), (0,0,1), (1,.5,0)]
                      for eta in (0, np.pi/4)])
