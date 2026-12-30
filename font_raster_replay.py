"""Original synthetic cmap changes, unchanged individual glyph metrics/outlines."""
import json,tempfile,hashlib,subprocess,sys
from pathlib import Path
from font_raster_receipt import capture,review

def replay():
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.ttLib import TTFont
    with tempfile.TemporaryDirectory() as t:
        root=Path(t);f=root/"original.ttf";fb=FontBuilder(1000,isTTF=True)
        names=[".notdef","A","B"];fb.setupGlyphOrder(names);fb.setupCharacterMap({65:"A",66:"B"})
        glyphs={}
        for n in names:
            pen=TTGlyphPen(None)
            pts={"A":[(0,0),(300,0),(300,700),(0,700)],
                 "B":[(0,0),(400,0),(200,700)]}.get(n)
            if pts:
                pen.moveTo(pts[0])
                for q in pts[1:]:pen.lineTo(q)
                pen.closePath()
            glyphs[n]=pen.glyph()
        fb.setupGlyf(glyphs);fb.setupHorizontalMetrics({n:(500,0) for n in names})
        fb.setupHorizontalHeader(ascent=800,descent=-200)
        fb.setupNameTable(dict(familyName="Fixture",styleName="Regular",uniqueFontIdentifier="Fixture",fullName="Fixture",psName="Fixture"))
        fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200)
        fb.setupPost();fb.save(f)
        def outlines(path):
            with TTFont(path) as font:
                result={}
                for name in names:
                    pen=RecordingPen();font.getGlyphSet()[name].draw(pen)
                    result[name]=(font["hmtx"][name],pen.value)
                return result
        baseline=outlines(f);cases=[]
        for case in ("original","swapped","missing_B"):
            p=f
            if case!="original":
                p=root/(case+".ttf")
                with TTFont(f) as font:
                    for table in font["cmap"].tables:
                        if table.isUnicode():
                            table.cmap={65:"B",66:"A"} if case=="swapped" else {65:"A"}
                    font.save(p)
            if outlines(p)!=baseline:raise RuntimeError("outline or metrics changed")
            for size in (40,100,200):
                want=capture(f,size,["A","B","AB"])
                got=capture(p,size,["A","B","AB"])
                r=review(want,got)
                if not r["advances_match"] or r["matches"]!=(case=="original"):
                    raise RuntimeError("unexpected native outcome")
                if size==100:
                    plan=root/"approved.json";raw=json.dumps(want,sort_keys=True).encode();plan.write_bytes(raw)
                    before=p.read_bytes()
                    cli=subprocess.run([sys.executable,"-B",str(Path(__file__).with_name("font_raster_receipt.py")),
                                        str(plan),str(p),"--require-plan-sha256",hashlib.sha256(raw).hexdigest()],
                                       capture_output=True,timeout=10)
                    if cli.returncode!=int(not r["matches"]) or json.loads(cli.stdout)!=r or before!=p.read_bytes():
                        raise RuntimeError("native CLI receipt mismatch")
                cases.append(dict(case=case,size=size,**r))
        return dict(cases=cases,matched=sum(r["matches"] for r in cases))

if __name__=="__main__":print(json.dumps(replay(),sort_keys=True,indent=2))
