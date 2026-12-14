"""One-shot subprocess cells with durable evidence and read-only recovery."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
import os
import signal
import subprocess
import time

from e02.run import digest


def publish(path, record):
    # Publish only a complete JSON document. Never replace a prior checkpoint.
    temp = path.with_suffix(".pending")
    with temp.open("x") as f:
        json.dump(record,f,indent=2,allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.link(temp,path)
    temp.unlink()


def inspect_cell(folder,key):
    directory = folder/key
    if not directory.exists():
        return dict(status="UNSTARTED")
    result = directory/"result.json"
    if not result.exists():
        return dict(status="INTERRUPTED")
    record = json.loads(result.read_text())
    if record["key"]!=key or record["sha256"]!=digest(directory/"raw.gz"):
        raise ValueError(f"invalid checkpoint {key}")
    return record


def cell(folder,key,command,payload,deadline,check):
    if time.monotonic()>=deadline:
        return
    directory = folder/key
    directory.mkdir()
    start = time.monotonic()
    status,reason = "COMPLETE",""
    stream = directory/"stdout"
    try:
        with stream.open("xb") as f:
            p = subprocess.run(command,input=payload,stdout=f,stderr=subprocess.PIPE,
                               timeout=max(0,deadline-time.monotonic()))
        if p.returncode:
            status,reason = "WORKER_FAIL",f"{p.returncode}: {p.stderr.decode(errors='replace')}"
        else:
            check(stream.read_bytes())
    except subprocess.TimeoutExpired:
        status,reason = "RESOURCE_LIMIT","worker timeout"
    except Exception as exc:
        status,reason = "INVALID",repr(exc)
    archive = directory/"raw.gz"
    with archive.open("xb") as f:
        f.write(gzip.compress(stream.read_bytes(),compresslevel=5,mtime=0))
        f.flush()
        os.fsync(f.fileno())
    publish(directory/"result.json",dict(key=key,status=status,reason=reason,
            sha256=digest(archive),seconds=time.monotonic()-start))
    stream.unlink()


def stage(folder,jobs,deadline,workers):
    # Drain already running cells after a failure. Do not submit a replacement.
    with ThreadPoolExecutor(workers) as pool:
        for offset in range(0,len(jobs),workers):
            wave = jobs[offset:offset+workers]
            futures = [pool.submit(cell,folder,k,cmd,data,deadline,check)
                       for k,cmd,data,check in wave]
            for f in futures:
                f.result()
            states = [inspect_cell(folder,j[0])["status"] for j in wave]
            if any(s in ("RESOURCE_LIMIT","UNSTARTED") for s in states):
                raise TimeoutError("shared deadline")
            if any(s!="COMPLETE" for s in states):
                raise RuntimeError("failed cell")


def supervise(command,log,deadline):
    """Enforce wall time across setup, workers, and analysis on POSIX."""
    with log.open("xb") as f:
        with subprocess.Popen(command,start_new_session=True,stdout=f,stderr=subprocess.STDOUT) as p:
            try:
                code = p.wait(timeout=max(0,deadline-time.monotonic()))
            except subprocess.TimeoutExpired:
                os.killpg(p.pid,signal.SIGKILL)
                p.wait()
                return "RESOURCE_LIMIT"
            if code:
                # A crashed controller may have left native children.
                try:
                    os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError:
                    pass
                return "RESOURCE_LIMIT" if code==124 else "BLOCKED"
            return "PASS"
