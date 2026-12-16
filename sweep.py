"""Deterministic development sweep; all assets are synthetic, not a holdout."""
from fractions import Fraction as F
import json,random
from calibrate import compress, report, uniform

def cases(seed=616, count=40):
    rng=random.Random(seed)
    for j in range(count):
        def n(lo,hi):
            return F(rng.randint(lo,hi),10000)
        # Left-side clearance around the 2-decimal rounding threshold.
        gap=n(10,95)
        x=F(1)+n(0,28)
        outer=((x,F(0)),(9+n(0,49),n(0,49)),(F(9),9+n(840,1159)),(x,F(9)))
        inner=((x+gap,F(2)),(x+gap,F(8)),(7+n(51,96),F(8)),(7+n(51,96),F(2)))
        yield (outer,inner if j%2 else inner[::-1])

def generate():
    budget=F(71,10000)
    methods=("uniform-2","uniform-3","uniform-4","adaptive")
    ledger={k:{"passes":0,"bytes_all":0,"bytes_in_valid_pairs":0} for k in methods}
    equal_or_smaller_rescues=0
    ideal_uniform_total=0
    strict_wins=0
    comparable=0
    for source in cases():
        candidates={f"uniform-{p}":report(source,uniform(source,p),budget) for p in (2,3,4)}
        candidates["adaptive"]=report(source,compress(source,budget,4),budget)
        ideal=min([report(source,source,budget)["bytes"]]+[r["bytes"] for k,r in candidates.items() if k.startswith("uniform") and r["passes"]])
        ideal_uniform_total+=ideal
        strict_wins+=candidates["adaptive"]["bytes"]<ideal
        if candidates["adaptive"]["passes"]:
            assert candidates["adaptive"]["bytes"]<=report(source,source,budget)["bytes"]
        for k,v in candidates.items():
            ledger[k]["passes"]+=v["passes"]
            ledger[k]["bytes_all"]+=v["bytes"]
        if all(candidates[k]["passes"] for k in ("uniform-3","adaptive")):
            comparable+=1
            for k in ("uniform-3","adaptive"):
                ledger[k]["bytes_in_valid_pairs"]+=candidates[k]["bytes"]
        if (candidates["adaptive"]["passes"] and not candidates["uniform-2"]["passes"]
            and candidates["adaptive"]["bytes"] <= candidates["uniform-2"]["bytes"]):
            equal_or_smaller_rescues+=1
    return dict(seed=616,cases=40,budget=str(budget),comparison_pairs_3dp=comparable,
                best_passing_uniform_2_to_4_or_original_bytes=ideal_uniform_total,
                adaptive_wins_against_best_passing_uniform=strict_wins,
                same_size_or_smaller_rescues_relative_to_2dp=equal_or_smaller_rescues,results=ledger)

if __name__=="__main__":
    print(json.dumps(generate(),sort_keys=True,indent=2))
