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


def _strip_components(frame, structure, diagonal, *, budget=262144):
    """Count global components by reconciling adjacent strip boundaries."""
    import numpy as np
    from scipy.ndimage import label
    width=frame.shape[1]
    step=max(1,budget//width)
    total=0
    previous=None
    for start in range(0,frame.shape[0],step):
        tags,count=label(frame[start:start+step]>=128,structure)
        total+=int(count)
        offset=int(previous.max()) if previous is not None else 0
        parent={}
        def root(k):
            while k in parent and parent[k]!=k:
                parent[k]=parent.get(parent[k],parent[k])
                k=parent[k]
            return k
        if previous is not None:
            top=tags[0]
            seams=[(previous,top)]
            if diagonal:
                seams.extend(((previous[:-1],top[1:]),(previous[1:],top[:-1])))
            for a,b in seams:
                present=(a!=0)&(b!=0)
                if not np.any(present):continue
                for left,right in np.unique(np.column_stack((a[present],b[present])),axis=0):
                    x,y=root(int(left)),root(offset+int(right))
                    if x!=y:
                        parent[y]=x
                        total-=1
        if start+step>=frame.shape[0]:break
        # Only components touching the bottom seam may meet a future strip.
        # Compact their global equivalences; all other components are counted
        # already and can be discarded, including previous-only roots.
        unique,inverse=np.unique(tags[-1],return_inverse=True)
        compact={}
        codes=np.zeros(len(unique),dtype=np.int32)
        for i,tag in enumerate(unique):
            if tag:
                k=root(offset+int(tag))
                codes[i]=compact.setdefault(k,len(compact)+1)
        previous=codes[inverse]
        del tags
    return total


def alpha_metrics(before, after):
    import numpy as np
    from scipy.ndimage import label
    if before.shape != after.shape or before.ndim != 2:
        raise ValueError("Expected equal two-dimensional alpha arrays")
    if not before.size:
        raise ValueError("zero-size array to reduction operation maximum which has no identity")
    # Tile both axes: a very wide single row must not allocate full-frame
    # temporaries either. Threshold metrics remain pixelwise; connected
    # components reconcile strip seams to preserve the entire image's topology.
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
        if frame.size<=budget:
            mask = frame >= 128
            components4.append(label(mask, four)[1])
            components8.append(label(mask, eight)[1])
            del mask
        else:
            components4.append(_strip_components(frame,four,False,budget=budget))
            components8.append(_strip_components(frame,eight,True,budget=budget))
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
