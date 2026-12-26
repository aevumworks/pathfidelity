"""Remap one explicit objectBoundingBox clip child through linear-path flattening."""
import argparse
import json

from affine_path import flatten
from gradient_map import remap


def clip_mapping(path, transforms, clip_path):
    # The same bounding-box coordinate equation as gradient mapping,
    # but the transform belongs on the clip child, not its parent.
    mapped = remap(path, transforms)
    matrix = mapped["svg_gradient_transform"]
    # Validate the child even when no exact finite matrix is available.
    original = flatten(clip_path, [])
    child = None
    if matrix is not None:
        try:
            child = flatten(original["path"], [matrix])["path"]
        except ValueError:
            # Exact matrix is still usable as an explicit child transform;
            # a literal flattened path may exceed the supported bounds.
            child = None
    return {"path": mapped["path"], "clip_matrix": mapped["gradient_matrix"],
            "svg_clip_child_transform": matrix, "flattened_clip_child": child}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", help="target's original closed straight-line path")
    p.add_argument("clip_path", help="one closed straight-line objectBoundingBox clip child")
    p.add_argument("--transform", action="append", default=[])
    args = p.parse_args()
    try:
        result = clip_mapping(args.path, args.transform, args.clip_path)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result))
    return 0 if result["svg_clip_child_transform"] is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
