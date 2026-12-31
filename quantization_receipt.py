"""A narrow RGB output-quality receipt under an explicit squared-RGB metric."""
def _rgb(pixel):
    if len(pixel)!=3 or any(type(v) is not int or not 0<=v<=255 for v in pixel):
        raise ValueError("expected 8-bit RGB triple")
    return tuple(pixel)

def _distance(a,b): return sum((x-y)**2 for x,y in zip(a,b))

def review(source,decoded,colors):
    if type(colors) is not int or not 1<=colors<=256:
        raise ValueError("invalid requested color capacity")
    source=[_rgb(p) for p in source]
    decoded=[_rgb(p) for p in decoded]
    if not source or len(source)!=len(decoded):
        raise ValueError("nonempty equal-size pixel rosters required")
    observed_palette=set(decoded)
    if len(observed_palette)>colors: raise ValueError("output exceeds color budget")
    # Only actually used colors are eligible. This avoids treating unused
    # zero-filled palette entries as intentional output colors.
    cache={}
    total=nearest=nonnearest=0
    for a,b in zip(source,decoded):
        current=_distance(a,b)
        if a not in cache: cache[a]=min(_distance(a,p) for p in observed_palette)
        best=cache[a]
        total+=current
        nearest+=best
        nonnearest+=current>best
    return {"pixels":len(source),"source_colors":len(set(source)),
            "output_colors":len(observed_palette),"rgb_sse":total,
            "nearest_used_palette_sse":nearest,"nonnearest_pixels":nonnearest,
            "capacity_sufficient":len(set(source))<=colors,
            "exact_pixels":source==decoded}

def reassign_nearest(source,decoded,colors):
    """Return a new RGB roster using only the observed palette; tie by RGB tuple."""
    source=list(source)
    decoded=list(decoded)
    review(source,decoded,colors)
    palette=sorted({_rgb(p) for p in decoded})
    cache={}
    result=[]
    for value in source:
        p=_rgb(value)
        if p not in cache:
            cache[p]=min(palette,key=lambda q: (_distance(p,q),q))
        result.append(cache[p])
    return result
