"""Compare explicit integer mask to native Pillow rendering and verified TIFF."""
import hashlib,io,json
from PIL import Image,ImageDraw,__version__
from rectangle_mask_plan import mask,png
from float_mask_overlay import apply_mask,inspect,review
def tiff(im):
    out=io.BytesIO();im.save(out,format="TIFF");return out.getvalue()
def replay():
    rows=[]
    for box in ([2,3,12,10],[0,0,8,8],[5,1,15,15]):
      for width in (1,2,3,4):
        size=[16,16];m=mask(size,box,width);raw=png(size,m)
        with Image.open(io.BytesIO(raw)) as mi:assert mi.mode=="L" and mi.size==tuple(size) and mi.tobytes()==m;mi=mi.copy()
        integer=Image.new("L",size);x0,y0,x1,y1=box
        xy=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        ImageDraw.Draw(integer).polygon(xy,outline=255,width=width)
        assert integer.tobytes()==m
        for ink in (-2.5,7.25):
          source=Image.new("F",size,0.25);src=tiff(source)
          for op in ("polygon","rectangle"):
            dst=source.copy();draw=ImageDraw.Draw(dst)
            getattr(draw,op)(xy if op=="polygon" else box,outline=ink,width=width)
            native=review(source.tobytes(),m,dst.tobytes(),ink)
            repaired=apply_mask(source,mi,ink)
            verified=inspect(src,raw,tiff(repaired),ink,hashlib.sha256(src).hexdigest(),hashlib.sha256(raw).hexdigest())
            assert verified["matched"] and source.tobytes()==Image.new("F",size,0.25).tobytes()
            rows.append({"box":box,"width":width,"ink":ink,"op":op,"mask_pixels":m.count(255),"native":native,"repaired":verified["matched"]})
    return {"pillow":__version__,"rows":rows}
if __name__=="__main__":print(json.dumps(replay(),indent=2))
