"""E06 fixed preparations. The dynamics baseline is an ensemble, not a coherent vector."""
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.sparse import bmat, diags
from scipy.sparse.linalg import eigsh

from e02.census import basis, parse, summarize
from e02.run import OUT as E02
from e03.analysis import STARTS,W
from e04.analysis import raw
from e04.operators import matrix
from .spectrum import action, compare, require, solve

HERE = Path(__file__).resolve().parent
OUT = HERE/"E06-001"
ARMS = ("null","null_flux","zero","quarter")
LCC = np.array([s["largest"]/6 for s in STARTS])


def setup():
    starts,mapping = basis(6)
    require(starts==STARTS,"changed census")
    masks,labels = np.array([line.split()[:2] for line in mapping.splitlines()[:-21]],int).T
    require(len(masks)==5005 and np.array_equal(np.bincount(labels)/5005,W),"weights")
    perms = [action(masks,p) for p in ([1,2,3,4,5,0],[1,2,0,4,3,5])]
    potential = np.array([.5*(sum((d-2)**2 for d in s["degrees"])-s["squares"]) for s in starts])
    return labels,perms,potential[labels]


def dynamics(name):
    result = dict(mean=float(W@LCC),connected=float(W@(LCC==1)))
    if name!="null_flux":
        path = E02/"mixed-L.gz" if name=="null" else raw(name)
        with gzip.open(path,"rt") as f:
            data,checks = parse(f,21)
        r = summarize(STARTS,data,checks,6)
        require(abs(r["weighted_mean"]-result["mean"])<=1e-9 and
                r["metrics"]["population"]<=1e-9 and r["grid_errors"][-1]<=.001,
                "dynamics census")
        result.update(census=r["weighted_mean"],grid_errors=r["grid_errors"],
                      starts=r["mean_lcc"],population_error=r["metrics"]["population"])
    return result


def lanczos(h):
    # Realification doubles each multiplicity. Check only the lowest energy.
    real = bmat([[h.real,-h.imag],[h.imag,h.real]],format="csr")
    v0 = np.random.default_rng(417).normal(size=real.shape[0])
    d,v = eigsh(real,k=1,which="SA",tol=1e-12,ncv=40,maxiter=500,v0=v0)
    residual = float(np.linalg.norm(real@v-v*d))
    require(residual<=1e-9,"Lanczos residual")
    return dict(energy=float(d[0]),residual=residual)


def measure(name,labels,perms,potential):
    h = matrix("quarter" if name in ("quarter","null_flux") else "zero",6)
    if name.startswith("null"):
        h = h-diags(potential)
    if name=="null":
        require(abs(h@np.ones(len(labels))).max()<=1e-12,"Laplacian row sums")
    check = lanczos(h)
    a,x = solve(h,perms[0],6,"evr")
    b,y = solve(h,perms[1],6,"evx")
    audit = compare(a,x,b,y)
    require(abs(check["energy"]-a["energy"])<=1e-9,"Lanczos energy")
    prob = np.mean(abs(x)**2,axis=1)
    mass = np.bincount(labels,weights=prob)
    require(abs(mass.sum()-1)<=1e-10 and
            abs(prob-(mass/np.bincount(labels))[labels]).max()<=1e-10,"projector population")
    if name=="null":
        require(a["rank"]==1 and abs(a["energy"])<=1e-9 and abs(mass-W).max()<=1e-9,
                "uniform ground null")
    return dict(primary=a,alternate=b,audit=audit,lanczos=check,mass=mass.tolist(),
                mean=float(mass@LCC),connected=float(mass@(LCC==1)),dynamics=dynamics(name))


def decide(records):
    require(set(records)==set(ARMS),"missing arm")
    def shift(name):
        r = records[name]
        return r["mean"]-r["dynamics"]["mean"]
    delta = shift("quarter")-shift("zero")
    require(np.isfinite(delta),"nonfinite response")
    lo,hi = abs(delta)-1e-7,abs(delta)+1e-7
    return dict(delta=delta,interval=[max(0.,lo),hi],null_flux_delta=shift("null_flux")-shift("null"),
                decision="above" if lo>.001 else "below" if hi<.001 else "unresolved")
