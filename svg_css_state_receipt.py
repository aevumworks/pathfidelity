"""Read-only receipt over explicitly captured viewport/hover color samples."""
import argparse
import json
from pathlib import Path

def roster(rows):
    if type(rows) is not list or not 1<=len(rows)<=4096:raise ValueError("bounded state roster")
    result={}
    for row in rows:
        if type(row) is not dict or set(row)!={"id","width","hovered","fill","pixel"}:
            raise ValueError("explicit state and color sample required")
        name,width,hovered,fill,pixel=(row[k] for k in ("id","width","hovered","fill","pixel"))
        if type(name) is not str or not name or len(name)>256 or type(width) is not int or not 1<=width<=16384 or type(hovered) is not bool or type(fill) is not str or len(fill)>128:
            raise ValueError("invalid capture state")
        if type(pixel) is not list or len(pixel)!=3 or any(type(v) is not int or not 0<=v<=255 for v in pixel):raise ValueError("RGB sample")
        key=(name,width,hovered)
        if key in result:raise ValueError("duplicate state")
        result[key]=(fill,pixel)
    return result

def receipt(approved,observed):
    a=roster(approved);b=roster(observed)
    diffs=[]
    for key in sorted(a.keys()|b.keys()):
        fields=[]
        if key not in a:fields=["unexpected_state"]
        elif key not in b:fields=["missing_state"]
        else:fields=[k for i,k in enumerate(("fill","pixel")) if a[key][i]!=b[key][i]]
        if fields:diffs.append({"id":key[0],"width":key[1],"hovered":key[2],"different_fields":fields})
    return {"matched":not diffs,"approved_states":len(a),"observed_states":len(b),"differences":diffs}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("approved",type=Path);p.add_argument("observed",type=Path);a=p.parse_args()
    def read(path):
        with path.open("rb") as f:data=f.read(2*1024*1024+1)
        if len(data)>2*1024*1024:raise ValueError("file budget")
        return json.loads(data)
    try:r=receipt(read(a.approved),read(a.observed))
    except (ValueError,OSError,TypeError,RecursionError):p.exit(2,"SVG state evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["matched"])
if __name__=="__main__":raise SystemExit(main())
