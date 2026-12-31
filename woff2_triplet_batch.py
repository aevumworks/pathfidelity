"""Bounded stream-window adapter for native FontTools simple-glyph triplets.

Experimental private-method adapter for local trusted transformed streams,
not a complete WOFF2 decoder and not a parser for unknown compressed fonts.
"""
def triplet_bytes(flags):
    return sum(1 if (x&127)<84 else 2 if (x&127)<120 else 3 if (x&127)<124 else 4 for x in flags)

def decode_batch(table,glyphs):
    from fontTools import __version__
    from fontTools.ttLib.woff2 import WOFF2GlyfTable
    if __version__ not in ('4.61.1','4.69.1') or type(table) is not WOFF2GlyfTable:
        raise ValueError('explicit native versions required')
    if type(glyphs) is not list or len(glyphs)>20000 or type(table.flagStream) is not bytes or type(table.glyphStream) is not bytes:
        raise ValueError('bounded byte streams and simple glyph list')
    f=memoryview(table.flagStream);g=memoryview(table.glyphStream)
    if len(f)+len(g)>32*1024*1024:raise ValueError('stream byte budget')
    fi=gi=copied=0
    try:
        for glyph in glyphs:
            endpoints=glyph.endPtsOfContours
            if not endpoints or any(type(x) is not int or x<0 for x in endpoints) or any(a>=b for a,b in zip(endpoints,endpoints[1:])):
                raise ValueError('ordinary strictly increasing simple contour endpoints')
            n=endpoints[-1]+1
            if n>65536 or fi+n>len(f):raise ValueError('point/flag budget')
            fs=f[fi:fi+n];window=min(4*n,len(g)-gi)
            if window<n:raise ValueError('coordinate stream unavailable')
            # Any simple triplet needs at most four coordinate bytes. Give the
            # native decoder only that bounded prefix; derive actual consumption
            # from its own returned stream rather than duplicate its flag logic.
            table.flagStream=fs;table.glyphStream=g[gi:gi+window]
            try:table._decodeTriplets(glyph)
            except (AssertionError,IndexError) as exc:raise ValueError('native triplet decode unavailable') from exc
            consumed=window-len(table.glyphStream)
            if len(table.flagStream) or not n<=consumed<=window:raise ValueError('native consumption differs')
            fi+=n;gi+=consumed;copied+=window
    finally:
        # Restore bytes for callers. Successfully completed glyphs are consumed;
        # a failed glyph may be partially mutated by the native method.
        table.flagStream=f[fi:].tobytes();table.glyphStream=g[gi:].tobytes()
    return {'glyphs':len(glyphs),'flag_bytes':fi,'triplet_bytes':gi,'triplet_array_bytes':copied}
