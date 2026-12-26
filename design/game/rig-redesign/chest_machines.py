#!/usr/bin/env python3
"""The chest's machines: their space in numbers, checked against the chest's real pieces.

    python3 design/game/rig-redesign/chest_machines.py [lift] [trestles] [hoist]      all three without a name, about a minute

Writes models/rigs/<chest-lift, chest-trestles, floor-hoist>/spec.json, which models/rigs/rig_check.py holds the finished models against.
Axes as in the game, metres: x the robot's right, y up, z its BACK (z = -Y of the robot). The lift's origin is the chest's middle on the hall floor, world (-7.4, 0, 10.4), not turned.
A model's space is a list of boxes (x0, x1, y0, y1, z0, z1) from its own origin; nothing of it may stand outside them.
"""
import json, math, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
CHEST = os.path.join(ROOT, "design/torso/chest")
SEAT = 11.30                                       # robot height of the chest's underside
UP, DOWN = 1.00, -1.10                             # the head's seat over the hall floor
PRESS = .44                                        # the head meets the floor plate's rubber rings this far under its seat
OPEN = (1.65, -1.30, 1.45)                         # the pit: half width, front, rear
POST = (3.90, -2.95)                               # the pendant's post
BOOM_Y, BOOM_R = 2.50, .96
plate_top = lambda seat: min(0, seat-PRESS)

def both(x0, x1, y0, y1, z0, z1, xs=1, zs=1):
    """A box and its mirror images across x and/or z."""
    return [(*sorted((a*x0, a*x1)), y0, y1, *sorted((b*z0, b*z1))) for a in ((1, -1) if xs else (1,)) for b in ((1, -1) if zs else (1,))]

HEAD = both(.72, 1.00, -.10, 0, .44, .72)+both(.881, .959, -.10, .12, .191, .309)+both(.72, 1.00, -.28, -.10, .44, .72)+both(.865, 1.00, -.28, -.10, -.44, .44, zs=0) \
    +both(-.72, .72, -.28, -.10, .44, .72, xs=0)+both(.60, .866, -.28, -.16, .28, .44)+both(.69, 1.03, -.32, -.28, .41, .75)+both(.75, .97, -1.30, -.28, .47, .69)
PLATE = [(-1.635, 1.635, -.12, 0, -1.285, 1.435)]+both(.69, 1.03, 0, .12, .41, .75)+both(1.52, 1.71, -.22, -.10, .85, .95)
PIT = both(1.65, 1.77, -1.80, .003, -1.42, 1.57, zs=0)+[(-1.77, 1.77, -1.80, .003, -1.42, -1.30), (-1.77, 1.77, -1.80, .003, 1.45, 1.57)]
GROUND = both(.58, .69, -.04, .002, -4.90, -1.42, zs=0)+both(.56, .71, 0, .10, -4.90, -4.80, zs=0)+[(3.52, 3.72, -.03, .004, -2.75, -.19), (1.77, 3.72, -.03, .004, -.41, -.19)]
POWER = [(-.05, .05, 0, 2.50, -.05, .05), (-.16, .16, 0, .20, -.16, .16), (-.08, .08, 2.40, 2.50, -.08, .08), (-.175, -.05, 1.48, 1.64, -.07, .07), (-.03, .03, 0, 2.48, -.10, -.05),
         (-.30, .30, 0, .76, -.66, -.20), (-.36, .02, 0, .50, -.30, .20), (-.38, -.18, 0, .10, .12, .28)]
