"""Read-only E07-S01 report."""
import json
from .reduced import HERE, OUT, STARTS, NAMES, full


def wave_costs(cells, order):
    waves = []
    for names in (NAMES[:2],NAMES[2:]):
        keys = [f"{arm}-{i:02}" for i in order for arm in names]
        waves.extend(max(cells[k]["seconds"] for k in keys[j:j+4]) for j in range(0,len(keys),4))
    return sum(waves)


def render():
    record = json.loads((OUT/"summary.json").read_text())
    rows = [f"# E07-S01 · {record['status']}","",
            "[Registration](REDUCTION.md) · [Numerical checks](E07-S01/measurements.json) · "
            "[Cell inventory](E07-S01/summary.json) · [Checksums](E07-S01/sha256.json)",""]
    if record["status"]!="PASS":
        return "\n".join(rows+["Equivalence blocked.",""])
    ref = json.loads((full.OUT/"summary.json").read_text())
    result = json.loads((OUT/"measurements.json").read_text())
    checks = result["checks"]
    cells = record["cells"]
    dims = [checks[f"zero-{i:02}"]["dimension"] for i in range(21)]
    rows += ["## Numerical equivalence","",
             "The six-vertex comparison used all 21 ordinary starts at zero phase, pure gauge "
             "and π/4. A permutation may group two labeled graphs only if it also fixes the "
             "chosen start. The start itself always occupies a single coordinate. Each block "
             "uses a normalized uniform vector over its members.","",
             "| Maximum absolute error | Observed | Limit |","|---|---:|---:|"]
    for label,key,limit in [("Operator identity HP = PB","intertwining","1e-12"),
                            ("Reduced Hermiticity","hermitian","1e-12"),
                            ("Destination probability","mass","1e-10"),
                            ("Integrated largest-component fraction","mean","1e-10")]:
        rows.append(f"| {label} | {max(c[key] for c in checks.values()):.3g} | {limit} |")
    rows += ["",f"The comparison covered {len(checks)*321*21:,} destination probabilities "
             f"and {len(checks)} integrated means. The reduced solver reproduced the "
             f"[full solver](rehearsal-results.md) RMS of {result['response']['rms']*100:.6f} "
             "percentage points. Both solvers share the full Hamiltonian and evolution routine. "
             "This is an engineering check on existing data.","","## Cost","",
             "| Quantity | Full R01 | Reduced S01 | Decrease |","|---|---:|---:|"]
    for label,a,b in [("Coordinates summed over starts per arm",5005*21,sum(dims)),
                      ("Sum of cell durations (s)",sum(c["seconds"] for c in ref["cells"].values()),
                       sum(c["seconds"] for c in cells.values())),
                      ("Supervised elapsed time (s)",ref["seconds"],record["seconds"])]:
        fmt = ",d" if isinstance(a,int) else ",.2f"
        rows.append(f"| {label} | {a:{fmt}} | {b:{fmt}} | {1-b/a:.1%} |")
    regular = wave_costs(cells,range(21))
    grouped = wave_costs(cells,sorted(range(21),key=lambda i:(-dims[i],i)))
    rows += ["","The two runs used the same four-worker schedule at different times. Each "
             "reduced cell still constructs the full sparse operator and checks every row. "
             "A wave waits for its slowest worker. For example, the two-triangle start has "
             "109 coordinates while the asymmetric start retains all 5,005.","",
             f"In a post-run scheduling calculation, summing the longest recorded cell in "
             f"each wave gives {regular:.2f} seconds in the original order. Sorting starts "
             f"by decreasing dimension within each stage gives {grouped:.2f} seconds if "
             "individual times remain fixed. This omits setup outside cells and possible "
             "changes to resource contention. The second schedule was not run.","",
             "## Per-start checks","",
             "Each row reports the worst error across the three arms. Order counts the "
             "vertex permutations fixing that start. Dimension counts reduced coordinates.","",
             "| Start | Mask | Order | Dimension | Probability error | Mean error |",
             "|---:|---:|---:|---:|---:|---:|"]
    for i,s in enumerate(STARTS):
        group = [checks[f"{arm}-{i:02}"] for arm in NAMES]
        rows.append(f"| {i} | {s['mask']} | {group[0]['order']} | {dims[i]} | "
                    f"{max(c['mass'] for c in group):.3g} | {max(c['mean'] for c in group):.3g} |")
    rows += ["",f"Frozen at `{record['revision'][:7]}`. Run `.venv/bin/python -m e07.reduced --verify` "
             "to check both archives. The F02 resource limit stands. All seven-vertex confirmation "
             "cells remain unstarted. A separate resource screen must account for the distribution "
             "of reduced dimensions, full operator construction, adaptive subdivision and wave waits.",""]
    return "\n".join(rows)


if __name__=="__main__":
    (HERE/"reduction-results.md").write_text(render())
