"""Compare declared fill-rule and exact directed boundaries for a single simple SVG path."""
import argparse
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from area_witness import fill_areas
from boundary_equivalence import compare as compare_boundaries
from pathsyntax import parse

SVG='{http://www.w3.org/2000/svg}'


def read(path):
    with Path(path).open('rb') as f:
        raw=f.read(1_048_577)
    if len(raw)>1_048_576:
        raise ValueError('SVG exceeds byte budget')
    text=raw.decode('utf-8')
    if re.search(r'<!\s*(?:DOCTYPE|ENTITY)|<\?(?!xml\s)',text,re.I):
        raise ValueError('document declarations or processing instructions unsupported')
    node=ET.fromstring(text)
    if node.tag!=SVG+'svg':
        raise ValueError('expected namespaced SVG root')
    allowed={'svg':{'width','height','viewBox','preserveAspectRatio','fill-rule'},
             'g':{'fill-rule'},'path':{'d','fill-rule'}}
    effective='nonzero'
    depth=0
    while True:
        depth+=1
        if depth>32 or not node.tag.startswith(SVG):
            raise ValueError('unsupported SVG structure')
        tag=node.tag[len(SVG):]
        if tag not in allowed or set(node.attrib)-allowed[tag]:
            raise ValueError('unsupported SVG element or attribute')
        if node.text and node.text.strip():
            raise ValueError('unexpected text')
        rule=node.get('fill-rule',effective)
        if rule not in ('nonzero','evenodd'):
            raise ValueError('unsupported fill-rule keyword')
        effective=rule
        if tag=='path':
            if len(node):
                raise ValueError('expected leaf path')
            d=node.get('d','')
            if len(d)>8192 or any(len(x)>64 for x in re.findall(r'[0-9.]+',d)):
                raise ValueError('path exceeds scalar/byte budget')
            rings=parse(d)
            if sum(map(len,rings))>256:
                raise ValueError('path exceeds vertex budget')
            return effective,rings
        if len(node)!=1 or node[0].tag not in (SVG+'g',SVG+'path'):
            raise ValueError('expected single path under root/groups')
        if node[0].tail and node[0].tail.strip():
            raise ValueError('unexpected text')
        node=node[0]


def compare(before,after):
    rule_a,rings_a=before;rule_b,rings_b=after
    same=compare_boundaries(rings_a,rings_b)['same_exact_directed_boundary']
    a=fill_areas(rings_a)[rule_a];b=fill_areas(rings_b)[rule_b]
    return {'same_directed_boundary':same,'same_effective_fill_rule':rule_a==rule_b,
            'before_fill_rule':rule_a,'after_fill_rule':rule_b,
            'before_local_fill_area':str(a),'after_local_fill_area':str(b),'local_area_delta':str(b-a),
            'matched_rule_and_boundary':same and rule_a==rule_b}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('before',type=Path);p.add_argument('after',type=Path)
    a=p.parse_args()
    try:
        r=compare(read(a.before),read(a.after));print(json.dumps(r))
    except (OSError,UnicodeError,ValueError,ET.ParseError) as exc:
        p.error(str(exc))
    return int(not r['matched_rule_and_boundary'])


if __name__=='__main__':
    raise SystemExit(main())
