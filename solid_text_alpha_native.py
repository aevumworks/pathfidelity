"""Native monochrome solid text controls; no embedded color font claims."""
import hashlib,io,json
from PIL import Image,ImageDraw,ImageFont
from solid_text_alpha_receipt import verify
from solid_text_alpha_export import make_png

def png(im):
    b=io.BytesIO();im.save(b,format="PNG");return b.getvalue()

def capture():
    rows=[]
    for font_size in (12,18,30):
        font=ImageFont.load_default(font_size)
        for label in ("Ink","FRAME 42"):
            mask=Image.new("L",(180,64));ImageDraw.Draw(mask).text((8,8),label,fill=255,font=font)
            raw=png(mask);pin=hashlib.sha256(raw).hexdigest()
            for color in ((255,0,0),(35,150,240),(255,255,255)):
                for embedded in (False,True):
                    delivered=Image.new("RGBA",mask.size)
                    ImageDraw.Draw(delivered).text((8,8),label,fill=color,font=font,embedded_color=embedded)
                    r=verify(raw,png(delivered),color,pin)
                    r.pop("approved_sha256");r.pop("delivered_sha256")
                    assert r["alpha_mismatch_pixels"]==0 and r["matched"]==(not embedded)
                    corrected,cr=make_png(raw,color,pin);assert cr["matched"]
                    rows.append({"corrected_match":cr["matched"],"size":font_size,"label":label,"color":color,"embedded_color":embedded,**r})
    return rows
if __name__=="__main__":print(json.dumps(capture(),indent=2,sort_keys=True))
