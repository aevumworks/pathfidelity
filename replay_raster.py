"""Optional raster observation of the same pinned SVGO witness (not a visual quality score)."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import tempfile

from replay_svgo import NODE, SOURCE_SHA256

SIZES = (24, 96, 384, 1536)


def alpha_metrics(before, after):
    import numpy as np
    from scipy.ndimage import label
    if before.shape != after.shape or before.ndim != 2:
        raise ValueError("Expected equal two-dimensional alpha arrays")
    if not before.size:
        raise ValueError("zero-size array to reduction operation maximum which has no identity")
    # Tile both axes: a very wide single row must not allocate full-frame
    # temporaries either. Threshold metrics remain pixelwise, while connected
    # components still use the complete image (independent tiles would be wrong).
    budget = 262144
    width = min(before.shape[1], budget)
    rows = max(1, budget // width)
    changed = threshold_changed = 0
    maximum = None
    for y in range(0, before.shape[0], rows):
        for x in range(0, before.shape[1], width):
            a = before[y:y+rows, x:x+width]
            b = after[y:y+rows, x:x+width]
            delta = np.abs(a.astype(np.int16) - b.astype(np.int16))
            changed += int(np.count_nonzero(delta))
            threshold_changed += int(np.count_nonzero((a >= 128) != (b >= 128)))
            peak = int(delta.max())
            maximum = peak if maximum is None else max(maximum, peak)
    del delta
    four = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    eight = np.ones((3, 3))
    components4, components8 = [], []
    for frame in (before, after):
        mask = frame >= 128
        components4.append(label(mask, four)[1])
        components8.append(label(mask, eight)[1])
        del mask
    return {"alpha_difference_pixels": changed,
            "threshold_mask_difference_pixels": threshold_changed,
            "maximum_alpha_difference": maximum,
            "components4": components4, "components8": components8}


def replay(asset):
    import numpy as np
    from PIL import Image
    raw = asset.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Use the exact pinned asset; arbitrary SVGs are unsupported")
    result = subprocess.run(["node", "-e", NODE], input=raw, capture_output=True,
                            check=True, cwd=Path(__file__).resolve().parent)
    variants = {"source": raw, **{f"precision{r['precision']}": r['svg'].encode("utf-8")
                                 for r in json.loads(result.stdout) if not r['absolute']}}
    observations = []
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        env = os.environ.copy()
        env.update({"HOME": str(root), "XDG_CONFIG_HOME": str(root / "config"),
                    "XDG_CACHE_HOME": str(root / "cache"), "XDG_DATA_HOME": str(root / "data")})
        for name, data in variants.items():
            (root / f"{name}.svg").write_bytes(data)
        for size in SIZES:
            frames = {}
            for name in variants:
                inpath, outpath = root / f"{name}.svg", root / f"{name}-{size}.png"
                subprocess.run(["inkscape", str(inpath), "--export-type=png",
                                f"--export-width={size}", f"--export-height={size}",
                                f"--export-filename={outpath}"], env=env, cwd=root,
                               check=True, capture_output=True)
                with Image.open(outpath) as im:
                    if im.size != (size, size):
                        raise ValueError("Unexpected raster dimensions")
                    frames[name] = np.asarray(im.convert("RGBA"))[:, :, 3]
            for name in ("precision2", "precision3"):
                observations.append({"size": size, "variant": name,
                                     **alpha_metrics(frames["source"], frames[name])})
        version = subprocess.run(["inkscape", "--version"], env=env, cwd=root,
                                 check=True, capture_output=True, text=True).stdout.strip()
    return {"renderer": version, "alpha_threshold": 128, "observations": observations}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("asset", type=Path)
    a = p.parse_args()
    try:
        print(json.dumps(replay(a.asset), indent=2))
    except (OSError, ImportError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        p.exit(2, f"Cannot replay pinned raster: {exc}\n")


if __name__ == "__main__":
    main()
