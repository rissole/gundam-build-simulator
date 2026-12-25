#!/usr/bin/env python3
"""Fit, crossings, swing, loads, crane route and refusals of the tall boosters. Python with Pillow, about four minutes.

    python3 design/torso/backpack/booster_checks.py

Sampled surfaces of block shapes; it allocates space and proves no finished solid.
"""
import json
import math
import sys
from pathlib import Path

import boosters as B

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import upper_body_clearances as T  # noqa: E402

FAILS = []


def check(name, value, need):
    if value < need - 1e-6:
        FAILS.append(name)
    print(f"{'ok  ' if value >= need - 1e-6 else 'FAIL'} {value:6.2f} (need {need:.2f})  {name}")


def near(cloud, box):
    """Shortest distance from a cloud to a box given on +X, mirrored to -X unless it straddles the middle."""
    b = box if box[0] else (-box[1], *box[1:])
    return min(T.to_box(p, b) for p in cloud)


# Robot and gantry, (x0, x1, y0, y1, z0, z1); x0 = 0 means both sides of the middle.
CHEST = [(0, 2.24, -1.50, 0, 12.60, 14.80), (0, 1.60, -1.15, 0, 11.40, 12.60), (0, 2.05, -1.00, 0, 14.80, 15.35)]
FIXED = {"head": (0, 1.00, -1.20, .90, 15.52, 17.40), "crest": (0, 1.30, .44, .82, 17.2, 18.0), "gantry hip arms": T.GRIP}
CORE = {"core on its way out": (0, .65, -6.3, -1.15, 11.30, 12.60), "you, hanging between the boosters": (0, .26, -3.72, -3.20, 13.0, 14.8)}
WALKWAY = T.WALKWAY
FULL, REST = [[tuple(q[i] + T.C[i] for i in range(3)) for r in rots for q in (T.app(r, p) for p in T.pauldron_points(0))]
              for rots in (T.poses(**T.TRAVEL)[::4] + T.poses(**T.TRAVEL)[-3:], [T.rot((1, 0, 0), 0)])]


