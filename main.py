#!/usr/bin/env python3
"""Publish the committed news poster as the entry image.

The repository holds the finished poster as entry.png. This entry point
copies that file to $MAKEFUN_OUTPUT_DIR/entry.png, creating the output
directory when it does not exist yet.

Standard library only. No network access, no arguments.
"""

import os
import shutil
import sys
from pathlib import Path

POSTER_NAME = "entry.png"


def locate_poster() -> Path:
    poster = Path(__file__).resolve().parent / POSTER_NAME
    if not poster.is_file():
        raise FileNotFoundError(f"committed poster missing: {poster}")
    return poster


def main() -> int:
    try:
        poster = locate_poster()
    except FileNotFoundError as exc:
        print(exc, file=sys.stderr)
        return 1
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / POSTER_NAME
    shutil.copyfile(poster, target)
    if target.stat().st_size != poster.stat().st_size:
        print("copied poster size mismatch", file=sys.stderr)
        return 1
    with target.open("rb") as handle:
        magic = handle.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        print("copied poster is not a valid PNG", file=sys.stderr)
        return 1
    print(f"wrote {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
