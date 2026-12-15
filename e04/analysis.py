"""E04 finite-census statistics, unital checks and independent spectral audit."""
import gzip

import numpy as np
from scipy.linalg import eigh

from e02.audit import matrices, partition
from e02.census import parse, summarize
from e03.analysis import STARTS, W, raw as old_raw
from oracle.reference import features
from .operators import M, OUT, phase


def raw(name):
    return old_raw(M["zero"]) if name=="zero" else OUT/(name+".gz")


def dense_reference(name,h,tri,wedges,root,dest,lcc):
    # Construct phases after projection. Both features are constant on each
    # stabilizer block, so intra-block transitions have zero phase.
    eta,gauge = phase(name)
    angle = eta*(np.outer(wedges,tri)-np.outer(tri,wedges))
    angle += gauge*(tri[:,None]-tri[None,:])
    d,v = eigh(h*np.exp(1j*angle))
    state = (np.exp(-1j*np.outer(np.arange(321)/16,d))*v[root].conj())@v.T
    diff = d[:,None]-d[None,:]
    kernel = np.exp(15j*diff)*np.sinc(5*diff/np.pi)
    avg = v[root]@(kernel*(v.conj().T@(lcc[:,None]*v)))@v[root].conj()
    return abs(state)**2@dest,avg


def audit_model():
    blocks,index,i,root,dest,lcc = partition(STARTS)
    h = dict(matrices(blocks,index))["mixed-L"]
    degree,tri,sq = map(np.array,zip(*(features(6,g) for g,_ in blocks)))
    wedges = (degree*(degree-1)//2).sum(axis=1)
    h += np.diag(.5*((degree-2)**2).sum(axis=1)-.5*sq)
    return i,(h,tri,wedges,root,dest,lcc)


def directional(mass):
    c = np.array([s["largest"]==6 for s in STARTS])
    # Total cross-stratum probability flows, before conditioning.
    forward = np.einsum("i,it->t",W[~c],mass[~c][:,:,c].sum(axis=2))
    backward = np.einsum("i,it->t",W[c],mass[c][:,:,~c].sum(axis=2))
    curves = np.stack([forward/W[~c].sum(),backward/W[c].sum()])
    grids = np.array([np.trapezoid(curves[:,160::step],dx=step/160,axis=1)
                      for step in (4,2,1)])
    return grids,float(abs(forward-backward).max())


def evaluate(names, *, source=raw, expected_blocks=5005):
    i,model = audit_model()
    arms,errors,masses = {},{},{}
    for name in names:
        with gzip.open(source(name),"rt") as f:
            data,checks = parse(f,21)
        arm = summarize(STARTS,data,checks,6)
        mass = data[:,:,3:]
        masses[name] = mass
        metrics = arm["metrics"]
        arm["same_time_asymmetry"] = metrics.pop("balance")
        grids,flow = directional(mass)
        arm["directional_grids"] = grids.tolist()
        metrics.update(stratum_balance=flow,direction_grid=float(abs(grids[-1]-grids[-2]).max()),
                       mean=abs(arm["weighted_mean"]-136/143),
                       initial=float(abs(mass[:,0]-np.eye(21)).max()),
                       mass=float(abs(mass.sum(axis=2)-1).max()))
        limits = dict(M["checks"])
        if name in ("zero","gauge","pi"):
            metrics["reciprocity"] = arm["same_time_asymmetry"]
            limits["reciprocity"] = 1e-9
        predicted,mean = dense_reference(name,*model)
        metrics["audit_mass"] = float(abs(predicted-mass[i]).max())
        metrics["audit_mean"] = float(abs(mean-checks[i,3]))
        limits.update(audit_mass=1e-8,audit_mean=1e-8)
        if name=="gauge":
            metrics["gauge_mass"] = float(abs(mass-masses["zero"]).max())
            metrics["gauge_mean"] = float(abs(checks[:,3]-arms["zero"]["mean_lcc"]).max())
            limits.update(gauge_mass=1e-10,gauge_mean=1e-10)
        if name=="reverse":
            joint = W[:,None,None]*mass
            ref = W[:,None,None]*masses[M["primary"]]
            metrics["opposite_flux"] = float(abs(joint-ref.transpose(2,1,0)).max())
            limits["opposite_flux"] = 1e-9
        fail = [k for k,t in limits.items() if not np.isfinite(metrics[k]) or metrics[k]>t]
        if not np.all(checks[:,0]==expected_blocks):
            fail.append("reachability")
        if fail:
            errors[name]=fail
        arms[name]=arm
    return dict(arms=arms,errors=errors)


def compare(arms):
    out = {}
    zero = arms["zero"]
    for name,arm in arms.items():
        if name=="zero":
            continue
        delta = np.subtract(arm["mean_lcc"],zero["mean_lcc"])
        squared = W*delta**2
        rms = float(np.sqrt(squared.sum()))
        margin = M["margin"]
        decision = "descriptive"
        if name==M["primary"]:
            decision = ("above" if rms-margin>M["threshold"] else
                        "below" if rms+margin<M["threshold"] else "unresolved")
        signed = float(W@delta)
        if not np.isfinite(rms) or abs(signed)>2e-9:
            raise ArithmeticError("invalid population contrast")
        direction = np.subtract(arm["directional_grids"],zero["directional_grids"])
        out[name]=dict(rms=rms,decision=decision,signed=signed,delta=delta.tolist(),
                       contributions=squared.tolist(),directional_delta=direction.tolist())
    return out
