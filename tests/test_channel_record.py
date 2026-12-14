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

    def test_stored_kernels(self):
        r = json.loads((OUT/"summary.json").read_text())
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
        r = json.loads((OUT/"summary.json").read_text())
        if r["status"]!="PASS":
            self.assertFalse(r.get("contrasts"))
            return
        for key,item in r["contrasts"].items():
            delta = np.subtract(r["means"][key],r["means"]["C3"])
            np.testing.assert_array_equal(item["delta"],delta)
            rms = math.sqrt(math.fsum(s["size"]*d*d for s,d in zip(STARTS,delta,strict=True))/5005)
            self.assertAlmostEqual(rms,item["rms"],delta=1e-13)
        for activity in r["activity"].values():
            for key,item in activity["matched"].items():
                ref = activity["crossings"]["C3"]
                arm = activity["crossings"][key]
                indices = [i for i in range(21) if ref[i] and arm[i]]
                self.assertEqual(indices,item["indices"])
                self.assertAlmostEqual(item["coverage"],sum(W[indices]))
