#!/usr/bin/env python3
"""Build a labelled preview sheet of icons: 2x of the 128 px file, plus the
real 32 px and 64 px sizes underneath.

    python3 src/preview_sheet.py preview-acid.png "A  Volley=acid-vial-volley" "B  Fan=acid-vial-fan"

Each argument after the output name is "Label=icon-name" (icon name without
size folder or .png). Use "Label=pack:icon" to show an icon from a reference
pack next to yours, e.g. "ref=skills:electrify" reads
../fantasy-pixel-icons-skills-free-v003/. Paths are relative to this icon folder.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def icon_path(name, size):
    """Own icons by name; reference-pack icons as "pack:icon" (pack = skills, elements, ...)."""
    if ":" in name:
        pack, icon = name.split(":", 1)
        matches = sorted(ROOT.parent.glob(f"fantasy-pixel-icons-{pack}-*"))
        if not matches:
            sys.exit(f"no reference pack matching {pack!r} in {ROOT.parent}")
        return matches[-1] / str(size) / f"{icon}.png"
    return ROOT / str(size) / f"{name}.png"


def font(size, bold=False):
    names = (["Arial Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold
             else ["Arial.ttf", "arial.ttf", "DejaVuSans.ttf"])
    dirs = ["/System/Library/Fonts/Supplemental", "/Library/Fonts", "C:/Windows/Fonts",
            "/usr/share/fonts/truetype/dejavu"]
    for d in dirs:
        for n in names:
            p = Path(d) / n
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    out = ROOT / sys.argv[1]
    opts = [a.split("=", 1) for a in sys.argv[2:]]
    title, label_font = font(22, bold=True), font(14)
    sheet = Image.new("RGBA", (len(opts) * 290 + 20, 400), (30, 28, 25, 255))
    d = ImageDraw.Draw(sheet)
    for i, (label, name) in enumerate(opts):
        x = 20 + i * 290
        # Upscale from 32 px: reference packs' 128 px files are re-rendered, not pixel upscales.
        small = Image.open(icon_path(name, 32)).convert("RGBA")
        sheet.alpha_composite(small.resize((256, 256), Image.NEAREST), (x, 50))
        sheet.alpha_composite(small, (x, 320))
        sheet.alpha_composite(small.resize((64, 64), Image.NEAREST), (x + 44, 320))
        d.text((x, 14), label, fill=(240, 225, 170), font=title)
        d.text((x + 118, 330), name, fill=(170, 160, 140), font=label_font)
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
