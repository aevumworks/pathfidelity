"""Generate a measured pixel figure from the pinned real grayscale PNG."""
from pathlib import Path
import hashlib
import io
from PIL import Image
from text_ink_crop import crop_bytes

ROOT=Path(__file__).resolve().parent/'examples'/'text-ink'
PIN='fe4ac299d886442cc2448023c4a0d53e69d6bcdc3d95b6726efd0fff38b4d7dc'
BOX=[512,82,537,90]


def build():
    raw=ROOT.joinpath('monochrome.png').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError('pinned image changed')
    with Image.open(io.BytesIO(raw)) as im:
        pixels=im.tobytes();width,height=im.size
        plan,safe=crop_bytes(pixels,width,height,BOX,2)
        l,t,r,b=plan['crop_box'];cw,ch=plan['size']
        naive=im.crop(BOX).tobytes();nw,nh=BOX[2]-BOX[0],BOX[3]-BOX[1]
        original={(x,y):pixels[y*width+x] for y in range(t,b) for x in range(l,r) if pixels[y*width+x]}
        clipped={(BOX[0]+x,BOX[1]+y):naive[y*nw+x] for y in range(nh) for x in range(nw) if naive[y*nw+x]}
        fixed={(l+x,t+y):safe[y*cw+x] for y in range(ch) for x in range(cw) if safe[y*cw+x]}
    if fixed!=original or not clipped.keys()<original.keys():raise ValueError('unexpected crop evidence')
    lost=set(original)-set(clipped)
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="350" viewBox="0 0 1020 350" role="img" aria-labelledby="title desc">',
         '<title id="title">The measured text rectangle cuts off six ink pixels</title>',
         '<desc id="desc">Actual monochrome Hello label from Pillow 13.0.0, enlarged ten times. A source view has 68 ink pixels, a crop to the measured box has 62, and the padded crop preserves all 68. Red outlines identify the six pixels outside the measured box.</desc>',
         '<rect width="1020" height="350" fill="#f2f6fa"/>',
         '<g font-family="DejaVu Sans, sans-serif" fill="#10263d">',
         '<text x="24" y="39" font-size="26" font-weight="bold">Text that fits on paper, but not in pixels.</text>',
         '<text x="24" y="65" font-size="13" fill="#486078">Actual monochrome PNG · Pillow 13.0.0 · 10× magnification · one square = one source pixel</text>']
    for x0,name,caption,data in [(24,'01  Source ink',f'{len(original)} ink pixels',original),(355,'02  Measured crop',f'{len(clipped)} retained · {len(lost)} lost',clipped),(686,'03  Padded crop',f'{len(fixed)} retained · no pixel loss',fixed)]:
        y0=121;scale=10;panel=name[:2]
        out.extend([f'<g id="panel-{panel}">',f'<text x="{x0}" y="101" font-size="17" font-weight="bold">{name}</text>',
            f'<rect x="{x0}" y="{y0}" width="{cw*scale}" height="{ch*scale}" fill="#cdd6df"/>'])
        bx,by=x0+(BOX[0]-l)*scale,y0+(BOX[1]-t)*scale
        bg=(bx,by,nw*scale,nh*scale) if panel=='02' else (x0,y0,cw*scale,ch*scale)
        out.append(f'<rect x="{bg[0]}" y="{bg[1]}" width="{bg[2]}" height="{bg[3]}" fill="#14263b"/>')
        for (x,y),v in sorted(data.items(),key=lambda kv:(kv[0][1],kv[0][0])):
            # A monochrome coverage value maps to a real white ink square.
            shade=f'#{v:02x}{v:02x}{v:02x}'
            out.append(f'<rect data-x="{x}" data-y="{y}" data-v="{v}" x="{x0+(x-l)*scale}" y="{y0+(y-t)*scale}" width="10" height="10" fill="{shade}"/>')
        if panel=='01':
            for x,y in sorted(lost):
                out.append(f'<rect x="{x0+(x-l)*10+1}" y="{y0+(y-t)*10+1}" width="8" height="8" fill="none" stroke="#ff764d" stroke-width="2"/>')
        out.append(f'<rect x="{bx}" y="{by}" width="{nw*10}" height="{nh*10}" fill="none" stroke="#e6a526" stroke-width="2" stroke-dasharray="5 3"/>')
        if panel=='03':out.append(f'<rect x="{x0+1}" y="{y0+1}" width="{cw*10-2}" height="{ch*10-2}" fill="none" stroke="#25a582" stroke-width="2"/>')
        out.extend([f'<text x="{x0}" y="263" font-size="14" font-weight="bold">{caption}</text>', '</g>'])
    out.extend(['<path d="M24 296h24" stroke="#e6a526" stroke-width="2" stroke-dasharray="5 3"/>','<text x="56" y="300" font-size="13">Measured rectangle</text>',
        '<rect x="244" y="288" width="12" height="12" fill="none" stroke="#ff764d" stroke-width="2"/>','<text x="264" y="300" font-size="13">Ink outside measured box</text>',
        '<rect x="500" y="288" width="12" height="12" fill="none" stroke="#25a582" stroke-width="2"/>','<text x="520" y="300" font-size="13">Expanded padded output</text>',
        '<text x="24" y="330" font-size="12" fill="#486078">Outlines are annotations; ink squares come directly from the source and the two real crop results.</text>','</g></svg>'])
    return ('\n'.join(out)+'\n').encode()

if __name__=='__main__':
    import sys
    sys.stdout.buffer.write(build())
