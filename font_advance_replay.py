"""Original synthetic OpenType font, actual FontTools layout subset and Pillow RAQM shaping."""
import argparse,io,json,tempfile
from pathlib import Path
from font_advance_receipt import plan_rows,read,review


def capture(path,plan):
    from PIL import ImageFont,features
    rows=plan_rows(plan)
    if not features.check('raqm'):raise ValueError('required RAQM unavailable')
    with Path(path).open('rb') as f:b=f.read(16*1024*1024+1)
    if not 0<len(b)<=16*1024*1024:raise ValueError('font budget')
    font=ImageFont.truetype(io.BytesIO(b),plan['size_px'],layout_engine=ImageFont.Layout.RAQM)
    return {**({'direction':plan['direction']} if 'direction' in plan else {}),'size_px':plan['size_px'],'runs':[{'id':k,'advance_64':round(font.getlength(r['text'],direction=plan.get('direction','ltr'),language='en')*64)} for k,r in rows.items()]}


def replay():
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    from fontTools import subset,version
    from fontTools.ttLib import TTFont
    from PIL import __version__ as pillow,features
    rows=[];order=['.notdef','A','V','f','i','fi']
    with tempfile.TemporaryDirectory() as t:
        root=Path(t);f=root/'original.ttf';fb=FontBuilder(1000,isTTF=True);fb.setupGlyphOrder(order);fb.setupCharacterMap({65:'A',86:'V',102:'f',105:'i'});glyphs={}
        for n in order:
            pen=TTGlyphPen(None)
            if n!='.notdef':pen.moveTo((0,0));pen.lineTo((250,0));pen.lineTo((250,700));pen.lineTo((0,700));pen.closePath()
            glyphs[n]=pen.glyph()
        fb.setupGlyf(glyphs);fb.setupHorizontalMetrics({n:(800 if n=='fi' else 500,0) for n in order});fb.setupHorizontalHeader(ascent=800,descent=-200);fb.setupNameTable({'familyName':'Fixture','styleName':'Regular','uniqueFontIdentifier':'Fixture','fullName':'Fixture','psName':'Fixture'});fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200);fb.setupPost();addOpenTypeFeaturesFromString(fb.font,'feature kern { pos A V -150; } kern; feature liga { sub f i by fi; } liga;');fb.save(f)
        def outlines(font):
            g=font.getGlyphSet();d={}
            for name in order:
                p=RecordingPen();g[name].draw(p);d[name]=(font['hmtx'][name],p.value)
            return d
        base=outlines(TTFont(f));original=f.read_bytes()
        for name,keep in [('all',['*']),('kern_only',['kern']),('none',[])]:
            o=subset.Options();o.layout_features=keep;o.glyph_names=True;s=subset.Subsetter(options=o);s.populate(glyphs=order);font=TTFont(f);s.subset(font);p=root/(name+'.ttf');font.save(p);assert outlines(TTFont(p))==base
            for size in (40,100,200):
                p0={'size_px':size,'runs':[{'id':text,'text':text,'advance_64':u*size*64//1000} for text,u in [('A',500),('V',500),('f',500),('i',500),('AV',850),('fi',800),('AVfi',1650)]]}
                want=capture(f,p0);assert review(p0,want)['matches'];before=p.read_bytes();obs=capture(p,p0);assert before==p.read_bytes();r=review(p0,obs);rows.append({'case':name,'size_px':size,'outline_and_metrics_equal':True,'observed':obs,'receipt':r})
        assert f.read_bytes()==original
    return {'fonttools':version,'pillow':pillow,'harfbuzz':features.version('harfbuzz'),'cases':rows,'matched':sum(r['receipt']['matches'] for r in rows)}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--capture');p.add_argument('--plan');p.add_argument('--require-plan-sha256');a=p.parse_args()
    if a.capture:
        if not a.plan or not a.require_plan_sha256:p.error('capture requires approved pinned plan')
        result=capture(a.capture,read(a.plan,a.require_plan_sha256))
    else:result=replay()
    print(json.dumps(result,sort_keys=True,indent=2))
