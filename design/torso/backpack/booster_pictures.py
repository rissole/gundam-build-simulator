#!/usr/bin/env python3
"""Draws boosters-fit, boosters-build, boosters-open and core-in-sight (.jpg) (Pillow only, under a minute).

    python3 design/torso/backpack/booster_pictures.py
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import boosters as B
import bp1_guides as G

HERE = Path(__file__).resolve().parent
S = 2                                                       # supersampling
RED, NAVY = "#c2332a", (18, 18, 92)
font = lambda n: ImageFont.truetype(G.FONT, n * S)
BUILT = ("arm", "engine", "lower")


def person(c, feet, colour=RED):
    x, y, z = feet
    c.stack([(z, x - .16, x + .16, y - .12, y + .12, .05), (z + .85, x - .2, x + .2, y - .14, y + .14, .06), (z + 1.45, x - .24, x + .24, y - .14, y + .14, .06), (z + 1.5, x - .1, x + .1, y - .1, y + .1, .04)], colour)
    c.round((x, y, z + 1.5), B.Z, [(0, .12), (.24, .12)], colour, 12)
    return c


def rope(c, feet):
    c.round((feet[0], feet[1] - .16, feet[2] + 1.0), B.Z, [(0, .02), (5.5, .02)], "#333333", 6)
    return person(c, feet)


def door(c):
    """The core's round pressure door in the dock."""
    c.round((0, -1.05, 11.95), (0, -1, 0), [(0, .47), (.10, .47)], G.METAL, 32)
    c.round((0, -1.15, 11.95), (0, -1, 0), [(0, .39), (.04, .39)], G.METAL, 32)
    c.round((0, -1.19, 11.95), (0, -1, 0), [(0, .27), (.004, .27)], G.GLOW, 28, lit=True)
    c.round((0, -1.20, 11.95), (0, -1, 0), [(0, .15), (.05, .15)], G.OCHRE, 20)
    return c


def hips():
    """The gantry's two hip arms, as they stand in the game."""
    c = G.Solid()
    for x in (-1.88, 1.88):
        c.stack([(z, x - .22, x + .22, -4.8, -.9, .02) for z in (9.25, 9.57)], G.METAL)
    return c


def shot(solid, size, eye, target, k, robot=True, cx=.5, cy=.5):
    size = (size[0] * S, size[1] * S)
    s = G.Solid().join(G.robot()) if robot else G.Solid()
    return G.draw(s.join(solid), G.Cam(None, k * S, size[0] * cx, size[1] * cy, eye, target), size)


