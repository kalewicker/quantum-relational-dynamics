import unittest
import numpy as np
from scipy.linalg import eigh

from e05.channel import dephased, extrapolate
from oracle.controls import dephase
from oracle.reference import hamiltonian, sector, census
from itertools import permutations


class Channel(unittest.TestCase):
    def test_discrete_recurrence(self):
        rng = np.random.default_rng(107)
        kernel = rng.uniform(size=(78,4,4))
        kernel /= kernel.sum(axis=2,keepdims=True)
        kernel[0] = np.eye(4)
        q = np.exp(-.21)
        expected = kernel.copy()
        for n in range(1,len(expected)):
            expected[n] = q**(n-1)*kernel[n]
            for i in range(1,n):
                expected[n] += (1-q)*q**(i-1)*kernel[i]@expected[n-i]
        np.testing.assert_allclose(dephased(kernel,.07,3),expected,atol=1e-13,rtol=0)

    def test_labeled_density(self):
        # Nontrivial connected and disconnected starts, 20 labeled states.
        graphs = sector(4,3)
        h = hamiltonian(4,3,(1,.5,0),(.5,0,-.5))
        d,v = eigh(h)
        reps = [graphs.index(g) for g,_ in census(4,3)]
        dest = np.zeros((len(graphs),len(reps)))
        for j,i in enumerate(reps):
            for p in permutations(range(4)):
                dest[graphs.index({tuple(sorted((p[a],p[b]))) for a,b in graphs[i]}),j]=1
        u = (v[reps]*np.exp(-1j*np.outer(np.arange(257)/256,d))[:,None,:])@v.conj().T
        kernel = abs(u)**2@dest
        for gamma in (0,.1,1,10):
            levels = [dephased(kernel[::s],s/256,gamma)[-1] for s in (8,4,2,1)]
            for j,i in enumerate(reps):
                rho = dephase(h,np.diag(np.eye(len(h))[i]),gamma,1)
                np.testing.assert_allclose(extrapolate(levels)[j],rho.diagonal()@dest,
                                           atol=1e-9,rtol=0)

    def test_adjoint_and_classical(self):
        from itertools import combinations
        from scipy.sparse import csr_matrix
        from scipy.linalg import expm
        from e05.adjoint import generator,check_times
        from e05.classical import operators,propagate
        from oracle.reference import features,components
        graphs = sector(4,3)
        edges = list(combinations(range(4),2))
        masks = np.array([sum(1<<edges.index(e) for e in g) for g in graphs])
        order = masks.argsort()
        h = hamiltonian(4,3,(1,.5,0),(.5,0,-.5))[np.ix_(order,order)]
        starts,sizes = zip(*census(4,3))
        roots = np.array([list(order).index(graphs.index(g)) for g in starts])
        obs = np.array([max(map(len,components(4,g)))/4 for g in starts])
        model = generator(4,masks[order],csr_matrix(h),roots,obs)
        full = [max(map(len,components(4,graphs[i])))/4 for i in order]
        labels = np.empty(len(h),int)
        for j,g in enumerate(starts):
            for p in permutations(range(4)):
                labels[list(order).index(graphs.index({tuple(sorted((p[a],p[b]))) for a,b in g}))]=j
        potential = np.array([.5*sum((d-1.5)**2 for d in features(4,g)[0]) for g in starts])
        q,p,pi = operators(csr_matrix(h),labels,potential)
        c1,c2,_ = propagate(q,p,np.array(sizes)/20,pi,[0,.5])
        a = abs(h)
        np.fill_diagonal(a,0)
        rates = a-np.diag(a.sum(axis=1))
        degree = (a>0).sum(axis=1)
        boltz = np.exp(-potential[labels])
        mh = (a>0)*np.minimum(1/degree[:,None],boltz[None,:]/boltz[:,None]/degree[None,:])
        mh += np.diag(1-mh.sum(axis=1))
        np.testing.assert_allclose(c1[1]@obs,(expm(.5*rates)@full)[roots],atol=1e-12)
        np.testing.assert_allclose(c2[7]@obs,(np.linalg.matrix_power(mh,7)@full)[roots],atol=1e-12)
        np.testing.assert_allclose(pi@p,pi,atol=1e-12)
        for gamma in [0,1,10]:
            values = check_times(model,gamma,[.5,1])
            for k,r in enumerate(roots):
                rho = dephase(h,np.diag(np.eye(len(h))[r]),gamma,1)
                self.assertLess(abs(values[1,k]-rho.diagonal()@full),1e-10)

    def test_fine_and_grids(self):
        import subprocess
        from e02.census import basis, BIN
        from e04.operators import payload
        from e05.compute import parse_fine, R
        from e05.metrics import LCC, checks, mean, crossing, paired, summary, W
        starts,mapping = basis(4)
        text = subprocess.check_output([BIN,"--fine"],input=payload("zero",4,starts,mapping),text=True)
        data,tail = parse_fine(iter(text.splitlines()),len(starts))
        self.assertEqual(data.shape[0],20*R+1)
        self.assertLess(abs(data[:,:,3:].sum(axis=2)-1).max(),1e-10)
        self.assertLess(tail[:,4].max(),1e-7)
        eye = np.eye(21)
        kernel = np.array([eye,.9*eye+.1*W,.5*eye+.5*W])
        self.assertLess(max(checks(kernel).values()),1e-12)
        ref = crossing(kernel,1,.25)
        self.assertEqual(paired(ref,crossing(kernel,1,.99))["coverage"],0)
        self.assertAlmostEqual(paired(ref,ref)["coverage"],1)
        np.testing.assert_allclose(mean(kernel@LCC),kernel[1:].mean(axis=0)@LCC)
        self.assertLess(summary([np.broadcast_to(eye,(n+1,21,21)) for n in (640,1280,2560,5120)])["refinement"],1e-12)
