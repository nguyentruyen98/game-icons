#!/usr/bin/env python3
"""Acid-gun upgrade icons: three cylindrical glass acid vials, both ends capped
with metal, launched together. 32x32 square, green dominant.

Same process as smg_icon.py (soft light field at 8x, gradient map, area
downsample, ~60 colours). Unlike the bullets, the vials glow: bright acid
inside a thin glass wall, with dark rim-lit metal caps for contrast.
"""
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smg_icon import OUT, S, blank, render  # noqa: E402

NAME = "acid-vial"

# Toxic green: near-black green shadows, saturated mids, pale lime highlights
# that stop short of white so the icon does not glare.
GREEN = [
    (0.00, (6, 18, 8)),
    (0.14, (14, 44, 18)),
    (0.28, (28, 88, 30)),
    (0.42, (56, 138, 40)),
    (0.56, (98, 186, 52)),
    (0.70, (150, 222, 80)),
    (0.84, (206, 246, 150)),
    (1.00, (240, 255, 214)),
]

VIAL_LEN = 7.0     # total length in radii
CAP_LEN = 1.7      # each metal cap, in radii


def fan(origin, spec):
    """spec = (angle, distance to vial centre, radius); the vial points along its angle."""
    ox, oy = origin
    return [(ox + math.cos(math.radians(a)) * dist, oy + math.sin(math.radians(a)) * dist, r, a, a)
            for a, dist, r in spec]


# vials: (centre x, centre y, radius, axis angle, travel angle), drawn back to front.
# Sizes differ ~2x (far 1.6 -> near 3.2) to show perspective; smaller = farther.
# streak: speed-line angles. glow: (x, y, radius). muzzle: (x, y, radius) or None.
LAYOUTS = {
    "-volley": {   # three vials flying in formation on a diagonal
        "vials": [(26, 5, 1.6, -30, -30), (13, 10, 2.2, -30, -30), (11, 24, 3.2, -30, -30)],
        "streak": [-30], "glow": (16, 15, 18), "muzzle": None,
    },
    "-fan": {   # three vials spreading out of a splash at the lower-left corner
        "vials": fan((1, 31), [(-73, 17, 1.6), (-14, 18, 2.2), (-44, 18, 3.2)]),
        "streak": [-72, -43, -14], "glow": (11, 21, 19), "muzzle": (2, 30, 5),
    },
    "-tumble": {   # three vials spinning end over end while flying right
        "vials": [(25, 7, 1.6, -35, -18), (8, 11, 2.2, -70, -18), (17, 24, 3.2, 18, -18)],
        "streak": [-18], "glow": (16, 16, 18), "muzzle": None,
    },
}
EXPORTS = list(LAYOUTS)


def px(points):
    return [(x * S, y * S) for x, y in points]


def local(cx, cy, ang, lx, ly):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return (cx + lx * c - ly * s, cy + lx * s + ly * c)


