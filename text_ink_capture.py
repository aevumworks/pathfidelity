"""Observe actual ink bounds on ordinary grayscale text rendering."""
import hashlib
import itertools
import json
from PIL import Image, ImageDraw, ImageFont, __version__, features
from text_ink_receipt import review


def ink_box(raw, width, height):
    xs=[]; ys=[]; ends=[]
    for y in range(height):
        row=raw[y*width:(y+1)*width]
        if row.strip(b'\0'):
            ys.append(y); xs.append(width-len(row.lstrip(b'\0'))); ends.append(len(row.rstrip(b'\0')))
    return [min(xs), min(ys), max(ends), max(ys)+1] if ys else None


def run():
    records=[]
    for size,text,mode,anchor,stroke in itertools.product((10,12,18,24),('Hello','MMMMMMMMM','i'*20,'AVAVAVAV','Typography','W'*20),('1','L'),('la','mm'),(0,1)):
        image=Image.new('L',(1024,160)); draw=ImageDraw.Draw(image)
        draw.fontmode=mode; font=ImageFont.load_default(size=size)
        pos=(512,80)
        declared=list(draw.textbbox(pos,text,font=font,anchor=anchor,stroke_width=stroke))
        draw.text(pos,text,font=font,anchor=anchor,stroke_width=stroke,fill=255,stroke_fill=255)
        raw=image.tobytes(); actual=ink_box(raw,*image.size)
        if not actual or actual!=list(image.getbbox()) or not (0<actual[0]<actual[2]<1024 and 0<actual[1]<actual[3]<160):
            raise ValueError('invalid independent ink evidence or canvas clipping')
        contains=declared[0]<=actual[0] and declared[1]<=actual[1] and actual[2]<=declared[2] and actual[3]<=declared[3]
        receipt=review(raw,*image.size,declared)
        if receipt["actual"]!=actual or receipt["accepted"]!=contains:
            raise ValueError("independent receipt disagreement")
        native_total=sum(image.histogram()[1:])
        cropped=image.crop(declared)
        native_retained=sum(cropped.histogram()[1:])
        if (receipt["ink_pixels"],receipt["retained_ink_pixels"],receipt["outside_ink_pixels"]) != (native_total,native_retained,native_total-native_retained):
            raise ValueError("native crop ink count disagreement")
        records.append(dict(size=size,text=text,mode=mode,anchor=anchor,stroke=stroke,declared=declared,actual=actual,contains=contains,pixels_sha256=hashlib.sha256(raw).hexdigest()))
    return dict(pillow=__version__,freetype=features.version('freetype2'),records=records)

if __name__=='__main__': print(json.dumps(run(),sort_keys=True,separators=(",",":")))
