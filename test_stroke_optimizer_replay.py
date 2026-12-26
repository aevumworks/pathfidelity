from importlib.util import find_spec
import shutil
import subprocess
import unittest

from stroke_optimizer_replay import replay


def pinned_svgo():
    if not shutil.which("node"):
        return False
    return subprocess.run(["node","-e","process.exit(require('svgo').VERSION==='4.0.0'?0:1)"],
                          capture_output=True,timeout=10).returncode==0


class StrokeOptimizerReplayTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("inkscape") and find_spec("PIL") and pinned_svgo(),
                         "requires Inkscape, Pillow, pinned SVGO 4.0.0")
    def test_native_stroke_transform_controls(self):
        rows=replay()["cases"]
        self.assertEqual(len(rows),8)
        for row in rows:
            with self.subTest(row=row):
                self.assertEqual(row["different_rgba_pixels"],0)
                self.assertEqual(row["retained_transform"],
                    not row["allow_stroked_transforms"] or not row["mid_edge_width_possible"])
                self.assertEqual(row["stroke_width"],
                    "8" if row["case"]=="uniform" and row["allow_stroked_transforms"] else "4")
