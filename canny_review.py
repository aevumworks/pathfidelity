"""Read-only strict threshold diagnostic; not a universal Canny specification."""
import argparse
import json
import re
from canny_isolated_receipt import expected
from rect_quad_review import read, digest, decode, schema, indexed

def review(plan_raw, sha, candidate_raw):
    if not re.fullmatch(r"[0-9a-f]{64}", sha) or digest(plan_raw) != sha:
        raise ValueError("approved plan SHA-256 mismatch")
    plan, candidate = decode(plan_raw), decode(candidate_raw)
    schema(plan, ("schema", "cases"))
    schema(candidate, ("schema", "plan_sha256", "decisions"))
    if plan["schema"] != "canny-isolated-plan-v1" or candidate["schema"] != "canny-isolated-output-v1" or candidate["plan_sha256"] != sha:
        raise ValueError("unsupported schema or stale plan")
    cases, decisions = indexed(plan["cases"]), indexed(candidate["decisions"])
    if set(cases) != set(decisions):
        raise ValueError("case roster mismatch")
    rows = []
    for name, case in sorted(cases.items()):
        schema(case, ("id","dx","dy","threshold","l2","width","mode"))
        width = case["width"]
        if type(width) is not int or not 5 <= width <= 4096 or case["mode"] not in ("optimized-off","optimized-ipp","optimized-noipp"):
            raise ValueError("unsupported fixture")
        want = [[2,width//2]] if expected(case["dx"],case["dy"],case["threshold"],case["l2"]) else []
        row = decisions[name]
        schema(row, ("id","native","halved","ipp_enabled"))
        if type(row["ipp_enabled"]) is not bool:
            raise ValueError("invalid IPP state")
        outcomes = {}
        for variant in ("native","halved"):
            data = row[variant]
            schema(data, ("shape","dtype","edges"))
            if data["shape"] != [5,width] or any(type(x) is not int for x in data["shape"]) or data["dtype"] != "uint8":
                raise ValueError("unexpected output shape or type")
            edges = data["edges"]
            if type(edges) is not list or len(edges) > 5*width:
                raise ValueError("invalid edges")
            for xy in edges:
                if type(xy) is not list or len(xy)!=2 or any(type(x) is not int for x in xy) or not (0<=xy[0]<5 and 0<=xy[1]<width):
                    raise ValueError("invalid edge coordinate")
            if edges != sorted(edges) or len(edges) != len({tuple(x) for x in edges}):
                raise ValueError("noncanonical edge roster")
            outcomes[variant] = edges == want
        rows.append({"id":name, "ipp_enabled":row["ipp_enabled"], **outcomes})
    return {"cases":len(rows),"native_match":sum(x["native"] for x in rows),"halved_match":sum(x["halved"] for x in rows),"rows":rows}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan");p.add_argument("candidate");p.add_argument("--approved-sha256",required=True)
    a=p.parse_args()
    try:
        result=review(read(a.plan),a.approved_sha256,read(a.candidate))
    except (ValueError,OSError,RecursionError) as e:
        print(json.dumps({"error":str(e)}));return 2
    print(json.dumps(result,sort_keys=True,indent=2))
    return int(result["native_match"] != result["cases"] or result["halved_match"] != result["cases"])
if __name__=="__main__":
    raise SystemExit(main())
