import hashlib
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

CAPTURES = Path(__file__).with_name("examples") / "owned-raster-frames"
PIL_AVAILABLE = importlib.util.find_spec("PIL") is not None


class OwnedFrameTests(unittest.TestCase):
    def test_archived_evidence(self):
        for version in ("12.2.0", "13.0.0"):
            data = json.loads((CAPTURES / f"pillow-{version}.json").read_text())
            self.assertEqual(data["pillow"], version)
            rows = data["rows"]
            self.assertEqual(len(rows), 36)
            self.assertEqual(len({(r["format"], r["frame"], r["policy"]) for r in rows}), 36)
            for row in rows:
                self.assertEqual(row["count"], 3)
                self.assertEqual(row["frame"], row["reported_frame"])
                self.assertTrue(row["source_unchanged"])
                base = [bytes(c) for c in ((255, 0, 0, 255), (0, 128, 0, 255), (0, 0, 255, 255))][row["frame"]]
                edit = bytes((255, 255, 0, 255))
                expected = bytearray(base * 64)
                for y in range(1, 5):
                    expected[(8*y+1)*4:(8*y+5)*4] = edit * 4
                self.assertEqual(row["expected_rgba_sha256"], hashlib.sha256(expected).hexdigest())
                reverted = row["policy"] == "count-after" and row["format"] in ("GIF", "TIFF") and row["frame"] < 2
                self.assertEqual(row["different_pixels"], 16 if reverted else 0)
                self.assertEqual(row["actual_rgba_sha256"],
                                 hashlib.sha256(base * 64 if reverted else expected).hexdigest())

    @unittest.skipUnless(PIL_AVAILABLE, "Pillow is optional")
    def test_native_two_version_capture(self):
        from raster_frame_native import run
        report = run()
        for row in report["rows"]:
            if row["policy"] == "owned":
                self.assertEqual(row["different_pixels"], 0)
                self.assertTrue(row["source_unchanged"])
        path = CAPTURES / f"pillow-{report['pillow']}.json"
        if path.exists():
            self.assertEqual(report, json.loads(path.read_text()))

    @unittest.skipUnless(PIL_AVAILABLE, "Pillow is optional")
    def test_figure_displays_actual_pixel_grid(self):
        from PIL import Image
        from raster_frame_native import run
        with TemporaryDirectory() as temp:
            figure = Path(temp) / "figure.png"
            report = run(figure)
            by_cell = {(r["format"], r["policy"]): r
                       for r in report["rows"] if r["frame"] == 0}
            with Image.open(figure) as im:
                for i, fmt in enumerate(("GIF", "TIFF", "PNG", "WEBP")):
                    for j, policy in enumerate(("count-after", "count-before", "owned")):
                        # Sample the actual center of each enlarged 8x8 source pixel.
                        px = bytes(c for y in range(8) for x in range(8)
                                   for c in (*im.getpixel((136+160*j+8*x+4, 119+94*i+8*y+4)), 255))
                        self.assertEqual(hashlib.sha256(px).hexdigest(),
                                         by_cell[fmt, policy]["actual_rgba_sha256"])
            with self.assertRaises(FileExistsError):
                run(figure)

    @unittest.skipUnless(PIL_AVAILABLE, "Pillow is optional")
    def test_retained_frames_do_not_alias_reader_or_each_other(self):
        from PIL import Image
        from owned_raster_frames import owned_rgba_frames

        with TemporaryDirectory() as temp:
            src = Path(temp) / "alpha.png"
            first = Image.new("RGBA", (5, 4), (7, 8, 9, 13))
            second = Image.new("RGBA", (5, 4), (20, 30, 40, 89))
            first.save(src, save_all=True, append_images=[second], duration=[10, 20])
            original = src.read_bytes()
            with owned_rgba_frames(src) as frames:
                a = next(frames)
                a.pixels.putpixel((0, 0), (99, 88, 77, 66))
                b = next(frames)
                self.assertEqual((a.index, b.index, a.count, b.count), (0, 1, 2, 2))
            self.assertEqual(a.pixels.getpixel((0, 0)), (99, 88, 77, 66))
            self.assertEqual(b.pixels.getpixel((0, 0)), (20, 30, 40, 89))
            self.assertEqual(src.read_bytes(), original)
            static = Path(temp) / "static.png"
            first.save(static)
            with owned_rgba_frames(static) as frames:
                only = next(frames)
            self.assertEqual((only.index, only.count), (0, 1))
            self.assertEqual(only.pixels.getpixel((0, 0)), (7, 8, 9, 13))


if __name__ == "__main__":
    unittest.main()
