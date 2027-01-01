"""Make a technical SVG comparison from actual Three.js CPU projections."""
import argparse,json,subprocess
from pathlib import Path
from active_mesh_bounds import read
from active_mesh_frame import fit

ROOT=Path(__file__).resolve().parent
PIN='13b24deda662bbdabc00edd08be6de32f9bd8eddb6428a4197384a626f8a402b'


def preview(module):
    plan=read(ROOT/'examples/active-mesh/plan.json',PIN)
    allplan={**plan,'start':0,'count':len(plan['indices'] or plan['positions'])}
    frames=[fit(allplan,1.6),fit(plan,1.6)]
    result=json.loads(subprocess.check_output(['node',str(ROOT/'active_mesh_preview_native.mjs'),module],input=json.dumps(dict(plan=plan,frames=frames)).encode()))
    assert all(r['matched'] and len(r['points'])==3 for r in result['frames'])
    lines=['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="405" viewBox="0 0 920 405">',
        '<rect width="920" height="405" fill="#101a29"/>',
        '<g font-family="system-ui, sans-serif" fill="#eaf4ff">',
        '<text x="32" y="39" font-size="26" font-weight="600">Fit the active triangle, not the buffer</text>',
        '<text x="32" y="64" font-size="14" fill="#a2b7cd">Same geometry · same viewport · actual CPU projection</text>']
    for i,r in enumerate(result['frames']):
        x=32+i*440;y=114;w=416;h=260
        title=('Whole allocation fit','Active triangle fit')[i]
        lines.append(f'<text x="{x}" y="100" font-size="18" font-weight="600">{title}</text>')
        lines.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#19283a" stroke="#51647b"/>')
        lines.append(f'<rect x="{x+w*.1:.2f}" y="{y+h*.1:.2f}" width="{w*.8:.2f}" height="{h*.8:.2f}" fill="none" stroke="#657e93" stroke-dasharray="5 5"/>')
        coords=[(x+(a+1)*w/2,y+(1-b)*h/2) for a,b,c in r['points']]
        path='M'+' L'.join(f'{a:.3f} {b:.3f}' for a,b in coords)+' Z'
        lines.append(f'<path d="{path}" fill="#5ed7dd" fill-opacity=".65" stroke="#96fafa" stroke-width="1.5"/>')
        for a,b in coords:lines.append(f'<circle cx="{a:.3f}" cy="{b:.3f}" r="2.5" fill="#f2ffff"/>')
        bbox=[(max(p[j] for p in r['points'])-min(p[j] for p in r['points']))*50 for j in (0,1)]
        lines.append(f'<text x="{x}" y="395" fill="#a2b7cd" font-size="13">Projected triangle spans {bbox[0]:.1f}% width × {bbox[1]:.1f}% height</text>')
    return result,'\n'.join(lines+['</g>','</svg>',''])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('module');p.add_argument('svg');a=p.parse_args();result,svg=preview(a.module)
    with Path(a.svg).open('x',encoding='utf8',newline='\n') as f:f.write(svg)
    print(json.dumps(result,sort_keys=True,separators=(',',':')))
