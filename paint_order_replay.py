"""Native raster evidence for all abbreviations of explicit SVG paint-order."""
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from paint_order_witness import NORMAL,normalize


def declarations():
    return ['normal']+[' '.join(p) for n in (1,2,3) for p in itertools.permutations(NORMAL,n)]


def replay():
    from PIL import Image
    exe=shutil.which('inkscape')
    if not exe:raise RuntimeError('Inkscape unavailable')
    with TemporaryDirectory() as t:
        root=Path(t);env=dict(os.environ,INKSCAPE_PROFILE_DIR=str(root/'profile'),XDG_CACHE_HOME=str(root/'cache'))
        p=root/'a.svg';o=root/'a.png';frames={}
        for value in declarations():
            p.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">'
                '<defs><marker id="dot" markerWidth="20" markerHeight="20" refX="10" refY="10" '
                'markerUnits="userSpaceOnUse" orient="0"><circle cx="10" cy="10" r="8" fill="blue"/>'
                '</marker></defs><path d="M30 30 H70 V70 H30 Z" fill="red" stroke="green" '
                'stroke-width="10" marker-start="url(#dot)" paint-order="'+value+'"/></svg>',encoding='utf-8')
            subprocess.run([exe,str(p),'--export-type=png',f'--export-filename={o}'],check=True,capture_output=True,env=env,timeout=30)
            with Image.open(o) as im:
                if im.size!=(100,100):raise ValueError('unexpected raster extent')
                frames[value]=im.convert('RGBA').tobytes()
        normal=frames['normal']
        rows=[]
        for value,rgba in frames.items():
            resolved=' '.join(normalize(value));expected=frames[resolved]
            rows.append({'declaration':value,'resolved':resolved,
                         'matches_full':rgba==expected,
                         'pixels_changed_vs_normal':sum(rgba[i:i+4]!=normal[i:i+4] for i in range(0,len(rgba),4)),
                         'alpha_mask_changed_vs_normal':sum((rgba[i]>0)!=(normal[i]>0) for i in range(3,len(rgba),4))})
        return {'inkscape':subprocess.check_output([exe,'--version'],text=True,env=env).strip(),
                'declarations':len(rows),'distinct_renderings':len(set(frames.values())),'rows':rows}


if __name__=='__main__': print(json.dumps(replay(),indent=2))
