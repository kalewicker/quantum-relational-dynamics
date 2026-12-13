from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from oracle.checkpoint import load, save
from test_evolution import native


class Checkpoint(unittest.TestCase):
    def test_native_resume_and_integrity(self):
        model = dict(version=1, sector=[5,5], weights=[1,.5,.25], potential=[.5,-.25,.75],
                     laplacian=True, eta=np.pi/4, degree_target=2, phase="motif-v1")
        basis = "lex-edges-combinadic-v1"
        x = np.eye(1,252,dtype=complex)[0]
        y, _ = native(x,.37)
        with TemporaryDirectory() as folder:
            path = Path(folder)/"step.qrd"
            with patch("oracle.checkpoint.os.link", side_effect=InterruptedError):
                with self.assertRaises(InterruptedError):
                    save(path,y,.37,model=model,basis=basis)
            self.assertEqual(list(Path(folder).iterdir()), [])
            save(path,y,.37,model=model,basis=basis)
            with self.assertRaises(FileExistsError):
                save(path,x,0,model=model,basis=basis)
            t,z = load(path,model=model,basis=basis,dimension=len(x))
            np.testing.assert_array_equal(z,y)
            self.assertEqual(t,.37)
            resumed, _ = native(z,1-t)
            direct, _ = native(x,1)
            self.assertLess(np.linalg.norm(resumed-direct), 1e-9)
            for config, order, size in [(dict(model,eta=0),basis,252),
                                        (model,"lex",252),(model,basis,251)]:
                with self.assertRaisesRegex(ValueError,"incompatible"):
                    load(path,model=config,basis=order,dimension=size)
            original = path.read_bytes()
            for bad in [original[:-1], original[:512]+b"xx"+original[514:]]:
                path.write_bytes(bad)
                with self.assertRaisesRegex(ValueError,"checksum"):
                    load(path,model=model,basis=basis,dimension=252)
