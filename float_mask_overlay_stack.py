"""Independent exact float32 receipt for an ordered stack of approved binary masks."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
from float_mask_overlay import decode, MAX_BYTES

MAX_PIXELS = 1_000_000
MAX_LAYERS = 32


def review(source, layers, delivered):
    """Layer order is bottom to top; a later selected pixel owns the final value."""
    count = len(source) // 4
    if (not 1 <= count <= MAX_PIXELS or len(source) != 4*count
            or len(delivered) != len(source) or not 1 <= len(layers) <= MAX_LAYERS):
        raise ValueError("aligned bounded float32 raster and mask stack required")
    owners = bytearray(count)
    inks = [None]
    for i, (mask, ink) in enumerate(layers, 1):
        if len(mask) != count or set(mask) - {0, 255}:
            raise ValueError("aligned binary mask required")
        bits = struct.pack("=f", ink)
        if not math.isfinite(struct.unpack("=f", bits)[0]):
            raise ValueError("finite binary32 ink required")
        inks.append(bits)
        for j, val in enumerate(mask):
            if val:
                owners[j] = i
    pixels = [0] * len(inks)
    errors = [0] * len(inks)
    for i, owner in enumerate(owners):
        pixels[owner] += 1
        a = i*4
        expected = inks[owner] if owner else source[a:a+4]
        errors[owner] += delivered[a:a+4] != expected
    return {"matched": not any(errors), "pixels_by_final_owner": pixels,
            "mismatched_by_final_owner": errors, "layers": len(layers)}


def read(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES+1)
    if len(raw) > MAX_BYTES:
        raise ValueError("file budget")
    return raw


def pinned(path, sha):
    raw = read(path)
    if hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError("approved source or mask digest mismatch")
    return raw


def accept(source_path, source_sha, layer_args, delivered_path):
    if not 1 <= len(layer_args) <= MAX_LAYERS:
        raise ValueError("layer budget")
    source = decode(pinned(source_path, source_sha), "F", ["TIFF"])
    if source.width*source.height > MAX_PIXELS:
        raise ValueError("pixel budget")
    delivered = decode(read(delivered_path), "F", ["TIFF"])
    if source.size != delivered.size:
        raise ValueError("dimensions")
    layers = []
    for path, sha, ink in layer_args:
        mask = decode(pinned(path, sha), "L", ["PNG"])
        if mask.size != source.size:
            raise ValueError("mask dimensions")
        layers.append((mask.tobytes(),float(ink)))
    return review(source.tobytes(), layers, delivered.tobytes())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source")
    p.add_argument("source_sha256")
    p.add_argument("delivered")
    p.add_argument("--layer", nargs=3, action="append", required=True,
                   metavar=("MASK", "SHA256", "INK"))
    args = p.parse_args()
    try:
        result = accept(args.source, args.source_sha256, args.layer, args.delivered)
    except (OSError, ValueError, OverflowError, ImportError):
        p.exit(2, "Float stack evidence unavailable or invalid\n")
    print(json.dumps(result,sort_keys=True))
    return int(not result["matched"])


if __name__ == "__main__":
    raise SystemExit(main())
