"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

Writes the entry picture (one original square 1024x1024 image, shipped in
this repository as snowman.jpg) to /output/entry.png. The gate accepts a
whole PNG or JPEG of at most 1 MiB at exactly 1024x1024; the shipped JPEG
is 357,016 bytes. No network, standard library only, byte-identical on
every run.
"""

import os
import sys

MAX_BYTES = 1_048_576  # 1 MiB gate cap


def output_dir() -> str:
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from the JPEG start-of-frame segment."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("bad JPEG marker")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the dimensions
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            return width, height
        seg_len = int.from_bytes(data[i + 2 : i + 4], "big")
        i += 2 + seg_len
    raise ValueError("no JPEG start-of-frame segment found")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "snowman.jpg")
    with open(source, "rb") as fh:
        data = fh.read()
    # Sanity: whole JPEG (SOI..EOI) within the gate's size cap.
    if not (data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9"):
        print("snowman.jpg is not a whole JPEG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"snowman.jpg is {len(data)} bytes, over the 1 MiB cap", file=sys.stderr)
        return 1
    width, height = jpeg_size(data)
    if (width, height) != (1024, 1024):
        print(f"snowman.jpg is {width}x{height}, not 1024x1024", file=sys.stderr)
        return 1
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    dest = os.path.join(out, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)
    print(f"wrote {dest}: {len(data)} bytes, 1024x1024")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
