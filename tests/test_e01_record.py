"""Read-only checks of the sealed record, without regenerating validation graphs."""
from collections import Counter
import json
import unittest

from e01.run import FILES, HERE, OUT, ROOT, cases, digest, score


class ValidationRecord(unittest.TestCase):
    def test_provenance(self):
        self.assertEqual(json.loads((HERE/"freeze.json").read_text()),
                         {f:digest(ROOT/f) for f in FILES})
        checksums = json.loads((OUT/"sha256.json").read_text())
        self.assertEqual(set(checksums), {"environment.json","graphs.jsonl","report.md"})
        for file, value in checksums.items():
            self.assertEqual(digest(OUT/file), value)

    def test_record(self):
        rows = [json.loads(line) for line in (OUT/"graphs.jsonl").read_text().splitlines()]
        self.assertEqual(len(rows), 1146)
        self.assertEqual(len({r["seed"] for r in rows}), len(rows))
        self.assertEqual(score(rows), (OUT/"report.md").read_text())
        with self.assertRaises(ValueError):
            score(rows[:-1])
        counts = Counter()
        for r, (family, _, seed, target) in zip(rows,cases(),strict=True):
            self.assertEqual(r["seed"],seed)
            self.assertEqual(sum(r["components"]),r["n"])
            self.assertAlmostEqual(r["fraction"],max(r["components"])/r["n"])
            self.assertAlmostEqual(r["degree_mean"]*r["n"],2*r["edges"])
            if family in ("regular","swaps","ws","er"):
                self.assertEqual(r["edges"],2*r["n"])
            if family in ("regular","swaps"):
                self.assertEqual(r["degree_variance"],0)
            if r["status"]=="GEOMETRY_CANDIDATE":
                self.assertGreater(r["fraction"],.9)
                self.assertLessEqual(r["ball_cv"],.15)
                self.assertLessEqual(r["zero_share"],1/3)
                self.assertGreaterEqual(len(r["radii"]),3)
                self.assertEqual(len(r["heat_slopes"]),9)
                for metric in ("volume","late_volume","spectral"):
                    self.assertLessEqual(abs(r[metric]-r["dimension"]),.5)
            else:
                self.assertIsNone(r["dimension"])
            counts[str(target)] += 1
        self.assertEqual(counts, {"1":6,"2":4,"3":1,"negative":970,"diagnostic":160,"abstain":5})
