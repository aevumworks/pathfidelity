"""Build a self-contained demonstration from the authored, pinned capture only."""
import argparse
from html import escape
import json
from pathlib import Path
from urllib.parse import quote

ROOT=Path(__file__).resolve().parent


def build():
    fixtures=json.loads((ROOT/"inline-ids-captured.json").read_text())["variants"]
    cases=[
        ("isolated","01 · Independent images","Both are correct","Separate image documents have separate namespaces.","default_prefix",False),
        ("collision","02 · Inline, default prefix","Collision: second swatch changes","Both gradients become badge_svg__a; the second refers to the first in the tested browser.","default_prefix",True),
        ("fixed","03 · Inline, explicit prefixes","Both are correct again","Unique light-badge and dark-badge namespaces keep the references distinct.","explicit_prefix",True),
    ]
    cards=[]
    for key,title,status,body,variant,inline in cases:
        svgs=fixtures[variant]
        slots=[]
        for i,svg in enumerate(svgs):
            art=svg if inline else '<img alt="" src="data:image/svg+xml,'+quote(svg,safe="")+'">'
            slots.append(f'<span class="sample" data-slot="{i}">{art}</span>')
        inner='<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:#fff}body{display:flex;gap:20px;padding:10px}.sample{display:block;width:72px;height:72px}svg,img{display:block;width:72px;height:72px;border-radius:9px}</style></head><body>'+''.join(slots)+'</body></html>'
        cards.append(f'<section><div class="info"><h2>{title}</h2><strong class="status {key}">{status}</strong><p>{body}</p></div><div class="preview"><iframe id="{key}" title="{title}" sandbox="allow-same-origin" srcdoc="{escape(inner,quote=True)}"></iframe><div class="labels"><span>Asset A</span><span>Asset B</span></div></div></section>')
    return '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>When SVG IDs collide | PathFidelity</title>
<style>
:root{color-scheme:light;--ink:#162536;--muted:#526373;--line:#dbe2e9;--paper:#f1f5f8}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:760px;margin:auto;padding:32px 20px}header{padding:0 0 20px}
.eyebrow{font-size:12px;letter-spacing:.15em;text-transform:uppercase;color:#436681;font-weight:700}
h1{font-size:clamp(30px,5vw,44px);line-height:1.12;margin:10px 0 10px;letter-spacing:-.035em}
.lede{color:var(--muted);max-width:64ch;margin:0}
section{display:flex;align-items:center;gap:24px;justify-content:space-between;background:white;border:1px solid var(--line);border-radius:16px;padding:18px 24px;margin:12px 0}
.info{min-width:0}h2{font-size:17px;margin:0 0 8px}.status{font-size:12px;color:#245445;background:#e6f4ec;padding:4px 8px;border-radius:5px}.status.collision{color:#8b332e;background:#fcece7}
p{margin:8px 0 0;color:var(--muted);font-size:14px}
.preview{flex:0 0 196px}.labels{display:flex;gap:20px;padding:0 10px;font:12px/1.2 system-ui,sans-serif;color:var(--muted)}.labels span{width:72px;text-align:center}
iframe{display:block;border:0;width:196px;height:92px;background:white}
footer{color:var(--muted);font-size:12px;margin-top:20px}code{font-size:.9em}
@media(max-width:560px){main{padding:20px 12px}section{flex-direction:column;align-items:flex-start;gap:12px;padding:16px}.preview{flex:0 0 auto}}
</style></head>
<body><main><header><div class="eyebrow">PathFidelity · Reproducible SVG lab</div><h1>Two icons. One ID. Wrong color.</h1><p class="lede">The same independently optimized SVGs can change appearance when assembled inline. This offline demonstration uses the actual SVGO 4.0.0 capture.</p></header>
'''+ "\n".join(cards)+'''
<footer>Each row is isolated in its own frame to avoid cross-row interference. Enlarged for inspection; exact 24×24 pixel evidence and the position-matched controls are in <code>inline-ids-observed.json</code>. Actual behavior can differ by browser. No network requests or executable scripts are needed by this page.</footer>
</main></body></html>
'''


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    path=ROOT/"inline-ids-demo.html";data=build()
    if a.check:
        if path.read_text(encoding="utf-8")!=data:raise SystemExit("generated demo differs")
    else:path.write_text(data,encoding="utf-8")


if __name__=="__main__":main()
