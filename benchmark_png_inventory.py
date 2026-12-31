"""Compare bounded PNG inventory allocation against a supplied baseline source.

Baseline: png_colour_receipt.py at commit 343c1f02b51455f2f9f6c54f21f42046d21d5ced.
Only invented RGB images, no external files modified.
"""
import argparse
import importlib.util
import io
import json
import random
import statistics
import time
import tracemalloc
from PIL import Image, __version__ as pillow_version
import png_colour_receipt as current


def benchmark(old):
    cases = []
    for label, raw in (("random", random.Random(111).randbytes(3_000_000)),
                       ("solid", bytes([10, 50, 200])*1_000_000)):
        image = Image.frombytes("RGB", (1000, 1000), raw)
        for level in (0, 6, 9):
            dst = io.BytesIO()
            image.save(dst, format="PNG", compress_level=level)
            png = dst.getvalue()
            expected = old.inventory(png)
            times = {"old": [], "new": []}
            peaks = {}
            for i in range(5):
                modules = [("old", old), ("new", current)]
                if i % 2:
                    modules.reverse()
                for name, module in modules:
                    mark = time.perf_counter()
                    result = module.inventory(png)
                    times[name].append(time.perf_counter()-mark)
                    if result != expected:
                        raise RuntimeError("inventory differs")
            for name, module in (("old", old), ("new", current)):
                tracemalloc.start()
                result = module.inventory(png)
                _, peaks[name] = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                if result != expected:
                    raise RuntimeError("inventory differs")
            cases.append({"case": label, "compression": level, "file_bytes": len(png),
                          "inventory": expected, "peak_traced_bytes": peaks,
                          "median_ms": {k: statistics.median(v)*1000 for k,v in times.items()}})
    return {"pillow": pillow_version, "cases": cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline")
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("baseline", args.baseline)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    print(json.dumps(benchmark(module), sort_keys=True, indent=2))
