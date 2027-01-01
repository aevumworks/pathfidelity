"""Inspect actual Matplotlib path glyphs and SVG references for invented labels."""
import io
import json
import logging
import xml.etree.ElementTree as ET
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser
from mathtext_svg_glyphs import assess_svg

SVG="{http://www.w3.org/2000/svg}"
XLINK="{http://www.w3.org/1999/xlink}"

def main():
    rows=[]
    labels=["English","数据","温度","中文 A","日本語","样本 7"]
    formulas=[("$x^2$","x2"),(r"$\alpha+2$","α+2"),("$y_1$","y1")]
    modes=[["DejaVu Sans Mono"],["DejaVu Sans Mono","Noto Sans CJK JP"],["Noto Sans CJK JP","DejaVu Sans Mono"]]
    parser=MathTextParser("path")
    class Capture(logging.Handler):
        def __init__(self):super().__init__();self.messages=[]
        def emit(self,record):self.messages.append(record.getMessage())
    log=logging.getLogger("matplotlib.mathtext");capture=Capture();log.addHandler(capture)
    try:
        for label in labels:
            for source,expected_math in formulas:
                text=label+" "+source;expected=[ord(ch) for ch in label+" "+expected_math]
                for families in modes:
                    fp=FontProperties(family=families,size=14)
                    capture.messages.clear()
                    with mpl.rc_context({"svg.fonttype":"path","mathtext.fontset":"dejavusans"}):
                        parsed=parser.parse(text,dpi=72,prop=fp)
                        glyphs=[{"family":font.family_name,"codepoint":num,"glyph_exists":bool(font.get_char_index(num))} for font,size,num,x,y in parsed.glyphs]
                        fig=plt.figure(figsize=(3,1));fig.text(.1,.5,text,fontproperties=fp,gid="approved-label");buf=io.BytesIO()
                        try:fig.savefig(buf,format="svg")
                        finally:plt.close(fig)
                    receipt=assess_svg(buf.getvalue(),"approved-label",expected)
                    root=ET.fromstring(buf.getvalue())
                    ids={n.get("id") for n in root.iter(SVG+"path")}
                    refs=[n.get(XLINK+"href") for n in root.iter(SVG+"use")]
                    codes=[int(r.rsplit("-",1)[1],16) for r in refs]
                    rows.append({"label":label,"formula":source,"families":families,"expected":expected,"glyphs":glyphs,"references":refs,"reference_codes":codes,"references_resolve":all(r[1:] in ids for r in refs),"parser_match":[g["codepoint"] for g in glyphs]==expected,"svg_match":codes==expected,"receipt_match":receipt["matches"]})
    finally:log.removeHandler(capture)
    print(json.dumps({"matplotlib":mpl.__version__,"trials":rows},ensure_ascii=False,sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
