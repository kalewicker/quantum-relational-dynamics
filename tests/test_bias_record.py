"""Read-only integrity and independent arithmetic checks of the registered census."""
import json
from math import fsum, sqrt
import unittest

import numpy as np

from e03.analysis import M, STARTS
from e03.run import OUT, PHASES, verify
from e03.report import render


class BiasRecord(unittest.TestCase):
    def test_archive(self):
        verify()
        result = json.loads((OUT/"summary.json").read_text())
        self.assertEqual(set(result["log"]),set(PHASES[0]+PHASES[1]))
        for name,entry in result["log"].items():
            self.assertEqual(entry,json.loads((OUT/f"{name}.json").read_text()))
            self.assertEqual((entry['status'],entry['completed'],entry['remaining']),("COMPLETE",21,0))
        for i in (1,2):
            phase = json.loads((OUT/f"phase{i}.json").read_text())
            names = set(PHASES[i-1])
            if i==1:
                names.update(key for key,item in M['arms'].items() if item['archive'])
            self.assertEqual(phase['errors'],{})
            for section in ('audit','arms'):
                self.assertEqual(phase[section],{key: result[section][key] for key in names})

    def test_contrast_arithmetic(self):
        result = json.loads((OUT/"summary.json").read_text())
        self.assertEqual(len(result["contrasts"]),43)
        for item in result["contrasts"].values():
            pairs = list(zip(STARTS,item["delta"],strict=True))
            self.assertLess(abs(fsum(r["size"]*v for r,v in pairs)/5005),4e-9)
            squared = fsum(r["size"]*v*v for r,v in pairs)/5005
            self.assertAlmostEqual(sqrt(squared), item["rms"], delta=1e-14)
            self.assertAlmostEqual(squared, fsum(item["contributions"]), delta=1e-14)
        arms = result["arms"]
        expected = [b-a for a,b in zip(arms["L-base"]["mean_lcc"],arms["L-degree"]["mean_lcc"],strict=True)]
        np.testing.assert_array_equal(expected, result["contrasts"]["L-degree"]["delta"])
        self.assertEqual(render(result),(OUT.parent/"results.md").read_text())
