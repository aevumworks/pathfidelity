"""Exact geometry with a changed object-bounding-box gradient; fixed authored fixture."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from affine_path import flatten
from boundary_equivalence import compare
from pathsyntax import parse

PATH = 'M20 20L80 20L80 80L20 80Z'
ROTATE = 'rotate(90 50 50)'
SIZE = 100


def fixture():
    flat = flatten(PATH, [ROTATE])['path']
    assert compare(parse(PATH), parse(flat))['same_exact_directed_boundary']
    def svg(d, transform='', gradient_transform='', solid=False):
        transform = f' transform="{transform}"' if transform else ''
        gradient_transform = f' gradientTransform="{gradient_transform}"' if gradient_transform else ''
        fill = '#369' if solid else 'url(#g)'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" '
                f'viewBox="0 0 {SIZE} {SIZE}"><defs><linearGradient id="g" '
                f'gradientUnits="objectBoundingBox" x1="0" y1="0" x2="1" y2="0"{gradient_transform}>'
                '<stop offset="0" stop-color="#f00"/><stop offset="1" stop-color="#00f"/>'
                f'</linearGradient></defs><path d="{d}" fill="{fill}"{transform}/></svg>')
    return {'original': svg(PATH, ROTATE), 'flat': svg(flat),
            'paint_mapped': svg(flat, gradient_transform='rotate(90 .5 .5)'),
            'solid_original': svg(PATH, ROTATE, solid=True),
            'solid_flat': svg(flat, solid=True)}


def render_all():
    from PIL import Image
    exe = shutil.which('inkscape')
    if not exe:
        raise RuntimeError('Inkscape unavailable')
    with TemporaryDirectory() as td:
        root = Path(td)
        (root/'profile').mkdir()
        env = dict(os.environ, INKSCAPE_PROFILE_DIR=str(root/'profile'),
                   XDG_CACHE_HOME=str(root/'cache'))
        images = {}
        for name, markup in fixture().items():
            source, output = root/(name+'.svg'), root/(name+'.png')
            source.write_text(markup, encoding='utf-8')
            subprocess.run([exe, str(source), '--export-type=png',
                            f'--export-filename={output}'], check=True,
                           env=env, capture_output=True, timeout=30)
            with Image.open(output) as im:
                assert im.size == (SIZE, SIZE)
                raw = im.convert('RGBA').tobytes()
                images[name] = [tuple(raw[k:k+4]) for k in range(0, len(raw), 4)]
        result = {}
        for name, pixels in images.items():
            base = images['solid_original' if name.startswith('solid') else 'original']
            result[name] = {'rgba_changed': sum(a != b for a,b in zip(base,pixels)),
                            'alpha_changed': sum(a[3] != b[3] for a,b in zip(base,pixels)),
                            'opaque': sum(a[3] == 255 for a in pixels),
                            'top_left': pixels[30*SIZE+30],
                            'top_right': pixels[30*SIZE+70],
                            'bottom_left': pixels[70*SIZE+30]}
        return result


if __name__ == '__main__':
    print(json.dumps(render_all(), indent=2))
