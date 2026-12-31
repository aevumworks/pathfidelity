"""Actual Pillow quantizers with synthetic, ordinary 8-bit RGB inputs."""
import json
from itertools import product
from quantization_receipt import review, reassign_nearest

def replay():
    import PIL
    from PIL import Image
    samples={
        "gray-L":("L",list(range(256))),
        "gray-RGB":("RGB",[(n,n,n) for n in range(256)]),
        "pastels":("RGB",[(250,246,220)]*13+[(255,255,255)]*11+[(230,198,187)]*5+[(35,41,62)]*12+[(45,110,150)]*3),
        "triad":("RGB",[(12,15,20)]*17+[(252,249,244)]*11+[(250,245,148)]*3),
        "sparse":("RGB",[(n,255-n,(7*n)%256) for n in (0,17,49,73,105,160,208,255)]*5),
        "lattice":("RGB",list(product((0,51,102,153,204,255),repeat=3))),
    }
    methods={"default":None,"median":Image.Quantize.MEDIANCUT,"octree":Image.Quantize.FASTOCTREE}
    rows=[]
    for name,(mode,values) in samples.items():
        im=Image.new(mode,(len(values),1));im.putdata(values)
        source=list(im.convert("RGB").get_flattened_data())
        for colors, (route,method) in product((2,4,8,16,32,64,256),methods.items()):
            kw={"colors":colors,"dither":Image.Dither.NONE}
            if method is not None: kw["method"]=method
            out=im.quantize(**kw).convert("RGB")
            observed=list(out.get_flattened_data())
            receipt=review(source,observed,colors)
            control=reassign_nearest(source,observed,colors)
            verified=review(source,control,colors)
            if verified["rgb_sse"]!=receipt["nearest_used_palette_sse"] or verified["nonnearest_pixels"]!=0:
                raise AssertionError("nearest palette control mismatch")
            rows.append({"sample":name,"route":route,"requested":colors,**receipt,"control_sse":verified["rgb_sse"]})
    summary={}
    for method in methods:
        subset=[r for r in rows if r["route"]==method]
        summary[method]={"cases":len(subset),"case_with_non_nearest":sum(r["nonnearest_pixels"]>0 for r in subset),
                         "nonnearest_pixels":sum(r["nonnearest_pixels"] for r in subset),
                         "sufficient_capacity_cases":sum(r["capacity_sufficient"] for r in subset),
                         "sufficient_capacity_loss":sum(r["capacity_sufficient"] and not r["exact_pixels"] for r in subset),
                         "rgb_sse":sum(r["rgb_sse"] for r in subset),
                         "nearest_used_palette_sse":sum(r["nearest_used_palette_sse"] for r in subset)}
    return {"pillow":PIL.__version__,"summary":summary,"rows":rows}
if __name__=="__main__":print(json.dumps(replay(),sort_keys=True))
