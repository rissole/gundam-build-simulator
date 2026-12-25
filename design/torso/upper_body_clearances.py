#!/usr/bin/env python3
"""Clearance checks behind upper-body-interfaces.md. Plain Python, metres.

    python3 design/torso/upper_body_clearances.py          # checks
    python3 design/torso/upper_body_clearances.py --svg    # redraw the SVG too

Robot axes: X right, Y forward, Z up. Boxes and sampled surfaces only: this
allocates space; it does not prove finished solids.
"""
import math
import sys

FAILS = []


def check(name, value, need):
    ok = value >= need - 1e-6
    if not ok:
        FAILS.append(name)
    print(f"{'ok  ' if ok else 'FAIL'} {value:6.3f} (need {need:.2f})  {name}")


def gap(a, b):
    """Distance between two boxes (x0, x1, y0, y1, z0, z1); negative = overlap."""
    d = [max(a[i] - b[i + 1], b[i] - a[i + 1]) for i in (0, 2, 4)]
    out = [v for v in d if v > 0]
    return math.sqrt(sum(v * v for v in out)) if out else max(d)


def lerp(a, b, t):
    return a + (b - a) * t


# Chest armour outline: (z, half width, rear y, front y). Widths are the approved
# silhouette's; depth follows the approved turnaround (user, 2026-12-25).
CHEST = [(11.40, 1.05, -1.00, 1.10), (12.20, 1.40, -1.15, 1.40), (12.60, 1.68, -1.50, 2.10), (13.10, 2.05, -1.50, 2.18),
         (14.00, 2.24, -1.50, 2.30), (14.50, 2.34, -1.50, 2.30), (14.65, 2.37, -1.50, 2.09), (14.80, 2.40, -1.36, 1.88),
         (15.35, 2.05, -1.00, 1.10), (15.62, 1.05, -.80, .90)]
# Side view of turnaround-v3.jpg: 53.4 px per metre, soles at y 977, shoulder centre at x 744.
# (z, rear y, front y); the picture's backpack hides the rear below Z 13.9.
PICTURE = [(12.6, None, 2.12), (13.0, None, 2.19), (13.4, None, 2.27), (14.0, -1.42, 2.40), (14.4, -1.44, 2.32),
           (14.6, -1.44, 2.10), (14.8, -1.33, 1.89), (15.0, -1.25, 1.67), (15.2, -1.10, 1.33)]


def chest(z):
    for a, b in zip(CHEST, CHEST[1:]):
        if a[0] <= z <= b[0] + 1e-9:
            t = (z - a[0]) / (b[0] - a[0])
            return [lerp(p, q, t) for p, q in zip(a[1:], b[1:])]
    raise ValueError(z)


# --- 5. Core dock ----------------------------------------------------------
CORE = (-.47, .47, -1.16, .65, 11.48, 12.42)
DOCK = (-.56, .56, -1.16, .72, 11.43, 12.45)
CORRIDOR = (-.65, .65, -6.30, -1.15, 11.30, 12.60)
CAPSULE = (-.70, .70, -.55, 1.00, 12.55, 14.75)
DOOR_ROOM = -1.46                                          # rear limit of the core's pressure door, |X| 0.65
BACK_FRAME = [(.76, 1.00, -1.46, -1.10, 12.70, 14.65)]     # the chest's backpack frame, each side
# Room for the new backpack, both sides: (|x0|, |x1|, y0, y1, z0, z1)
PACK = {"body": (0, 2.25, -3.50, -1.50, 11.30, 12.70), "shoulder band": (0, 3.60, -3.50, -1.50, 12.70, 15.20),
        "towers": (.95, 3.60, -3.50, -1.50, 15.20, 18.00), "bells": (0, 2.25, -3.50, -1.85, 10.40, 11.30),
        "forward lip": (1.30, 1.80, -1.50, -.60, 15.75, 17.00)}


def picture_checks():
    print("Chest outline against the approved picture (largest difference allowed 0.12)")
    for i, name in ((1, "rear"), (2, "front")):
        worst = max((abs(chest(row[0])[i] - row[i]), row[0]) for row in PICTURE if row[i] is not None)
        check(f"{name} outline, 0.12 less the worst difference ({worst[0]:.2f} at Z{worst[1]})", .12 - worst[0], 0)
    check("depth", max(c[3] for c in CHEST) - min(c[2] for c in CHEST), 3.80)


