"""Draw the pinned 25-point image-grid capture; straight segments are illustrative."""
import hashlib
import json
from pathlib import Path
from try_radial_lens import PIN

raw=Path(__file__).with_name("radial-lens-demo.json").read_bytes()
if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError("capture pin")
d=json.loads(raw);positions=(-6,-3,0,3,6)
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="410" viewBox="0 0 900 410" role="img" aria-label="Ideal and radially distorted image grids">',
'<rect width="900" height="410" fill="#101827"/>',
'<text x="28" y="34" font-family="sans-serif" font-size="20" font-weight="bold" fill="#f1f5f9">Same pixel grid, different lens mapping</text>']
for i,(title,rows,color) in enumerate([("Ideal image coordinates",d["plan"]["points"],"#8bbbf0"),("Measured OpenCV radial mapping",d["actual"]["points"],"#f4b768")]):
    offset=20+440*i
    parts.append(f'<rect x="{offset}" y="55" width="420" height="320" rx="10" fill="#1a283b" stroke="#334155"/>')
    parts.append(f'<text x="{offset+12}" y="80" font-family="sans-serif" font-size="14" fill="#f8fafc">{title}</text>')
    pts={r["id"]:(offset+20+float(r["xy"][0])*.51,100+float(r["xy"][1])*.48) for r in rows}
    for axis in (0,1):
        for a in positions:
            names=[f"{a}:{b}" if axis==0 else f"{b}:{a}" for b in positions]
            xy=" ".join(f"{pts[name][0]:.3f},{pts[name][1]:.3f}" for name in names)
            parts.append(f'<polyline points="{xy}" stroke="{color}" stroke-width="1.6" fill="none"/>')
    for x,y in pts.values():
        parts.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="3" fill="{color}"/>')
parts.append('<text x="28" y="397" font-family="sans-serif" font-size="12" fill="#cbd5e1">25 invented planar points · straight connectors are illustrative, not an actual image resampling</text></svg>')
print("\n".join(parts))
