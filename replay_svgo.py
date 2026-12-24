"""Compare the actual SVGO 4.0.0 convertPathData plugin on the pinned icon."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from xml.etree import ElementTree

from replay_simple_icons import SOURCE_SHA256, metrics, normalize_icon_path, read_pinned_asset
from topology import displacement_squared, verify

BUDGET = Fraction("0.02")
NODE = r'''
const { optimize, VERSION } = require('svgo');
const fs = require('node:fs');
if (VERSION !== '4.0.0') throw new Error('Install SVGO 4.0.0 for this replay');
const source = fs.readFileSync(0, 'utf8');
const rows = [];
for (const precision of [2, 3]) for (const absolute of [false, true]) {
  const params = {floatPrecision: precision, ...(absolute ? {
    forceAbsolutePath: true, lineShorthands: false,
    collapseRepeated: false, removeUseless: false
  } : {})};
  rows.push({precision, absolute, svg: optimize(source, {
    plugins: [{name: 'convertPathData', params}]
  }).data});
}
console.log(JSON.stringify(rows));
'''


def evaluate(source, optimized_svg):
    root = ElementTree.fromstring(optimized_svg)
    paths = root.findall("{http://www.w3.org/2000/svg}path")
    if len(paths) != 1:
        raise ValueError("Expected one compound SVG path")
    path = paths[0].attrib["d"]
    candidate = normalize_icon_path(path)
    drift = displacement_squared(source, candidate)  # also verifies equal vertex counts
    size, _, mean = metrics(source, candidate)
    try:
        verify(source, candidate, BUDGET)
        status = "valid"
    except ValueError as exc:
        status = str(exc)
    return {"raw_d_bytes": len(path.encode("ascii")), "normalized_d_bytes": size,
            "max_squared": str(drift), "mean_squared": str(mean),
            "within_budget": drift <= BUDGET**2, "status": status}


def replay(path):
    source = read_pinned_asset(path)
    # Require the same file bytes as the pinned replay; no bundled artwork or live model.
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Pinned asset changed before replay")
    result = subprocess.run(["node", "-e", NODE], input=raw, capture_output=True,
                            check=True, cwd=Path(__file__).resolve().parent)
    rows = json.loads(result.stdout)
    return {"version": "4.0.0", "budget": str(BUDGET), "plugin": "convertPathData",
            "cases": [{"precision": row["precision"], "absolute": row["absolute"],
                       **evaluate(source, row["svg"])} for row in rows]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(replay(args.asset), indent=2))
    except (OSError, ValueError, KeyError, ElementTree.ParseError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"Cannot replay pinned comparison: {exc}\n")


if __name__ == "__main__":
    main()