def sheet(name, panels, cols, size, gap=14, head=44):
    w, h = size
    rows = -(-len(panels) // cols)
    im = Image.new("RGB", ((cols * (w + gap) + gap) * S, (rows * (h + head + gap) + gap) * S), "white")
    d = ImageDraw.Draw(im)
    for i, (title, pic) in enumerate(panels):
        x, y = (gap + (i % cols) * (w + gap)) * S, (gap + (i // cols) * (h + head + gap)) * S
        d.text((x, y + 6 * S), title, NAVY, font(21))
        im.paste(pic, (x, y + head * S), pic)
        d.rectangle([x, y + head * S, x + w * S, y + (head + h) * S], outline=NAVY, width=S)
    im.resize((im.width // S, im.height // S), Image.LANCZOS).save(HERE / name, quality=88)


def fit():
    size, out = (470, 470), []
    for view, title in (("side", "Side: the bells come in"), ("back", "Back"), ("front", "Front: unchanged")):
        px = (size[0] * S, size[1] * S)
        im = G.view(B.pack(), view, 44 * S, px, 8.6, px[0] * (.60 if view == "side" else .5))
        cam = G.Cam(view, 44 * S, px[0] * (.60 if view == "side" else .5), px[1] + 8.6 * 44 * S)
        old = G.draw(G.boosters(), cam, px).getchannel("A").point(lambda a: 255 * (a > 100))
        edge = ImageChops.subtract(old.filter(ImageFilter.MaxFilter(5)), old)
        if view != "front":
            im.paste(Image.new("RGBA", px, RED), (0, 0), edge)
        out.append((title, im))
    sheet("boosters-fit.jpg", out, 3, size)


def build():
    size = (400, 430)
    eye, tgt = (7.0, -15.0, 13.4), (.2, -2.2, 14.0)
    low = (5.0, -12.0, 9.0)
    p = []
    rig = G.Solid()
    for s in (-1, 1):
        rig.stack([(10.9, s * 1.5 - .7, s * 1.5 + .7, -3.0, -1.6, .05), (11.72, s * 1.5 - .6, s * 1.5 + .6, -2.9, -1.7, .05)], B.RIG)
    one = B.spine().join(B.posts(), B.wheel(), B.beam(), B.arm(1), B.arm(-1), B.engine(1))
    lift = B.engine(-1)
    lift.faces = [([(x, y - 1.1, z + .75) for x, y, z in q], c, l) for q, c, l in lift.faces]
    lift.lines = [(tuple(a + b for a, b in zip(m, (0, -1.1, .75))), tuple(a + b for a, b in zip(n, (0, -1.1, .75)))) for m, n in lift.lines]
    p.append(("2  Lay the engines in the frame", shot(person(one.join(rig, lift), (2.6, -4.2, 10.9)), size, (5, -14, 14), (.1, -2.2, 12.9), 62, False)))
    c = B.spine().join(B.posts(), B.wheel(), B.beam(B.BEAM_LIFT), *(B.swung(B.booster(q, BUILT if q > 0 else ("arm", "engine")), q, B.OPEN) for q in (1, -1)), rig)
    p.append(("4  Wheel them apart; armour on, latches up", shot(person(c, (3.6, -5.0, 10.9)), size, (5, -14, 14), (.1, -2.4, 13.1), 52, False)))
    c = B.pack(parts=BUILT)
    up = lambda s, v: setattr(s, "faces", [([B.add(x, v) for x in q], k, l) for q, k, l in s.faces]) or setattr(s, "lines", [(B.add(a, v), B.add(b, v)) for a, b in s.lines]) or s
    c = up(c, (0, 0, 1.5)).join(B.bell(1, B.LOW), B.bell(-1, B.LOW), B.cradle(1), B.cradle(-1), hips())
    p.append(("5  The engines come down onto the bells", shot(door(c), size, low, (.1, -2.0, 13.3), 46)))
    c = B.pack(parts=BUILT + ("bell",))
    c.join(B.cradle(1), B.cradle(-1), hips())
    p.append(("6  Turn each bell home by its rim", shot(rope(door(c), (.35, -4.0, 9.9)), size, (4.4, -10.5, 9.4), (.4, -2.2, 12.0), 84)))
    c = B.pack(B.OPEN, B.BEAM_LIFT, parts=BUILT + ("bell",))
    p.append(("8  Wheel them apart; bolt the frame on", shot(rope(door(c), (0, -3.45, 12.9)), size, eye, tgt, 46)))
    c = B.pack(B.OPEN, B.BEAM_LIFT, parts=BUILT + ("bell", "fin", "waist")).join(up(B.swung(B.top(1), 1, B.OPEN), (0, 0, .4)))
    p.append(("13  Lower a top onto each engine, right first", shot(rope(door(c), (1.3, -4.3, 13.2)), size, low, (.4, -2.2, 14.6), 41)))
    p.append(("16  Wheel both boosters shut around you", shot(rope(door(B.pack(24, B.BEAM_LIFT)), (0, -3.45, 12.9)), size, (2.4, -15.5, 13.0), (0, -2.2, 14.5), 42)))
    p.append(("17  Drop the beam", shot(rope(door(B.pack()), (0, -3.45, 12.9)), size, (2.4, -15.5, 13.0), (0, -2.2, 14.5), 42)))
    sheet("boosters-build.jpg", p, 4, size)


def opened():
    size, eye, tgt = (470, 560), (6.4, -15.6, 12.0), (0, -2.0, 13.9)
    p = [("Shut: the beam sits in both hooks", shot(door(B.pack()), size, eye, tgt, 50)),
         ("Beam up, boosters 48\u00b0 apart, core in reach", shot(rope(door(B.pack(B.OPEN, B.BEAM_LIFT)), (0, -3.45, 12.9)), size, (2.2, -16, 12.4), tgt, 50)),
         ("In flight: bells back 14\u00b0", shot(B.pack(swivel=B.SWIVEL), size, (13.0, -11.0, 12.5), tgt, 50))]
    sheet("boosters-open.jpg", p, 3, size)


def core_in_sight():
    """What shows round the core's door between the bells, shut, from low behind."""
    size = (1000, 860)
    sheet("core-in-sight.jpg", [("From behind, shut: the core's door between the bells", shot(door(B.pack()), size, (0, -14.0, 9.6), (0, -2.0, 12.3), 135))], 1, size)


if __name__ == "__main__":
    fit()
    build()
    opened()
    core_in_sight()
