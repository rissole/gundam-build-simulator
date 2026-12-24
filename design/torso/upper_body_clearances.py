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


# Chest armour outline of the approved silhouette mannequin:
# (z, half width, rear y, front y)
CHEST = [(11.40, 1.05, -1.00, .95), (12.30, 1.45, -1.20, 1.15), (13.10, 2.05, -1.20, 1.55),
         (14.80, 2.40, -1.15, 1.65), (15.35, 2.05, -1.00, 1.55), (15.62, 1.05, -.80, .90)]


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
BACKPACK = (-1.20, 1.20, -2.20, -1.20, 11.30, 14.10)


def core_checks():
    print("Core dock and corridor")
    check("dock to capsule floor", gap(DOCK, CAPSULE), .10)
    check("dock to spine lower limb", gap(DOCK, (1.08, 1.32, -1.10, -.82, 11.38, 12.95)), .10)
    check("dock to rear waist-bolt window", gap(DOCK, (.72, 1.00, -1.20, -.75, 11.40, 12.40)), .10)
    check("dock floor to spine spreader foot", DOCK[4] - 11.38, .05)
    check("dock nose to chest front skin (0.10 thick)", chest(11.43)[2] - .10 - DOCK[3], .10)
    check("core rear to closed backpack", CORE[2] - BACKPACK[3], .04)
    check("corridor to spine lower limb", gap(CORRIDOR, (1.08, 1.32, -1.10, -.82, 11.38, 12.95)), .10)
    check("corridor to spine foot", gap(CORRIDOR, (.72, 1.32, -1.10, -.44, 11.30, 11.38)), .05)
    check("corridor to spine header", 12.70 - CORRIDOR[5], .10)
    check("corridor to closed backpack strut pivot", 1.01 - CORRIDOR[1], .10)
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
REAR_WING = (1.58, 2.40, -1.15, -1.09, 13.25, 15.20)
FRONT_WING = (1.58, 2.40, 1.10, 1.65, 13.25, 15.35)
BAY_FLOOR = (0.0, 2.13, -1.20, 1.65, 13.0, 13.25)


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
                    ("backpack opening sweep", (0, 1.30, -4.30, -1.10, 11.2, 15.2))]:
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
HATCH_AXIS, HATCH = (1.60, 14.60), (1.55, 1.65, 12.86, 14.56)      # (y, z); panel y0, y1, z0, z1
DOOR_AXIS, DOOR = (1.03, 14.44), (1.00, 1.05, 12.97, 14.42)
OPENING = (.56, 12.90, 14.50)                                       # half width, sill, head


def swing(axis, panel):
    pts = []
    for d in range(0, 91):
        a = math.radians(d)
        for y in panel[:2]:
            for z in panel[2:]:
                dy, dz = y - axis[0], z - axis[1]
                pts.append((d, axis[0] + dy * math.cos(a) - dz * math.sin(a), axis[1] + dy * math.sin(a) + dz * math.cos(a)))
    return pts


def hatch_checks():
    print("\nSternum hatch and inner door")
    outer, inner = swing(HATCH_AXIS, HATCH), swing(DOOR_AXIS, DOOR)
    print(f"     outer sweep to Y {max(p[1] for p in outer):.3f}, Z {max(p[2] for p in outer):.3f}; "
          f"inner door to Y {max(p[1] for p in inner):.3f}")
    canopy = min(p[2] for p in outer if p[0] == 90)
    door_top = max(p[2] for p in inner)
    check("open inner door under the open hatch", canopy - door_top, .05)
    check("inner door under the opening head", OPENING[2] - door_top, .03)
    check("inner door to opening sides", OPENING[0] - .50, .05)
    reach = DOOR_AXIS[1] - DOOR[2]
    low = DOOR_AXIS[1] - math.sqrt(reach ** 2 - (HATCH[0] - DOOR_AXIS[0]) ** 2)
    check("inner door bottom over the outer sill as it swings out", low - OPENING[1], .05)
    check("clear height, sill to open inner door", min(p[2] for p in inner if p[0] == 90) - OPENING[1], 1.40)
    check("frame tie (0.14 wide) to the entry tunnel", .64 + .51 * .15 / 2.2 - .07 / math.cos(math.atan(.51 / 2.2)) - OPENING[0], .03)
    check("hatch sweep to a head-level deck at Z14.80", 14.80 - max(p[2] for p in outer), .10)
    check("headroom on the Z12.60 deck under the open hatch", canopy - 12.60, 1.80)
    check("headroom on the Z12.60 deck under the open inner door", min(p[2] for p in inner if p[0] == 90) - 12.60, 1.80)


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
    for name, eye, bolt in [("front neck bolt, front deck", (.27, 2.05, 16.63), (.27, .27, 15.56)),
                            ("rear neck bolt, rear deck", (1.60, -1.50, 16.63), (.27, -.27, 15.56))]:
        check("reach left (2.35) to " + name, 2.35 - math.dist(eye, bolt), .10)
    print("\nBackpack")
    rear = chest(14.10)[1]
    check("hinge axis outside the chest rear skin", rear + 1.20, .02)
    check("chest rear to backpack front plane", min(c[2] for c in CHEST) + 1.20, 0)
    check("head shells over the open backpack allowance", 15.52 - 15.20, .20)


