#!/usr/bin/env python3
"""Entrypoint: copy the committed entry.png to the output directory.

Stdlib only, no network, deterministic: the output bytes are exactly the
committed PNG. The image itself is produced at build time by render.py.
"""
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"  # committed build-time render; copied verbatim
MAX_BYTES = 1_000_000
MAX_DIM = 1024


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    data = SRC.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        print("error: entry.png is not a PNG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"error: entry.png is {len(data)} bytes, over the 1 MiB limit", file=sys.stderr)
        return 1
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width > MAX_DIM or height > MAX_DIM:
        print(f"error: entry.png is {width}x{height}, over the {MAX_DIM}px limit", file=sys.stderr)
        return 1
    dest = out_dir / "entry.png"
    shutil.copyfile(SRC, dest)
    print(f"wrote {dest} ({len(data)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
