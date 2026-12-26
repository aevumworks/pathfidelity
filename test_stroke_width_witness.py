from fractions import Fraction as F
from importlib.util import find_spec
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from affine_path import flatten
from pathsyntax import parse
from stroke_transform_replay import PATH, OUTLINE, markup, WIDTH, HEIGHT
from stroke_width_witness import witness


class StrokeWidthWitnessTests(unittest.TestCase):
    def test_similarity_anisotropy_and_shear(self):
        for transform, expected in [
            ("translate(3 8) rotate(90) scale(2)", ["4"]*4),
            ("scale(-2 2)", ["4"]*4),
            ("scale(2 1)", ["1","4","1","4"]),
            ("matrix(1 0 1 1 0 0)", ["1","1/2","1","1/2"]),
        ]:
            with self.subTest(transform=transform):
                result=witness(PATH,[transform])
                self.assertEqual([row["width_scale_squared"] for row in result["edges"]],expected)
                self.assertEqual(result["single_mid_edge_width_possible"],len(set(expected))==1)
        with self.assertRaises(ValueError):
            witness(PATH,["scale(0 1)"])

    def test_independent_transformed_perpendicular_offset_oracle(self):
        polygon="M0 0L7 1L9 6L2 9Z"
        ring=parse(polygon)[0]
        count=0
        for a,b,c,d in ((a,b,c,d) for a in range(-2,3) for b in range(-1,2)
                        for c in range(-1,2) for d in range(-2,3) if a*d-b*c):
            result=witness(polygon,[f"matrix({a} {b} {c} {d} 3 -2)"])
            oracle=[]
            for u,v in zip(ring,ring[1:]+ring[:1]):
                dx,dy=v[0]-u[0],v[1]-u[1]
                # Transform the adjacent offset point rather than use determinant.
                p=(u[0]-dy,u[1]+dx)
                def point(q):
                    return (a*q[0]+c*q[1]+3,b*q[0]+d*q[1]-2)
                U,V,P=map(point,(u,v,p))
                tx,ty=V[0]-U[0],V[1]-U[1]
                nx,ny=P[0]-U[0],P[1]-U[1]
                # Project the transformed offset perpendicular to transformed edge.
                projection=(nx*tx+ny*ty)/(tx*tx+ty*ty)
                hx,hy=nx-projection*tx,ny-projection*ty
                oracle.append(str((hx*hx+hy*hy)/(dx*dx+dy*dy)))
                count+=1
            self.assertEqual([s["width_scale_squared"] for s in result["edges"]],oracle)
        self.assertEqual(count,688)

    @unittest.skipUnless(shutil.which("inkscape") and find_spec("PIL"),"Inkscape/Pillow optional")
    def test_real_sheared_outline(self):
        from PIL import Image
        transform="matrix(1 0 1 1 0 0)"
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            env={**os.environ,"INKSCAPE_PROFILE_DIR":str(root/"profile"),
                 "XDG_CACHE_HOME":str(root/"cache")}
            svgs={"source":markup(PATH,transform=transform),
                  "naive4":markup(flatten(PATH,[transform])["path"],stroke_width=4),
                  "naive3":markup(flatten(PATH,[transform])["path"],stroke_width=3),
                  "outline":markup(flatten(OUTLINE,[transform])["path"],outline=True)}
            masks={}
            for name,svg in svgs.items():
                src=root/(name+".svg"); dest=root/(name+".png")
                src.write_text(svg,encoding="utf-8")
                subprocess.run(["inkscape",str(src),"--export-type=png",
                                f"--export-filename={dest}",f"--export-width={WIDTH}",
                                f"--export-height={HEIGHT}"],env=env,capture_output=True,
                               check=True,timeout=30)
                with Image.open(dest) as im:
                    masks[name]=im.convert("RGBA").getchannel("A").tobytes()
            differences={k:sum(x!=y for x,y in zip(v,masks["source"])) for k,v in masks.items()}
            print("sheared stroke differing alpha samples",differences)
            self.assertGreater(differences["naive4"],0)
            self.assertGreater(differences["naive3"],0)
            self.assertEqual(differences["outline"],0)
