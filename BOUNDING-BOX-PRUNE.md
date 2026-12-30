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

## Full compressor regression in separate checkouts

The pre-pruning source `9f12c69b0b357b0237e83a5b14a6e7f0483c152a`
and the pruned source `fd26a5770bdc02952c3a113b37bc89a964570342`
were run in separate local Python processes using the same 40 existing
seeded near-contact development fixtures. We compared every complete
report (original, three uniform precisions and adaptive), including
emitted path strings, byte counts, squared displacement and rejection
reasons, not just aggregate scores.

| Run order | Prior wall time | Pruned wall time |
| --- | ---: | ---: |
| Baseline first | 1.514 s | 0.772 s |
| Current first | 1.589 s | 0.763 s |

All 200 report objects serialize to identical bytes in each run;
the SHA-256 of the returned report array is
`f8d5c414f955e873f8adeb0d6fef07ff3ce588f8a28c8123810b58869f207e45`.
All 40 adaptive cases still pass. The two orders suggest about a
twofold end-to-end speedup on these small, development-tuned paths,
not on arbitrary artwork or real-world SVG workloads.

Run from the current checkout, supplying an already available, trusted
local pre-pruning source checkout:

```sh
python replay_prune_compressor.py /path/to/baseline
python replay_prune_compressor.py /path/to/baseline --current-first
```

The comparison executes local source only, generates the existing
synthetic fixtures, and does not alter either checkout.

## Whole-ring broad phase

After the segment-level change, a second optimization skips comparisons
between entire rings whose closed bounds are strictly separated. It also
rejects impossible containment when the test point lies outside the
target's closed bounds. All remaining pairs use the unchanged exact
segment and ray-crossing predicates. In particular, overlapping bounds do
not prove either contact or containment.

Compared with `dfa2545`, 128 disjoint rational rectangles (16 columns,
8 rows, unit-spaced origins and side length 73/100) produce exactly the
same complete winding/containment matrix. Three alternating runs of each
implementation on local Python 3.12 gave median 1.208 s before and
0.0373 s after (about 32x for this deliberately separated workload).
For 24 nested rectangles with corners (i,i) and (100-i,100-i), where all
boxes overlap, the respective medians were 0.0739 and 0.0806 s. This is a
tradeoff, not a universal speedup; the output matrix remains quadratic.

The independent rectangular interval oracle checks all 351 pairs among
27 rational rectangles, including touches, crossings and strict
containment. Nonrectangular controls ensure overlapping bounds alone
never decide a result. All 200 existing development compressor reports
in 40 cases also serialize identically to the immediate baseline, with
the same digest shown above. The pinned native PyMuPDF 1.26.6 rectangle
replay remains byte-identical. To rerun the core regression:

```sh
python -B -m unittest test_topology test_intersection_prune -v
python -B replay_prune_compressor.py /path/to/dfa2545-checkout
```

## Long-ring self-intersection broad phase

Within a single ring, paths with at least 32 edges can use a sweep of
closed edge rectangles sorted by minimum x. Strict separation discards
a pair; closed overlaps, including endpoint contact, still go through
the original exact segment predicate. Candidate pairs are sorted back
into original edge order so diagnostic precedence is preserved.
The sweep accounts for active-list comparisons and falls back to the
original scan if its work exceeds 64 times the edge count. Thus dense
overlap cannot grow the candidate list without bound.

For a synthetic simple x-monotone zigzag ring with 512 top vertices
`(i/3, (3+i%2)/5)` and two bottom corners, the complete topology
signature is exactly unchanged. Local Python 3.12 median of three runs
was 0.4392 s before, 0.0178 s after (about 24.7x); with 128 top
vertices it was 0.0254 vs 0.00263 s. This is a deliberately sparse
edge-bounds case, not a universal speed claim.

The new tests independently enumerate closed-box candidate pairs for
30 rational edge rosters, require dense fallback, preserve winding under
ring rotation/reversal, and reject self-crossing long rings.
