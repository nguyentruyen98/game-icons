#!/usr/bin/env python3
"""Acid-gun upgrade icons: three cylindrical glass acid vials, both ends capped
with metal, launched together. 32x32 square.

Style follows the acid/poison icons of the reference packs
(alchemy:acidic-vial, alchemy:spirit-vial, elements:blight-smite):
- a dark, desaturated teal field; light is concentrated on the subject;
- one ramp that shifts hue with value: teal-blue shadows -> acid yellow-green highlights;
- a second, steel ramp for the metal caps;
- translucent glass with lit edges, acid filling the lower part, curling fumes.

Same process as smg_icon.py (soft light field at 8x, gradient map, area
downsample, ~60 colours), except that caps are coloured from the metal ramp.
"""
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smg_icon import COLORS, N, OUT, S, blank, gmap  # noqa: E402

NAME = "acid-vial"

# Hue shifts with value like the reference: teal shadows, green mids, acid-lime lights.
ACID = [
    (0.00, (6, 22, 24)),
    (0.14, (14, 44, 46)),
    (0.28, (30, 72, 70)),
    (0.40, (52, 108, 92)),
    (0.52, (66, 150, 104)),
    (0.66, (92, 196, 118)),
    (0.80, (150, 232, 140)),
    (0.92, (206, 250, 186)),
    (1.00, (236, 255, 222)),
]
# Cool steel for the metal caps: slightly teal-tinted greys so they sit in the
# scene, running up to a near-white specular.
METAL = [
    (0.00, (10, 14, 16)),
    (0.20, (36, 44, 48)),
    (0.40, (72, 84, 88)),
    (0.60, (122, 136, 138)),
    (0.80, (178, 190, 190)),
    (1.00, (236, 244, 242)),
]

VIAL_LEN = 7.0     # total length in radii
CAP_LEN = 1.7      # each metal cap, in radii
BG = 0.3           # far vials fade toward this background value


def fan(origin, spec):
    """spec = (angle, distance to vial centre, radius); the vial points along its angle."""
    ox, oy = origin
    return [(ox + math.cos(math.radians(a)) * dist, oy + math.sin(math.radians(a)) * dist, r, a, a)
            for a, dist, r in spec]


