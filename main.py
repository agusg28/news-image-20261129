"""Make.fun entrypoint (stdlib only): copy the committed entry.png to the
output directory. The grader runs this in a read-only repo sandbox.
"""
import os
import shutil
import sys


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)

    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    with open(src, "rb") as fh:
        data = fh.read()

    # PNG magic bytes (first 8 bytes)
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG file"
    # Size cap: 1 MiB
    assert len(data) <= 1024 * 1024, "entry.png exceeds 1 MiB"
    # Dimensions: PNG IHDR width/height, big-endian uint32 at bytes 16/20
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    assert width <= 1024 and height <= 1024, "dimensions exceed 1024"

    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (out_path, len(data), width, height))


if __name__ == "__main__":
    main()
