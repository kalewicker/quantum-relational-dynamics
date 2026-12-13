"""Atomic, immutable checkpoint files for the small native-state bridge."""
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile

import numpy as np


def _encode(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()


def _header(model, basis, dimension, time):
    if not model or not basis or not math.isfinite(time) or not 1 <= dimension <= 5005:
        raise ValueError("invalid checkpoint metadata")
    return _encode(dict(version=1, dtype="<c16", dimension=dimension, time=float(time),
                        model=hashlib.sha256(_encode(model)).hexdigest(),
                        basis=hashlib.sha256(_encode(basis)).hexdigest())) + b"\n"


def save(path, state, time, *, model, basis):
    path = Path(path)
    x = np.asarray(state, dtype="<c16")
    if x.ndim != 1 or not np.isfinite(x).all():
        raise ValueError("invalid checkpoint vector")
    body = _header(model, basis, x.size, time) + x.tobytes()
    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream as out:
            out.write(body)
            out.write(hashlib.sha256(body).digest())
            out.flush()
            os.fsync(out.fileno())
        # Same-directory hard link publishes atomically and cannot replace a prior run.
        os.link(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def load(path, *, model, basis, dimension):
    with Path(path).open("rb") as f:
        data = f.read(5005*16+1024)
        if f.read(1):
            raise ValueError("oversize checkpoint")
    body = data[:-32]
    if hashlib.sha256(body).digest() != data[-32:]:
        raise ValueError("checkpoint checksum mismatch")
    header, payload = body.split(b"\n", 1)
    time = json.loads(header)["time"]
    if header+b"\n" != _header(model, basis, dimension, time) or len(payload) != dimension*16:
        raise ValueError("incompatible checkpoint")
    x = np.frombuffer(payload, dtype="<c16").copy()
    if not np.isfinite(x).all():
        raise ValueError("nonfinite checkpoint")
    return time, x