BOOM = [(-.09, .09, 0, .22, -.09, .09), (-.045, .045, -.02, .20, -.90, .09), (-.035, .035, .15, .42, -.62, .06), (-.11, .11, -.17, .12, -.95, -.72)]
PENDANT = [(-.055, .055, -.14, .14, -.045, .055), (-.022, .022, .13, .24, -.022, .022)]
ROD = [(s*.86, t*.58) for s in (1, -1) for t in (1, -1)]
SPEC = {
    "lift_head": dict(space=HEAD, tris=9000, nodes={"Head": (0, 0, 0)}, seats=[(s*.86, t*.70, 0) for s in (1, -1) for t in (1, -1)]+[(s*.92, t*.25, .12) for s in (1, -1) for t in (1, -1)],
                      clear=[dict(at=(s*.80, 0), r=.05, y=(-.15, .2)) for s in (1, -1)]),
    "lift_plate": dict(space=PLATE, tris=6000, nodes={"Plate": (0, 0, 0)}, seats=[(0, 0, 0), (1.3, 1.2, 0), (-1.3, -1.1, 0)]+[(s*1.0, t*.58, .12) for s in (1, -1) for t in (1, -1)]+[(s*1.68, t*.90, -.10) for s in (1, -1) for t in (1, -1)], clear=[dict(at=p, r=.112, y=(-.2, .2)) for p in ROD]),
    "lift_pit": dict(space=PIT, tris=6000, nodes={"Pit": (0, 0, 0)}, seats=[(1.70, .3, .003), (-1.70, .3, .003), (0, -1.36, .003), (0, 1.50, .003)],
                     empty=[(-1.645, 1.645, -1.80, .01, -1.295, 1.445)]+both(1.60, 1.715, -1.80, -.101, .84, .96)),
    "lift_ground": dict(space=GROUND, tris=1500, nodes={"Ground": (0, 0, 0)}, seats=[(.605, -3, .002), (-.665, -3, .002), (3.62, -1.5, .004), (2.5, -.3, .004)], loose=True),
    "lift_power": dict(space=POWER, tris=9000, nodes={"Power": (0, 0, 0), "Lamp": (-.16, 1.56, 0)}, seats=[], own=["Lamp"]),
    "lift_boom": dict(space=BOOM, tris=3000, nodes={"Boom": (0, 0, 0), "Cable_Out": (0, -.17, -.84)}, seats=[]),
    "lift_pendant": dict(space=PENDANT, tris=2500, nodes={"Pendant": (0, 0, 0), "Up": (0, .055, .045), "Down": (0, -.045, .045), "Lamp": (0, .112, .045), "Cable": (0, .24, 0), "Hand": (0, 0, 0)}, seats=[], own=["Up", "Down", "Lamp"])}
POSES = {pose: {"lift_head": (0, seat, 0), "lift_plate": (0, plate_top(seat), 0), "lift_pit": (0, 0, 0), "lift_ground": (0, 0, 0), "lift_power": (POST[0], 0, POST[1]), "lift_boom": (POST[0], BOOM_Y, POST[1]),
                "lift_pendant": (POST[0], 1.25, POST[1]-.84, 180)} for pose, seat in (("up", UP), ("half", .20), ("down", DOWN))}
SHEET = dict(hole=(-1.75, 1.75, -1.40, 1.55), eyes=((.5, 3.2, -9.5), (-3.4, 2.4, 4.2)), at=(2, .6, -1.5), man=(4.7, -4.5))      # rig_check.py's picture: cut-out in the floor, two eyes, what they look at, a person for scale
BAD = []
def ok(name, value, need=0.0):
    good = value >= need-1e-9; BAD.extend([] if good else [name]); print(f"{'ok  ' if good else 'FAIL'} {name}: {value:.3f} (needs {need:.3f})")
