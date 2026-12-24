"""Area effects of the four valid candidates in the pinned matched-icon group."""

import argparse
from itertools import combinations
import json
from pathlib import Path

from area_witness import compare
from replay_simple_icons import (BUDGET, MATCH, classify, keep_positions,
                                 metrics, read_pinned_asset, uniform)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path)
    args = parser.parse_args()
    try:
        source = read_pinned_asset(args.asset)
        rounded = uniform(source, 2)
        choices = [(r, p, axis) for r, ring in enumerate(source)
                   for p, point in enumerate(ring) for axis, v in enumerate(point)
                   if v != rounded[r][p][axis]]
        valid = []
        for positions in combinations(choices, 2):
            candidate = keep_positions(source, rounded, positions)
            if metrics(source, candidate) == MATCH and classify(source, candidate) == "valid":
                valid.append({"retained_coordinate_positions": positions,
                              **compare(source, candidate, BUDGET)})
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"valid_candidates": valid}, indent=2))


if __name__ == "__main__":
    main()
