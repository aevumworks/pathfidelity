"""Review nonzero ink confinement in an isolated grayscale PNG label."""
import argparse
import hashlib
import io
import json
from pathlib import Path

MAX_PIXELS = 16_000_000
MAX_BYTES = 32 * 1024 * 1024


def dimensions(width, height):
    if (type(width) is not int or type(height) is not int or
            not 3 <= width <= 8192 or not 3 <= height <= 8192 or width * height > MAX_PIXELS):
        raise ValueError('bounded grayscale plane required')


def scan(raw, width, height):
    dimensions(width, height)
    if type(raw) is not bytes or len(raw) != width * height:
        raise ValueError('one byte per pixel required')
    left, top, right, bottom = width, height, 0, 0
    for y in range(height):
        row = raw[y * width:(y + 1) * width]
        nonzero = row.lstrip(b'\0')
        if nonzero:
            left = min(left, width - len(nonzero))
            right = max(right, len(row.rstrip(b'\0')))
            top = min(top, y)
            bottom = y + 1
    return [left, top, right, bottom] if bottom else None


def review(raw, width, height, box):
    dimensions(width, height)
    if (type(box) is not list or len(box) != 4 or any(type(v) is not int for v in box)
            or not (0 <= box[0] < box[2] <= width and 0 <= box[1] < box[3] <= height)):
        raise ValueError('explicit in-canvas half-open rectangle required')
    actual = scan(raw, width, height)
    if actual is None:
        raise ValueError('blank ink plane cannot prove a rendered label')
    if actual[0] == 0 or actual[1] == 0 or actual[2] == width or actual[3] == height:
        raise ValueError('ink touches canvas edge; clipping cannot be ruled out')
    overflow = [max(0, box[0] - actual[0]), max(0, box[1] - actual[1]),
                max(0, actual[2] - box[2]), max(0, actual[3] - box[3])]
    # Count a pixel once even if it lies beyond two rectangle edges.
    # The C-backed bytes.count avoids building pixel tuples or a second mask.
    ink_pixels = len(raw) - raw.count(0)
    l, t, r, b = box
    retained = sum((r-l) - raw[y*width+l:y*width+r].count(0) for y in range(t,b))
    outside = ink_pixels - retained
    return dict(accepted=not any(overflow), actual=actual, declared=box,
                overflow_ltrb=overflow, ink_pixels=ink_pixels,
                retained_ink_pixels=retained, outside_ink_pixels=outside,
                pixels_sha256=hashlib.sha256(raw).hexdigest())


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError('duplicate plan member')
        result[k] = v
    return result


def read(path, limit):
    with Path(path).open('rb') as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError('file exceeds byte budget')
    return raw


def load_plane(plan_path, image_path, pin):
    from PIL import Image
    plan_bytes = read(plan_path, 4096)
    if hashlib.sha256(plan_bytes).hexdigest() != pin:
        raise ValueError('approved plan digest mismatch')
    plan = json.loads(plan_bytes, object_pairs_hook=unique)
    if type(plan) is not dict or set(plan) != {'width', 'height', 'box'}:
        raise ValueError('explicit canvas and rectangle required')
    dimensions(plan['width'], plan['height'])
    image_bytes = read(image_path, MAX_BYTES)
    try:
        opened = Image.open(io.BytesIO(image_bytes), formats=['PNG'])
    except Image.DecompressionBombError:
        raise ValueError('image pixel budget exceeded') from None
    with opened as im:
        if (im.mode != 'L' or im.size != (plan['width'], plan['height']) or
                im.n_frames != 1 or 'transparency' in im.info):
            raise ValueError('single opaque 8-bit grayscale PNG of approved size required')
        raw = im.tobytes()
    return plan, raw, hashlib.sha256(image_bytes).hexdigest()


def verify(plan_path, image_path, pin):
    plan, raw, image_hash = load_plane(plan_path, image_path, pin)
    return {**review(raw,plan['width'],plan['height'],plan['box']),
            'approved_sha256': pin, 'image_sha256': image_hash}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('approved'); parser.add_argument('png')
    parser.add_argument('--require-approved-sha256', required=True)
    args = parser.parse_args()
    try:
        report = verify(args.approved, args.png, args.require_approved_sha256)
    except (OSError, ValueError, TypeError, ImportError, RecursionError):
        print(json.dumps({'status': 'unavailable'})); return 2
    print(json.dumps(report, sort_keys=True)); return 0 if report['accepted'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
