import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from clip_union_receipt import compare,read

A="M10 10L70 10L70 60L10 60Z"
B="M40 30L90 30L90 80L40 80Z"
REVERSE_B="M40 30L40 80L90 80L90 30Z"
CASES={
    "separate":(f'<path d="{A}"/><path d="{B}"/>',4600),
    "rectangles":('<rect x="10" y="10" width="60" height="50"/><rect x="40" y="30" width="50" height="50"/>',4600),
    "separate_opposite":(f'<path d="{A}"/><path d="{REVERSE_B}"/>',4600),
    "merged_nonzero":(f'<path d="{A} {B}" clip-rule="nonzero"/>',4600),
    "merged_evenodd":(f'<path d="{A} {B}" clip-rule="evenodd"/>',3700),
    "merged_opposite":(f'<path d="{A} {REVERSE_B}" clip-rule="nonzero"/>',3700),
}


def fixture(path,children):
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><defs><clipPath id="c">{children}</clipPath></defs><rect width="100" height="100" fill="#3366aa" clip-path="url(#c)"/></svg>',encoding="utf8")


class ClipUnionTests(unittest.TestCase):
    def test_exact_union_and_region_membership(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);old=root/"old.svg";fixture(old,CASES["separate"][0])
            pin=hashlib.sha256(old.read_bytes()).hexdigest()
            cli=str(Path(__file__).with_name("clip_union_receipt.py"))
            for name,(children,area) in CASES.items():
                p=root/(name+".svg");fixture(p,children);before=p.read_bytes()
                r=compare(read(old),read(p))
                self.assertEqual(r["approved_area"],"4600")
                self.assertEqual(r["received_area"],str(area))
                self.assertEqual(r["removed_area"],str(4600-area))
                self.assertEqual(r["added_area"],"0")
                proc=subprocess.run([sys.executable,cli,str(old),str(p),"--require-approved-sha256",pin],capture_output=True)
                self.assertEqual(proc.returncode,int(area!=4600),proc.stderr)
                self.assertEqual(json.loads(proc.stdout),r);self.assertEqual(p.read_bytes(),before)
            p=root/"moved.svg";fixture(p,'<rect x="11" y="10" width="60" height="50"/><rect x="41" y="30" width="50" height="50"/>')
            r=compare(read(old),read(p))
            self.assertEqual(r["approved_area"],r["received_area"])
            self.assertEqual(r["removed_area"],"70");self.assertEqual(r["added_area"],"70")
            self.assertFalse(r["matches"])
            fixture(p,'<path d="M0 0L20 0L20 10L0 30Z"/>')
            with self.assertRaises(ValueError):read(p)

    def test_small_integer_grid_against_independent_pixel_sets(self):
        # Exact integer rectangle interiors correspond to pixel-cell sets
        # independent of the event-grid implementation under test.
        def pixels(r):
            x0,y0,x1,y1,_=r
            return {(x,y) for x in range(x0,x1) for y in range(y0,y1)}
        for dx in range(4):
            for dy in range(4):
                a=(0,0,3,3,1);b=(dx,dy,dx+3,dy+3,1)
                expected=pixels(a)|pixels(b)
                old={"children":[("nonzero",[a]),("nonzero",[b])],"viewport":(7,7),"fill":"#000000","sha256":"a"}
                for rule,sign in [("evenodd",1),("evenodd",-1),("nonzero",1),("nonzero",-1)]:
                    actual=expected if rule=="nonzero" and sign==1 else pixels(a)^pixels(b)
                    candidate={**old,"children":[(rule,[a,(*b[:4],sign)])]}
                    r=compare(old,candidate)
                    self.assertEqual(int(r["approved_area"]),len(expected))
                    self.assertEqual(int(r["received_area"]),len(actual))
                    self.assertEqual(int(r["removed_area"]),len(expected-actual))
                    self.assertEqual(int(r["added_area"]),len(actual-expected))

        # Compare exact cell order and winding for multiple compound
        # children with fractional boundaries, including cancellation.
        from fractions import Fraction
        from random import Random
        from clip_union_receipt import coverage_cells,covered
        rng=Random(816)
        for trial in range(24):
            def doc():
                children=[]
                for k in range(4):
                    rects=[]
                    for _ in range(8):
                        x0,y0=rng.randrange(12),rng.randrange(12)
                        x1,y1=x0+rng.randrange(1,12),y0+rng.randrange(1,12)
                        rects.append(tuple(Fraction(v,3) for v in (x0,y0,x1,y1))+(rng.choice((-1,1)),))
                    children.append(("evenodd" if (trial+k)%2 else "nonzero",rects))
                return dict(children=children,viewport=(8,8),fill="#000000",sha256="a")
            a,b=doc(),doc()
            coords=[r for d in (a,b) for _,rs in d["children"] for r in rs]
            xs=sorted({v for r in coords for v in (r[0],r[2])})
            ys=sorted({v for r in coords for v in (r[1],r[3])})
            expected=[]
            for x0,x1 in zip(xs,xs[1:]):
                for y0,y1 in zip(ys,ys[1:]):
                    x,y=(x0+x1)/2,(y0+y1)/2
                    left,right=covered(a["children"],x,y),covered(b["children"],x,y)
                    if left or right:expected.append((x0,y0,x1,y1,left,right))
            self.assertEqual(list(coverage_cells(a,b)),expected)

    def test_report_generated_example_and_no_overwrite(self):
        examples=Path(__file__).with_name("examples")
        a=examples/"clip-coverage-approved.svg";b=examples/"clip-coverage-candidate.svg"
        expected=examples/"clip-coverage-diff.svg"
        before=(a.read_bytes(),b.read_bytes(),expected.read_bytes())
        cli=str(Path(__file__).with_name("clip_union_receipt.py"))
        pin=hashlib.sha256(before[0]).hexdigest()
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/"report.svg"
            cmd=[sys.executable,cli,str(a),str(b),"--require-approved-sha256",pin,"--diff-svg",str(out)]
            r=subprocess.run(cmd,capture_output=True,timeout=15)
            self.assertEqual(r.returncode,1,r.stderr)
            self.assertEqual(out.read_bytes(),before[2])
            self.assertEqual(json.loads(r.stdout)["removed_area"],"900")
            self.assertEqual(subprocess.run(cmd,capture_output=True,timeout=15).returncode,2)
            self.assertEqual(out.read_bytes(),before[2])
            self.assertEqual(subprocess.run(cmd[:-1]+[str(a)],capture_output=True,timeout=15).returncode,2)
            wrong=Path(tmp)/"wrong-pin.svg"
            self.assertEqual(subprocess.run(cmd[:-3]+["0"*64,"--diff-svg",str(wrong)],capture_output=True,timeout=15).returncode,2)
            self.assertFalse(wrong.exists())
        self.assertEqual(before,(a.read_bytes(),b.read_bytes(),expected.read_bytes()))

    @unittest.skipUnless(shutil.which("inkscape") and importlib.util.find_spec("PIL"),"native Inkscape and Pillow required")
    def test_native_report_colors_correspond_to_region_differences(self):
        from PIL import Image
        from collections import Counter
        from clip_union_receipt import render_diff
        with TemporaryDirectory() as tmp:
            root=Path(tmp);old=root/"old.svg";fixture(old,CASES["separate"][0])
            examples=[(CASES["merged_evenodd"][0],(3700,900,0)),
                    ('<rect x="11" y="10" width="60" height="50"/><rect x="41" y="30" width="50" height="50"/>',(4530,70,70))]
            colors=[(15,118,110,255),(220,38,38,255),(37,99,235,255)]
            for i,(children,expected) in enumerate(examples):
                p=root/f"input{i}.svg";fixture(p,children)
                a,b=read(old),read(p)
                diff=root/f"diff{i}.svg";diff.write_bytes(render_diff(a,b,compare(a,b)))
                png=diff.with_suffix(".png")
                subprocess.run(["inkscape",str(diff),"--export-filename="+str(png)],check=True,capture_output=True,timeout=30)
                with Image.open(png) as im:
                    data=im.convert("RGBA").tobytes()
                actual=Counter(tuple(data[j:j+4]) for j in range(0,len(data),4))
                self.assertEqual(tuple(actual[color] for color in colors),expected)
            print("Actual overlay render: overlap loss 900 red; equal-area move 70 red and 70 blue")

    @unittest.skipUnless(shutil.which("inkscape") and importlib.util.find_spec("PIL"),"native Inkscape and Pillow required")
    def test_native_union_vs_compound_winding(self):
        from PIL import Image
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            alpha=[]
            for name,(children,area) in CASES.items():
                svg=root/(name+".svg");png=root/(name+".png");fixture(svg,children)
                subprocess.run(["inkscape",str(svg),"--export-filename="+str(png)],check=True,capture_output=True,timeout=30)
                with Image.open(png) as im:raw=im.convert("RGBA").tobytes()[3::4]
                self.assertEqual(sum(p!=0 for p in raw),area,name)
                alpha.append(raw)
            for row in alpha[:4]:self.assertEqual(row,alpha[0])
            for row in alpha[4:]:self.assertEqual(sum(a!=b for a,b in zip(row,alpha[0])),900)
            print("Native Inkscape: union preserves overlap; two compound rules lose exactly 900 pixels")
