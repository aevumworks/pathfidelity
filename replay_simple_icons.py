"""Opt-in replay of one pinned, unbundled Simple Icons topology witness."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from xml.etree import ElementTree

from calibrate import uniform
from pathsyntax import serialize
from topology import edges, orient, verify

SOURCE_SHA256 = "47b46a688d2117b938251c0a36568593562a07c221493f9d04bd1e0e536b1456"
BUDGET = Fraction("0.005")
MATCH = (179, BUDGET**2, Fraction(23, 1600000))
_TOKEN = re.compile(r"[MLZmlz]|[+-]?(?:[0-9]*\.[0-9]+|[0-9]+)")
_NUMBER = re.compile(r"[+-]?(?:[0-9]*\.[0-9]+|[0-9]+)")


def normalize_icon_path(data):
    """Convert the pinned case's line commands to exact absolute rings.

    This adapter is not a general SVG importer. Z resets the cursor to
    the start of the closed contour; relative moves depend on that reset.
    """
    tokens = _TOKEN.findall(data)
    if _TOKEN.sub("", data).strip():
        raise ValueError("unsupported path data in icon")
    rings, ring = [], []
    cursor = (Fraction(0), Fraction(0))
    command = None
    i = 0
    while i < len(tokens):
        if tokens[i].isalpha():
            command = tokens[i]
            i += 1
            if command in "Zz":
                if not ring:
                    raise ValueError("close without an open contour")
                # A repeated start point does not add a new geometric edge.
                if ring[-1] == ring[0]:
                    ring.pop()
                if len(ring) < 3:
                    raise ValueError("short contour")
                rings.append(tuple(ring))
                cursor, ring, command = ring[0], [], None
                continue
            if (command in "Mm" and ring) or (command in "Ll" and not ring):
                raise ValueError("expected a move after close or a line within a contour")
        pair = tokens[i:i + 2]
        if command is None or len(pair) != 2 or not all(map(_NUMBER.fullmatch, pair)):
            raise ValueError("expected one coordinate pair")
        x, y = map(Fraction, pair)
        cursor = (cursor[0] + x, cursor[1] + y) if command.islower() else (x, y)
        ring.append(cursor)
        if command in "Mm":
            command = "l" if command == "m" else "L"
        i += 2
    if ring or not rings:
        raise ValueError("expected closed contours")
    return tuple(rings)


def read_pinned_asset(path):
    data = path.read_bytes()
    digest = sha256(data).hexdigest()
    if digest != SOURCE_SHA256:
        raise ValueError(f"asset SHA256 mismatch: got {digest}; use the pinned raw file")
    svg = ElementTree.fromstring(data)
    paths = svg.findall("{http://www.w3.org/2000/svg}path")
    if len(paths) != 1:
        raise ValueError("expected one compound path in pinned asset")
    return normalize_icon_path(paths[0].attrib["d"])


def metrics(source, candidate):
    squared = [(x-u)**2 + (y-v)**2 for ring, changed in zip(source, candidate)
               for (x, y), (u, v) in zip(ring, changed)]
    return len(serialize(candidate).encode("ascii")), max(squared), sum(squared)/len(squared)


def classify(source, candidate):
    """Separate a strict inter-contour crossing from contact without crossing."""
    try:
        verify(source, candidate, BUDGET)
    except ValueError as exc:
        if str(exc) != "rings touch or cross":
            return "other_rejection"
        for i, ring in enumerate(candidate):
            for other in candidate[:i]:
                for a, b in edges(ring):
                    for c, d in edges(other):
                        if (orient(a, b, c) * orient(a, b, d) < 0
                                and orient(c, d, a) * orient(c, d, b) < 0):
                            return "proper_crossing"
        return "contact_only"
    return "valid"


def keep_positions(source, rounded, positions):
    candidate = [[list(point) for point in ring] for ring in rounded]
    for r, p, axis in positions:
        candidate[r][p][axis] = source[r][p][axis]
    return tuple(tuple(tuple(point) for point in ring) for ring in candidate)


def as_dict(score):
    size, max_sq, mean_sq = score
    return {"path_bytes": size, "max_squared": str(max_sq), "mean_squared": str(mean_sq)}


def replay(source):
    verify(source, source, BUDGET)
    rounded = uniform(source, 2)
    # Choose two scalar coordinates, not two vertices or two whole contours.
    choices = [(r, p, axis) for r, ring in enumerate(source)
               for p, point in enumerate(ring) for axis, n in enumerate(point)
               if n != rounded[r][p][axis]]
    counts = Counter()
    total = 0
    for positions in combinations(choices, 2):
        total += 1
        candidate = keep_positions(source, rounded, positions)
        if metrics(source, candidate) == MATCH:
            counts[classify(source, candidate)] += 1
    return {
        "contour_vertex_counts": list(map(len, source)),
        "normalized_source_path_bytes": len(serialize(source).encode("ascii")),
        "uniform_2": {
            **as_dict(metrics(source, rounded)),
            "classification": classify(source, rounded),
        },
        "changed_scalar_coordinates": len(choices),
        "retained_pairs_examined": total,
        "matched_group": {
            **as_dict(MATCH), "allocations": sum(counts.values()),
            "valid": counts["valid"], "contact_only": counts["contact_only"],
            "proper_crossing": counts["proper_crossing"],
            "other_rejection": counts["other_rejection"],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path, help="local copy of the pinned raw SVG")
    args = parser.parse_args()
    try:
        result = replay(read_pinned_asset(args.asset))
    except (OSError, ValueError, ElementTree.ParseError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
