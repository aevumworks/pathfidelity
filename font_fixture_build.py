"""Build original valid synthetic static CFF/CFF2 OpenType fonts."""
import json,hashlib
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
import fontTools
ROOT=Path("fonts"); ROOT.mkdir(exist_ok=True)
def contours(p,n,offset):
    if n==0:return
    p.moveTo((20+offset,30))
    p.lineTo((100+offset,30+n))
    if n%2:p.curveTo((150+offset,30),(150+offset,120),(100+offset,130+n))
    else:p.lineTo((100+offset,130+n))
    p.lineTo((20+offset,30))
    p.closePath()
def build(format,count,upem,offset):
    fb=FontBuilder(upem,isTTF=False)
    names=[".notdef"]+[f"g{i}" for i in range(1,count+1)]
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap({64+i:f"g{i}" for i in range(1,count+1)})
    fb.setupHorizontalMetrics({name:(600,0) for name in names})
    fb.setupHorizontalHeader(ascent=int(upem*.8),descent=-int(upem*.2))
    fb.setupNameTable({"familyName":"Fixture","styleName":"Regular","uniqueFontIdentifier":"Fixture Regular","fullName":"Fixture Regular","psName":"Fixture-Regular","version":"Version 1.0"})
    fb.setupOS2();fb.setupPost()
    cs={}
    for n,name in enumerate(names):
        p=T2CharStringPen(None if format=="CFF2" else 600,None,CFF2=format=="CFF2")
        contours(p,n,offset)
        cs[name]=p.getCharString()
    if format=="CFF2":fb.setupCFF2(cs)
    else:fb.setupCFF("Fixture-Regular",{"FullName":"Fixture Regular","FamilyName":"Fixture","Weight":"Regular"},cs,{})
    fb.setupMaxp()
    fb.font.recalcTimestamp=False
    fb.font["head"].created=fb.font["head"].modified=2082844800
    path=ROOT/f"{format}-{count}-{upem}-{offset}.otf";fb.save(path)
    raw=path.read_bytes()
    with TTFont(path) as f:
        top=f[format if format=="CFF2" else "CFF "].cff.topDictIndex[0]
        assert getattr(top,"VarStore",None) is None
        gs=f.getGlyphSet();glyphs=[]
        for i,name in enumerate(f.getGlyphOrder()):
            if i==0:continue
            pen=RecordingPen();gs[name].draw(pen)
            glyphs.append({"id":i,"outline":[[op,[list(v) for v in vs]] for op,vs in pen.value]})
    return {"path":path.name,"sha256":hashlib.sha256(raw).hexdigest(),"format":format,"upem":upem,"glyphs":glyphs}
def main():
    rows=[]
    for f in ("CFF","CFF2"):
      for n in (1,3,5):
       for upem in (1000,2048):
        for offset in (-50,0,40):
         rows.append(build(f,n,upem,offset))
    print(json.dumps({"fonttools":fontTools.__version__,"fonts":rows},sort_keys=True,indent=2))
if __name__=="__main__":main()