def core_checks():
    print("\nCore dock and corridor")
    check("dock to capsule floor", gap(DOCK, CAPSULE), .10)
    check("dock to spine lower limb", gap(DOCK, (1.08, 1.32, -1.10, -.82, 11.38, 12.95)), .10)
    check("dock to rear waist-bolt window", gap(DOCK, (.72, 1.00, -1.20, -.75, 11.40, 12.40)), .10)
    check("dock floor to spine spreader foot", DOCK[4] - 11.38, .05)
    check("dock nose to chest front skin (0.10 thick)", chest(11.43)[2] - .10 - DOCK[3], .10)
    check("core rear to its door's rear limit: room for the pressure door", CORE[2] - DOOR_ROOM, .30)
    check("door's rear limit to closed backpack", DOOR_ROOM - PACK["body"][3], .04)
    check("core under the rear plates' lower edge (Z12.60)", 12.60 - CORE[5], .15)
    check("corridor to backpack frame", min(gap(CORRIDOR, b) for b in BACK_FRAME), .10)
    check("core's lifting line (X0, 0.10 wide) between the frame's rails", BACK_FRAME[0][0] - .05, .60)
    check("rear waist-bolt window to backpack frame", min(gap(b, (.72, 1.00, -1.20, -.75, 11.40, 12.45)) for b in BACK_FRAME), .20)
    check("rear lifting shoe to backpack frame", 1.06 - BACK_FRAME[0][1], .05)
    check("corridor to spine lower limb", gap(CORRIDOR, (1.08, 1.32, -1.10, -.82, 11.38, 12.95)), .10)
    check("corridor to spine foot", gap(CORRIDOR, (.72, 1.32, -1.10, -.44, 11.30, 11.38)), .05)
    check("corridor to spine header", 12.70 - CORRIDOR[5], .10)
    # Hip as built: moving waist band top Z11.25, rear skirt top Z10.45.
    check("corridor floor to moving waist band", CORRIDOR[4] - 11.25, .05)
    check("corridor floor to hip rear skirt", CORRIDOR[4] - 10.45, .10)


# --- 1 and 6. Shoulder and pauldron -----------------------------------------
C = (2.45, 0.0, 14.40)
SPLAY = math.radians(15)
U = (math.sin(SPLAY), 0, -math.cos(SPLAY))     # down the arm
E = (math.cos(SPLAY), 0, math.sin(SPLAY))      # across the arm
# Pauldron outline: (|x|, half depth, z0, z1, top chamfer), open inboard and below.
PAULDRON = [(1.95, .82, 13.55, 15.50, .14), (3.10, .95, 13.30, 15.40, .20), (3.62, .85, 13.45, 14.95, .30)]
WALL = .06
TRAVEL = dict(splay=15, fore=10, twist=5, cone=15)   # degrees from the 15-degree rest pose
BEAM = (-1.70, 1.70, -1.10, -.65, 14.18, 14.62)
ROOT = (1.53, 2.10, -.52, .30, 14.10, 14.72)
TONGUE = (1.53, 1.70, -.88, -.52, 14.18, 14.62)
FRAME = (1.40, 1.70, -.82, 1.12, 13.30, 14.85)
# Side frame round the root's notch and the crossmember's slot.
FRAME_PARTS = [(1.40, 1.53, -.65, 1.12, 13.30, 14.85), (1.40, 1.53, -.82, -.65, 13.30, 14.18),
               (1.40, 1.53, -.82, -.65, 14.62, 14.85), (1.53, 1.70, -.82, 1.12, 13.30, 14.10),
               (1.53, 1.70, -.82, 1.12, 14.72, 14.85), (1.53, 1.70, .30, 1.12, 14.10, 14.72)]
