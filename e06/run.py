"""One bounded E06 pilot. Verification only reads registered records."""
import json
import os
import platform
import resource
import subprocess
import sys
import time

import numpy as np
import scipy

from e02.census import BIN
from e02.run import save,digest
from e04.run import verify as parent, OUT as OLD
from .analysis import ARMS,HERE,OUT,decide,measure,setup
from .spectrum import require


def hashes():
    return {p.name:digest(p) for p in OUT.iterdir() if p.name!="sha256.json"}


def sources():
    return dict(parent=digest(OLD/"sha256.json"),protocol=digest(HERE/"PROTOCOL.md"))


def worker():
    model = setup()
    for name in ARMS:
        print("START",name,flush=True)
        record = measure(name,*model)
        save(OUT/(name+".json"),record)
        print("COMPLETE",name,flush=True)


def run():
    parent()
    require(not subprocess.check_output(["git","status","--porcelain"]),"dirty checkout")
    cap = min(4096*2**20,int(.4*os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")))
    result = dict(status="INCOMPLETE",inputs=sources(),cap_bytes=cap,estimate_bytes=2048*2**20,
                  revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                  binary=digest(BIN),python=platform.python_version(),numpy=np.__version__,
                  scipy=scipy.__version__,system=platform.system(),arch=platform.machine())
    OUT.mkdir(exist_ok=False)
    start = time.monotonic()
    try:
        if result["estimate_bytes"]>cap:
            result["status"]="RESOURCE_LIMIT"
            return
        with (OUT/"analysis.log").open("x") as log:
            subprocess.run([sys.executable,"-u","-m","e06.run","--worker"],stdout=log,
                           stderr=subprocess.STDOUT,timeout=1800,check=True)
        result["contrast"]=decide({k:json.loads((OUT/(k+".json")).read_text()) for k in ARMS})
        result["status"]="PASS"
    except subprocess.TimeoutExpired:
        result["status"]="RESOURCE_LIMIT"
    except Exception as exc:
        result.update(status="BLOCKED",reason=str(exc))
        raise
    finally:
        log = (OUT/"analysis.log").read_text().splitlines() if (OUT/"analysis.log").exists() else []
        result["arms"]={k:"COMPLETE" if "COMPLETE "+k in log else
                        "INCOMPLETE" if "START "+k in log else "UNSTARTED" for k in ARMS}
        result.update(seconds=time.monotonic()-start,
                      max_child_rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
        save(OUT/"summary.json",result)
        save(OUT/"sha256.json",hashes())
        print(result["status"],result["arms"])


def verify():
    parent()
    r = json.loads((OUT/"summary.json").read_text())
    require(hashes()==json.loads((OUT/"sha256.json").read_text()) and sources()==r["inputs"],
            "inventory mismatch")
    if r["status"]=="PASS":
        model = setup()
        records = {}
        for k in ARMS:
            saved = json.loads((OUT/(k+".json")).read_text())
            new = measure(k,*model)
            for key in ("mass","mean","connected"):
                np.testing.assert_allclose(new[key],saved[key],rtol=0,atol=1e-9)
            for key in ("primary","alternate"):
                for field in ("rank","energy","gap"):
                    require(abs(new[key][field]-saved[key][field])<=1e-9,"spectrum changed")
            require(new["dynamics"]==saved["dynamics"],"changed census")
            records[k]=new
            print("Verified",k)
        result = decide(records)
        require(result["decision"]==r["contrast"]["decision"],"changed decision")
        for key in ("delta","interval","null_flux_delta"):
            np.testing.assert_allclose(result[key],r["contrast"][key],atol=1e-9,rtol=0)
    print("Verified E06-001",r["status"])


if __name__=="__main__":
    if sys.argv[1:]==["--run"]:
        run()
    elif sys.argv[1:]==["--verify"]:
        verify()
    elif sys.argv[1:]==["--worker"] and OUT.exists() and not (OUT/"summary.json").exists():
        worker()
    else:
        raise SystemExit("use --run or --verify")
