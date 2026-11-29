#!/usr/bin/env python3
"""Entry program for make.fun competition news-image-20261128.

Copies the pre-built front-page image (entry.png, next to this file)
to $MAKEFUN_OUTPUT_DIR/entry.png (falling back to ./output/entry.png
when the variable is unset), then verifies that the copy is
byte-identical to the source by comparing SHA-256 digests.

Standard library only; no network access.
"""

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUTPUT_NAME = "entry.png"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = os.path.join(os.getcwd(), "output")
    if not os.path.isfile(SOURCE):
        print("error: %s not found" % SOURCE, file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, OUTPUT_NAME)
    shutil.copyfile(SOURCE, destination)

    source_hash = sha256_of(SOURCE)
    dest_hash = sha256_of(destination)
    if source_hash != dest_hash:
        print("error: sha256 mismatch after copy", file=sys.stderr)
        print("  source:      %s" % source_hash, file=sys.stderr)
        print("  destination: %s" % dest_hash, file=sys.stderr)
        return 1

    print("wrote %s (sha256 %s)" % (destination, dest_hash))
    return 0


if __name__ == "__main__":
    sys.exit(main())
