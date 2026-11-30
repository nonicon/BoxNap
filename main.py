#!/usr/bin/env python3
"""The Box Nap — entry program for make.fun's Cutest Cat Picture Showdown.

Writes the entry image to /output/entry.png (the single deliverable this
competition's sealed scorer gates on: a whole PNG or JPEG, at most
1,048,576 bytes and 1024 by 1024 pixels).

The image is an AI-generated picture of a tiny cream kitten asleep in a
cardboard box, shipped with this repository as assets/entry.jpg. The
program copies that bundled asset to the output path and validates it
against the gate (format, dimensions, size) using only the standard
library, so the run needs no network access and no third-party packages.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024

# The JPEG gate validated below: the file must be a JPEG, at most
# 1024x1024 pixels, and at most 1 MiB (1,048,576 bytes).


def jpeg_dimensions(path):
    """Return (width, height) of a JPEG file, parsed from its SOF marker."""
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG file (missing SOI marker)")
    pos = 2
    while pos < len(data) - 1:
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        # SOF0 (0xC0), SOF1 (0xC1), SOF2 (0xC2): baseline/extended/progressive.
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + length
    raise ValueError("no SOF marker found in JPEG")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "assets", "entry.jpg")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")

    shutil.copyfile(source, target)

    size = os.path.getsize(target)
    if size > MAX_BYTES:
        print(f"error: entry is {size} bytes, over the {MAX_BYTES} byte cap",
              file=sys.stderr)
        return 1
    width, height = jpeg_dimensions(target)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(f"error: entry is {width}x{height}, over the "
              f"{MAX_DIMENSION}x{MAX_DIMENSION} cap", file=sys.stderr)
        return 1

    print(f"Wrote {target}: JPEG {width}x{height}, {size} bytes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
