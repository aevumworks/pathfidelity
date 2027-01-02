"""Strict calendar preflight for a small explicit Mermaid Gantt subset."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys

LIMIT=65536
TASK=re.compile(r"([^:\n]+)\s*:\s*([A-Za-z][A-Za-z0-9_-]*),\s*(\d{4}-\d{2}-\d{2}),\s*(\d{4}-\d{2}-\d{2}|[1-9]\d{0,3}d)\s*$")

def review(raw):
    if len(raw)>LIMIT:
        raise ValueError("source size")
    lines=raw.decode("utf-8-sig").splitlines()
    if not lines or lines[0].strip()!="gantt":
        raise ValueError("expected gantt header")
    have_format=False
    seen=set()
    rows=[]
    for n,line in enumerate(lines[1:],2):
        text=line.strip()
        if not text or text.startswith("%%"):
            if text.startswith("%%{"):
                raise ValueError("directives unsupported")
            continue
        if ";" in text or "%%" in text:
            raise ValueError("inline statements or comments unsupported")
        if text=="dateFormat YYYY-MM-DD" and not seen and not have_format:
            have_format=True
            continue
        if text=="todayMarker off" or text.startswith("title ") or text.startswith("section "):
            continue
        match=TASK.fullmatch(text)
        if not have_format or not match:
            raise ValueError(f"unsupported line {n}")
        _,key,start,end=match.groups()
        if key in seen:
            raise ValueError("duplicate task id")
        seen.add(key)
        reasons=[]
        parsed=[]
        for field,value in (("start",start),("end",end)):
            if field=="end" and value.endswith("d"):
                continue
            try:
                parsed.append(date.fromisoformat(value))
            except ValueError:
                reasons.append({"field":field,"value":value,"reason":"invalid-calendar-date"})
        if len(parsed)==2 and parsed[1]<=parsed[0]:
            reasons.append({"field":"end","value":end,"reason":"not-after-start"})
        rows.append({"id":key,"line":n,"reasons":reasons})
    if not have_format or not rows:
        raise ValueError("explicit date format and tasks required")
    return {"matched":all(not r["reasons"] for r in rows),"tasks":rows}

def main(args=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("--source-sha256",required=True)
    a=p.parse_args(args)
    try:
        with a.source.open("rb") as f:
            raw=f.read(LIMIT+1)
        if hashlib.sha256(raw).hexdigest()!=a.source_sha256:
            raise ValueError("source digest")
        result=review(raw)
        print(json.dumps(result))
        return 0 if result["matched"] else 1
    except (OSError,ValueError) as exc:
        print(json.dumps({"unavailable":str(exc)}))
        return 2
if __name__=="__main__":
    sys.exit(main())
