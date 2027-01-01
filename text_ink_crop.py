"""Crop a padded, isolated grayscale label without clipping its measured ink."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile

from text_ink_receipt import load_plane, review, scan


def crop_plan(raw, width, height, box, padding):
    if type(padding) is not int or not 1 <= padding <= 256:
        raise ValueError('padding must be an integer between 1 and 256')
    observed = review(raw, width, height, box)
    actual = observed['actual']
    l, t = min(box[0], actual[0])-padding, min(box[1], actual[1])-padding
    r, b = max(box[2], actual[2])+padding, max(box[3], actual[3])+padding
    if not 0 <= l < r <= width or not 0 <= t < b <= height:
        raise ValueError('insufficient original canvas for requested padding')
    def translated(rect):
        return [rect[0]-l, rect[1]-t, rect[2]-l, rect[3]-t]
    return dict(crop_box=[l,t,r,b], size=[r-l,b-t], translated_declared=translated(box),
                translated_ink=translated(actual), original_ink=actual,
                expanded_for_ink=not observed['accepted'], padding=padding)


def crop_bytes(raw, width, height, box, padding):
    plan = crop_plan(raw,width,height,box,padding)
    l,t,r,b=plan['crop_box']; w,h=plan['size']
    out=b''.join(raw[y*width+l:y*width+r] for y in range(t,b))
    if scan(out,w,h) != plan['translated_ink'] or len(out)!=w*h:
        raise ValueError('crop translation failed independent pixel acceptance')
    return plan,out


def png_bytes(raw,width,height):
    from PIL import Image
    stream=io.BytesIO()
    Image.frombytes('L',(width,height),raw).save(stream,format='PNG')
    encoded=stream.getvalue()
    with Image.open(io.BytesIO(encoded),formats=['PNG']) as check:
        if check.mode!='L' or check.size!=(width,height) or check.tobytes()!=raw:
            raise ValueError('encoded PNG failed exact pixel readback')
    return encoded


def save_exclusive(path, content):
    """Publish a verified new file; a shared name is never overwritten."""
    target=Path(path)
    fd,name=tempfile.mkstemp(dir=target.parent,prefix='.ink-crop-')
    staged=Path(name)
    try:
        with os.fdopen(fd,'wb') as stream:
            stream.write(content)
        if staged.read_bytes()!=content:
            raise OSError('staged output verification failed')
        os.link(staged,target)
    finally:
        staged.unlink(missing_ok=True)


def deliver(plan_path,png,pin,padding,out):
    plan,raw,image_hash=load_plane(plan_path,png,pin)
    result,pixels=crop_bytes(raw,plan['width'],plan['height'],plan['box'],padding)
    encoded=png_bytes(pixels,*result['size'])
    save_exclusive(out,encoded)
    return {**result,'approved_sha256':pin,'input_sha256':image_hash,
            'output_sha256':hashlib.sha256(encoded).hexdigest(),
            'output_pixels_sha256':hashlib.sha256(pixels).hexdigest()}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('approved');p.add_argument('png');p.add_argument('--require-approved-sha256',required=True)
    p.add_argument('--padding',type=int,required=True);p.add_argument('--out',required=True)
    a=p.parse_args()
    try: result=deliver(a.approved,a.png,a.require_approved_sha256,a.padding,a.out)
    except (OSError,ValueError,TypeError,ImportError,RecursionError):
        print(json.dumps({'status':'unavailable'})); return 2
    print(json.dumps(result,sort_keys=True));return 0

if __name__=='__main__': raise SystemExit(main())