def rect(cx, cy, ang, x0, x1, y0, y1):
    return [local(cx, cy, ang, x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def mask(poly):
    img = blank()
    ImageDraw.Draw(img).polygon(px(poly), fill=255)
    return img


def draw_vial(field, cx, cy, r, ang, rng, depth=0.0):
    def tone(v):
        """Aerial perspective: far vials (depth -> 1) lose contrast toward the mid-tone."""
        return round(255 * (v + (0.5 - v) * 0.2 * depth))

    half = VIAL_LEN * r / 2
    cap = CAP_LEN * r
    gx0, gx1 = -half + cap, half - cap                       # glass section
    # Glass tube: thin wall, bright acid inside, a hot core band and a specular line.
    wall = mask(rect(cx, cy, ang, gx0, gx1, -r, r))
    acid = mask(rect(cx, cy, ang, gx0 + 0.45, gx1 - 0.45, -r + 0.6, r - 0.6))
    core = mask(rect(cx, cy, ang, gx0 + 0.4, gx1 - 0.4, -r * 0.25, r * 0.3))
    spec = mask(rect(cx, cy, ang, gx0 + 0.6, gx1 - 0.8, -r + 0.6, -r + 0.6 + max(0.5, r * 0.22)))
    field.paste(tone(0.24), mask=wall)       # dark glass edge outlines the tube
    field.paste(tone(0.78), mask=acid)
    field.paste(tone(0.9), mask=core)
    bub = blank()
    d = ImageDraw.Draw(bub)
    for _ in range(3):                                       # bubbles in the acid
        bx, by = local(cx, cy, ang, rng.uniform(gx0 + 0.8, gx1 - 0.8), rng.uniform(-r * 0.45, r * 0.45))
        br = rng.uniform(0.3, 0.5)
        d.ellipse(px([(bx - br, by - br), (bx + br, by + br)]), fill=255)
    field.paste(tone(0.62), mask=ImageChops.multiply(bub, acid))
    field.paste(tone(1.0), mask=spec)
    # Metal caps at both ends: slightly wider than the glass, dark with a lit edge and a seam.
    for sign in (-1, 1):
        x_in, x_out = sign * (half - cap), sign * half
        lo, hi = min(x_in, x_out), max(x_in, x_out)
        full = mask(rect(cx, cy, ang, lo, hi, -r * 1.22, r * 1.22))
        body = ImageChops.multiply(mask(rect(cx, cy, ang, lo + 0.35, hi - 0.35, -r * 1.22 + 0.55, r * 1.22 - 0.35)), full)
        seam_x = x_in + sign * cap * 0.4
        seam = mask(rect(cx, cy, ang, seam_x - 0.3, seam_x + 0.3, -r * 1.22, r * 1.22))
        shine = mask(rect(cx, cy, ang, lo + 0.4, hi - 0.4, -r * 1.22 + 0.55, -r * 1.22 + 0.55 + max(0.55, r * 0.28)))
        field.paste(tone(0.7), mask=full)
        field.paste(tone(0.12), mask=body)
        field.paste(tone(0.06), mask=ImageChops.multiply(seam, body))
        field.paste(tone(0.66), mask=ImageChops.multiply(shine, body))


def light_field(layout, rng):
    gx, gy, gr = layout["glow"]
    base = blank()
    p = base.load()
    for y in range(base.height):
        for x in range(base.width):
            dd = math.hypot(x / S - gx, y / S - gy) / gr
            p[x, y] = round(255 * (0.26 + 0.5 * math.exp(-dd * dd * 2.2)))
    blot = Image.new("L", (6, 6))
    blot.putdata([rng.randrange(90, 166) for _ in range(36)])
    blot = blot.resize(base.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
    base = ImageChops.add(base, blot, scale=1.0, offset=-128)

    # Speed streaks along the travel direction(s).
    streak = blank()
    d = ImageDraw.Draw(streak)
    angles = layout["streak"]
    for _ in range(40):
        ang = angles[0] if len(angles) == 1 else rng.choice(angles) + rng.uniform(-3, 3)
        if layout["muzzle"]:
            mx, my, _ = layout["muzzle"]
            r0 = rng.uniform(2, 22)
            sx, sy = mx + math.cos(math.radians(ang)) * r0, my + math.sin(math.radians(ang)) * r0
        else:
            sx, sy = rng.uniform(-6, 30), rng.uniform(-2, 36)
        d.line(px([local(sx, sy, ang, 0, 0), local(sx, sy, ang, rng.uniform(3, 12), 0)]),
               fill=rng.randrange(50, 140), width=rng.randrange(S // 2, S + 2))
    for _ in range(12):
        x, y = rng.uniform(3, 31) * S, rng.uniform(1, 31) * S
        d.rectangle([x, y, x + S - 1, y + S - 1], fill=rng.randrange(140, 210))
    streak = streak.filter(ImageFilter.GaussianBlur(1.5))

    # Acid vapour trails and leaking droplets behind each vial, plus a glow around it.
    trail = blank()
    d = ImageDraw.Draw(trail)
    for cx, cy, r, ang, heading in layout["vials"]:
        tail = -VIAL_LEN * r / 2
        ln = 7 + 3 * r
        steps = 20
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            w0, w1 = r * (0.3 + 0.6 * t0), r * (0.3 + 0.6 * t1)
            x0, x1 = tail - ln * (1 - t0), tail - ln * (1 - t1)
            d.polygon(px([local(cx, cy, heading, x0, -w0), local(cx, cy, heading, x1, -w1),
                          local(cx, cy, heading, x1, w1), local(cx, cy, heading, x0, w0)]),
                      fill=round(255 * (0.1 + 0.6 * t1 ** 1.5)))
        for _ in range(4):
            dx = tail - rng.uniform(1.5, ln * 0.8)
            bx, by = local(cx, cy, heading, dx, rng.uniform(-r, r))
            br = rng.uniform(0.45, 0.9)
            d.ellipse(px([(bx - br, by - br), (bx + br, by + br)]), fill=210)
        gl = VIAL_LEN * r / 2 + 1.5
        d.polygon(px(rect(cx, cy, ang, -gl, gl, -r - 1.6, r + 1.6)), fill=105)
    if layout["muzzle"]:
        mx, my, mr = layout["muzzle"]
        d.ellipse(px([(mx - mr, my - mr), (mx + mr, my + mr)]), fill=220)
    trail = trail.filter(ImageFilter.GaussianBlur(S * 0.5))

    field = ImageChops.screen(ImageChops.screen(base, streak), trail)

    vig = blank()
    p = vig.load()
    for y in range(vig.height):
        for x in range(vig.width):
            e = max(abs(x / S - 16), abs(y / S - 16)) / 16
            p[x, y] = round(255 * (1 - 0.6 * max(0.0, e - 0.55) / 0.45))
    field = ImageChops.multiply(field, vig)

    rmax = max(v[2] for v in layout["vials"])
    rmin = min(v[2] for v in layout["vials"])
    for cx, cy, r, ang, _ in layout["vials"]:
        draw_vial(field, cx, cy, r, ang, rng, depth=(rmax - r) / (rmax - rmin))
    return field


def main():
    icons = []
    for lay in EXPORTS:
        field = light_field(LAYOUTS[lay], random.Random(NAME + lay))
        master = render(field, GREEN, in_ramp=True)
        name = NAME + lay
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
