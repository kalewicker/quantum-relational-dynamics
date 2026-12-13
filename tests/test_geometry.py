import unittest

import networkx as nx
import numpy as np

from geometry.evaluator import measure
from geometry.references import generate
from oracle.geometry import volume_window


class Geometry(unittest.TestCase):
    def test_public_calibration(self):
        for family,size,target in [('path',80,1),('ring',80,1),('square',[16,16],2),
                                   ('triangular',[22,22],2),('square',[14,14],None)]:
            r = measure(generate(family,size,9))
            self.assertEqual(r['dimension'],target)
            if target is None:
                self.assertEqual(r['reason'],'zero_mode')
        for family in 'tree shortcut bridge union regular swaps ws er barbell clique star'.split():
            r = measure(generate(family,100,9))
            self.assertIsNone(r['dimension'])

    def test_ring_oracles(self):
        for n in (8,35,36,80):
            g = nx.cycle_graph(n)
            r = measure(g)
            self.assertEqual(r['radii'] if len(r['radii'])>=3 else [],
                             volume_window(n,g.edges))
            if n>=36:
                spectrum = 2-2*np.cos(2*np.pi*np.arange(n)/n)
                self.assertAlmostEqual(r['gap'],spectrum[1])
                for t,ds in zip(r['times'],r['heat_slopes']):
                    self.assertAlmostEqual(ds,2*t*np.average(spectrum,weights=np.exp(-t*spectrum)))
                np.testing.assert_allclose(r['balls'],2*np.array(r['radii'])+1)
        self.assertEqual(measure(nx.empty_graph(1))['isolates'],1)

    def test_components_and_relabeling(self):
        g = nx.disjoint_union(nx.path_graph(80), nx.empty_graph(10))
        a = measure(g)
        b = measure(nx.relabel_nodes(g,{i:89-i for i in g}))
        self.assertEqual(a['status'],'FRAGMENTED')
        self.assertEqual(a['unreachable_pairs'],845)
        self.assertEqual(a['isolates'],10)
        for field in ['volume','spectral','gap','ball_cv']:
            self.assertAlmostEqual(a[field],b[field])
        for bad in (nx.Graph(),nx.DiGraph(),nx.MultiGraph(),nx.Graph([(1,1)])):
            with self.assertRaises(ValueError):
                measure(bad)
