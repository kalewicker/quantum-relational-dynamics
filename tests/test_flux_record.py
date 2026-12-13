"""Validate the archived E04 record without launching trajectories."""
import json
import math
import unittest

import numpy as np

from e03.analysis import STARTS
from e04.report import render
from e04.run import HERE, OUT, NAMES, verify


class FluxRecord(unittest.TestCase):
    def test_sealed_results(self):
        verify()
        record = json.loads((OUT/"summary.json").read_text())
        ops = json.loads((OUT/"operators.json").read_text())
        self.assertEqual(set(record["arms"]),set(NAMES))
        self.assertEqual(set(record["log"]),set(NAMES[1:]))
        for k,log in record["log"].items():
            self.assertEqual(log,json.loads((OUT/f"{k}.json").read_text()))
            self.assertEqual((log["status"],log["completed"],log["remaining"]),("COMPLETE",21,0))
        control = json.loads((OUT/"negative_control.json").read_text())
        self.assertEqual(control["errors"],{})
        for k in ("zero","gauge"):
            self.assertEqual(record["arms"][k],control["arms"][k])
        self.assertEqual(render(record,ops),(HERE/"results.md").read_text())

    def test_conservation_and_weights(self):
        record = json.loads((OUT/"summary.json").read_text())
        for k,arm in record["arms"].items():
            for f,b in arm["directional_grids"]:
                self.assertAlmostEqual(1345*f,3660*b,delta=5.005e-6)
            if k=="zero":
                continue
            item = record["contrasts"][k]
            pairs = list(zip(STARTS,item["delta"],strict=True))
            rms = math.sqrt(math.fsum(r["size"]*x*x for r,x in pairs)/5005)
            self.assertAlmostEqual(item["rms"],rms,delta=1e-14)
            self.assertLess(abs(math.fsum(r["size"]*x for r,x in pairs)/5005),2e-9)
        # A common observable at preparation and measurement gives the same
        # stratum-averaged probabilities under reversal of the flux.
        np.testing.assert_allclose(record["arms"]["quarter"]["directional_grids"],
                                   record["arms"]["reverse"]["directional_grids"],
                                   atol=1e-9,rtol=0)
