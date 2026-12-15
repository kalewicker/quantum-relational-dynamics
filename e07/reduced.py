"""E07-S01. Fixed six-vertex equivalence test, no holdout path."""
from functools import lru_cache
import gzip
import io
from itertools import combinations, permutations
import json
import os
import platform
import subprocess
import sys
import time

import numpy as np

from e02.census import BIN,parse
from e02.run import digest
from e03.analysis import STARTS
from e04.analysis import evaluate
from e04.operators import inspect,payload
from e04.run import prepare
from . import rehearsal as full
from .batch import inspect_cell,publish,stage,supervise
from .contrast import paired_response
from .rehearsal import HERE,KEYS,NAMES
from .scale import fixed_graphs

OUT = HERE/"E07-S01"


@lru_cache(None)
def dimensions():
    # Independent cycle count, without using native block assignments.
    edges = list(combinations(range(6),2))
    group = []
    for p in permutations(range(6)):
        image = [1<<edges.index(tuple(sorted((p[i],p[j])))) for i,j in edges]
        group.append((image,fixed_graphs(6,p)))
    result = []
    for s in STARTS:
        mask = s["mask"]
        fixes = [f for image,f in group if
                 sum(bit for j,bit in enumerate(image) if mask>>j & 1)==mask]
        if len(fixes)*s["size"]!=720 or sum(fixes)%len(fixes):
            raise ValueError("stabilizer count")
        result.append((len(fixes),sum(fixes)//len(fixes)))
    if sum(d for _,d in result)!=36759:
        raise ValueError("pair count")
    return tuple(result)


def decode(data,i):
    rows = data.splitlines(keepends=True)
    if len(rows)!=323:
        raise ValueError("trajectory length")
    group,size = dimensions()[i]
    order,dimension,intertwining,hermitian = map(float,rows[-1].split())
    if ((order,dimension)!=(group,size) or not 0<=intertwining<=1e-12
            or not 0<=hermitian<=1e-12):
        raise ValueError("operator diagnostics")
    raw = b"".join(rows[:-1])
    full.validate(raw,i,block=size)
    return raw,dict(order=group,dimension=size,intertwining=intertwining,hermitian=hermitian)


def audit(names):
    sources,details = {},{}
    for name in names:
        chunks = []
        for i in range(21):
            key = f"{name}-{i:02}"
            if inspect_cell(OUT,key)["status"]!="COMPLETE":
                raise ValueError(key)
            data = gzip.decompress((OUT/key/"raw.gz").read_bytes())
            chunk,details[key] = decode(data,i)
            chunks.append(chunk)
        sources[name] = gzip.compress(b"".join(chunks),mtime=0)
    def source(name):
        return io.BytesIO(sources[name])
    result = evaluate(names,source=source,expected_blocks=[d for _,d in dimensions()])
    if result["errors"]:
        raise ValueError(result["errors"])
    for name in names:
        with gzip.open(source(name),"rt") as f,gzip.open(full.source(name),"rt") as g:
            x,t = parse(f,21)
            y,u = parse(g,21)
        for i in range(21):
            err = dict(mass=float(abs(x[i,:,3:]-y[i,:,3:]).max()),
                       mean=float(abs(t[i,3]-u[i,3])))
            if max(err.values())>1e-10:
                raise ValueError((name,i,err))
            details[f"{name}-{i:02}"].update(err)
    result["checks"] = details
    if "quarter" in names:
        sizes = {s["mask"]:s["size"] for s in STARTS}
        means = [dict(zip(sizes,result["arms"][name]["mean_lcc"],strict=True))
                 for name in ("zero","quarter")]
        r = paired_response(sizes,*means,starts=21,dimension=5005)
        old = json.loads((full.OUT/"measurements.json").read_text())["response"]
        if r["decision"]!=old["decision"] or abs(r["rms"]-old["rms"])>1e-10:
            raise ValueError("contrast mismatch")
        result["response"] = r
    return result


def worker(deadline):
    mapping = prepare()
    dimensions()
    publish(OUT/"operators.json",inspect())
    for names in (NAMES[:2],NAMES[2:]):
        jobs = [(f"{n}-{i:02}",[BIN,"--reduced"],payload(n,6,STARTS,f"{i}\n"+mapping).encode(),
                 lambda data,index=i:decode(data,index)) for i in range(21) for n in names]
        stage(OUT,jobs,deadline,4)
        checked = audit(NAMES if "quarter" in names else names)
        print("Audited",names,flush=True)
    publish(OUT/"measurements.json",checked)


def inputs():
    return dict(reference=digest(full.OUT/"sha256.json"),protocol=digest(HERE/"REDUCTION.md"),
                settings=digest(HERE/"confirmation.json"))


def hashes():
    return {str(p.relative_to(OUT)):digest(p) for p in OUT.rglob("*")
            if p.is_file() and p!=OUT/"sha256.json"}


def inventory():
    return {k:inspect_cell(OUT,k) for k in KEYS}


def run():
    if subprocess.check_output(["git","status","--porcelain"]):
        raise RuntimeError("require clean checkout")
    full.verify()
    cap = min(4096*2**20,int(.4*os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")))
    record = dict(status="INCOMPLETE",inputs=inputs(),binary=digest(BIN),system=platform.system(),
                  arch=platform.machine(),cap=cap,estimate=1536*2**20,
                  revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip())
    OUT.mkdir(exist_ok=False)
    start = time.monotonic()
    try:
        if cap<record["estimate"]:
            record["status"]="RESOURCE_LIMIT"
        else:
            record["status"]=supervise([sys.executable,"-u","-m","e07.reduced","--worker",
                                        str(start+1800)],OUT/"run.log",start+1800)
    finally:
        record["seconds"]=time.monotonic()-start
        record["cells"]=inventory()
        if record["status"]=="PASS" and (not (OUT/"measurements.json").exists()
                or any(c["status"]!="COMPLETE" for c in record["cells"].values())):
            record["status"]="BLOCKED"
        publish(OUT/"summary.json",record)
        publish(OUT/"sha256.json",hashes())
        print(record["status"])


def verify():
    full.verify()
    record = json.loads((OUT/"summary.json").read_text())
    if (hashes()!=json.loads((OUT/"sha256.json").read_text()) or record["inputs"]!=inputs()
            or record["cells"]!=inventory()):
        raise ValueError("archive mismatch")
    if record["status"]=="PASS" and audit(NAMES)!=json.loads((OUT/"measurements.json").read_text()):
        raise ValueError("audit mismatch")
    print("Verified E07-S01",record["status"])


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