BEAM_PARTS = [(0, 1.53, -1.10, -.65, 14.18, 14.62), (1.53, 1.70, -1.10, -.88, 14.18, 14.62)]
HARNESS = (2.85, 3.03, .50, .60, 13.35, 14.46)
DECK_X, DECK_Z = 1.58, (15.30, 15.62)
REAR_WING = (1.58, 2.40, -1.50, -1.09, 13.25, 15.20)
FRONT_WING = (1.58, 2.40, 1.10, 2.30, 13.25, 15.35)
BAY_FLOOR = (0.0, 2.13, -1.50, 2.30, 13.0, 13.25)


def pauldron_points(off, step=.12):
    pts = []
    for x in [1.95 + .1 * i for i in range(6)] + [2.6, 2.8, 3.1, 3.3, 3.56]:
        for a, b in zip(PAULDRON, PAULDRON[1:]):
            if a[0] <= x <= b[0]:
                d, z0, z1, c = [lerp(p, q, (x - a[0]) / (b[0] - a[0])) for p, q in zip(a[1:], b[1:])]
                break
        d, z1 = d - off, z1 - off
        ring = [(d, z0), (d, z1 - c), (d - c, z1), (c - d, z1), (-d, z1 - c), (-d, z0)]
        for (y0, a0), (y1, a1) in zip(ring, ring[1:]):
            n = math.ceil(math.hypot(y1 - y0, a1 - a0) / step)
            pts += [(x - C[0], lerp(y0, y1, i / n), lerp(a0, a1, i / n) - C[2]) for i in range(n + 1)]
    if off:  # inner face of the outer wall
        pts += [(3.56 - C[0], y / 10, z / 10 - C[2]) for y in range(-7, 8, 2) for z in range(136, 149, 2)]
    return pts


def rot(axis, deg):
    n, a = math.sqrt(sum(v * v for v in axis)), math.radians(deg)
    if not n or not a:
        return ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    x, y, z = (v / n for v in axis)
    c, s, t = math.cos(a), math.sin(a), 1 - math.cos(a)
    return ((t*x*x + c, t*x*y - s*z, t*x*z + s*y), (t*x*y + s*z, t*y*y + c, t*y*z - s*x),
            (t*x*z - s*y, t*y*z + s*x, t*z*z + c))


def app(r, p):
    return tuple(sum(r[i][k] * p[k] for k in range(3)) for i in range(3))


def poses(splay, fore, twist, cone):
    out = []
    for a in [splay * i / 6 for i in range(7)]:
        for b in [fore * i / 4 for i in range(-4, 5)]:
            if math.hypot(a, b) <= cone + 1e-6:
                tilt = rot((E[0] * b, -a, E[2] * b), math.hypot(a, b))
                for t in (-twist, 0, twist):
                    tw = rot(U, t)
                    out.append(tuple(tuple(sum(tilt[i][k] * tw[k][j] for k in range(3)) for j in range(3))
                                     for i in range(3)))
    return out


def to_box(p, b):
    return math.sqrt(sum(max(b[2 * i] - p[i], p[i] - b[2 * i + 1], 0) ** 2 for i in range(3)))


def to_segment(p, a, b, r):
    ab = [q - w for q, w in zip(b, a)]
    n = sum(v * v for v in ab)
    t = max(0, min(1, sum((p[i] - a[i]) * ab[i] for i in range(3)) / n)) if n else 0
    return math.dist(p, [a[i] + t * ab[i] for i in range(3)]) - r


def arm(t, e, f):
    """Point t down the arm, e across it, f forward, in robot coordinates."""
    return tuple(C[i] + t * U[i] + e * E[i] + (f if i == 1 else 0) for i in range(3))


def polar(t, r, deg):
    return arm(t, r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))


