"""Read-only rendering of the registered measurements."""
import json

from e03.analysis import STARTS
from .run import HERE, OUT, verify

LABEL = {"zero":"Zero","gauge":"Pure gauge","quarter":"π/4","reverse":"−π/4","half":"π/2","pi":"π"}


def render(record,ops):
    if record["status"]!="PASS" or record["errors"]:
        raise ValueError("blocked pilot")
    arms = record["arms"]
    effects = record["contrasts"]
    primary = effects["quarter"]
    gauge = arms["gauge"]["metrics"]
    witness = ops["quarter"]["witness"]
    rows = [
        "# E04-001 · Conditional flux sensitivity","",
        "[Frozen protocol](PROTOCOL.md) · [Signed contrasts](E04-001/summary.json) · "
        "[Operator checks](E04-001/operators.json) · [Raw records](E04-001) · "
        "[Archived zero phase](../e03/E03-001/L-gridzm.gz)","",
        "## Primary comparison","",
        "For each of 21 starting graphs we averaged the expected fraction of vertices "
        "in the largest component over times 10–20. We subtracted zero phase from π/4 "
        "before taking the root mean square, weighted by label counts out of 5,005. "
        f"The result was **{100*primary['rms']:.5f} percentage points**, "
        f"{primary['decision']} the 0.1-point pilot threshold with a 0.00001-point numerical allowance. "
        f"The signed mean was {primary['signed']*100:.2e} points.","",
        "The census has no start-sampling uncertainty. The numerical allowance is an engineering "
        "margin. The pilot measures sensitivity to synthetic flux at one size and one preparation ensemble. "
        "It cannot establish coherence necessity, extended geometry or replication.","",
        "## Contributions by start","",
        "Starting size is in vertices. Time averages are percentages. Changes are percentage points. "
        "Share is the fraction of the weighted squared difference. The final column marks the "
        "three largest contributions, with orbit ID breaking ties.","",
        "| Orbit | Mask | Labelings | Starting size | Zero | π/4 | Change | Share | Top three |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    top = sorted(range(len(STARTS)),key=lambda i:-primary["contributions"][i])[:3]
    for i,start in enumerate(STARTS):
        zero,flux = [100*arms[k]["mean_lcc"][i] for k in ("zero","quarter")]
        share = 100*primary["contributions"][i]/primary["rms"]**2 if primary["rms"] else 0
        rank = top.index(i)+1 if i in top else ""
        rows.append(f"| {i} | {start['mask']} | {start['size']} | {start['largest']} | "
                    f"{zero:.5f} | {flux:.5f} | {flux-zero:+.5f} | {share:.2f}% | {rank} |")
    rows += ["","## Conditional flows","",
             "Forward is the time-averaged probability of being connected when the initial graph "
             "was drawn uniformly from 1,345 disconnected graphs. Backward starts uniformly among "
             "3,660 connected graphs and measures disconnection. Each arm uses the same 321-point "
             "grid. These are snapshot probabilities, with no intermediate measurements. "
             "The last column is the change in the forward percentage relative to zero phase.","",
             "| Arm | RMS vs zero (pp) | Forward | Backward | Forward Δ (pp) |",
             "|---|---:|---:|---:|---:|"]
    for k,label in LABEL.items():
        f,b = arms[k]["directional_grids"][-1]
        rms = 100*effects[k]["rms"] if k!="zero" else 0
        change = 100*(f-arms["zero"]["directional_grids"][-1][0])
        rows.append(f"| {label} | {rms:.6f} | {100*f:.5f}% | {100*b:.5f}% | {change:+.5f} |")
    rows += ["","Only π/4 versus zero is primary. Negative π/4 checks time reversal. "
             "The other angles are exploratory. The directional probabilities are constrained by "
             "the exact identity 1345 × forward = 3660 × backward at every time.","",
             "## Controls and numerical audit","",
             f"All 105 new trajectories and 21 archived controls passed. The run took "
             f"{record['resources']['seconds']:.1f} seconds including controls and audits. "
             "Support, diagonal, transition magnitude, orientation, Hermiticity and the first two "
             "energy moments were checked across all labeled states. The π/4 intervention has a "
             f"loop phase of {witness['radians']:.6f} radians on the directed mask sequence "
             + " → ".join(map(str,witness["masks"])) + ".","",
             f"Pure gauge changed destination probabilities by at most {gauge['gauge_mass']:.3g} "
             f"and integrated fractions by {gauge['gauge_mean']:.3g}. The largest difference "
             "between the label-weighted joint transition array at π/4 and the transpose at −π/4 "
             f"was {arms['reverse']['metrics']['opposite_flux']:.3g}.","",
             "Entries below are maximum absolute errors in fraction units. The three grid columns "
             "compare trapezoidal averages with the projected spectral integral. The dense check "
             "uses an independent edge-set construction for the two-triangle start only. "
             "Both implementations were operated by the same team.","",
             "| Arm | 81 | 161 | 321 | Norm | Reversal | Population | Flow balance | Dense mass | Dense mean |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key,label in LABEL.items():
        arm = arms[key]
        values = arm["grid_errors"]+[arm["metrics"][k] for k in
                                     ("norm","reverse","population","stratum_balance","audit_mass","audit_mean")]
        rows.append(f"| {label} | "+" | ".join(f"{x:.3g}" for x in values)+" |")
    return "\n".join(rows)+"\n"


if __name__=="__main__":
    verify()
    report = render(json.loads((OUT/"summary.json").read_text()),json.loads((OUT/"operators.json").read_text()))
    (HERE/"results.md").write_text(report)
