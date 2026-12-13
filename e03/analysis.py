"""Predeclared conditional contrasts and an independent two-triangle check."""
import gzip
import json

import numpy as np
from scipy.linalg import eigh

from e02.audit import matrices, partition
from e02.census import parse, summarize
from oracle.reference import features
from .design import HERE, OLD, OUT

M = json.loads((HERE/"manifest.json").read_text())
STARTS = json.loads((OLD/"starts.json").read_text())
W = np.array([r["size"] for r in STARTS])/5005


def raw(name):
    old = M["arms"][name]["archive"]
    return OLD/(old+".gz") if old else OUT/(name+".gz")


def read_arm(name):
    with gzip.open(raw(name),"rt") as f:
        data, checks = parse(f,21)
    arm = summarize(STARTS,data,checks,6)
    arm["metrics"]["mean"] = abs(arm["weighted_mean"]-136/143)
    arm["metrics"]["initial"] = float(abs(data[:,0,3:]-np.eye(21)).max())
    arm["metrics"]["mass"] = float(abs(data[:,:,3:].sum(axis=2)-1).max())
    failed = [key for key,limit in dict(M["checks"],mean=1e-9,initial=1e-12,mass=3e-9).items()
              if arm["metrics"][key]>limit]
    if not np.all(checks[:,0]==5005):
        failed.append("reachability")
    return arm,failed


def audit(names):
    blocks,index,i,root,dest,lcc = partition(STARTS)
    h = dict(matrices(blocks,index))
    potential = []
    for g,_ in blocks:
        degree,t,s = features(6,g)
        potential.append([sum((x-2)**2 for x in degree),t,s])
    for name in names:
        spec = M["arms"][name]
        j,*coeff = spec["coefficients"]
        k = spec["kinetic"]
        matrix = h["R1-"+k]+j*h["R2-"+k]+np.diag(np.array(potential)@coeff)
        d,v = eigh(matrix)
        diff = d[:,None]-d[None,:]
        kernel = np.cos(15*diff)*np.sinc(5*diff/np.pi)
        mean = v[root]@(kernel*(v.T@(lcc[:,None]*v)))@v[root]
        state = (np.exp(-1j*np.outer(np.arange(321)/16,d))*v[root])@v.T
        with gzip.open(raw(name),"rt") as f:
            data,checks = parse(f,21)
        yield name,dict(mass=float(abs(abs(state)**2@dest-data[i,:,3:]).max()),
                        mean=abs(float(mean-checks[i,3])))


def contrast(x):
    rms = float(np.sqrt(W@x**2))
    t,epsilon = M["threshold"],M["margin"]
    return dict(rms=rms,decision="above" if rms>t+epsilon else "below" if rms<t-epsilon else "unresolved",
                signed=float(W@x),delta=x.tolist(),contributions=(W*x**2).tolist())


def contrasts(arms):
    results = {}
    def means(k,label):
        name = k+"-"+label
        return np.array(arms[M["aliases"].get(name,name)]["mean_lcc"])
    for k in "AL":
        for label in ("j0","j1","degree","strong","trianglem","trianglep","squarem","squarep"):
            results[k+"-"+label] = contrast(means(k,label)-means(k,"base"))
        for a in "mzp":
            for b in "mzp":
                if a==b=="z":
                    continue
                y = means(k,"grid"+a+b)
                results[k+"-grid"+a+b] = contrast(y-means(k,"degree"))
                if a!="z" and b!="z":
                    results[k+"-interaction"+a+b] = contrast(
                        y-means(k,"grid"+a+"z")-means(k,"gridz"+b)+means(k,"degree"))
    for label in ("base","degree","strong"):
        results["L-A-"+label] = contrast(means("L",label)-means("A",label))
    return results
