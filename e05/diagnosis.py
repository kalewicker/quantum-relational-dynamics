"""Read-only diagnostic for E05-A01. Never adjudicates a scientific contrast."""
import math

from e03.analysis import STARTS


def population_check(means):
    if len(means)!=len(STARTS) or not all(map(math.isfinite,means)):
        raise ValueError("require one finite fraction per start")
    total = sum(s["size"] for s in STARTS)
    observed = math.fsum(s["size"]*x for s,x in zip(STARTS,means,strict=True))/total
    residual = abs(observed-136/143)
    return observed,residual,residual<=1e-8