def gap(a, b): return max(max(a[2*i]-b[2*i+1], b[2*i]-a[2*i+1]) for i in range(3))
def shift(b, o): return tuple(b[k]+o[k//2] for k in range(6))
def least(A, oa, B, ob): return min(gap(shift(a, oa), shift(b, ob)) for a in A for b in B)

def lift():
    print("The lift, by itself")
    steps = [UP-i*.02 for i in range(106)]
    ok("floor plate to the pit's walls", OPEN[0]-1.635, .015)
    ok("its shoes in their channels, sideways", 1.715-1.71, .005)
    shoe, edge = max(b[3] for b in PLATE if b[2] < -.2), min(b[3] for b in SPEC["lift_pit"]["empty"][1:])
    print(f"     flush, the shoes' tops ({shoe:.2f}) meet the steel edge over their channels ({edge:.2f})"); ok("shoes stop no lower than flush", .002-abs(shoe-edge))
    ok("rods reach through the plate at every height", min(plate_top(s)-.12-(s-1.30) for s in steps), .03)
    ok("frame over the plate at every height", min((s-.28)-(plate_top(s)) for s in steps), .15)
    ok("plate over the end of the pit's walls when down", plate_top(DOWN)-.22-(-1.80), .03)
    ok("boom to the finished chest, turning full circle", math.hypot(POST[0]-2.99, POST[1]+2.30)-BOOM_R, .10)
    ok("post and power pack inside the lift's ground, side", 4.20-(POST[0]+.30)); ok("  front", 5.10-(-POST[1]+.66))
    ok("way between pit and post for the parts trolley, 0.9 wide", POST[0]-.38-1.77, 1.2); ok("  for a person, once the finished chest hangs out over it", POST[0]-.38-2.99, .52)
    print("     plate moves for the last %.2f m of the head's %.2f m" % (PRESS-DOWN, UP-DOWN))

def cuts(p, q, b, skin=.002):
    """Does the straight line p-q pass through box b, more than a skin deep?"""
    lo, hi = 0.0, 1.0
    for i in range(3):
        a0, a1, d = b[2*i]+skin, b[2*i+1]-skin, q[i]-p[i]
        if abs(d) < 1e-9:
            if not a0 < p[i] < a1: return False
            continue
        u, v = sorted(((a0-p[i])/d, (a1-p[i])/d)); lo, hi = max(lo, u), min(hi, v)
    return lo < hi
EYES, HAND = (1.63, .93), 2.35                     # the player's eyes, standing and crouched; how far a hand reaches
LINE = (3.25, -2.56, 1.76)                         # the painted yellow line: half width, front, rear
HOOK = (POST[0], 1.25, POST[1]-.84)                # the pendant at rest: the boom points to the front, away from the chest

def crane():
    print("\nCrane loads and the pendant's post")                              # every trip of workshop-upper-body/plan.py swept against the post alone, 2026-12-26: nothing nearer than this
    top = BOOM_Y+max(b[3] for b in BOOM); turn = lambda x, z: math.hypot(max(0, abs(POST[0]-x[0])-x[1]), max(0, abs(POST[1]-z[0])-z[1]))-BOOM_R
    ok("a load passing over, 7.00 up with the ride deck 1.72 under it, to the boom's top", 7-1.72-top, 1)
    ok("  the ride deck as it lowers beams and armour, from the side, to the turning boom", turn((2.40, .60), (0, .60)), 1)
    rest = [shift(b, (POST[0], BOOM_Y, POST[1])) for b in BOOM]
    ok("  the finished chest going straight up, to the boom at rest", min(gap(b, (-2.99, 2.99, 0, 9, -2.30, 1.50)) for b in rest), .5)

def room(kit, S):
    print("\nRoom for tools, and sight")
    R = lambda b: (b[0], b[1], -b[5], -b[4], b[2], b[3]); tight, dark, n = set(), set(), 0       # robot axes, heights from the head's seat
    for name in ("base", "mounts", "skeleton", "neck", "dock", "coreframe"):
        for g in S[name].pages:
            if not g.where.startswith("lift"): continue
            seat = DOWN if g.where == "lift down" else UP; at = lambda b, y: tuple(v+(y if i > 3 else 0) for i, v in enumerate(R(b)))
            wall = [at(b, SEAT) for b in HEAD]+[at(b, SEAT-seat+plate_top(seat)) for b in PLATE]; ground = SEAT-seat
            spots = [(x*.1, y*.1) for x in range(-34, 35, 2) for y in range(-24, 33, 2) if abs(x*.1) > 1.70 or y*.1 > 1.40 or y*.1 < -1.60]
            for p in S[name].on(g):
                if p.tool in ("hand", "crane", "hoist", "trolley") or len(p.way) < 2 or not any(p.way[0]): continue
                for q in p.placed:
                    d = kit._unit(tuple(p.way[-2][k]*q.flip[k] for k in range(3))); c = [(a+b)/2 for a, b in zip(q.lo, q.hi)]; half = sum(abs(d[k])*(q.hi[k]-q.lo[k])/2 for k in range(3))
                    tip = tuple(c[k]+d[k]*(half+.002) for k in range(3)); n += 1
                    if any(kit.meet(kit._Wall(kit.rod(tip, d, .20, .025), "tool"), kit._Wall(kit.box(*b), "lift"), (0, 0, 0)) for b in wall if min(abs(tip[2]-b[4]), abs(tip[2]-b[5])) < .5): tight.add(f"{name} {g.id} {p.pn}")
                    aim = tuple(tip[k]+d[k]*.01 for k in range(3))
                    if not any(math.dist((x, y, ground+e), aim) < HAND and not any(cuts((x, y, ground+e), aim, b) for b in wall) for e in EYES for x, y in spots): dark.add(f"{name} {g.id} {p.pn}")
    ok(f"screws, nuts and pins of {n} whose tool, 0.05 thick and 0.20 long, meets the lift: "+(", ".join(sorted(tight)) or "none"), -len(tight))
    ok("  that the lift hides from every place within reach: "+(", ".join(sorted(dark)) or "none"), -len(dark))
    post = [shift(b, (POST[0], 0, POST[1])) for b in POWER]; sees = lambda x, z, to: not any(cuts((x, EYES[0], z), to, b) for b in post)
    spots = [(x*.1, z*.1) for x in range(5, 71, 2) for z in range(-68, 1, 2) if (x*.1 > LINE[0] or z*.1 < LINE[1]) and not any(b[0]-.3 < x*.1 < b[1]+.3 and b[4]-.3 < z*.1 < b[5]+.3 for b in post)]
    near = [s for s in spots if math.dist((s[0], EYES[0], s[1]), HOOK) < HAND]; ok(f"share of the {len(near)} places within reach of the hanging pendant that see it", sum(sees(*s, HOOK) for s in near)/len(near), .85)
    hold = [s for s in spots if math.hypot(s[0]-POST[0], s[1]-POST[1]) < 5]
    for t, to in (("the floor plate's middle", (0, 0, 0)), ("the head at the top, near corner", (.86, UP, -.58)), ("the chest's front corner", (2.99, 1.2, -2.30))): ok(f"  of the {len(hold)} places to hold it from that see {t} past the post and pack", sum(sees(*s, to) for s in hold)/len(hold), .85)

def chest():
    print("\nAgainst the chest, piece by piece")
    sys.path[:0] = [os.path.join(CHEST, "parts"), CHEST]; os.chdir(os.path.join(CHEST, "parts"))
    import kit, whole
    S = whole.subs(); R = lambda b: kit.box(b[0], b[1], -b[5], -b[4], SEAT+b[2], SEAT+b[3])                # a box of the head as the chest sees it
    head = [kit._Wall(R(b), "the head") for b in HEAD]; near = []
    for n in ("base", "mounts", "skeleton", "neck", "dock", "coreframe"):
        for p in S[n].pieces:
            for q in p.placed:
                if q.lo[2] < SEAT+.13 and any(kit.meet(q, h, (0, 0, .0005)) for h in head): near.append(f"{q.key} {p.name}")
    ok("pieces that stand in the head: "+(", ".join(sorted(set(near))) or "none"), -len(near))
    low = [(n, p, q) for n in ("base", "mounts", "skeleton", "neck", "dock", "coreframe", "sockets", "backs", "front", "top") for p in S[n].pieces for q in p.placed if q.lo[2] < 12.41]
    for t, f in (("sides", lambda q: OPEN[0]-max(q.hi[0], -q.lo[0])), ("rear edge", lambda q: OPEN[2]+q.lo[1]), ("front edge", lambda q: -OPEN[1]-q.hi[1])):
        n, p, q = min(low, key=lambda t: f(t[2])); ok(f"what goes down into the pit, to its {t}: {n} {p.pn} {p.name}", f(q), .04)
    print(f"     the pit's rear edge was at 1.25; the core frame reaches {max(-q.lo[1] for *_, q in low):.2f}, so it is at {OPEN[2]:.2f} now")
    reach = {}
    for n, pages, floor in (("base", None, 10.30), ("skeleton", None, 12.40), ("neck", ("land",), 12.40)):
        for g in S[n].pages:
            if pages and g.id not in pages or not g.where.startswith("lift"): continue
            z = (12.40 if g.where == "lift down" else 10.30)+1.63
            for p in S[n].on(g):
                for q in p.placed:
                    c = [(a+b)/2 for a, b in zip(q.lo, q.hi)]; t = [min(max(v, l), h) for v, l, h in zip((c[0], c[1], z), q.lo, q.hi)]
                    e = min(((x, y) for x in [i*.1 for i in range(-26, 27)] for y in [j*.1 for j in range(-24, 25)] if abs(x) > 1.62 or y > 1.55 or y < -1.72 or (g.where == "lift down" and abs(x) < .9 and -.7 < y < .9)), key=lambda s: math.dist((*s, z), t))
                    d = math.dist((*e, z), t); reach[f"{n} {g.id}"] = max(reach.get(f"{n} {g.id}", (0,)), (d, p.name))
    far = sorted(reach.items(), key=lambda r: -r[1][0]); print("     longest reaches: "+", ".join(f"{k} {v[0]:.2f} ({v[1]})" for k, v in far[:6])); ok("the game's reach, 2.35, on every page built at the lift", 2.35-far[0][1][0])
    room(kit, S)

# ---------------------------------------------------------------- the pair of trestles, their four shoes, the two timbers
# The pair's own axes: the middle between the two, on the floor; z the neck's back, as in the hall. The neck's Y-0.085 lies over it.
PAIR, TOP, APART = (-4.12, 2.40), 1.00, .89                             # in the hall; height; from beam to beam, middle to middle
AT = [(0, 0, t*APART/2) for t in (-1, 1)]                              # the two trestles, beams along x
RACK, HANG = .45, .17                                                  # the stretcher has the beam's own head, so the shoes hang there when not at work
TRESTLE = [(-.50, .50, .88, TOP, -.05, .05), (-.29, .29, .33, RACK, -.05, .05)]+both(.29, .37, .02, .88, -.04, .04, zs=0)+both(.14, .29, .72, .88, -.02, .02, zs=0)+both(.37, .47, .80, .88, -.02, .02, zs=0) \
    +both(.28, .38, .03, .11, -.30, .30, zs=0)+both(.28, .38, 0, .04, .20, .30)+both(.31, .35, .11, .28, .04, .16)
WEB, AWAY = .028, .25                                                  # a shoe's gap and how far from the middle it stands; a long web is 0.024 thick
SHOE = both(WEB/2, .038, -.06, .12, -.064, .064, zs=0)+both(-.038, .038, -.06, -.002, .052, .064, xs=0)+both(-.038, .038, -.06, -.024, .034, .064, xs=0)+[(-.02, .02, -.11, -.004, .060, .095), (.036, .13, .03, .09, -.03, .03)]
TIMBER = [(-.60, .60, 0, .10, -.05, .05)]
FOOT_AT, TIMBERS_IN, TIMBERS_ON = 1.40, .24, .54                       # the timbers on the floor behind the pair, along x; their spacing there and across the beams
turned = lambda b: (-b[1], -b[0], b[2], b[3], -b[5], -b[4])            # half a turn about y
quarter = lambda b: (b[4], b[5], b[2], b[3], -b[1], -b[0])
T_SPEC = {
    "trestle": dict(space=TRESTLE, tris=6000, nodes={"Trestle": (0, 0, 0)}, seats=[(0, 0, TOP), (.27, .03, TOP), (-.47, -.03, TOP), (.17, 0, RACK), (-.17, 0, RACK)], mat="slate",
                    empty=both(.19, .31, .94, .977, .021, .055)+both(.11, .23, .39, .427, .021, .055)),
    "trestle_shoe": dict(space=SHOE, tris=2000, nodes={"Shoe": (0, 0, 0), "Knob": (.10, .06, 0), "Latch": (0, -.03, .066)}, seats=[(.026, 0, .12), (-.026, 0, .12)], own=["Knob", "Latch"], mat="yellow",
                         empty=[(-.045, .045, -.0225, .001, -.0505, .0505), (-WEB/2, WEB/2, 0, .13, -.07, .07)]),
    "timber": dict(space=TIMBER, tris=700, nodes={"Timber": (0, 0, 0)}, seats=[(0, 0, .10), (.45, .02, .10), (-.45, -.02, .10)], mat="bronze")}
def pair(): return {f"trestle#{i}": AT[i] for i in (0, 1)}
def racked(): return {f"trestle_shoe#{i}{j}": (s*HANG, RACK, AT[i][2], 180 if s > 0 else 0) for i in (0, 1) for j, s in enumerate((1, -1))}
SHOES_AT = [(s*AWAY, TOP, z, 0 if s > 0 else 180) for *_, z in AT for s in (1, -1)]                       # knobs outward
T_POSES = {"webs": {**pair(), **{f"trestle_shoe#{i}": p for i, p in enumerate(SHOES_AT)}, **{f"timber#{i}": (0, 0, FOOT_AT+t*TIMBERS_IN/2) for i, t in enumerate((-1, 1))}},
           "walls": {**pair(), **racked(), **{f"timber#{i}": (0, 0, FOOT_AT+t*TIMBERS_IN/2) for i, t in enumerate((-1, 1))}},
           "rings": {**pair(), **racked(), **{f"timber#{i}": (t*TIMBERS_ON/2, TOP, 0, 90) for i, t in enumerate((-1, 1))}}}
T_GHOST = {"webs": [(s*.238, s*.262, 1.00, 1.44, -.54, .84) if s > 0 else (-.262, -.238, 1.00, 1.44, -.54, .84) for s in (1, -1)], "walls": [(-.48, .48, 1.00, 1.49, -.565, .865), (-.48, .48, .10, .285, FOOT_AT-.15, FOOT_AT+.15)],
           "rings": [(-.4725, .4725, 1.10, 1.29, .02, .50), (-.4725, .4725, 1.10, 1.29, -.50, -.02)]}
T_SHEET = dict(hole=None, eyes=((2.4, 1.9, -2.3), (-2.1, 2.1, 2.9)), at=(0, .6, .35), man=(1.5, .3))

def trestles():
    print("\nThe trestles, by themselves")
    feet = max(b[5] for b in TRESTLE); hang = [shift(turned(b), (HANG, RACK, 0)) for b in SHOE]; other = [shift(b, (-HANG, RACK, 0)) for b in SHOE]
    ok("way between their feet, for a hand from below", APART-2*feet, .25); ok("a shoe on its rack to the other one", least(hang, (0, 0, 0), other, (0, 0, 0)), .03)
    ok("  to the post", .29-max(b[1] for b in hang), .05); ok("  its top under the beam", .88-(RACK+.12), .20)
    ok("a sideways push at the top that would tip one, as a share of what it carries", .25/TOP, .2)
    ok("timbers over the beams, beyond them at each end", .60-APART/2-.05, .05); ok("timbers on the floor to the rear trestle's feet", FOOT_AT-TIMBERS_IN/2-.05-APART/2-feet, .3)
    print("\nAgainst the neck, the shoulder and the hatch")
    sys.path[:0] = [p for p in (os.path.join(CHEST, "parts"), CHEST) if p not in sys.path]; os.chdir(os.path.join(CHEST, "parts"))
    import kit, whole, neck as N, sockets as K
    S = whole.subs(); robot = lambda b, z0: kit.box(b[0], b[1], -b[5]-.085, -b[4]-.085, z0+b[2], z0+b[3])          # a box of the pair as the neck sees it, floor at z0
    N.trestles = lambda top: [robot(shift(b, a), top-TOP) for a in AT for b in TRESTLE]
    N.shoes = lambda top: [robot(shift(turned(b) if x < 0 else b, (x, TOP, z)), top-TOP) for x, _, z, _ in SHOES_AT for b in SHOE]
    bad = whole.trestles(S); ok("neck pages at the bench, every piece on its way, on the full shapes of trestles and shoes: "+("; ".join(bad[:4]) or "clear"), -len(bad))
    beams = [shift(b, a) for a in AT for b in TRESTLE]; R = K.PR; low = [(R*math.cos(math.radians(22.5+45*i)), R*math.sin(math.radians(22.5+45*i))) for i in range(8)]
    ok("cup: a 0.05 thick tool under each of the rim's eight screws, to the beams", min(gap((x-.025, x+.025, .7, TOP, z-.025, z+.025), b) for x, z in low for b in beams), .001)
    spots = [(x*.1, z*.1) for x in range(-16, 17) for z in range(-20, 25) if abs(x) > 8 or abs(z*.1) > 1.05]; sees = lambda x, z, to, walls: math.dist((x, EYES[1], z), to) < HAND and not any(cuts((x, EYES[1], z), to, b) for b in walls)
    ok("  places to crouch, of all within reach, that see a screw's head 0.04 under the rim; the worst screw", min(sum(sees(*s, (x, TOP-.04, z), beams) for s in spots)/sum(math.dist((*s, EYES[1]), (x, z, TOP)) < HAND for s in spots) for x, z in low), .15)
    H = S["hatch"]; mid = sum(f(q.hi[2] if f is max else q.lo[2] for p in H.pieces for q in p.placed) for f in (max, min))/2
    bars = [(q.lo[2]-mid, q.hi[2]-mid) for p in H.pieces if p.page == "handles" for q in p.placed]; ok("hatch: its two bars lie outside the pair, to the beams", min(max(lo-APART/2-.05, -hi-APART/2-.05) for lo, hi in bars), .05)
    ring = [(.9*x, .9*z) for x in (-.5, .5) for z in (-.5, .5)]; ok("ring halves on the timbers: beam to timber's middle, inside both", TIMBERS_ON/2-.05, .1)
    far = max((min(math.dist((*s, EYES[0]), tuple(min(max(v, a), b) for v, a, b in zip((*s, EYES[0]), (q.lo[0], -q.hi[1]-.085, q.lo[2]-13.85), (q.hi[0], -q.lo[1]-.085, q.hi[2]-13.85)))) for s in spots), f"{p.pn} {p.name}") for g in S["neck"].pages for p in S["neck"].on(g) if g.where == "bench" for q in p.placed)
    ok(f"reach to the farthest piece of the neck at the bench, {far[1]}", HAND-far[0])

def hall():
    """The crane's trips round the trestles, with the hall as workshop-upper-body/plan.py has it."""
    import contextlib, io
    f = os.path.join(ROOT, "design/game/workshop-upper-body/plan.py"); g = {"__file__": f, "__name__": "plan"}; was = os.getcwd()
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(f).read().split("# Return walks")[0], f, "exec"), g)
    os.chdir(was); return g
