#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261126 submission.

The artwork is produced ahead of time by generate_image.py and stored
beside this file as image.png. Running this program publishes that
image to /output/entry.png and prints a checksum of what was written,
so the run can be verified afterwards.
"""

import hashlib
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "image.png"
TARGET = Path("/output/entry.png")


def publish() -> Path:
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    digest = hashlib.sha256(TARGET.read_bytes()).hexdigest()
    print(f"entry.png written: {TARGET} ({TARGET.stat().st_size} bytes, sha256 {digest})")
    return TARGET


if __name__ == "__main__":
    publish()
