"""Flatten an exact subset of explicit SVG affine transforms on a linear path."""
import argparse
from fractions import Fraction as F
import json
import re

from pathsyntax import parse, serialize
from topology import signature

IDENTITY = (F(1), F(0), F(0), F(1), F(0), F(0))
NUMBER = r"[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)"
SEPARATOR = r"(?:[ \t\r\n]+|[ \t\r\n]*,[ \t\r\n]*)"
FUNCTION = re.compile(r"([A-Za-z]+)[ \t\r\n]*\(([^()]*)\)")


def product(left, right):
    a,b,c,d,e,f = left
    g,h,i,j,k,l = right
    return (a*g+c*h, b*g+d*h, a*i+c*j, b*i+d*j,
            a*k+c*l+e, b*k+d*l+f)


def matrix(name, values):
    v = values
    if name == "matrix" and len(v) == 6:
        return tuple(v)
    if name == "translate" and len(v) in (1, 2):
        return (*IDENTITY[:4], v[0], v[1] if len(v) == 2 else F(0))
    if name == "scale" and len(v) in (1, 2):
        return (v[0], F(0), F(0), v[1] if len(v) == 2 else v[0], F(0), F(0))
    if name == "rotate" and len(v) in (1, 3) and v[0] % 90 == 0:
        a,b,c,d = ((1,0,0,1),(0,1,-1,0),(-1,0,0,-1),(0,-1,1,0))[int(v[0] // 90) % 4]
        x,y = v[1:] if len(v) == 3 else (F(0), F(0))
        return tuple(map(F, (a,b,c,d,x-a*x-c*y,y-b*x-d*y)))
    raise ValueError("unsupported transform or arity")


def parse_list(text):
    if len(text) > 2048:
        raise ValueError("transform list exceeds byte budget")
    result = []
    last = 0
    for match in FUNCTION.finditer(text):
        gap = text[last:match.start()]
        if (not result and gap.strip()) or (result and not re.fullmatch(SEPARATOR, gap)):
            raise ValueError("invalid transform separator")
        value_text = match.group(2).strip()
        if not re.fullmatch(NUMBER + "(?:" + SEPARATOR + NUMBER + ")*", value_text):
            raise ValueError("expected separated plain decimal parameters")
        tokens = re.findall(NUMBER, value_text)
        if any(len(token)>32 for token in tokens):
            raise ValueError("transform scalar exceeds length budget")
        result.append(matrix(match.group(1), list(map(F,tokens))))
        last = match.end()
    if not result or text[last:].strip():
        raise ValueError("invalid or empty transform list")
    return result


def flatten(d, transform_lists):
    if len(d)>8192 or any(len(x)>64 for x in re.findall(r"[0-9.]+",d)):
        raise ValueError("path exceeds scalar/byte budget")
    rings = parse(d)
    if sum(map(len,rings))>256:
        raise ValueError("path exceeds vertex budget")
    signature(rings)
    combined = IDENTITY
    count = 0
    for text in transform_lists:
        for value in parse_list(text):
            count += 1
            if count>16:
                raise ValueError("too many explicit transforms")
            combined = product(combined, value)
    a,b,c,m_d,e,f = combined
    if a*m_d-b*c == 0:
        raise ValueError("singular transform")
    output = tuple(tuple((a*u+c*v+e,b*u+m_d*v+f) for u,v in ring) for ring in rings)
    signature(output)
    return {"matrix": [str(v) for v in combined], "path": serialize(output)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--transform", action="append", default=[],
                        help="explicit SVG transform list, outermost ancestor first")
    args = parser.parse_args()
    try:
        result = flatten(args.path, args.transform)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
