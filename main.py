#!/usr/bin/env python3
"""Entry point for the news-image-20261205 bounty (program/v1).

Copies the pre-rendered entry.png that ships in this repository to
MAKEFUN_OUTPUT_DIR/entry.png and verifies the copy byte-for-byte
(sha256) before exiting. Python 3.13 standard library only, no network.
"""

import hashlib
import os
import shutil
import sys


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    if sha256_file(src) != sha256_file(dst):
        print("sha256 mismatch after copy", file=sys.stderr)
        return 1
    print(f"wrote {dst} (sha256 {sha256_file(dst)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
