"""Detach one decoded RGBA frame at a time before editing or exporting."""

from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, TYPE_CHECKING

if TYPE_CHECKING:
    from PIL.Image import Image


@dataclass(frozen=True)
class OwnedFrame:
    index: int
    count: int
    pixels: "Image"


@contextmanager
def owned_rgba_frames(path: str | Path) -> Iterator[Iterator[OwnedFrame]]:
    """Read a trusted local image and yield independently owned pixel snapshots.

    The iterator is valid only inside the context. Frames already yielded
    remain usable when the reader seeks or closes. No animation timing,
    original palette, ICC conversion, EXIF or other metadata is promised.
    The caller decides how to edit and export the decoded RGBA pixels.
    """
    from PIL import Image

    with Image.open(path) as reader:
        count = getattr(reader, "n_frames", 1)

        def snapshots():
            for index in range(count):
                reader.seek(index)
                # convert() returns a new image, including when mode is unchanged.
                yield OwnedFrame(index, count, reader.convert("RGBA"))

        yield snapshots()
