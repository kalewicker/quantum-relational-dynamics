import json
import unittest
from e04.operators import matrix
from e05.corrected import DEST
from e07.scale import workload,budget
from e07.preflight import HERE


class Scale(unittest.TestCase):
    def test_counts(self):
        s = workload(6)
        self.assertEqual(s["starts"],21)
        self.assertEqual(s["entries"],matrix("quarter",6).nnz)
        self.assertEqual(s["stabilizer_total"],json.loads((DEST/"summary.json").read_text())["pair_dimension"])
        target = workload(7)
        m = json.loads((HERE/"confirmation.json").read_text())
        for key in ("dimension","starts","cells"):
            self.assertEqual(target[key],m[key])

    def test_decision(self):
        s,t = workload(6),workload(7)
        self.assertEqual(budget(s,t,[1],[1],1)["status"],"RESOURCE_LIMIT")
        a = budget(s,t,[1],[1],4096*2**20)
        self.assertEqual((a["workers"],a["waves"],a["status"]),(4,33,"WITHIN_ESTIMATE"))
        self.assertEqual(budget(s,t,[1],[4000],4096*2**20)["status"],"RESOURCE_LIMIT")


class ReplicationArithmetic(unittest.TestCase):
    def test_six_vertex_replay(self):
        from e03.analysis import STARTS
        from e04.operators import OUT
        from e07.contrast import paired_response
        r = json.loads((OUT/"summary.json").read_text())
        sizes = {s["mask"]:s["size"] for s in STARTS}
        means = [dict(zip(sizes,r["arms"][key]["mean_lcc"],strict=True))
                 for key in ("zero","quarter")]
        actual = paired_response(sizes,*means,starts=21,dimension=5005)
        expected = r["contrasts"]["quarter"]
        self.assertEqual(actual["decision"],expected["decision"])
        for key in ("rms","signed"):
            self.assertAlmostEqual(actual[key],expected[key],delta=1e-15)

    def test_boundary_and_invalid_records(self):
        from e07.contrast import paired_response
        def response(other):
            return paired_response({1:1,2:1},{1:.5,2:.5},other,starts=2,dimension=2)
        for shift,label in [(0,"below"),(.001,"unresolved"),(.002,"above")]:
            record = response({2:.5-shift,1:.5+shift})
            self.assertEqual(record["decision"],label)
            self.assertAlmostEqual(record["rms"],shift)
        for other in ({1:.5},{1:.5,3:.5},{1:.51,2:.51},{1:float("nan"),2:.5}):
            with self.assertRaises(ValueError):
                response(other)

    def test_archived_estimate(self):
        from e07.preflight import OUT,estimate,sources,digest
        record = json.loads((OUT/"record.json").read_text())
        self.assertEqual(digest(OUT/"record.json"),json.loads((OUT/"sha256.json").read_text())["record.json"])
        self.assertEqual(record["sources"],sources())
        self.assertEqual(record["analysis"],estimate(record["cap"],record["samples"]))
        a = record["analysis"]
        self.assertFalse(a["holdout_started"])
        self.assertEqual(a["forecast"]["waves"],33)
        expected = max(a["archived_seconds"])/21 * (7113480/189145) * 33 * 1.25
        self.assertAlmostEqual(a["forecast"]["projected_seconds"],expected,places=8)
        self.assertLess(expected,7200)
        self.assertGreater(expected*1.02,7200)
