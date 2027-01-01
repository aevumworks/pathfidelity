"""Fit a fixed -Z orthographic preview to the approved active triangle extent."""
import argparse
import json
import math
from active_mesh_bounds import bounds,read


def fit(plan,aspect,padding=.1):
    """Camera's up is +Y, direction -Z; padding is per-side image fraction."""
    if type(aspect) not in (int,float) or not .05<=aspect<=20:
        raise ValueError('aspect must be in [0.05,20]')
    if type(padding) not in (int,float) or not 0<=padding<.49:
        raise ValueError('padding must be in [0,0.49)')
    b=bounds(plan);lo,hi=b['min'],b['max'];w,h,d=[y-x for x,y in zip(lo,hi)]
    cx,cy=[(x+y)/2 for x,y in zip(lo,hi)][:2]
    span=max(h,w/aspect,1e-6)/(1-2*padding);gap=max(d,1.)
    halfw=span*aspect/2;halfh=span/2;z=hi[2]+gap;near=gap*.5;far=gap+d+gap*.5
    frame=dict(position=[cx,cy,z],frustum=[-halfw,halfw,halfh,-halfh,near,far],aspect=aspect,padding=padding)
    # Ensure the mathematical extent still fits after the frame's float
    # parameters round. Reject precision-limited camera translations.
    edge=1-2*padding
    if any(not math.isfinite(v) for v in frame['position']+frame['frustum']) or min(halfw,halfh,near)<=0 or near>=far:
        raise ValueError('nonfinite or degenerate frame')
    if max(abs((lo[0]-cx)/halfw),abs((hi[0]-cx)/halfw),abs((lo[1]-cy)/halfh),abs((hi[1]-cy)/halfh))>edge+1e-12:
        raise ValueError('rounded frame no longer covers extent')
    if not near<=z-hi[2]<=z-lo[2]<=far:raise ValueError('rounded depth cannot cover extent')
    return frame


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan');p.add_argument('--plan-sha256',required=True);p.add_argument('--aspect',type=float,required=True);p.add_argument('--padding',type=float,default=.1);a=p.parse_args()
    try:r=fit(read(a.plan,a.plan_sha256),a.aspect,a.padding)
    except (ValueError,TypeError,OSError):p.exit(2,'preview frame unavailable\n')
    print(json.dumps(r,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
