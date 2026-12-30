"""Exact topology checks for disjoint simple polygonal rings."""
from fractions import Fraction

def orient(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def between(a, b, p):
    return all(min(a[i],b[i]) <= p[i] <= max(a[i],b[i]) for i in range(2))

def intersects(a,b,c,d):
    # Disjoint closed coordinate intervals cannot intersect. Strict separation
    # is essential: a shared endpoint or touching boundary still needs the
    # exact orientation predicate.
    if any(max(a[i], b[i]) < min(c[i], d[i]) or
           max(c[i], d[i]) < min(a[i], b[i]) for i in range(2)):
        return False
    u,v,w,x = orient(a,b,c),orient(a,b,d),orient(c,d,a),orient(c,d,b)
    return ((u*v<0 and w*x<0) or (u==0 and between(a,b,c))
            or (v==0 and between(a,b,d)) or (w==0 and between(c,d,a))
            or (x==0 and between(c,d,b)))

def edges(ring):
    return list(zip(ring, ring[1:]+ring[:1]))

def inside(p, edge_list):
    x,y=p
    n=0
    for a,b in edge_list:
        if (a[1]>y)!=(b[1]>y):
            o=orient(a,b,p)
            if (b[1]>a[1] and o>0) or (b[1]<a[1] and o<0):
                n+=1
    return bool(n%2)

def _bounds(ring):
    xs, ys = zip(*ring)
    return min(xs), min(ys), max(xs), max(ys)


def _boxes_overlap(a, b):
    # Closed bounds: touching is not disjoint.
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def _self_candidates(ring_edges):
    """Closed-box sweep with a bounded fallback for dense edge rosters.

    Preserve original pair order for exact validation. A pair rejected
    here is strictly separated on some axis; contact must be retained.
    """
    n=len(ring_edges)
    if n<32:return None
    boxes=[_bounds((a,b)) for a,b in ring_edges]
    active=[];candidates=[[] for _ in boxes];work=0
    for j in sorted(range(n),key=lambda i:boxes[i][0]):
        box=boxes[j]
        work+=len(active)
        if work>64*n:return None
        active=[i for i in active if boxes[i][2]>=box[0]]
        for i in active:
            low,high=sorted((i,j))
            if high==low+1 or (low==0 and high==n-1):continue
            if _boxes_overlap(boxes[i],box):
                candidates[low].append(high)
        active.append(j)
    for group in candidates:group.sort()
    return candidates


def signature(rings):
    """Return per-ring winding and containment, or reject unsupported topology."""
    if not rings:
        raise ValueError("empty path")
    all_edges=[]
    all_bounds=[]
    winding=[]
    for ring in rings:
        if len(ring)<3 or len(set(ring))!=len(ring):
            raise ValueError("short ring or duplicate vertex")
        ring_edges=edges(ring)
        area=sum(a[0]*b[1]-b[0]*a[1] for a,b in ring_edges)
        if not area:
            raise ValueError("zero signed area")
        bounds = _bounds(ring)
        # Only prior rings with overlapping closed bounds can touch or
        # cross this ring. Preserve their order and exact edge predicates.
        overlapping = [other for other, box in zip(all_edges, all_bounds)
                       if _boxes_overlap(bounds, box)]
        candidates=_self_candidates(ring_edges)
        for i,(a,b) in enumerate(ring_edges):
            prev=ring[i-1]
            if not orient(prev,a,b) and (between(prev,a,b) or between(a,b,prev)):
                raise ValueError("adjacent edges backtrack")
            indices=candidates[i] if candidates is not None else range(i+2,len(ring_edges))
            for j in indices:
                c,d=ring_edges[j]
                if not (i==0 and j==len(ring)-1) and intersects(a,b,c,d):
                    raise ValueError("self-intersecting ring")
            for other in overlapping:
                if any(intersects(a,b,c,d) for c,d in other):
                    raise ValueError("rings touch or cross")
        all_edges.append(ring_edges)
        all_bounds.append(bounds)
        winding.append(1 if area>0 else -1)
    # A point outside the closed bounding rectangle cannot be inside.
    # For every remaining possibility the original exact ray test decides.
    nesting=tuple(tuple(j!=i and box[0]<=ring[0][0]<=box[2]
                        and box[1]<=ring[0][1]<=box[3]
                        and inside(ring[0], other)
                        for j,(other,box) in enumerate(zip(all_edges,all_bounds)))
                  for i,ring in enumerate(rings))
    return tuple(winding),nesting

def displacement_squared(source, target):
    if tuple(map(len,source))!=tuple(map(len,target)):
        raise ValueError("unequal vertex counts")
    return max(((qx-px)**2+(qy-py)**2
                for s,t in zip(source,target) for (px,py),(qx,qy) in zip(s,t)),default=Fraction(0))

def _check_directions(source, target):
    # Vertex counts have already been checked. Compare to the source, not
    # the last accepted step: several small turns could add up to a reversal.
    for original, candidate in zip(source, target):
        for (a, b), (c, d) in zip(edges(original), edges(candidate)):
            dx, dy = b[0] - a[0], b[1] - a[1]
            ex, ey = d[0] - c[0], d[1] - c[1]
            if dx * ex + dy * ey <= 0:
                raise ValueError("edge rotated by at least 90 degrees")
            if (dx == 0 and ex != 0) or (dy == 0 and ey != 0):
                raise ValueError("axis-aligned edge tilted")


def verify(source, target, budget, *, keep_directions=False):
    """Compare corresponding vertices and preserve simple-ring fill structure."""
    if budget<0:
        raise ValueError("negative displacement budget")
    before,after=signature(source),signature(target)
    if before!=after:
        raise ValueError("winding or nesting changed")
    drift=displacement_squared(source,target)
    if drift>budget**2:
        raise ValueError("displacement budget exceeded")
    if keep_directions:
        _check_directions(source, target)
    return drift
