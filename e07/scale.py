"""Count workload without constructing the target graphs or Hamiltonian."""
from itertools import combinations, permutations
from math import comb, factorial


def fixed_graphs(n, permutation):
    # A fixed edge set includes either every edge of each cycle or none.
    edges = list(combinations(range(n),2))
    unseen = set(edges)
    counts = [1]+[0]*n
    while unseen:
        edge = next(iter(unseen))
        length = 0
        while edge in unseen:
            unseen.remove(edge)
            length += 1
            edge = tuple(sorted(permutation[i] for i in edge))
        for i in range(n,length-1,-1):
            counts[i] += counts[i-length]
    return counts[n]


def workload(n):
    edges = comb(n,2)
    dim = comb(edges,n)
    fixed = [fixed_graphs(n,p) for p in permutations(range(n))]
    starts = sum(fixed)//factorial(n)
    # Ordered pairs modulo simultaneous relabeling count all destination
    # orbits under each representative's stabilizer, summed over starts.
    reduced = sum(x*x for x in fixed)//factorial(n)
    slides = edges*2*(n-2)*comb(edges-2,n-1)
    switches = comb(n,4)*3*2*comb(edges-4,n-2)
    entries = dim+slides+switches
    # Include old and new CSR buffers during growth, plus row offsets,
    # vectors, per-state metadata, and a fixed per-worker allowance.
    capacity = 1<<(entries-1).bit_length()
    worker = 24*(capacity+capacity//2)+16*48*dim+128*dim+96*2**20
    return dict(dimension=dim,starts=starts,cells=2*starts,entries=entries,
                slides=slides,switches=switches,stabilizer_total=reduced,
                full_total=starts*dim,worker_bytes=worker,
                synthetic_degree=2*((entries-dim+2*dim-1)//(2*dim)))


def budget(small,large,seconds,ratios,cap):
    workers = min(4,max(0,(cap-512*2**20)//large["worker_bytes"]))
    waves = (large["cells"]+workers-1)//workers if workers else None
    base = max(seconds)/small["starts"]
    factors = dict(vector=large["dimension"]/small["dimension"],
                   sparse=large["entries"]/small["entries"],synthetic=max(ratios))
    estimates = {k:base*f*waves for k,f in factors.items()} if workers else {}
    projected = 1.25*max(estimates.values()) if workers else None
    return dict(workers=workers,waves=waves,seconds_per_start=base,factors=factors,
                estimates=estimates,projected_seconds=projected,
                status="RESOURCE_LIMIT" if not workers or projected>7200 else "WITHIN_ESTIMATE")
