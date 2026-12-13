"""Render the registered measurements without replacing or extending the run."""
import json
from e02.run import OUT, M, digest, HERE, verify
from e02.audit import audit


def table():
    verify()
    starts = json.loads((OUT/"starts.json").read_text())
    env = json.loads((OUT/"environment.json").read_text())
    if env["manifest"] != digest(HERE/"manifest.json"):
        raise ValueError("changed manifest")
    s = json.loads((OUT/"summary.json").read_text())
    report = [f"# {M['id']} · {s['status']}", "",
              f"Frozen at `{env['revision']}`. [Protocol](PROTOCOL.md) · "
              "[Raw records](E02-001) · [Full precision summary](E02-001/summary.json)", ""]
    if s['failures']:
        return "\n".join(report+["Blocked on "+", ".join(s["failures"])+"\n"])
    cross = audit()
    report += ["## Registered contrast", "",
               "Time-averaged largest-component fraction, t = 10–20. Each difference is "
               "Laplacian minus adjacency. Values below are percentage points. "
               "The threshold is 0.1 percentage points. The mixed arm is primary.", "",
               "| Rule | Weighted RMS | Weighted signed mean | Threshold decision |",
               "|---|---:|---:|---|"]
    for name,r in s["contrasts"].items():
        report.append(f"| {name} | {100*r['rms']:.6f} | {100*r['weighted_delta']:.2e} | {r['decision']} |")
    report += ["","## Census by initial orbit", "",
               "Mask uses lexicographic edge bits. Size is the number of labelings. "
               "Initial is the largest component in vertices. R2 block is the reachable "
               "labeled count under switches. Both mixed means are percentages. "
               "The three differences are percentage points.", "",
               "| ID | Mask | Size | Initial | R2 block | Mixed A | Mixed L | R1 Δ | R2 Δ | Mixed Δ |",
               "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for i,r in enumerate(starts):
        delta = [100*s["contrasts"][k]["delta"][i] for k in ("R1","R2","mixed")]
        means = [100*s["arms"]["mixed-"+k]["mean_lcc"][i] for k in ("A","L")]
        report.append(f"| {i} | {r['mask']} | {r['size']} | {r['largest']} | "
                      f"{s['arms']['R2-A']['block'][i]} | " +
                      " | ".join(f"{x:.5f}" for x in means+delta)+" |")
    report += ["", "## Numerical checks", "",
               "Worst absolute discrepancies in fraction units. Each grid column compares "
               "trapezoidal and projected spectral means over the same window.", "",
               "| Arm | 81 | 161 | 321 | Norm | Energy | Reversal | Population | Balance |",
               "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name,r in s["arms"].items():
        values = r["grid_errors"]+[r["metrics"][v] for v in ("norm","energy","reverse","population","balance")]
        report.append(f"| {name} | "+" | ".join(f"{x:.3g}" for x in values)+" |")
    report += ["", "## Separate dense check", "",
               f"For orbit {cross['start']} (two triangles), permutations fixing the start "
               f"leave {cross['dimension']} state groups. An independent edge-set construction "
               "and full diagonalization checked this single start in each arm. "
               "Maximum discrepancies cover all 321 observation times and 21 destination "
               "masses, plus the independently integrated primary observable.", "",
               "| Arm | Orbit mass | Integrated mean |","|---|---:|---:|"]
    for name,r in cross["errors"].items():
        report.append(f"| {name} | {r['max_mass']:.3g} | {r['mean']:.3g} |")
    return "\n".join(report)+"\n"


if __name__=="__main__":
    (HERE/"results.md").write_text(table())
