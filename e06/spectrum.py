"""Resolve all cyclic symmetry sectors of a labeled graph Hamiltonian."""
from itertools import combinations
import numpy as np
from scipy.linalg import eigh
from scipy.sparse import csr_matrix


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


def action(masks, permutation):
    edges = list(combinations(range(len(permutation)),2))
    weights = [1<<edges.index(tuple(sorted((permutation[a],permutation[b])))) for a,b in edges]
    images = ((masks[:,None] >> np.arange(len(edges))) & 1) @ weights
    indices = np.searchsorted(masks,images)
    require(np.array_equal(np.sort(indices),np.arange(len(masks)))
            and np.array_equal(masks[indices],images),"basis permutation")
    return indices


def sectors(move, order):
    # On a cycle of length d only characters with k*d divisible by order occur.
    visited = set()
    cycles = []
    for i in range(len(move)):
        if i in visited:
            continue
        cycle = []
        j = i
        while j not in visited:
            visited.add(j)
            cycle.append(j)
            j = move[j]
        require(j==i and order%len(cycle)==0,"invalid cycle")
        cycles.append(cycle)
    for k in range(order):
        rows,cols,values = [],[],[]
        count = 0
        for cycle in cycles:
            d = len(cycle)
            if k*d%order:
                continue
            rows.extend(cycle)
            cols.extend([count]*d)
            values.extend(np.exp(2j*np.pi*k*np.arange(d)/order)/np.sqrt(d))
            count += 1
        if count:
            yield k,csr_matrix((values,(rows,cols)),shape=(len(move),count))


def solve(h,move,order,driver):
    require(abs(h-h.getH()).max()<=1e-12 and abs(h[move][:,move]-h).max()<=1e-12,
            "Hermiticity or permutation invariance")
    blocks,values,vectors = [],[],[]
    for k,u in sectors(move,order):
        n = u.shape[1]
        projected = (u.getH()@(h@u)).toarray()
        d,v = eigh(projected,subset_by_index=(0,min(12,n)-1),driver=driver)
        blocks.append(dict(k=k,size=n,energies=d.tolist()))
        values.extend(d)
        vectors.append(u@v)
    require(sum(b["size"] for b in blocks)==h.shape[0],"incomplete basis")
    idx = np.argsort(values)
    d = np.array(values)[idx]
    v = np.column_stack(vectors)[:,idx]
    rank = int(np.count_nonzero(d-d[0]<=1e-9))
    require(rank<len(d) and d[rank]-d[0]>1e-6,"unresolved gap")
    require(all(len(b["energies"])==b["size"] or b["energies"][-1]>=d[rank]-1e-9
                for b in blocks),"truncated cluster")
    residual = float(np.linalg.norm(h@v-v*d,axis=0).max())
    orth = float(abs(v.conj().T@v-np.eye(len(d))).max())
    require(residual<=1e-9 and orth<=1e-10,"eigenpair residual or orthogonality")
    return dict(blocks=blocks,energy=float(d[0]),rank=rank,gap=float(d[rank]-d[0]),
                residual=residual,orthogonality=orth),v[:,:rank]


def compare(a,x,b,y):
    require(a["rank"]==b["rank"],"rank mismatch")
    error = max(abs(a[k]-b[k]) for k in ("energy","gap"))
    # Frobenius distance between equal-rank projectors, avoiding cancellation.
    distance = float(np.sqrt(2)*np.linalg.norm(y-x@(x.conj().T@y)))
    require(error<=1e-9 and distance<=1e-8,"spectral disagreement")
    return dict(spectral_error=error,projector_distance=distance)
