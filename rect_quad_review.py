"""Read-only, plan-pinned batch review of reported containment decisions.

Exit 0 match, 1 discrepancy, 2 unavailable/invalid. JSON is bounded, exact
UTF-8 and rejects duplicate keys. The report is evidence of supplied
decisions, not proof of how the producer obtained them.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
from rect_quad_receipt import rect_quad_receipt

MAX_BYTES = 2 * 1024 * 1024
MAX_CASES = 10000
MAX_COORD = 10**15


def read(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES+1)
    if len(raw) > MAX_BYTES:
        raise ValueError("input too large")
    return raw


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pairs(items):
    out = {}
    for key, value in items:
        if key in out:
            raise ValueError("duplicate JSON key")
        out[key] = value
    return out


def reject_constant(value):
    raise ValueError("non-finite JSON value")


def decode(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                      parse_constant=reject_constant)


def schema(obj, keys):
    if type(obj) is not dict or set(obj) != set(keys):
        raise ValueError("unexpected fields")


def indexed(rows):
    if type(rows) is not list or not 1 <= len(rows) <= MAX_CASES:
        raise ValueError("invalid roster size")
    out = {}
    for row in rows:
        if type(row) is not dict:
            raise ValueError("invalid row")
        key = row.get("id")
        if type(key) is not str or not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", key) or key in out:
            raise ValueError("invalid or duplicate case ID")
        out[key] = row
    return out


def coords(values, size):
    if type(values) is not list or len(values) != size or any(
        type(v) is not int or abs(v) > MAX_COORD for v in values
    ):
        raise ValueError("coordinate outside supported integer profile")
    return values


def review(raw_plan, approved_sha, raw_candidate):
    if not re.fullmatch(r"[0-9a-f]{64}", approved_sha) or digest(raw_plan) != approved_sha:
        raise ValueError("approved plan SHA-256 mismatch")
    plan, candidate = decode(raw_plan), decode(raw_candidate)
    schema(plan, ("schema","cases"))
    schema(candidate, ("schema","plan_sha256","decisions"))
    if plan["schema"] != "rect-quad-plan-v1" or candidate["schema"] != "rect-quad-decisions-v1":
        raise ValueError("unsupported schema")
    if candidate["plan_sha256"] != approved_sha:
        raise ValueError("stale producer plan")
    expected, observed = indexed(plan["cases"]), indexed(candidate["decisions"])
    if set(expected) != set(observed):
        raise ValueError("case roster mismatch")
    rows = []
    for id in sorted(expected):
        src,dst = expected[id],observed[id]
        schema(src, ("id","quad","rect"))
        schema(dst, ("id","contained"))
        if type(src["quad"]) is not list or len(src["quad"]) != 4 or type(dst["contained"]) is not bool:
            raise ValueError("invalid quad or decision")
        q = [coords(p,2) for p in src["quad"]]
        r = coords(src["rect"],4)
        result = rect_quad_receipt(q,r)
        if result["contained"] != dst["contained"]:
            rows.append({"id":id,"expected":result["contained"],
                         "reported":dst["contained"],"outside_corners":result["outside_corners"]})
    return {"plan_sha256":approved_sha,"candidate_sha256":digest(raw_candidate),
            "checked":len(expected),"mismatches":rows,"status":"different" if rows else "match"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan")
    parser.add_argument("approved_sha256")
    parser.add_argument("candidate")
    args = parser.parse_args()
    try:
        report = review(read(args.plan),args.approved_sha256,read(args.candidate))
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as exc:
        print(json.dumps({"status":"unavailable","error":type(exc).__name__}))
        return 2
    print(json.dumps(report,sort_keys=True))
    return int(report["status"] != "match")


if __name__ == "__main__":
    raise SystemExit(main())
