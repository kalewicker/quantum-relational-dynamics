from collections import Counter
from itertools import combinations
import json
import os
from pathlib import Path
import subprocess
import unittest

import jsonschema
import numpy as np
from numpy.testing import assert_allclose
from scipy.linalg import expm

from oracle.fixtures import check
from oracle.reference import (census, components, conditional_response, features,
                              hamiltonian, loop_residual, rules, sector)


class Fixtures(unittest.TestCase):
    def test_native_exhaustive(self):
        lines = subprocess.check_output(os.environ.get("QRD_FIXTURES", "build/qrd-fixtures"),
                                        text=True).splitlines()
        self.assertEqual(len(lines), 1098)
        rows = iter(lines)
        for n in range(2, 6):
            edges = list(combinations(range(n), 2))
            for m in range(len(edges)+1):
                graphs = {sum(1 << edges.index(e) for e in g): g for g in sector(n, m)}
                for rank, mask in enumerate(sorted(graphs)):
                    fields = next(rows).split()
                    self.assertEqual(list(map(int, fields[:4])), [n, m, rank, mask])
                    g = graphs[mask]
                    expected = []
                    d = features(n, g)[0]
                    for target, h in graphs.items():
                        for rule in rules(g, h):
                            expected.append(f"{rule}:{target}")
                            self.assertIn(rule, rules(h, g))
                            if rule == 2:
                                self.assertEqual(d, features(n, h)[0])
                            if rule == 3:
                                self.assertEqual(components(n,g), components(n,h))
                    self.assertCountEqual(fields[4:], expected)
                    self.assertEqual(sum(x.startswith("1:") for x in fields[4:]),
                                     2*m*(n-1)-sum(x*x for x in d))

    def test_census(self):
        starts = list(census(6,6))
        self.assertEqual(Counter(s for _, s in starts),
                         {360:9,60:3,180:3,90:2,15:1,120:1,720:1,10:1})
        counts = Counter()
        for g, s in starts:
            counts[max(map(len, components(6,g)))] += s
        self.assertEqual(counts, {6:3660, 5:1230, 4:105, 3:10})
        self.assertEqual(sum(k*v for k,v in counts.items())*143, 136*6*5005)
        assert_allclose(conditional_response([1,-.5],[1,2]), [0,np.sqrt(.5)], atol=1e-14)

    def test_dense_null(self):
        config = json.loads(Path("oracle/fixture.json").read_text())
        self.assertEqual(check(config)["starts"], 6)
        with self.assertRaises(jsonschema.ValidationError):
            check(dict(config, unknown=True))

    def test_degree_shift(self):
        lap = hamiltonian(4,3,(1,0,0),(.5,0,0))
        adj = hamiltonian(4,3,(1,0,0),(-.5,0,0),lap=False)
        assert_allclose(lap-adj, 9*np.eye(20))
        assert_allclose(abs(expm(-.3j*lap))**2, abs(expm(-.3j*adj))**2, atol=1e-13)
        assert_allclose(hamiltonian(4,3).sum(axis=1), 0, atol=1e-14)

    def test_phase_controls(self):
        real = hamiltonian(4,3)
        h = hamiltonian(4,3,eta=np.pi/4)
        self.assertLess(loop_residual(real,h), 1e-12)
        assert_allclose(np.diag(h@h@h), np.diag(real@real@real), atol=1e-12)
        # R2 conserves b, so phi = eta*b*(a_source - a_target).
        eta = .43
        zero = hamiltonian(5,5,(0,1,0))
        flux = hamiltonian(5,5,(0,1,0),eta=eta)
        phases = [np.exp(-1j*eta*a*sum(x*(x-1)//2 for x in d))
                  for d,a,_ in map(lambda g: features(5,g),sector(5,5))]
        assert_allclose(flux, zero*np.outer(phases,np.conj(phases)), atol=1e-12)
        assert_allclose(flux, flux.conj().T)
        self.assertLess(loop_residual(zero,flux), 1e-12)

    def test_square_only_flux(self):
        square = np.array([[0,1,1,0],[1,0,0,1],[1,0,0,1],[0,1,1,0]])
        other = square.copy()
        other[1,3] = other[3,1] = -1
        self.assertAlmostEqual(loop_residual(square,other), 2.)
        with self.assertRaises(ValueError):
            loop_residual(square, 2*other)

    def test_diamond_and_two_state(self):
        for t in (.1,.4,1):
            u = expm(-1j*t*np.array([[0,1],[1,0]]))
            self.assertAlmostEqual(abs(u[1,0])**2,np.sin(t)**2)
            for sign in (-1,1):
                h = np.array([[0,1,1,0],[1,0,0,1],[1,0,0,sign],[0,1,sign,0]])
                self.assertAlmostEqual(abs(expm(-1j*t*h)[3,0])**2,
                                       np.sin(t)**4 if sign == 1 else 0)

    def test_minimum_volume_window(self):
        # At radius 4 a center reaching 4 sees >=5 vertices, or 9 on a long ring.
        from oracle.geometry import volume_window
        for n in (6,7,8,19,35,36):
            ring = {(i,i+1) for i in range(n-1)} | {(0,n-1)}
            radii = volume_window(n,ring)
            self.assertEqual(radii, [2,3,4] if n == 36 else [])
        self.assertEqual(volume_window(4,{(0,1),(2,3)}), [])