def cloud_gap(a, b, cell=.3):
    """Shortest distance between two clouds, or 9 when they are further apart than one cell."""
    grid = {}
    for p in b:
        grid.setdefault(tuple(int(c // cell) for c in p), []).append(p)
    best = 9
    for p in a:
        k = [int(c // cell) for c in p]
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for m in (-1, 0, 1):
                    for q in grid.get((k[0] + i, k[1] + j, k[2] + m), ()):
                        best = min(best, math.dist(p, q))
    return best


def spin(cloud, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    hx, hy = B.HINGE
    return [(hx + (x - hx) * c - (y - hy) * s, hy + (x - hx) * s + (y - hy) * c, z) for x, y, z in cloud]


def fit():
    print("Shut, on the robot")
    b = B.bounds(B.pack())
    print("     size", [tuple(round(v, 2) for v in p) for p in b])
    check("rearmost point inside the 2.0 m depth limit (Y-3.50)", b[1][0] + 3.50, 0)
    one = B.points(B.booster(1))
    for k, v in FIXED.items():
        check("booster to " + k, near(one, v), .30)
    check("booster to the chest's back plates", min(near(one, c) for c in CHEST), .03)
    check("booster to the resting pauldron", cloud_gap(one, REST, .6), .30)
    check("booster to the pauldron at any point of its travel", cloud_gap(one, FULL), .10)
    low = [p for p in one if p[2] < 12.7]
    worst = 9
    for lean in range(-10, 11, 5):
        for yaw in range(-25, 26, 5):
            a, w = math.radians(lean), math.radians(yaw)
            for x, y, z in low[::3]:
                for m in (x, -x):
                    yy, zz = y * math.cos(a) + (z - 10.9) * math.sin(a), 10.9 - y * math.sin(a) + (z - 10.9) * math.cos(a)
                    px, py = m * math.cos(w) - yy * math.sin(w), m * math.sin(w) + yy * math.cos(w)
                    worst = min(worst, min(math.hypot(max(abs(px) - hx, 0), max(hy - py, 0), max(zz - 10.45, 0)) for hx, hy in T.HIP))
    check("bells to the hip armour, waist leaning 10 and turned 25 together", worst, .10)
    print("\nSwivelled", B.SWIVEL, "degrees, bells back")
    s = B.points(B.booster(1, swivel=B.SWIVEL))
    print(f"     bells reach Y{min(p[1] for p in s):.2f}, noses Y{max(p[1] for p in s if p[2] > 15):+.2f}")
    check("swivelled to the pauldron at any point of its travel", cloud_gap(s, FULL), .10)
    check("swivelled to the head", near(s, FIXED["head"]), .30)
    check("swivelled to the hip arms", near(s, FIXED["gantry hip arms"]), .10)


def swing():
    print("\nSwinging apart, every 6 degrees")
    one = B.points(B.booster(1))
    rows = []
    for d in range(0, 67, 6):
        c = spin(one, d)
        rows.append((d, cloud_gap(c, REST), cloud_gap(c, FULL), min(near(c, k) for k in CHEST), min(near(c, k) for k in FIXED.values()),
                     near(c, CORE["core on its way out"]), near(c, CORE["you, hanging between the boosters"]), near(c, WALKWAY)))
        print("     %2d  pauldron resting %.2f, moving %.2f; chest %.2f; head, crest, hip arms %.2f; core %.2f; you %.2f; rear walkway %.2f" % rows[-1])
    go = [r for r in rows if r[0] <= B.OPEN]
    for i, name, need in ((1, "to the resting pauldrons", .10), (3, "to the chest", .03), (4, "to the head, crest and hip arms", .30), (6, "to you in the middle", .10), (7, "to the rear walkway", .30)):
        check(name + ", all the way to %d degrees" % B.OPEN, min(r[i] for r in go), need)
    check("open, the core's way out is clear", go[-1][5], .10)
    check("to a pauldron at any point of its travel", min(r[2] for r in go), .10)
    pts = [tuple(a - b for a, b in zip(T.arm(t / 4, e, f), T.C)) for t in range(4, 30) for e in (-.73, 0, .73) for f in (-.73, -.4, 0)]
    arms = [tuple(q[i] + T.C[i] for i in range(3)) for r in T.poses(**T.TRAVEL) for q in (T.app(r, p) for p in pts)]
    check("to a straight arm at any point of its travel", min(cloud_gap(spin(one, d), arms, .6) for d in range(0, B.OPEN + 1, 12)), .10)
    check("swivelled, to a straight arm at any point of its travel", cloud_gap(B.points(B.booster(1, swivel=B.SWIVEL)), arms, .6), .10)
    o = B.bounds(B.pack(B.OPEN, B.BEAM_LIFT))
    print("     open size", [tuple(round(v, 2) for v in p) for p in o])


# --- crossings between the block solids themselves ---------------------------------------------
RAY = B.unit((.3713, .5317, .7611))


def solids(shape):
    """The closed pieces of a shape: (box low, box high, triangles ready for a ray, surface points). Worked out once a shape."""
    if hasattr(shape, "pieces"):
        return shape.pieces
    par = {}

    def find(a):
        while par.setdefault(a, a) != a:
            a = par[a]
        return a
    key = lambda p: tuple(round(c, 5) for c in p)
    for pts, _, _ in shape.faces:
        for q in pts[1:]:
            par[find(key(q))] = find(key(pts[0]))
    groups = {}
    for pts, c, lit in shape.faces:
        groups.setdefault(find(key(pts[0])), []).append((pts, c, lit))
    out = []
    for faces in groups.values():
        piece = B.Solid()
        piece.faces = faces
        tri = []
        for pts, _, _ in faces:
            for b, c in zip(pts[1:], pts[2:]):
                e, f = B.add(b, pts[0], -1), B.add(c, pts[0], -1)
                h = B.cross(RAY, f)
                det = sum(x * y for x, y in zip(e, h))
                if abs(det) > 1e-12:
                    tri.append((pts[0], e, f, h, det))
        lo, hi = zip(*B.bounds(piece))
        out.append((lo, hi, tri, B.points(piece, .05)))
    shape.pieces = out
    return out


def inside(p, tri):
    n = 0
    for a, e, f, h, det in tri:
        s = B.add(p, a, -1)
        u = (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]) / det
        if 0 <= u <= 1:
            q = B.cross(s, e)
            v = (RAY[0] * q[0] + RAY[1] * q[1] + RAY[2] * q[2]) / det
            n += v >= 0 and u + v <= 1 and (f[0] * q[0] + f[1] * q[1] + f[2] * q[2]) / det > 1e-9
    return n % 2


def depth(a, b):
    """How deep two shapes run into each other, 0 when they don't."""
    if any(p[0] > q[1] or q[0] > p[1] for p, q in zip(B.bounds(a), B.bounds(b))):
        return 0
    a, b, worst = solids(a), solids(b), 0
    for one, two in ((a, b), (b, a)):
        cloud = [p for piece in one for p in piece[3]]
        for lo, hi, tri, skin in two:
            deep = [p for p in cloud if all(lo[i] < p[i] < hi[i] for i in range(3)) and inside(p, tri)]
            for p in deep[::max(1, len(deep) // 40)]:
                worst = max(worst, min(math.dist(p, q) for q in skin))
    return worst


def back_plates():
    """The chest's plain back plates, |X| 1.04 to 2.40, as its own design draws them."""
    c = B.Solid()
    y = lambda z: -1.50 + .4 * max(0, z - 14.5) / .7
    for s in (-1, 1):
        for low, high in (((12.60, 1.62), (13.10, 2.05)), ((13.10, 2.05), (14.50, 2.34)), ((14.50, 2.34), (14.80, 2.40)), ((14.80, 2.40), (15.20, 2.05))):
            c.loft([[(s * 1.04, y(z), z), (s * x, y(z), z), (s * x, y(z) + .1, z), (s * 1.04, y(z) + .1, z)] for z, x in (low, high)], "#000000")
    return c


BODY = ("engine", "lower", "bell", "waist", "top", "fin")


def crossings():
    """Every part and every piece of the swing arm against all it must not touch: shut, lifting the beam, swinging, swivelling.

    Left out because they are meant: post in its sleeve, neck in the armour's mouth, engine inside its shells, fin's root in its slot in the lower armour.
    """
    print("\nParts that run into each other (deeper than 5 mm)")
    part = {k: f(1) for k, f in B.PARTS.items()}
    frame, posts, neck, plates = B.spine().join(B.wheel()), B.posts(), B.neck(), back_plates()

    def pairs(name, list_):
        deep = [(round(depth(a, b), 3), n) for n, a, b in list_]
        check(name + f" ({len(deep)} pairs)", -max(deep)[0] + 0., -.005)
        for d, n in deep:
            if d > .005:
                print("            ", d, n)
    pairs("shut", [("arm, " + k, part["arm"], part[k]) for k in BODY] + [("bell, engine", part["bell"], part["engine"]), ("neck plate, frame", neck, frame)]
          + [(f"{n}, {k}", o, part[k]) for n, o in (("frame", frame), ("posts", posts), ("neck plate", neck)) for k in ("arm", *BODY) if (n, k) != ("posts", "arm")])
    pairs("beam, from down to raised", [(f"beam +{z}, {k}", b, o) for z, b in ((z, B.beam(z)) for z in (0, .15, .3, .45, B.BEAM_LIFT)) for k, o in (*part.items(), ("frame", frame), ("neck plate", neck))])
    up = B.beam(B.BEAM_LIFT)
    turned = [(d, k, B.swung(B.PARTS[k](1), 1, d)) for d in range(6, B.OPEN + 1, 6) for k in B.PARTS]
    pairs("swinging apart, every 6 degrees", [(f"{d} degrees: {k}, {n}", t, o) for d, k, t in turned for n, o in (("frame", frame), ("neck plate", neck), ("raised beam", up), ("chest's back plates", plates))])
    tipped = [(t, k, B.PARTS[k](1).turn(B.PIVOT(1), B.frame(1)[2], -t)) for t in (3.5, 7, 10.5, B.SWIVEL) for k in BODY]
    pairs(f"swivelling to {B.SWIVEL} degrees, every 3.5", [(f"{t} degrees: {k}, {n}", b, o) for t, k, b in tipped
          for n, o in (("arm", part["arm"]), ("frame", frame), ("posts", posts), ("beam", B.beam()), ("neck plate", neck), ("chest's back plates", plates)) if (k, n) != ("engine", "arm")])
    skin = B.points(plates, .06)
    check("swivelling, to the chest's back plates", min(cloud_gap(B.points(b, .06), skin) for t, k, b in tipped if k in ("top", "waist", "engine", "lower")), .02)
    o, a, u, f = B.frame(1)
    room = 9
    for low in (B.LOW, B.LOW - .05, 0):
        for p in B.points(B.bell(1, low), .05):
            k, x, y = (sum(c * e for c, e in zip(B.add(p, o, -1), v)) for v in (a, u, f))
            if k > -2.30:
                room = min(room, .62 - abs(x), .525 - abs(y), (.62 + .525 - .28 - abs(x) - abs(y)) / math.sqrt(2))
    check("bell's neck to the edge of the armour's mouth, waiting and home", room, .03)


HOOK = 21.58 - 1.4 - 1.20                                   # highest top of a load, robot Z: hook limit less 1.2 m of rigging


def loads():
    print("\nCrane loads (width, depth, height)")
    bells = B.bell(1, B.LOW).join(B.bell(-1, B.LOW), B.cradle(1), B.cradle(-1))
    for name, solid, limit in (("bells on their cradles", bells, 3.1), ("engines and frame", B.pack(parts=("arm", "engine", "lower")), 3.1), ("one top", B.top(1), None)):
        b = B.bounds(solid)
        print("     %s: %.2f x %.2f x %.2f" % (name, *(q - p for p, q in b)))
        check(name + " no wider than 6.0", 6.0 - b[0][1] + b[0][0], 0)
        if limit:
            check(name + " no taller than 3.1, so it crosses over the neck", limit - b[2][1] + b[2][0], 0)
        else:
            check("a top can hang this far over its seat", HOOK - b[2][1], .35)
    low = B.bounds(B.bell(1, B.LOW))[2][0]
    c = B.points(B.cradle(1))
    print("     waiting bell's lowest point Z%.2f; home Z%.2f" % (low, B.bounds(B.bell(1))[2][0]))
    check("cradles under the bells once they are home", cloud_gap(B.points(B.bell(1)), c), .05)
    check("cradles to the bells while the boosters swing", min(cloud_gap(spin(B.points(B.bell(1)), d), c) for d in range(0, B.OPEN + 1, 6)), .05)
    arms = (1.66, 2.10, -4.80, -1.50, 9.25, 9.57)            # gantry_arm_l and _r in workshop-layout.json
    check("cradle rests on its hip arm without running into it", min(T.to_box(p, arms) for p in c), .01)
    check("cradle behind the hip arm's hooks and the robot (Y-1.50)", -1.50 - max(p[1] for p in c), .10)


# --- the tops' way in, against the gantry as it stands in the game's own layout ------------------
LANE = (-4.4, -3.7, 2.4)                                     # X of the way past the robot's left shoulder; for the right top, Y of the way across behind and X where it turns in


def gantry():
    """Boxes of everything fixed above Z9, in robot metres. The upper leaves are open and the rear rope booms pulled back."""
    layout = json.loads((Path(__file__).resolve().parents[3] / "game/workshop/assets/workshop-layout.json").read_text())["workshop"]
    out = []
    for q in layout["solids"]:
        p, g, turn = list(q["position"]), q.get("parent"), 0
        while g:
            g = layout["groups"][g]
            a = math.radians(g["rotation_degrees"][1])
            c, n = math.cos(a), math.sin(a)
            p = [g["position"][0] + p[0] * c + p[2] * n, g["position"][1] + p[1], g["position"][2] - p[0] * n + p[2] * c]
            turn, g = turn + g["rotation_degrees"][1], g["parent"]
        z = q["size"] if abs(turn) % 180 < 45 else q["size"][::-1]
        if p[1] + z[1] / 2 > 10.4 and not any(k in q["id"] for k in ("roof", "truss", "crane_", "wing_left_20.6", "wing_right_20.6", "rope_davit", "rope_boom_rear", "rope_boom_arm_rear")):
            out.append((q["id"], (p[0] - z[0] / 2 - 13, p[0] + z[0] / 2 - 13, 26 - p[2] - z[2] / 2, 26 - p[2] + z[2] / 2, p[1] - z[1] / 2 - 1.4, p[1] + z[1] / 2 - 1.4)))
    return out


def route():
    print("\nThe tops' way in: down the robot's left at X%.1f; the right one goes on across behind at Y%.1f and turns in at X%.1f. Foot as high as it goes" % LANE)
    fixed = gantry()
    chest = [(-2.99, 2.99, -.52, .52, 13.90, 14.85), (-2.40, 2.40, -1.50, 2.30, 12.60, 14.80), (-2.05, 2.05, -1.0, 1.1, 14.80, 15.35), (-1.05, 1.05, -.80, .90, 15.35, 15.62)]
    for s, name in ((1, "right"), (-1, "left")):
        top = B.swung(B.top(s), s, B.OPEN)
        cloud = B.points(top, .25)
        lx, ly = (sum(p[i] for p in cloud) / len(cloud) for i in (0, 1))
        up = HOOK - B.bounds(top)[2][1]
        there = B.spine().join(B.wheel(), B.beam(B.BEAM_LIFT), B.neck())
        for q in (1, -1):
            there.join(B.swung(B.booster(q, ("arm", "engine", "lower", "bell", "fin", "waist") + (("top",) if s < 0 < q else ())), q, B.OPEN))
        there = [p for p in B.points(there, .15) if p[2] > 14.2]
        way = [(LANE[0], 9), (LANE[0], LANE[1]), (LANE[2], LANE[1]), (LANE[2], -2.2), (lx, ly)] if s > 0 else [(LANE[0], 9), (LANE[0], ly), (lx, ly)]
        line = [(x, y, z) for x in (-.3, .3) for y in (-.3, .3) for z in (19.1, 20.3)]                      # hook block and rope
        deck = [(x, y, z) for x in (-1.2, 0, 1.2) for y in (2.3, 3.5, 4.7) for z in (17.9, 18.9, 19.9)]     # ride platform and rider, on the load's front side
        near_ = {"gantry": (9, ""), "chest": (9, ""), "backpack": (9, "")}
        for (x0, y0), (x1, y1) in zip(way, way[1:]):
            n = max(1, math.ceil(math.dist((x0, y0), (x1, y1)) / .3))
            for i in range(n + 1):
                x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
                load = [(p[0] + x - lx, p[1] + y - ly, p[2] + up) for p in cloud]
                all_ = load + [(a + x, b + y, z) for a, b, z in line + deck]
                lo, hi = [[f(p[k] for p in all_) for k in range(3)] for f in (min, max)]
                for what, b in fixed:
                    if all(b[2 * k] - 1 < hi[k] and b[2 * k + 1] + 1 > lo[k] for k in range(3)):
                        near_["gantry"] = min(near_["gantry"], (min(T.to_box(p, b) for p in all_), f"{what}, line at X{x:.1f} Y{y:.1f}"))
                for b in chest:
                    near_["chest"] = min(near_["chest"], (min(T.to_box(p, b) for p in load), f"line at X{x:.1f} Y{y:.1f}"))
                near_["backpack"] = min(near_["backpack"], (cloud_gap([p for p in load if p[2] < 16], there), f"line at X{x:.1f} Y{y:.1f}"))
        print(f"     {name} top: seat under a line at X{lx:.2f} Y{ly:.2f}, foot {up:.2f} over it")
        for k, need in (("gantry", .08), ("chest", .05), ("backpack", .08)):
            check(f"{name} top to the {k} ({near_[k][1]})", near_[k][0], need)


# --- order and refusals ------------------------------------------------------------------------
# step: (what must be done first, in the order it is checked, what the player is told while this step is missing)
# "... built" is bench work, free at any time: its own pages and their order are walked by parts/whole.py.
STEPS = {
    "core docked": ((), "Bolt the core into the robot first."),
    "core powered": (("core docked",), "Connect the core's power first."),
    "bells built": ((), "Build both bells first."),
    "bells delivered": (("core powered", "bells built"), "Bring the bells to the robot first."),
    "frame built": (("core powered",), "Build the hinge frame on the heavy module rig first."),
    "engines built": ((), "Build both engines first."),
    "engines": (("frame built", "engines built"), "Lay both engines in the frame first."),
    "caps": (("engines",), "Bolt down the engine caps first."),
    "bands built": ((), "Build both clamp bands first."),
    "bands on": (("caps", "bands built"), "Put a clamp band round each engine first."),
    "lower shells built": ((), "Build the lower shells first."),
    "open on the rig": (("bands on",), "Lift the beam and wheel the engines apart on the rig first."),
    "lower shells": (("open on the rig", "lower shells built"), "Fit the lower shells first."),
    "lower latched": (("lower shells",), "Run the latches up the lower shells first."),
    "shut on the rig": (("lower latched",), "Wheel the engines together on the rig and drop the beam first."),
    "frame hung": (("core powered", "bells delivered", "shut on the rig"), "Hang the engines on the robot first."),
    "bells turned": (("frame hung",), "Turn both bells home first."),
    "beam up": (("bells turned",), "Lift the beam first."),
    "arms open": (("beam up",), "Wheel the boosters apart first."),
    "frame bolts": (("arms open",), "Bolt the frame to the chest first."),
    "chest plugs": (("frame bolts",), "Push both power plugs into the chest first."),
    "fins and neck plate built": ((), "Build the fins, neck plate and brow first."),
    "fins and neck plate": (("chest plugs", "fins and neck plate built"), "Hang the fins, neck plate and brow first."),
    "top frames": (("frame hung",), "Build both top frames on the heavy module rig first."),
    "fans built": ((), "Build both intake fans first."),
    "fans": (("top frames", "fans built"), "Fit both fans first."),
    "top shells built": ((), "Build the top shells first."),
    "top shells": (("fans", "top shells built"), "Fit the top shells first."),
    "top latched": (("top shells",), "Run the latches up the top shells first."),
    "noses built": ((), "Build both noses first."),
    "noses": (("top latched", "noses built"), "Bolt on both noses first."),
    "right top": (("noses", "frame bolts"), "Lower the right top onto its engine first."),
    "right band": (("right top",), "Snap the right clamp band shut first."),
    "left top": (("right band",), "Lower the left top onto its engine first."),
    "left band": (("left top",), "Snap the left clamp band shut first."),
    "power lines": (("left band",), "Plug in both power lines first."),
    "arms shut": (("power lines", "fins and neck plate"), "Wheel the boosters together first."),
    "beam down": (("arms shut",), "Drop the beam first."),
    "robot arms": (("beam down",), "Bring the arms to the robot first."),
    "head on the rig": (("beam down",), "Set the head's baseplate on the heavy module rig first."),
    "head": (("head on the rig",), "Lower the head onto the robot first."),
}
RIDES = {"core docked", "bells delivered", "frame hung", "right top", "left top", "robot arms", "head"}
RIG = {"core": ((), "core docked"), "frame": (("frame built", "engines", "caps", "bands on", "open on the rig", "lower shells", "lower latched", "shut on the rig"), "frame hung"),
       "tops": (("top frames", "fans", "top shells", "top latched", "noses"), "left top"), "head": (("head on the rig",), "head")}
IN_THE_WAY = {"bells delivered": {"head"}, "frame hung": {"head"}, "right top": {"head", "robot arms"}, "left top": {"head", "robot arms"},      # these rides cross the neck or an empty shoulder,
              "right band": {"robot arms"}, "left band": {"robot arms"}}                                                                        # and the bands are shut with the arms wheeled apart


def possible(step, done):
    """Whether the workshop lets you do it: one load on the rig, one on the crane, and nothing in a ride's way. Kept apart from STEPS on purpose."""
    on_rig = [k for k, (steps, leaves) in RIG.items() if leaves not in done and (k == "core" or any(s in done for s in steps))]
    if any(step in steps and any(k != other for other in on_rig) for k, (steps, _) in RIG.items()):
        return False
    if IN_THE_WAY.get(step, set()) & done or (step.endswith(" band") and step.replace("band", "top") not in done):
        return False
    held = any(side + " top" in done and side + " band" not in done for side in ("right", "left"))
    return not (step in RIDES and held)


def told(step, done):
    """The first missing thing, followed down its own list; None when nothing is missing."""
    for need in STEPS[step][0]:
        if need not in done:
            return told(need, done) or need
    return None


def refusals():
    print("\nRefusals: every state the player can reach while building")
    seen, todo, asked, bad, dead = {frozenset()}, [frozenset()], 0, set(), 0
    while todo:
        done = todo.pop()
        moves = 0
        for step in (s for s in STEPS if s not in done):
            do = told(step, done)
            asked += 1
            if not possible(do or step, done):
                bad.add(f"{do or step} is offered while the rig or crane is taken")
            elif not do:
                moves += 1
                new = done | {step}
                if new not in seen:
                    seen.add(new)
                    todo.append(new)
        dead += not moves and len(done) < len(STEPS)
    FAILS.extend(sorted(bad))
    if dead:
        FAILS.append(f"{dead} states lead nowhere")
    print(f"     {len(seen)} states, {asked} questions, {len(bad)} refusals that can't be obeyed, {dead} dead ends")


if __name__ == "__main__":
    fit()
    swing()
    crossings()
    loads()
    route()
    refusals()
    print("\nFAILED: " + "; ".join(FAILS) if FAILS else "\nAll checks pass")
    sys.exit(bool(FAILS))
