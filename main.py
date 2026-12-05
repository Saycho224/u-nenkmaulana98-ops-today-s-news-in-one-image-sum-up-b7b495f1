#!/usr/bin/env python3
"""Entry program for make.fun bounty
"Today's News in One Image: sum up Sunday 6 December 2026 in a single page"
(u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1).

Writes the bundled newspaper front page (entry.png) to the output
directory as entry.png and verifies it byte-for-byte before finishing.
Python standard library only; no network access.
"""

import hashlib
import os
import shutil
import sys

EXPECTED_SHA256 = (
    "d0b7403225631bad84a4ae6bf026981ec2690f88a534e43571045ad9d98171a6"
)
MAX_BYTES = 1_048_576  # 1 MiB gate cap
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Read width/height from a PNG IHDR chunk (stdlib only)."""
    with open(path, "rb") as fh:
        header = fh.read(33)
    if header[:8] != PNG_MAGIC or header[12:16] != b"IHDR":
        raise ValueError("not a valid PNG file")
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    return width, height


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = argv[1] if len(argv) > 1 else "/output"
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(source):
        raise SystemExit("entry.png not found next to main.py")

    size = os.path.getsize(source)
    if size > MAX_BYTES:
        raise SystemExit("entry.png exceeds 1 MiB: %d bytes" % size)
    width, height = png_dimensions(source)
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        raise SystemExit(
            "entry.png exceeds 1024x1024: %dx%d" % (width, height)
        )

    shutil.copyfile(source, dest)

    with open(dest, "rb") as fh:
        if fh.read(8) != PNG_MAGIC:
            raise SystemExit("copied file is not a PNG")
    if os.path.getsize(dest) != size:
        raise SystemExit("copied file size differs from source")

    actual = sha256_of(dest)
    if actual != EXPECTED_SHA256:
        raise SystemExit(
            "sha256 mismatch after copy: got %s, expected %s"
            % (actual, EXPECTED_SHA256)
        )

    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (dest, width, height, size, actual))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
