"""Replay frame ownership through real Pillow decoders and PNG export."""

import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
from tempfile import TemporaryDirectory

import PIL
from PIL import Image, ImageDraw
from owned_raster_frames import owned_rgba_frames

FORMATS = ("GIF", "TIFF", "PNG", "WEBP")
COLORS = ((255, 0, 0), (0, 128, 0), (0, 0, 255))
EDIT = (255, 255, 0)


def expected_pixels(index):
    return bytes(
        component
        for y in range(8)
        for x in range(8)
        for component in (*(
            EDIT if 1 <= x <= 4 and 1 <= y <= 4 else COLORS[index]
        ), 255)
    )


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def run(figure_path=None):
    rows = []
    panels = {}
    with TemporaryDirectory() as directory:
        root = Path(directory)
        for fmt in FORMATS:
            src = root / f"source.{fmt.lower()}"
            frames = [Image.new("RGB", (8, 8), color) for color in COLORS]
            frames[0].save(
                src, format=fmt, save_all=True, append_images=frames[1:],
                duration=100, lossless=True,
            )
            pin = digest(src)
            staged = root / "frame.png"
            for index, policy in product(range(3), ("count-after", "count-before", "owned")):
                if policy == "owned":
                    with owned_rgba_frames(src) as snapshots:
                        frame = next(f for f in snapshots if f.index == index)
                        # Advance through the rest and close before drawing.
                        for _ in snapshots:
                            pass
                    pix = frame.pixels
                    count, tell = frame.count, frame.index
                    ImageDraw.Draw(pix).rectangle((1, 1, 4, 4), fill=(*EDIT, 255))
                    pix.save(staged)
                else:
                    with Image.open(src) as reader:
                        reader.seek(index)
                        if policy == "count-before":
                            count = reader.n_frames
                        ImageDraw.Draw(reader).rectangle((1, 1, 4, 4), fill=EDIT)
                        if policy == "count-after":
                            count = reader.n_frames
                        tell = reader.tell()
                        reader.convert("RGBA").save(staged)
                with Image.open(staged) as delivered:
                    actual = delivered.convert("RGBA").tobytes()
                expected = expected_pixels(index)
                assert len(actual) == len(expected)
                if figure_path is not None and index == 0:
                    panels[(fmt, policy)] = actual
                rows.append({
                    "format": fmt, "frame": index, "policy": policy,
                    "count": count, "reported_frame": tell, "source_unchanged": digest(src) == pin,
                    "different_pixels": sum(
                        actual[i:i+4] != expected[i:i+4] for i in range(0, len(actual), 4)
                    ),
                    "actual_rgba_sha256": sha256(actual).hexdigest(),
                    "expected_rgba_sha256": sha256(expected).hexdigest(),
                })
    if figure_path is not None:
        render_figure(panels, figure_path)
    return {"pillow": PIL.__version__, "rows": rows}


def render_figure(panels, path):
    """Display native output pixels without smoothing or invented images."""
    canvas = Image.new("RGB", (610, 510), "#f4f6f9")
    draw = ImageDraw.Draw(canvas)
    draw.text((22, 16), f"Frame 0 edit / Pillow {PIL.__version__}", fill="#17293e", font_size=23)
    draw.text((22, 49), "Yellow 4x4 patch is required in each decoded 8x8 export.", fill="#44566a", font_size=15)
    for j, label in enumerate(("Count after", "Count before", "Owned frame")):
        draw.text((122+160*j, 85), label, fill="#17293e", font_size=17)
    for i, fmt in enumerate(FORMATS):
        y = 119 + 94*i
        draw.text((23, y+25), "APNG" if fmt == "PNG" else fmt, fill="#17293e", font_size=18)
        for j, policy in enumerate(("count-after", "count-before", "owned")):
            x = 136 + 160*j
            pixels = panels[(fmt, policy)]
            cell = Image.frombytes("RGBA", (8, 8), pixels)
            canvas.paste(cell.resize((64, 64), Image.Resampling.NEAREST), (x, y))
            wrong = sum(pixels[k:k+4] != expected_pixels(0)[k:k+4]
                        for k in range(0, len(pixels), 4))
            draw.text((x, y+66), f"{wrong} wrong px",
                      fill="#a1332e" if wrong else "#216946", font_size=14)
    with Path(path).open("xb") as out:
        canvas.save(out, format="PNG")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figure", type=Path, help="Create a new contact-sheet PNG.")
    args = parser.parse_args()
    print(json.dumps(run(args.figure), indent=2, sort_keys=True))
