import gzip
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest

from e02.census import BIN,basis
from e04.operators import payload
from e07.batch import cell,inspect_cell,stage,supervise
from e07.rehearsal import validate


def job(key,code="print(1)",check=lambda data:None):
    return key,[sys.executable,"-c",code],b"",check


class Batch(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_fail_stop(self):
        jobs = [job("a"),job("b","print(2); raise SystemExit(3)"),job("c")]
        with self.assertRaises(RuntimeError):
            stage(self.root,jobs,time.monotonic()+10,1)
        self.assertEqual([inspect_cell(self.root,k)["status"] for k in "abc"],
                         ["COMPLETE","WORKER_FAIL","UNSTARTED"])
        self.assertEqual(gzip.decompress((self.root/"b/raw.gz").read_bytes()),b"2\n")
        with self.assertRaises(FileExistsError):
            stage(self.root,jobs,time.monotonic()+10,1)
        (self.root/"a/raw.gz").write_bytes(b"corrupted")
        with self.assertRaises(ValueError):
            inspect_cell(self.root,"a")

    def test_timeout_and_interruption(self):
        with self.assertRaises(TimeoutError):
            stage(self.root,[job("a","import time; time.sleep(5)"),job("b")],time.monotonic()+.15,1)
        self.assertEqual(inspect_cell(self.root,"a")["status"],"RESOURCE_LIMIT")
        self.assertEqual(inspect_cell(self.root,"b")["status"],"UNSTARTED")
        (self.root/"c").mkdir()
        (self.root/"c/result.pending").write_text("{")
        self.assertEqual(inspect_cell(self.root,"c")["status"],"INTERRUPTED")
        cmd = [sys.executable,"-c","import time; time.sleep(5)"]
        self.assertEqual(supervise(cmd,self.root/"log",time.monotonic()+.15),"RESOURCE_LIMIT")

    def test_invalid_output(self):
        with self.assertRaises(RuntimeError):
            stage(self.root,[job("bad",check=lambda data:validate(data,0))],time.monotonic()+5,1)
        self.assertEqual(inspect_cell(self.root,"bad")["status"],"INVALID")

    def test_native_index(self):
        starts,mapping = basis(4)
        def launch(i):
            return subprocess.run([BIN,"--cell"],input=payload("quarter",4,starts,f"{i}\n"+mapping),
                                  capture_output=True,text=True)
        all_cells = subprocess.check_output([BIN,"--phase"],input=payload("quarter",4,starts,mapping),text=True)
        self.assertEqual("".join(launch(i).stdout for i in range(len(starts))),all_cells)
        for i in (-1,len(starts)):
            self.assertNotEqual(launch(i).returncode,0)

    def test_reject_mislabeled_or_nonfinite(self):
        from e04.analysis import raw
        with gzip.open(raw("zero"),"rb") as f:
            lines = [next(f) for _ in range(322)]
        data = b"".join(lines)
        validate(data,0)
        with self.assertRaises(ValueError):
            validate(data,1)
        for bad in (data+lines[-1],b"".join(lines[:-1]),b"".join(lines[:-1])+b"5005 40 0 nan 0\n"):
            with self.assertRaises(ValueError):
                validate(bad,0)

    def test_failed_wave_and_expired_deadline(self):
        with self.assertRaises(RuntimeError):
            stage(self.root,[job("a","raise SystemExit(5)"),job("b"),job("c")],
                  time.monotonic()+10,2)
        self.assertEqual(inspect_cell(self.root,"b")["status"],"COMPLETE")
        self.assertEqual(inspect_cell(self.root,"c")["status"],"UNSTARTED")
        with self.assertRaises(TimeoutError):
            stage(self.root,[job("d")],time.monotonic()-1,1)
        self.assertFalse((self.root/"d").exists())


class RehearsalRecord(unittest.TestCase):
    def test_checkpoints(self):
        import json
        from e07.rehearsal import OUT,HERE,KEYS,hashes,checkpoint_inventory,inputs
        from e07.rehearsal_report import render
        record = json.loads((OUT/"summary.json").read_text())
        self.assertEqual(json.loads((OUT/"sha256.json").read_text()),hashes())
        self.assertEqual(record["inputs"],inputs())
        self.assertEqual(record["cells"],checkpoint_inventory())
        self.assertEqual(set(record["cells"]),set(KEYS))
        self.assertEqual(len(KEYS),63)
        self.assertEqual(render(),(HERE/"rehearsal-results.md").read_text())
        if record["status"]=="PASS":
            for key in KEYS:
                self.assertEqual(record["cells"][key]["status"],"COMPLETE")
                validate(gzip.decompress((OUT/key/"raw.gz").read_bytes()),int(key.split("-")[1]))
