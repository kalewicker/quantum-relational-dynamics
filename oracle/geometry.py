"""Small graph eligibility oracle. An empty window means unresolved scale."""
from .reference import components


def volume_window(n, edges):
    groups = sorted(components(n, edges), key=len, reverse=True)
    if len(groups) > 1 and len(groups[0]) == len(groups[1]):
        return []
    group = groups[0]
    neighbors = {v: set() for v in group}
    for a,b in edges:
        if a in group:
            neighbors[a].add(b)
            neighbors[b].add(a)
    balls = {v:{v} for v in group}
    radii = []
    for radius in range(1,len(group)):
        balls = {v: ball.union(*(neighbors[w] for w in ball)) for v,ball in balls.items()}
        if 4*sum(map(len,balls.values())) > len(group)**2:
            break
        if radius >= 2:
            radii.append(radius)
    return radii if len(radii) >= 3 else []
