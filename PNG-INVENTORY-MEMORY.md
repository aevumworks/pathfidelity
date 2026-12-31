# Incremental PNG inventory: the same receipt with less temporary allocation

`png_colour_receipt.py` now keeps bounded views of chunk payloads, calculates
each CRC using two incremental calls, and hashes compressed IDAT data as chunks
arrive. The original byte limits and declaration checks are unchanged. The
receipt still holds its complete input bytes, so this is not a streaming file
reader or a decoder. It does not certify pixel equality or renderer appearance.

A local experiment used Pillow 13.0.0 to create actual 1000×1000 RGB PNGs from two
synthetic images (deterministic pseudorandom and solid, compression levels 0,
6 and 9). The old and new inventory reports matched exactly in all six cases.
For the approximately 3 MB PNGs, extra Python allocations measured by
tracemalloc reduced from 6,008,986–6,015,322 bytes to 1,348 bytes. The input
buffer and native allocator memory are not included. The compressed solid
images also used less temporary Python memory. Timing varied, including
small regressions; a first local run ranged from 1.2–1.6× faster for the
large inputs and the second run showed smaller gains.

[Second-run recorded results](png-inventory-memory-observed.json).
To reproduce locally with Pillow installed, obtain the previous copy of
`png_colour_receipt.py` at commit
`343c1f02b51455f2f9f6c54f21f42046d21d5ced`
(blob `d2e79974a917661789ae5c34e28c2c6dc62fd33c`) as baseline.py:

```sh
python -B benchmark_png_inventory.py baseline.py
python -B -m unittest test_png_colour_receipt test_png_sample_receipt
```

The tests include every two-part IDAT split of the existing gamma fixture,
with one empty intermediate IDAT, and existing actual Pillow save controls.
No new images or files are published by the receipt.