def shoulder_checks():
    print("\nShoulder root and crossmember (fixed)")
    check("root to cockpit capsule", gap(ROOT, CAPSULE), .10)
    check("root to capsule insertion path", ROOT[0] - .98, .10)
    check("root bolts to backpack hinge-pin withdrawal", 1.57 - .04 - 1.28, .10)
    for name, b in [("root", ROOT), ("root tongue", TONGUE)]:
        check(name + " seats against the notched side frame and beam", min(gap(b, p) for p in FRAME_PARTS + BEAM_PARTS), 0)
    check("crossmember through the side-frame slot", min(gap(b, p) for b in BEAM_PARTS for p in FRAME_PARTS), 0)
    print("\nPauldron through its travel: " + ", ".join(f"{k} {v}" for k, v in TRAVEL.items()))
    moves = poses(**TRAVEL)
    outside = [tuple(q[i] + C[i] for i in range(3)) for r in moves for q in (app(r, p) for p in pauldron_points(0))]
    inside = [tuple(q[i] + C[i] for i in range(3)) for r in moves for q in (app(r, p) for p in pauldron_points(WALL))]
    print(f"     sweep: inboard to |X| {min(p[0] for p in outside):.3f}, "
          f"Y {min(p[1] for p in outside if p[0] < 2.4):.3f}..{max(p[1] for p in outside if p[0] < 2.4):.3f} beside the chest, "
          f"top Z {max(p[2] for p in outside):.3f}, low Z beside chest {min(p[2] for p in outside if p[0] < 2.13):.3f}")
    deck = (0, DECK_X, -1.0, 1.10, *DECK_Z)
    for name, b in [("chest deck edge", deck), ("collar", (0, 1.05, -.80, .90, 15.35, 15.62)),
                    ("helmet side guard", (0, 1.00, -.90, .90, 15.52, 17.40)), ("crest", (0, 1.30, .44, .82, 17.2, 18.0)),
                    ("side frame", FRAME), ("crossmember end", BEAM), ("root tongue", TONGUE), ("rear chest wing", REAR_WING),
                    ("front chest wing", FRONT_WING), ("chest below the shoulder bay", BAY_FLOOR),
                    *[("backpack room, " + k, b) for k, b in PACK.items()]]:
        check("pauldron to " + name, min(to_box(p, b) for p in outside), .04)
    rest = pauldron_points(0)
    rest = [tuple(p[i] + C[i] for i in range(3)) for p in rest]
    for name, b in [("chest deck edge", deck), ("rear chest wing", REAR_WING), ("front chest wing", FRONT_WING)]:
        print(f"     at rest, pauldron to {name}: {min(to_box(p, b) for p in rest):.3f}")
    print("\nFixed shoulder hardware inside the moving pauldron (0.06 wall)")
    check("wall to shoulder root", min(to_box(p, ROOT) for p in inside), .04)
    check("wall to ball cup and ring", min(math.dist(p, C) for p in inside) - .57, .04)
    check("wall to arm harness channel", min(to_box(p, HARNESS) for p in inside), .04)
    spine = (arm(-.15, -.58, -.48), arm(.64, -.58, -.48))
    check("wall to bracket spine", min(to_segment(p, *spine, .04) for p in inside), .04)
    arc = [polar(.64, .46, a) for a in range(100, 261, 20)]
    check("wall to C-bridge and pin eyes", min(to_segment(p, a, b, .08) for p in inside for a, b in zip(arc, arc[1:])), .04)
    worst = 9
    for r in moves:
        walls = [tuple(q[i] + C[i] for i in range(3)) for q in (app(r, p) for p in pauldron_points(WALL, .25))]
        for a in (100, 180, 260):
            local = [v - w for v, w in zip(polar(1.5, .34, a + 45), C)]
            low = tuple(v + w for v, w in zip(app(r, local), C))
            worst = min(worst, min(to_segment(p, polar(.64, .46, a), low, .05) for p in walls))
    check("wall to the three shoulder drives", worst, .04)


# --- 2. Sternum hatch --------------------------------------------------------
# Panel corners (y, z): outer top, foremost edge, outer bottom, inner bottom, inner top. It leans back
# 4 degrees at the foot like the plates, so 94 degrees brings it level.
HATCH_AXIS, HATCH, HATCH_STOP = (2.12, 14.60), [(2.24, 14.54), (2.30, 14.20), (2.14, 12.86), (2.02, 12.86), (2.14, 14.54)], 94
DOOR_AXIS, DOOR = (1.03, 14.44), [(1.00, 14.42), (1.05, 14.42), (1.05, 12.97), (1.00, 12.97)]
OPENING = (.56, 12.90, 14.50)                                       # half width, sill, head
TUNNEL = (1.05, 2.00)


