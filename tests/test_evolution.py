"""E00 engineering comparisons. No pilot or confirmation sectors."""
from itertools import combinations
import os
import subprocess
import unittest

import numpy as np
from scipy.linalg import eigh

from oracle.reference import components, hamiltonian, sector


def native(x, t, dim=32, lap=True, eta=np.pi/4, cap=4096, tol=1e-10, n=5, m=5, free=False):
    header = f"{n} {m} {t} {dim} {tol} {cap} {int(lap)} {eta} {int(free)}\n"
    data = "".join(f"{v.real:.17g} {v.imag:.17g}\n" for v in x)
    output = subprocess.run(os.environ.get("QRD_EVOLVE", "build/qrd-evolve"),
                            input=header+data, text=True, capture_output=True,
                            check=True, timeout=30).stdout.splitlines()
    stats = np.fromstring(output[0], sep=" ")
    state = np.loadtxt(output[1:], ndmin=2)
    return state[:, 0] + 1j*state[:, 1], stats


class EvolutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        graphs = sector(5, 5)
        edges = list(combinations(range(5), 2))
        cls.order = sorted(range(len(graphs)),
                           key=lambda k: sum(1 << edges.index(e) for e in graphs[k]))
        cls.observable = np.array([max(map(len, components(5, graphs[k])))/5
                                   for k in cls.order])
        rng = np.random.default_rng(417)
        x = rng.normal(size=252) + 1j*rng.normal(size=252)
        cls.x = x/np.linalg.norm(x)

    def test_spectral_window(self):
        for lap, eta in [(False, 0.), (True, np.pi/4)]:
            h = hamiltonian(5, 5, (1,.5,.25), (.5,-.25,.75), lap, eta)
            h = h[np.ix_(self.order, self.order)]
            d, v = eigh(h)
            x = self.x if lap else np.eye(1,252, dtype=complex)[0]
            energy = np.vdot(x, h @ x)
            coeff = v.conj().T @ x
            maxima = np.zeros(4)
            y = x
            for step in range(1, 81):
                y, stats = native(y, .25, lap=lap, eta=eta, tol=1e-10/80)
                self.assertLessEqual(stats[3], 1.00001e-10/80)
                ref = v @ (coeff*np.exp(-1j*d*step*.25))
                errors = [np.linalg.norm(y-ref), abs(np.linalg.norm(y)-1),
                          abs(np.vdot(y, h @ y)-energy),
                          abs(self.observable @ (abs(y)**2 - abs(ref)**2))]
                maxima = np.maximum(maxima, errors)
            back, stats = native(y, -20, lap=lap, eta=eta)
            reverse = np.linalg.norm(back-x)
            print(f"lap={lap} phase={eta} max(state,norm,energy,observable)={maxima}"
                  f" reversal={reverse:.3g}")
            self.assertTrue(np.all(maxima <= [1e-8, 1e-9, 1e-8, 1e-7]))
            self.assertLessEqual(reverse, 1e-7)
            self.assertGreater(stats[1], 0)

    def test_refinement(self):
        coarse, stats = native(self.x, 1, dim=16)
        fine, refined = native(self.x, 1, dim=32)
        half, _ = native(self.x, .37, dim=32)
        split, _ = native(half, .63, dim=32)
        self.assertGreater(stats[0], refined[0])
        self.assertLess(np.linalg.norm(coarse-fine), 1e-9)
        self.assertLess(np.linalg.norm(fine-split), 1e-9)

    def test_matrix_free(self):
        direct, _ = native(self.x, .25)
        regenerated, _ = native(self.x, .25, free=True)
        self.assertLess(np.linalg.norm(direct-regenerated), 1e-12)

    def test_identity_and_invariant_subspace(self):
        y, stats = native(2*self.x, 0)
        np.testing.assert_array_equal(y, 2*self.x)
        self.assertEqual(stats[2], 0)
        # K4 has four triangles, three squares, zero degree penalty and no moves.
        y, stats = native(np.array([2j]), -3, n=4, m=6)
        self.assertEqual(stats[2], 1)
        np.testing.assert_allclose(y, [2j*np.exp(3j*1.25)], atol=1e-12, rtol=0)

    def test_fail_closed(self):
        for x, options, reason in [
                (self.x, dict(dim=2, cap=1), "subdivision limit"),
                (self.x, dict(tol=0), "invalid evolution"),
                (self.x*0, {}, "zero state")]:
            with self.assertRaises(subprocess.CalledProcessError) as caught:
                native(x, 1, **options)
            self.assertIn(reason, caught.exception.stderr)
            self.assertEqual(caught.exception.stdout, "")
