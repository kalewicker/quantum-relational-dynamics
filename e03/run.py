"""One consumption per E03 registration, with immutable per-arm records."""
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

from e02.census import BIN, basis, request
from e02.run import digest, save, verify as verify_old
from .analysis import M, STARTS, audit, contrasts, raw, read_arm
from .design import HERE, OLD, OUT, design

PHASES = [[name for name,v in M["arms"].items() if not v["archive"] and ("grid" in name)==grid]
          for grid in (False,True)]


def worker(name,mapping,deadline):
    spec = M["arms"][name]
    j,d,t,s = spec["coefficients"]
    payload = request(6,(1,j),spec["kinetic"],STARTS,f"{d} {t} {s}\n"+mapping)
    start = time.monotonic()
    log = dict(status="UNSTARTED",completed=0,remaining=21)
    if start>=deadline:
        return log
    path = OUT/(name+".txt")
    try:
        with path.open("x") as f:
            subprocess.run([BIN,"--potential"],input=payload,text=True,stdout=f,stderr=subprocess.PIPE,
                           timeout=deadline-start,check=True)
        log["status"]="COMPLETE"
    except subprocess.TimeoutExpired:
        log["status"]="RESOURCE_LIMIT"
    except subprocess.CalledProcessError as e:
        log.update(status="NUMERICAL_FAIL",reason=e.stderr)
    data = path.read_bytes()
    done = min(21,len(data.splitlines())//322)
    log.update(completed=done,remaining=21-done,seconds=time.monotonic()-start)
    with raw(name).open("xb") as f:
        f.write(gzip.compress(data,compresslevel=5,mtime=0))
    path.unlink()
    save(OUT/(name+".json"),log)
    print(name,log["status"],done,flush=True)
    return log


def evaluate(names):
    arms,errors = {},{}
    for name in names:
        arms[name],fail = read_arm(name)
        if fail:
            errors[name]=fail
    independent = dict(audit(names))
    for name,check in independent.items():
        if max(check.values())>1e-8:
            errors.setdefault(name,[]).append("audit")
    return dict(arms=arms,audit=independent,errors=errors)


def preflight():
    if M!=design() or list(map(len,PHASES))!=[14,16]:
        raise ValueError("manifest mismatch")
    verify_old()
    starts,mapping = basis(6)
    if starts!=STARTS or len(mapping.splitlines())!=5026:
        raise ValueError("basis mismatch")
    return mapping


def run():
    if subprocess.check_output(["git","status","--porcelain"]):
        raise RuntimeError("require clean frozen checkout")
    mapping = preflight()
    ram = os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")
    cap = min(.4*ram,M["memory_mib"]*2**20)
    estimate = (M["workers"]*256+512)*2**20
    OUT.mkdir(exist_ok=False)
    start = time.monotonic()
    deadline = start+M["seconds"]
    save(OUT/"environment.json",dict(revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
        binary=digest(BIN),manifest=digest(HERE/"manifest.json"),parent=digest(OLD/"sha256.json"),
        basis=hashlib.sha256(mapping.encode()).hexdigest(),compiler=subprocess.check_output(["c++","--version"],
        text=True).splitlines()[0],system=platform.system(),arch=platform.machine(),python=platform.python_version(),
        numpy=np.__version__,cap_bytes=cap,estimated_bytes=estimate,planned=630))
    log = {name:dict(status="UNSTARTED",completed=0,remaining=21) for phase in PHASES for name in phase}
    result = dict(status="RESOURCE_LIMIT" if estimate>cap else "INCOMPLETE",arms={},audit={},errors={},log=log)
    old = [name for name,v in M["arms"].items() if v["archive"]]
    try:
        if estimate<=cap:
            for i,phase in enumerate(PHASES):
                with ThreadPoolExecutor(M["workers"]) as pool:
                    jobs = {name:pool.submit(worker,name,mapping,deadline) for name in phase}
                    for name,job in jobs.items():
                        log[name]=job.result()
                if any(log[name]["status"]!="COMPLETE" for name in phase):
                    result["status"]="BLOCKED"
                    break
                record = evaluate((old if i==0 else [])+phase)
                for key in record:
                    result[key].update(record[key])
                save(OUT/f"phase{i+1}.json",record)
                if result["errors"]:
                    result["status"]="NUMERICAL_FAIL"
                    break
            else:
                result["contrasts"]=contrasts(result["arms"])
                result["status"]="PASS"
    finally:
        result["resources"]=dict(seconds=time.monotonic()-start,
            max_child_rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            controller_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        save(OUT/"summary.json",result)
        save(OUT/"sha256.json",{p.name:digest(p) for p in sorted(OUT.iterdir())})
        print(result["status"],result["errors"])


def verify():
    preflight()
    env = json.loads((OUT/"environment.json").read_text())
    if env["parent"]!=digest(OLD/"sha256.json") or env["manifest"]!=digest(HERE/"manifest.json"):
        raise ValueError("changed registration")
    hashes = json.loads((OUT/"sha256.json").read_text())
    if hashes!={p.name:digest(p) for p in OUT.iterdir() if p.name!="sha256.json"}:
        raise ValueError("record hash mismatch")
    result = json.loads((OUT/"summary.json").read_text())
    if result["status"]!="PASS":
        raise ValueError(result["status"])
    replay = evaluate(list(M["arms"]))
    if replay["errors"] or replay["arms"]!=result["arms"] or contrasts(replay["arms"])!=result["contrasts"]:
        raise ValueError("replay mismatch")
    print("Verified E03-001")


if __name__=="__main__":
    if sys.argv[1:]==["--run"]:
        run()
    elif sys.argv[1:]==["--verify"]:
        verify()
    else:
        raise SystemExit("use --run or --verify")
