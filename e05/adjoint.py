"""Independent dephasing check by evolving an invariant observable on graph pairs."""
from itertools import combinations, permutations

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import expm_multiply


def generator(n, masks, h, roots, observable):
    """Restrict i[H,O] to pairs modulo simultaneous vertex relabeling.

    Map a pair (x,y) to (rep(x), p_x(y)), then identify second coordinates
    under permutations fixing rep(x). Entries store actual O[x,y], no amplitudes.
    """
    if np.max(abs(h.data.imag))>1e-14:
        raise ValueError("real H required for row lookup")
    edges = list(combinations(range(n),2))
    bits = ((masks[:,None] >> np.arange(len(edges))) & 1).astype(np.int32)
    action = []
    for p in permutations(range(n)):
        weights = [1<<edges.index(tuple(sorted((p[a],p[b])))) for a,b in edges]
        action.append(np.searchsorted(masks,bits@np.array(weights,dtype=np.int32)))
    action = np.asarray(action,dtype=np.int32)
    orbit = np.full(len(masks),-1)
    transport = np.empty(len(masks),dtype=int)
    lookup = []
    left,right = [],[]
    for k,r in enumerate(roots):
        images = action[:,r]
        orbit[images] = k
        fixed = action[images==r]
        _,reps,index = np.unique(fixed.min(axis=0),return_index=True,return_inverse=True)
        lookup.append(index+len(left))
        left.extend([r]*len(reps))
        right.extend(reps)
    if np.any(orbit<0):
        raise ValueError("missing orbit")
    rows,cols = np.nonzero(action==roots[orbit][None,:])
    transport[cols] = rows
    lookup = np.array(lookup)
    left,right = np.array(left),np.array(right)
    def pair(x,y):
        return lookup[orbit[x],action[transport[x],y]]
    def side(x,y,first):
        part = h[x].tocoo()
        other = y[part.row]
        col = pair(part.col,other) if first else pair(other,part.col)
        return coo_matrix((part.data.real,(part.row,col)),shape=(len(left),)*2).tocsr()
    comm = side(left,right,True)-side(right,left,False)
    off = left!=right
    diagonal = pair(roots,roots)
    initial = np.zeros(len(left))
    initial[diagonal] = observable
    return 1j*comm,diags(off.astype(float)),initial,diagonal


def check_times(model,gamma,times):
    comm,damping,x,diag = model
    op = comm-gamma*damping
    previous = 0
    out = []
    for t in times:
        x = expm_multiply((t-previous)*op,x)
        out.append(x[diag])
        previous = t
    return np.array(out)
