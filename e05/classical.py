"""Exact classical propagation on labeled graphs lumped by orbit."""
import numpy as np
from scipy.linalg import eigh
from scipy.sparse.csgraph import connected_components


def operators(h, labels, potential):
    """C1 generator and C2 one-proposal kernel. h is labeled, potential is per orbit."""
    a = abs(h).tocsr()
    a.setdiag(0)
    a.eliminate_zeros()
    if connected_components(a,directed=False)[0]!=1 or (a!=a.T).nnz:
        raise ValueError("expected symmetric connected support")
    counts = np.bincount(labels)
    dest = np.eye(len(counts))[labels]
    reps = [np.flatnonzero(labels==i)[0] for i in range(len(counts))]
    v = potential[labels]
    degree = np.diff(a.indptr)
    q = a
    p = a.copy()
    i,j = p.nonzero()
    # Uniform over distinct labeled neighbors. Rejections stay at the source.
    p.data = np.minimum(1/degree[i],np.exp(v[i]-v[j])/degree[j])
    p.setdiag(1-np.asarray(p.sum(axis=1)).ravel())
    q.setdiag(-np.asarray(q.sum(axis=1)).ravel())

    def lump(x):
        rows = x@dest
        if not np.allclose(rows,rows[reps][labels],atol=1e-12,rtol=0):
            raise ValueError("not lumpable")
        return rows[reps]
    pi = counts*np.exp(-potential)
    return lump(q),lump(p),pi/pi.sum()


def propagate(q,p,w,pi,times):
    root = np.sqrt(w)
    d,v = eigh(q*root[:,None]/root[None,:])
    c1 = ((v*np.exp(np.outer(times,d))[:,None,:])@v.T)*root[None,:]/root[:,None]
    c2 = np.array([np.linalg.matrix_power(p,i) for i in range(21)])
    mixing = {}
    def distance(x,target):
        return float(abs(x-target).sum(axis=1).max()/2)
    mixing["C1"] = distance(c1[-1],w)
    mixing["C2"] = distance(c2[-1],pi)
    mixing["C2_4096"] = distance(np.linalg.matrix_power(p,4096),pi)
    return c1,c2,mixing
