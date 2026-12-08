#!/usr/bin/env python3
"""Charge-gun upgrade icons: chain lightning, 32x32 square, pale-yellow dominant.

The lightning is the subject. The chain's six jumps are shown as six flare
points where the bolt changes direction; no enemies or armour are drawn.
Same process as smg_icon.py (soft light field at 8x, gradient map, area
downsample, ~60 colours).
"""
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smg_icon import OUT, S, blank, render  # noqa: E402

NAME = "chain-lightning"

# Bright pale yellow: shadows lift to warm ochre rather than olive-brown and the
# mids stay saturated, so the icon reads bright and yellow while the white-hot
# bolt core keeps the top of the ramp and still separates from the field.
PALE_YELLOW = [
    (0.00, (104, 80, 24)),
    (0.14, (150, 120, 40)),
    (0.28, (196, 168, 66)),
    (0.42, (228, 204, 104)),
    (0.56, (243, 226, 140)),
    (0.70, (250, 239, 172)),
    (0.84, (254, 250, 214)),
    (1.00, (255, 255, 250)),
]

# source: where the bolt starts (x, y). orb: (x, y, radius) charged orb at the source, or None.
# nodes: the six chain jumps in order. glow: (x, y, radius).
LAYOUTS = {
    "-arc": {   # charged orb in the corner, the bolt zigzags up through six jumps
        "source": (5, 27), "orb": (5, 27, 3.5),
        "nodes": [(10, 19), (17, 23), (18, 13), (25, 17), (23, 7), (29, 10)],
        "glow": (16, 17, 19),
    },
    "-nova": {   # orb in the centre, the chain runs round a ring of six jumps
        "source": (16, 16), "orb": (16, 16, 4.5),
        "nodes": [(16 + 11 * math.cos(math.radians(a)), 16 + 11 * math.sin(math.radians(a)))
                  for a in (-30, 30, 90, 150, 210, 270)],
        "glow": (16, 16, 17),
    },
    "-strike": {   # one big bolt striking down from above the frame, heavily branched
        "source": (21, -2), "orb": None,
        "nodes": [(17, 6), (22, 11), (14, 15), (19, 20), (12, 24), (16, 31)],
        "glow": (17, 15, 19),
    },
}
# Softer yellows: the top of each ramp stops at a cream tint instead of white
# and the mids carry the hue, so the icon is less glaring than PALE_YELLOW.
PALETTES = {
    "": PALE_YELLOW,
    "-mustard": [
        (0.00, (40, 26, 4)), (0.14, (84, 58, 10)), (0.28, (138, 100, 18)), (0.42, (186, 140, 26)),
        (0.56, (214, 170, 40)), (0.70, (236, 198, 74)), (0.84, (250, 226, 130)), (1.00, (255, 246, 196)),
    ],
    "-honey": [
        (0.00, (44, 20, 6)), (0.14, (92, 46, 12)), (0.28, (146, 84, 22)), (0.42, (196, 124, 36)),
        (0.56, (226, 158, 56)), (0.70, (242, 190, 90)), (0.84, (252, 220, 146)), (1.00, (255, 244, 206)),
    ],
    "-citrine": [
        (0.00, (34, 32, 6)), (0.14, (74, 70, 14)), (0.28, (128, 120, 24)), (0.42, (180, 168, 36)),
        (0.56, (214, 200, 52)), (0.70, (232, 222, 90)), (0.84, (246, 240, 150)), (1.00, (255, 252, 210)),
    ],
}
# (layout, palette) pairs to export.
EXPORTS = [(lay, "") for lay in LAYOUTS] + [
    (lay, pal) for pal in ("-mustard", "-honey", "-citrine") for lay in ("-arc", "-strike")]


def jagged(a, b, rng, jag, depth=3):
    """Midpoint displacement: a lightning path from a to b (art px)."""
    if depth == 0:
        return [a, b]
    (x0, y0), (x1, y1) = a, b
    ln = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / (ln or 1), (x1 - x0) / (ln or 1)
    off = rng.uniform(-jag, jag) * ln
    m = ((x0 + x1) / 2 + nx * off, (y0 + y1) / 2 + ny * off)
    return jagged(a, m, rng, jag * 0.8, depth - 1)[:-1] + jagged(m, b, rng, jag * 0.8, depth - 1)


