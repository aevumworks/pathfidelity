"""Compare measured safe crop to actual native crop and encoded pixels."""
import hashlib,itertools,json
from PIL import Image,ImageDraw,ImageFont,__version__
from text_ink_crop import crop_bytes,png_bytes
from text_ink_receipt import scan


def run():
    aggregate=hashlib.sha256();total=lost=expanded=0
    for size,text,mode,anchor,stroke in itertools.product((10,12,18,24),('Hello','MMMMMMMMM','i'*20,'AVAVAVAV','Typography','W'*20),('1','L'),('la','mm'),(0,1)):
        im=Image.new('L',(1024,160));d=ImageDraw.Draw(im);d.fontmode=mode;f=ImageFont.load_default(size=size)
        pos=(512,80);box=list(d.textbbox(pos,text,font=f,anchor=anchor,stroke_width=stroke))
        d.text(pos,text,font=f,anchor=anchor,stroke_width=stroke,fill=255,stroke_fill=255)
        raw=im.tobytes();count=sum(im.histogram()[1:]);naive=sum(im.crop(box).histogram()[1:])
        lost+=naive!=count
        plan,pixels=crop_bytes(raw,*im.size,box,2)
        native=im.crop(plan['crop_box'])
        if native.size!=tuple(plan['size']) or native.tobytes()!=pixels or sum(native.histogram()[1:])!=count:
            raise ValueError('native cropped pixels differ or ink lost')
        png_bytes(pixels,*plan['size'])
        if scan(pixels,*plan['size'])!=plan['translated_ink']:
            raise ValueError('native translated output disagreement')
        expanded+=plan['expanded_for_ink'];total+=1
        aggregate.update(json.dumps(plan,sort_keys=True,separators=(',',':')).encode());aggregate.update(hashlib.sha256(pixels).digest())
    return dict(pillow=__version__,native_renders=total,naive_crops_losing_ink=lost,expanded_crops=expanded,
                exact_native_crop_and_encoded_pixel_readback=total,result_sha256=aggregate.hexdigest())

if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
