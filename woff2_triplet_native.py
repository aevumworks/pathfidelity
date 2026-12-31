"""Native simple glyph triplet decoding on entirely invented byte streams."""
import argparse,hashlib,json,statistics,time
from array import array
import fontTools
from fontTools.ttLib.woff2 import WOFF2GlyfTable
from fontTools.ttLib.tables._g_l_y_f import Glyph
from woff2_triplet_batch import decode_batch,triplet_bytes

def fixture(n,points):
    # Cover the four triplet lengths, plus on/off-curve and sign bits.
    flags=bytes((0,11,21,85,120,127,148,255)[i%8] for i in range(n*points))
    coords=bytes((i*13+7)%256 for i in range(triplet_bytes(flags)))
    return flags,coords

def run(n,points,method):
    flags,coords=fixture(n,points)
    table=WOFF2GlyfTable('glyf');table.flagStream=flags;table.glyphStream=coords
    glyphs=[]
    for _ in range(n):
        glyph=Glyph();glyph.endPtsOfContours=[points-1];glyphs.append(glyph)
    start=time.perf_counter()
    if method=='native':
        copied_flags=copied_triplets=0
        for glyph in glyphs:
            copied_flags+=points
            copied_triplets+=len(table.glyphStream) # array('B', glyphStream) source length
            table._decodeTriplets(glyph)
    else:
        r=decode_batch(table,glyphs)
        copied_flags=r['flag_bytes'];copied_triplets=r['triplet_array_bytes']
    elapsed=time.perf_counter()-start
    if table.flagStream or table.glyphStream:raise ValueError('unexpected leftover stream')
    h=hashlib.sha256()
    for glyph in glyphs:
        h.update(json.dumps([list(glyph.coordinates),list(glyph.flags)],separators=(',',':')).encode())
    return dict(glyphs=n,points_per_glyph=points,flag_array_bytes=copied_flags,triplet_array_bytes=copied_triplets,meaning_sha256=h.hexdigest()),elapsed

def study(timing=False):
    rows=[]
    for n,points in [(100,8),(500,32),(2000,32),(5000,32)]:
        baseline,bt=run(n,points,'native');bounded,ct=run(n,points,'window')
        if baseline['meaning_sha256']!=bounded['meaning_sha256']:raise ValueError('native glyph data mismatch')
        row=dict(baseline=baseline,window=bounded)
        if timing:
            bts=[bt];cts=[ct]
            for _ in range(3):
                _,t=run(n,points,'window');cts.append(t)
                _,t=run(n,points,'native');bts.append(t)
            row.update(native_median_seconds=round(statistics.median(bts),6),window_median_seconds=round(statistics.median(cts),6))
        rows.append(row)
    return dict(fonttools=fontTools.__version__,rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--timing',action='store_true');a=p.parse_args()
    print(json.dumps(study(a.timing),sort_keys=True,indent=2))
