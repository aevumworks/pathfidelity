# Bound each native simple-glyph coordinate window

A large transformed coordinate stream need not be copied into an array for
every simple glyph. The experimental adapter calls the existing FontTools
private triplet decoder with exactly the current flag slice and at most four
coordinate bytes per point, the maximum for the triplet format. It determines
consumption from the native decoder's returned stream and advances memoryview
offsets. It does not implement its own coordinate decoder or monkeypatch a
global FontTools method. At batch end it restores the remaining streams as
bytes. The scope is trusted, already transformed simple-glyph streams from
the two explicitly tested FontTools releases, not arbitrary WOFF2 files,
Brotli decompression, complete font reconstruction or composite glyphs.
A failed glyph may have been partially modified by the native method; the
adapter is not a transactional font decoder.

```sh
python -B -m unittest woff2_triplet_checks -q
python -B woff2_triplet_native.py
python -B woff2_triplet_native.py --timing
```

## Native evidence

Motivation: [FontTools #4626](https://github.com/fonttools/fonttools/issues/4626).
The study uses only invented valid triplets (all four byte lengths, sign
and on/off-curve flags), not downloaded fonts. Actual FontTools 4.61.1 and
4.69.1 private native decoders were fed 100, 500, 2,000 and 5,000 simple
glyphs. All glyph-coordinate and flag digests match the baseline on both
versions. At 5,000 × 32 points the baseline passes 850,170,000 cumulative
coordinate bytes to array conversion; the bounded window passes 639,940
(99.92% fewer). This is an input-byte count over time, **not peak RAM** or
a whole-font benchmark.

Local timing on Linux/Python 3.12.16, four interleaved samples per condition:
5,000 glyphs: 4.61.1 median 0.321s vs 0.276s (~1.16×); 4.69.1 median
0.336s vs 0.260s (~1.29×). Smaller cases were slower or close to baseline:
the adapter's extra validation and window bookkeeping can dominate.
No general full-font speedup is claimed. The source replay and deterministic
captures test semantic parity; local timing files are observations only.
