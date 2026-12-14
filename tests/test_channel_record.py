"""Check E05 provenance and arithmetic without re-running the expensive solver."""
import json
import math
import unittest

import numpy as np
from scipy.linalg import expm

from e02.run import digest
from e03.analysis import STARTS,W
from e05.reanalysis import HERE, DEST as OUT, OUT as RAW, SOURCE, inventory
from e05.metrics import LCC
from e05.corrected import DEST, PARENT
from e05.diagnosis import population_check
from e05.report import render


class ChannelArchive(unittest.TestCase):
    def test_inventory(self):
        hashes = json.loads((OUT/"sha256.json").read_text())
        self.assertEqual(set(hashes),{p.name for p in OUT.iterdir()}-{"sha256.json"})
        for name,value in hashes.items():
            self.assertEqual(digest(OUT/name),value)
        summary = json.loads((OUT/"summary.json").read_text())
        self.assertEqual(digest(RAW/"sha256.json"),SOURCE)
        self.assertEqual(inventory(RAW),json.loads((RAW/"sha256.json").read_text()))
        original = json.loads((RAW/"summary.json").read_text())
        self.assertEqual(original["status"],"INCOMPLETE")
        for name,log in original["log"].items():
            self.assertEqual(log,json.loads((RAW/f"{name}.json").read_text()))
            self.assertEqual((log["completed"],log["remaining"]),(21,0))
        self.assertEqual(render(summary),(HERE/"results.md").read_text())
        if not (OUT/"measurements.json").exists():
            self.assertIn(summary["status"],("BLOCKED","RESOURCE_LIMIT"))
            return
        for key,value in json.loads((OUT/"measurements.json").read_text()).items():
            self.assertEqual(value,summary[key])

    def test_population_failure_diagnosis(self):
        from e05.diagnosis import population_check
        r = json.loads((OUT/"summary.json").read_text())
        self.assertEqual(r["status"],"NUMERICAL_FAIL")
        self.assertEqual(r["contrasts"],{})
        self.assertEqual(r["errors"],[[k,"weighted",r["arms"][k]["weighted"]]
                                     for k in ("g0.1","g1","g10")])
        for key,_,flagged in r["errors"]:
            observed,error,ok = population_check(r["means"][key])
            self.assertGreater(flagged,1e-8)
            self.assertAlmostEqual(flagged,observed,delta=1e-15)
            self.assertLess(error,2e-14)
            self.assertTrue(ok)

    def test_population_residual(self):
        from e05.diagnosis import population_check
        for shift,expected in [(0,True),(5e-9,True),(-2e-8,False),(2e-8,False)]:
            self.assertEqual(population_check(LCC+shift)[2],expected)
        for invalid in (LCC[:-1],LCC*np.nan):
            with self.assertRaises(ValueError):
                population_check(invalid)


class CorrectedArchive(unittest.TestCase):
    def test_lineage(self):
        self.assertEqual(inventory(DEST),json.loads((DEST/"sha256.json").read_text()))
        r = json.loads((DEST/"summary.json").read_text())
        self.assertEqual(r["parent"],digest(OUT/"sha256.json"))
        self.assertEqual(r["parent"],PARENT)
        self.assertEqual(r["source"],SOURCE)
        self.assertEqual(render(r,corrected=True),(HERE/"corrected-results.md").read_text())
        if r["status"]!="PASS":
            self.assertFalse(r.get("contrasts"))
            return
        prior = json.loads((OUT/"summary.json").read_text())
        for key in ("means","activity","classical","pair_dimension"):
            self.assertEqual(r[key],prior[key])
        self.assertEqual(r["errors"],[])
        for k in ("g0.1","g1","g10"):
            observed,residual,ok = population_check(r["means"][k])
            self.assertTrue(ok)
            self.assertAlmostEqual(observed,r["arms"][k]["weighted"],delta=1e-15)
            self.assertAlmostEqual(residual,r["arms"][k]["weighted_residual"],delta=1e-15)

    def test_stored_kernels(self):
        r = json.loads((DEST/"summary.json").read_text())
        if r["status"]!="PASS":
            self.assertFalse(r.get("contrasts"))
            return
        with np.load(OUT/"kernels.npz") as archive:
            for label in ("C1","C2","C3","C4","g0.1","g1","g10"):
                x = archive[label]
                self.assertEqual(x.shape,(21 if label=="C2" else 641,21,21))
                w = archive["pi"] if label=="C2" else W
                np.testing.assert_allclose(x.sum(axis=2),1,atol=1e-8,rtol=0)
                self.assertLess(abs(w@x-w).max(),1e-8)
                if label=="C2":
                    np.testing.assert_allclose(x[10:].mean(axis=0)@LCC,r["means"][label],
                                               atol=1e-12,rtol=0)
                else:
                    curve = x[320::2]@LCC
                    manual = (curve[0]+curve[-1]+2*curve[1:-1].sum(axis=0))/320
                    self.assertLess(abs(manual-r["means"][label]).max(),.001)
            np.testing.assert_allclose(expm(archive["Q"]*20),archive["C1"][-1],rtol=0,atol=1e-10)
            potential = np.array([sum((d-2)**2 for d in s["degrees"])-s["squares"] for s in STARTS])/2
            target = W*np.exp(-potential)
            np.testing.assert_allclose(target/target.sum(),archive["pi"],atol=1e-12,rtol=0)

    def test_decisions(self):
        r = json.loads((DEST/"summary.json").read_text())
        if r["status"]!="PASS":
            self.assertFalse(r.get("contrasts"))
            return
        self.assertEqual(set(r["contrasts"]),{"C1","C2","C4","g0.1","g1","g10"})
        for key,item in r["contrasts"].items():
            delta = np.subtract(r["means"][key],r["means"]["C3"])
            np.testing.assert_array_equal(item["delta"],delta)
            rms = math.sqrt(math.fsum(s["size"]*d*d for s,d in zip(STARTS,delta,strict=True))/5005)
            self.assertAlmostEqual(rms,item["rms"],delta=1e-13)
            expected = "above" if rms>.001001 else "below" if rms<.000999 else "unresolved"
            self.assertEqual(item["decision"],expected if key=="g1" else "descriptive")
        for activity in r["activity"].values():
            for key,item in activity["matched"].items():
                ref = activity["crossings"]["C3"]
                arm = activity["crossings"][key]
                indices = [i for i in range(21) if ref[i] and arm[i]]
                self.assertEqual(indices,item["indices"])
                self.assertAlmostEqual(item["coverage"],sum(W[indices]))
