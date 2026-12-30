"""Review full-font native captures against the generated fixture approval."""
import json,sys
from pathlib import Path
from font_outline_receipt import review

def aggregate(approval,capture):
    selected={f["path"]:f for f in capture["fonts"]}
    if len(selected)!=len(capture["fonts"]) or set(selected)!={f["path"] for f in approval["fonts"]}:raise ValueError("font roster")
    report={}
    for fmt in ("CFF","CFF2"):
        rows=[]
        for a in approval["fonts"]:
            if a["format"]!=fmt:continue
            b=selected[a["path"]]
            if b["format"]!=fmt or not b["parsed"]:raise ValueError("full font parse")
            rows.append(review({k:a[k] for k in ("sha256","upem","glyphs")},{k:b[k] for k in ("sha256","upem","glyphs")}))
        if not all(r["font_identity_matched"] and r["missing"]==r["extra"]==0 for r in rows):raise ValueError("font or glyph identity")
        report[fmt]={"fonts":len(rows),**{k:sum(r[k] for r in rows) for k in
           ("approved_glyphs","centerline_commands_matched","closed_outline_matched","unavailable","closure_only_mismatch")}}
    return report
if __name__=="__main__":
    a=json.loads(Path(sys.argv[1]).read_text())
    result={name:aggregate(a,json.loads(Path(path).read_text())) for name,path in zip(("release","master","candidate"),sys.argv[2:])}
    if len(result)!=3:raise SystemExit("three captured routes required")
    print(json.dumps(result,indent=2,sort_keys=True))
