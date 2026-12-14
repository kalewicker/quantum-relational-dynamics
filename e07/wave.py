"""E07-F02 synthetic full-wave timing. No graph inputs or scientific launcher."""
import gzip
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import time

import numpy as np

from e02.run import digest
from .batch import inspect_cell, publish, stage, supervise
from .scale import workload

HERE = Path(__file__).resolve().parent
OUT = HERE/"E07-F02"
BIN = Path(os.getenv("QRD_WAVE","build/qrd-wave"))
CELLS = {f"ring-{root}-{phase}":(root,phase) for root in range(2) for phase in range(2)}
MIB = 2**20


def read(data,n,root,phase):
    bins = {5005:21,116280:65}[n]
    rows = data.splitlines()
    if len(rows)!=323 or len(rows[-1].split())!=8:
        raise ValueError("incomplete wave output")
    x = np.loadtxt(rows[:321])
    tail = np.array(rows[-2].split(),float)
    times = np.array(rows[-1].split(),float)
    if (x.shape!=(321,bins+3) or tail.shape!=(5,) or not np.isfinite(x).all()
            or not np.isfinite(tail).all() or not np.isfinite(times).all()
            or not np.array_equal(times[-2:],[root,phase]) or min(times[:6])<=0
            or times[4]%1 or times[5]%1 or tail[0]!=n or not 40<=tail[1]<=320
            or tail[1]%1 or not 0<=tail[2]<=1.01e-10 or not 0<=tail[4]<=1e-7
            or not np.array_equal(x[:,0],np.arange(321)) or abs(x[:,1]).max()>1e-9
            or abs(x[:,2]).max()>1e-8 or x[:,3:].min()<0
            or abs(x[:,3:].sum(axis=1)-1).max()>3e-9
            or abs(x[0,3:]-np.eye(bins)[root]).max()>1e-12 or not .79999999<=tail[3]<=1.00000001):
        raise ValueError("wave diagnostics")
    curve = x[:,3:]@np.where(np.arange(bins)%4==0,.8,1.)
    grids = [float(abs(np.trapezoid(curve[160::k],dx=k/160)-tail[3])) for k in (4,2,1)]
    return dict(build=times[0],audit=times[1],forward=times[2],reverse=times[3],
                steps=int(tail[1]),back_steps=int(times[4]),rss=int(times[5]),
                grid_errors=grids,reversal=tail[4],norm=abs(x[:,1]).max())


def collect():
    rows = {}
    for k,(root,phase) in CELLS.items():
        checkpoint = inspect_cell(OUT,k)
        if checkpoint["status"]!="COMPLETE":
            raise ValueError("missing cell")
        data = gzip.decompress((OUT/k/"raw.gz").read_bytes())
        rows[k] = dict(read(data,116280,root,phase),elapsed=checkpoint["seconds"])
    return rows


def worker(deadline):
    jobs = [(k,[BIN],f"116280 {root} {phase}\n".encode(),
             lambda data,r=root,p=phase:read(data,116280,r,p))
            for k,(root,phase) in CELLS.items()]
    stage(OUT,jobs,deadline,4)
    publish(OUT/"audit.json",dict(rows=collect(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))


def forecast(seconds,peaks,cap):
    if len(peaks)!=6 or min(peaks)<=0 or not np.isfinite(seconds) or seconds<=0:
        raise ValueError("incomplete resources")
    projection = seconds*33*1.25
    total = sum(peaks)
    return dict(projected_seconds=projection,peak_sum_bytes=total,
                status="RESOURCE_LIMIT" if projection>7200 or total>cap else "WITHIN_ESTIMATE")


def evaluate(record):
    a = json.loads((OUT/"audit.json").read_text())
    rows = collect()
    if rows!=a["rows"]:
        raise ValueError("audit mismatch")
    peaks = [record["rss"],a["rss"]]+[r["rss"] for r in rows.values()]
    scale = dict(Darwin=1,Linux=1024)[record["system"]]
    return forecast(record["seconds"],[x*scale for x in peaks],record["cap"])


def hashes():
    return {str(p.relative_to(OUT)):digest(p) for p in OUT.rglob("*")
            if p.is_file() and p!=OUT/"sha256.json"}


def sources():
    return {k:digest(HERE/k) for k in ("WAVE.md","confirmation.json","E07-F01/sha256.json",
                                      "E07-R01/sha256.json")}


def run():
    if subprocess.check_output(["git","status","--porcelain"]):
        raise RuntimeError("require clean checkout")
    cap = min(4096*MIB,int(.4*os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")))
    size = workload(7)
    if (size["dimension"],size["synthetic_degree"],size["cells"])!=(116280,62,130):
        raise ValueError("unexpected dimensions")
    r = dict(status="INCOMPLETE",inputs=sources(),binary=digest(BIN),system=platform.system(),
             arch=platform.machine(),revision=subprocess.check_output(["git","rev-parse","HEAD"],
             text=True).strip(),cap=cap,estimate=512*MIB+4*size["worker_bytes"])
    OUT.mkdir(exist_ok=False)
    try:
        if r["estimate"]>cap:
            r["status"]="RESOURCE_LIMIT"
            return
        start = time.monotonic()
        r["execution"]=supervise([sys.executable,"-u","-m","e07.wave","--worker",
                                  str(start+1800)],OUT/"run.log",start+1800)
        r["seconds"]=time.monotonic()-start
        r["rss"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        if r["execution"]=="PASS":
            r.update(evaluate(r))
        else:
            r["status"]=r["execution"]
    finally:
        r["cells"]={k:inspect_cell(OUT,k)["status"] for k in CELLS}
        publish(OUT/"summary.json",r)
        publish(OUT/"sha256.json",hashes())
        print(r["status"])


def verify():
    r = json.loads((OUT/"summary.json").read_text())
    if hashes()!=json.loads((OUT/"sha256.json").read_text()) or sources()!=r["inputs"]:
        raise ValueError("inventory mismatch")
    if r["cells"]!={k:inspect_cell(OUT,k)["status"] for k in CELLS}:
        raise ValueError("cell mismatch")
    if r.get("execution")=="PASS" and any(r[k]!=v for k,v in evaluate(r).items()):
        raise ValueError("forecast mismatch")
    print("Verified E07-F02",r["status"])


if __name__=="__main__":
    if sys.argv[1:]==["--run"]:
        run()
    elif sys.argv[1:]==["--verify"]:
        verify()
    elif len(sys.argv)==3 and sys.argv[1]=="--worker" and (OUT/"run.log").exists() and not (OUT/"summary.json").exists():
        try:
            worker(float(sys.argv[2]))
        except TimeoutError:
            sys.exit(124)
    else:
        raise SystemExit("use --run or --verify")
