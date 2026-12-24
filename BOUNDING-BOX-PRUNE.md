# Preserve exact contact checks while skipping separated segments

The original segment predicate performed four exact orientation
calculations even for segments separated along a coordinate axis.
For rational coordinates this makes many comparisons unnecessarily
expensive. The new predicate first tests strict separation of the
two closed bounding boxes. A separated pair cannot intersect; all
other pairs retain the original exact predicate.

The inequalities are strictly less-than, not less-than-or-equal.
An endpoint touch or shared boundary must still be examined. This
is standard geometric broad-phase pruning, not a new general
intersection algorithm.

The independent comparison uses the prior orientation-only predicate:

- All 6,561 ordered segment configurations from a 3 × 3 integer
  grid, including zero-length segments, crossing, overlap and touch.
- 2,000 additional seeded rational-coordinate configurations.

All 8,561 predicate results agree. All 45 project tests pass.

## Concrete timing

A local Python 3.12 run compared complete topology signatures
for disjoint rational-coordinate square rings. The old and new
predicates were alternated over three runs each; all winding and
nesting signatures were identical.

| Rings | Vertices | Prior median | Pruned median |
| --- | ---: | ---: | ---: |
| 16 | 64 | 35.3 ms | 8.9 ms |
| 64 | 256 | 540.3 ms | 120.5 ms |

The input is deliberately spatially separated, so pruning has a useful
effect. Dense overlapping bounding boxes may see little benefit or
extra overhead. Pair enumeration is still quadratic; this is not
a claim of arbitrary SVG compression speed, raster equivalence,
or a different topology/displacement contract.

```sh
python benchmark_prune.py
python -m unittest test_intersection_prune -v
python -m unittest discover -v
```
