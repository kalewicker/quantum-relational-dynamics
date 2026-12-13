"""Generate and check the six-vertex design before any scientific run."""
import json
from itertools import combinations, product
from pathlib import Path

from e02.census import basis
from oracle.reference import rules

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/"e02"/"E02-001"
OUT = HERE/"E03-001"


def diagonal_features(starts):
    edges = list(combinations(range(6),2))
    for s in starts:
        g = frozenset(e for i,e in enumerate(edges) if s["mask"] & (1<<i))
        absent = set(edges)-g
        switches = sum(2 in rules(g,(g-set(drop))|set(add))
                       for drop in combinations(g,2) for add in combinations(absent,2))
        p = sum((x-2)**2 for x in s["degrees"])
        yield p,s["triangles"],s["squares"],36-p,switches


def signature(config,features):
    j,d,t,s = config["coefficients"]
    diag = [d*p+t*a+s*b+(r+j*q if config["kinetic"]=="L" else 0)
            for p,a,b,r,q in features]
    return j,tuple(x-diag[0] for x in diag)


def design():
    features = list(diagonal_features(basis(6)[0]))
    unique,arms,aliases = {},{},{}
    def add(label,kin,j,d=0,t=0,s=0,archive=None):
        name = kin+"-"+label
        item = dict(kinetic=kin,coefficients=[j,d,t,s],archive=archive)
        key = signature(item,features)
        if key in unique:
            aliases[name] = unique[key]
        else:
            unique[key] = name
            arms[name] = item
    for k in "AL":
        add("base",k,.5,archive="mixed-"+k)
        add("j0",k,0,archive="R1-"+k)
        add("j1",k,1)
        add("degree",k,.5,.5)
        add("strong",k,.5,2)
        for a,v in [("m",-.5),("p",.5)]:
            add("triangle"+a,k,.5,0,v,0)
            add("square"+a,k,.5,0,0,v)
    values = {"m":-.5,"z":0,"p":.5}
    for k in "AL":
        for a,b in product(values,repeat=2):
            add("grid"+a+b,k,.5,.5,values[a],values[b])
    return dict(id="E03-001",sector=[6,6],eta=0,J1=1,J3=0,arms=arms,aliases=aliases,
                time=[0,20,321],window=[10,20],workers=6,seconds=1800,memory_mib=4096,
                threshold=.001,margin=1e-7,
                checks=dict(norm=1e-9,energy=1e-8,reverse=1e-7,population=1e-9,
                            balance=1e-9,estimate=1.01e-10,quadrature=.001))


if __name__=="__main__":
    with (HERE/"manifest.json").open("x") as f:
        json.dump(design(),f,indent=2)
        f.write("\n")
