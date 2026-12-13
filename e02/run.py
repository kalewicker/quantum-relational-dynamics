"""One-shot E02 controller and read-only replay."""
import gzip
import hashlib
import json
import os
import platform
import resource
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from e02.census import BIN, basis, parse, request, summarize

HERE = Path(__file__).resolve().parent
M = json.loads((HERE/"manifest.json").read_text())
OUT = HERE/M["id"]
ARMS = {f"{r}-{k}":(weights,k) for r,weights in M["rules"].items() for k in M["kinetics"]}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x") as f:
        json.dump(value,f,indent=2,allow_nan=False)
        f.write("\n")


def measure_arm(name, starts, mapping, deadline):
    weights,k = ARMS[name]
    start = time.monotonic()
    path = OUT/(name+".txt")
    status = "COMPLETE"
    reason = ""
    try:
        with path.open("x") as f:
            subprocess.run(BIN,input=request(6,weights,k,starts,mapping),stdout=f,
                           stderr=subprocess.PIPE,text=True,timeout=deadline-start,check=True)
    except subprocess.TimeoutExpired:
        status,reason = "RESOURCE_LIMIT","wall clock"
    except subprocess.CalledProcessError as exc:
        status,reason = "NUMERICAL_FAIL",exc.stderr
    raw = path.read_bytes()
    complete = min(21,len(raw.splitlines())//322)
    if complete!=21 and status=="COMPLETE":
        status,reason = "NUMERICAL_FAIL","missing trajectory"
    save(OUT/(name+".json"),dict(seconds=time.monotonic()-start,status=status,reason=reason,
                                 completed=complete,remaining=21-complete))
    with path.with_suffix(".gz").open("xb") as f:
        f.write(gzip.compress(raw,compresslevel=5,mtime=0))
    path.unlink()
    print(name,status,complete,flush=True)


def analyze():
    starts = json.loads((OUT/"starts.json").read_text())
    if starts!=basis(6)[0] or len(starts)!=21 or sum(r["size"] for r in starts)!=5005:
        raise ValueError("basis mismatch")
    w = np.array([r["size"] for r in starts])/5005
    arms, failed, contrasts = {}, [], {}
    for name in ARMS:
        if json.loads((OUT/(name+".json")).read_text())["status"]!="COMPLETE":
            failed.append(name)
            continue
        with gzip.open(OUT/(name+".gz"),"rt") as f:
            data,checks = parse(f,21)
        arm = summarize(starts,data,checks,6)
        if name.startswith("R2"):
            variance = np.array([r["degree_variance"] for r in starts])
            if abs(data[:,:,3:]@variance-variance[:,None]).max()>1e-9:
                failed.append(name+" degree")
        for metric,limit in M["checks"].items():
            if arm["metrics"][metric]>limit:
                failed.append(name+" "+metric)
        if abs(arm["weighted_mean"]-136/143)>1e-9:
            failed.append(name+" mean")
        arms[name] = arm
    if not failed:
        for family in M["rules"]:
            a,l = (arms[family+"-"+k] for k in ("A","L"))
            delta = np.array(l["mean_lcc"])-a["mean_lcc"]
            rms = float(np.sqrt(w@delta**2))
            threshold,eps = M["meaningful_rms"],M["error_allowance"]
            decision = ("above" if rms-eps>threshold else
                        "below" if rms+eps<threshold else "unresolved")
            contrasts[family] = dict(delta=delta.tolist(),rms=rms,decision=decision,
                                     weighted_delta=float(w@delta),
                                     contributions=(w*delta**2).tolist())
    return dict(status="BLOCKED" if failed else "PASS",failures=failed,arms=arms,contrasts=contrasts)


def run():
    if subprocess.check_output(["git","status","--porcelain"]):
        raise RuntimeError("require clean frozen checkout")
    start = time.monotonic()
    starts,mapping = basis(6)
    if len(starts)!=21 or len(mapping.splitlines())!=5026:
        raise ValueError("invalid census")
    ram = os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")
    cap = min(.4*ram,M["memory_mib"]*2**20)
    # 256 MiB per native worker (including retained raw text and compression)
    # and 512 MiB for the controller, far above the 5005-row CSR and basis.
    estimate = (256*M["workers"]+512)*2**20
    OUT.mkdir(exist_ok=False)
    save(OUT/"starts.json",starts)
    meta = dict(revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                binary=digest(BIN),manifest=digest(HERE/"manifest.json"),
                compiler=subprocess.check_output(["c++","--version"],text=True).splitlines()[0],
                system=platform.system(),arch=platform.machine(),python=platform.python_version(),
                numpy=np.__version__,basis_hash=hashlib.sha256(mapping.encode()).hexdigest(),
                estimated_bytes=estimate,cap_bytes=cap,planned=126)
    save(OUT/"environment.json",meta)
    if estimate>cap:
        save(OUT/"summary.json",dict(status="RESOURCE_LIMIT",unstarted=126))
        return
    speeds = {}
    for key,(w,k) in ARMS.items():
        line = subprocess.check_output(BIN,input=request(6,w,k,[],""),text=True,timeout=10)
        speeds[key]=float(line.split()[0])
    save(OUT/"benchmark.json",speeds)
    with ThreadPoolExecutor(M["workers"]) as pool:
        futures = [pool.submit(measure_arm,key,starts,mapping,start+M["seconds"]) for key in ARMS]
        for future in futures:
            future.result()
    stats = dict(seconds=time.monotonic()-start,
                 child_maxrss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                 controller_maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    save(OUT/"resources.json",stats)
    summary = analyze()
    save(OUT/"summary.json",summary)
    save(OUT/"sha256.json",{f.name:digest(f) for f in sorted(OUT.iterdir())})
    print(summary["status"],summary["failures"])


def verify():
    for name,value in json.loads((OUT/"sha256.json").read_text()).items():
        if digest(OUT/name)!=value:
            raise ValueError(name)
    if analyze()!=json.loads((OUT/"summary.json").read_text()):
        raise ValueError("replay mismatch")
    print("Verified E02-001")


if __name__=="__main__":
    if sys.argv[1:]==["--run"]:
        run()
    elif sys.argv[1:]==["--verify"]:
        verify()
    else:
        raise SystemExit("use --run or --verify")
