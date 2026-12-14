"""Exercise the full decision path without reading experimental observations."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from e05 import compute as engine


class IdentityChannel(unittest.TestCase):
    def simulate(self, *, corrected=True, shift=0., adjoint_error=0., refinement=0.):
        identity = np.eye(21)
        x = np.broadcast_to(identity,(20*engine.R+1,21,21))
        system = (0*identity,identity,engine.W,(identity,))
        native = (x,engine.LCC,{})
        summary = engine.summary

        def inject(levels):
            result = summary(levels)
            result["weighted"] += shift
            result["refinement"] += refinement
            return result

        with (TemporaryDirectory() as folder,
              patch.object(engine,"system",return_value=system),
              patch.object(engine,"native",return_value=native),
              patch.object(engine,"dephased",side_effect=lambda k,h,g:k),
              patch.object(engine,"summary",side_effect=inject),
              patch.object(engine.adjoint,"check_times",return_value=engine.LCC+adjoint_error)):
            return engine.compute(True,Path(folder),corrected=corrected)

    def test_reproduce_legacy_and_release_identity(self):
        old = self.simulate(corrected=False)
        self.assertEqual([e[1] for e in old["errors"]],["weighted"]*3)
        self.assertEqual(old["contrasts"],{})
        for shift in (0.,5e-9):
            r = self.simulate(shift=shift)
            self.assertEqual(r["errors"],[])
            self.assertEqual(r["status"],"PASS")
            self.assertEqual(r["contrasts"]["g1"]["decision"],"below")
            self.assertEqual(len(r["contrasts"]),6)
            arm = r["arms"]["g1"]
            self.assertEqual(arm["weighted_residual"],abs(arm["weighted"]-136/143))

    def test_real_errors_still_block_every_contrast(self):
        for field,params in [
                ("weighted_residual",dict(shift=2e-8)),
                ("weighted_residual",dict(shift=-2e-8)),
                ("weighted_residual",dict(shift=np.nan)),
                ("refinement",dict(refinement=1e-6)),
                ("adjoint",dict(adjoint_error=2e-6))]:
            with self.subTest(params=params):
                r = self.simulate(**params)
                self.assertEqual(r["status"],"NUMERICAL_FAIL")
                self.assertEqual({e[1] for e in r["errors"]},{field})
                self.assertEqual(r["contrasts"],{})
