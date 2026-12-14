import subprocess
import unittest

from e07.wave import BIN, forecast, read


class SyntheticWave(unittest.TestCase):
    def test_limits(self):
        for seconds,cap,status in ((170,6,"WITHIN_ESTIMATE"),(175,6,"RESOURCE_LIMIT"),
                                   (170,5,"RESOURCE_LIMIT")):
            self.assertEqual(forecast(seconds,[1]*6,cap)["status"],status)
        with self.assertRaises(ValueError):
            forecast(1,[1]*5,10)

    def test_native(self):
        for request in (b"7 0 1",b"116280 2 1",b"5005 1 2"):
            self.assertNotEqual(subprocess.run([BIN],input=request).returncode,0)
        data = subprocess.check_output([BIN],input=b"5005 1 1",timeout=60)
        result = read(data,5005,1,1)
        self.assertGreaterEqual(result["steps"],40)
        for args in ((data,5005,0,1),(data,5005,1,0),(data[:-100],5005,1,1)):
            with self.assertRaises(ValueError):
                read(*args)


class SharedTrajectory(unittest.TestCase):
    def test_original_development_checkpoint(self):
        import gzip
        import numpy as np
        from e02.census import BIN as census, basis
        from e04.operators import payload
        from e07.rehearsal import OUT as prior
        starts,mapping = basis(6)
        actual = subprocess.check_output([census,"--cell"],
            input=payload("quarter",6,starts,"19\n"+mapping).encode(),timeout=60)
        original = gzip.decompress((prior/"quarter-19/raw.gz").read_bytes())
        for a,b in zip(actual.splitlines(),original.splitlines(),strict=True):
            np.testing.assert_allclose(np.array(a.split(),float),np.array(b.split(),float),
                                       atol=1e-10,rtol=0)


class WaveArchive(unittest.TestCase):
    def test_record(self):
        import json
        from e07.wave import HERE,OUT,verify
        from e07.wave_report import render
        verify()
        r = json.loads((OUT/"summary.json").read_text())
        self.assertEqual(render(),(HERE/"wave-results.md").read_text())
        self.assertEqual(len(r["cells"]),4)
        if r.get("execution")=="PASS":
            audit = json.loads((OUT/"audit.json").read_text())
            self.assertEqual(set(r["cells"].values()),{"COMPLETE"})
            self.assertAlmostEqual(r["projected_seconds"],r["seconds"]*130/4*1.25
                                   + r["seconds"]*.5*1.25,places=8)
            self.assertGreaterEqual(r["seconds"],max(c["elapsed"] for c in audit["rows"].values()))
            self.assertEqual(r["status"],"RESOURCE_LIMIT" if r["seconds"]>7200/41.25 or
                             r["peak_sum_bytes"]>r["cap"] else "WITHIN_ESTIMATE")
