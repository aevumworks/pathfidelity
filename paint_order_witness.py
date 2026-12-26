"""Canonicalize explicit SVG paint-order declarations (not a CSS cascade)."""
import argparse
import json

NORMAL=('fill','stroke','markers')


def normalize(value):
    if value is None or value=='normal':return NORMAL
    # SVG/CSS whitespace syntax, no comments, cascade keywords or var().
    if not isinstance(value,str) or not value.strip() or any(c not in 'abcdefghijklmnopqrstuvwxyz \t\r\n\f' for c in value):
        raise ValueError('unsupported explicit paint-order value')
    parts=tuple(value.split())
    if parts==('normal',):return NORMAL
    if not 1<=len(parts)<=3 or len(set(parts))!=len(parts) or any(p not in NORMAL for p in parts):
        raise ValueError('expected distinct fill/stroke/markers keywords or normal')
    return parts+tuple(p for p in NORMAL if p not in parts)


def compare(before,after):
    a,b=normalize(before),normalize(after)
    return {'scope':'explicit_paint_order_only','before_order':a,'after_order':b,'same_order':a==b}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('before');p.add_argument('after')
    a=p.parse_args()
    try:result=compare(a.before,a.after)
    except ValueError as e:p.error(str(e))
    print(json.dumps(result));return int(not result['same_order'])


if __name__=='__main__':raise SystemExit(main())