def trips(g):
    print("\nIn the hall"); x, z = PAIR; load, sweep, deck = g["load"], g["sweep"], g["deck"]
    place = (x-.60, x+.60, z-.91, z+FOOT_AT+.17); print("     the pair, its timbers and the hatch lying on it need x %.2f..%.2f, z %.2f..%.2f" % place)
    near = min((g["Z"].gap(place, r), k) for k, rs in g["features"].items() if k not in ("trestles", "parts_hall") for r in rs); ok(f"to what stands nearest, {near[1]}", near[0], .75)
    for name, path, loads, skip in (("foot, turned over on its timbers", [(x, .1, z+FOOT_AT), (x, 1.3, z+FOOT_AT)], [load(1.05, 1.1, 1.1)], ("trestles",)),
            ("foot, to under the neck", [(x, 1.3, z+FOOT_AT), (x, .55, z+FOOT_AT)], [load(1.05, 1.1, .4)], ("trestles",)),
            ("neck to the lift", g["via"]((x, 1.0, z), -7.4, 6., 10.4, 1.20), [load(1., 1.5, 1.45)], ("trestles", "lift")),
            ("cup to the socket stand", g["via"]((x, 1.0, z), -.975, 6., 5.65, 1.1), [load(1., .9, 1.)], ("trestles", "sockets")),
            ("hatch from the bench", g["via"]((19.3, 1.2, 4.6), x, 7., z, 1.), [load(1.25, .5, 1.9)], ("trestles",)), ("finished hatch to the lift", g["via"]((x, 1., z), -7.4, 7., 7.9, 1.2), [load(1.25, 1.9, 1.9)], ("trestles", "lift"))):
        d, k = sweep(path, loads, skip); ok(f"crane, {name}: nearest is {k}", d, .10)
        if path[-1][1] > .6 and len(path) > 2: d, k = deck(path[1:-1], 2.8, 0); ok(f"  its ride deck: nearest is {k}", d, .10)