def branch(start, ang, ln, rng, depth):
    """A fork with an optional sub-fork, as a list of polylines."""
    end = (start[0] + math.cos(ang) * ln, start[1] + math.sin(ang) * ln)
    seg = jagged(start, end, rng, 0.3, 2)
    out = [seg]
    if depth > 0:
        mid = seg[len(seg) // 2]
        out += branch(mid, ang + rng.choice((-1, 1)) * rng.uniform(0.5, 0.9), ln * 0.55, rng, depth - 1)
    return out


def bolt_path(layout, rng):
    stops = [layout["source"]] + list(layout["nodes"])
    path, forks = [stops[0]], []
    for a, b in zip(stops, stops[1:]):
        seg = jagged(a, b, rng, 0.22)
        path += seg[1:]
        heading = math.atan2(b[1] - a[1], b[0] - a[0])
        for k in (len(seg) // 3, 2 * len(seg) // 3):           # two forks per link
            ang = heading + rng.choice((-1, 1)) * rng.uniform(0.5, 1.1)
            forks += branch(seg[k], ang, rng.uniform(3, 6), rng, 1)
    return path, forks


def px(points):
    return [(x * S, y * S) for x, y in points]


def light_field(layout, rng):
    gx, gy, gr = layout["glow"]
    base = blank()
    p = base.load()
    for y in range(base.height):
        for x in range(base.width):
            dd = math.hypot(x / S - gx, y / S - gy) / gr
            p[x, y] = round(255 * (0.14 + 0.34 * math.exp(-dd * dd * 2.2)))
    blot = Image.new("L", (6, 6))
    blot.putdata([rng.randrange(90, 166) for _ in range(36)])
    blot = blot.resize(base.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
    base = ImageChops.add(base, blot, scale=1.0, offset=-128)

    path, forks = bolt_path(layout, rng)

    # Ambient static: a few sparks.
    amb = blank()
    d = ImageDraw.Draw(amb)
    for _ in range(12):
        x, y = rng.uniform(1, 31) * S, rng.uniform(1, 31) * S
        d.rectangle([x, y, x + S - 1, y + S - 1], fill=rng.randrange(120, 200))
    amb = amb.filter(ImageFilter.GaussianBlur(1.2))

    # Wide bloom around the bolt, forks, nodes and orb.
    bloom = blank()
    d = ImageDraw.Draw(bloom)
    d.line(px(path), fill=120, width=round(S * 3.0), joint="curve")
    for f in forks:
        d.line(px(f), fill=80, width=round(S * 1.6), joint="curve")
    for nx, ny in layout["nodes"]:
        d.ellipse(px([(nx - 2.4, ny - 2.4), (nx + 2.4, ny + 2.4)]), fill=150)
    if layout["orb"]:
        ox, oy, orr = layout["orb"]
        d.ellipse(px([(ox - orr * 1.9, oy - orr * 1.9), (ox + orr * 1.9, oy + orr * 1.9)]), fill=210)
    bloom = bloom.filter(ImageFilter.GaussianBlur(S * 1.6))

    field = ImageChops.screen(ImageChops.screen(base, amb), bloom)

    vig = blank()
    p = vig.load()
    for y in range(vig.height):
        for x in range(vig.width):
            e = max(abs(x / S - 16), abs(y / S - 16)) / 16
            p[x, y] = round(255 * (1 - 0.6 * max(0.0, e - 0.55) / 0.45))
    field = ImageChops.multiply(field, vig)

    # Inner glow: a tighter halo hugging the bolt.
    halo = blank()
    d = ImageDraw.Draw(halo)
    d.line(px(path), fill=150, width=round(S * 2.0), joint="curve")
    for f in forks:
        d.line(px(f), fill=115, width=round(S * 1.1), joint="curve")
    field = ImageChops.lighter(field, halo.filter(ImageFilter.GaussianBlur(S * 0.35)))

    # Bolt core: white-hot main channel, thinner forks.
    core = blank()
    d = ImageDraw.Draw(core)
    d.line(px(path), fill=255, width=round(S * 1.0), joint="curve")
    for f in forks:
        d.line(px(f), fill=240, width=round(S * 0.75), joint="curve")
    field = ImageChops.lighter(field, core)

    # Six chain jumps: four-point flares where the bolt changes direction.
    flare = blank()
    d = ImageDraw.Draw(flare)
    for nx, ny in layout["nodes"]:
        r = 2.4
        d.polygon(px([(nx, ny - r), (nx + 0.5, ny - 0.5), (nx + r, ny), (nx + 0.5, ny + 0.5),
                      (nx, ny + r), (nx - 0.5, ny + 0.5), (nx - r, ny), (nx - 0.5, ny - 0.5)]), fill=255)
    field = ImageChops.lighter(field, flare)

    if layout["orb"]:
        # Charged orb: dark casing ring, bright plasma, white core, crackle arcs.
        ox, oy, orr = layout["orb"]
        orb = blank()
        d = ImageDraw.Draw(orb)
        d.ellipse(px([(ox - orr, oy - orr), (ox + orr, oy + orr)]), fill=70)
        d.ellipse(px([(ox - orr * 0.78, oy - orr * 0.78), (ox + orr * 0.78, oy + orr * 0.78)]), fill=215)
        d.ellipse(px([(ox - orr * 0.42, oy - orr * 0.42), (ox + orr * 0.42, oy + orr * 0.42)]), fill=255)
        mask = blank()
        ImageDraw.Draw(mask).ellipse(px([(ox - orr, oy - orr), (ox + orr, oy + orr)]), fill=255)
        field.paste(orb, mask=mask)
        arcs = blank()
        d = ImageDraw.Draw(arcs)
        for _ in range(6):
            ang = rng.uniform(0, 2 * math.pi)
            a = (ox + math.cos(ang) * orr * 0.8, oy + math.sin(ang) * orr * 0.8)
            b = (ox + math.cos(ang) * orr * 1.9, oy + math.sin(ang) * orr * 1.9)
            d.line(px(jagged(a, b, rng, 0.4, 2)), fill=235, width=round(S * 0.5))
        field = ImageChops.lighter(field, arcs)
    return field


def main():
    icons = []
    fields = {lay: light_field(LAYOUTS[lay], random.Random(NAME + lay)) for lay in LAYOUTS}
    for lay, pal in EXPORTS:
        master = render(fields[lay], PALETTES[pal], in_ramp=True)
        name = NAME + lay + pal
        files = {}
        for s in (32, 64, 128):
            (OUT / str(s)).mkdir(parents=True, exist_ok=True)
            master.resize((s, s), Image.NEAREST).save(OUT / str(s) / f"{name}.png")
            files[str(s)] = f"{s}/{name}.png"
        icons.append({"id": name, "name": name, "files": files})
    path = OUT / "manifest.json"
    manifest = json.loads(path.read_text())
    manifest["icons"] = [i for i in manifest["icons"] if not i["id"].startswith(NAME)] + icons
    manifest["pack"]["generator"] = "src/*_icon.py"
    path.write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
