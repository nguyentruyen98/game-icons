#!/usr/bin/env python3
"""SMG upgrade-card icons: bullets in flight, 32x32 square.

Matches the fantasy-pixel-icons-skills look by process rather than by pixels:
a soft, glowing light field is painted at 8x, gradient-mapped onto one hue
ramp, area-downsampled to 32 px and quantized to ~60 colours with no dither.
Subjects are dark silhouettes with rim light against a bright glow, motion is
told by light streaks, and the edges fall off into a deep vignette.
64/128 are nearest-neighbour upscales of the 32 px master.

Each layout is a composition; each palette is a colour treatment. Output name
is smg-rapid-fire<palette><layout>; the original "burst" layout has an empty
suffix so existing references stay valid.
"""
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[1]
NAME = "smg-rapid-fire"
N = 32
S = 8                      # paint scale
W = N * S
COLORS = 60                # the reference icons use 52-60 colours each
LENGTH, NOSE = 5.0, 2.3    # in half-heights: long casing, pointed projectile

# Gradient maps: light value -> colour.
PALETTES = {
    # Metallic steel: cool gunmetal shadows, neutral mid-greys, faintly warm silver highlights.
    "": [
        (0.00, (8, 10, 16)),
        (0.14, (24, 30, 42)),
        (0.30, (46, 56, 72)),
        (0.48, (82, 93, 110)),
        (0.66, (130, 139, 151)),
        (0.80, (182, 185, 188)),
        (0.92, (228, 228, 224)),
        (1.00, (255, 254, 246)),
    ],
    # Gold: burnt-umber shadows, amber mids, pale-yellow highlights.
    "-gold": [
        (0.00, (22, 8, 4)),
        (0.14, (62, 24, 8)),
        (0.30, (128, 56, 10)),
        (0.48, (198, 108, 14)),
        (0.66, (242, 168, 30)),
        (0.80, (255, 214, 86)),
        (0.92, (255, 242, 180)),
        (1.00, (255, 255, 236)),
    ],
    # Taupe: anchored on #5E5448 across the median light band (0.36-0.50) so it
    # dominates; same warm hue darkens to umber and lifts to cream.
    "-taupe": [
        (0.00, (12, 10, 8)),
        (0.14, (30, 26, 22)),
        (0.26, (58, 51, 43)),
        (0.36, (88, 79, 67)),
        (0.43, (94, 84, 72)),      # #5E5448
        (0.50, (102, 92, 79)),
        (0.66, (146, 134, 116)),
        (0.80, (196, 184, 162)),
        (0.92, (236, 228, 210)),
        (1.00, (255, 251, 238)),
    ],
}


def stream(start, end, sizes, gap=1.6):
    """Rounds queued nose-to-tail along a line, far (small) to near (large)."""
    (x0, y0), (x1, y1) = start, end
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    ang = math.degrees(math.atan2(uy, ux))
    out, pos = [], 0.0
    for h in sizes:
        pos += LENGTH * h
        out.append((x0 + ux * pos, y0 + uy * pos, h, ang))
        pos += gap
    return out


def fan(origin, dist, spec):
    """Rounds radiating from one point: spec = (angle, extra distance, half-height)."""
    ox, oy = origin
    return [(ox + math.cos(math.radians(a)) * (dist + dd), oy + math.sin(math.radians(a)) * (dist + dd), h, a)
            for a, dd, h in spec]


# bullets: (tip x, tip y, half-height, travel angle in degrees; negative = up), drawn
# back to front. streak: speed-line angles. glow: (x, y, radius). muzzle: (x, y, radius) or None.
LAYOUTS = {
    "": {   # burst: four rounds of mixed size, staggered on a diagonal
        "bullets": [(12.5, 6.0, 1.5, -8), (25.0, 7.5, 2.1, -8), (30.0, 15.5, 2.7, -8), (27.5, 24.5, 3.4, -8)],
        "streak": [-8], "glow": (19, 15, 19), "muzzle": None,
    },
    "-fan": {   # spread shot fanning out of a muzzle flash in the lower-left corner
        "bullets": fan((1, 31), 26, [(-78, -1, 1.5), (-16, 0, 1.8), (-60, 2, 2.1), (-36, 3, 2.6)]),
        "streak": [-78, -60, -36, -16], "glow": (10, 22, 20), "muzzle": (1, 31, 4),
    },
    "-stream": {   # rapid-fire stream: rounds queued along one line, growing toward the viewer
        "bullets": stream((-2, 31), (30, 8), [1.0, 1.4, 1.9, 2.5], gap=1.0),
        "streak": [-37], "glow": (17, 17, 19), "muzzle": None,
    },
    "-dive": {   # one hero round diving across the frame, two escorts behind
        "bullets": [(13.0, 26.0, 1.3, -35), (8.0, 15.0, 1.1, -35), (29.5, 6.5, 4.0, -35)],
        "streak": [-35], "glow": (18, 14, 18), "muzzle": None,
    },
    "-hail": {   # barrage: many small rounds at one angle
        "bullets": [(9, 6, 1.0, -18), (21, 4, 1.2, -18), (31, 9, 1.4, -18), (15, 13, 1.3, -18),
                    (27, 17, 1.7, -18), (11, 23, 1.5, -18), (22, 26, 1.9, -18), (31, 26, 1.2, -18)],
        "streak": [-18], "glow": (17, 16, 20), "muzzle": None,
    },
}

