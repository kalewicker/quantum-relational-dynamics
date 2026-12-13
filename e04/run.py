"""E04-001 is consumed on output directory creation. Verification never launches evolution."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
import os
import platform
import resource
import subprocess
import sys
import time

import numpy as np
import scipy

from e02.census import BIN, basis
from e02.run import digest, save
from e03.run import verify as verify_parent
from e03.analysis import M as parent, OUT as old, STARTS
from .operators import HERE, M, OUT, inspect, payload
from .analysis import evaluate, compare, raw

NAMES = ["zero","gauge","quarter","reverse","half","pi"]


def prepare():
    verify_parent()
    spec = parent["arms"][M["zero"]]
    if (M["sector"]!=[6,6] or M["weights"]!=[1,.5,0] or M["kinetic"]!="L"
        or M["potential"]!=[.5,0,-.5] or spec["kinetic"]!=M["kinetic"]
        or spec["coefficients"]!=[M["weights"][1],*M["potential"]]
        or list(M["arms"])!=NAMES or M["primary"]!="quarter"
        or list(M["arms"].values())!=[[0,0],[0,.37],[.25,0],[-.25,0],[.5,0],[1,0]]
        or M["time"]!=[0,20,321] or M["window"]!=[10,20]):
        raise ValueError("unmatched design")
    starts,mapping=basis(6)
    if starts!=STARTS or len(mapping.splitlines())!=5026:
        raise ValueError("changed basis")
    return mapping


def worker(name,mapping,deadline):
    start = time.monotonic()
    if start>=deadline:
        return dict(status="UNSTARTED",completed=0,remaining=21)
    path = OUT/(name+".txt")
    status,reason = "COMPLETE",""
    try:
        with path.open("x") as f:
            subprocess.run([BIN,"--phase"],input=payload(name,6,STARTS,mapping),text=True,
                           stdout=f,stderr=subprocess.PIPE,timeout=deadline-start,check=True)
    except subprocess.TimeoutExpired:
        status,reason="RESOURCE_LIMIT","wall time"
    except subprocess.CalledProcessError as e:
        status,reason="NUMERICAL_FAIL",e.stderr
    data = path.read_bytes()
    count = min(21,len(data.splitlines())//322)
    if count!=21 and status=="COMPLETE":
        status,reason="NUMERICAL_FAIL","missing trajectories"
    with raw(name).open("xb") as f:
        f.write(gzip.compress(data,compresslevel=5,mtime=0))
    path.unlink()
    record = dict(status=status,reason=reason,completed=count,remaining=21-count,
                  seconds=time.monotonic()-start)
    save(OUT/(name+".json"),record)
    print(name,status,count,flush=True)
    return record


def run():
    if subprocess.check_output(["git","status","--porcelain"]):
        raise RuntimeError("freeze changes before running")
    mapping = prepare()
    cap = min(.4*os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE"),M["memory_mib"]*2**20)
    estimate = (M["workers"]*256+512)*2**20
    OUT.mkdir(exist_ok=False)
    start = time.monotonic()
    deadline = start+M["seconds"]
    log = {n:dict(status="UNSTARTED",completed=0,remaining=21) for n in NAMES[1:]}
    result = dict(status="INCOMPLETE",log=log)
    try:
        save(OUT/"environment.json",dict(revision=subprocess.check_output(["git","rev-parse","HEAD"],
            text=True).strip(),binary=digest(BIN),manifest=digest(HERE/"manifest.json"),
            parent=digest(old/"sha256.json"),zero=digest(raw("zero")),
            basis=hashlib.sha256(mapping.encode()).hexdigest(),python=platform.python_version(),
            numpy=np.__version__,scipy=scipy.__version__,system=platform.system(),arch=platform.machine(),
            compiler=subprocess.check_output(["c++","--version"],text=True).splitlines()[0],
            estimated_bytes=estimate,cap_bytes=cap,planned=105))
        if estimate>cap:
            result["status"]="RESOURCE_LIMIT"
            return
        save(OUT/"operators.json",inspect())
        for stage in (["gauge"],NAMES[2:]):
            with ThreadPoolExecutor(M["workers"]) as pool:
                jobs = {k:pool.submit(worker,k,mapping,deadline) for k in stage}
                for k,job in jobs.items():
                    log[k]=job.result()
            if any(log[k]["status"]!="COMPLETE" for k in stage):
                result["status"]="BLOCKED"
                return
            checks = evaluate(NAMES[:2] if stage==["gauge"] else NAMES)
            result.update(checks)
            if checks["errors"]:
                result["status"]="NUMERICAL_FAIL"
                return
            if stage==["gauge"]:
                save(OUT/"negative_control.json",checks)
                print("Pure gauge control passed",flush=True)
        result["contrasts"]=compare(result["arms"])
        result["status"]="PASS"
    except Exception as exc:
        result.update(status="BLOCKED",reason=str(exc))
        raise
    finally:
        result["resources"]=dict(seconds=time.monotonic()-start,
            max_child_rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            controller_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        save(OUT/"summary.json",result)
        save(OUT/"sha256.json",{p.name:digest(p) for p in sorted(OUT.iterdir())})
        print(result["status"],result.get("errors",{}))


def verify():
    mapping = prepare()
    hashes = json.loads((OUT/"sha256.json").read_text())
    if hashes!={p.name:digest(p) for p in OUT.iterdir() if p.name!="sha256.json"}:
        raise ValueError("archive hash mismatch")
    env = json.loads((OUT/"environment.json").read_text())
    if (env["parent"]!=digest(old/"sha256.json") or env["zero"]!=digest(raw("zero"))
        or env["manifest"]!=digest(HERE/"manifest.json")
        or env["basis"]!=hashlib.sha256(mapping.encode()).hexdigest()):
        raise ValueError("changed registration")
    saved = json.loads((OUT/"summary.json").read_text())
    if saved["status"]!="PASS":
        raise ValueError(saved["status"])
    replay = evaluate(NAMES)
    if replay["errors"] or compare(replay["arms"])!=saved["contrasts"]:
        raise ValueError("contrast or audit mismatch")
    for name,arm in replay["arms"].items():
        for key in ("mean_lcc","directional_grids","block","steps","grid_errors"):
            if arm[key]!=saved["arms"][name][key]:
                raise ValueError((name,key))
    print("Verified E04-001")


if __name__=="__main__":
    if sys.argv[1:]==["--run"]:
        run()
    elif sys.argv[1:]==["--verify"]:
        verify()
    else:
        raise SystemExit("use --run or --verify")
