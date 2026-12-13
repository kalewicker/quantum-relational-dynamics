"""One-shot E01 validation and separate read-only score reconstruction."""
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
from math import prod, sqrt

import networkx as nx
import numpy as np
import scipy

from geometry.evaluator import measure
from geometry.references import generate

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "e01"
MANIFEST = json.loads((HERE/"manifest.json").read_text())
FILES = ["geometry/evaluator.py","geometry/references.py","e01/run.py",
         "e01/manifest.json","e01/PROTOCOL.md","uv.lock"]
OUT = HERE / MANIFEST["id"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cases():
    seed = MANIFEST["base_seed"]
    for family,sizes,count,target in MANIFEST["panels"]:
        for size in sizes:
            for _ in range(count):
                yield family,size,seed,target
                seed += 1


def interval(k,n):
    if n==1:
        return "fixed"
    z = 1.95996498454
    center = (k+z*z/2)/(n+z*z)
    half = z*sqrt(k*(n-k)/n+z*z/4)/(n+z*z)
    return f"{max(0,center-half):.1%}–{min(1,center+half):.1%}"


def score(rows):
    groups = {}
    for row,case in zip(rows,cases(),strict=True):
        family,size,seed,target = case
        if row["seed"]!=seed or row["n"]!=(prod(size) if isinstance(size,list) else size):
            raise ValueError("panel mismatch")
        groups.setdefault((family,row["n"],target),[]).append(row)
    table = ["| Family | N | Target | Count | Rate (95% Wilson) | Abstained | Decision |",
             "|---|---:|---|---:|---|---:|---|"]
    failed = False
    for (family,n,target),items in groups.items():
        total = len(items)
        unresolved = sum(r["status"]=="UNRESOLVED_SCALE" for r in items)
        if target=="abstain":
            k, ok = unresolved, unresolved==total
        elif isinstance(target,int):
            k = sum(r["dimension"]==target for r in items)
            ok = k*10>=9*total
        else:
            k = sum(r["dimension"] is not None for r in items)
            ok = k*20<=total
        decision = "diagnostic" if target=="diagnostic" else ("PASS" if ok else "FAIL")
        failed |= decision=="FAIL"
        table.append(f"| {family} | {n} | {target} | {k}/{total} | {k/total:.1%} "
                     f"({interval(k,total)}) | {unresolved} | {decision} |")
    status = "FAIL" if failed else "PASS"
    return (f"# E01-001 · {status}\n\nCount measures correct dimension for positives, abstention "
            "for tiny graphs and geometry calls for negative and diagnostic graphs. "
            "Rates are per family and size. Fixed shapes have no sampling interval.\n\n"
            +"\n".join(table)+"\n")


def run():
    frozen = json.loads((HERE/"freeze.json").read_text())
    if frozen != {f:digest(ROOT/f) for f in FILES}:
        raise ValueError("registration changed")
    rev = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    OUT.mkdir(exist_ok=False)
    meta = dict(revision=rev,python=platform.python_version(),numpy=np.__version__,
                scipy=scipy.__version__,networkx=nx.__version__,platform=platform.system(),
                arch=platform.machine(),planned=sum(1 for _ in cases()))
    (OUT/"environment.json").write_text(json.dumps(meta,indent=2)+"\n")
    raw = OUT/"graphs.jsonl"
    with raw.open("x") as f:
        for family,size,seed,_ in cases():
            g = generate(family,size,seed)
            row = measure(g)
            row["seed"] = seed
            row["graph_hash"] = hashlib.sha256(nx.to_graph6_bytes(g,header=False)).hexdigest()
            print(json.dumps(row,allow_nan=False,separators=(",",":")),file=f,flush=True)
    report = score(map(json.loads,raw.read_text().splitlines()))
    (OUT/"report.md").write_text(report)
    (OUT/"sha256.json").write_text(json.dumps({p.name:digest(p) for p in sorted(OUT.iterdir())},
                                               indent=2)+"\n")
    print(report)


if __name__=="__main__":
    if sys.argv[1:]==["--run"]:
        run()
    elif sys.argv[1:]==["--verify"]:
        for name,value in json.loads((OUT/"sha256.json").read_text()).items():
            if digest(OUT/name)!=value:
                raise ValueError(name)
        report = score(map(json.loads,(OUT/"graphs.jsonl").read_text().splitlines()))
        if report!=(OUT/"report.md").read_text():
            raise ValueError("report mismatch")
        print(report.splitlines()[0])
    else:
        raise SystemExit("specify --run or --verify")
