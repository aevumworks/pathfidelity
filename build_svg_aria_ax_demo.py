"""Build a standalone evidence card from the two actual recorded study files."""
import argparse
import hashlib
from html import escape
import json
from pathlib import Path
from urllib.parse import quote
ROOT=Path(__file__).resolve().parent
ORDER=("fixture","default","preserve","no-cleanup","preserve-both")
LABELS=("Original","Default optimization","Preserve reference IDs","Disable ID cleanup","Preserve IDs + explicit role")

def build():
    raw=(ROOT/"svg-aria-reference-observed.json").read_bytes()
    axraw=(ROOT/"svg-aria-ax-observed.json").read_bytes()
    static=json.loads(raw);ax=json.loads(axraw)
    indexed={r["name"]:r for r in static["rows"]}
    if set(indexed)!=set(ORDER) or set(ax["rows"])!=set(ORDER) or len(indexed)!=len(static["rows"]):
        raise ValueError("study roster")
    if len({r["rgba_sha256"] for r in indexed.values()})!=1:
        raise ValueError("shared raster control unavailable")
    e=lambda v:escape(str(v),quote=True)
    rows=[]
    for key,label in zip(ORDER,LABELS):
        x=indexed[key]["receipt"];y=ax["rows"][key];o=y["observed"]
        flag=lambda v:'<span class="ok">Pass</span>' if v else '<span class="fail">Different</span>'
        rows.append(f'<tr data-case="{key}"><th scope="row">{e(label)}</th><td>{flag(x["matched"])}</td><td>{e(o["role"])}</td><td>{e(o["name"])}</td><td>{e(o["description"])}</td><td>{flag(y["match"])}</td></tr>')
    src=quote((ROOT/"svg-aria-source.svg").read_text(),safe="")
    pin=hashlib.sha256(raw).hexdigest()+" / "+hashlib.sha256(axraw).hexdigest()
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Same pixels, different meaning | PathFidelity</title>
<style>
:root{{color-scheme:light;--ink:#18334b;--muted:#526779;--line:#dfe7ed;--bg:#f1f5f8}}*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.52 system-ui,sans-serif}}
main{{max-width:1100px;margin:auto;padding:38px 22px 60px}}.kicker{{letter-spacing:.12em;text-transform:uppercase;font-size:12px;color:#365777;font-weight:700}}
h1{{font-size:clamp(32px,5vw,55px);line-height:1.13;margin:12px 0 18px;letter-spacing:-.04em}}
p{{max-width:75ch}}.card{{background:white;border:1px solid var(--line);border-radius:16px;padding:20px;margin-top:22px}}
.hero{{display:flex;align-items:center;gap:24px}}.swatch{{width:112px;height:84px;background:#f6f8fa;border:1px solid var(--line);display:grid;place-items:center;border-radius:12px;flex:none}}.swatch img{{width:80px;height:60px}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;min-width:730px;text-align:left}}th,td{{padding:12px;border-bottom:1px solid var(--line);vertical-align:top}}
thead th{{font-size:13px;color:var(--muted)}}.ok,.fail{{padding:3px 8px;border-radius:6px;white-space:nowrap;font-weight:650;font-size:13px}}
.ok{{background:#d9eee4;color:#145135}}.fail{{background:#ffe5d9;color:#852c13}}small{{color:var(--muted)}}code{{word-break:break-all;font-size:11px}}
a{{color:#1c5f9e}}@media(max-width:600px){{.hero{{align-items:flex-start;flex-direction:column}}main{{padding:24px 12px}}.card{{padding:14px}}}}
</style><main><div class="kicker">PathFidelity · Captured experiment</div><h1>Same pixels.<br>Different meaning.</h1>
<p>Five SVG variants rendered identical RGBA bytes in the recorded Inkscape test. The browser's computed accessible name still changed under default optimization.</p>
<section class="card hero"><div class="swatch"><img alt="Original fixture's blue gradient rectangle" src="data:image/svg+xml,{src}"></div><div><h2>One illustration, five deliveries</h2><p>Original source preview only. All five native raster hashes matched; this page does not rerender the other variants.</p></div></section>
<section class="card"><h2>Measured results</h2><div class="scroll"><table><thead><tr><th scope="col">Variant</th><th scope="col">Explicit declaration</th><th scope="col">Computed role</th><th scope="col">Computed name</th><th scope="col">Computed description</th><th scope="col">Browser tuple</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div><p><small>Recorded Chrome {e(ax["browser"])}. All five root nodes were unignored. Static declarations and computed AX properties are distinct checks.</small></p></section>
<section class="card"><h2>Reproduce independently</h2><p>Open this file offline. It displays archived results, not a live accessibility scan or screen-reader certification.</p>
<p><a href="https://github.com/aevumworks/PathFidelity/actions/runs/52984884632/job/164052823183">Native Chrome source job</a> · <a href="https://github.com/aevumworks/PathFidelity/blob/c1b9ae65bf31157947bad0edc6a677284a9c084e/SVG-ARIA-REFERENCE-REVIEW.md">Receipt and testing instructions</a></p><small>Static capture / browser capture SHA-256:</small><br><code>{pin}</code></section></main></html>'''

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    target=ROOT/"svg-aria-ax-demo.html";content=build()
    if a.check:return int(target.read_text(encoding="utf-8")!=content)
    target.write_text(content,encoding="utf-8",newline="\n");return 0
if __name__=="__main__":raise SystemExit(main())
