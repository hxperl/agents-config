#!/usr/bin/env python3
"""Pixel-compare two screenshot sets from browser_check.cjs (needs Pillow, not stdlib).

    python3 pixel_diff.py <dir> <old-prefix> <new-prefix>

Prints a markdown table row per step: name | size | differing pixels. Exit 1 if any differ.
"""
import glob
import os
import sys

from PIL import Image, ImageChops

folder, old_prefix, new_prefix = sys.argv[1:4]
bad = False
print("| screenshot | size | differing pixels |")
print("| --- | --- | --- |")
for old in sorted(glob.glob(os.path.join(folder, old_prefix + "-*.png"))):
    name = os.path.basename(old)[len(old_prefix) + 1:]
    new = os.path.join(folder, f"{new_prefix}-{name}")
    a, b = Image.open(old).convert("RGB"), Image.open(new).convert("RGB")
    if a.size != b.size:
        print(f"| {name} | {a.size} vs {b.size} | size differs |")
        bad = True
        continue
    count = sum(1 for pixel in ImageChops.difference(a, b).getdata() if pixel != (0, 0, 0))
    bad |= count > 0
    print(f"| {name} | {a.size[0]}x{a.size[1]} | {count} |")
sys.exit(1 if bad else 0)
