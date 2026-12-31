"""Review declared SVG recoloring states and independently sampled opaque swatches."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
MAX_BYTES = 2_000_000
COLOR = re.compile(r"#[0-9a-f]{6}")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_.-]{0,127}")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    with Path(path).open("rb") as f:
        raw = f.read(MAX_BYTES+1)
    if len(raw) > MAX_BYTES:
        raise ValueError("input budget")
    return raw


def parse_json(raw):
    def unique(pairs):
        obj = {}
        for k,v in pairs:
            if k in obj:
                raise ValueError("duplicate JSON field")
            obj[k] = v
        return obj
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def validate(plan):
    if type(plan) is not dict or set(plan) != {"context_nodes","samples","states"}:
        raise ValueError("explicit palette plan")
    nodes,samples,states = (plan[k] for k in ("context_nodes","samples","states"))
    if type(nodes) is not dict or not 1 <= len(nodes) <= 16:
        raise ValueError("bounded context IDs")
    if any(type(k) is not str or not IDENT.fullmatch(k) or v not in ("svg","defs","g")
           for k,v in nodes.items()):
        raise ValueError("explicit SVG context tag")
    if type(samples) is not dict or not 1 <= len(samples) <= 128:
        raise ValueError("sample roster")
    for label,xy in samples.items():
        if (type(label) is not str or not IDENT.fullmatch(label) or type(xy) is not list
                or len(xy)!=2 or any(type(v) is not int or not 0<=v<4096 for v in xy)):
            raise ValueError("bounded sample coordinates")
    if type(states) is not dict or not 2 <= len(states) <= 64:
        raise ValueError("multi-state plan")
    seen_contexts=set()
    for label,state in states.items():
        if type(label) is not str or not IDENT.fullmatch(label) or type(state) is not dict or set(state)!={"colors","expected"}:
            raise ValueError("state shape")
        colors,expected=state["colors"],state["expected"]
        if type(colors) is not dict or set(colors)!=set(nodes) or type(expected) is not dict or set(expected)!=set(samples):
            raise ValueError("complete state roster")
        if any(type(v) is not str or not COLOR.fullmatch(v) for v in (*colors.values(),*expected.values())):
            raise ValueError("canonical opaque RGB")
        key=tuple(sorted(colors.items()))
        if key in seen_contexts:
            raise ValueError("distinct palette assignments required")
        seen_contexts.add(key)
    return nodes,samples,states


def parse_asset(raw,nodes):
    if type(raw) is not bytes or len(raw)>MAX_BYTES:
        raise ValueError("bounded SVG source")
    source=raw.decode("utf-8")
    if "<!DOCTYPE" in source.upper() or "<!ENTITY" in source.upper():
        raise ValueError("plain SVG document required")
    root=ET.fromstring(source)
    if root.tag != "{"+SVG+"}svg":
        raise ValueError("SVG root")
    found={}
    for e in root.iter():
        ident=e.get("id")
        if ident in nodes:
            found.setdefault(ident,[]).append(e)
    wrong=[]
    for ident,tag in nodes.items():
        v=found.get(ident,[])
        if len(v)!=1 or v[0].tag!="{"+SVG+"}"+tag:
            wrong.append(ident)
    return root,found,wrong


def resolved_inputs(plan,raw):
    nodes,_,states=validate(plan)
    _,_,wrong=parse_asset(raw,nodes)
    if wrong:
        return wrong,{}
    outputs={}
    for name,state in states.items():
        root,found,_=parse_asset(raw,nodes)
        for ident,color in state["colors"].items():
            found[ident][0].set("color",color)
        outputs[name]=ET.tostring(root,encoding="utf-8")
    return [],outputs


def review(plan,raw,observed):
    _,samples,states=validate(plan)
    wrong,inputs=resolved_inputs(plan,raw)
    if type(observed) is not dict or set(observed)!={"asset_sha256","states"} or type(observed["states"]) is not dict:
        raise ValueError("observed report shape")
    digest=observed["asset_sha256"]
    if type(digest) is not str or not re.fullmatch(r"[0-9a-f]{64}",digest):
        raise ValueError("asset digest")
    got=observed["states"]
    missing=sorted(set(states)-set(got))
    unexpected=sorted(set(got)-set(states))
    wrong_inputs=[];wrong_samples=[]
    for k,row in got.items():
        if (type(row) is not dict or set(row)!={"input_sha256","samples"}
                or type(row["input_sha256"]) is not str or not re.fullmatch(r"[0-9a-f]{64}",row["input_sha256"])
                or type(row["samples"]) is not dict or len(row["samples"])>128):
            raise ValueError("state report shape")
        for sample,value in row["samples"].items():
            if type(sample) is not str or not IDENT.fullmatch(sample) or type(value) is not list or len(value)!=4 or any(type(x) is not int or not 0<=x<=255 for x in value):
                raise ValueError("RGBA sample")
        if k not in states:
            continue
        if k not in inputs or sha(inputs[k])!=row["input_sha256"]:
            wrong_inputs.append(k)
        values=row["samples"]
        for label in sorted(set(samples)|set(values)):
            want=states[k]["expected"].get(label)
            expected=list(bytes.fromhex(want[1:]))+[255] if want is not None else None
            if expected is None or values.get(label)!=expected:
                wrong_samples.append([k,label])
    match_digest=digest==sha(raw)
    return {"matched":not(wrong or missing or unexpected or wrong_inputs or wrong_samples) and match_digest,
            "asset_digest_matches":match_digest,"missing_or_wrong_context_ids":sorted(wrong),
            "missing_states":missing,"unexpected_states":unexpected,
            "wrong_derived_input_states":sorted(wrong_inputs),"wrong_samples":wrong_samples}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan");p.add_argument("asset");p.add_argument("observed")
    p.add_argument("--require-plan-sha256",required=True);a=p.parse_args()
    try:
        plan=read(a.plan)
        if sha(plan)!=a.require_plan_sha256:
            raise ValueError("approved plan digest")
        r=review(parse_json(plan),read(a.asset),parse_json(read(a.observed)))
    except (ValueError,TypeError,OSError,UnicodeError,RecursionError,ET.ParseError):
        p.exit(2,"palette evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["matched"])


if __name__=="__main__":raise SystemExit(main())
