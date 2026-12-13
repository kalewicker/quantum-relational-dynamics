"""Generator metadata stays outside the evaluator."""
import math
import random

import networkx as nx


def generate(family, size, seed):
    rng = random.Random(seed)
    if family in ("square","triangular","cubic"):
        g = nx.grid_graph(size,periodic=True)
        if family=="triangular":
            for i,j in list(g):
                g.add_edge((i,j),((i+1)%size[1],(j+1)%size[0]))
        g = nx.convert_node_labels_to_integers(g)
    elif family in ("ring","tiny"):
        g = nx.cycle_graph(size)
    elif family=="path":
        g = nx.path_graph(size)
    elif family=="single":
        g = nx.cycle_graph(size)
        while g.number_of_edges()==size:
            g.add_edge(*rng.sample(range(size),2))
    elif family=="shortcut":
        g = nx.cycle_graph(size)
        while g.number_of_edges()<size+size//8:
            g.add_edge(*rng.sample(range(size),2))
    elif family=="ws":
        g = nx.watts_strogatz_graph(size,4,.25,seed=rng)
    elif family=="regular":
        g = nx.random_regular_graph(4,size,seed=rng)
    elif family=="er":
        g = nx.gnm_random_graph(size,2*size,seed=rng)
    elif family=="swaps":
        side = math.isqrt(size)
        assert side**2==size
        g = nx.convert_node_labels_to_integers(nx.grid_graph((side,side),periodic=True))
        nx.double_edge_swap(g,nswap=5*size,max_tries=100*size,seed=rng)
    elif family=="tree":
        g = nx.random_labeled_tree(size,seed=rng)
    elif family=="star":
        g = nx.star_graph(size-1)
    elif family=="clique":
        g = nx.complete_graph(size)
    elif family=="barbell":
        g = nx.barbell_graph(size//2,0)
    elif family in ("bridge","union"):
        g = nx.disjoint_union(nx.cycle_graph(size//2),nx.cycle_graph(size//2))
        if family=="bridge":
            g.add_edge(0,size//2)
    else:
        raise ValueError(family)
    # Strip coordinates, metadata, and generator insertion order.
    labels = list(range(len(g)))
    rng.shuffle(labels)
    out = nx.empty_graph(len(g))
    out.add_edges_from(sorted(tuple(sorted((labels[a],labels[b]))) for a,b in g.edges))
    return out
