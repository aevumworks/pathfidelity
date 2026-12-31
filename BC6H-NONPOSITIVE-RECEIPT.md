# Signed HDR texture display projection

Under an explicitly declared nonpositive-to-black RGB8 projection,
reference HDR channel values <=0 must appear black. This receipt checks that
invariant without assuming any mapping of positive channels. A result with
zero applicable channels is not an affirmative match. It is not a generic
texture decoder, tone-map reference, or complete BC6H conformance test.

[Pillow issue #11173](https://github.com/python-pillow/Pillow/issues/11173)
describes transformed signed endpoint differences. Independent native
verification here uses valid, invented, one-block signed BC6H DDS textures
and the open-source [bcdec decoder](https://github.com/iOrange/bcdec/tree/80859ed3b7afb1c527a2a99d70c61457bea72d0c)
at a fixed commit/header hash. It compares only the explicit nonpositive
clamp rule; positive RGB mapping is outside scope. The reference decoder is
not distributed in this repository.

Pillow 12.2.0 and 13.0.0 each decoded 24 blocks, including zero, negative,
positive, and mixed-channel controls (six endpoint combinations × four
indices). Each version had 960 reference components <=0, of which 320
were not black in 8 blocks. These counts are evidence about the specified
projection on these valid blocks, not a claim about every image, graphics
engine, or historical onset.

Replay requires the exact reference header and a C compiler on Linux:
```sh
python -B bc6h_nonpositive_replay.py /path/to/bcdec.h
python -S -B -m unittest test_nonpositive_rgb_receipt
```
