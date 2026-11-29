#!/usr/bin/env python3
"""Publish the finished front page for the make.fun harness.

Copies the entry.png that sits next to this script into the output
directory (MAKEFUN_OUTPUT_DIR, or ./output when unset) and verifies
the copy is byte-identical by comparing SHA-256 digests.

Standard library only. Deterministic: the output is an exact copy of
the input file, so repeated runs always produce identical bytes.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
FALLBACK_DIR = HERE / "output"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if not SOURCE.is_file():
        print(f"error: source image not found: {SOURCE}", file=sys.stderr)
        return 1

    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or str(FALLBACK_DIR)
    target = Path(target_dir) / "entry.png"
    target.parent.mkdir(parents=True, exist_ok=True)

    shutil.copyfile(SOURCE, target)

    source_hash = sha256_of(SOURCE)
    target_hash = sha256_of(target)
    print(f"source: {SOURCE}")
    print(f"output: {target}")
    print(f"source sha256: {source_hash}")
    print(f"output sha256: {target_hash}")
    if source_hash == target_hash:
        print("OK: output is byte-identical to source")
        return 0
    print("FAIL: output differs from source", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