# ---------------------------------------------------------------- the floor hoist: ballast behind, no legs in front
# Its own axes: the middle of its floor, forward is -z. No models or spec yet: these are the settled spaces.
LOW, HIGH, STAGE = .40, 2.75, 1.175                                    # the hook's travel; the inner mast rises half as far
AXLE, OUT, KNOT = -.50, -1.55, .15                                     # front wheels and hook, in z; the least height of hook over load
H_BASE = both(.34, .45, .06, .20, -.65, .60, zs=0)+[(-.45, .45, .06, .20, -.65, -.45), (-.40, .40, .18, .48, .20, .58)]+both(.22, .32, .10, 1.95, -.62, -.48, zs=0)+both(.23, .31, .15, 1.80, -.48, -.40, zs=0) \
    +both(.33, .37, .48, 1.06, .54, .60, zs=0)+[(-.37, .37, 1.00, 1.06, .56, .62), (.10, .30, .48, 1.27, .36, .56), (-.30, -.12, .48, 1.02, .40, .56)]        # rails, front, ballast, columns, two cylinders behind them, push bar, pump with its handle upright, valve with its knob
H_MAST = both(.155, .215, .12, 1.93, -.61, -.49, zs=0)+[(-.215, .215, 1.85, 1.93, -.61, -.49)]
H_ARM = [(-.15, .15, -.10, .30, -.68, -.50), (-.05, .05, .16, .30, OUT-.06, -.66), (-.03, .03, -.05, .18, OUT-.03, OUT+.03)]                         # from the hook's height
BROUGHT = {"base": ("CH-107", "CH-111", "CH-120"), "skeleton": ("CH-201", "CH-204"), "neck": ("CH-352", "CH-353", "CH-354", "CH-355", "CH-363", "CH-367")}

