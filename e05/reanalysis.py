"""Separate, one-shot analysis of the incomplete run's archived kernels."""
import json
import os
import subprocess
import sys
import time

from .run import OUT, HERE, M, digest, save, preflight, compute

DEST = HERE/"E05-A01"
SOURCE = "fcbc2ddae134104167845bb4f8489e29c09420032072ff1fb24f4ea9dff4cc63"


def inventory(folder):
    return {p.name:digest(p) for p in folder.iterdir() if p.name!="sha256.json"}


def validate():
    preflight()
    if digest(OUT/"sha256.json")!=SOURCE or inventory(OUT)!=json.loads((OUT/"sha256.json").read_text()):
        raise ValueError("source mismatch")
    env = json.loads((OUT/"environment.json").read_text())
    if digest(HERE/"manifest.json")!=env["manifest"]:
        raise ValueError("changed protocol")
    if 2048*2**20>min(.4*os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE"),M["memory_mib"]*2**20):
        raise MemoryError("preflight")


def analyze():
    validate()
    if subprocess.check_output(["git","status","--porcelain"]):
        raise RuntimeError("require clean checkout")
    revision = subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    DEST.mkdir(exist_ok=False)
    start = time.monotonic()
    record = dict(status="INCOMPLETE",revision=revision,source=SOURCE)
    try:
        with (DEST/"analysis.log").open("x") as f:
            subprocess.run([sys.executable,"-u","-m","e05.reanalysis","--worker"],
                           stdout=f,stderr=subprocess.STDOUT,timeout=M["seconds"],check=True)
        record.update(json.loads((DEST/"measurements.json").read_text()))
    except subprocess.TimeoutExpired:
        record.update(status="RESOURCE_LIMIT",reason="deadline")
    except Exception as exc:
        record.update(status="BLOCKED",reason=str(exc))
        raise
    finally:
        record.update(resources=dict(seconds=time.monotonic()-start))
        save(DEST/"summary.json",record)
        save(DEST/"sha256.json",inventory(DEST))
        print(record["status"])


def verify():
    validate()
    if inventory(DEST)!=json.loads((DEST/"sha256.json").read_text()):
        raise ValueError("changed inventory")
    record = json.loads((DEST/"summary.json").read_text())
    if record["source"]!=SOURCE:
        raise ValueError("changed source")
    if (DEST/"measurements.json").exists():
        replay = compute(destination=DEST)
        for key in ("status","errors","means","activity","contrasts","pair_dimension"):
            if replay[key]!=record[key]:
                raise ValueError(key)
    print("Verified E05-A01",record["status"])


if __name__=="__main__":
    if sys.argv[1:]==["--run"]:
        analyze()
    elif sys.argv[1:]==["--verify"]:
        verify()
    elif sys.argv[1:]==["--worker"] and DEST.exists() and not (DEST/"summary.json").exists():
        save(DEST/"measurements.json",compute(write=True,destination=DEST))
    else:
        raise SystemExit("use --run or --verify")
