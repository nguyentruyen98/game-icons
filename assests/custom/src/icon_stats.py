#!/usr/bin/env python3
"""Print colour statistics for icons, to compare against the reference pack.

    python3 src/icon_stats.py 32/acid-vial-fan.png ../fantasy-pixel-icons-skills-free-v003/32/electrify.png

Reference packs (32 px): usually 50-60 colours (a few elements/skills icons
use up to 167-262). Skills pack, all 32 icons: mean saturation middle half
0.66-0.80, mean brightness middle half 0.49-0.69 (median 0.61).
See README.md, "Tham khảo bộ icon mẫu".
"""
import colorsys
import statistics
import sys

from PIL import Image


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for path in sys.argv[1:]:
        im = Image.open(path).convert("RGBA")
        px = [p[:3] for p in im.getdata() if p[3]]
        hsv = [colorsys.rgb_to_hsv(*(c / 255 for c in p)) for p in px]
        n = len(hsv)
        print(f"{path}: colours {len(set(px))}, "
              f"S {statistics.mean(h[1] for h in hsv):.2f}, V {statistics.mean(h[2] for h in hsv):.2f}, "
              f"V>0.8 {100 * sum(h[2] > 0.8 for h in hsv) / n:.0f}%, "
              f"V<0.35 {100 * sum(h[2] < 0.35 for h in hsv) / n:.0f}%, "
              f"pure black {sum(p == (0, 0, 0) for p in px)}, pure white {sum(p == (255, 255, 255) for p in px)}")


if __name__ == "__main__":
    main()
