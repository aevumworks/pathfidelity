import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from fill_rule_witness import read,compare

PATH='M2 2L22 2L22 22L2 22ZM8 8L16 8L16 16L8 16Z'


def svg(root_rule='',path_rule='',d=PATH):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"{root_rule}><g><path d="{d}"{path_rule}/></g></svg>'


class FillRuleTests(unittest.TestCase):
    def test_inheritance_default_and_override(self):
        with tempfile.TemporaryDirectory() as d:
            t=Path(d);a=t/'a.svg';b=t/'b.svg';c=t/'c.svg'
            a.write_text(svg(' fill-rule="evenodd"'));b.write_text(svg());c.write_text(svg(path_rule=' fill-rule="evenodd"'))
            r=compare(read(a),read(b));self.assertTrue(r['same_directed_boundary']);self.assertFalse(r['matched_rule_and_boundary']);self.assertEqual(r['local_area_delta'],'64')
            self.assertTrue(compare(read(a),read(c))['matched_rule_and_boundary'])
            b.write_text(svg(path_rule=' style="fill-rule:evenodd"'))
            with self.assertRaises(ValueError):read(b)

    @unittest.skipUnless(shutil.which('inkscape') and importlib.util.find_spec('PIL'),'requires Inkscape and Pillow')
    def test_native_render_control(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            t=Path(d);(t/'profile').mkdir();(t/'config').mkdir()
            env=dict(os.environ,INKSCAPE_PROFILE_DIR=str(t/'profile'),XDG_CONFIG_HOME=str(t/'config'),HOME=str(t))
            pixels=[]
            for name,value in [('a',svg(' fill-rule="evenodd"')),('b',svg()),('c',svg(path_rule=' fill-rule="evenodd"'))]:
                f=t/f'{name}.svg';f.write_text(value)
                subprocess.run(['inkscape',str(f),'--export-area-page',f'--export-filename={t/name}.png'],env=env,capture_output=True,check=True)
                with Image.open(t/f'{name}.png') as im:
                    pixels.append(im.convert('RGBA').tobytes())
            self.assertEqual(sum(a!=b for a,b in zip(pixels[0][3::4],pixels[1][3::4])),64)
            self.assertEqual(pixels[0],pixels[2])
