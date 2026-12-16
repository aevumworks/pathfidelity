"""Exact decimal subset of https://www.w3.org/TR/SVG2/paths.html#PathDataBNF.

Only path data, not XML: uppercase M, L and Z, no exponents. Every ring
must contain at least three supplied vertices and end in Z. The closing
edge is implicit; even an explicitly repeated start point is preserved.
Geometry (including duplicate vertices) is a separate validation step.
"""

import re
from fractions import Fraction
from math import gcd

Point = tuple[Fraction, Fraction]
Ring = tuple[Point, ...]
Path = tuple[Ring, ...]

_SPACE = re.compile(r"[ \t\r\n\f]*")
_NUMBER = re.compile(r"[+-]?(?:[0-9]*\.[0-9]+|[0-9]+)")


def _pairs(d: str, pos: int) -> tuple[Ring, int]:
    """Read one nonempty coordinate-pair sequence after M or L."""
    values = []
    while True:
        pos = _SPACE.match(d, pos).end()
        match = _NUMBER.match(d, pos)
        if not match:
            raise ValueError(f"expected decimal coordinate at offset {pos}")
        values.append(Fraction(match.group()))
        pos = _SPACE.match(d, match.end()).end()
        if pos == len(d) or d[pos] in "LZ":
            break
        # A single comma requires another coordinate. Without a comma,
        # maximal numeric matches also handle signs and a second dot.
        if d[pos] == ",":
            pos += 1
    if len(values) % 2:
        raise ValueError(f"unpaired coordinate before offset {pos}")
    return tuple(zip(values[::2], values[1::2])), pos


def parse(d: str) -> Path:
    """Return rings in input order; never recover only a valid prefix."""
    if not isinstance(d, str):
        raise ValueError("expected a path data string")
    pos = _SPACE.match(d).end()
    rings = []
    while pos < len(d):
        if d[pos] != "M":
            raise ValueError(f"expected M at offset {pos}")
        ring = []
        while True:
            points, pos = _pairs(d, pos + 1)
            ring.extend(points)
            if pos == len(d):
                raise ValueError("unclosed ring: expected Z")
            if d[pos] == "Z":
                break
            # _pairs can only have stopped at an explicit L here.
        if len(ring) < 3:
            raise ValueError("expected at least three vertices per ring")
        rings.append(tuple(ring))
        pos = _SPACE.match(d, pos + 1).end()
    if not rings:
        raise ValueError("expected at least one ring")
    return tuple(rings)


def decimal_token(value: Fraction | int) -> str:
    """Shortest plain decimal in this grammar, without rounding."""
    if type(value) not in (Fraction, int):
        raise ValueError("expected an int or Fraction")
    n, d = value.numerator, value.denominator
    if d == 1:
        return str(n)
    # Find the least k with d dividing 10**k; reject repeating decimals.
    remaining, k = d, 0
    while remaining > 1:
        divisor = gcd(remaining, 10)
        if divisor == 1:
            raise ValueError("coordinate has no finite decimal representation")
        remaining //= divisor
        k += 1
    digits = str(abs(n) * 10**k // d).zfill(k)
    return ("-" if n < 0 else "") + digits[:-k] + "." + digits[-k:]


def serialize(rings: Path) -> str:
    """Use implicit lines after M and omit only unambiguous separators."""
    parts = []
    for ring in rings:
        if not isinstance(ring, (tuple, list)) or len(ring) < 3:
            raise ValueError("expected at least three vertices per ring")
        parts.append("M")
        previous = ""
        for point in ring:
            if not isinstance(point, (tuple, list)) or len(point) != 2:
                raise ValueError("expected coordinate pair")
            for value in point:
                token = decimal_token(value)
                if previous and not (
                    token.startswith("-") or (token.startswith(".") and "." in previous)
                ):
                    parts.append(" ")
                parts.append(token)
                previous = token
        parts.append("Z")
    if not parts:
        raise ValueError("expected at least one ring")
    return "".join(parts)


parse_path = parse
serialize_path = serialize
