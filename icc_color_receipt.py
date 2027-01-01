"""Read-only color-managed RGB PNG comparison in an explicitly pinned target profile."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from fractions import Fraction

LIMIT=32*1024*1024
PIXELS=4*1024*1024
PROFILE=64*1024


def bounded(path,limit):
    with Path(path).open("rb") as f:raw=f.read(limit+1)
    if len(raw)>limit:raise ValueError("byte budget exceeded")
    return raw


def pinned(path,limit,pin):
    raw=bounded(path,limit)
    if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError("approval digest mismatch")
    return raw


def normalized(raw,target):
    from PIL import Image,ImageCms
    if len(raw)>LIMIT or not 1<=len(target)<=PROFILE:raise ValueError("byte budget exceeded")
    with Image.open(io.BytesIO(raw)) as im:
        if im.format!="PNG" or im.mode!="RGB" or getattr(im,"n_frames",1)!=1 or not 1<=im.width*im.height<=PIXELS:
            raise ValueError("bounded single RGB PNG required")
        embedded=im.info.get("icc_profile")
        if type(embedded) is not bytes or not 1<=len(embedded)<=PROFILE:
            raise ValueError("embedded ICC profile required")
        size=im.size;im.load()
        out_profile=ImageCms.ImageCmsProfile(io.BytesIO(target))
        in_profile=ImageCms.ImageCmsProfile(io.BytesIO(embedded))
        # Even same-profile input is parsed; the native identity route is used.
        rgb=ImageCms.profileToProfile(im,in_profile,out_profile,outputMode="RGB",
            renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC).tobytes()
        if len(rgb)!=size[0]*size[1]*3:raise ValueError("unexpected raster bytes")
        return size,rgb


def compare(approved,candidate,target,max_channel_error):
    if type(max_channel_error) is not int or not 0<=max_channel_error<=255:
        raise ValueError("explicit channel tolerance required")
    sa,a=normalized(approved,target);sb,b=normalized(candidate,target)
    if sa!=sb:
        return {"status":"mismatch","matches":False,"size_matches":False}
    maximum=total=changed=over=0
    for i in range(0,len(a),3):
        ds=tuple(abs(a[i+k]-b[i+k]) for k in range(3))
        maximum=max(maximum,*ds);total+=sum(ds);changed+=any(ds)
        over+=max(ds)>max_channel_error
    return {"status":"match" if not over else "mismatch","matches":not over,"size_matches":True,
            "pixels":len(a)//3,"changed_pixels":changed,"pixels_over_tolerance":over,
            "max_channel_delta":maximum,"mean_absolute_channel_delta":str(Fraction(total,len(a))),
            "max_channel_error":max_channel_error,
            "scope":"8-bit RGB target-profile codes using relative colorimetric transform; not a perceptual or display-device guarantee"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("approved",type=Path);p.add_argument("candidate",type=Path);p.add_argument("--target-profile",type=Path,required=True)
    p.add_argument("--require-approved-sha256",required=True);p.add_argument("--require-profile-sha256",required=True)
    p.add_argument("--max-channel-error",type=int,required=True);a=p.parse_args()
    try:
        from PIL import Image,ImageCms
    except ImportError:
        print(json.dumps({"status":"unavailable"}));return 2
    try:
        r=compare(pinned(a.approved,LIMIT,a.require_approved_sha256),bounded(a.candidate,LIMIT),
                  pinned(a.target_profile,PROFILE,a.require_profile_sha256),a.max_channel_error)
    except (OSError,ValueError,TypeError,ImageCms.PyCMSError,Image.DecompressionBombError):
        print(json.dumps({"status":"unavailable"}));return 2
    print(json.dumps(r,sort_keys=True));return int(not r["matches"])

if __name__=="__main__":raise SystemExit(main())
