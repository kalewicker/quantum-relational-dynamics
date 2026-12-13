"""Read-only cross-check using only permutations fixing a two-triangle start."""
from itertools import combinations, permutations
import gzip
import json
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.linalg import eigh

from oracle.reference import rules, sector

OUT = Path(__file__).parent / "E02-001"


def permute(g,p):
    return frozenset(tuple(sorted((p[i],p[j]))) for i,j in g)


def partition(starts):
    # Reconstruct the orbit labels from the independently decoded masks.
    edges = list(combinations(range(6),2))
    graphs = [frozenset(e for j,e in enumerate(edges) if s["mask"] & (1<<j)) for s in starts]
    perms = list(permutations(range(6)))
    labels = {}
    for i,g in enumerate(graphs):
        orbit = {permute(g,p) for p in perms}
        if len(orbit)!=starts[i]["size"] or orbit.intersection(labels):
            raise ValueError("orbit multiplicity")
        labels.update(dict.fromkeys(orbit,i))
    initial = next(i for i,s in enumerate(starts) if s["largest"]==3)
    root = graphs[initial]
    subgroup = [p for p in perms if permute(root,p)==root]
    blocks, index = [], {}
    for g in sector(6,6):
        if g not in index:
            block = {permute(g,p) for p in subgroup}
            index.update(dict.fromkeys(block,len(blocks)))
            blocks.append((g,len(block)))
    if len(index)!=5005 or blocks[index[root]][1]!=1:
        raise ValueError("incomplete partition")
    dest = np.zeros((len(blocks),21))
    lcc = []
    for i,(g,_) in enumerate(blocks):
        dest[i,labels[g]] = 1
        graph = nx.empty_graph(6)
        graph.add_edges_from(g)
        largest = max(map(len,nx.connected_components(graph)))
        if largest!=starts[labels[g]]["largest"]:
            raise ValueError("component mismatch")
        lcc.append(largest/6)
    return blocks,index,initial,index[root],dest,np.array(lcc)


def matrices(blocks,index):
    # Independent pairwise edge-set predicates, no native masks or move enumeration.
    size = np.array([k for _,k in blocks])
    adjacency = np.zeros((2,len(size),len(size)))
    for i,(g,_) in enumerate(blocks):
        for h,j in index.items():
            for rule in rules(g,h):
                if rule<=2:
                    adjacency[rule-1,i,j] += 1
    for family,w in (("R1",(1,0)),("R2",(0,1)),("mixed",(1,.5))):
        a = w[0]*adjacency[0]+w[1]*adjacency[1]
        h = -a*np.sqrt(size[:,None]/size[None,:])
        np.testing.assert_allclose(h,h.T,atol=1e-12,rtol=0)
        yield family+"-A",h
        yield family+"-L",h+np.diag(a.sum(axis=1))


def audit():
    starts = json.loads((OUT/"starts.json").read_text())
    blocks,index,i,root,dest,lcc = partition(starts)
    errors = {}
    for arm,h in matrices(blocks,index):
        d,v = eigh(h)
        state = (np.exp(-1j*np.outer(np.arange(321)/16,d))*v[root])@v.T
        diff = d[:,None]-d[None,:]
        kernel = np.cos(15*diff)*np.sinc(5*diff/np.pi)
        mean = v[root] @ (kernel*(v.T@(lcc[:,None]*v))) @ v[root]
        with gzip.open(OUT/(arm+".gz"),"rt") as f:
            lines = f.readlines()[322*i:322*(i+1)]
        mass = np.loadtxt(lines[:-1])[:,3:]
        recorded = float(lines[-1].split()[3])
        np.testing.assert_allclose(abs(state)**2@dest,mass,atol=1e-8,rtol=0)
        np.testing.assert_allclose(mean,recorded,atol=1e-8,rtol=0)
        errors[arm] = dict(max_mass=float(abs(abs(state)**2@dest-mass).max()),
                           mean=float(abs(mean-recorded)))
    return dict(start=i,dimension=len(blocks),errors=errors)


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))
