"""Verify selected Mermaid 13 class-node title strings in actual SVG."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

SVG="{http://www.w3.org/2000/svg}"
LIMIT=4*1024*1024

def read(path):
    with Path(path).open("rb") as f:
        data=f.read(LIMIT+1)
    if len(data)>LIMIT:
        raise ValueError("file budget")
    return data

def unique(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key]=value
    return result

def validate(plan):
    if not isinstance(plan,dict) or not 1<=len(plan)<=512:
        raise ValueError("explicit title roster")
    for key,value in plan.items():
        if not isinstance(key,str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",key) or not isinstance(value,str) or not value or len(value)>512:
            raise ValueError("unsupported id or label")
    return plan

def extract(raw):
    if len(raw)>LIMIT:
        raise ValueError("SVG size")
    source=raw.decode("utf-8-sig")
    if "<!" in source:
        raise ValueError("unsupported XML declaration")
    doc=ET.fromstring(source)
    if doc.tag!=SVG+"svg":
        raise ValueError("SVG root required")
    titles={}
    for group in doc.iter(SVG+"g"):
        if "node" not in group.get("class","").split():
            continue
        key=group.get("data-id")
        if not key or key in titles:
            raise ValueError("missing or duplicate class node ID")
        nodes=[e for e in group.findall(SVG+"text") if "title" in e.get("class","").split()]
        if len(nodes)!=1:
            raise ValueError("ambiguous title structure")
        title="".join(nodes[0].itertext())
        if not title:
            raise ValueError("missing title text")
        titles[key]=title
    return titles

def review(raw,plan):
    validate(plan)
    actual=extract(raw)
    return {"matched":actual==plan,"missing":sorted(set(plan)-set(actual)),"unexpected":sorted(set(actual)-set(plan)),
            "changed":[{"id":k,"expected":plan[k],"actual":actual[k]} for k in sorted(set(actual)&set(plan)) if plan[k]!=actual[k]]}

def main(args=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("svg",type=Path)
    p.add_argument("plan",type=Path)
    p.add_argument("--plan-sha256",required=True)
    a=p.parse_args(args)
    try:
        raw=read(a.plan)
        if hashlib.sha256(raw).hexdigest()!=a.plan_sha256:
            raise ValueError("plan digest")
        report=review(read(a.svg),json.loads(raw,object_pairs_hook=unique))
        print(json.dumps(report,ensure_ascii=True))
        return 0 if report["matched"] else 1
    except (OSError,ValueError,ET.ParseError,RecursionError) as exc:
        print(json.dumps({"unavailable":str(exc)}))
        return 2
if __name__=="__main__":
    sys.exit(main())