def swing(axis, panel, stop):
    pts = []
    for d in range(0, stop + 1):
        a = math.radians(d)
        for y, z in panel:
            dy, dz = y - axis[0], z - axis[1]
            pts.append((d, axis[0] + dy * math.cos(a) - dz * math.sin(a), axis[1] + dy * math.sin(a) + dz * math.cos(a)))
    return pts


def hatch_checks():
    print("\nSternum hatch and inner door")
    outer, inner = swing(HATCH_AXIS, HATCH, HATCH_STOP), swing(DOOR_AXIS, DOOR, 90)
    print(f"     outer sweep to Y {max(p[1] for p in outer):.3f}, Z {max(p[2] for p in outer):.3f}; "
          f"inner door to Y {max(p[1] for p in inner):.3f}; tunnel {TUNNEL[1] - TUNNEL[0]:.2f} long")
    canopy = min(p[2] for p in outer if p[0] == HATCH_STOP)
    door_top, door_low = max(p[2] for p in inner), min(p[2] for p in inner if p[0] == 90)
    check("open inner door under the open hatch", canopy - door_top, .05)
    check("inner door under the opening head", OPENING[2] - door_top, .03)
    check("inner door to opening sides", OPENING[0] - .50, .05)
    reach = DOOR_AXIS[1] - 12.97
    low = DOOR_AXIS[1] - math.sqrt(reach ** 2 - (HATCH[3][0] - DOOR_AXIS[0]) ** 2)
    check("inner door bottom over the outer sill as it swings out", low - OPENING[1], .05)
    check("clear height, sill to open inner door", door_low - OPENING[1], 1.40)
    check("frame tie (0.14 wide) to the entry tunnel", .64 + .51 * (15.04 - OPENING[2]) / 2.44 - .07 / math.cos(math.atan(.51 / 2.44)) - OPENING[0], .03)
    check("hatch panel inside the chest outline", min(chest(z)[2] - y for y, z in HATCH), 0)
    check("hatch panel is the foremost part, at the outline's Y+2.30", max(y for y, z in HATCH) - 2.30, 0)
    check("hinge inside the chest outline", chest(14.60)[2] - HATCH_AXIS[0], 0)
    check("hatch sweep under the gantry's upper level", LEAF[4] - max(p[2] for p in outer), .50)


# --- 3 and 4. Collar, neck, head, backpack ------------------------------------
def collar_checks():
    print("\nCollar, neck and head (the head is fixed: no turn)")
    check("collar opening to head baseplate, side", .80 - .72, .05)
    check("collar opening to head baseplate, front and back", .70 - .62, .05)
    check("head shell lower edge over the collar", 15.68 - 15.62, .05)
    check("mask chin over the collar", 15.76 - 15.62, .05)
    check("lower side-bolt tool over the collar", 15.80 - .045 - 15.62, .10)
    check("collar underside over the neck bridge", 15.42 - 15.40, .02)
    check("helmet to pauldron at rest", 1.95 - 1.00, .50)


# --- 4 and 7. Backpack room, and the gantry as built -------------------------
# World (13 + X, 1.4 + Z, 26 - Y). Upper level at world Y 20.6 only; its supports end at 20.1.
LEAF = (-8.0, 8.0, 1.40, 2.60, 18.70, 20.30)                # closed front leaves
ROPE_FRONT, ROPE_REAR, BODY = 1.25, -2.30, .26              # rope lines (Y) and the player's radius
WALKWAY = (-8.0, 3.5, -5.70, -4.30, 18.70, 20.30)           # rear walkway
GRIP = (1.66, 2.10, -4.80, -.47, 9.25, 9.90)                # hip bearing arms and hooks
HEAD = (0, 1.00, -1.20, .90, 15.52, 17.40)                  # rear as drawn in the picture; 0.90 in the spec
HIP = [(1.80, -.90), (.60, -1.00)]                          # half width, rear Y: side armour, rear centre skirt; top Z10.45
FOREARM = [(.8, .51, .56), (3.0, .73, .73), (5.4, .73, .73), (7.4, .54, .54)]    # along the arm, half width, half depth


