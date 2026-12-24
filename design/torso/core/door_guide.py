#!/usr/bin/env python3
"""True-proportion guide page for the pressure door's concept sheet (Pillow only).

    python3 design/torso/core/door_guide.py

Three views: open with the heart home, shut and latched, docked. Sizes come from core_checks.py, shapes from
core_pictures.py, camera and page from images/p01_guides.py. It fixes size, place and count, not surface detail.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE / "images")]
import core_checks as K  # noqa: E402
import core_pictures as C  # noqa: E402
import p01_guides as G  # noqa: E402

G.HERE = HERE
C.MOVE = C.LIFT = G.OCHRE                                  # ochre only where a hand or the crane takes hold
C.STEEL, C.GLASS, C.PAD, C.GLOW = "#b4b6b8", "#5a4526", G.HOLE, G.GLOW
OPEN, SHUT, DOCKED = (36, 126, 866, 940), (884, 126, 1500, 505), (884, 561, 1500, 940)


def core(v, deg, lever, home, closed):
    G.bottom(v)
    G.nose_cover(v)
    G.panel(v, 2)
    for z in K.COILS:
        C.coil(v, z)
    C.leads(v)
    C.quarters(v)
    C.heart(v)
    C.door(v, deg, lever, home, glow=G.GLOW if closed else None, pad=closed)
    if closed:
        G.panel(v, 0)
        G.panel(v, 1)
        G.pads(v)


def view(g, box, name, at, scale, target, az, el, *state, dist=5, key=.95):
    v = G.Cam(at, scale, target, az, el, dist, True, 4, .05)
    v.key = key
    core(v, *state)
    if name == "DOCKED":
        G.dock(v)
    g.draw(v, (box[0] + 2, box[1] + 2, box[2] - 2, box[3] - 2))
    g.text(((box[0] + box[2]) / 2, box[3] + 14), name, 24, anchor="ma")
    return v.at_page


def main():
    g = G.Page("PRESSURE DOOR", "POWER CORE | CONCEPT REFERENCE")
    for box in (OPEN, SHUT, DOCKED):
        g.room(box)
    say = lambda at, s, to, anchor="la": g.label(at, s, to, anchor, 24, G.PALE, G.SKY)
    swung = lambda p, x, y, z, deg: p(*[a - b for a, b in zip(K.swing((K.AX + x, K.AY + y, z), deg), (K.AX, K.AY, 0))])
    p = view(g, OPEN, "OPEN", (505, 545), 455, (K.AX - .12, K.AY - .02, 14.25), 58, 13, K.OPEN, K.UP, False, False)
    say((60, 190), "DOOR", [swung(p, .1, .28, K.SEAT, K.OPEN)])
    say((250, 860), "GRAB BAR", [swung(p, K.GRAB[0], -.06, K.GRAB[1], K.OPEN)], "ma")
    say((560, 190), "HEART", [p(.02, .06, K.HEART_IN - K.DISH[1])])
    say((842, 860), "REAR RING", [p(.36, -.24, K.Z2)], "ra")
    p = view(g, SHUT, "SHUT", (1165, 322), 345, (K.AX, K.AY, K.Z2), 62, 13, 0, K.SHUT, True, True)
    say((1480, 465), "LEVER", [p(.33, -.137, K.BACK)], "ra")
    say((904, 146), "HINGE", [p(-.425, .08, K.Z2)])
    say((904, 465), "BOLTS ×8", [p(.37 * math.cos(math.radians(202.5)), .37 * math.sin(math.radians(202.5)), K.LZ + K.LR)])
    p = view(g, DOCKED, "DOCKED", (1192, 748), 345, (K.AX, K.AY, K.Z2), 78, 8, 0, K.SHUT, True, True)
    say((904, 581), "WINDOWS ×8", [p(-.081, .081, K.PAN)])
    say((1480, 581), "PAD", [p(.03, .28, K.REAR_PAD[4])], "ra")
    say((1480, 900), "DOCK BOLTS ×4", [p(0, -.445, K.Z2 + .006)], "ra")
    g.save("guide-door.jpg")


if __name__ == "__main__":
    main()
