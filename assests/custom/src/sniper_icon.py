#!/usr/bin/env python3
"""Sniper upgrade-card icons: one long precise round, 32x32 square.

Same process and palettes as smg_icon.py (soft light field at 8x, gradient
map, area downsample, ~60 colours); the sniper round is longer and slimmer,
travels alone, and is sold by a supersonic shock cone or a scope reticle.
"""
import json
import math
import random
import sys
from pathlib import Path

from PIL import ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smg_icon import IN_RAMP, OUT, PALETTES, S, blank, render, to_world  # noqa: E402

NAME = "sniper"
RETICLE_SHADE = 0.6       # reticle keeps 60% of the light behind it
LENGTH, NOSE = 8.0, 3.4    # in half-heights: long magnum casing, long pointed projectile


def outline(h, inset=0.0, dy=0.0, dx=0.0):
    length, nose = LENGTH * h, NOSE * h
    hh = h - inset
    top = [(-length + inset + dx, -hh + dy)]
    for i in range(13):
        t = i / 12
        top.append((-nose + nose * t + dx - inset, -hh * (1 - t) ** 0.6 + dy))   # pointed ogive
    bottom = [(x, 2 * dy - y) for x, y in reversed(top)]
    return top + bottom


def BODY(h):
    return outline(h, inset=0.45, dy=0.85, dx=-0.8)


def centred(cx, cy, h, ang):
    """Tip position that puts the visual centre of a round at (cx, cy).

    Uses the area centroid of the dark body (not the length midpoint): the
    tapered nose and the rim-lit top shift the visible mass toward the tail.
    """
    pts = BODY(h)
    area = mx = my = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        k = x0 * y1 - x1 * y0
        area += k
        mx += (x0 + x1) * k
        my += (y0 + y1) * k
    mx, my = mx / (3 * area), my / (3 * area)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return (cx - (mx * c - my * s), cy - (mx * s + my * c), h, ang)


# bullet: (tip x, tip y, half-height, angle). cone: shock-cone half-angle in degrees or None.
# reticle: (x, y, radius) or None. glow: (x, y, radius). trail: trail length in art px.
LAYOUTS = {
    "-shot": {   # a single round across the frame with a supersonic shock cone
        # The visible body of the round sits on the reticle centre (16, 16), and
        # -45 deg runs it parallel to the square's diagonal.
        "bullet": centred(16, 16, 2.5, -45), "cone": 28, "reticle": (16, 16, 12.5),
        "glow": (16, 16, 18), "trail": 30,
    },
    "-scope": {  # the round passing through the centre of a duplex reticle
        "bullet": (24.5, 13.0, 1.7, -20), "cone": None, "reticle": (16, 16, 12.5),
        "glow": (16, 16, 17), "trail": 26,
    },
    "-closeup": {   # macro shot: one big round filling the frame
        "bullet": (29.5, 16.5, 3.2, -6), "cone": None, "reticle": (16, 16, 12.5),
        "glow": (17, 15, 19), "trail": 20,
    },
}
EXPORTS = [("-gold", k) for k in LAYOUTS]


