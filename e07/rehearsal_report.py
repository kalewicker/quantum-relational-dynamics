"""Summarize run evidence without rerunning any cells."""
from collections import Counter
import json
from statistics import mean

from .rehearsal import HERE, NAMES, OUT, SCREEN


def render():
    r = json.loads((OUT/"summary.json").read_text())
    counts = Counter(c["status"] for c in r["cells"].values())
    rows = [f"# E07-R01 · {r['status']}","",
            "[Rehearsal protocol](REHEARSAL.md) · [Checkpoints](E07-R01) · "
            "[Cell inventory](E07-R01/summary.json) · [Checksums](E07-R01/sha256.json)","",
            f"Registration `{r['revision'][:7]}` used the six-vertex development sector. "
            f"The supervised batch took {r['seconds']:.2f} seconds. "
            "The seven-vertex holdout remains closed.","",
            " | ".join(f"{value} {key}" for key,value in sorted(counts.items())),""]
    if r["status"]!="PASS":
        return "\n".join(rows+["Acceptance blocked.",""])
    result = json.loads((OUT/"measurements.json").read_text())
    rows += ["## Agreement with E04","",
             "The archive column covers each observation and all five final diagnostics. "
             "The two dense columns compare a separate spectral solution for the two-triangle "
             "start with the new trajectories. Errors are absolute in fraction units for "
             "probabilities and means.","",
             "| Arm | Cells | Mean seconds per cell | Max archive error | Dense probability error | Dense mean error |",
             "|---|---:|---:|---:|---:|---:|"]
    times = {}
    for name in NAMES:
        cells = [c["seconds"] for key,c in r["cells"].items() if key.startswith(name+"-")]
        times[name] = mean(cells)
        arm = result["arms"][name]
        m = arm["metrics"]
        rows.append(f"| {name} | {len(cells)} | {times[name]:.4f} | {arm['archive_error']:.3g} | "
                    f"{m['audit_mass']:.3g} | {m['audit_mean']:.3g} |")
    gauge = result["arms"]["gauge"]["metrics"]
    response = result["response"]
    screen = json.loads((SCREEN/"record.json").read_text())["analysis"]["forecast"]
    multiplier = screen["waves"]*max(screen["factors"].values())*1.25
    projected = multiplier*max(times["zero"],times["quarter"])
    rows += ["",f"The largest pure-gauge discrepancy was {gauge['gauge_mass']:.3g} for orbit "
             f"probabilities and {gauge['gauge_mean']:.3g} for integrated means. The paired "
             f"calculation reproduced the E04 RMS of {100*response['rms']:.6f} percentage points. "
             "This is a development replay using the same solver.","",
             "## Timing sensitivity","",
             f"The [original screen](results.md) assumed {screen['seconds_per_start']:.4f} seconds "
             f"per start. With the same scaling factor, {screen['waves']} waves and 25% allowance, "
             f"the two-hour budget breaks even at {7200/multiplier:.4f} seconds. Substituting the "
             f"slower mean of the two primary arms gives **{projected:,.0f} seconds**.","",
             "This post-run calculation does not change the frozen screen. Cell times include "
             "native setup, evolution and compression through the raw file flush. They omit "
             "wave waits, controller setup and final analysis. Per-cell rebuild cost, cache "
             "effects and adaptive subdivision may scale differently. A new end-to-end resource "
             "check is needed before launch.","",
             "## Recovery","",
             "Each cell directory contains its compressed output and a terminal record. "
             "Use `.venv/bin/python -m e07.rehearsal --inventory` to inspect checkpoints without "
             "executing trajectories. A directory without a published result counts as interrupted. "
             "Missing directories count as unstarted. A checksum mismatch stops inspection. "
             "There is no automatic resume.","",
             "Run `.venv/bin/python -m e07.rehearsal --verify` for archive and numerical replay.",""]
    return "\n".join(rows)


if __name__=="__main__":
    (HERE/"rehearsal-results.md").write_text(render())
