"""Render archived E05 results. No trajectory execution."""
import json
import numpy as np

from e03.analysis import STARTS, W
from .diagnosis import population_check
from .reanalysis import HERE, DEST as OUT

LABELS = {"C1":"Symmetric rates","C2":"Metropolis","C3":"Coherent, zero flux",
          "C4":"Coherent, π/4","g0.1":"γ = 0.1","g1":"γ = 1","g10":"γ = 10"}


def pp(value):
    return "—" if value is None else f"{100*value:.6f}"


def render(r, *, corrected=False):
    name = "E05-A02" if corrected else "E05-A01"
    protocol = "A02.md" if corrected else "REANALYSIS.md"
    rows = [f"# {name} · {r['status']}","",
            f"[Registration]({protocol}) · [Protocol](PROTOCOL.md) · [Manifest](manifest.json) · "
            f"[Numerical record]({name}/summary.json) · [Stored kernels](E05-A01/kernels.npz)",""]
    rows += ["Exploratory analysis of [E05-001](E05-001), which remains incomplete. No new trajectories.",""]
    if corrected:
        rows += ["[E05-A01](results.md) failed because its checker also applied the residual limit "
                 "to the raw population mean. This reanalysis uses the same public data. "
                 "Its decision cannot independently confirm the effect.",""]
        if r["status"]=="PASS":
            residual = max(r["arms"][k]["weighted_residual"] for k in ("g0.1","g1","g10"))
            rows += [f"The largest absolute deviation from 136/143 was {residual:.3g} "
                     "across the three dephasing strengths. The limit was 1e-8.",""]
    if r["status"]=="NUMERICAL_FAIL" and [e[:2] for e in r["errors"]]==[
            [k,"weighted"] for k in ("g0.1","g1","g10")]:
        rows += ["**The scientific comparison is blocked.** All three failures came from the "
                 "population check. No primary or secondary contrast was released.","",
                 "## Post-run diagnosis","",
                 "In [compute.py](compute.py), `gate(label,a)` compared the raw weighted mean "
                 "with 1e-8. The subsequent call also tested the absolute deviation from 136/143 "
                 "as specified, but the first call had already recorded a failure.","",
                 "The last two columns independently recompute the mean from the 21 stored "
                 "start averages and integer labeling counts, then take the absolute deviation. "
                 "All values are fractions.","",
                 "| Arm | Value flagged | Recomputed mean | Absolute deviation |",
                 "|---|---:|---:|---:|"]
        for key,_,value in r["errors"]:
            observed,error,_ = population_check(r["means"][key])
            rows.append(f"| {LABELS[key]} | {value:.16f} | {observed:.16f} | {error:.3g} |")
        rows += ["","The diagnostic leaves the archived decision unchanged. A future registration "
                 "should give the residual a distinct field name and test the complete decision "
                 "path on synthetic inputs before evaluating data.",""]
        return "\n".join(rows)
    if r["status"]!="PASS":
        return "\n".join(rows+["Interpretation blocked. Registered checks failed.","",
                              "~~~",json.dumps(r.get("errors",r.get("reason")),indent=2),"~~~",""])
    effects = r["contrasts"]
    primary = effects["g1"]
    means = r["means"]
    base = r["classical"]["uniform"]
    rows += ["## Primary comparison","",
             "For each start, subtract the coherent zero-flux mean from the mean with γ = 1. "
             "Both means measure the fraction of vertices in the largest component over times 10–20. "
             "Weight the 21 squared differences by their counts among all 5,005 labelings.","",
             f"The resulting **{pp(primary['rms'])} percentage points RMS** is {primary['decision']} "
             f"the 0.1-point pilot threshold. The engineering interval is "
             f"{pp(primary['band'][0])}–{pp(primary['band'][1])} points. The signed mean is "
             f"{100*primary['signed']:.3g} points. The deterministic calculation has no trajectory "
             "sampling error. The interval reflects the registered numerical allowance, not a statistical "
             "confidence level or a rigorous error bound.","",
             "### Comparators","",
             "All RMS values are percentage points. The last column is a descriptive measure of how "
             "much the time averages vary across starts, computed around each arm’s own weighted mean. "
             "Only γ = 1 versus zero is primary. C2 averages integer proposal attempts 10 through 20 "
             "including rejections. Its clock differs from Hamiltonian time.","",
             "| Arm | Population mean | RMS vs C3 | Spread across starts |",
             "|---|---:|---:|---:|",f"| C0 uniform | {100*base:.6f}% | — | — |"]
    for k,label in LABELS.items():
        x = np.array(means[k])
        center = W@x
        spread = np.sqrt(W@(x-center)**2)
        rms = pp(effects[k]["rms"]) if k in effects else "—"
        rows.append(f"| {label} | {100*center:.6f}% | {rms} | {pp(spread)} |")
    mix = r["classical"]["mixing"]
    rows += ["",f"The V-only Metropolis equilibrium expectation is "
             f"{100*r['classical']['V_equilibrium']:.6f}%. The maximum total variation distance over "
             f"starting orbits from the respective stationary orbit distribution was {mix['C1']:.3g} "
             f"for C1 at time 20, {mix['C2']:.3g} for C2 at attempt 20 and "
             f"{mix['C2_4096']:.3g} for C2 at attempt 4,096.","",
             "### Primary signed changes","",
             "The last column gives each orbit’s share of the total squared response. The edge mask "
             "uses lexicographic edge bits. Percentages in the two mean columns are time averages.","",
             "| Orbit | Mask | Labelings | C3 | γ = 1 | Change (pp) | Share |",
             "|---:|---:|---:|---:|---:|---:|---:|"]
    for i,s in enumerate(STARTS):
        share = primary["contributions"][i]/primary["rms"]**2 if primary["rms"] else 0
        rows.append(f"| {i} | {s['mask']} | {s['size']} | {means['C3'][i]:.5%} | "
                    f"{means['g1'][i]:.5%} | {primary['delta'][i]*100:+.5f} | {share:.2%} |")
    rows += ["","## Activity sensitivity","",
             "Within each start, compare the largest-component fraction when each arm first reaches "
             "the specified probability of being outside the starting graph’s isomorphism class. "
             "Crossings are linearly interpolated. A graph can leave and return, or change labels, "
             "so this metric does not count moves. The early crossings and the late-time primary "
             "window answer different questions. C2 uses neighboring proposal counts.","",
             "| Target | Arm vs C3 | Paired starts | Retained weight | RMS (pp) | Coarser RMS (pp) | Missing IDs |",
             "|---:|---|---:|---:|---:|---:|---|"]
    for level,data in r["activity"].items():
        for k,item in data["matched"].items():
            missing = sorted(set(range(21))-set(item["indices"]))
            rough = data["coarse_matched"].get(k,{})
            rows.append(f"| {float(level):.0%} | {LABELS[k]} | {len(item['indices'])}/21 | "
                        f"{item['coverage']:.2%} | {pp(item['rms'])} | {pp(rough.get('rms'))} | "
                        + (", ".join(map(str,missing)) or "—")+" |")
    rows += ["","## Numerical checks","",
             f"Both fine unitary kernels include 5,121 times per start. The split channel summed all "
             "measurement histories at four resolutions. The separate adjoint calculation evolved "
             f"{r['pair_dimension']:,} ordered-pair groups using the same Hamiltonian, checking all 21 "
             "starts at five times. The same team ran both implementations. Errors below are absolute "
             "fractions. Grid columns compare simple trapezoids with each reference mean. The final "
             "column compares four-level and finest-three-level extrapolated means.","",
             "| Arm | 81 points | 161 | 321 | Max adjoint error | Refinement |",
             "|---|---:|---:|---:|---:|---:|"]
    for k,a in r["arms"].items():
        errs = a.get("grid_errors") or [float(abs(np.array(x)-means[k]).max()) for x in a["grids"]]
        adj = f"{max(a['adjoint']):.3g}" if "adjoint" in a else "—"
        refine = f"{a['refinement']:.3g}" if "refinement" in a else "—"
        rows.append(f"| {LABELS[k]} | "+" | ".join(f"{e:.3g}" for e in errs)+f" | {adj} | {refine} |")
    rows += ["", f"The separate analysis took {r['resources']['seconds']:.1f} seconds. No seven-vertex data were used. "
             "Dephasing acted on the zero-flux Hamiltonian only. The comparisons cannot establish "
             "coherence necessity, suppression of the E04 flux effect, or spatial geometry.",""]
    return "\n".join(rows)


if __name__=="__main__":
    from .corrected import DEST
    for folder,path in [(OUT,"results.md"),(DEST,"corrected-results.md")]:
        if (folder/"summary.json").exists():
            record = json.loads((folder/"summary.json").read_text())
            (HERE/path).write_text(render(record,corrected=folder==DEST))
