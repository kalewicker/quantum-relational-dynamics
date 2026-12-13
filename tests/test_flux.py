import subprocess
import unittest
from itertools import combinations

import numpy as np

from e02.census import BIN, basis, parse
from e04.operators import inspect, payload
from e04.analysis import dense_reference, directional, W
from oracle.reference import sector, features, components, hamiltonian


class Flux(unittest.TestCase):
    def test_complex_orientation_and_integral(self):
        n = 5
        starts, mapping = basis(n)
        graphs = sector(n,n)
        edges = list(combinations(range(n),2))
        masks = [sum(1<<edges.index(e) for e in g) for g in graphs]
        labels = [int(line.split()[1]) for line in mapping.splitlines()[:len(graphs)]]
        dest = np.eye(len(starts))[np.array(labels)[np.argsort(np.argsort(masks))]]
        lcc = np.array([max(map(len,components(n,g)))/n for g in graphs])
        h = hamiltonian(n,n,(1,.5,0),(.5,0,-.5)).real
        d,tri,_ = map(np.array,zip(*(features(n,g) for g in graphs)))
        wedges = (d*(d-1)//2).sum(axis=1)
        for name in ("gauge","quarter"):
            lines = subprocess.check_output([BIN,"--phase"],text=True,
                    input=payload(name,n,starts,mapping)).splitlines()
            data,checks = parse(iter(lines),len(starts))
            for i,r in enumerate(starts):
                root = masks.index(r["mask"])
                mass,avg = dense_reference(name,h,tri,wedges,root,dest,lcc)
                np.testing.assert_allclose(data[i,:,3:],mass,atol=1e-10,rtol=0)
                self.assertLess(abs(checks[i,3]-avg),1e-10)
                self.assertLess(checks[i,4],1e-7)

    def test_loop_controls(self):
        result=inspect(5)
        self.assertIsNone(result["gauge"]["witness"])
        self.assertGreater(result["quarter"]["max_loop_chord"],1)

    def test_stratum_flow(self):
        uniform = np.broadcast_to(W,(21,321,21))
        grids,error = directional(uniform)
        self.assertLess(error,1e-14)
        np.testing.assert_allclose(grids,[[3660/5005,1345/5005]]*3)
        changed = uniform.copy()
        changed[0,10,1]+=.01
        self.assertGreater(directional(changed)[1],1e-9)
