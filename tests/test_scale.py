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
