import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from clip_rule_receipt import compare,read

RINGS="M10 10L90 10L90 90L10 90Z M35 35L65 35L65 65L35 65Z"


def fixture(path,child="",target="",parent="",name="c"):
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><defs><clipPath id="{name}" {parent}><path d="{RINGS}" {child}/></clipPath></defs><rect width="100" height="100" fill="#3366aa" clip-path="url(#{name})" {target}/></svg>',encoding="utf8")


class ClipRuleTests(unittest.TestCase):
    def test_explicit_child_scope_and_pin(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);a=root/"approved.svg";b=root/"received.svg"
            fixture(a,'clip-rule="evenodd"')
            pin=hashlib.sha256(a.read_bytes()).hexdigest()
            script=str(Path(__file__).with_name("clip_rule_receipt.py"))
            for child,target,name,status,area in [
                ('clip-rule="evenodd"',"","new",0,"5500"),
                ('fill-rule="evenodd"',"","c",1,"6400"),
                ("",'clip-rule="evenodd"',"c",1,"6400"),
                ("","","c",1,"6400")]:
                fixture(b,child,target,name=name);old=b.read_bytes()
                r=compare(read(a),read(b))
                self.assertEqual(r["approved_continuous_clip_area"],"5500")
                self.assertEqual(r["received_continuous_clip_area"],area)
                self.assertTrue(r["same_directed_clip_boundary"])
                self.assertEqual(r["matches"],status==0)
                p=subprocess.run([sys.executable,script,str(a),str(b),"--require-approved-sha256",pin],capture_output=True)
                self.assertEqual(p.returncode,status,p.stderr)
                self.assertEqual(json.loads(p.stdout),r);self.assertEqual(old,b.read_bytes())
            fixture(b,parent='clip-rule="evenodd"')
            with self.assertRaises(ValueError):read(b)
            p=subprocess.run([sys.executable,script,str(a),str(b),"--require-approved-sha256","0"*64],capture_output=True)
            self.assertEqual(p.returncode,2);self.assertEqual(p.stdout,b"")

    @unittest.skipUnless(shutil.which("inkscape") and importlib.util.find_spec("PIL"),"native Inkscape and Pillow required")
    def test_native_actual_clip_hole_loss(self):
        from PIL import Image
        with TemporaryDirectory() as tmp:
            root=Path(tmp);rendered=[]
            for name,child,target,pixels in [
                ("approved",'clip-rule="evenodd"',"",5500),
                ("same",'clip-rule="evenodd"',"",5500),
                ("fill_rule",'fill-rule="evenodd"',"",6400),
                ("reference_rule","",'clip-rule="evenodd"',6400),
                ("default","","",6400)]:
                svg=root/(name+".svg");png=root/(name+".png")
                fixture(svg,child,target)
                subprocess.run(["inkscape",str(svg),"--export-filename="+str(png)],check=True,capture_output=True,timeout=30)
                with Image.open(png) as im:
                    rgba=im.convert("RGBA")
                    self.assertEqual(rgba.size,(100,100))
                    self.assertEqual(sum(a!=0 for a in rgba.tobytes()[3::4]),pixels)
                    rendered.append(rgba.tobytes())
            self.assertEqual(rendered[0],rendered[1])
            for r in rendered[2:]:
                self.assertEqual(sum(a!=b for a,b in zip(rendered[0][3::4],r[3::4])),900)
            print("Native Inkscape: identical clip paths, moving/replacing clip-rule fills 900 previously transparent pixels")
