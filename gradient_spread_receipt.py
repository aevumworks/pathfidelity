"""Review opaque two-stop gradient samples outside the authored gradient interval."""
import argparse,json,re
from fractions import Fraction
from gradient_sample_receipt import compare as sample_compare,read


def position(raw,mode):
    if not isinstance(raw,str) or not re.fullmatch(r'-?(?:0|[1-9][0-9]{0,5})(?:/[1-9][0-9]{0,5})?',raw):raise ValueError('bounded rational position')
    t=Fraction(raw)
    if not -100<=t<=100 or mode not in ('pad','repeat','reflect'):raise ValueError('explicit bounded spread policy')
    if mode=='pad':return min(Fraction(1),max(Fraction(0),t))
    if mode=='repeat':return t%1
    phase=t%2
    return phase if phase<=1 else 2-phase


def compare(plan,observation):
    if type(plan) is not dict or set(plan)!={'start','end','t','color_interpolation','tolerance','spread_method'}:raise ValueError('explicit spread plan')
    t=position(plan['t'],plan['spread_method']);inner={k:v for k,v in plan.items() if k!='spread_method'};inner['t']=str(t)
    r=sample_compare(inner,observation);r.update(scope='ideal_opaque_two_stop_spread_sample',folded_t=str(t),spread_method=plan['spread_method']);return r


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan');p.add_argument('observed');p.add_argument('--require-plan-sha256',required=True);a=p.parse_args()
    try:r=compare(read(a.plan,a.require_plan_sha256),read(a.observed))
    except (ValueError,TypeError,OSError,RecursionError):p.exit(2,'gradient spread evidence unavailable\n')
    print(json.dumps(r,sort_keys=True));return int(not r['matched'])
if __name__=='__main__':raise SystemExit(main())
