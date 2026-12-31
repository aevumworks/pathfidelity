"""Read-only acceptance of local trusted, opaque PNG quantization outputs."""
import argparse,hashlib,io,json,re
from pathlib import Path
from quantization_receipt import review

MAX_BYTES=8*1024*1024
MAX_PIXELS=262144

def snapshot(path):
    with Path(path).open("rb") as f: data=f.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES or not data:raise ValueError("PNG byte budget exceeded or empty")
    return data

def decode(data):
    from PIL import Image
    try:
        image=Image.open(io.BytesIO(data),formats=["PNG"])
    except Image.DecompressionBombError as e:
        raise ValueError("image exceeds reader pixel limit") from e
    with image as im:
        if im.mode not in ("RGB","L","P") or im.n_frames!=1:
            raise ValueError("requires single-frame RGB, L or P PNG")
        if "transparency" in im.info or "icc_profile" in im.info:
            raise ValueError("transparency or embedded profile is outside encoded-RGB comparison")
        if im.width*im.height>MAX_PIXELS:
            raise ValueError("pixel budget exceeded")
        im.load()
        return im.size,list(im.convert("RGB").get_flattened_data())

def compare(source,output,source_sha256,colors,*,nearest=False,exact_if_fits=False):
    if not re.fullmatch(r"[0-9a-f]{64}",source_sha256):
        raise ValueError("expected lowercase SHA-256")
    if type(colors) is not int or not 1<=colors<=256:
        raise ValueError("invalid color budget")
    if not (nearest or exact_if_fits):
        raise ValueError("choose an explicit quality policy")
    s=snapshot(source)
    if hashlib.sha256(s).hexdigest()!=source_sha256:
        raise ValueError("approved source bytes do not match")
    t=snapshot(output)
    size,pixels=decode(s)
    out_size,out=decode(t)
    base={"source_sha256":source_sha256,"output_sha256":hashlib.sha256(t).hexdigest(),
          "source_size":list(size),"output_size":list(out_size),"requested_colors":colors}
    if size!=out_size:
        return {**base,"accepted":False,"reason":"size-mismatch"}
    if len(set(out))>colors:
        return {**base,"accepted":False,"reason":"palette-budget","output_colors":len(set(out))}
    receipt=review(pixels,out,colors)
    criteria={}
    if nearest:criteria["nearest_used_palette"]=receipt["nonnearest_pixels"]==0
    if exact_if_fits:criteria["exact_when_capacity_fits"]=receipt["exact_pixels"] if receipt["capacity_sufficient"] else None
    active=[v for v in criteria.values() if v is not None]
    if not active:raise ValueError("selected exact policy is not applicable to source color count")
    return {**base,"accepted":all(active),"criteria":criteria,"receipt":receipt}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source");parser.add_argument("output")
    parser.add_argument("--source-sha256",required=True);parser.add_argument("--colors",type=int,required=True)
    parser.add_argument("--require-nearest",action="store_true");parser.add_argument("--require-exact-if-fits",action="store_true")
    a=parser.parse_args()
    try:result=compare(a.source,a.output,a.source_sha256,a.colors,nearest=a.require_nearest,exact_if_fits=a.require_exact_if_fits)
    except (ImportError,OSError,ValueError,TypeError) as e:
        parser.exit(2,f"PNG quality evidence unavailable: {e}\n")
    print(json.dumps(result,sort_keys=True))
    return 0 if result["accepted"] else 1
if __name__=="__main__":raise SystemExit(main())
