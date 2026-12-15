import io
import subprocess
import unittest

import numpy as np

from e02.census import BIN,basis
from e04.operators import matrix,payload
from e07.reduced import dimensions


class Stabilizer(unittest.TestCase):
    def test_projection(self):
        for n in (4,5):
            starts,mapping = basis(n)
            masks = [int(row.split()[0]) for row in mapping.splitlines()[:-len(starts)]]
            for arm in ("zero","gauge","quarter"):
                h = matrix(arm,n)
                for i,start in enumerate(starts):
                    request = payload(arm,n,starts,f"{i}\n"+mapping)
                    out = subprocess.check_output([BIN,"--inspect-reduced"],input=request,text=True)
                    ids,entries = out.split("\n",1)
                    labels = np.fromstring(ids,dtype=int,sep=" ")
                    sizes = np.bincount(labels)
                    self.assertEqual(sizes[labels[masks.index(start["mask"])]],1)
                    p = np.eye(len(sizes))[labels]/np.sqrt(sizes)
                    a,b,re,im = np.loadtxt(io.StringIO(entries)).T
                    reduced = np.zeros((len(sizes),len(sizes)),complex)
                    reduced[a.astype(int),b.astype(int)] = re+1j*im
                    np.testing.assert_allclose(p.T@(h@p),reduced,atol=1e-12,rtol=0)
                    np.testing.assert_allclose(h@p,p@reduced,atol=1e-12,rtol=0)

    def test_counts(self):
        d = dimensions()
        self.assertEqual(sum(n for _,n in d),36759)
        self.assertEqual(d[19],(72,109))
        self.assertEqual(d[11],(1,5005))

    def test_bad_start_and_guard(self):
        for header in ("4 1 0.5 1 2\n0 0 0 0 0\n2\n","7 1 0.5 1 1\n0 0 0 0 0\n0\n"):
            self.assertNotEqual(subprocess.run([BIN,"--reduced"],input=header,
                                               text=True,capture_output=True).returncode,0)


class EquivalenceRecord(unittest.TestCase):
    def test_archive(self):
        import json
        from e07.reduced import HERE,OUT,KEYS,audit,hashes,inputs,inventory,NAMES
        from e07.reduction_report import render
        record = json.loads((OUT/"summary.json").read_text())
        self.assertEqual(record["status"],"PASS")
        self.assertEqual(record["inputs"],inputs())
        self.assertEqual(record["cells"],inventory())
        self.assertEqual(hashes(),json.loads((OUT/"sha256.json").read_text()))
        result = audit(NAMES)
        self.assertEqual(result,json.loads((OUT/"measurements.json").read_text()))
        self.assertEqual(set(result["checks"]),set(KEYS))
        self.assertEqual(render(),(HERE/"reduction-results.md").read_text())

    def test_reject_corrupt_dimension(self):
        import gzip
        from e07.reduced import OUT,decode
        lines = gzip.decompress((OUT/"zero-19/raw.gz").read_bytes()).splitlines(keepends=True)
        for replacement in (b"72 5005 0 0\n",b"1 109 0 0\n",b"72 109 nan 0\n"):
            with self.assertRaises(ValueError):
                decode(b"".join(lines[:-1])+replacement,19)
        lines[-2] = b"5005 40 0 0.95 0\n"
        with self.assertRaises(ValueError):
            decode(b"".join(lines),19)
