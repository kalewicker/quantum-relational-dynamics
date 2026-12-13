"""E02 fixed-sector census. Rows use native combinadic order."""
from itertools import combinations, permutations
from pathlib import Path
import os
import numpy as np

from oracle.reference import census, components, features

BIN = Path(os.environ.get("QRD_CENSUS","build/qrd-census"))


def basis(n):
    edges = list(combinations(range(n),2))
    bits = {e:1<<i for i,e in enumerate(edges)}
    def mask(g):
        return sum(bits[e] for e in g)
    mapping = {}
    starts = []
    for i,(g,size) in enumerate(census(n,n)):
        d,t,s = features(n,g)
        largest = max(map(len,components(n,g)))
        starts.append(dict(mask=mask(g),size=size,largest=largest,degree_variance=float(np.var(d)),
                           triangles=t,squares=s,degrees=sorted(d)))
        for p in permutations(range(n)):
            h = [tuple(sorted((p[a],p[b]))) for a,b in g]
            mapping[mask(h)] = (i,largest/n)
    text = "".join(f"{m} {i} {lcc}\n" for m,(i,lcc) in sorted(mapping.items()))
    return starts, text+"".join(f"{r['mask']}\n" for r in starts)


def request(n, weights, kinetic, starts, mapping):
    return f"{n} {weights[0]} {weights[1]} {int(kinetic=='L')} {len(starts)}\n"+mapping


def parse(lines, count):
    data, checks = [], []
    for _ in range(count):
        time = np.loadtxt([next(lines) for _ in range(321)])
        tail = np.fromstring(next(lines),sep=" ")
        if (time.shape!=(321,3+count) or tail.shape!=(5,) or
            not np.array_equal(time[:,0],np.arange(321)) or not np.isfinite(time).all()
            or not np.isfinite(tail).all() or time[:,3:].min()<0):
            raise ValueError("invalid or incomplete trajectory")
        data.append(time)
        checks.append(tail)
    if next(lines,None) is not None:
        raise ValueError("extra trajectory")
    return np.array(data), np.array(checks)


def summarize(starts, data, checks, n):
    size = np.array([r["size"] for r in starts])
    w = size/size.sum()
    lcc = np.array([r["largest"]/n for r in starts])
    mass = data[:,:,3:]
    # Test every orbit population, and detailed balance for the real symmetric propagator.
    pop = np.einsum("i,itj->tj",w,mass)
    joint = w[:,None,None]*mass
    curve = mass@lcc
    grids = [np.trapezoid(curve[:,160::stride],dx=stride/160,axis=1) for stride in (4,2,1)]
    exact = checks[:,3]
    metrics = dict(norm=float(abs(data[:,:,1]).max()), energy=float(abs(data[:,:,2]).max()),
                   reverse=float(checks[:,4].max()), estimate=float(checks[:,2].max()),
                   population=float(abs(pop-w).max()), balance=float(abs(joint-joint.transpose(2,1,0)).max()),
                   quadrature=float(abs(grids[-1]-exact).max()))
    return dict(metrics=metrics,grid_errors=[float(abs(v-exact).max()) for v in grids],
                block=checks[:,0].astype(int).tolist(), steps=checks[:,1].astype(int).tolist(),
                mean_lcc=exact.tolist(), weighted_mean=float(w@exact),
                mean_connected=np.trapezoid((mass@(lcc==1))[:,160:],dx=1/160,axis=1).tolist())
