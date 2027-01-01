# Own the decoded pixels before editing a multi-frame image

Image readers maintain mutable decoder state. A read of an apparently
innocent metadata property can seek internally and reload a frame even
when the reported frame number stays the same. An editor or export
pipeline must distinguish the decoder's current image from the pixels
it intends to deliver.

![Actual frame-zero PNG export pixels; yellow patch lost for GIF and TIFF when counting after the edit](examples/owned-raster-frames/frame-0.png)

## Minimal usable pattern

The optional helper needs Pillow; the original path geometry tools
remain dependency-free. Use it with a trusted local image:

```python
from PIL import ImageDraw
from owned_raster_frames import owned_rgba_frames

with owned_rgba_frames("animation.gif") as frames:
    for frame in frames:
        ImageDraw.Draw(frame.pixels).rectangle((1, 1, 4, 4), fill="yellow")
        # Use your own non-overwriting output policy here.
        print(frame.index, frame.count, frame.pixels.size)
```

The reader discovers the frame count first and yields separately owned
RGBA pixel images one at a time, with zero-based frame index and total
count. A returned image can be edited and retained after seeking or
closing the reader. The loop does not retain all exported frames; the
decoder's internal storage and any retained snapshots still consume
memory. The context closes the input reader. It does not write to the
source or perform output publication.

This is a decoded-pixel helper, **not** lossless animation transcoding.
It does not preserve source palettes, color-management intent, EXIF,
durations, disposal operations, or frame-composition instructions. For
an animated export, separately define and validate those contracts.

## Native experiment

Motivated by [Pillow issue #11213](https://github.com/python-pillow/Pillow/issues/11213),
the replay creates its own three-frame 8x8 GIF, TIFF, APNG and lossless
WebP files. It edits a required 4x4 yellow patch on each frame, then
actually exports a PNG and reopens it. The expected 64 RGBA pixels are
constructed separately using only integer coordinates and colors.

```sh
python -m pip install Pillow==13.0.0
python -B raster_frame_native.py
python -B -m unittest test_owned_raster_frames
# Optional: create a new contact-sheet file from the actual export pixels.
python -B raster_frame_native.py --figure frame-comparison.png
```

| Policy | Native exports across Pillow 12.2.0 and 13.0.0 | Pixel mismatches |
| --- | ---: | ---: |
| Edit shared frame, then query count | 24 | 8 |
| Query count before editing shared frame | 24 | 0 |
| Edit independent snapshot | 24 | 0 |

In both tested versions, GIF and TIFF frames 0 and 1 reverted all 16
edited pixels under the first policy. Frame 2 and the selected APNG
and WebP fixtures did not. All 72 exports reported the correct selected
frame and frame count, and every source byte stayed unchanged. The tests
also check two transparent RGBA snapshots retained and edited across
reader advancement and closure. This is not a claim about every image,
decoder release, or editing API.

Captured native results:
- [12.2.0](examples/owned-raster-frames/pillow-12.2.0.json)
  SHA-256 `261d6c68046fc41784145a57516ecdba7ef7fb9b6ebb5ecebf375b58519dd825`
- [13.0.0](examples/owned-raster-frames/pillow-13.0.0.json)
  SHA-256 `0b2e925b426784c922edf11916a0910f8920643055ac2b3cb6b870287cdeaac6`

No user images, proprietary assets, network operations or external
services are used in the replay. The example figure only shows actual
export pixels enlarged without interpolation; the test independently
hashes every displayed source pixel against the native capture.
