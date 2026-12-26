"""Resolve an explicitly supplied SVG reference box and static percentage rotation origin."""
import argparse
from decimal import Decimal, InvalidOperation, localcontext
import json


def number(raw):
    text=str(raw)
    if len(text)>40:
        raise ValueError("numeric input too long")
    try:
        value=Decimal(text)
    except InvalidOperation:
        raise ValueError("expected decimal number") from None
    if (not value.is_finite() or len(value.as_tuple().digits)>24
            or abs(value.as_tuple().exponent)>24 or value.copy_abs()>Decimal("1000000000")):
        raise ValueError("decimal outside supported bounds")
    return value


def fmt(value):
    if not value:
        return "0"
    text=format(value,"f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def resolve(box,percent,angle):
    x,y,w,h=map(number,box)
    px,py=map(number,percent)
    degrees=number(angle)
    if w<=0 or h<=0 or max(abs(px),abs(py))>10000 or abs(degrees)>36000:
        raise ValueError("positive sized box and bounded percentages/rotation required")
    with localcontext() as c:
        c.prec=80
        ox=x+w*px/100
        oy=y+h*py/100
    return {"origin":[fmt(ox),fmt(oy)],"transform":f"rotate({fmt(degrees)} {fmt(ox)} {fmt(oy)})"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--box",nargs=4,required=True,metavar=("X","Y","W","H"))
    p.add_argument("--origin-percent",nargs=2,required=True,metavar=("X","Y"))
    p.add_argument("--angle",required=True)
    a=p.parse_args()
    try:result=resolve(a.box,a.origin_percent,a.angle)
    except ValueError as e:p.exit(2,str(e)+"\n")
    print(json.dumps(result,sort_keys=True))


if __name__=="__main__":main()
