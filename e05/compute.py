"""E05 deterministic comparator grid and independent audit."""
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.linalg import expm

from e02.census import basis, parse
from e03.analysis import STARTS, W
from e04.analysis import raw
from e04.operators import matrix
from . import adjoint, classical
from .channel import dephased, extrapolate
from .metrics import LCC, checks, contrast, crossing, mean, paired, summary

HERE = Path(__file__).resolve().parent
M = json.loads((HERE/"manifest.json").read_text())
OUT = HERE/M["id"]
R = M["resolutions"][-1]


def parse_fine(lines, count):
    ticks = 20*R+1
    data,checksums = [],[]
    for _ in range(count):
        x = np.loadtxt([next(lines) for _ in range(ticks)])
        tail = np.fromstring(next(lines),sep=" ")
        if (x.shape!=(ticks,count+3) or tail.shape!=(5,) or not np.isfinite(tail).all()
                or not np.isfinite(x).all() or not np.array_equal(x[:,0],np.arange(ticks))
                or x[:,3:].min()<0):
            raise ValueError("invalid native output")
        data.append(x)
        checksums.append(tail)
    if next(lines,None) is not None:
        raise ValueError("unexpected output")
    return np.stack(data,axis=1),np.array(checksums)


def native(name):
    with gzip.open(OUT/(name+".gz"),"rt") as f:
        data,tail = parse_fine(f,21)
    with gzip.open(raw(name),"rt") as f:
        original,old = parse(f,21)
    kernel = np.ascontiguousarray(data[:,:,3:])
    error = float(abs(kernel[::R//16]-original[:,:,3:].transpose(1,0,2)).max())
    metrics = dict(native_archive=error, norm=float(abs(data[:,:,1]).max()),
                   energy=float(abs(data[:,:,2]).max()),estimate=float(tail[:,2].max()),
                   reverse=float(tail[:,4].max()),integral=float(abs(tail[:,3]-old[:,3]).max()))
    if not np.all(tail[:,0]==5005):
        raise ValueError("unreachable block")
    return kernel,tail[:,3],metrics


def system():
    starts,mapping = basis(6)
    if starts!=STARTS:
        raise ValueError("basis changed")
    rows = np.array([row.split()[:2] for row in mapping.splitlines()[:-21]],dtype=int)
    masks,labels = rows.T
    roots = np.searchsorted(masks,[s["mask"] for s in STARTS])
    potential = np.array([.5*sum((d-2)**2 for d in s["degrees"])-.5*s["squares"] for s in STARTS])
    h = matrix("zero",6)
    q,p,pi = classical.operators(h,labels,M["beta"]*potential)
    return q,p,pi,adjoint.generator(6,masks,h,roots,LCC)


def compute(write=False, destination=OUT, *, corrected=False):
    limits = dict(M["limits"],norm=1e-9,energy=1e-8,estimate=1.01e-10,reverse=1e-7,
                  integral=1e-9,stationary=1e-10,weighted_residual=1e-8)
    if not corrected:
        # Preserve the original E05-001/A01 raw-mean check for replay.
        limits["weighted"] = limits.pop("weighted_residual")
    errors = []
    def gate(key,metrics):
        for k,x in metrics.items():
            if k in limits and (not np.isfinite(x) or x>limits[k]):
                errors.append([key,k,float(x)])
    q,p,pi,model = system()
    ts = np.arange(20*R+1)/R
    c1,c2,mixing = classical.propagate(q,p,W,pi,ts)
    arrays = dict(C1=c1[::8],C2=c2,Q=q,P=p,pi=pi)
    classical_info = dict(C1=checks(c1),C2=checks(c2,pi),mixing=mixing,
                          V_equilibrium=float(pi@LCC),uniform=float(W@LCC))
    for label in ("C1","C2"):
        gate(label,classical_info[label])
    gate("stationary",dict(stationary=float(max(abs(pi@p-pi).max(),abs(W@q).max()))))
    # Independent exact continuous-time integral by augmented matrix exponential.
    aug = np.zeros((22,22))
    aug[:21,:21],aug[:21,21] = q,LCC
    c1_mean = (expm(20*aug)-expm(10*aug))[:21,21]/10
    c2_mean = c2[10:]@LCC
    means = dict(C1=c1_mean,C2=c2_mean.mean(axis=0))
    classical_info["C1_grid"] = [float(abs(mean(c1[::s]@LCC)-c1_mean).max()) for s in (64,32,16)]
    gate("C1",dict(quadrature=classical_info["C1_grid"][-1]))
    # C2 is a separate discrete proposal clock. Include all eleven observations.
    kernels = {"C1":(c1,1/R),"C2":(c2,1)}
    arms = {}
    coarse = {"C1":(c1[::2],2/R)}
    for name,label in [("zero","C3"),("quarter","C4")]:
        x,exact,diagnostics = native(name)
        kernels[label]=(x,1/R)
        coarse[label]=(x[::2],2/R)
        means[label] = exact
        estimate = extrapolate([mean(x[::R//r]@LCC) for r in M["resolutions"]])
        grid = [float(abs(mean(x[::s]@LCC)-exact).max()) for s in (64,32,16)]
        diagnostic = checks(x)
        if label=="C4":
            diagnostic["asymmetry"]=diagnostic.pop("reciprocity")
        diagnostic.update(diagnostics,spectral_mean=float(abs(estimate-exact).max()),
                          quadrature=grid[-1])
        gate(label,diagnostic)
        arrays[label]=x[::8]
        arms[label]=dict(metrics=diagnostic,grid_errors=grid)
    zero = kernels["C3"][0]
    audit_ticks = np.rint(np.array(M["audit_times"])*32).astype(int)
    for gamma in [0]+M["gamma"]:
        label = f"g{gamma}" if gamma else "C3"
        if gamma:
            levels = [dephased(zero[::R//r],1/r,gamma) for r in M["resolutions"]]
            a = summary(levels)
            arms[label]=a
            residual = abs(a["weighted"]-136/143)
            if corrected:
                a["weighted_residual"] = residual
            gate(label,a)
            gate(label,a["errors"])
            for diag in a["levels"]:
                gate(label,diag)
            if not corrected:
                gate(label,dict(weighted=residual))
            arrays[label]=extrapolate([x[::2**i] for i,x in enumerate(levels)])
            means[label]=np.array(a["mean"])
            # Preserve finest positive split kernels for the first-crossing sensitivity.
            kernels[label]=(levels[-1],1/R)
            coarse[label]=(levels[-2],2/R)
        check = adjoint.check_times(model,gamma,M["audit_times"])
        discrepancy=abs(check-arrays[label][audit_ticks]@LCC)
        arms[label]["adjoint"] = discrepancy.max(axis=1).tolist()
        gate(label,dict(adjoint=float(discrepancy.max())))
        print("audited",label,flush=True)
    activity = {}
    for level in M["activity"]:
        rows = {k:crossing(x,step,level) for k,(x,step) in kernels.items()}
        rough = {k:crossing(x,step,level) for k,(x,step) in coarse.items()}
        activity[str(level)]=dict(crossings=rows,
            coarse_matched={k:paired(rough["C3"],r) for k,r in rough.items() if k!="C3"},
            matched={k:paired(rows["C3"],r) for k,r in rows.items() if k!="C3"})
    if write:
        with (destination/"kernels.npz").open("xb") as f:
            np.savez_compressed(f,**arrays)
    else:
        with np.load(destination/"kernels.npz") as saved:
            if set(saved.files)!=set(arrays):
                raise ValueError("kernel inventory mismatch")
            for name,array in arrays.items():
                np.testing.assert_allclose(saved[name],array,rtol=0,atol=1e-11)
    contrasts = {}
    if not errors:
        for key,x in means.items():
            if key!="C3":
                item=contrast(x-means["C3"],M["threshold"],M["margin"])
                if key!=f"g{M['primary']}":
                    item["decision"]="descriptive"
                contrasts[key]=item
    return dict(status="PASS" if not errors else "NUMERICAL_FAIL",errors=errors,
                pair_dimension=model[0].shape[0],arms=arms,classical=classical_info,
                means={k:v.tolist() for k,v in means.items()},contrasts=contrasts,activity=activity)
