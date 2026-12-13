"""E00 comparisons against the independently enumerated dense Hamiltonian."""
from itertools import combinations
import os
import subprocess
import unittest

import numpy as np
from scipy.linalg import eigh

from oracle.reference import hamiltonian, sector


def native(model, count, capacity, restarts=24, seed=417):
    n, m, w, p, lap, eta = model
    args = (n, m, count, capacity, restarts, seed, *w, *p, int(lap), eta)
    result = subprocess.run(os.environ.get("QRD_SPECTRUM", "build/qrd-spectrum"),
                            input=" ".join(map(str, args))+"\n", text=True,
                            capture_output=True, check=True, timeout=30)
    header, weights, *rows = result.stdout.splitlines()
    values = np.loadtxt(rows, ndmin=2)
    vectors = (values[:,2::2]+1j*values[:,3::2]).T
    return (np.fromstring(header, sep=" "), np.fromstring(weights, sep=" "),
            values[:,0], values[:,1], vectors)


def dense(model):
    n, m = model[:2]
    edges = list(combinations(range(n), 2))
    graphs = sector(n, m)
    order = sorted(range(len(graphs)), key=lambda i: sum(1 << edges.index(e) for e in graphs[i]))
    return hamiltonian(*model)[np.ix_(order,order)]


SWITCH = (4,3,(0,1,0),(0,0,0),True,0)
FLUX = (5,5,(1,.5,.25),(.5,-.25,.75),True,np.pi/4)


class SpectrumTests(unittest.TestCase):
    def verify(self, model, count, capacity, seed=417):
        info, weights, energies, reported, v = native(model, count, capacity, seed=seed)
        h = dense(model)
        d, ref = eigh(h)
        self.assertEqual(v.shape, (len(d), count))
        np.testing.assert_allclose(energies, d[:count], atol=1e-9, rtol=0)
        np.testing.assert_allclose(v.conj().T @ v, np.eye(count), atol=1e-11, rtol=0)
        residual = np.linalg.norm(h @ v-v*energies, axis=0)
        np.testing.assert_allclose(residual, reported, atol=1e-12, rtol=0)
        relative = max(residual / np.maximum(1, abs(energies)))
        self.assertLessEqual(relative, 1e-8)
        mult = np.count_nonzero(d-d[0] <= 1e-8)
        self.assertEqual(info[2], mult)
        if mult < len(d):
            self.assertAlmostEqual(info[3], d[mult]-d[0], delta=1e-9)
        else:
            self.assertTrue(np.isnan(info[3]))
        # Compare subspaces, since a different basis within a cluster is legitimate.
        projector = v[:,:mult] @ v[:,:mult].conj().T
        expected = ref[:,:mult] @ ref[:,:mult].conj().T
        error = np.linalg.norm(projector-expected)
        self.assertLess(error, 1e-8)
        np.testing.assert_allclose(weights, expected.diagonal().real/mult, atol=1e-10, rtol=0)
        self.assertAlmostEqual(sum(weights), 1., delta=1e-12)
        print(f"N={model[0]} seed={seed} restarts={info[0]:g} rank={mult} "
              f"max_scaled_residual={relative:.3g} projector_F={error:.3g}")
        return info, weights

    def test_restarted_low_levels(self):
        for model in (FLUX, (*FLUX[:4],False,0), (5,5,(1,.5,0),(0,0,0),True,0)):
            info, _ = self.verify(model, 5, 40)
            self.assertGreater(info[0], 0)
            self.assertEqual(info[2], 1)

    def test_switch_degeneracy(self):
        info, weights = self.verify(SWITCH, 15, 20)
        self.assertEqual(info[2], 14)
        self.assertAlmostEqual(info[3], 2.)
        tight, other = self.verify(SWITCH, 15, 16, seed=91)
        self.assertGreater(tight[0], 0)
        np.testing.assert_allclose(weights, other, atol=1e-12, rtol=0)

    def test_flat_and_singleton(self):
        for m, size in [(0,1), (3,20)]:
            self.verify((4,m,(0,0,0),(0,0,0),True,0), size, size)

    def test_fail_closed(self):
        for args, reason in [((FLUX,5,10,0), "restart limit"),
                             ((SWITCH,3,20), "unbracketed ground"),
                             ((FLUX,5,4), "invalid eigensolver budget")]:
            with self.assertRaises(subprocess.CalledProcessError) as caught:
                native(*args)
            self.assertIn(reason, caught.exception.stderr)
            self.assertEqual(caught.exception.stdout, "")
