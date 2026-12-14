# E05-A01 · NUMERICAL_FAIL

[Registration](REANALYSIS.md) · [Protocol](PROTOCOL.md) · [Manifest](manifest.json) · [Numerical record](E05-A01/summary.json) · [Stored kernels](E05-A01/kernels.npz)

Exploratory analysis of [E05-001](E05-001), which remains incomplete. No new trajectories.

**The scientific comparison is blocked.** All three failures came from the population check. No primary or secondary contrast was released.

## Post-run diagnosis

In [compute.py](compute.py), `gate(label,a)` compared the raw weighted mean with 1e-8. The subsequent call also tested the absolute deviation from 136/143 as specified, but the first call had already recorded a failure.

The last two columns independently recompute the mean from the 21 stored start averages and integer labeling counts, then take the absolute deviation. All values are fractions.

| Arm | Value flagged | Recomputed mean | Absolute deviation |
|---|---:|---:|---:|
| γ = 0.1 | 0.9510489510489516 | 0.9510489510489516 | 5.55e-16 |
| γ = 1 | 0.9510489510489497 | 0.9510489510489494 | 1.67e-15 |
| γ = 10 | 0.9510489510489618 | 0.9510489510489618 | 1.08e-14 |

The diagnostic leaves the archived decision unchanged. A future registration should give the residual a distinct field name and test the complete decision path on synthetic inputs before evaluating data.
