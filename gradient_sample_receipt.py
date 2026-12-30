"""Compare one independently located opaque two-stop gradient sample."""
import argparse,hashlib,json,math,re
from pathlib import Path
from fractions import Fraction

def rgb(s):
    if not isinstance(s,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',s):raise ValueError('explicit six-digit sRGB stop required')
    return [int(s[i:i+2],16) for i in (1,3,5)]

def decode(c):
    return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4

def encode(c):
    return 12.92*c if c<=0.0031308 else 1.055*c**(1/2.4)-0.055

def expected(plan):
    if not isinstance(plan,dict) or set(plan)!={'start','end','t','color_interpolation','tolerance'}:raise ValueError('explicit gradient sample plan required')
    a,b=map(rgb,(plan['start'],plan['end']))
    if not isinstance(plan['t'],str) or not re.fullmatch(r'(?:0|1|[1-9][0-9]{0,5}/[1-9][0-9]{0,5})',plan['t']):raise ValueError('bounded rational sample position required')
    t=Fraction(plan['t'])
    if not 0<=t<=1 or plan['color_interpolation'] not in ('sRGB','linearRGB') or type(plan['tolerance']) is not int or not 0<=plan['tolerance']<=3:raise ValueError('unsupported sample plan')
    t=float(t);out=[]
    for x,y in zip(a,b):
        u,v=x/255,y/255
        c=(1-t)*u+t*v if plan['color_interpolation']=='sRGB' else encode((1-t)*decode(u)+t*decode(v))
        out.append(min(255,max(0,math.floor(c*255+0.5))))
    return out

def compare(plan,observation):
    want=expected(plan)
    if not isinstance(observation,list) or len(observation)!=4 or any(type(x) is not int or not 0<=x<=255 for x in observation) or observation[3]!=255:raise ValueError('opaque RGBA observation required')
    diffs=[abs(a-b) for a,b in zip(want,observation[:3])]
    return {'matched':max(diffs)<=plan['tolerance'],'expected_rgb':want,'observed_rgb':observation[:3],'max_channel_delta':max(diffs),'scope':'ideal_opaque_two_stop_sample_at_explicit_rational_position'}

def read(path,pin=None):
    with Path(path).open('rb') as f:raw=f.read(65537)
    if len(raw)>65536 or (pin is not None and hashlib.sha256(raw).hexdigest()!=pin):raise ValueError('evidence digest or budget mismatch')
    def unique(pairs):
        r={}
        for k,v in pairs:
            if k in r:raise ValueError('duplicate JSON key')
            r[k]=v
        return r
    return json.loads(raw,object_pairs_hook=unique)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan');p.add_argument('observed');p.add_argument('--require-plan-sha256',required=True);a=p.parse_args()
    try:r=compare(read(a.plan,a.require_plan_sha256),read(a.observed))
    except (OSError,ValueError,TypeError,RecursionError):p.exit(2,'gradient sample evidence unavailable\n')
    print(json.dumps(r,sort_keys=True));return int(not r['matched'])
if __name__=='__main__':raise SystemExit(main())
