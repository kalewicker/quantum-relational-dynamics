"""Derive human-readable E03 tables from the sealed record. No trajectory calls."""
import json

from .analysis import M, STARTS
from .design import HERE, OUT
from .run import verify


def render(summary):
    if summary["status"]!="PASS" or summary["errors"]:
        raise ValueError("incomplete census")
    c = summary["contrasts"]
    arms = summary["arms"]
    primary = c["L-degree"]
    count = sum(x["completed"] for x in summary["log"].values())
    lines = [
        "# E03-001 · Structural bias census", "",
        "[Frozen design](PROTOCOL.md) · [All signed differences and squared contributions]"
        "(E03-001/summary.json) · [Raw records](E03-001) · [Reused baselines](../e02/E02-001)", "",
        f"All {count} new trajectories and 84 archived controls passed. "
        f"Native execution and checks took {summary['resources']['seconds']:.1f} seconds. "
        "Each comparison covers the same 21 labeled representatives, weighted by orbit size out of 5,005.", "",
        "## Primary contrast", "",
        "Under mixed Laplacian kinetics, increasing the degree coefficient from zero to 0.5 "
        f"changed the time-averaged largest-component fraction by **{100*primary['rms']:.4f} percentage "
        f"points RMS**, {primary['decision']} the 0.1-point pilot threshold. "
        f"The signed mean was {100*primary['signed']:.2e} points. "
        "The RMS measures conditional movement in either direction. "
        "The weighted population average stays fixed under this preparation.", "",
        "Initial components are in vertices. Averages over times 10–20 are percentages. "
        "Changes are percentage points. The last column gives each orbit’s share of the "
        "total weighted squared response.", "",
        "| Orbit | Edge mask | Labelings | Largest at start | Degree 0 | Degree 0.5 | Change | Share |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for i,r in enumerate(STARTS):
        before,after = [100*arms["L-"+key]["mean_lcc"][i] for key in ("base","degree")]
        share = 100*primary["contributions"][i]/primary["rms"]**2 if primary["rms"] else 0
        lines.append(f"| {i} | {r['mask']} | {r['size']} | {r['largest']} | {before:.4f} "
                     f"| {after:.4f} | {after-before:+.4f} | {share:.2f}% |")
    lines += ["","## All registered comparisons", "",
              "Every entry is an RMS in percentage points. A denotes adjacency, L Laplacian. "
              "Signs on motif terms refer to coefficients in the energy. The signed response for "
              "each individual orbit is in the full summary. The decision allowance is 0.00001 "
              "percentage points. No significance tests or configuration ranking were used.", ""]

    def cell(key):
        v = c[key]
        return f"{100*v['rms']:.4f} ({v['decision']})"

    def pair(label,key):
        lines.append(f"| {label} | {cell('A-'+key)} | {cell('L-'+key)} |")

    lines += ["### Change one factor from the zero-potential mixed baseline", "",
              "| Intervention | A | L |","|---|---:|---:|"]
    for key,label in [("j0","Switch weight 0"),("j1","Switch weight 1"),
                      ("degree","Degree 0.5"),("strong","Degree 2"),
                      ("trianglem","Triangle −0.5"),("trianglep","Triangle +0.5"),
                      ("squarem","Square −0.5"),("squarep","Square +0.5")]:
        pair(label,key)
    lines += ["","### Motifs at fixed degree coefficient 0.5", "",
              "Each total compares a cell with the zero-motif center. The corner interaction "
              "subtracts both single-motif responses from the joint response per orbit before "
              "computing RMS. It describes nonadditivity of the observable under evolution.", "",
              "| Triangle | Square | Total A | Total L | Interaction A | Interaction L |",
              "|---:|---:|---:|---:|---:|---:|"]
    signs = dict(m="−0.5",z="0",p="+0.5")
    for a in signs:
        for b in signs:
            if a+b=="zz":
                continue
            row = [signs[a],signs[b]]
            for kind in ("grid","interaction"):
                for k in "AL":
                    key = k+"-"+kind+a+b
                    row.append(cell(key) if key in c else "—")
            lines.append("| "+" | ".join(row)+" |")
    lines += ["","### Laplacian minus adjacency with no motifs", "",
              "| Degree coefficient | RMS |","|---:|---:|"]
    for label,key in [(0,"base"),(0.5,"degree"),(2,"strong")]:
        lines.append(f"| {label} | {cell('L-A-'+key)} |")

    lines += ["", "## Audit", "",
              "Discrepancies below are absolute fractions. Each grid column compares trapezoidal "
              "and projected spectral averages. The dense check covers only the two-triangle "
              "start, with 109 groups under the permutations fixing that start. It compares all "
              "321 samples across all 21 destinations and the integrated connectivity observable. "
              "The same team ran both implementations.", "",
              "| Arm | 81 | 161 | 321 | Norm | Reversal | Population | Dense mass | Dense mean |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key in M["arms"]:
        arm = arms[key]
        check = summary["audit"][key]
        values = arm["grid_errors"]+[arm["metrics"][k] for k in ("norm","reverse","population")]
        values += [check["mass"],check["mean"]]
        lines.append(f"| {key} | "+" | ".join(f"{x:.3g}" for x in values)+" |")
    lines += ["", "All arms use real, zero-flux Hamiltonians in one finite sector. "
              "The census cannot establish a preferred geometry, a coherence advantage or generalization. "
              "The next comparison remains the preselected E04 phase pair in the plan.", ""]
    return "\n".join(lines)


if __name__=="__main__":
    verify()
    (HERE/"results.md").write_text(render(json.loads((OUT/"summary.json").read_text())))