def pack_checks():
    print("\nBackpack room")
    check("rear plates to the backpack's front plane", min(c[2] for c in CHEST) - PACK["body"][3], 0)
    for k, b in PACK.items():
        check(k + " to the head", gap(b, HEAD), .30)
        check(k + " to the hip grip", gap(b, GRIP), .40)
        check(k + " to the rear walkway", gap(b, WALKWAY), .60)
    pts = []
    for (t0, w0, d0), (t1, w1, d1) in zip(FOREARM, FOREARM[1:]):
        for i in range(13):
            t, w, d = [lerp(p, q, i / 12) for p, q in ((t0, t1), (w0, w1), (d0, d1))]
            pts += [tuple(a - b for a, b in zip(arm(t, e, f), C)) for e in (-w, 0, w) for f in (-d, 0, d)]
    moved = [tuple(q[i] + C[i] for i in range(3)) for r in poses(**TRAVEL) for q in (app(r, p) for p in pts)]
    check("moving arm, elbow straight, to the whole backpack room", min(to_box(p, b) for p in moved for b in PACK.values()), .05)
    worst = 9
    for k in ("body", "bells"):                             # chest leaning back and turned over the hip
        x1, y0, y1, z0 = PACK[k][1], PACK[k][2], PACK[k][3], PACK[k][4]
        for lean in range(-10, 11, 2):
            for yaw in range(-25, 26, 5):
                a, w = math.radians(lean), math.radians(yaw)
                for y in [lerp(y0, y1, i / 10) for i in range(11)]:
                    for x in [lerp(-x1, x1, i / 20) for i in range(21)]:
                        yy, z = y * math.cos(a) + (z0 - 10.90) * math.sin(a), 10.90 - y * math.sin(a) + (z0 - 10.90) * math.cos(a)
                        px, py = x * math.cos(w) - yy * math.sin(w), x * math.sin(w) + yy * math.cos(w)
                        for hx, hy in HIP:
                            worst = min(worst, math.hypot(max(abs(px) - hx, 0), max(hy - py, 0), max(z - 10.45, 0)))
    check("lower edge to the fixed hip armour, lean 10 and turn 25 together", worst, .10)
    print("\nWorking from the ropes (reach 2.35)")
    eye = (.40, ROPE_FRONT, 15.30 + 1.63)
    for y in (.27, -.27):
        check(f"front rope to neck bolt at Y{y:+.2f}", 2.35 - math.dist(eye, (.27, y, 15.56)), .10)
    check("rear rope beside the towers, for the head's rear bolts", PACK["towers"][0] - .60 - BODY, .05)
    check("rope line needed outside the backpack, to the walkway edge", PACK["body"][2] - BODY - .10 + 4.30, .40)
    check("rope line needed in front of the chest is outside the closed leaf", 2.95 - BODY - .08 - LEAF[3], 0)
    check("that line to the chest front", 2.95 - BODY - max(c[3] for c in CHEST), .30)
    print(f"     today's front ropes hang {max(c[3] for c in CHEST) - ROPE_FRONT:.2f} inside the finished chest; "
          f"rear ropes {ROPE_REAR - PACK['body'][2]:.2f} inside the backpack room")
    print(f"     tallest load over the neck pin: {21.58 - 1.20 - (1.4 + 15.58 + .30):.2f}")


