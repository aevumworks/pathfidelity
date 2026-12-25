import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from boundary_equivalence import compare
from marker_sites import audit
from pathsyntax import parse

SOURCE = "M0 0L10 0L20 0L20 10L0 10Z"
EQUIVALENT = "M0 0 10 0 20 0 20 10 0 10Z"
REMOVED = "M0 0L20 0L20 10L0 10Z"
MOVED = "M0 0L5 0L20 0L20 10L0 10Z"
ROTATED = "M20 0L20 10L0 10L0 0L10 0Z"


class MarkerSiteTests(unittest.TestCase):
    def test_same_boundary_not_same_sites(self):
        for d in (EQUIVALENT, REMOVED, MOVED, ROTATED):
            self.assertTrue(compare(parse(SOURCE), parse(d))["same_exact_directed_boundary"])
        self.assertTrue(audit(parse(SOURCE), parse(EQUIVALENT))["same_role_positions"])
        removed = audit(parse(SOURCE), parse(REMOVED))
        self.assertEqual(removed["removed"], [{"role": "mid", "point": ["10", "0"]}])
        self.assertEqual(removed["added"], [])
        moved = audit(parse(SOURCE), parse(MOVED))
        self.assertEqual(moved["source_sites"], moved["candidate_sites"])
        self.assertEqual(moved["added"], [{"role": "mid", "point": ["5", "0"]}])
        rotated = audit(parse(SOURCE), parse(ROTATED))
        self.assertEqual(len(rotated["removed"]), 3)
        self.assertEqual(len(rotated["added"]), 3)
        for invalid in ("M0 0L20 0L20 10L0 10L0 0Z",
                        "M0 0L21 0L20 10L0 10Z",
                        SOURCE + "M30 0L40 0L40 10L30 10Z"):
            with self.assertRaises(ValueError):
                audit(parse(SOURCE), parse(invalid))

    @unittest.skipUnless(shutil.which("inkscape") and importlib.util.find_spec("PIL"),
                         "optional Inkscape and Pillow")
    def test_actual_renderer(self):
        from PIL import Image
        with TemporaryDirectory() as td:
            root = Path(td)
            (root / "profile").mkdir()
            env = dict(os.environ, INKSCAPE_PROFILE_DIR=str(root / "profile"))
            for markers in (False, True):
                images = []
                for i, d in enumerate((SOURCE, EQUIVALENT, REMOVED, MOVED, ROTATED)):
                    src, out = root / f"{i}.svg", root / f"{i}.png"
                    attrs = (' marker-start="url(#start)" marker-mid="url(#mid)"'
                             ' marker-end="url(#end)"') if markers else ""
                    defs = '<defs>' + ''.join(
                        f'<marker id="{name}" markerUnits="userSpaceOnUse" '
                        'markerWidth="4" markerHeight="4" refX="2" refY="2" orient="0">'
                        f'<circle cx="2" cy="2" r="{r}" fill="{color}"/></marker>'
                        for name, r, color in (("start", 1.5, "blue"),
                                               ("mid", 1, "red"),
                                               ("end", 0.5, "green"))) + '</defs>'
                    src.write_text(
                        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 24 14" '
                        'width="240" height="140">' + defs + '<path d="' + d
                        + '" fill="none" stroke="black" stroke-width="1"' + attrs
                        + '/></svg>', encoding="utf-8")
                    subprocess.run(["inkscape", str(src), "--export-type=png",
                                    f"--export-filename={out}"], env=env, check=True,
                                   capture_output=True, timeout=30)
                    with Image.open(out) as im:
                        self.assertEqual(im.size, (240, 140))
                        pixels = im.convert("RGBA").tobytes()
                        images.append(tuple(pixels[k:k+4] for k in range(0, len(pixels), 4)))
                changed = [sum(a != b for a, b in zip(images[0], image))
                           for image in images]
                print(f"markers={markers}: {changed}")
                self.assertEqual(changed[:2], [0, 0])
                if markers:
                    self.assertTrue(all(n > 0 for n in changed[2:]))
                else:
                    self.assertEqual(changed, [0] * 5)