def hoist():
    print("\nThe floor hoist, by itself")
    steel = 7850*.80*.30*.38; hold = steel*(.39-AXLE)+150*(-.55-AXLE)+120*(.10-AXLE); print(f"     ballast {steel:.0f} kg, all of it about {steel+320:.0f}")
    for kg in (400, 300): ok(f"times over that it holds {kg} kg at the hook without tipping", hold/(kg*(AXLE-OUT)+50*(AXLE+1.05)), 1.5)
    ok("inner mast still in the outer one at the top", 1.95-(.12+STAGE), .5); ok("carriage under the inner mast's top, at the top", 1.93+STAGE-(HIGH+.30), .02); ok("  over its foot, at the bottom", LOW-.10-.12, .1)
    ok("clear view between the masts", 2*.155, .3)
    print("\nIts loads")
    sys.path[:0] = [p for p in (os.path.join(CHEST, "parts"), CHEST) if p not in sys.path]; os.chdir(os.path.join(CHEST, "parts"))
    import kit, whole
    S = whole.subs(); most = (0, "")
    for n, ids in BROUGHT.items():
        order = [g.id for g in S[n].pages]; early = [q for m in (("base", "mounts") if n == "skeleton" else ()) for p in S[m].pieces for q in p.placed]
        for p in S[n].pieces:
            if not p.pn.startswith(ids): continue
            page = next(g for g in S[n].pages if g.id == p.page); floor = {"lift up": SEAT-UP, "lift down": SEAT-DOWN}.get(page.where, 13.85); there = early+[q for r in S[n].pieces if order.index(r.page) < order.index(p.page) for q in r.placed]
            turn = lambda b, k: ((b[0], b[1], -b[5], -b[4]), (b[4], b[5], b[0], b[1]), (-b[1], -b[0], b[4], b[5]), (-b[5], -b[4], -b[1], -b[0]))[k]       # (x0, x1, Y0, Y1) of a box, facing the robot's front, right, back, left
            for q in p.placed:
                c = [(a+b)/2 for a, b in zip(q.lo, q.hi)]; hook = q.hi[2]-floor+KNOT; top = max([o[2] for o in p.way]+[0]); most = max(most, (hook+top, f"{p.pn} {p.name}")); best = (-9, "")
                for k, d in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
                    o = [c[i]+OUT*d[i] for i in (0, 1)]; near = 9
                    put = lambda b, y, k=k, o=o: (lambda t: (o[0]+t[0], o[0]+t[1], o[1]+t[2], o[1]+t[3], floor+b[2]+y, floor+b[3]+y))(turn(b, k))
                    steps = [0] if any(abs(v) > .05 for w in p.way for v in w[:2]) else [top*i/5 for i in range(6)]
                    for h in steps:
                        up = max(0, (hook+h-LOW)/2) if hook+h > LOW else 0
                        mine = [put(b, 0) for b in H_BASE]+[put(b, up) for b in H_MAST]+[put(b, hook+h) for b in H_ARM]
                        near = min(near, min((max(max(m[2*i]-r.hi[i], r.lo[i]-m[2*i+1]) for i in range(3)) for m in mine for r in there), default=9))
                    best = max(best, (near, ("back", "left", "front", "right")[k]))
                ok(f"{q.key}: hook {hook:.2f}, {hook+top:.2f} on its way; standing at the robot's {best[1]} it stays clear of what is built by", best[0], .04)
    ok(f"highest the hook has to go, for {most[1]}: {most[0]:.2f}, under its top", HIGH-most[0])

def write(folder, parts, poses, sheet, **more):
    """Only when something changed: a model run may be reading it."""
    out = os.path.join(ROOT, "models/rigs", folder, "spec.json"); text = json.dumps(dict(parts=parts, poses=poses, floor=sheet, **more), separators=(",", ":")); os.makedirs(os.path.dirname(out), exist_ok=True)
    same = os.path.exists(out) and open(out).read() == text; same or open(out, "w").write(text); print("unchanged" if same else "wrote", os.path.relpath(out, ROOT))
if __name__ == "__main__":
    do = sys.argv[1:] or ["lift", "trestles", "hoist"]
    if "lift" in do: lift(); write("chest-lift", SPEC, POSES, SHEET); crane(); chest()
    if "trestles" in do: write("chest-trestles", T_SPEC, T_POSES, T_SHEET, ghost=T_GHOST); trestles()
    if "hoist" in do: hoist()
    if "trestles" in do: trips(hall())
    print("\nALL PASS" if not BAD else f"\n{len(BAD)} FAILED: "+"; ".join(BAD)); sys.exit(bool(BAD))
