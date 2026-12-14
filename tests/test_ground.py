import unittest
import numpy as np
from scipy.linalg import eigh
from scipy.sparse import csr_matrix, diags
from e02.census import basis
from e04.operators import matrix
from e06.spectrum import action, compare, solve


class Ground(unittest.TestCase):
    def test_full_labeled(self):
        starts,mapping = basis(4)
        masks = np.array([int(line.split()[0]) for line in mapping.splitlines()[:-len(starts)]])
        for arm in ("quarter","zero"):
            h = matrix(arm,4)
            d,v = eigh(h.toarray())
            rank = int(sum(d-d[0]<=1e-9))
            for p,order in [([1,2,3,0],4),([1,2,0,3],3)]:
                r,x = solve(h,action(masks,p),order,"evr")
                self.assertEqual(rank,r["rank"])
                self.assertAlmostEqual(d[0],r["energy"],places=11)
                np.testing.assert_allclose(x@x.conj().T,v[:,:rank]@v[:,:rank].conj().T,atol=1e-11)

    def test_degenerate_and_gap(self):
        h = diags([0.,0.,1.,1.],format="csr")
        a,x = solve(h,[1,0,3,2],2,"evr")
        b,y = solve(h,[0,1,2,3],1,"evx")
        compare(a,x,b,y)
        self.assertEqual(a["rank"],2)
        np.testing.assert_allclose((abs(x)**2).mean(axis=1),[.5,.5,0,0],atol=1e-12)
        with self.assertRaises(ArithmeticError):
            solve(diags([0.,1e-7],format="csr"),[0,1],1,"evr")
        with self.assertRaises(ArithmeticError):
            solve(h,[2,3,0,1],2,"evr")
        with self.assertRaises(ArithmeticError):
            solve(csr_matrix((14,14)),np.arange(14),1,"evr")

    def test_decision(self):
        from e06.analysis import ARMS,decide,lanczos
        h = matrix("quarter",4)
        self.assertAlmostEqual(lanczos(h)["energy"],eigh(h.toarray())[0][0],places=10)
        r = {k:dict(mean=.8,dynamics=dict(mean=.8)) for k in ARMS}
        for delta,status in [(0,"below"),(-.001,"unresolved"),(.002,"above")]:
            r["quarter"]["mean"] = .8+delta
            self.assertEqual(decide(r)["decision"],status)
            self.assertAlmostEqual(decide(r)["delta"],delta)
        del r["null_flux"]
        with self.assertRaises(ArithmeticError):
            decide(r)