# vials: (centre x, centre y, radius, axis angle, travel angle), drawn back to front.
# Sizes differ ~2x (far 1.6 -> near 3.2) to show perspective; smaller = farther.
# glow: (x, y, radius). splash: (x, y, radius) or None.
LAYOUTS = {
    "-volley": {   # three vials flying in formation on a diagonal
        "vials": [(26, 5, 1.6, -30, -30), (13, 10, 2.2, -30, -30), (11, 24, 3.2, -30, -30)],
        "glow": (16, 15, 18), "splash": None,
    },
    "-fan": {   # three vials spreading out of a splash at the lower-left corner
        "vials": fan((1, 31), [(-73, 17, 1.6), (-14, 18, 2.2), (-44, 18, 3.2)]),
        "glow": (11, 21, 19), "splash": (2, 30, 4),
    },
    "-tumble": {   # three vials spinning end over end while flying right
        "vials": [(25, 7, 1.6, -35, -18), (8, 11, 2.2, -70, -18), (17, 24, 3.2, 18, -18)],
        "glow": (16, 16, 18), "splash": None,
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


def draw_vial(field, caps, cx, cy, r, ang, rng, depth=0.0):
    def tone(v):
        """Aerial perspective: far vials (depth -> 1) fade toward the background."""
        return round(255 * (v + (BG - v) * 0.3 * depth))

    half = VIAL_LEN * r / 2
    cap = CAP_LEN * r
    gx0, gx1 = -half + cap, half - cap                       # glass section
    surface = -r * 0.15                                      # acid level, lower ~55 % is liquid
    # Translucent glass: brighten what is behind it rather than painting over it.
    glass = mask(rect(cx, cy, ang, gx0, gx1, -r, r))
    lift = round(255 * 0.12 * (1 - depth))
    field.paste(ImageChops.add(field, Image.new("L", field.size, lift)), mask=glass)
    liquid = mask(rect(cx, cy, ang, gx0 + 0.3, gx1 - 0.3, surface, r - 0.45))
    field.paste(tone(0.72), mask=liquid)
    field.paste(tone(0.84), mask=mask(rect(cx, cy, ang, gx0 + 0.5, gx1 - 0.5, surface + 0.5, surface + 0.5 + r * 0.35)))
    field.paste(tone(0.88), mask=mask(rect(cx, cy, ang, gx0 + 0.3, gx1 - 0.3, surface - 0.2, surface + 0.25)))
    bub = blank()
    d = ImageDraw.Draw(bub)
    for _ in range(3):                                       # bubbles rising in the acid
        bx, by = local(cx, cy, ang, rng.uniform(gx0 + 0.8, gx1 - 0.8), rng.uniform(surface + 0.4, r - 0.8))
        br = rng.uniform(0.3, 0.5)
        d.ellipse(px([(bx - br, by - br), (bx + br, by + br)]), fill=255)
    field.paste(tone(0.92), mask=ImageChops.multiply(bub, liquid))
    # Lit glass edges: a bright upper edge and a dimmer lower edge.
    field.paste(tone(0.9), mask=mask(rect(cx, cy, ang, gx0, gx1, -r, -r + 0.5)))
    field.paste(tone(0.62), mask=mask(rect(cx, cy, ang, gx0, gx1, r - 0.5, r)))
    # Steel caps at both ends, slightly wider than the glass; coloured from METAL later.
    cr = r * 1.22
    for sign in (-1, 1):
        x_in, x_out = sign * (half - cap), sign * half
        lo, hi = min(x_in, x_out), max(x_in, x_out)
        full = mask(rect(cx, cy, ang, lo, hi, -cr, cr))
        # Polished metal reads through hard value steps: a bright specular band
        # right above a dark band, a mid body and a faint reflected light below.
        hl = max(0.5, r * 0.3)
        field.paste(tone(0.5), mask=full)
        field.paste(tone(0.95), mask=mask(rect(cx, cy, ang, lo + 0.2, hi - 0.2, -cr + 0.25, -cr + 0.25 + hl)))
        field.paste(tone(0.26), mask=mask(rect(cx, cy, ang, lo, hi, -cr + 0.25 + hl, -cr + 0.25 + hl * 1.8)))
        field.paste(tone(0.2), mask=mask(rect(cx, cy, ang, lo, hi, cr - 0.9, cr - 0.35)))
        field.paste(tone(0.55), mask=mask(rect(cx, cy, ang, lo + 0.2, hi - 0.2, cr - 0.35, cr)))
        seam_x = x_in + sign * cap * 0.4
        field.paste(tone(0.16), mask=mask(rect(cx, cy, ang, seam_x - 0.3, seam_x + 0.3, -cr, cr)))
        caps.paste(255, mask=full)


def fume(d, cx, cy, heading, r, rng, value, width):
    """A curling wisp of acid vapour drifting back and up from a vial."""
    ln = 8 + 3 * r
    phase, amp = rng.uniform(0, 2 * math.pi), rng.uniform(0.6, 1.2) * r * 0.6
    start = -VIAL_LEN * r / 2 + rng.uniform(0, r)
    pts = []
    for i in range(25):
        t = i / 24
        x, y = local(cx, cy, heading, start - ln * t, amp * math.sin(phase + t * 7.5))
        pts.append((x, y - t * t * 3.5))                    # vapour rises as it trails
    d.line(px(pts), fill=value, width=width, joint="curve")


def light_field(layout, rng):
    gx, gy, gr = layout["glow"]
    base = blank()
    p = base.load()
    for y in range(base.height):
        for x in range(base.width):
            dd = math.hypot(x / S - gx, y / S - gy) / gr
            p[x, y] = round(255 * (0.24 + 0.3 * math.exp(-dd * dd * 2.2)))
    blot = Image.new("L", (6, 6))
    blot.putdata([rng.randrange(90, 166) for _ in range(36)])
    blot = blot.resize(base.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
    base = ImageChops.add(base, blot, scale=1.0, offset=-128)

    # Faint motion streaks and a few acid droplets.
    streak = blank()
    d = ImageDraw.Draw(streak)
    heading = layout["vials"][-1][4]
    for _ in range(14):
        sx, sy = rng.uniform(-4, 30), rng.uniform(0, 34)
        d.line(px([local(sx, sy, heading, 0, 0), local(sx, sy, heading, rng.uniform(3, 9), 0)]),
               fill=rng.randrange(40, 90), width=S // 2)
    for _ in range(7):
        x, y = rng.uniform(3, 30), rng.uniform(3, 30)
        br = rng.uniform(0.4, 0.7)
        d.ellipse(px([(x - br, y - br), (x + br, y + br)]), fill=rng.randrange(150, 210))
    streak = streak.filter(ImageFilter.GaussianBlur(1.5))

    # Fumes: soft wide wisps with a brighter thin core, curling behind each vial.
    soft, core = blank(), blank()
    ds, dc = ImageDraw.Draw(soft), ImageDraw.Draw(core)
    for cx, cy, r, ang, hd in layout["vials"]:
        for _ in range(2):
            state = rng.getstate()
            fume(ds, cx, cy, hd, r, rng, 175, round(S * (0.6 + 0.35 * r)))
            rng.setstate(state)
            fume(dc, cx, cy, hd, r, rng, 215, round(S * 0.5))
        gl = VIAL_LEN * r / 2
        ds.polygon(px(rect(cx, cy, ang, -gl, gl, -r - 1.2, r + 1.2)), fill=115)   # glow around the vial
    if layout["splash"]:
        sx, sy, sr = layout["splash"]
        ds.ellipse(px([(sx - sr, sy - sr), (sx + sr, sy + sr)]), fill=200)
    soft = soft.filter(ImageFilter.GaussianBlur(S * 0.9))
    core = core.filter(ImageFilter.GaussianBlur(S * 0.25))

    field = ImageChops.screen(ImageChops.screen(ImageChops.screen(base, streak), soft), core)

    vig = blank()
    p = vig.load()
    for y in range(vig.height):
        for x in range(vig.width):
            e = max(abs(x / S - 16), abs(y / S - 16)) / 16
            p[x, y] = round(255 * (1 - 0.6 * max(0.0, e - 0.55) / 0.45))
    field = ImageChops.multiply(field, vig)

    caps = blank()
    rmax = max(v[2] for v in layout["vials"])
    rmin = min(v[2] for v in layout["vials"])
    for cx, cy, r, ang, _ in layout["vials"]:
        draw_vial(field, caps, cx, cy, r, ang, rng, depth=(rmax - r) / (rmax - rmin))
    return field, caps


def render(field, caps):
    """Sharpen in light space, colour glass/acid from ACID and caps from METAL, quantize."""
    light = field.resize((N, N), Image.BOX).filter(ImageFilter.UnsharpMask(radius=1, percent=110, threshold=0))

    def colour(stops):
        lut = [gmap(stops, i / 255) for i in range(256)]
        return Image.merge("RGB", [light.point([c[k] for c in lut]) for k in range(3)])

    out = Image.composite(colour(METAL), colour(ACID), caps.resize((N, N), Image.BOX))
    out = out.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return out.convert("RGBA")


def main():
    icons = []
    for lay in EXPORTS:
        master = render(*light_field(LAYOUTS[lay], random.Random(NAME + lay)))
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