# --- Drawing -----------------------------------------------------------------
def draw(path):
    k, top = 100, 18.45
    out = []
    ox = [430, 1240]                                        # X0 of the front view, Y0 of the side view

    def pt(v, h, z):
        return f"{ox[v] + h * k:.0f},{(top - z) * k + 60:.0f}"

    def poly(v, pts, cls, mirror=False):
        for s in ((1, -1) if mirror else (1,)):
            out.append(f'<polygon class="{cls}" points="' + " ".join(pt(v, s * h, z) for h, z in pts) + '"/>')

    def rect(v, a, b, z0, z1, cls, mirror=False):
        poly(v, [(a, z0), (b, z0), (b, z1), (a, z1)], cls, mirror)

    def line(v, a, b, cls="lead"):
        out.append(f'<polyline class="{cls}" points="{pt(v, *a)} {pt(v, *b)}"/>')

    def text(v, h, z, words, anchor="start", cls=""):
        x, y = pt(v, h, z).split(",")
        out.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{words}</text>')

    def dim(v, a, b, z, words):
        line(v, (a, z), (b, z), "dim")
        text(v, (a + b) / 2, z + .06, words, "middle")

    # Front view
    right = [(w, z) for z, w, _, _ in CHEST]
    poly(0, right + [(-w, z) for w, z in reversed(right)], "armour")
    poly(0, [(1.95, 13.55), (1.95, 15.50), (3.10, 15.40), (3.62, 14.95), (3.62, 13.45), (3.10, 13.30)], "pauldron", True)
    rect(0, -1.00, 1.00, 15.68, 17.08, "armour")
    poly(0, [(-.92, 17.08), (-.6, 17.40), (.6, 17.40), (.92, 17.08)], "armour")
    rect(0, .80, 1.05, 15.42, 15.62, "frame", True)
    rect(0, -.72, .72, 15.40, 15.52, "frame")
    rect(0, -.48, .48, 14.85, 15.40, "frame")
    rect(0, *BEAM[:2], *BEAM[4:], "frame")
    rect(0, *ROOT[:2], *ROOT[4:], "root", True)
    for s in (1, -1):
        x, y = pt(0, s * C[0], C[2]).split(",")
        out.append(f'<circle class="root" cx="{x}" cy="{y}" r="43"/><circle class="ball" cx="{x}" cy="{y}" r="34"/>')
    for name, b in PACK.items():
        rect(0, b[0] or -b[1], b[1], *b[4:], "lip" if name == "forward lip" else "room", bool(b[0]))
    rect(0, -.60, .60, 12.86, 14.54, "hatch")
    rect(0, -.56, .56, OPENING[1], OPENING[2], "hidden")
    x, y = pt(0, 0, 11.95).split(",")
    out.append(f'<circle class="core" cx="{x}" cy="{y}" r="47"/>')
    rect(0, *DOCK[:2], *DOCK[4:], "hidden")
    dim(0, -3.62, 3.62, 17.75, "pauldrons 7.24")
    dim(0, -2.45, 2.45, 13.02, "")
    text(0, -2.4, 12.82, "shoulder centres 4.90")
    line(0, (-2.45, 14.4), (-2.45, 13.02))
    line(0, (2.45, 14.4), (2.45, 13.02))
    dim(0, -2.40, 2.40, 14.80, "")
    text(0, 1.0, 14.86, "chest 4.80", "middle")
    dim(0, 1.0, 1.95, 16.2, ".95")
    text(0, 0, 13.6, "hatch 1.20 x 1.68", "middle")
    text(0, 0, 11.9, "core", "middle")
    text(0, -2.3, 12.35, "backpack room", "end")
    text(0, -2.3, 12.15, "behind (green)", "end")
    text(0, 2.35, 11.36, "chest seat Z11.30")
    line(0, (1.05, 11.30), (3.7, 11.30))
    text(0, 1.15, 15.72, "collar top 15.62")
    # Side view
    front, back = [(f, z) for z, _, _, f in CHEST], [(r, z) for z, _, r, _ in CHEST]
    poly(1, front + back[::-1], "armour")
    poly(1, [(-.90, 15.68), (-.90, 17.08), (-.70, 17.40), (.52, 17.40), (.70, 17.08), (.90, 16.92), (.90, 15.76), (.58, 15.68)], "armour")
    rect(1, *CAPSULE[2:], "capsule")
    rect(1, *BEAM[2:], "frame")
    rect(1, -.95, .48, 14.85, 15.40, "frame")
    rect(1, -.62, .62, 15.40, 15.52, "frame")
    for name, b in PACK.items():
        rect(1, *b[2:], "lip" if name == "forward lip" else "room")
    rect(1, *BACK_FRAME[0][2:], "frame")
    rect(1, *DOCK[2:], "hidden")
    rect(1, -1.03, .57, 11.53, 12.37, "core")
    rect(1, -1.16, -1.03, 11.48, 12.42, "core")
    rect(1, DOOR_ROOM, -1.16, 11.48, 12.42, "door")
    rect(1, *TUNNEL, *OPENING[1:], "capsule")
    poly(1, HATCH, "hatch")
    poly(1, [p[1:] for p in swing(HATCH_AXIS, HATCH, HATCH_STOP)[-len(HATCH):]], "hatch")
    poly(1, [p[1:] for p in swing(DOOR_AXIS, DOOR, 90)[-4:]], "hidden")
    out.append('<polyline class="sweep" points="' + " ".join(pt(1, *p[1:]) for p in swing(HATCH_AXIS, HATCH[2:3], HATCH_STOP)) + '"/>')
    for i in (1, 2):
        for row in PICTURE:
            if row[i] is not None:
                x, y = pt(1, row[i], row[0]).split(",")
                out.append(f'<circle class="pic" cx="{x}" cy="{y}" r="4"/>')
    rect(1, -.95, .95, 13.30, 15.50, "hidden")
    text(1, 0, 13.42, "pauldron 1.90 deep", "middle")
    text(1, .22, 13.95, "cockpit", "middle")
    text(1, 1.53, 13.65, "way in", "middle")
    text(1, -.25, 11.9, "core axis Z11.95", "middle")
    text(1, -2.5, 13.9, "backpack room", "middle")
    text(1, -2.5, 16.6, "beside the head", "middle")
    text(1, -2.5, 16.4, "only, |X| over 0.95", "middle")
    text(1, -3.45, 11.95, "core door room to Y-1.46")
    line(1, (-1.75, 11.98), (-1.32, 11.95))
    text(1, 2.45, 14.86, "open hatch to Y+3.9")
    text(1, 2.45, 13.6, "blue dots: the")
    text(1, 2.45, 13.4, "approved picture")
    dim(1, -1.50, 2.30, 10.85, "chest depth 3.80")
    line(1, (-1.50, 12.6), (-1.50, 10.85))
    line(1, (2.30, 14.3), (2.30, 10.85))
    text(1, -1.50, 10.62, "Y-1.50", "middle")
    text(1, 2.30, 10.62, "Y+2.30", "middle")
    text(1, 0, 10.62, "Y0", "middle")
    line(1, (0, 14.4), (0, 10.75))
    style = ("text{font:15px Arial,sans-serif;fill:#223}polygon,circle{stroke:#445;stroke-width:1.5}"
             ".armour{fill:#eee8dc;fill-opacity:.75}.pauldron{fill:#ded6c6;fill-opacity:.55}.frame{fill:#8b9198}"
             ".root{fill:#6d8fb5}.ball{fill:#c9d7e6}.capsule{fill:#cfe3f0}.hatch{fill:#5a5f66;fill-opacity:.6}"
             ".room{fill:#9cc79c;fill-opacity:.22;stroke:#4d8a4d;stroke-dasharray:8 4}.lip{fill:#9cc79c;fill-opacity:.45;stroke:#4d8a4d}"
             ".door{fill:#f3d6a4}circle.pic{fill:#1565d8;stroke:none}"
             ".core{fill:#e8a94c}polygon.hidden{fill:none;stroke-dasharray:6 4}"
             ".sweep,.lead,.dim{fill:none;stroke:#b0502c;stroke-width:1.3}.lead{stroke:#99a;stroke-dasharray:3 3}"
             ".sweep{stroke-dasharray:6 4}.h{font-size:19px;font-weight:700}")
    text(0, -3.9, 18.6, "Front", cls="h")
    text(1, -3.5, 18.6, "Side (front of robot to the right)", cls="h")
    with open(path, "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1660 880" role="img">\n'
                "<title>Upper-body interfaces, metres</title>\n"
                f"<style>{style}</style>\n<rect width=\"1660\" height=\"880\" fill=\"#fff\"/>\n" + "\n".join(out) + "\n</svg>\n")


def main():
    if "--svg" in sys.argv:
        draw(__file__.replace("upper_body_clearances.py", "upper-body-interfaces.svg"))
    picture_checks()
    core_checks()
    shoulder_checks()
    hatch_checks()
    collar_checks()
    pack_checks()
    print()
    print("FAILED: " + ", ".join(FAILS) if FAILS else "All checks pass")
    return bool(FAILS)


if __name__ == "__main__":
    sys.exit(main())
