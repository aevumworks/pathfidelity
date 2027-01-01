"""Generate a compact accessible figure from the existing measured ICC grids."""
import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image

from icc_color_replay import grid_pixels,save,P3,SRGB,sha,P3_PIN,RGB_PIN
from icc_color_receipt import normalized

ROOT=Path(__file__).resolve().parent
KINDS=("cube","warm","cool","midtones","near_black","neutral")
WIDTH=920
HEIGHT=510

def hexcolor(values):return "#"+"".join(f"{v:02x}" for v in values)


def measured():
    p3=P3.read_bytes();srgb=SRGB.read_bytes()
    assert sha(p3)==P3_PIN and sha(srgb)==RGB_PIN
    expected=json.loads((ROOT/"icc-color-observed.json").read_text())
    records={r["kind"]:r["receipt"] for r in expected["records"] if r["mode"]=="relabel_only"}
    rows=[]
    for kind in KINDS:
        im=Image.new("RGB",(64,64));im.putdata(grid_pixels(kind))
        _,converted=normalized(save(im,p3),srgb)
        _,relabeled=normalized(save(im,srgb),srgb)
        distance=[max(abs(converted[i+k]-relabeled[i+k]) for k in range(3)) for i in range(0,len(converted),3)]
        at=distance.index(max(distance)) if max(distance) else len(distance)//2
        assert max(distance)==records[kind]["max_channel_delta"]
        rows.append({"grid":kind,"pixel_index":at,"converted":hexcolor(converted[at*3:at*3+3]),
                     "relabeled":hexcolor(relabeled[at*3:at*3+3]),"max_channel_delta":distance[at]})
    return rows


def figure(rows):
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">',
       '<title id="title">ICC conversion versus relabeling</title>',
       '<desc id="desc">'+escape("Largest observed code differences from six synthetic Display P3 grids, "+", ".join(f"{r['grid']}: converted {r['converted']}, relabeled {r['relabeled']}, difference {r['max_channel_delta']}" for r in rows))+'</desc>',
       '<rect width="920" height="510" rx="18" fill="#111c2c"/>',
       '<g font-family="system-ui, sans-serif" fill="#edf5ff">',
       '<text x="28" y="42" font-size="29" font-weight="700">Assigning a profile is not converting colors.</text>',
       '<text x="28" y="70" font-size="15" fill="#b7c7df">Largest observed channel difference in each 4,096-pixel synthetic grid · sRGB target codes</text>',
       '<g font-size="14" fill="#b7c7df" font-weight="600"><text x="28" y="111">GRID</text><text x="210" y="111">CORRECT CONVERSION</text><text x="477" y="111">RELABEL ONLY</text><text x="760" y="111">MAX Δ CODE</text></g>']
    for i,r in enumerate(rows):
        y=124+55*i
        s += [f'<rect x="19" y="{y}" width="882" height="49" rx="7" fill="{("#19283d" if i%2==0 else "#111c2c")}"/>',
              f'<text x="28" y="{y+31}" font-size="18">{escape(r["grid"].replace("_"," "))}</text>',
              f'<rect x="210" y="{y+7}" width="68" height="35" rx="5" fill="{r["converted"]}" stroke="#a7b4ca"/>',
              f'<text x="291" y="{y+31}" font-size="17">{r["converted"].upper()}</text>',
              f'<rect x="477" y="{y+7}" width="68" height="35" rx="5" fill="{r["relabeled"]}" stroke="#a7b4ca"/>',
              f'<text x="558" y="{y+31}" font-size="17">{r["relabeled"].upper()}</text>',
              f'<text x="760" y="{y+31}" font-size="21" font-weight="700" fill="{("#f9cf85" if r["max_channel_delta"] else "#8de0b1")}">{r["max_channel_delta"]}</text>']
    s += ['<text x="28" y="482" font-size="14" fill="#b7c7df">Measured via pinned profiles + Pillow 13.0.0. Selected maxima, not averages or perceptual ΔE.</text>','</g></svg>']
    return "\n".join(s)+"\n"


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    rows=measured();raw=figure(rows)
    f=ROOT/"examples/icc-profiles/swatches.svg";j=ROOT/"examples/icc-profiles/swatches.json"
    data=json.dumps(rows,sort_keys=True,indent=2)+"\n"
    if a.check:
        assert f.read_text()==raw and j.read_text()==data
    else:
        f.write_text(raw,encoding="utf-8",newline="\n");j.write_text(data,encoding="utf-8",newline="\n")
    print(json.dumps({"checked":len(rows),"max_channel_deltas":[r["max_channel_delta"] for r in rows]},sort_keys=True))

if __name__=="__main__":main()
