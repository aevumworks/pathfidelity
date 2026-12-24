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
    delta = np.abs(before.astype(np.int16) - after.astype(np.int16))
    a, b = before >= 128, after >= 128
    four = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    eight = np.ones((3, 3))
    return {"alpha_difference_pixels": int(np.count_nonzero(delta)),
            "threshold_mask_difference_pixels": int(np.count_nonzero(a != b)),
            "maximum_alpha_difference": int(delta.max()),
            "components4": [label(x, four)[1] for x in (a, b)],
            "components8": [label(x, eight)[1] for x in (a, b)]}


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
