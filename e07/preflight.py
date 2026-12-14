"""E07-F01 synthetic benchmark and read-only arithmetic replay."""
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import platform
import resource
from statistics import median
import subprocess
import sys
import time

from e02.run import digest, save, OUT as E02
from e03.analysis import OUT as E03
from e04.run import verify as parent, OUT as E04
from .scale import workload, budget

HERE = Path(__file__).resolve().parent
OUT = HERE/"E07-F01"
BIN = Path("build/qrd-scale")
SOURCES = [E02/"benchmark.json",E03/"L-gridzm.json",E04/"quarter.json",
           HERE/"PROTOCOL.md",HERE/"confirmation.json"]


def sources():
    return {p.name:digest(p) for p in SOURCES}


def measure(size):
    result = subprocess.run([BIN],text=True,capture_output=True,check=True,timeout=60,
                            input=f"{size['dimension']} {size['synthetic_degree']}\n")
    return [list(map(float,line.split())) for line in result.stdout.splitlines()]


def estimate(cap,samples):
    sizes = [workload(n) for n in (6,7)]
    seconds = [json.loads(p.read_text())["seconds"] for p in SOURCES[1:3]]
    workers = budget(*sizes,seconds,[1],cap)["workers"]
    times = []
    for n in ("6","7"):
        if len(samples[n])!=workers:
            raise ValueError("worker count")
        timings = []
        for series in samples[n]:
            if len(series)!=4 or any(not all(math.isfinite(x) and x>0 for x in pair)
                                      or len(pair)!=2 for pair in series):
                raise ValueError("invalid benchmark")
            timings.append(median(row[0] for row in series[1:]))
        times.append(timings)
    ratios = [b/a for a,b in zip(*times,strict=True)] or [1]
    return dict(sizes=sizes,medians=times,archived_seconds=seconds,
                forecast=budget(*sizes,seconds,ratios,cap),holdout_started=False)


def run():
    parent()
    if subprocess.check_output(["git","status","--porcelain"]):
        raise RuntimeError("dirty tree")
    cap = min(4096*2**20,int(.4*os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")))
    small,large = workload(6),workload(7)
    workers = budget(small,large,[1],[1],cap)["workers"]
    start = time.monotonic()
    OUT.mkdir(exist_ok=False)
    record = dict(status="INCOMPLETE",cap=cap,samples={},sources=sources(),binary=digest(BIN),
                  revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                  arch=platform.machine(),system=platform.system())
    try:
        for n,size in [("6",small),("7",large)]:
            with ThreadPoolExecutor(max(1,workers)) as pool:
                record["samples"][n] = list(pool.map(measure,[size]*workers))
        record["analysis"]=estimate(cap,record["samples"])
        record["status"]=record["analysis"]["forecast"]["status"]
    finally:
        record.update(seconds=time.monotonic()-start,
                      max_child_rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
        save(OUT/"record.json",record)
        save(OUT/"sha256.json",{"record.json":digest(OUT/"record.json")})
        print(record["status"])


def verify():
    parent()
    r = json.loads((OUT/"record.json").read_text())
    if (json.loads((OUT/"sha256.json").read_text())!={"record.json":digest(OUT/"record.json")}
            or r["sources"]!=sources() or estimate(r["cap"],r["samples"])!=r["analysis"]
            or r["status"]!=r["analysis"]["forecast"]["status"]):
        raise ValueError("changed record")
    print("Verified E07-F01",r["status"])


if __name__=="__main__":
    if sys.argv[1:]==["--run"]:
        run()
    elif sys.argv[1:]==["--verify"]:
        verify()
    else:
        raise SystemExit("use --run or --verify")
