import unittest
from mathtext_svg_glyphs import assess_svg

def fixture(uses,paths='<path id="Font-6570" d="M0 0"/><path id="Font-a4" d="M0 0"/>'):
    return ("<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink'><defs>"+paths+"</defs><g id='label'>"+uses+"</g></svg>").encode()

class GlyphReceiptTests(unittest.TestCase):
    def test_literal_sequence_and_substitution(self):
        for ref,expected_match in [("Font-6570",True),("Font-a4",False)]:
            v=assess_svg(fixture(f'<use xlink:href="#{ref}"/>'),"label",[0x6570])
            self.assertEqual(v["matches"],expected_match)
    def test_roster_order_count(self):
        f=fixture('<use href="#Font-a4"/><use href="#Font-6570"/>')
        self.assertTrue(assess_svg(f,"label",[0xa4,0x6570])["matches"])
        for req in ([0x6570,0xa4],[0xa4],[0xa4,0x6570,0x6570]):
            self.assertFalse(assess_svg(f,"label",req)["matches"])
    def test_unavailable_reference(self):
        for f in [fixture('<use href="#Font-123"/>'),fixture('<use href="#Font-6570" xlink:href="#Font-a4"/>'),fixture('<use href="#Font-6570"/>','<path id="Font-6570"/><path id="Font-6570"/>'),fixture('<use href="not-a-glyph"/>')]:
            with self.assertRaises(ValueError):assess_svg(f,"label",[0x6570])
    def test_bad_scope(self):
        f=fixture('<use href="#Font-6570"/>')
        for group,req in [("missing",[1]),("label",[]),("label",[True]),("label",[0xd800]),("label",[0x110000])]:
            with self.assertRaises(ValueError):assess_svg(f,group,req)
    def test_cli_and_scope(self):
        import json, subprocess, sys, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"label.svg"
            f.write_bytes(fixture('<use href="#Font-6570"/>'))
            for expected,code in [("数",0),("据",1)]:
                r=subprocess.run([sys.executable,"-S","-B","mathtext_svg_glyphs.py",str(f),"--group","label","--expected",expected],capture_output=True,text=True)
                self.assertEqual(r.returncode,code)
                self.assertEqual(json.loads(r.stdout)["matches"],code==0)
            r=subprocess.run([sys.executable,"-S","-B","mathtext_svg_glyphs.py",str(f),"--group","missing","--expected","数"],capture_output=True,text=True)
            self.assertEqual(r.returncode,2)
