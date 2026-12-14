"""Arithmetic after operator, trajectory and completeness audits. No launch path."""
import json
import math
from pathlib import Path

SETTINGS = json.loads(Path(__file__).with_name("confirmation.json").read_text())


def paired_response(sizes, zero, quarter, *, starts, dimension):
    if (len(sizes)!=starts or set(zero)!=set(sizes) or set(quarter)!=set(sizes)
            or any(type(x) is not int or x<=0 for x in sizes.values())
            or sum(sizes.values())!=dimension):
        raise ValueError("incomplete or inconsistent census")
    rows = []
    for mask,size in sorted(sizes.items()):
        a,b = zero[mask],quarter[mask]
        if not (0<=a<=1 and 0<=b<=1):
            raise ValueError("invalid mean")
        delta = b-a
        rows.append(dict(mask=mask,size=size,delta=delta,contribution=size*delta**2/dimension))
    signed = math.fsum(row["size"]*row["delta"] for row in rows)/dimension
    if abs(signed)>SETTINGS["signed"]:
        raise ValueError("uniform signed null failed")
    rms = math.sqrt(math.fsum(row["contribution"] for row in rows))
    margin = SETTINGS["allowance"]
    threshold = SETTINGS["threshold"]
    lo,hi = max(0.,rms-margin),rms+margin
    decision = "above" if lo>threshold else "below" if hi<threshold else "unresolved"
    return dict(rows=rows,rms=rms,signed=signed,interval=[lo,hi],decision=decision)