def light_field(layout, rng):
    tx, ty, h, ang = layout["bullet"]
    gx, gy, gr = layout["glow"]
    base = blank()
    px = base.load()
    for y in range(base.height):
        for x in range(base.width):
            d = math.hypot(x / S - gx, y / S - gy) / gr
            px[x, y] = round(255 * (0.36 + 0.56 * math.exp(-d * d * 2.2)))
    blot = blank().resize((6, 6))
    blot.putdata([rng.randrange(90, 166) for _ in range(36)])
    blot = blot.resize(base.size).filter(ImageFilter.GaussianBlur(10))
    base = ImageChops.add(base, blot, scale=1.0, offset=-128)

    # Speed streaks parallel to the shot, fewer than the SMG: one clean line of fire.
    streak = blank()
    d = ImageDraw.Draw(streak)
    for _ in range(30):
        sx, sy = rng.uniform(-6, 30), rng.uniform(-6, 38)
        d.line([to_world(sx, sy, ang, 0, 0), to_world(sx, sy, ang, rng.uniform(4, 16), 0)],
               fill=rng.randrange(40, 130), width=rng.randrange(S // 2, S + 2))
    for _ in range(10):
        x, y = rng.uniform(3, 31) * S, rng.uniform(1, 31) * S
        d.rectangle([x, y, x + S - 1, y + S - 1], fill=rng.randrange(140, 220))
    streak = streak.filter(ImageFilter.GaussianBlur(1.5))

    # Long, thin tracer: the signature of a high-velocity round.
    trail = blank()
    d = ImageDraw.Draw(trail)
    tail, tail_len, steps = -LENGTH * h, layout["trail"], 32
    for i in range(steps):
        t0, t1 = i / steps, (i + 1) / steps
        w0, w1 = h * (0.12 + 0.5 * t0), h * (0.12 + 0.5 * t1)
        x0, x1 = tail - tail_len * (1 - t0), tail - tail_len * (1 - t1)
        d.polygon([to_world(tx, ty, ang, x0, -w0), to_world(tx, ty, ang, x1, -w1),
                   to_world(tx, ty, ang, x1, w1), to_world(tx, ty, ang, x0, w0)],
                  fill=round(255 * (0.2 + 0.8 * t1 ** 1.3)))
    # Shock cone: two bright lines swept back from the nose, plus a fainter echo.
    if layout["cone"]:
        for back, val in ((0.0, 235), (NOSE * h * 1.6, 140)):
            for side in (-1, 1):
                a = math.radians(layout["cone"])
                ln = 6 + 2.2 * h
                p0 = to_world(tx, ty, ang, -back, 0)
                p1 = to_world(tx, ty, ang, -back - ln * math.cos(a), side * ln * math.sin(a))
                d.line([p0, p1], fill=val, width=round(S * 0.9))
    trail = trail.filter(ImageFilter.GaussianBlur(S * 0.3))

    field = ImageChops.screen(ImageChops.screen(base, streak), trail)

    vig = blank()
    px = vig.load()
    for y in range(vig.height):
        for x in range(vig.width):
            e = max(abs(x / S - 16), abs(y / S - 16)) / 16
            px[x, y] = round(255 * (1 - 0.6 * max(0.0, e - 0.55) / 0.45))
    field = ImageChops.multiply(field, vig)

    # Duplex reticle: thin ring, outer posts, thin inner cross. It darkens what is
    # behind it instead of painting solid ink, so it stays secondary to the round.
    if layout["reticle"]:
        rx, ry, rr = layout["reticle"]
        ret = blank()
        d = ImageDraw.Draw(ret)
        d.ellipse([(rx - rr) * S, (ry - rr) * S, (rx + rr) * S, (ry + rr) * S], outline=255, width=round(S * 0.8))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.line([((rx + dx * rr * 0.55) * S, (ry + dy * rr * 0.55) * S), ((rx + dx * rr) * S, (ry + dy * rr) * S)],
                   fill=255, width=round(S * 1.4))
            d.line([((rx + dx * 2.2) * S, (ry + dy * 2.2) * S), ((rx + dx * rr * 0.55) * S, (ry + dy * rr * 0.55) * S)],
                   fill=255, width=round(S * 0.6))
        field = ImageChops.composite(field.point(lambda v: round(v * RETICLE_SHADE)), field, ret)

    def poly(points):
        img = blank()
        ImageDraw.Draw(img).polygon([to_world(tx, ty, ang, x, y) for x, y in points], fill=255)
        return img

    rim = poly(outline(h))
    body = ImageChops.multiply(poly(BODY(h)), rim)
    upper = ImageChops.multiply(poly(outline(h * 0.55, dy=-h * 0.25, dx=-0.6)), body)
    spec = ImageChops.multiply(poly(outline(h * 0.3, dy=-h * 0.3, dx=-1.0)), body)
    field.paste(round(255 * 0.97), mask=rim)
    field.paste(round(255 * 0.10), mask=body)
    field.paste(round(255 * 0.40), mask=upper)
    field.paste(round(255 * 0.93), mask=spec)   # chrome specular
    return field


def main():
    from PIL import Image
    icons = []
    for pal, lay in EXPORTS:
        field = light_field(LAYOUTS[lay], random.Random(NAME + lay))
        master = render(field, PALETTES[pal], in_ramp=pal in IN_RAMP)
        name = NAME + pal + lay
        files = {}
        for s in (32, 64, 128):
            (OUT / str(s)).mkdir(parents=True, exist_ok=True)
            master.resize((s, s), Image.NEAREST).save(OUT / str(s) / f"{name}.png")
            files[str(s)] = f"{s}/{name}.png"
        icons.append({"id": name, "name": name, "files": files})
    path = OUT / "manifest.json"
    manifest = json.loads(path.read_text())
    keep = [i for i in manifest["icons"] if not i["id"].startswith(NAME)]
    manifest["icons"] = keep + icons
    manifest["pack"]["generator"] = "src/*_icon.py"
    path.write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
