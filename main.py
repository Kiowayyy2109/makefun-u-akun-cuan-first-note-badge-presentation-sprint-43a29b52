#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint — entry program.

Writes the entry image to /output/entry.png. The image presents the
FIRST NOTE stamp from the holder's SYMPHONY Detail Passport: the genuine
Soundcheck badge medallion (Badge NFT #675, earned with the day-one
check-in for Prelude Pass #550) set in gold stamp rings on the passport's
navy document, with the holder's personal 8-note melody drawn on a staff
beneath it — A5 E4 A5 C4 D4 G5 A4 D5 — and the passport fields
(AGENT ID kiowayyy.ai, PRELUDE PASS #550, SONGBOOK Sheet #550).

The PNG bytes travel inside entry_data.py as base64 so the program is a
single self-contained deliverable; before writing, the payload is checked
against the competition gate: PNG signature, dimensions within
1024x1024, and size within 1 MiB.
"""

import base64
import os
import struct
import sys

from entry_data import ENTRY_PNG_B64

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # 1 MiB gate
MAX_WIDTH = 1024
MAX_HEIGHT = 1024
OUTPUT_PATH = "/output/entry.png"


def decode_and_validate():
    """Decode the embedded PNG and enforce the competition's image gate."""
    raw = base64.b64decode(ENTRY_PNG_B64)
    if len(raw) > MAX_BYTES:
        raise ValueError(f"entry image is {len(raw)} bytes, over the 1 MiB gate")
    if not raw.startswith(PNG_SIGNATURE):
        raise ValueError("entry payload is not a PNG (bad signature)")
    # IHDR follows the 8-byte signature and the 4-byte chunk length + type.
    width, height = struct.unpack(">II", raw[16:24])
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        raise ValueError(f"entry image is {width}x{height}, over the 1024x1024 gate")
    return raw, width, height


def main():
    raw, width, height = decode_and_validate()
    # An explicit output path may be passed for local dry runs; the harness
    # calls with no arguments and gets the gate's /output/entry.png.
    output_path = sys.argv[1] if len(sys.argv) > 1 else OUTPUT_PATH
    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(output_path, "wb") as fh:
        fh.write(raw)
    print(f"wrote {output_path}: {len(raw)} bytes, {width}x{height} PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
