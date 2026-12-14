"""E05-A02. Recompute from E05-001 and require agreement with E05-A01."""
import json
import subprocess
import sys
import time

from .reanalysis import DEST as PRIOR, HERE, M, SOURCE, compute, digest, inventory, save, validate

DEST = HERE/"E05-A02"
PARENT = "eebf07f1bec8b8552753e484268fc64f94cd4f32def21ae009d26be0cb018dfc"


def inputs():
    validate()
    if digest(PRIOR/"sha256.json")!=PARENT or inventory(PRIOR)!=json.loads((PRIOR/"sha256.json").read_text()):
        raise ValueError("A01 inventory mismatch")


def evaluate():
    prior = json.loads((PRIOR/"measurements.json").read_text())
    result = compute(destination=PRIOR,corrected=True)
    for key in ("means","activity","classical","pair_dimension"):
        if result[key]!=prior[key]:
            raise ValueError(f"A01 mismatch in {key}")
    return result


def run():
    inputs()
    if subprocess.check_output(["git","status","--porcelain"]):
        raise RuntimeError("require clean checkout")
    record = dict(status="INCOMPLETE",source=SOURCE,parent=PARENT,
                  revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip())
    DEST.mkdir(exist_ok=False)
    start = time.monotonic()
    try:
        with (DEST/"analysis.log").open("x") as log:
            subprocess.run([sys.executable,"-u","-m","e05.corrected","--worker"],stdout=log,
                           stderr=subprocess.STDOUT,timeout=M["seconds"],check=True)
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
    inputs()
    record = json.loads((DEST/"summary.json").read_text())
    if (inventory(DEST)!=json.loads((DEST/"sha256.json").read_text())
            or record["parent"]!=PARENT or record["source"]!=SOURCE):
        raise ValueError("A02 inventory or source mismatch")
    if record["status"] in ("PASS","NUMERICAL_FAIL"):
        saved = json.loads((DEST/"measurements.json").read_text())
        replay = evaluate()
        if any(record[k]!=v for k,v in saved.items()):
            raise ValueError("summary mismatch")
        for key in ("status","errors","contrasts","means","activity","classical","pair_dimension"):
            if replay[key]!=saved[key]:
                raise ValueError(key)
    print("Verified E05-A02",record["status"])


if __name__=="__main__":
    if sys.argv[1:]==["--run"]:
        run()
    elif sys.argv[1:]==["--verify"]:
        verify()
    elif sys.argv[1:]==["--worker"] and DEST.exists() and not (DEST/"summary.json").exists():
        save(DEST/"measurements.json",evaluate())
    else:
        raise SystemExit("use --run or --verify")
