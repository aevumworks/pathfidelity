"""Compare the original exact predicate and pruned topology signatures."""
from fractions import Fraction
import json
import statistics
import time

import topology
from test_intersection_prune import reference


def run():
    new = topology.intersects
    results = []
    try:
        for count in (16, 64):
            rings = tuple(tuple((Fraction(x*100+i,100), Fraction(y*100+j,100))
                                for i,j in ((0,0),(73,0),(73,73),(0,73)))
                          for x,y in ((k%8,k//8) for k in range(count)))
            times = {"old": [], "new": []}
            signatures = []
            for repeat in range(3):
                order = [("old", reference), ("new", new)]
                if repeat % 2:
                    order.reverse()
                for name, predicate in order:
                    topology.intersects = predicate
                    start = time.perf_counter()
                    signatures.append(topology.signature(rings))
                    times[name].append(time.perf_counter() - start)
            if not all(value == signatures[0] for value in signatures):
                raise AssertionError("topology changed")
            results.append({"rings": count, "vertices": count * 4,
                            "old_median_ms": statistics.median(times["old"]) * 1000,
                            "new_median_ms": statistics.median(times["new"]) * 1000,
                            "same_signature": True})
    finally:
        topology.intersects = new
    return results


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
