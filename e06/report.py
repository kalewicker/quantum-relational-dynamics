"""Render the frozen pilot, using only archived measurements."""
import json
from .analysis import HERE,OUT,ARMS,STARTS,W


def render():
    summary = json.loads((OUT/"summary.json").read_text())
    rows = [f"# E06-001 · {summary['status']}","",
            "[Protocol](PROTOCOL.md) · [Decision](E06-001/summary.json) · [Hashes](E06-001/sha256.json)",""]
    if summary["status"]!="PASS":
        return "\n".join(rows+["Interpretation blocked.",""])
    r = {k:json.loads((OUT/(k+".json")).read_text()) for k in ARMS}
    c = summary["contrast"]
    lo,hi = c["interval"]
    rows += ["## Preparation changes the response to flux","",
             f"With the E04 potential, changing the flux coefficient from zero to π/4 shifted "
             f"the ground-state expected largest-component fraction by **{100*c['delta']:+.6f} "
             "percentage points** relative to the uniform dynamics response. "
             f"The magnitude was {c['decision']} the 0.1-point pilot threshold. The engineering "
             f"interval of {100*lo:.6f}–{100*hi:.6f} points reflects the fixed numerical allowance. "
             "There is no sampling uncertainty in the full census.","",
             "Each Hamiltonian has its own ground projector. We divide by its rank before "
             "measuring graph probabilities. The dynamics comparison starts with a uniform "
             "incoherent mixture of all 5,005 labeled graphs. Unitary evolution preserves that "
             "mixture exactly, so the largest-component fraction stays at 136/143 and the "
             "probability of a connected graph stays at 3,660/5,005. Individual starting graphs "
             "can still respond to flux as in [E04](../e04/results.md).","",
             "| Potential | Flux | Largest component | Connected | Ground energy | Rank | Gap |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for k in ARMS:
        a = r[k]
        p = a["primary"]
        potential = "None" if k.startswith("null") else "E04"
        flux = "π/4" if k in ("quarter","null_flux") else "0"
        rows.append(f"| [{potential}](E06-001/{k}.json) | {flux} | {a['mean']:.5%} | "
                    f"{a['connected']:.5%} | {p['energy']:.8f} | {p['rank']} | {p['gap']:.8f} |")
    rows += ["",f"Without the explicit potential the shift was {100*c['null_flux_delta']:+.6f} "
             "points. This descriptive control retains the kinetic terms. Only the zero-flux, "
             "zero-potential cell is required to reproduce uniform ground probabilities.","",
             "This six-vertex comparison assumes ground-state preparation separately in each arm. "
             "It provides no evidence of cooling during closed evolution, a feasible preparation "
             "procedure, or emergent geometry.","","## Ground probabilities by graph type","",
             "Each row sums the probabilities of all labelings of one graph type. The uniform "
             "column also gives the real-time mixture at every time.","",
             "| Mask | Labelings | Uniform | V=0, zero | V=0, π/4 | E04, zero | E04, π/4 |",
             "|---:|---:|---:|---:|---:|---:|---:|"]
    for i,s in enumerate(STARTS):
        values = [W[i]]+[r[k]["mass"][i] for k in ARMS]
        rows.append(f"| {s['mask']} | {s['size']} | "+" | ".join(f"{x:.6%}" for x in values)+" |")
    rows += ["","## Numerical checks","",
             "The residual is the largest absolute eigenpair residual across full-space Lanczos "
             "and both sector decompositions. Projector distance compares the two decompositions "
             "in Frobenius norm. All methods share the Hamiltonian. The final columns are the "
             "maximum absolute errors across 21 basis starts for trapezoidal time averages over "
             "10–20 against archived spectral integrals. The V=0 flux cell uses only the analytic "
             "mixture identity for dynamics.","",
             "| Cell | Residual | Projector distance | 81 samples | 161 | 321 |",
             "|---|---:|---:|---:|---:|---:|"]
    for k,a in r.items():
        err = max(a[key]["residual"] for key in ("primary","alternate","lanczos"))
        grid = a["dynamics"].get("grid_errors")
        cols = " | ".join(f"{x:.3g}" for x in grid) if grid else "— | — | —"
        rows.append(f"| {k} | {err:.3g} | {a['audit']['projector_distance']:.3g} | {cols} |")
    rows += ["",f"Registered at `{summary['revision'][:7]}`. The worker completed all four cells "
             f"in {summary['seconds']:.1f} seconds. No holdout data were used.",""]
    return "\n".join(rows)


if __name__=="__main__":
    (HERE/"results.md").write_text(render())
