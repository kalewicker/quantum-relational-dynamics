"""E07-R01. Only the E04 development sector can be executed here."""
import gzip
import io
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from e02.census import BIN,parse
from e02.run import digest
from e03.analysis import STARTS
from e04.analysis import evaluate,raw
from e04.operators import OUT as OLD,inspect,payload
from e04.run import prepare,verify as parent
from .batch import inspect_cell,publish,stage,supervise
from .contrast import paired_response
from .preflight import HERE,OUT as SCREEN

OUT = HERE/"E07-R01"
NAMES = ("zero","gauge","quarter")
KEYS = [f"{name}-{i:02}" for name in NAMES for i in range(21)]


def validate(data,i,*,block=5005):
    rows = data.splitlines()
    if len(rows)!=322 or any(len(row.split())!=24 for row in rows[:-1]) or len(rows[-1].split())!=5:
        raise ValueError("trajectory shape")
    x = np.loadtxt(rows[:-1])
    tail = np.array(rows[-1].split(),float)
    if (not np.isfinite(x).all() or not np.isfinite(tail).all()
            or not np.array_equal(x[:,0],np.arange(321)) or tail[0]!=block
            or not 40<=tail[1]<=320 or tail[1]%1 or not 0<=tail[2]<=1.01e-10
            or not 0<=tail[3]<=1 or not 0<=tail[4]<=1e-7
            or abs(x[:,1]).max()>1e-9 or abs(x[:,2]).max()>1e-8
            or x[:,3:].min()<0 or abs(x[:,3:].sum(axis=1)-1).max()>3e-9
            or abs(x[0,3:]-np.eye(21)[i]).max()>1e-12):
        raise ValueError("cell diagnostics")


def checkpoint_inventory():
    return {k:inspect_cell(OUT,k) for k in KEYS}


def source(name):
    buf = io.BytesIO()
    for i in range(21):
        k = f"{name}-{i:02}"
        if inspect_cell(OUT,k)["status"]!="COMPLETE":
            raise ValueError(k)
        buf.write((OUT/k/"raw.gz").read_bytes())
    buf.seek(0)
    return buf


def audit(names):
    result = evaluate(names,source=source)
    if result["errors"]:
        raise ValueError(result["errors"])
    for name in names:
        with gzip.open(source(name),"rt") as f, gzip.open(raw(name),"rt") as ref:
            data,tail = parse(f,21)
            old,previous = parse(ref,21)
        if not np.isfinite(tail).all():
            raise ValueError("nonfinite tail")
        difference = float(max(abs(data-old).max(),abs(tail-previous).max()))
        if difference>1e-10:
            raise ValueError(f"archive mismatch {name}")
        result["arms"][name]["archive_error"] = difference
    if "quarter" in names:
        sizes = {s["mask"]:s["size"] for s in STARTS}
        means = [dict(zip(sizes,result["arms"][n]["mean_lcc"],strict=True))
                 for n in ("zero","quarter")]
        result["response"] = paired_response(sizes,*means,starts=21,dimension=5005)
        previous = json.loads((OLD/"summary.json").read_text())["contrasts"]["quarter"]
        if (result["response"]["decision"]!=previous["decision"]
                or abs(result["response"]["rms"]-previous["rms"])>1e-10):
            raise ValueError("decision mismatch")
    return result


def worker(deadline):
    mapping = prepare()
    publish(OUT/"operators.json",inspect())
    for names in (NAMES[:2],NAMES[2:]):
        jobs = [(f"{n}-{i:02}",[BIN,"--cell"],payload(n,6,STARTS,f"{i}\n"+mapping).encode(),
                 lambda data,index=i:validate(data,index)) for i in range(21) for n in names]
        stage(OUT,jobs,deadline,4)
        checked = audit(NAMES if "quarter" in names else names)
        print("Audited",names,flush=True)
    publish(OUT/"measurements.json",checked)


def inputs():
    return {p.name+":"+p.parent.name:digest(p) for p in
            (OLD/"sha256.json",SCREEN/"sha256.json",HERE/"confirmation.json",HERE/"REHEARSAL.md")}


def hashes():
    return {str(p.relative_to(OUT)):digest(p) for p in OUT.rglob("*")
            if p.is_file() and p!=OUT/"sha256.json"}


def run():
    if subprocess.check_output(["git","status","--porcelain"]):
        raise RuntimeError("require clean checkout")
    revision = subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    cap = min(4096*2**20,int(.4*os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")))
    record = dict(status="INCOMPLETE",revision=revision,inputs=inputs(),binary=digest(BIN),
                  system=platform.system(),arch=platform.machine(),cap=cap,estimate=1536*2**20)
    OUT.mkdir(exist_ok=False)
    start = time.monotonic()
    try:
        if cap<record["estimate"]:
            record["status"]="RESOURCE_LIMIT"
        else:
            record["status"]=supervise([sys.executable,"-u","-m","e07.rehearsal","--worker",
                                        str(start+1800)],OUT/"run.log",start+1800)
    finally:
        record["seconds"]=time.monotonic()-start
        record["cells"]=checkpoint_inventory()
        if record["status"]=="PASS" and (not (OUT/"measurements.json").exists()
                or any(c["status"]!="COMPLETE" for c in record["cells"].values())):
            record["status"]="BLOCKED"
        publish(OUT/"summary.json",record)
        publish(OUT/"sha256.json",hashes())
        print(record["status"])


def verify():
    parent()
    record = json.loads((OUT/"summary.json").read_text())
    if (hashes()!=json.loads((OUT/"sha256.json").read_text()) or record["inputs"]!=inputs()
            or record["cells"]!=checkpoint_inventory()):
        raise ValueError("archive mismatch")
    if record["status"]=="PASS":
        if audit(NAMES)!=json.loads((OUT/"measurements.json").read_text()):
            raise ValueError("audit mismatch")
    print("Verified E07-R01",record["status"])


if __name__=="__main__":
    if sys.argv[1:]==["--run"]:
        run()
    elif sys.argv[1:]==["--verify"]:
        verify()
    elif sys.argv[1:]==["--inventory"]:
        print(json.dumps(checkpoint_inventory(),indent=2))
    elif len(sys.argv)==3 and sys.argv[1]=="--worker" and (OUT/"run.log").exists() and not (OUT/"summary.json").exists():
        try:
            worker(float(sys.argv[2]))
        except TimeoutError:
            sys.exit(124)
    else:
        raise SystemExit("use --run, --verify or --inventory")
