"""Compare all development-sweep compressor reports between trusted checkouts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
RUNNER = '''
from fractions import Fraction
import json
from calibrate import compress, report, uniform
from sweep import cases
budget = Fraction(71, 10000)
rows = []
for source in cases():
    rows.append({
        "source": report(source, source, budget),
        "uniform": {str(p): report(source, uniform(source, p), budget) for p in (2, 3, 4)},
        "adaptive": report(source, compress(source, budget, 4), budget),
    })
print(json.dumps(rows, sort_keys=True, separators=(",", ":")))
'''


def run(baseline, current_first=False):
    baseline = Path(baseline).resolve()
    if not (baseline / "sweep.py").is_file():
        raise ValueError("expected a trusted local baseline checkout")
    order = [("baseline", baseline), ("current", ROOT)]
    if current_first:
        order.reverse()
    outputs, timings = {}, {}
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    for name, directory in order:
        start = time.perf_counter()
        process = subprocess.run([sys.executable, "-c", RUNNER], cwd=directory,
                                 env=env, check=True, capture_output=True, timeout=180)
        timings[name] = round(time.perf_counter() - start, 3)
        outputs[name] = process.stdout
    rows = json.loads(outputs["current"])
    return {"order": [name for name, _ in order], "seconds": timings,
            "cases": len(rows), "candidate_reports": sum(2+len(row["uniform"]) for row in rows),
            "adaptive_pass": sum(row["adaptive"]["passes"] for row in rows),
            "sha256": {name: hashlib.sha256(output).hexdigest()
                       for name, output in outputs.items()},
            "identical": outputs["baseline"] == outputs["current"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path, help="trusted local source directory")
    parser.add_argument("--current-first", action="store_true")
    args = parser.parse_args()
    result = run(args.baseline, args.current_first)
    print(json.dumps(result, indent=2))
    return 0 if result["identical"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
