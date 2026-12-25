import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from dash_phase import audit
from pathsyntax import parse


SOURCE = "M0 0L20 0L20 10L0 10Z"
SAME = "M5 0L20 0L20 10L0 10L0 0Z"
DIFFERENT = "M2 0L20 0L20 10L0 10L0 0Z"


class DashPhaseTests(unittest.TestCase):
    def test_exact_directed_boundary_different_phase(self):
        same = audit(parse(SOURCE), parse(SAME), 3, 2)
        changed = audit(parse(SOURCE), parse(DIFFERENT), 3, 2)
        self.assertEqual((same["perimeter"], same["start_shift"], same["status"]),
                         ("60", "5", "same_phase"))
        self.assertEqual((changed["phase_shift"], changed["status"]),
                         ("2", "different_phase"))
        self.assertEqual(audit(parse(SOURCE), parse(SAME), 2, 5)["status"],
                         "unmeasured_seam")
        with self.assertRaises(ValueError):
            audit(parse(SOURCE), parse(SAME), 0, 2)
        triangle = parse("M0 0L4 4L0 4Z")
        with self.assertRaises(ValueError):
            audit(triangle, triangle, 3, 2)

    @unittest.skipUnless(shutil.which("inkscape") and importlib.util.find_spec("PIL"),
                         "optional Inkscape and Pillow")
    def test_actual_dashed_render(self):
        from PIL import Image

        with TemporaryDirectory() as td:
            root = Path(td)
            (root / "profile").mkdir()
            env = dict(os.environ, INKSCAPE_PROFILE_DIR=str(root / "profile"))
            images = []
            for i, d in enumerate((SOURCE, SAME, DIFFERENT)):
                src, out = root / f"{i}.svg", root / f"{i}.png"
                src.write_text(
                    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 24 14" '
                    'width="240" height="140"><path d="' + d + '" fill="none" '
                    'stroke="black" stroke-width="1" stroke-linecap="butt" '
                    'stroke-dasharray="3 2"/></svg>', encoding="utf-8")
                subprocess.run(["inkscape", str(src), "--export-type=png",
                                f"--export-filename={out}"], env=env, check=True,
                               capture_output=True, timeout=30)
                with Image.open(out) as im:
                    self.assertEqual(im.size, (240, 140))
                    images.append(im.convert("RGBA").tobytes())
            self.assertEqual(images[0], images[1])
            self.assertNotEqual(images[0], images[2])
