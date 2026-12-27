import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as Q
from viewport_dash_receipt import compare, read, difference_intervals, render_diff

ROOT=Path(__file__).resolve().parent


def svg(w,h,dash="10% 10%",offset="0"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160"><svg width="{w}" height="{h}"><path d="M10 10 H90" fill="none" stroke="#000" stroke-width="4" stroke-linecap="butt" stroke-dasharray="{dash}" stroke-dashoffset="{offset}"/></svg></svg>'


class ViewportDashTests(unittest.TestCase):
    def test_exact_fraction_projection_and_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);a=root/"a.svg";b=root/"b.svg";a.write_text(svg(100,100))
            for content,expected in [(svg(140,20),True),(svg(140,140),False),
                    (svg(140,140,"10 10"),True),(svg(100,100,offset="20%"),True),
                    (svg(100,100,offset="-5%"),False)]:
                b.write_text(content);r=compare(a,b);self.assertEqual(r["matches"],expected)
            b.write_text(svg(100,100,offset="5%"));r=compare(a,b)
            self.assertEqual(r["reference"]["painted_length"],r["delivery"]["painted_length"])
            self.assertEqual((r["removed_length"],r["added_length"]),("20","20"))
            for bad in [svg(101,100),svg(80,100),svg(100,100,"0 10"),svg(100,100,"1 2 3"),
                        svg(100,100).replace('width="100"','width="100" viewBox="0 0 100 100"',1)]:
                b.write_text(bad)
                with self.assertRaises(ValueError):compare(a,b)

    def test_integer_interval_sweep_independent_point_oracle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);a=root/"a.svg";b=root/"b.svg";a.write_text(svg(100,100))
            reference={i for i in range(10,90) if (i-10)%20<10}
            for dash in (1,2,3,7,10):
                for gap in (1,3,5):
                    for offset in (-17,-5,0,5,17):
                        for w,h,scale in ((100,100,1),(140,20,1),(140,140,Q(7,5))):
                            b.write_text(svg(w,h,f"{dash*5}% {gap*5}%","0"))
                            r=compare(a,b)
                            # Percent is exact length at the specified diagonal,
                            # so use interval midpoint counting only for integral lengths.
                            d=Q(dash*5)*scale;g=Q(gap*5)*scale
                            self.assertEqual(r["delivery"]["dash"],str(d))
                            b.write_text(svg(w,h,f"{dash} {gap}",str(offset)))
                            r=compare(a,b)
                            expected={i for i in range(10,90) if (i-10+offset)%(dash+gap)<dash}
                            self.assertEqual(Q(r["removed_length"]),len(reference-expected))
                            self.assertEqual(Q(r["added_length"]),len(expected-reference))
                            self.assertEqual(r["matches"],reference==expected)


    def test_overlay_exact_decimal_and_exclusive_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);a=root/"a.svg";b=root/"b.svg";out=root/"report.svg"
            a.write_text(svg(100,100,"1.25 2.5","0.125"))
            b.write_text(svg(140,140,"1.25 2.5","0.375"))
            saved=(a.read_bytes(),b.read_bytes())
            old,new=read(a),read(b);r=compare(a,b)
            intervals=list(difference_intervals(old,new))
            self.assertEqual(sum(hi-lo for lo,hi,k in intervals if k=="removed"),Q(r["removed_length"]))
            self.assertEqual(sum(hi-lo for lo,hi,k in intervals if k=="added"),Q(r["added_length"]))
            cmd=[sys.executable,"-S","-B",str(ROOT/"viewport_dash_receipt.py"),str(a),str(b)]
            run=lambda output:subprocess.run(cmd+["--diff-svg",str(output)],capture_output=True,timeout=15)
            proc=run(out);self.assertEqual(proc.returncode,1,proc.stderr)
            self.assertEqual(json.loads(proc.stdout),r)
            result=out.read_bytes();self.assertEqual(result,render_diff(old,new,r))
            import xml.etree.ElementTree as ET
            svgroot=ET.fromstring(result)
            paths={el.get("id"):el.get("d") for el in svgroot if el.tag.endswith("}path")}
            self.assertIn("M10 8H10.875V12H10Z",paths["common"])
            for target in (out,a,b,root/"invalid.txt"):
                self.assertEqual(run(target).returncode,2)
            self.assertEqual(out.read_bytes(),result)
            self.assertEqual((a.read_bytes(),b.read_bytes()),saved)
            b.write_text(svg(101,100))
            self.assertEqual(run(root/"unsupported.svg").returncode,2)
            self.assertFalse((root/"unsupported.svg").exists())

    @unittest.skipUnless(shutil.which("inkscape") and importlib.util.find_spec("PIL"),"native Inkscape and Pillow required")
    def test_native_nested_viewport_percent_dash(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            cases={"approved":(100,100,"10% 10%","0"),"same_diagonal":(140,20,"10% 10%","0"),
                   "changed_diagonal":(140,140,"10% 10%","0"),"absolute_equivalent":(140,140,"10 10","0"),
                   "shifted_offset":(100,100,"10% 10%","5%"),"absolute_offset_equivalent":(140,140,"10 10","5"),
                   "full_period":(100,100,"10% 10%","20%")}
            paths={};images={}
            for name,args in cases.items():
                path=root/(name+".svg");png=root/(name+".png");path.write_text(svg(*args));paths[name]=path
                run=subprocess.run(["inkscape",str(path),"--export-filename="+str(png)],capture_output=True,timeout=20)
                self.assertEqual(run.returncode,0,run.stderr)
                with Image.open(png) as im:images[name]=im.convert("RGBA").copy()
                spans=read(path)["spans"]
                exact=[i for i in range(160) if any(lo<=Q(2*i+1,2)<hi for lo,hi in spans)]
                actual=[i for i in range(160) if images[name].getpixel((i,10))[3]==255]
                self.assertEqual(actual,exact,name)
            expected={"approved":0,"same_diagonal":0,"changed_diagonal":1,"absolute_equivalent":0,
                      "shifted_offset":1,"absolute_offset_equivalent":1,"full_period":0}
            for name,path in paths.items():
                proc=subprocess.run([sys.executable,"-S","-B",str(ROOT/"viewport_dash_receipt.py"),
                                     str(paths["approved"]),str(path)],capture_output=True,timeout=15)
                self.assertEqual(proc.returncode,expected[name],proc.stderr)
                r=json.loads(proc.stdout)
                reference_bytes=images["approved"].tobytes();candidate_bytes=images[name].tobytes()
                pixel_diff=sum(reference_bytes[i:i+4]!=candidate_bytes[i:i+4] for i in range(0,len(reference_bytes),4))
                self.assertEqual(pixel_diff,4*int(Q(r["removed_length"])+Q(r["added_length"])),name)
                out=root/(name+"-diff.svg");png=root/(name+"-diff.png")
                overlay_run=subprocess.run([sys.executable,"-S","-B",str(ROOT/"viewport_dash_receipt.py"),
                    str(paths["approved"]),str(path),"--diff-svg",str(out)],capture_output=True,timeout=15)
                self.assertEqual(overlay_run.returncode,expected[name],overlay_run.stderr)
                self.assertEqual(json.loads(overlay_run.stdout),r)
                run=subprocess.run(["inkscape",str(out),"--export-filename="+str(png)],capture_output=True,timeout=20)
                self.assertEqual(run.returncode,0,run.stderr)
                with Image.open(png) as im:
                    pixels=im.convert("RGBA").tobytes()
                palette={(True,True):bytes((15,118,110,255)),(True,False):bytes((220,38,38,255)),
                         (False,True):bytes((37,99,235,255)),(False,False):bytes((0,0,0,0))}
                oracle=b"".join(palette[(reference_bytes[i+3]==255,candidate_bytes[i+3]==255)]
                                for i in range(0,len(reference_bytes),4))
                # Invisible RGB is not defined by SVG alpha-zero coverage.
                visible=b"".join(pixels[i:i+4] if pixels[i+3] else bytes(4)
                                  for i in range(0,len(pixels),4))
                self.assertEqual(visible,oracle,name)
            self.assertEqual(images["shifted_offset"].tobytes(),images["absolute_offset_equivalent"].tobytes())
