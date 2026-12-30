"""Original synthetic font: horizontal advances preserved, vertical metrics differ."""
import json
from pathlib import Path
import tempfile
from font_advance_replay import capture
from font_advance_receipt import review


def replay():
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.ttLib import TTFont
    from fontTools import version
    from PIL import __version__ as pillow,features
    with tempfile.TemporaryDirectory() as t:
        root=Path(t);f=root/"original.ttf";fb=FontBuilder(1000,isTTF=True)
        order=[".notdef","A","B"];fb.setupGlyphOrder(order);fb.setupCharacterMap({65:"A",66:"B"})
        glyphs={}
        for n in order:
            p=TTGlyphPen(None)
            if n!=".notdef":
                p.moveTo((0,0));p.lineTo((250,0));p.lineTo((250,700));p.lineTo((0,700));p.closePath()
            glyphs[n]=p.glyph()
        fb.setupGlyf(glyphs);fb.setupHorizontalMetrics({n:(500,0) for n in order})
        fb.setupHorizontalHeader(ascent=800,descent=-200)
        fb.setupNameTable(dict(familyName="Fixture",styleName="Regular",uniqueFontIdentifier="Fixture",fullName="Fixture",psName="Fixture"))
        fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200)
        fb.setupPost();fb.setupVerticalMetrics({".notdef":(1000,100),"A":(700,50),"B":(1200,80)})
        fb.setupVerticalHeader(ascent=500,descent=-500);fb.save(f)
        def outlines(path):
            font=TTFont(path);g=font.getGlyphSet();result={}
            for n in order:
                p=RecordingPen();g[n].draw(p);result[n]=(font["hmtx"][n],p.value)
            font.close();return result
        baseline=outlines(f);original=f.read_bytes();rows=[]
        for case in ("original","no_vertical","changed_vertical"):
            path=f
            if case!="original":
                font=TTFont(f);path=root/(case+".ttf")
                if case=="no_vertical":del font["vhea"];del font["vmtx"]
                else:font["vmtx"].metrics["A"]=(1000,50)
                font.save(path);font.close()
            if outlines(path)!=baseline:raise RuntimeError("horizontal controls changed")
            for size in (40,100,200):
                for direction,advances in (("ltr",(500,500,1000)),("ttb",(700,1200,1900))):
                    plan={"size_px":size,"direction":direction,
                          "runs":[{"id":text,"text":text,"advance_64":u*size*64//1000} for text,u in zip(("A","B","AB"),advances)]}
                    ref=capture(f,plan)
                    if not review(plan,ref)["matches"]:raise RuntimeError("reference oracle mismatch")
                    before=path.read_bytes();obs=capture(path,plan);r=review(plan,obs)
                    if r["matches"]!=(direction=="ltr" or case=="original") or path.read_bytes()!=before:
                        raise RuntimeError("native vertical control mismatch")
                    rows.append({"case":case,"size_px":size,"direction":direction,"horizontal_metrics_and_outlines_equal":True,"observed":obs,"receipt":r})
        if f.read_bytes()!=original:raise RuntimeError("reference changed")
        return {"fonttools":version,"pillow":pillow,"harfbuzz":features.version("harfbuzz"),
                "cases":rows,"matched":sum(r["receipt"]["matches"] for r in rows)}


if __name__=="__main__":print(json.dumps(replay(),sort_keys=True,indent=2))
