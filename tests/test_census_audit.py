import unittest

import numpy as np

from e02.audit import matrices, partition
from e02.census import basis


class AuditBasis(unittest.TestCase):
    def test_stabilizer(self):
        starts, _ = basis(6)
        blocks,index,initial,root,dest,lcc = partition(starts)
        self.assertEqual(len(blocks),109)
        self.assertEqual(starts[initial]["size"],10)
        self.assertEqual(blocks[root][1],1)
        self.assertEqual(dest[root,initial],1)
        sizes = np.array([k for _,k in blocks])
        np.testing.assert_array_equal(sizes@dest,[s["size"] for s in starts])
        self.assertAlmostEqual(sizes@lcc/5005,136/143)
        arms = dict(matrices(blocks,index))
        for k in ("A","L"):
            np.testing.assert_allclose(arms["mixed-"+k],arms["R1-"+k]+.5*arms["R2-"+k],
                                       atol=1e-12,rtol=0)
        for family in ("R1","R2","mixed"):
            np.testing.assert_allclose(arms[family+"-L"]@np.sqrt(sizes),0,atol=1e-11,rtol=0)

    def test_sealed_record(self):
        import json
        from e02.run import OUT, analyze, digest
        files = json.loads((OUT/"sha256.json").read_text())
        self.assertEqual({f.name for f in OUT.iterdir()}, set(files)|{"sha256.json"})
        for name,value in files.items():
            self.assertEqual(digest(OUT/name),value)
        recorded = json.loads((OUT/"summary.json").read_text())
        replay = analyze()
        self.assertEqual(replay["status"],"PASS")
        for family in ("R1","R2","mixed"):
            for k in ("A","L"):
                arm = replay["arms"][family+"-"+k]
                self.assertEqual(len(arm["mean_lcc"]),21)
                self.assertAlmostEqual(arm["weighted_mean"],136/143,delta=1e-9)
                if family!="R2":
                    self.assertEqual(set(arm["block"]),{5005})
            np.testing.assert_allclose(replay["contrasts"][family]["delta"],
                                       recorded["contrasts"][family]["delta"],atol=1e-14,rtol=0)
