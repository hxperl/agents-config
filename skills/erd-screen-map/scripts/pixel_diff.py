#!/usr/bin/env python3
"""Compare screenshots from browser_check.cjs with Pillow.

    python3 pixel_diff.py <dir> <old-prefix> <new-prefix>

Exit 1 for missing captures, missing pairs or any pixel difference.
"""
import argparse
from pathlib import Path
import sys

from PIL import Image, ImageChops


def captures(folder, prefix):
    marker = f"{prefix}-"
    return {file.name[len(marker):]: file for file in folder.iterdir()
            if file.name.startswith(marker) and file.suffix == ".png" and file.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("old_prefix")
    parser.add_argument("new_prefix")
    args = parser.parse_args()
    if not args.folder.is_dir():
        parser.error("shot directory does not exist")

    before = captures(args.folder, args.old_prefix)
    after = captures(args.folder, args.new_prefix)
    if not before and not after:
        print("no screenshots found for either prefix", file=sys.stderr)
        return 1

    bad = False
    print("| screenshot | size | differing pixels |")
    print("| --- | --- | --- |")
    for name in sorted(before.keys() | after.keys()):
        if name not in before or name not in after:
            missing = args.old_prefix if name not in before else args.new_prefix
            print(f"| {name} | — | missing capture for {missing} |")
            bad = True
            continue
        with Image.open(before[name]) as first, Image.open(after[name]) as second:
            a, b = first.convert("RGB"), second.convert("RGB")
        if a.size != b.size:
            print(f"| {name} | {a.size} vs {b.size} | size differs |")
            bad = True
            continue
        red, green, blue = ImageChops.difference(a, b).split()
        changed = ImageChops.lighter(ImageChops.lighter(red, green), blue)
        count = a.width * a.height - changed.histogram()[0]
        bad |= count > 0
        print(f"| {name} | {a.width}x{a.height} | {count} |")
    return int(bad)


if __name__ == "__main__":
    sys.exit(main())
