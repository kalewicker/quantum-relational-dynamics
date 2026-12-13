"""Fixed-grid census measurements and matched activity diagnostics."""
import numpy as np

from e03.analysis import STARTS,W
from .channel import extrapolate

LCC = np.array([s["largest"]/6 for s in STARTS])


def mean(curve):
    # Uniform 0..20 grid, closed second half.
    return np.trapezoid(curve[len(curve)//2:],axis=0,dx=2/(len(curve)-1))


def contrast(delta,threshold=.001,margin=1e-6):
    rms = float(np.sqrt(W@delta**2))
    return dict(rms=rms,delta=delta.tolist(),signed=float(W@delta),
                contributions=(W*delta**2).tolist(),
                band=[max(0.,rms-margin),rms+margin],
                decision="above" if rms-margin>threshold else
                         "below" if rms+margin<threshold else "unresolved")


def checks(kernel,stationary=W):
    if not np.isfinite(kernel).all():
        raise ArithmeticError("nonfinite kernel")
    joint = kernel*stationary[None,:,None]
    return dict(initial=float(abs(kernel[0]-np.eye(len(stationary))).max()),
                mass=float(abs(kernel.sum(axis=2)-1).max()),
                negative=max(0.,float(-kernel.min())),
                population=float(abs(stationary@kernel-stationary).max()),
                reciprocity=float(abs(joint-joint.transpose(0,2,1)).max()))


def summary(levels):
    # Each finer level doubles the observation and splitting resolution.
    averages = [mean(k@LCC) for k in levels]
    common = [k[::2**i] for i,k in enumerate(levels)]
    grid = extrapolate(common)
    primary = extrapolate(averages)
    fixed = [mean((grid@LCC)[::stride]) for stride in (8,4,2)]
    return dict(mean=primary.tolist(),weighted=float(W@primary),
                grids=[x.tolist() for x in fixed],
                quadrature=float(abs(fixed[-1]-primary).max()),
                refinement=float(abs(primary-extrapolate(averages[1:])).max()),
                step_change=float(abs(averages[-1]-averages[-2]).max()),
                kernel_refinement=float(abs(grid-extrapolate(common[1:])).max()),
                errors=checks(grid),levels=[checks(k) for k in levels])


def crossing(kernel,dt,target):
    # Interpolate the expected fraction and the clock on the first bracket.
    values = kernel@LCC
    activity = 1-kernel.diagonal(axis1=1,axis2=2)
    rows = []
    for i,col in enumerate(activity.T):
        reached = np.flatnonzero(col>=target)
        if not len(reached):
            rows.append(None)
            continue
        j = int(reached[0])
        if j==0:
            raise ValueError("target must exceed initial activity")
        f = float((target-col[j-1])/(col[j]-col[j-1]))
        x = float((1-f)*values[j-1,i]+f*values[j,i])
        rows.append(dict(time=(j-1+f)*dt,lcc=x))
    return rows


def paired(ref,other):
    ids = [i for i,(a,b) in enumerate(zip(ref,other,strict=True)) if a and b]
    delta = np.array([other[i]["lcc"]-ref[i]["lcc"] for i in ids])
    weights = W[ids]
    return dict(indices=ids,coverage=float(weights.sum()),delta=delta.tolist(),
                rms=float(np.sqrt(np.average(delta**2,weights=weights))) if ids else None)
