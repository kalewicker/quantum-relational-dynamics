"""Exact finite-graph diagnostics. No coordinates, generator names or targets."""
import networkx as nx
import numpy as np
from scipy.linalg import eigvalsh
from scipy.sparse.csgraph import shortest_path


def fit(r, b):
    x, y = np.log(r), np.log(b)
    slope, offset = np.polyfit(x, y, 1)
    return float(slope), float(np.max(abs(y - slope*x - offset)))


def measure(g):
    n = len(g)
    if not 1 <= n <= 4096 or g.is_directed() or g.is_multigraph() or nx.number_of_selfloops(g):
        raise ValueError("expected 1..4096 vertices in a simple undirected graph")
    groups = sorted(nx.connected_components(g), key=len, reverse=True)
    sizes = list(map(len, groups))
    d = np.array([v for _,v in g.degree()])
    m = sizes[0]
    result = dict(n=n, edges=g.number_of_edges(), components=sizes, fraction=m/n,
                  isolates=sizes.count(1), unreachable_pairs=(n*n-sum(k*k for k in sizes))//2,
                  degree_mean=float(d.mean()), degree_variance=float(d.var()),
                  degree_quantiles=np.quantile(d,[0,.25,.5,.75,1]).tolist(),
                  volume=None, spectral=None, dimension=None)

    def finish(status, reason):
        return dict(result, status=status, reason=reason)

    if sizes.count(m)>1 or m==1:
        return finish("UNRESOLVED_SCALE","no_unique_nonsingleton")
    h = g.subgraph(groups[0])
    a = nx.to_scipy_sparse_array(h, dtype=np.int32, weight=None, format="csr")
    # Histogram of ordered distances, including the center itself.
    hist = np.zeros(m, dtype=np.int64)
    small_balls = []
    for start in range(0,m,128):
        dist = shortest_path(a, method="D", directed=False, unweighted=True,
                             indices=np.arange(start,min(start+128,m)))
        small_balls.extend((dist<=2).sum(axis=1))
        hist += np.bincount(dist.astype(int).ravel(),minlength=m)
    result["ball_cv"] = float(np.std(small_balls)/np.mean(small_balls))
    diameter = int(np.flatnonzero(hist)[-1])
    result.update(diameter=diameter, mean_distance=float(hist @ np.arange(m)/(m*(m-1))))
    balls = np.cumsum(hist)/m
    radii = np.flatnonzero((balls <= m/4) & (np.arange(m)>=2))
    result["radii"] = radii.tolist()
    if len(radii)<3:
        return finish("UNRESOLVED_SCALE","short_volume_window")
    b = balls[radii]
    slope, residual = fit(radii,b)
    # Fixed upper half by count, never fewer than three radii.
    k = max(3,(len(radii)+1)//2)
    late, _ = fit(radii[-k:],b[-k:])
    local = np.diff(np.log(b))/np.diff(np.log(radii))
    result.update(volume=slope, balls=b.tolist(), late_volume=late,
                  local_slopes=local.tolist(), log_error=residual)

    lap = nx.laplacian_matrix(h,weight=None).toarray().astype(float)
    values = eigvalsh(lap, overwrite_a=True)
    if abs(values[0])>1e-9 or values[1]<=0:
        raise ArithmeticError("invalid connected Laplacian spectrum")
    values[0] = 0
    times = np.geomspace(3,6,9)
    heat = np.exp(-np.outer(times,values))
    trace = heat.sum(axis=1)
    ds = 2*times*(heat@values)/trace
    spectral = float(ds.mean())
    result.update(gap=float(values[1]), times=times.tolist(), returns=(trace/m).tolist(),
                  heat_slopes=ds.tolist(), zero_share=float(1/trace[-1]),
                  spectral=spectral, drift=float(np.ptp(ds)))
    # A bridge separating two macroscopic cyclic blocks is a bottleneck.
    # Ordinary paths have no such blocks.
    bridges = list(nx.bridges(h))
    stripped = h.copy()
    stripped.remove_edges_from(bridges)
    blocks = sorted(map(len,nx.connected_components(stripped)),reverse=True)
    result.update(bridges=len(bridges), largest_blocks=blocks[:2])
    if trace[-1]<3:
        return finish("UNRESOLVED_SCALE","zero_mode")
    if m/n<=.90:
        return finish("FRAGMENTED","component_fraction")
    if len(blocks)>1 and blocks[1]>=m/4:
        return finish("REJECT","bridge_bottleneck")
    if result["ball_cv"]>.15:
        return finish("REJECT","heterogeneous_neighborhoods")
    if np.ptp(ds)>.30 or residual>.10 or abs(slope-late)>.40:
        return finish("REJECT","unstable_slopes")
    if abs(late-spectral)>.50:
        return finish("REJECT","slope_disagreement")
    candidates = [i for i in (1,2,3) if max(abs(i-x) for x in (spectral,slope,late))<=.50]
    if len(candidates)!=1:
        return finish("REJECT","no_unique_dimension")
    result["dimension"] = candidates[0]
    return finish("GEOMETRY_CANDIDATE","finite_graph_only")
