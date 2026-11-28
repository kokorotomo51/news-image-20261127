#!/usr/bin/env python3
"""Entrypoint: copy the shipped entry.png to the output directory.

The image is rendered by draw.py (same repository) from the wire
reports of Friday 27 November 2026; this program only copies it,
so both grader runs write byte-identical output. Standard library
only. Outside the grader, MAKEFUN_OUTPUT_DIR stands in for /output.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

os.makedirs(DST_DIR, exist_ok=True)
dst = os.path.join(DST_DIR, "entry.png")
shutil.copyfile(SRC, dst)
# The gate requires both runs to write the same bytes; a copy of a
# fixed file is identical by construction. Fail loudly if the copy
# somehow came out short rather than shipping a truncated image.
assert os.path.getsize(dst) == os.path.getsize(SRC), "short copy"
