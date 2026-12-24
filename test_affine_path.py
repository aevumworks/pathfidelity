import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from affine_path import flatten
from pathsyntax import parse

PATH = "M1 1L3 1L3 2L1 2Z"


class AffinePathTests(unittest.TestCase):
    def test_order_and_nested_pivot(self):
        result = flatten(PATH, ["translate(5 3) scale(2)", "rotate(90 2 2)"])
        self.assertEqual(result["matrix"], ["0","2","-2","0","13","3"])
        self.assertEqual(parse(result["path"]), parse("M11 5L11 9L9 9L9 5Z"))
        self.assertNotEqual(flatten(PATH, ["scale(2) translate(5 3)", "rotate(90 2 2)"]),
                            result)

    def test_explicit_matrix_and_reflection(self):
        result = flatten(PATH, ["matrix(-1 0 .5 1 10 2)"])
        self.assertEqual(parse(result["path"]), parse("M9.5 3L7.5 3L8 4L10 4Z"))

    def test_decline_unsupported_syntax_and_singular(self):
        for transform in ("scale(0)", "rotate(45)", "translate(1,)",
                          "matrix(1 0 0 1 0)", "translate(2) junk", "translate(1)scale(2)",
                          "translate(1e2)", "skewX(30)"):
            with self.subTest(transform=transform), self.assertRaises(ValueError):
                flatten(PATH, [transform])

    @unittest.skipUnless(shutil.which("inkscape") and importlib.util.find_spec("PIL"),
                         "requires Inkscape and Pillow")
    def test_native_raster_nested_transform_and_flattened_control(self):
        from PIL import Image
        good = flatten(PATH, ["translate(5 3) scale(2)", "rotate(90 2 2)"])["path"]
        wrong = flatten(PATH, ["scale(2) translate(5 3)", "rotate(90 2 2)"])["path"]
        fragments = [
            f'<g transform="translate(5 3) scale(2)"><path transform="rotate(90 2 2)" d="{PATH}"/></g>',
            f'<path d="{good}"/>', f'<path d="{wrong}"/>',
        ]
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"profile").mkdir()
            (root/"config").mkdir()
            env=dict(os.environ, INKSCAPE_PROFILE_DIR=str(root/"profile"),
                     XDG_CONFIG_HOME=str(root/"config"), HOME=str(root))
            pixels=[]
            for n, fragment in enumerate(fragments):
                f=root/f"{n}.svg"; png=root/f"{n}.png"
                f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">{fragment}</svg>')
                subprocess.run(["inkscape",str(f),"--export-area-page",f"--export-filename={png}"],
                               capture_output=True,env=env,check=True,timeout=30)
                with Image.open(png) as im:
                    pixels.append(im.convert("RGBA").tobytes())
            self.assertEqual(pixels[0],pixels[1])
            self.assertNotEqual(pixels[0],pixels[2])
