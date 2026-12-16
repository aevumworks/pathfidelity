"""Compare uniform decimal rounding with a topology-checked coordinate search."""
from fractions import Fraction
from topology import signature, verify
from pathsyntax import parse, serialize

def rounded(value,digits):
    scale=10**digits
    return Fraction(round(value*scale),scale)

def uniform(source,digits):
    return tuple(tuple((rounded(x,digits),rounded(y,digits)) for x,y in ring) for ring in source)

def report(source,candidate,budget, *, keep_directions=False):
    out={"path":serialize(candidate),"bytes":len(serialize(candidate).encode("ascii"))}
    try:
        out["squared_displacement"]=str(verify(source,candidate,budget,keep_directions=keep_directions))
        out["passes"]=True
    except ValueError as e:
        out.update(passes=False, reason=str(e))
    return out

def _groups(source, grouped):
    """Freeze coordinate groups by original value, even across rings."""
    if not grouped:
        for r, ring in enumerate(source):
            for v, point in enumerate(ring):
                for axis, value in enumerate(point):
                    yield axis, value, ((r, v),)
        return
    groups = {}
    for r, ring in enumerate(source):
        for v, point in enumerate(ring):
            for axis, value in enumerate(point):
                groups.setdefault((axis, value), []).append((r, v))
    for axis, value in sorted(groups):
        yield axis, value, groups[axis, value]


def _move(path, axis, vertices, value):
    rings = list(path)
    changed = {}
    for r, v in vertices:
        if r not in changed:
            changed[r] = list(path[r])
        x, y = path[r][v]
        changed[r][v] = (value, y) if axis == 0 else (x, value)
    for r, ring in changed.items():
        rings[r] = tuple(ring)
    return tuple(rings)


def compress(source, budget, places=3, *, keep_directions=False):
    """Deterministic, bounded local search; not a global minimum."""
    signature(source)
    if budget<0 or not 0<=places<=6:
        raise ValueError("budget must be nonnegative and places must be 0..6")
    best=source
    initial=len(serialize(best))
    for precision in range(places+1):
        trial=uniform(source,precision)
        try:
            verify(source,trial,budget,keep_directions=keep_directions)
        except ValueError:
            continue
        if len(serialize(trial))<len(serialize(best)):
            best=trial
    best_len=len(serialize(best))
    groups = list(_groups(source, keep_directions))
    while True:
        choice = None
        for axis, value, vertices in groups:
            r, v = vertices[0]
            for precision in range(places + 1):
                proposal = rounded(value, precision)
                # The one-axis change alone is a lower bound on vertex drift.
                if best[r][v][axis] == proposal or abs(proposal - value) > budget:
                    continue
                trial = _move(best, axis, vertices, proposal)
                trial_len = len(serialize(trial))
                if trial_len >= best_len or (choice and trial_len >= choice[0]):
                    continue
                try:
                    verify(source, trial, budget, keep_directions=keep_directions)
                except ValueError:
                    continue
                choice = (trial_len, trial)
        if not choice:
            break
        best_len,best=choice
    assert best_len<=initial
    return best

def main():
    import argparse,json
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("path",help="an absolute linear compound SVG d value")
    cli.add_argument("--budget",required=True,type=Fraction,help="maximum Euclidean vertex displacement")
    cli.add_argument("--places",default=3,type=int)
    cli.add_argument("--keep-directions",action="store_true",
                     help="move equal axis coordinates together; preserve horizontal/vertical edges "
                          "and reject turns of 90 degrees or more from original directions")
    args=cli.parse_args()
    try:
        rings=parse(args.path)
        options = {"keep_directions": args.keep_directions}
        candidate=compress(rings,args.budget,args.places,**options)
        result={"original":report(rings,rings,args.budget,**options),
                "uniform":{str(i):report(rings,uniform(rings,i),args.budget,**options)
                           for i in range(args.places+1)},
                "adaptive":report(rings,candidate,args.budget,**options)}
        if args.keep_directions:
            result["keep_directions"] = True
    except ValueError as e:
        cli.error(str(e))
    print(json.dumps(result,sort_keys=True,indent=2))

if __name__=="__main__":
    main()
