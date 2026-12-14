"""Render E07-F02 using archived outputs only."""
import json
from .wave import HERE,OUT,MIB


def render():
    record = json.loads((OUT/"summary.json").read_text())
    rows = [f"# E07-F02 · {record['status']}","",
            "[Registration](WAVE.md) · [Summary](E07-F02/summary.json) · "
            "[Checksums](E07-F02/sha256.json) · [Earlier estimate](results.md)","",
            f"Frozen at `{record['revision'][:7]}`. The seven-vertex holdout is closed. "
            "The four workers used shuffled circulant matrices with 116,280 rows and "
            "62 off-diagonal entries per row. No target graph or Hamiltonian was generated.",""]
    if record.get("execution")!="PASS":
        return "\n".join(rows+["The wave did not complete. No timing forecast is available.",""])
    seconds = record["seconds"]
    projected = record["projected_seconds"]
    original = json.loads((HERE/"E07-F01/record.json").read_text())["analysis"]["forecast"]
    audit = json.loads((OUT/"audit.json").read_text())
    cells = audit["rows"]
    unit = 1 if record["system"]=="Darwin" else 1024
    rows += ["## Budget decision","",
             "| Quantity | Measured or projected | Budget |",
             "|---|---:|---:|",
             f"| One supervised wave | {seconds:.2f} s | {7200/33/1.25:.2f} s with allowance |",
             f"| 33 waves before allowance | {33*seconds:,.0f} s | 7,200 s |",
             f"| 33 waves with 25% allowance | {projected:,.0f} s ({projected/3600:.2f} h) | 7,200 s |",
             f"| Sum of six process peaks | {record['peak_sum_bytes']/MIB:.1f} MiB | {record['cap']/MIB:.0f} MiB |","",
             f"The earlier forecast was {original['projected_seconds']:,.0f} seconds. "
             "F01 scaled six-vertex timings using the largest of three ratios. F02 times a "
             "complete synthetic wave on a different matrix, including adaptive projection "
             "counts, then charges the full wave even for the last two cells. "
             "Neither calculation measures the target solver on held-out graphs.","",
             "## Timing breakdown","",
             "All durations are seconds. Forward includes reachability, observation output "
             "and spectral integration. Reverse includes the return to the starting vector. "
             "Elapsed includes native startup, validation and compressed output through flush.","",
             "| Root, phase switch | Build | Operator audit | Forward | Reverse | Elapsed | Steps forward / back | Peak MiB |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for key,r in cells.items():
        rows.append(f"| {key[5:].replace('-',', ')} | {r['build']:.2f} | {r['audit']:.2f} | "
                    f"{r['forward']:.2f} | {r['reverse']:.2f} | {r['elapsed']:.2f} | "
                    f"{r['steps']} / {r['back_steps']} | {r['rss']*unit/MIB:.1f} |")
    longest = max(r["elapsed"] for r in cells.values())
    ideal = 130*sum(r["elapsed"] for r in cells.values())/4/4*1.25
    rows += ["",f"Workers ran concurrently. The wave finished {seconds-longest:.2f} seconds "
             "after accounting for the longest cell duration. This remainder includes "
             "controller startup, scheduling, checkpoint publication, readback and shutdown. "
             "Each process peak may occur at a different time and shared memory can be counted twice.","",
             "## Why the wave missed the budget","",
             "Both phase-off cells took twice as many forward and reverse steps as the phase-on "
             "cells. Building and checking the matrix together took under two seconds per cell. "
             "Evolution and reversal accounted for most of the time. These synthetic step counts do not "
             "predict a physical effect or the target step counts.","",
             f"As a post-run diagnostic, even perfect load balancing at the observed mean "
             f"cell duration would project {ideal:,.0f} seconds for 130 cells on four workers "
             "with the same 25% allowance. This assumes unchanged cell times and no other costs. "
             "Scheduling alone would still miss the limit under those assumptions.","",
             "All four native RSS peaks exceeded the F01 per-worker allocation estimate of "
             "483.4 MiB. The six-process sum stayed under the memory cap. Revisit the worker "
             "estimate before increasing concurrency.","",
             "## Validation and limits","",
             f"All four cells passed the [output checks](E07-F02/audit.json). "
             f"Maximum norm drift was {max(r['norm'] for r in cells.values()):.3g} "
             f"and maximum reversal error was {max(r['reversal'] for r in cells.values()):.3g}. "
             "The synthetic observable only exercises the integration and reporting path.","",
             "This single wave does not establish run-to-run variation, sustained throughput, "
             "graph-specific audit costs or target convergence. Sparse row construction, "
             "Hermiticity checks and synthetic bins stand in for the graph-specific operations. "
             "The workload does not include the full 130-cell population analysis. "
             "No budget or scientific threshold was changed.","",
             "Run `.venv/bin/python -m e07.wave --verify` for read-only replay.",""]
    return "\n".join(rows)


if __name__=="__main__":
    (HERE/"wave-results.md").write_text(render())
