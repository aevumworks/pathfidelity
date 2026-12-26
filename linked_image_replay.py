"""Replay a byte-identical SVG delivered with different local image resources."""
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, __version__ as pillow_version

SVG = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="64" height="48" viewBox="0 0 64 48"><rect width="64" height="48" fill="#ffffff"/><image x="16" y="8" width="32" height="32" xlink:href="assets/tile%20one.png"/></svg>'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def png(color):
    buf = io.BytesIO()
    Image.new("RGB", (32, 32), color).save(buf, format="PNG", compress_level=0)
    return buf.getvalue()


def replay():
    approved = png((210, 30, 45))
    substituted = png((30, 45, 210))
    if len(approved) != len(substituted):
        raise RuntimeError("control PNG file lengths differ")
    version = subprocess.check_output(["inkscape", "--version"], text=True).strip()
    outputs = {}
    rasters = {}
    with tempfile.TemporaryDirectory(prefix="svg-linked-resource-") as tmp:
        root = Path(tmp)
        for name, resource in (("approved", approved), ("missing", None),
                               ("substituted", substituted), ("embedded", None)):
            case = root / name
            (case / "assets").mkdir(parents=True)
            source = case / "diagram.svg"
            payload = SVG
            if name == "embedded":
                payload = SVG.replace("assets/tile%20one.png",
                                      "data:image/png;base64," + base64.b64encode(approved).decode("ascii"))
            source.write_bytes(payload.encode("utf-8"))
            path = case / "assets" / "tile one.png"
            if resource is not None:
                path.write_bytes(resource)
            target = case / "render.png"
            env = dict(os.environ, INKSCAPE_PROFILE_DIR=str(root / "profile"))
            proc = subprocess.run(["inkscape", str(source), "--export-type=png",
                                   f"--export-filename={target}"],
                                  cwd=case, env=env, capture_output=True, check=False)
            if proc.returncode != 0 or not target.is_file():
                raise RuntimeError(f"{name} did not produce a render")
            with Image.open(target) as image:
                actual = image.convert("RGBA")
                if actual.size != (64, 48):
                    raise RuntimeError("unexpected output size")
                rasters[name] = actual.tobytes()
            outputs[name] = {
                "svg_sha256": digest(source.read_bytes()),
                "resource_bytes": path.stat().st_size if path.exists() else None,
                "resource_sha256": digest(path.read_bytes()) if path.exists() else None,
                "resource_matches_independent_approved_bytes": path.exists() and path.read_bytes() == approved,
                "renderer_exit": proc.returncode,
                "raster_sha256": digest(rasters[name]),
            }
        template = rasters["approved"]
        for name, raw in rasters.items():
            outputs[name]["changed_rgba_pixels"] = sum(
                template[i:i+4] != raw[i:i+4] for i in range(0, len(template), 4))
    return {"inkscape": version, "pillow": pillow_version, "frame_pixels": 64 * 48,
            "approved_resource_sha256": digest(approved), "cases": outputs}


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, sort_keys=True))
