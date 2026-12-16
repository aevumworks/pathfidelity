"""Compare uniform decimal rounding with a topology-checked coordinate search."""
from fractions import Fraction
from topology import signature, verify
from pathsyntax import parse, serialize

def rounded(value,digits):
    scale=10**digits
    return Fraction(round(value*scale),scale)

def uniform(source,digits):
    return tuple(tuple((rounded(x,digits),rounded(y,digits)) for x,y in ring) for ring in source)

def report(source,candidate,budget):
    out={"path":serialize(candidate),"bytes":len(serialize(candidate).encode("ascii"))}
    try:
        out["squared_displacement"]=str(verify(source,candidate,budget))
        out["passes"]=True
    except ValueError as e:
        out.update(passes=False, reason=str(e))
    return out

def compress(source, budget, places=3):
    """Deterministic, bounded local search; not a global minimum."""
    signature(source)
    if budget<0 or not 0<=places<=6:
        raise ValueError("budget must be nonnegative and places must be 0..6")
    best=source
    initial=len(serialize(best))
    for precision in range(places+1):
        trial=uniform(source,precision)
        try:
            verify(source,trial,budget)
        except ValueError:
            continue
        if len(serialize(trial))<len(serialize(best)):
            best=trial
    best_len=len(serialize(best))
    while True:
        choice=None
        for r,ring in enumerate(source):
            for v,point in enumerate(ring):
                for a,val in enumerate(point):
                    for p in range(places+1):
                        proposal=rounded(val,p)
                        x=list(best[r][v])
                        if x[a]==proposal:
                            continue
                        x[a]=proposal
                        new_ring=best[r][:v]+(tuple(x),)+best[r][v+1:]
                        trial=best[:r]+(new_ring,)+best[r+1:]
                        trial_len=len(serialize(trial))
                        if trial_len>=best_len or (choice and trial_len>=choice[0]):
                            continue
                        try:
                            verify(source,trial,budget)
                        except ValueError:
                            continue
                        choice=(trial_len,trial)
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
    args=cli.parse_args()
    try:
        rings=parse(args.path)
        candidate=compress(rings,args.budget,args.places)
        result={"original":report(rings,rings,args.budget),
                "uniform":{str(i):report(rings,uniform(rings,i),args.budget)
                           for i in range(args.places+1)},
                "adaptive":report(rings,candidate,args.budget)}
    except ValueError as e:
        cli.error(str(e))
    print(json.dumps(result,sort_keys=True,indent=2))

if __name__=="__main__":
    main()
