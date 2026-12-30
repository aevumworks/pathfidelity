"""Check selected shaped text-run advances against an independently approved plan."""
import argparse,hashlib,json
from pathlib import Path


def plan_rows(plan):
    if type(plan) is not dict or set(plan) not in ({'size_px','runs'},{'size_px','runs','direction'}) or plan.get('direction','ltr') not in ('ltr','ttb') or type(plan['size_px']) is not int or not 1<=plan['size_px']<=512 or type(plan['runs']) is not list or not 1<=len(plan['runs'])<=256:raise ValueError('bounded run plan')
    rows={}
    for r in plan['runs']:
        if type(r) is not dict or set(r)!={'id','text','advance_64'} or type(r['id']) is not str or not 1<=len(r['id'])<=64 or r['id'] in rows or type(r['text']) is not str or not 1<=len(r['text'])<=256 or not all(32<=ord(c)<=126 for c in r['text']) or type(r['advance_64']) is not int or not 0<=r['advance_64']<=2**31-1:raise ValueError('explicit bounded ASCII run')
        rows[r['id']]=r
    return rows


def review(plan,observed):
    p=plan_rows(plan)
    if type(observed) is not dict or set(observed) not in ({'size_px','runs'},{'size_px','runs','direction'}) or observed.get('direction','ltr') not in ('ltr','ttb') or type(observed['size_px']) is not int or type(observed['runs']) is not list or len(observed['runs'])>256:raise ValueError('captured roster')
    o={}
    for r in observed['runs']:
        if type(r) is not dict or set(r)!={'id','advance_64'} or type(r['id']) is not str or not 1<=len(r['id'])<=64 or r['id'] in o or type(r['advance_64']) is not int or not 0<=r['advance_64']<=2**31-1:raise ValueError('invalid observed advance')
        o[r['id']]=r['advance_64']
    changed=[k for k in p if k in o and p[k]['advance_64']!=o[k]];missing=sorted(p.keys()-o.keys());extra=sorted(o.keys()-p.keys());size=plan['size_px']==observed['size_px']
    direction=plan.get('direction','ltr')==observed.get('direction','ltr')
    result={'matches':size and direction and not (changed or missing or extra),'size_matches':size,'changed_runs':changed,'missing_runs':missing,'extra_runs':extra,'scope':'selected_ascii_'+plan.get('direction','ltr')+'_shaped_advance_64px'}
    if 'direction' in plan or 'direction' in observed:result['direction_matches']=direction
    return result


def read(path,pin=None):
    with Path(path).open('rb') as f:b=f.read(256*1024+1)
    if len(b)>256*1024 or (pin is not None and hashlib.sha256(b).hexdigest()!=pin):raise ValueError('plan digest or budget')
    def uniq(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError('duplicate JSON field')
            d[k]=v
        return d
    return json.loads(b,object_pairs_hook=uniq)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan');p.add_argument('observed');p.add_argument('--require-plan-sha256',required=True);a=p.parse_args()
    try:r=review(read(a.plan,a.require_plan_sha256),read(a.observed))
    except (ValueError,TypeError,OSError,RecursionError):p.exit(2,'font advance evidence unavailable\n')
    print(json.dumps(r,sort_keys=True));return int(not r['matches'])
if __name__=='__main__':raise SystemExit(main())