# Palettes sharpened in light space; earlier palettes keep their approved output.
IN_RAMP = {"-taupe"}
# (palette, layout) pairs to export.
EXPORTS = [("", ""), ("-gold", "")] + [("-gold", k) for k in LAYOUTS if k] + [("-taupe", ""), ("-taupe", "-fan")]


def gmap(stops, v):
    v = max(0.0, min(1.0, v))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if v <= b:
            t = (v - a) / (b - a)
            return tuple(round(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))
    return stops[-1][1]


def to_world(tx, ty, ang, lx, ly):
    """Bullet-local (x along travel, y across, tip at origin) -> canvas pixels."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return ((tx + lx * c - ly * s) * S, (ty + lx * s + ly * c) * S)


def bullet_outline(h, inset=0.0, dy=0.0, dx=0.0):
    length, nose = LENGTH * h, NOSE * h
    hh = h - inset
    top = [(-length + inset + dx, -hh + dy)]
    for i in range(13):
        t = i / 12
        top.append((-nose + nose * t + dx - inset, -hh * (1 - t) ** 0.6 + dy))   # pointed ogive
    bottom = [(x, 2 * dy - y) for x, y in reversed(top)]
    return top + bottom


def blank():
    return Image.new("L", (W, W), 0)


def light_field(layout, rng):
    bullets = layout["bullets"]
    gx, gy, gr = layout["glow"]
    # Radial glow behind the subject.
    base = blank()
    px = base.load()
    for y in range(W):
        for x in range(W):
            d = math.hypot(x / S - gx, y / S - gy) / gr
            px[x, y] = round(255 * (0.36 + 0.56 * math.exp(-d * d * 2.2)))
    # Painterly blotches: coarse noise, smoothly enlarged.
    blot = Image.new("L", (6, 6))
    blot.putdata([rng.randrange(90, 166) for _ in range(36)])
    blot = blot.resize((W, W), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
    base = ImageChops.add(base, blot, scale=1.0, offset=-128)

    # Speed streaks along the travel direction(s).
    streak = blank()
    d = ImageDraw.Draw(streak)
    angles = layout["streak"]
    for _ in range(48):
        ang = angles[0] if len(angles) == 1 else rng.choice(angles) + rng.uniform(-3, 3)
        if layout["muzzle"]:                         # radial streaks start near the muzzle
            mx, my, _ = layout["muzzle"]
            r0 = rng.uniform(2, 22)
            sx, sy = mx + math.cos(math.radians(ang)) * r0, my + math.sin(math.radians(ang)) * r0
        else:
            sx, sy = rng.uniform(-6, 30), rng.uniform(-2, 36)
        d.line([to_world(sx, sy, ang, 0, 0), to_world(sx, sy, ang, rng.uniform(3, 14), 0)],
               fill=rng.randrange(50, 160), width=rng.randrange(S // 2, S + 3))
    # Sparks: single art-pixel flecks of hot light.
    for _ in range(16):
        x, y = rng.uniform(4, 31) * S, rng.uniform(1, 31) * S
        d.rectangle([x, y, x + S - 1, y + S - 1], fill=rng.randrange(150, 230))
    streak = streak.filter(ImageFilter.GaussianBlur(1.5))

    # Tracer trails: tapered, white-hot at the casing, scaled with the round.
    trail = blank()
    d = ImageDraw.Draw(trail)
    for tx, ty, h, ang in bullets:
        tail = -LENGTH * h
        tail_len = 7 + 4 * h
        steps = 24
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            w0, w1 = h * (0.2 + 0.6 * t0), h * (0.2 + 0.6 * t1)
            x0, x1 = tail - tail_len * (1 - t0), tail - tail_len * (1 - t1)
            pts = [to_world(tx, ty, ang, x0, -w0), to_world(tx, ty, ang, x1, -w1),
                   to_world(tx, ty, ang, x1, w1), to_world(tx, ty, ang, x0, w0)]
            d.polygon(pts, fill=round(255 * (0.15 + 0.85 * t1 ** 1.5)))
    if layout["muzzle"]:                             # muzzle flash bloom
        mx, my, mr = layout["muzzle"]
        d.ellipse([(mx - mr) * S, (my - mr) * S, (mx + mr) * S, (my + mr) * S], fill=235)
    trail = trail.filter(ImageFilter.GaussianBlur(S * 0.3))

    field = ImageChops.screen(ImageChops.screen(base, streak), trail)

    # Square vignette.
    vig = blank()
    px = vig.load()
    for y in range(W):
        for x in range(W):
            e = max(abs(x / S - 16), abs(y / S - 16)) / 16
            px[x, y] = round(255 * (1 - 0.6 * max(0.0, e - 0.55) / 0.45))
    field = ImageChops.multiply(field, vig)

    # Bullets: rim-lit silhouettes. Full shape = rim, inset+shifted shape = dark body.
    hmax = max(b[2] for b in bullets)
    hmin = min(b[2] for b in bullets)
    for tx, ty, h, ang in bullets:
        depth = (hmax - h) / (hmax - hmin) if hmax > hmin else 0.0   # 0 front -> 1 far

        def poly(points):
            img = blank()
            ImageDraw.Draw(img).polygon([to_world(tx, ty, ang, x, y) for x, y in points], fill=255)
            return img

        rim = poly(bullet_outline(h))
        body = ImageChops.multiply(poly(bullet_outline(h, inset=0.45, dy=0.85, dx=-0.8)), rim)
        upper = ImageChops.multiply(poly(bullet_outline(h * 0.55, dy=-h * 0.25, dx=-0.6)), body)
        spec = ImageChops.multiply(poly(bullet_outline(h * 0.3, dy=-h * 0.3, dx=-1.0)), body)
        field.paste(round(255 * (0.97 - 0.12 * depth)), mask=rim)
        field.paste(round(255 * (0.10 + 0.14 * depth)), mask=body)
        field.paste(round(255 * (0.40 + 0.08 * depth)), mask=upper)
        field.paste(round(255 * (0.93 - 0.15 * depth)), mask=spec)   # chrome specular
    return field


def render(field, stops, in_ramp=False):
    lut = [gmap(stops, i / 255) for i in range(256)]
    if in_ramp:
        # Sharpen the light values, then colour: every pixel stays on the ramp
        # (sharpening RGB clips to pure #000/#fff, outside the palette).
        light = field.resize((N, N), Image.BOX)
        light = light.filter(ImageFilter.UnsharpMask(radius=1, percent=110, threshold=0))
        small = Image.merge("RGB", [light.point([c[k] for c in lut]) for k in range(3)])
    else:
        rgb = Image.merge("RGB", [field.point([c[k] for c in lut]) for k in range(3)])
        small = rgb.resize((N, N), Image.BOX)
        small = small.filter(ImageFilter.UnsharpMask(radius=1, percent=110, threshold=0))   # crisp pixel grain
    small = small.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return small.convert("RGBA")


def main():
    fields = {k: light_field(v, random.Random(NAME)) for k, v in LAYOUTS.items()}
    icons = []
    for pal, lay in EXPORTS:
        master = render(fields[lay], PALETTES[pal], in_ramp=pal in IN_RAMP)
        name = NAME + pal + lay
        files = {}
        for s in (32, 64, 128):
            (OUT / str(s)).mkdir(parents=True, exist_ok=True)
            master.resize((s, s), Image.NEAREST).save(OUT / str(s) / f"{name}.png")
            files[str(s)] = f"{s}/{name}.png"
        icons.append({"id": name, "name": name, "files": files})
    # Merge: other generators (e.g. sniper_icon.py) own their own entries.
    path = OUT / "manifest.json"
    others = []
    if path.exists():
        others = [i for i in json.loads(path.read_text())["icons"] if not i["id"].startswith(NAME)]
    path.write_text(json.dumps({
        "pack": {"title": "Custom sci-fi upgrade icons", "sizes": [32, 64, 128], "shape": "square",
                 "style_reference": "fantasy-pixel-icons-skills-free-v003 (style only, no pixels copied)",
                 "generator": "src/*_icon.py"},
        "icons": icons + others,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
