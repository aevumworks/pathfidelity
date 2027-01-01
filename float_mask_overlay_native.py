import hashlib,io,json
from PIL import Image,ImageDraw
from float_mask_overlay import inspect,apply_mask

def save(im,fmt):
    b=io.BytesIO();im.save(b,format=fmt);return b.getvalue()

def replay():
    rows=[]
    for shape in ("polygon","regular_polygon","rectangle"):
        for width in (1,2,3):
            for ink in (-2.5,7.25):
                base=Image.new("F",(48,48),0.25);mask=Image.new("L",base.size)
                spec={"polygon":[(5,7),(30,6),(38,27),(13,35)],"regular_polygon":(24,24,17),"rectangle":(5,7,38,35)}[shape]
                def draw(im,value):
                    args=(spec,6) if shape=="regular_polygon" else (spec,)
                    getattr(ImageDraw.Draw(im),shape)(*args,outline=value,width=width)
                draw(mask,255);native=base.copy();draw(native,ink)
                a=save(base,"TIFF");m=save(mask,"PNG");pins=[hashlib.sha256(x).hexdigest() for x in (a,m)]
                actual=inspect(a,m,save(native,"TIFF"),ink,*pins)
                fixed=inspect(a,m,save(apply_mask(base,mask,ink),"TIFF"),ink,*pins)
                assert fixed["matched"] and actual["matched"]==(shape=="rectangle" or width==1)
                rows.append({"shape":shape,"width":width,"ink":ink,"native":actual,"mask_control":fixed})
    return rows
if __name__=="__main__":print(json.dumps(replay(),sort_keys=True,indent=2))
