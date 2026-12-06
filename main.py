#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261205 bounty.

Copies the pre-rendered image (entry.png, built by render_image.py from
stories.json — v2: 800x1024 portrait front page) to the grader's output
directory as entry.png.
Standard library only, no network, deterministic: the same bytes every run.
"""
import os
import shutil
import sys


def main():
    # The grader runs this twice; both runs must write the same bytes.
    # A plain copy of the shipped image guarantees byte-identical output.
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
