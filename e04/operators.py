"""Check the actual native operators before propagating any E04 states."""
import io
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order

from e02.census import BIN, basis, request
from e03.analysis import STARTS

HERE = Path(__file__).resolve().parent
M = json.loads((HERE/"manifest.json").read_text())
OUT = HERE/M["id"]


def phase(name):
    factor,gauge = M["arms"][name]
    return factor*np.pi,gauge


def payload(name,n,starts,mapping):
    params = " ".join(map(str,(*M["potential"],*phase(name))))
    return request(n,M["weights"][:2],M["kinetic"],starts,params+"\n"+mapping)


def matrix(name,n):
    text = subprocess.check_output([BIN,"--inspect-phase"],input=payload(name,n,[],""),
                                   text=True,timeout=30)
    i,j,re,im = np.loadtxt(io.StringIO(text)).T
    return csr_matrix((re+1j*im,(i.astype(int),j.astype(int))))


def inspect(n=6):
    starts,mapping = basis(n)
    if n==6 and starts!=STARTS:
        raise ValueError("changed E02 representatives")
    rows = [line.split() for line in mapping.splitlines()[:-len(starts)]]
    labels = np.array([int(row[1]) for row in rows])
    masks = np.array([int(row[0]) for row in rows])
    roots = np.searchsorted(masks,[s["mask"] for s in starts])
    a = np.array([s["triangles"] for s in starts])[labels]
    b = np.array([sum(d*(d-1)//2 for d in s["degrees"]) for s in starts])[labels]
    zero = matrix("zero",n)
    order,parent = breadth_first_order(abs(zero),0)
    if len(order)!=len(rows):
        raise ValueError("configuration space disconnected")
    # Directed transitions j -> i, including trivial diagonal entries.
    i,j = zero.nonzero()
    def moments(h):
        return np.array([h.diagonal().real, np.asarray(abs(h).power(2).sum(axis=1)).ravel()])
    def path(node):
        nodes = []
        while node>=0:
            nodes.append(int(masks[node]))
            node = parent[node]
        return nodes
    record = {}
    for name in M["arms"]:
        h = zero if name=="zero" else matrix(name,n)
        if not (np.array_equal(h.indices,zero.indices) and np.array_equal(h.indptr,zero.indptr)):
            raise ValueError("transition support changed")
        eta,gauge = phase(name)
        ratio = h.data/zero.data
        expected = np.exp(1j*(eta*(a[j]*b[i]-a[i]*b[j])+gauge*(a[i]-a[j])))
        errors = dict(diagonal=max(abs(h.diagonal()-zero.diagonal())),
                      magnitude=max(abs(abs(h.data)-abs(zero.data))),
                      hermitian=abs(h-h.getH()).max(),orientation=max(abs(ratio-expected)),
                      moments=np.max(abs(moments(h)-moments(zero))))
        if not all(np.isfinite(x) and x<=1e-12 for x in errors.values()):
            raise ArithmeticError((name,errors))
        transported = np.ones(len(order),complex)
        for child in order[1:]:
            p = parent[child]
            transported[child] = transported[p]*h[child,p]/zero[child,p]
        loop = transported[j]*ratio*transported[i].conj()
        distance = abs(loop-1)
        k = np.argmax(distance)
        trivial = name in ("zero","gauge")
        if not (distance[k]<=1e-10 if trivial else distance[k]>1e-8):
            raise ArithmeticError(f"unexpected loop flux in {name}")
        record[name] = dict(errors=errors,max_loop_chord=float(distance[k]),
                            witness=None if trivial else dict(
                                masks=path(j[k])[::-1]+path(i[k]),radians=float(np.angle(loop[k]))),
                            energy_and_second_moment=moments(h)[:,roots].T.tolist())
    return record
