"""Run a dense engineering fixture. Fail closed without writing campaign data."""
import json
from pathlib import Path

import jsonschema
import numpy as np
from scipy.linalg import expm

from .reference import census, components, conditional_response, hamiltonian, loop_residual, sector


def check(config):
    schema = json.loads(Path(__file__).with_name("fixture.schema.json").read_text())
    jsonschema.validate(config, schema)
    n, m = config["vertices"], config["edges"]
    graphs = sector(n, m)
    starts, sizes = zip(*census(n, m))
    indices = [graphs.index(g) for g in starts]
    observable = np.array([max(map(len, components(n, g)))/n for g in graphs])
    zero, flux = [hamiltonian(n, m, eta=angle) for angle in (0, np.pi*config["eta_pi"])]
    if loop_residual(zero, flux) < 1e-10:
        raise ArithmeticError("degenerate flux intervention")
    if np.allclose(np.diag(flux@flux@flux), np.diag(zero@zero@zero)):
        raise ArithmeticError("fixture has no triangular flux witness")
    residuals = []
    for t in config["times"]:
        predictions = []
        for h in (zero, flux):
            u = expm(-1j*t*h)
            p = abs(u)**2
            residuals.extend([np.max(abs(u.conj().T@u-np.eye(len(graphs)))),
                              np.max(abs(p.mean(axis=1)-1/len(graphs)))])
            predictions.append(observable @ p[:, indices])
        signed, _ = conditional_response(predictions[1]-predictions[0], sizes)
        residuals.append(abs(signed))
    error = float(max(residuals))
    if not np.all(np.isfinite(residuals)) or error > config["tolerance"]:
        raise ArithmeticError(error)
    return {"fixture":"E00 dense population null", "dimension":len(graphs),
            "starts":len(starts), "max_error":error}


if __name__ == "__main__":
    print(json.dumps(check(json.loads(Path(__file__).with_name("fixture.json").read_text()))))