# --- Drawing -----------------------------------------------------------------
def draw(path):
    k, top = 100, 18.35
    out = []
    ox = [430, 1190]                                        # X0 of the front view, Y0 of the side view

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
    rect(0, *BACKPACK[:2], *BACKPACK[4:], "hidden")
    rect(0, -.60, .60, HATCH[2], HATCH[3], "hatch")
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
    text(0, 0, 13.6, "hatch 1.20 x 1.70", "middle")
    text(0, 0, 11.9, "core", "middle")
    text(0, -1.25, 11.36, "backpack 2.40 behind", "end")
    text(0, 2.2, 11.36, "chest seat Z11.30")
    line(0, (1.05, 11.30), (3.9, 11.30))
    text(0, 1.15, 15.72, "collar top 15.62")
    # Side view
    front, back = [(f, z) for z, _, _, f in CHEST], [(r, z) for z, _, r, _ in CHEST]
    poly(1, front + back[::-1], "armour")
    poly(1, [(-.90, 15.68), (-.90, 17.08), (-.70, 17.40), (.52, 17.40), (.70, 17.08), (.90, 16.92), (.90, 15.76), (.58, 15.68)], "armour")
    rect(1, *CAPSULE[2:], "capsule")
    rect(1, *BEAM[2:], "frame")
    rect(1, -.95, .48, 14.85, 15.40, "frame")
    rect(1, -.62, .62, 15.40, 15.52, "frame")
    rect(1, *BACKPACK[2:], "pauldron")
    rect(1, *DOCK[2:], "hidden")
    rect(1, -1.03, .57, 11.53, 12.37, "core")
    rect(1, -1.16, -1.03, 11.48, 12.42, "core")
    rect(1, *HATCH, "hatch")
    d = math.radians(90)
    rect(1, 1.64, 3.34, 14.55, 14.65, "hatch")
    rect(1, 1.05, 2.50, 14.41, 14.46, "hidden")
    arc = [(1.60 + 1.741 * math.sin(a * d / 12), 14.60 - 1.741 * math.cos(a * d / 12)) for a in range(13)]
    out.append('<polyline class="sweep" points="' + " ".join(pt(1, *p) for p in arc) + '"/>')
    rect(1, -.95, .95, 13.30, 15.50, "hidden")
    text(1, 0, 13.42, "pauldron 1.90 deep", "middle")
    text(1, .22, 13.95, "cockpit", "middle")
    text(1, -.25, 11.9, "core axis Z11.95", "middle")
    text(1, -1.72, 12.7, "backpack", "middle")
    text(1, 1.75, 14.75, "open hatch to Y+3.34")
    text(1, 1.75, 13.6, "hinge Y+1.60, Z14.60")
    line(1, (1.60, 14.60), (1.75, 13.75))
    text(1, -1.35, 14.22, "backpack hinge Y-1.20, Z14.10", "end")
    dim(1, -1.20, 1.65, 11.05, "chest depth 2.85")
    line(1, (-1.20, 12.3), (-1.20, 11.05))
    line(1, (1.65, 14.8), (1.65, 11.05))
    dim(1, 1.12, 1.65, 13.15, "")
    text(1, 1.75, 13.1, "armour stands .53 off the frame")
    line(1, (-3.1, 11.95), (-2.25, 11.95), "dim")
    text(1, -3.1, 12.03, "core in")
    style = ("text{font:15px Arial,sans-serif;fill:#223}polygon,circle{stroke:#445;stroke-width:1.5}"
             ".armour{fill:#eee8dc;fill-opacity:.75}.pauldron{fill:#ded6c6;fill-opacity:.55}.frame{fill:#8b9198}"
             ".root{fill:#6d8fb5}.ball{fill:#c9d7e6}.capsule{fill:#cfe3f0}.hatch{fill:#5a5f66;fill-opacity:.6}"
             ".core{fill:#e8a94c}polygon.hidden{fill:none;stroke-dasharray:6 4}"
             ".sweep,.lead,.dim{fill:none;stroke:#b0502c;stroke-width:1.3}.lead{stroke:#99a;stroke-dasharray:3 3}"
             ".sweep{stroke-dasharray:6 4}.h{font-size:19px;font-weight:700}")
    text(0, -3.9, 18.5, "Front", cls="h")
    text(1, -3.1, 18.5, "Side (front of robot to the right)", cls="h")
    with open(path, "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1580 820" role="img">\n'
                "<title>Upper-body interfaces, metres</title>\n"
                f"<style>{style}</style>\n<rect width=\"1580\" height=\"820\" fill=\"#fff\"/>\n" + "\n".join(out) + "\n</svg>\n")


def main():
    if "--svg" in sys.argv:
        draw(__file__.replace("upper_body_clearances.py", "upper-body-interfaces.svg"))
    core_checks()
    shoulder_checks()
    hatch_checks()
    collar_checks()
    print()
    print("FAILED: " + ", ".join(FAILS) if FAILS else "All checks pass")
    return bool(FAILS)


if __name__ == "__main__":
    sys.exit(main())
