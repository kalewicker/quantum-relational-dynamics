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


class GroundArchive(unittest.TestCase):
    def test_record(self):
        import json
        import math
        from e06.run import ARMS,HERE,OUT,hashes,sources
        from e06.report import render
        from e03.analysis import STARTS
        self.assertEqual(hashes(),json.loads((OUT/"sha256.json").read_text()))
        s = json.loads((OUT/"summary.json").read_text())
        self.assertEqual(s["inputs"],sources())
        self.assertEqual(s["arms"],dict.fromkeys(ARMS,"COMPLETE"))
        self.assertEqual(s["status"],"PASS")
        self.assertEqual(render(),(HERE/"results.md").read_text())
        means = {}
        for k in ARMS:
            a = json.loads((OUT/(k+".json")).read_text())
            pairs = list(zip(STARTS,a["mass"],strict=True))
            self.assertAlmostEqual(math.fsum(a["mass"]),1,places=10)
            self.assertGreaterEqual(min(a["mass"]),0)
            means[k] = math.fsum(m*g["largest"] for g,m in pairs)/6
            self.assertAlmostEqual(means[k],a["mean"],places=12)
            self.assertAlmostEqual(sum(m for g,m in pairs if g["largest"]==6),a["connected"],places=12)
            self.assertAlmostEqual(a["dynamics"]["mean"],136/143,places=12)
            for key in ("primary","alternate"):
                p = a[key]
                self.assertEqual(sum(b["size"] for b in p["blocks"]),5005)
                d = sorted(e for b in p["blocks"] for e in b["energies"])
                self.assertEqual(p["rank"],sum(x-d[0]<=1e-9 for x in d))
                self.assertAlmostEqual(p["gap"],d[p["rank"]]-d[0],places=11)
                self.assertAlmostEqual(d[0],a["lanczos"]["energy"],delta=1e-9)
        self.assertAlmostEqual(means["null"],136/143,places=10)
        self.assertAlmostEqual(s["contrast"]["delta"],means["quarter"]-means["zero"],places=12)
        self.assertAlmostEqual(s["contrast"]["null_flux_delta"],means["null_flux"]-means["null"],places=12)
