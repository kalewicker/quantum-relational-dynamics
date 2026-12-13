"""One bounded registration. Replay never launches a new trajectory."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
import os
import platform
import resource
import shutil
import subprocess
import sys
import time

import numpy as np
import scipy

from e02.census import BIN,basis
from e02.run import digest,save
from e03.analysis import STARTS
from e04.operators import payload
from e04.run import verify as verify_parent, OUT as OLD
from .compute import HERE,OUT,M,R,compute

NAMES = ["zero","quarter"]


def preflight():
    verify_parent()
    starts,mapping = basis(6)
    if (starts!=STARTS or M["sector"]!=[6,6] or M["parent"]!=OLD.name
        or M["resolutions"]!=[32,64,128,256] or M["times"]!=[0,20] or M["window"]!=[10,20]
        or M["gamma"]!=[.1,1,10] or M["primary"]!=1 or M["workers"]!=2):
        raise ValueError("registration mismatch")
    return mapping


def worker(name,mapping,deadline):
    start = time.monotonic()
    text = OUT/(name+".txt")
    status,reason = "COMPLETE",""
    try:
        with text.open("x") as f:
            subprocess.run([BIN,"--fine"],input=payload(name,6,STARTS,mapping),text=True,stdout=f,
                           stderr=subprocess.PIPE,timeout=deadline-start,check=True)
    except subprocess.TimeoutExpired:
        status,reason = "RESOURCE_LIMIT","timeout"
    except subprocess.CalledProcessError as exc:
        status,reason = "NUMERICAL_FAIL",exc.stderr
    with text.open("rb") as f:
        count = sum(1 for _ in f)//(20*R+2)
    with text.open("rb") as f, (OUT/(name+".gz")).open("xb") as out:
        with gzip.GzipFile(fileobj=out,mode="wb",compresslevel=4,mtime=0) as z:
            shutil.copyfileobj(f,z)
    text.unlink()
    if count!=21 and status=="COMPLETE":
        status,reason = "NUMERICAL_FAIL","incomplete records"
    log = dict(status=status,reason=reason,seconds=time.monotonic()-start,
               completed=count,remaining=21-count)
    save(OUT/(name+".json"),log)
    print(name,status,count,flush=True)
    return log


def run():
    if subprocess.check_output(["git","status","--porcelain"]):
        raise RuntimeError("require clean frozen checkout")
    mapping = preflight()
    cap = min(.4*os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE"),M["memory_mib"]*2**20)
    estimate = 2048*2**20
    OUT.mkdir(exist_ok=False)
    start = time.monotonic()
    deadline = start+M["seconds"]
    log = {k:dict(status="UNSTARTED",completed=0,remaining=21) for k in NAMES}
    result = dict(status="INCOMPLETE",analysis="UNSTARTED")
    try:
        save(OUT/"environment.json",dict(revision=subprocess.check_output(["git","rev-parse","HEAD"],
             text=True).strip(),binary=digest(BIN),manifest=digest(HERE/"manifest.json"),
             parent=digest(OLD/"sha256.json"),basis=hashlib.sha256(mapping.encode()).hexdigest(),
             python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
             system=platform.system(),arch=platform.machine(),estimated_bytes=estimate,cap_bytes=cap,
             compiler=subprocess.check_output(["c++","--version"],text=True).splitlines()[0],
             flags=next(x for x in open("build/CMakeFiles/qrd-census.dir/flags.make") if x.startswith("CXX_FLAGS")).strip()))
        if estimate>cap:
            result["status"]="RESOURCE_LIMIT"
            return
        with ThreadPoolExecutor(2) as pool:
            jobs = {k:pool.submit(worker,k,mapping,deadline) for k in NAMES}
            for k,job in jobs.items():
                log[k]=job.result()
        if any(r["status"]!="COMPLETE" for r in log.values()):
            result["status"]="BLOCKED"
            return
        result["analysis"]="STARTED"
        subprocess.run([sys.executable,"-u","-m","e05.run","--compute"],check=True,
                       timeout=max(0,deadline-time.monotonic()))
        result.update(json.loads((OUT/"measurements.json").read_text()),analysis="COMPLETE")
    except subprocess.TimeoutExpired:
        result["status"]="RESOURCE_LIMIT"
    except Exception as exc:
        result.update(status="BLOCKED",reason=str(exc))
        raise
    finally:
        result.update(log=log,resources=dict(seconds=time.monotonic()-start,
             max_child_rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
             controller_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
        save(OUT/"summary.json",result)
        save(OUT/"sha256.json",{p.name:digest(p) for p in OUT.iterdir()})
        print(result["status"],result.get("errors",[]),flush=True)


def verify():
    mapping = preflight()
    hashes = json.loads((OUT/"sha256.json").read_text())
    if hashes!={p.name:digest(p) for p in OUT.iterdir() if p.name!="sha256.json"}:
        raise ValueError("hash mismatch")
    env = json.loads((OUT/"environment.json").read_text())
    if (env["manifest"]!=digest(HERE/"manifest.json") or env["parent"]!=digest(OLD/"sha256.json")
        or env["basis"]!=hashlib.sha256(mapping.encode()).hexdigest()):
        raise ValueError("changed input")
    record = json.loads((OUT/"summary.json").read_text())
    replay = compute()
    if replay["status"]!=record["status"] or replay["errors"]!=record["errors"]:
        raise ValueError("audit mismatch")
    for key in replay["means"]:
        np.testing.assert_allclose(replay["means"][key],record["means"][key],atol=1e-11,rtol=0)
    if replay["contrasts"]!=record["contrasts"] or replay["activity"]!=record["activity"]:
        raise ValueError("contrast mismatch")
    print("Verified E05-001",record["status"])


if __name__=="__main__":
    if sys.argv[1:]==["--run"]:
        run()
    elif sys.argv[1:]==["--verify"]:
        verify()
    elif sys.argv[1:]==["--compute"] and not (OUT/"summary.json").exists():
        save(OUT/"measurements.json",compute(write=True))
    else:
        raise SystemExit("use --run or --verify")
