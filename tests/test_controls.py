import unittest

import numpy as np
from numpy.testing import assert_allclose
from scipy.linalg import expm

from oracle.controls import dephase, quotient
from oracle.reference import components, hamiltonian, sector


class TinyControls(unittest.TestCase):
    def test_orbit_projection(self):
        for n,m in [(4,3), (5,5)]:
            h = hamiltonian(n,m,(1,.5,.25),(.5,-.25,.75),True,np.pi/4)
            q, reduced = quotient(n,m,h)
            assert_allclose(q.T@q, np.eye(q.shape[1]), atol=1e-12, rtol=0)
            assert_allclose(q.T@h@q, reduced, atol=1e-12, rtol=0)
            assert_allclose(reduced,reduced.conj().T,atol=1e-12,rtol=0)
            obs = np.array([max(map(len,components(n,g)))/n for g in sector(n,m)])
            # Test all normalized orbit starts together, including intra-orbit moves.
            full = expm(-.37j*h) @ q
            small = expm(-.37j*reduced)
            assert_allclose(full, q@small, atol=1e-11, rtol=0)
            assert_allclose(obs @ abs(full)**2, (obs @ (q**2)) @ abs(small)**2,
                            atol=1e-11, rtol=0)
        h[0,0] += 1
        with self.assertRaises(ArithmeticError):
            quotient(n,m,h)

    def test_dephasing_channel(self):
        h = hamiltonian(4,3,eta=np.pi/4)
        x = np.arange(1,len(h)+1) + 1j
        x /= np.linalg.norm(x)
        rho = np.outer(x,x.conj())
        t = .42
        u = expm(-1j*t*h)
        assert_allclose(dephase(h,rho,0,t), u@rho@u.conj().T, atol=1e-12, rtol=0)
        mixed = np.eye(len(h))/len(h)
        for gamma in (.1,1,10):
            out = dephase(h,rho,gamma,t)
            self.assertLess(abs(np.trace(out)-1), 1e-12)
            assert_allclose(out,out.conj().T,atol=1e-12,rtol=0)
            self.assertGreaterEqual(np.linalg.eigvalsh(out).min(), -1e-12)
            assert_allclose(dephase(h,mixed,gamma,t),mixed,atol=1e-12,rtol=0)
            expected = rho*np.exp(-gamma*t)
            np.fill_diagonal(expected,rho.diagonal())
            assert_allclose(dephase(0*h,rho,gamma,t),expected,atol=1e-12,rtol=0)
        with self.assertRaises(ValueError):
            dephase(h,rho,-1,t)

    def test_chain_and_gauge(self):
        h = np.array([[0,1,0],[1,0,1],[0,1,0]])
        d, v = np.linalg.eigh(h)
        assert_allclose(d, [-np.sqrt(2),0,np.sqrt(2)], atol=1e-12)
        u = (v*np.exp(-.52j*d))@v.T
        assert_allclose(u,expm(-.52j*h),atol=1e-12,rtol=0)
        h = hamiltonian(4,3)
        phase = np.exp(.31j*h.diagonal())
        transformed = phase[:,None]*h*phase.conj()
        x = np.ones(len(h))/np.sqrt(len(h))
        a = expm(-.37j*h)@x
        b = expm(-.37j*transformed)@(phase*x)
        assert_allclose(b,phase*a,atol=1e-10,rtol=0)

    def test_singlet_chsh(self):
        x = np.array([[0,1],[1,0]])
        z = np.diag([1,-1])
        singlet = np.array([0,1,-1,0])/np.sqrt(2)
        b0, b1 = (z+x)/np.sqrt(2), (z-x)/np.sqrt(2)
        chsh = np.kron(z,b0+b1)+np.kron(x,b0-b1)
        self.assertAlmostEqual(abs(singlet@chsh@singlet),2*np.sqrt(2))
        for a in (x,z,b0,b1):
            plus = (np.eye(2)+a)/2
            for op in (np.kron(plus,np.eye(2)),np.kron(np.eye(2),plus)):
                self.assertAlmostEqual(singlet@op@singlet,.5)
