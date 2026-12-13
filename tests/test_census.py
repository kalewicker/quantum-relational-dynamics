import subprocess
import unittest
from itertools import combinations

import numpy as np
from scipy.linalg import eigh

from e02.census import BIN, basis, parse, request, summarize
from oracle.reference import components, hamiltonian, sector


class Census(unittest.TestCase):
    def test_spectral_integral(self):
        n = 5
        starts, mapping = basis(n)
        graphs = sector(n,n)
        edges = list(combinations(range(n),2))
        masks = [sum(1<<edges.index(e) for e in g) for g in graphs]
        obs = np.array([max(map(len,components(n,g)))/n for g in graphs])
        for w,kin,p in [((1,.5),"L",None),((1,0),"A",None),((0,1),"L",None),
                        ((1,.5),"L",(.5,-.5,.5)),((1,1),"A",(2,.5,-.5))]:
            cmd = [BIN, "--potential"] if p else [BIN]
            prefix = " ".join(map(str,p))+"\n" if p else ""
            lines = subprocess.check_output(cmd, text=True,
                    input=request(n,w,kin,starts,prefix+mapping)).splitlines()
            data,checks = parse(iter(lines),len(starts))
            result = summarize(starts,data,checks,n)
            d,v = eigh(hamiltonian(n,n,(*w,0),potential=p or (0,0,0),lap=kin=="L"))
            diff = d[:,None]-d[None,:]
            kernel = np.cos(15*diff)*np.sinc(5*diff/np.pi)
            exact = np.diag(v@(kernel*(v.T@(obs[:,None]*v)))@v.T)
            expected = [exact[masks.index(r["mask"])] for r in starts]
            np.testing.assert_allclose(result["mean_lcc"],expected,atol=1e-10,rtol=0)
            self.assertLess(result["metrics"]["reverse"],1e-7)
            self.assertLess(result["metrics"]["population"],1e-10)
            with self.assertRaises((ValueError,StopIteration)):
                parse(iter(lines[:-1]),len(starts))
