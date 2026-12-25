from fractions import Fraction as F
from importlib.util import find_spec
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from gradient_map import remap

CASES=[('square','M20 20L80 20L80 80L20 80Z','rotate(90 50 50)',None,'matrix(0 1 -1 0 1 0)'),
       ('rotate','M20 20L80 20L80 60L20 60Z','rotate(90 60 60)',None,'matrix(0 1 -1 0 1 0)'),
       ('shear','M20 20L80 20L80 60L20 60Z','matrix(1 0 1 1 0 0)','translate(.25 0)','matrix(.6 0 .4 1 .15 0)'),
       ('reflect','M20 20L80 20L80 60L20 60Z','matrix(-1 0 0 1 120 0)',None,'matrix(-1 0 0 1 1 0)')]


class GradientMapTests(unittest.TestCase):
    def test_exact_mapping_and_repeating_decimal_refusal(self):
        for label,d,t,g,want in CASES:
            with self.subTest(label=label):
                self.assertEqual(remap(d,[t],g)['svg_gradient_transform'],want)
        # Independent direct point mapping for the nonsquare shear control:
        # old gradient x shift .25, old bbox 60x40 at (20,20), shear x+=y;
        # flattened bbox 100x40 at (40,20).
        mapped=list(map(F,remap(CASES[2][1],[CASES[2][2]],CASES[2][3])['gradient_matrix']))
        for p,q in [(F(0),F(0)),(F(1),F(1)),(F(1,3),F(2,7)),(F(-1),F(2))]:
            old_x=20+60*(p+F(1,4));old_y=20+40*q
            expected=(old_x+old_y,old_y)
            a,b,c,d,e,f=mapped
            got=(40+100*(a*p+c*q+e),20+40*(b*p+d*q+f))
            self.assertEqual(expected,got)
        repeating='M20 20L60 20L60 100L20 100Z'
        r=remap(repeating,['matrix(1 0 1 1 0 0)'])
        self.assertEqual(r['gradient_matrix'],['1/3','0','2/3','1','0','0'])
        self.assertIsNone(r['svg_gradient_transform'])
        proc=subprocess.run([sys.executable,str(Path(__file__).with_name('gradient_map.py')),repeating,
                             '--transform','matrix(1 0 1 1 0 0)'],capture_output=True,text=True)
        self.assertEqual(proc.returncode,1,proc.stderr)
        with self.assertRaises(ValueError):remap(CASES[0][1],['scale(0 1)'])
        with self.assertRaises(ValueError):remap(CASES[0][1],[], 'scale(0)')

    @unittest.skipUnless(shutil.which('inkscape') and find_spec('PIL'),'optional Inkscape and Pillow')
    def test_actual_render_positive_and_naive_negative_controls(self):
        from PIL import Image
        with TemporaryDirectory() as td:
            root=Path(td);env=dict(os.environ,INKSCAPE_PROFILE_DIR=str(root/'profile'),XDG_CACHE_HOME=str(root/'cache'))
            for name,d,t,g,_ in CASES:
                out=remap(d,[t],g);images=[]
                for label,dd,tt,gg in [('source',d,t,g),('naive',out['path'],None,g),
                                       ('mapped',out['path'],None,out['svg_gradient_transform'])]:
                    ga=f' gradientTransform="{gg}"' if gg else '';ta=f' transform="{tt}"' if tt else ''
                    source=root/f'{name}-{label}.svg';png=source.with_suffix('.png')
                    source.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="180" height="180">'
                        f'<defs><linearGradient id="g" gradientUnits="objectBoundingBox" x1="0" y1="0" x2="1" y2="0"{ga}>'
                        '<stop offset="0" stop-color="red"/><stop offset="1" stop-color="blue"/></linearGradient></defs>'
                        f'<path d="{dd}" fill="url(#g)"{ta}/></svg>',encoding='utf-8')
                    subprocess.run(['inkscape',str(source),'--export-type=png',f'--export-filename={png}'],
                                   env=env,check=True,capture_output=True,timeout=30)
                    with Image.open(png) as im:images.append(im.convert('RGBA').tobytes())
                self.assertNotEqual(images[0],images[1],name)
                self.assertEqual(images[0],images[2],name)
