import unittest
import numpy as np

from e03.analysis import M, STARTS, contrasts
from e03.design import design, signature, diagonal_features


class BiasDesign(unittest.TestCase):
    def test_equivalence(self):
        self.assertEqual(M,design())
        self.assertEqual(len(M["arms"]),34)
        self.assertEqual(len(M["aliases"]),2)
        f = list(diagonal_features(STARTS))
        cancel = {"kinetic":"L","coefficients":[0,1,0,0]}
        self.assertEqual(signature(cancel,f),signature(M["arms"]["A-j0"],f))
        cancel["coefficients"][0]=.5
        self.assertNotEqual(signature(cancel,f),signature(M["arms"]["A-base"],f))

    def test_interactions(self):
        fake={}
        for name,spec in M['arms'].items():
            j,d,t,s = spec['coefficients']
            fake[name] = dict(mean_lcc=np.full(21,j+d+t+s+2*t*s))
        c = contrasts(fake)
        self.assertEqual(len(c),43)
        self.assertAlmostEqual(c["L-interactionmp"]["rms"],.5)
        self.assertEqual(c["L-interactionmp"]["delta"],[-.5]*21)
        self.assertEqual(c["L-A-degree"]["decision"],"below")
