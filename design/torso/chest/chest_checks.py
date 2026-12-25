#!/usr/bin/env python3
"""Sizes, reach and sight for the chest build (direction.md). Run: python3 design/torso/chest/chest_checks.py

Robot axes, metres: X right, Y forward, Z up. Boxes and straight lines only: no finished solids, nothing walked.
Shared numbers come from ../upper_body_clearances.py; the workshop's from the game's layout file.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import upper_body_clearances as T

REACH, EYE, BODY = 2.35, 1.63, .26            # the game's reach, standing eye and player radius
SEAT = 11.30                                  # chest seat
FLOOR_DOWN, FLOOR_UP = 12.40, 10.30           # workshop floor as a robot height, lift down and up
STROKE = FLOOR_DOWN - FLOOR_UP
OPENING = (1.65, -1.25, 1.30)                 # floor opening: half width, rear, front
RIDE = 3.60                                   # the cockpit's ride along the floor
CAPSULE = T.CAPSULE
RAIL = (-1.58, 1.58, .96, 1.12, 14.96, 15.12) # front rail, 0.08 higher than on the concept guide
BRACKET = [(1.04, 1.41, y0, y1, 14.76, 14.90) for y0, y1 in ((.56, .74), (-.74, -.56))]      # carry the lifting posts
POST, POST_R, HOLE_R, TOP_Z = (1.15, .65), .08, .10, 15.43                                    # posts end level with the top
LUG = [(1.41, 1.49, y0, y1, 14.85, 15.12) for y0, y1 in ((.66, .84), (-.84, -.66))]           # the top bolts to these
SKIRT = (1.50, 1.56, -.95, .86, 14.96, 15.20)                                                 # the top's side edge
SLAB, NECK_CUT = (1.58, -1.00, 1.10, 15.20, 15.36), (.50, .50)                                # the top's plate, and the notch in it for the neck: half width, front edge; open at the back
HOOKS = [(x, x+.14, .89, 1.16, 15.12, 15.18) for x in (.80, 1.42)]                            # of the chest front, over the rail
HOOK_LIP = [(b[0], b[1], .89, .94, 15.02, 15.12) for b in HOOKS]                              # hangs down behind the rail
LEGS = [(1.02, 1.18, .89, 1.11, 11.38, 12.45), (1.02, 1.18, -.82, -.60, 11.38, 12.45)]        # lower ribs, outside the waist-bolt windows
RIB, RIB_NOTCH = ((1.15, 12.45), (1.54, 13.60), (1.54, 14.85), .13, .11), (14.10, 14.72)      # upper ribs: middle |X| up their height, half width, half depth; the rear one is cut back to |X| 1.53 here for the shoulder root
SPINE_LEG = (1.08, 1.32, -1.10, -.82, 11.38, 12.95)
# The cockpit rolls on four wheels of its own: rear pair in the inner lane, front pair in the outer.
TRACK = {"rear": (.58, .63, -.40), "front": (.64, .69, .90)}                                  # lane |X|, where its dip is
WHEEL_R, WHEEL_AXLE, DROP, DIP = .09, 12.49, .05, .07                                         # axle height while rolling
CHEST_TRACK = (.58, .69, -.50, 1.25, 12.22, 12.40)                                            # the track's part inside the chest
MOUNT = [(.74, .90, y-.08, y+.08, 12.40, 12.50) for y in (-.30, .70)]                         # rubber mounts, under the cockpit's ears
DECK = [(.70, 1.02, -.60, 1.25, 12.36, 12.40), (0, .57, .72, 1.25, 12.36, 12.40), (1.02, 1.28, .89, 1.25, 12.36, 12.40), (0, .56, -1.10, .72, 12.45, 12.47)]
LEDGE = (1.02, 1.28, -.60, .89, 12.38, 12.52)
SWEEP_TOP = 14.85                             # capsule and hatch sweeps
TIE = ((1.15, 1.085, 12.60), (.64, 1.085, 15.04))   # one front tie, its two bolts
PADS = [(.76, 1.00, -1.46, 12.72, 12.98), (.76, 1.00, -1.46, 14.15, 14.60)]
BACK_PLATE = (1.04, 2.40, -1.50, -1.40, 12.60, 15.14)         # box round its flat part; it leans forward above Z14.50
BACK_EDGE = [(12.60, 1.62), (13.10, 2.05), (14.50, 2.34), (14.80, 2.40), (15.05, 2.25), (15.051, 1.60), (15.14, 1.54)]   # height, outer |X|
BACK_HOOK = (1.10, 1.35, -1.42, -.76, 14.62, 14.70)           # lies on the shoulder beam and ends short of the lifting posts
BACK_CATCH = (1.10, 1.35, -.86, -.80, 14.54, 14.62)           # drops into a slot in the beam's top
PAD_LIP, PAD_SLOT, PAD_BOLTS = (-1.46, -1.42), (-1.42, -1.36, .06), ((.82, 12.80), (.94, 12.80), (.82, 14.35), (.94, 14.35))   # the backpack's hooks drop 60 mm behind a lip; two M24 a pad
POWER, POWER_R = (.35, -1.12, 12.82), .06                     # power sockets for the backpack's spine, in the bar across the frame's back
back_y = lambda z: T.chest(z)[1]                              # its rear face is the settled outline
FRONT_BOLTS = [(1.55, 1.17, 13.85), (1.60, 1.17, 14.30)]      # in the back wall of a chest front, seen through its intake
INTAKE = [(1.46, 13.62), (1.90, 13.72), (2.06, 14.58), (1.55, 14.44)]
LEAF_Y, LINE_Y, ANCHOR_Z = 2.60, 2.95, 20.40  # closed upper leaf's outer edge, new rope line, height the ropes hang from
PLATES = [(11.70, 12.20), (11.30, 11.80), (10.90, 11.40)]     # belly plates, down
SLOPE = .30 / .80                             # belly outline, forward per metre up
BELLY_T, BELLY_STEP = .025, .03               # plate thickness; each plate runs this much further in than the one above
belly_y = lambda z, k=0: 1.10+(z-11.40)*SLOPE-BELLY_STEP*k    # outer face of plate k
belly_w = lambda z: 1.05-(12.20-z)*.31        # half width
UNDER = ((.86, 1.30, 12.22), (1.10, 1.90, 12.53), .10)        # under-chest panel: half width, rear face and height of its lower and upper edge; depth
COVER = [(1.22, 11.45), (1.48, 12.30), (2.02, 13.12), (2.02, 13.22), (1.70, 13.25)]; COVER_T, COVER_Y = .04, (-.80, 1.08)      # side cover: outer |X| up its height
OVERHANG = (2.99, -1.50, 2.30)                # the finished chest's shadow on the floor: half width, rear, front
LINE = (OVERHANG[0]+BODY, OVERHANG[1]-BODY, OVERHANG[2]+BODY)  # yellow line: a body outside it is clear of the shadow
FAILS = []

def ok(name, value, need, unit="m"):
    good = value >= need - 1e-9
    if not good: FAILS.append(name)
    print(f"{'ok  ' if good else 'FAIL'} {name}: {value:.2f} {unit} (needs {need:.2f})")

def hits(a, b, box):
    """Does the straight line a..b pass through the box (x0,x1,y0,y1,z0,z1)?"""
    lo, hi = 0.0, 1.0
    for i in range(3):
        d, p, q = b[i]-a[i], box[2*i], box[2*i+1]
        if abs(d) < 1e-9:
            if not p < a[i] < q: return False
            continue
        s, t = sorted(((p-a[i])/d, (q-a[i])/d)); lo, hi = max(lo, s), min(hi, t)
    return lo < hi - 1e-6 and lo < .985       # the last 1.5% is the target's own face

FRAME = [b for b in T.FRAME_PARTS] + [(x0, x1, *b[2:]) for b in T.BEAM_PARTS for x0, x1 in [(b[0], b[1])]] + [(.76, 1.00, -1.46, -1.10, 12.70, 14.65),
         (0, 1.32, -1.10, -.82, 12.70, 12.95), SPINE_LEG, *LEGS, *BRACKET, *LUG, LEDGE, *DECK, (0, .48, -.95, .48, 14.85, 15.40), (0, *RAIL[1:])]
SOCKET = [(1.99, 2.93, -.48, .48, 13.95, 14.85), T.ROOT]
FRONT_BOX = [(.62, 2.40, 1.90, 2.20, 13.10, 13.60), (.62, 1.44, 1.80, 2.22, 13.60, 14.60), (2.08, 2.40, 1.70, 2.0, 13.6, 14.6)]

# --- everything as boxes, right half, for the ways in ---
def slices(f, z0, z1, n):
    """Boxes up a sloping part: f(z) gives x0, x1, y0, y1."""
    h = (z1-z0)/n; out = []
    for i in range(n):
        a, b = f(z0+i*h), f(z0+(i+1)*h); out.append((min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]), z0+i*h, z0+(i+1)*h))
    return out
def along(p, z):
    """Value at height z on a list of (height, value)."""
    for (z0, a), (z1, b) in zip(p, p[1:]):
        if z <= z1+1e-9: return a+(b-a)*max(0, z-z0)/(z1-z0)
    return p[-1][1]
def rib(y, z0, z1, n): return slices(lambda z: (along([(b, a) for a, b in RIB[:3]], z)-RIB[3], along([(b, a) for a, b in RIB[:3]], z)+RIB[3], y-RIB[4], y+RIB[4]), z0, z1, n)
RIBS = LEGS+rib(1.00, 12.45, 13.60, 40)+rib(1.00, 13.60, 14.85, 1)+rib(-.71, 12.45, 13.60, 40)+rib(-.71, 13.60, RIB_NOTCH[0], 1)+rib(-.71, RIB_NOTCH[1], 14.85, 1)+[(RIB[1][0]-RIB[3], T.TONGUE[0], -.82, -.60, *RIB_NOTCH)]
POSTS = [(POST[0]-POST_R, POST[0]+POST_R, y-POST_R, y+POST_R, 14.90, TOP_Z) for y in (-POST[1], POST[1])]
NECK = [(0, .48, -.95, .48, 14.85, 15.34), (0, .44, -.44, .44, 15.34, 15.40), (0, .16, -.16, .16, 15.40, 15.58)]
PAD_BOX = [(.76, 1.00, -1.46, -1.36, *p[3:]) for p in PADS]
ROOT_BOLTS = [(1.53, 1.70, -1.17, -1.10, 14.23, 14.57)]
SOLID = [b for b in FRAME if b not in LEGS and b[4:] not in ((14.85, 15.40), (12.70, 14.65))]+[(.76, 1.00, -1.36, -1.10, 12.70, 14.65)]+RIBS+POSTS+NECK+PAD_BOX+MOUNT+[CHEST_TRACK, (*T.DOCK,), (1.41, 1.58, .96, 1.12, 14.85, 15.12)]
SOCKETS = [T.ROOT, T.TONGUE, (1.99, 2.93, -.48, .48, 13.95, 14.85), (1.99, 2.99, -.48, .48, 13.50, 13.95)]
BACKS = slices(lambda z: (1.04, along(BACK_EDGE, z), back_y(z), back_y(z)+.10), 12.60, BACK_PLATE[5], 40)+[BACK_HOOK, BACK_CATCH]
WHEELS = [(x0, x1, y-WHEEL_R, y+WHEEL_R, WHEEL_AXLE-DROP-WHEEL_R, WHEEL_AXLE-DROP+WHEEL_R) for x0, x1, y in TRACK.values()]
POD = [(0, .70, -.55, 1.00, 12.55, 14.75), (.70, .92, -.40, .82, 12.50, 12.60), (0, .50, 1.01, 1.06, 12.97, 14.42)]
TIES = slices(lambda z: (1.15-.51*(z-12.60)/2.44-.08, 1.15-.51*(z-12.60)/2.44+.08, 1.05, 1.12), 12.50, 15.12, 20)
FRONT = [(.62, 2.40, 1.12, 2.30, 12.55, 14.80), *slices(lambda z: (.62, 2.40-.35*(z-14.80)/.53, 1.12, 2.0), 14.80, 15.33, 8), (0, .60, 1.12, 2.0, 12.82, 12.90), (.56, .60, 1.12, 2.0, 12.86, 14.54), (0, .60, 1.12, 2.11, 14.50, 14.65), *HOOKS, *HOOK_LIP]
TOP = [(NECK_CUT[0], SLAB[0], *SLAB[1:]), (0, NECK_CUT[0], NECK_CUT[1], SLAB[2], *SLAB[3:]), SKIRT, (.80, 1.12, -.85, .95, 15.36, 15.44), (0, .80, -.85, -.70, 15.36, 15.44), (0, .80, .70, .95, 15.36, 15.44),
       (0, .59, 1.14, 2.10, 14.67, 14.80), (0, .59, 1.14, 1.90, 14.80, 15.06), (0, .59, 1.14, 1.55, 15.06, 15.33)]     # its posts' holes are checked on their own
COVERS = slices(lambda z: (along([(b, a) for a, b in COVER[:4]], z)-COVER_T, along([(b, a) for a, b in COVER[:4]], z), *COVER_Y), 11.45, 13.22, 30)
UNDERS = slices(lambda z: (0, .86+.24*(z-UNDER[0][2])/.31, UNDER[0][1]+.60*(z-UNDER[0][2])/.31, UNDER[0][1]+.60*(z-UNDER[0][2])/.31+UNDER[2]), UNDER[0][2], UNDER[1][2], 6)
def belly_plate(k, low):
    """Plate k as boxes with its foot at height low; it keeps its own width."""
    a, b = PLATES[k]; return slices(lambda z: (0, belly_w(z-low+a), belly_y(z, k)-BELLY_T, belly_y(z, k)), low, low+b-a, 125)
WAIST = [(0, 1.10, -.80, .80, 10.86, 11.25), (0, 1.0, -.75, .75, 11.25, 11.40)]                 # the hip's upper band, the chest's own flange

def way_in(name, part, path, fixed):
    """Move the boxes of a part along straight lines to its place (0, 0, 0). It may touch what it slides on or rests on, never cut into anything."""
    cut = (9, None, None)
    span = [f(m[i]+o[i//2] for m in part for o in path) for i, f in enumerate((min, max)*3)]; fixed = [b for b in fixed if clear(tuple(span), b) < .15]
    for a, b in zip(path, path[1:]):
        n = max(1, round(math.dist(a, b)/.01))
        for i in range(n+1):
            o = [p+(q-p)*i/n for p, q in zip(a, b)]
            for m in part:
                q = (m[0]+o[0], m[1]+o[0], m[2]+o[1], m[3]+o[1], m[4]+o[2], m[5]+o[2])
                for f in fixed:
                    cut = min(cut, (round(clear(q, f), 4), f, [round(k, 2) for k in o]))
    good = cut[0] >= 0
    if not good: FAILS.append(name)
    print(f"{'ok  ' if good else 'FAIL'} {name}: "+("nothing in the way" if good else f"CUTS {-cut[0]:.3f} m into {tuple(round(k, 2) for k in cut[1])} at {cut[2]} from its place"))

def ways_in():
    print("\nThe way in, part by part (boxes moved along the path in 1 cm steps, against everything already there)")
    at = SOLID; way_in("2 shoulder sockets, straight in 0.80 m from the side", SOCKETS, [(.8, 0, 0), (0, 0, 0)], at)
    at = at+SOCKETS+ROOT_BOLTS; way_in("3 back plates, straight down 0.75 m", BACKS, [(0, 0, .75), (0, 0, 0)], [b for b in at if b not in T.BEAM_PARTS]+SLOTTED)
    ok("  their hooks end behind the lifting posts and brackets", min(b[2] for b in BRACKET+POSTS)-BACK_HOOK[3], .02)
    ok("4 seat through the front opening on its back, sideways", .96-.52, .10); ok("  and in height", 1.40-.72, .10); ok("6 side screens through the front opening on edge", 1.40-1.15, .10)
    at = at+BACKS; way_in("5 cockpit, rolling in 3.60 m and down 0.05", POD, [(0, RIDE, DROP), (0, 0, DROP), (0, 0, 0)], at); way_in("  its wheels, on the track and into their dips", WHEELS, [(0, RIDE, DROP), (0, 0, DROP), (0, 0, 0)], [b for b in at if b != CHEST_TRACK])
    at = at+POD; way_in("8 chest front, back 0.30 m and down 0.15", FRONT, [(0, .30, .15), (0, 0, .15), (0, 0, 0)], at+TIES)
    ok("  its hooks pass over the rail first", HOOK_LIP[0][4]+.15-RAIL[5], .04); ok("  behind the rail", RAIL[2]-HOOK_LIP[0][3], .02); ok("  in front of the lugs and lifting posts", min(HOOK_LIP[0][2]-max(l[3] for l in LUG), HOOK_LIP[0][2]-POST[1]-POST_R), .04)
    at = at+FRONT; way_in("11 top, straight down 1 m", TOP, [(0, 0, 1), (0, 0, 0)], [b for b in at if b not in POSTS])
    late = min(BACK_HOOK[3]-SLAB[1], SLAB[3]-BACK_HOOK[4]); ok("  the top must wait for the back plates: it covers the way down for their hooks by", late, .01)
    at = at+TOP; way_in("13 side covers, straight in 0.60 m", COVERS, [(.6, 0, 0), (0, 0, 0)], at); at = at+COVERS
    way_in("13 under-chest panel, straight back 0.50 m", UNDERS, [(0, .5, 0), (0, 0, 0)], at); at = at+UNDERS
    up = PLATES[0][0]
    for k, n in ((2, "bottom"), (1, "middle"), (0, "top")): way_in(f"13 {n} belly plate, straight back 0.50 m, tucked up", belly_plate(k, up), [(0, .5, 0), (0, 0, 0)], at); at = at+belly_plate(k, up)
    for k, n in ((1, "middle"), (2, "bottom")):
        d = up-PLATES[k][0]; way_in(f"16 {n} belly plate, pulled down {d:.2f} m", belly_plate(k, PLATES[k][0]), [(0, d*SLOPE, d), (0, 0, 0)], [b for b in at if b not in belly_plate(2, up)+belly_plate(1, up)]+WAIST)

SLOTTED = [b for x0, x1 in ((0, BACK_CATCH[0]), (BACK_CATCH[1], 1.53)) for b in [(x0, x1, -1.10, -.65, 14.18, 14.62)]]+[(BACK_CATCH[0], BACK_CATCH[1], y0, y1, 14.18, 14.62) for y0, y1 in ((-1.10, BACK_CATCH[2]), (BACK_CATCH[3], -.65))]+[T.BEAM_PARTS[1]]

def clear(a, b):
    """Gap between two boxes; negative if they overlap."""
    return T.gap(a, b)

def biggest_gap():
    """Radius of the biggest disc that fits in the floor opening round the lowered bare frame."""
    solid = DECK+LEGS+[LEDGE, SPINE_LEG, (0, 1.32, -1.10, -.82, 0, 0), (*CHEST_TRACK[:4], 0, 0)]; best = (0, 0, 0)
    for i in range(0, 84):
        for j in range(0, 129):
            x, y = i*.02, OPENING[1]+j*.02
            d = min([OPENING[0]-x, y-OPENING[1], OPENING[2]-y]+[math.hypot(max(b[0]-x, 0, x-b[1]), max(b[2]-y, 0, y-b[3])) for b in solid])
            best = max(best, (d, x, y))
    return best

def work(name, target, stand, floor, blockers=(), eye=EYE):
    e = (stand[0], stand[1], floor+eye); d = math.dist(e, target)
    blocked = [b for b in blockers if hits(e, target, b)]
    good = d <= REACH and not blocked
    if not good: FAILS.append(name)
    print(f"{'ok  ' if good else 'FAIL'} {name}: {target[2]-floor:.2f} m above the floor, {d:.2f} m from the eye, {'in sight' if not blocked else 'HIDDEN by '+str(blocked[0])}")

def lift():
    print("The lift")
    w, rear, front = T.chest(FLOOR_DOWN)
    print(f"     stroke {STROKE:.2f} m; chest seat {SEAT-FLOOR_DOWN:+.2f} to {SEAT-FLOOR_UP:+.2f} m; top of the collar {15.62-FLOOR_UP:.2f} m up when raised, {15.62-FLOOR_DOWN:.2f} when lowered")
    ok("body inside the floor opening, each side", OPENING[0]-w, .05)
    ok("frame and its track inside the opening, front", OPENING[2]-CHEST_TRACK[3], .05)
    ok("spine inside the opening behind", -1.10-OPENING[1], .05)
    g = biggest_gap(); print(f"     bare frame down: the widest hole beside it or between its ribs takes a disc {2*g[0]:.2f} m wide, at |X| {g[1]:.2f}, Y {g[2]:.2f}")
    ok("a player is wider than any hole", 2*BODY-2*g[0], .05)
    ok("chest front stays above the floor", 12.55-FLOOR_DOWN, .05); ok("back plates stay above the floor", BACK_PLATE[4]-FLOOR_DOWN, .05)
    ok("cockpit through the ribs, both sides together", 1.96-1.84, .10)
    ok("cockpit's start clear of the frame", CAPSULE[2]+RIDE-1.12, .50)
    ok("chest's lowest part over the floor when raised", 10.90-FLOOR_UP, .30)
    under = 12.55; print(f"     the chest front overhangs the opening by {OVERHANG[2]-OPENING[2]:.2f} m; its underside is {under-FLOOR_UP:.2f} m over the floor when raised, {under-FLOOR_DOWN:.2f} when lowered: the lift stops for anyone inside the yellow line")
    ok("yellow line to the edge of the lift's floor, sides", 4.2-LINE[0], .60); ok("yellow line to the edge of the lift's floor, front", 5.0-LINE[2], .60); ok("standing room behind it until today's core stand goes", 2.30+LINE[1]+BODY, 2*BODY)
    up = lambda z: UNDER[0][1]+(UNDER[1][1]-UNDER[0][1])*(z-UNDER[0][2])/(UNDER[1][2]-UNDER[0][2])
    ok(f"must come off before the lift goes down: under-chest panel, to Y{up(FLOOR_DOWN)+UNDER[2]:+.2f} at floor level, past the opening by", up(FLOOR_DOWN)+UNDER[2]-OPENING[2], 0); ok("  belly plates, past the opening by", belly_y(12.20)-OPENING[2], 0)

def ride():
    print("\nThe cockpit's way in")
    fixed = LEGS+BRACKET+MOUNT+DECK+[LEDGE, (*T.DOCK,), CHEST_TRACK, (0, 1.58, *RAIL[2:]), (0, 1.32, -1.10, -.82, 12.70, 12.95)]+RIBS
    body, ears = (0, .70, -.55, 1.00, 12.55, 14.75), (.70, .92, -.40, .82, 12.50, 12.60); worst = (9, "")
    for i in range(int(RIDE*50)+1):
        out = i*.02; up = DROP if i else 0
        for n, b in (("body", body), ("ears", ears)):
            q = (b[0], b[1], b[2]+out, b[3]+out, b[4]+up, b[5]+up)
            for f in fixed:
                if i == 0 and f in MOUNT: continue
                worst = min(worst, (clear(q, f), n, f, out))
    ok(f"cockpit to everything fixed on the way in, closest {worst[1]} at {worst[3]:.2f} m out", worst[0], .03)
    ok("wheels beside the core dock", TRACK["rear"][0]-T.DOCK[1], .02); ok("wheels inside the mounts and ears", .70-TRACK["front"][1], .01)
    ok("wheels under the body while rolling", 12.55+DROP-(WHEEL_AXLE+WHEEL_R), .02); ok("the two lanes apart, so no wheel meets the other pair's dip", TRACK["front"][0]-TRACK["rear"][1], .01)
    ok("gap in the track at the opening's edge, against a wheel", 2*WHEEL_R-(OPENING[2]-CHEST_TRACK[3]), .10)
    ok("seated on the mounts, wheels hang free in their dips", DIP-DROP, .01); ok("ears meet the mounts when the wheels drop", -abs(ears[4]-MOUNT[0][5]), 0)
    ok("weight stays between the wheels, front and rear", min(TRACK["front"][2]-.225, .225-TRACK["rear"][2]), .30)
    ok("chest's track clear of the under-chest panel", UNDER[0][1]-CHEST_TRACK[3], .05)
    ok("deck over the core dock, under the seated cockpit", 12.55-12.47, .05)

def settled():
    print("\nFront rail and ties")
    ok("rail over the front lifting brackets", RAIL[4]-BRACKET[0][5], .05); ok("rail over the cockpit's way in", RAIL[4]-SWEEP_TOP, .05)
    ok("rail out of the shoulder bay", 1.58-RAIL[1], 0)
    ok("ties flush with the frame front, so the chest front sits flat", 1.12-(TIE[0][1]+.035), 0)
    ok("hooks over the rail, under the chest's top", SKIRT[5]-HOOKS[0][5], .02)
    print("\nThe top and the lifting posts")
    ok("side edge of the top, to the hooks", min(clear(SKIRT, h) for h in HOOKS), .03); ok("side edge of the top, to the rail", clear(SKIRT, (0, *RAIL[1:])), .05)
    ok("side edge sits against the four lugs", .02-max(clear(SKIRT, l) for l in LUG), 0); ok("side bolts out of the shoulder bay", 1.58-(SKIRT[1]+.02), 0)
    ok("lugs join the frame's top band", min(l[5]-14.85 for l in LUG), .20)
    ok("posts clear of the collar", POST[0]-POST_R-1.05, .02); ok("posts through their holes, all round", HOLE_R-POST_R, .02)
    ok("posts stand on their brackets", min(1.41-(POST[0]+POST_R), POST[0]-POST_R-1.04), .02); ok("brackets clear of the cockpit's way in", BRACKET[0][0]-.98, .05)
    ok("ties clear of the hatch opening at its top", TIE[1][0]+(15.04-14.50)*(1.15-.64)/2.44-.05-.56, .05)
    print("\nSide covers")
    ok("covers would still pass the floor opening, if the lift went down with them on", OPENING[0]-along([(b, a) for a, b in COVER], FLOOR_DOWN), .05)
    ok("covers clear of the service plugs below", 11.45-11.25, .10); ok("covers under the moving pauldron", T.BAY_FLOOR[5]-13.25, 0)
    ok("covers over the frame's rear corners, seen from in front", 1.32-COVER[0][0], 0)
    print("\nBack")
    ok("back plates out of the shoulder bay", min(-1.09-(back_y(z)+.10) for z, x in BACK_EDGE if x > 1.601), 0)
    ok("back plates behind the top", SLAB[1]-(back_y(BACK_PLATE[5])+.10), .03); ok("back plates end under the top's edge", SLAB[3]-BACK_PLATE[5], .05)
    ok("back hooks clear of ribs, brackets and band", min([1.41-BACK_HOOK[1]]+[clear(BACK_HOOK, b) for b in BRACKET]+[1.475-BACK_HOOK[1]]), .04)
    ok("back plate to the backpack pads, sideways", BACK_PLATE[0]-PADS[0][1], .03)
    ok("back plates apart, for the core's lifting line", 2*BACK_PLATE[0], 1.52)
    ok("back plate over the core's way in", BACK_PLATE[4]-12.60, 0)
    ok("nothing of the chest behind Y-1.50 inside |X| 2.60, where the backpack starts", min(b[2] for b in SOLID+BACKS+PAD_BOX)+1.50, 0)
    ok("pad bolts below the lip's slot", min(p[4]-PAD_SLOT[2]-z for p, zs in zip(PADS, ((12.80,), (14.35,))) for z in zs), .05); ok("pad bolts from the pads' edges", min(min(x-.76, 1.00-x) for x, z in PAD_BOLTS), .05)
    ok("room to drop a hook on the pads, straight down 0.30 m", min(clear((.76, 1.00, -1.60, PAD_SLOT[1], p[4], p[4]+.30), b) for p in PADS for b in SOLID+BACKS), 0)
    ok("power sockets over the core's crane yoke", POWER[2]-POWER_R-12.60, .10); ok("power sockets beside the core's lifting line", POWER[0]-POWER_R-.05, .20)
    e, pack = (.60, -2.30+.3, 11.90), [(-.58, .58, -2.35, -1.52, 12.72, 14.90), (-2.56, 2.56, -1.70, -1.51, 12.70, 13.00)]     # the backpack's frame, from BP1's boosters.py
    ok("power sockets from where the core is bolted (today's rear rope), reach", REACH-math.dist(e, POWER), .10); ok("  in sight, under the backpack's frame once it hangs", 0 if any(hits(e, POWER, b) for b in pack) else 1, 1, "(yes)")

def at_the_lift():
    print("\nAt the lift, lowered: every fastener from the workshop floor")
    f = FLOOR_DOWN
    for x in (1.57, 1.66):
        for z in (14.27, 14.53): work(f"shoulder bolt {x}/{z}", (x, -1.13, z), (1.75, -2.25), f, FRAME)
    for n, b, s in (("low", TIE[0], (1.15, 2.35)), ("high", TIE[1], (.55, 2.35))): work(f"tie bolt, {n}", (b[0], 1.13, b[2]), s, f, FRAME)
    for b in FRONT_BOLTS:
        s = (1.78, 3.05); work(f"chest front bolt {b[2]}", (b[0], 1.20, b[2]), s, f, FRONT_BOX)
        e = (s[0], s[1], f+EYE); t = (e[1]-1.97)/(e[1]-1.20); p = (e[0]+(b[0]-e[0])*t, e[2]+(b[2]-e[2])*t)
        inside = all((q[0]-a[0])*(p[1]-a[1])-(q[1]-a[1])*(p[0]-a[0]) > 0 for a, q in zip(INTAKE, INTAKE[1:]+INTAKE[:1]))
        ok("  line passes through the intake opening", 1 if inside else 0, 1, "(yes)")
    work("hatch hinge", (.35, 2.17, 14.60), (.60, 3.0), f); work("hatch pull, hatch level", (0, 3.75, 14.66), (0, 4.3), f)
    work("top's side bolt", (1.57, .75, 15.05), (2.75, .85), f, SOCKET+FRAME); work("top's side bolt, rear", (1.57, -.75, 15.05), (2.75, -.80), f, SOCKET+FRAME)
    for p in PADS: work(f"backpack pad at Z{(p[3]+p[4])/2:.2f}", (.88, -1.47, (p[3]+p[4])/2), (.9, -2.4), f, [BACK_PLATE])
    print("Raised")
    work("belly plate, top", (.5, 1.44, 12.15), (.5, 2.4), FLOOR_UP); work("belly plate, foot", (.4, 1.00, 10.95), (.5, 2.1), FLOOR_UP)

def cockpit_view():
    print("\nRiding in, from the pilot's seat")
    ex, ey = 0, -.12                              # helmet centre; side openings Y -0.40..+0.85 where the side screens go later
    def seen(post_y, s):
        y = post_y-s; c = ey+(y-ey)*.70/1.54
        return -.40 <= c <= .85
    first = max(s/100 for s in range(0, 361) if any(seen(y, s/100) for y in (1.0, -.71)))
    print(f"     the chest's ribs come into view beside you for the last {first:.2f} of {RIDE:.2f} m; before that only by turning round")
    ok("ribs beside you at the end", first, 1.0)

def gantry():
    print("\nAt the gantry: the new front rope line, Y+2.95 (world Z23.05)")
    ok("rope line outside the closed upper leaf", LINE_Y-BODY-LEAF_Y, .05); ok("rope line to the chest front", LINE_Y-BODY-2.30, .30)
    box_foot = [(.62, 2.40, 1.12, 2.22, 12.55, 14.90)]
    stowed = [(0, .95, 1.10, 1.42, PLATES[0][0], PLATES[0][1])]
    free = next(l/100 for l in range(0, 151) if min(LINE_Y-l/100+l/100*(z-12.0)/(ANCHOR_Z-12.0)-y for z, y in ((12.55, 2.10), (14.20, 2.30), (14.80, 1.88))) < .05)
    ok("lean before the rope touches the chest front", free, .70)
    feet = [*LEGS, SPINE_LEG, *DECK, CHEST_TRACK, (1.00, 1.32, -1.10, 1.11, 11.30, 11.38)]
    box_foot += feet
    for lean in (0, .5):
        e = (1.10-lean*.8, LINE_Y-lean, 11.90); d = math.dist(e, (.84, .58, 11.46)); hid = [b for b in box_foot+stowed if hits(e, (.84, .58, 11.46), b)]
        print(f"     front waist bolt, leaning {lean} m: {d:.2f} m, {'in sight' if not hid else 'hidden'}")
    ok("front waist bolt reached with a held key (0.5 m in and 0.4 across)", REACH-d, .10); ok("  in sight under the raised belly plates", 0 if hid else 1, 1, "(yes)")
    e = (.60, -2.30+.3, 11.90); ok("rear waist bolt from today's rear rope, 0.3 m of lean", REACH-math.dist(e, (.84, -.58, 11.46)), .10)
    ok("  in sight past core dock, spine, ribs and deck", 0 if any(hits(e, (.84, -.58, 11.46), b) for b in [T.DOCK, *feet]) else 1, 1, "(yes)")
    e, p = (3.70, 1.25, 11.30), (1.05, 0, 11.15); d = math.dist(e, p)
    ok("today's outer front rope clears the shoulder socket", 3.70-BODY-2.99, .10)
    ok("service plug from it: lean needed, inside the 1.5 m swing", 1.5-(d-REACH+.05), .30); print(f"     that is {d-REACH+.05:.2f} m of lean")
    ok("belly pull from the new line", REACH-math.dist((1.10, LINE_Y-.5, 11.70), (.40, 1.30, 11.72)), .10)
    hid = any(hits((1.10, LINE_Y, 13.6), (*xy, z), b) for xy in ((1.55, 1.17),) for z in (13.0, 13.85, 14.30) for b in FRONT_BOX)
    print(f"     a chest front's own bolts from that line: {'hidden behind its plate, so the fronts go on at the lift' if hid else 'in sight'}")

def belly():
    print("\nBelly plates")
    ok("three plates cover the front with laps", sum(b-a for a, b in PLATES)-(PLATES[0][1]-PLATES[-1][0]), .15)
    inner = belly_y(10.90, 2)-BELLY_T; ok("last plate, down, in front of the waist band (Y+0.80)", inner-.80, .02)
    ok("last plate, down, above the lower waist band", PLATES[-1][0]-10.70, .15)
    ok("stack, up, above the front bolts' line of sight at the plates", PLATES[0][0]-(11.46+(11.90-11.46)*(1.42-.58)/(2.45-.58)), .02)
    print(f"     pull: {PLATES[0][0]-PLATES[-1][0]:.2f} m, two plates pick each other up on the way")

def solids():
    """Every fixed block of today's workshop in world position, parts of groups included."""
    L = json.load(open(os.path.join(HERE, "../../../game/workshop/assets/workshop-layout.json")))["workshop"]; out = []
    for s in L["solids"]:
        p, g = list(s["position"]), s.get("parent")
        while g:
            q = L["groups"][g]; a = math.radians(q["rotation_degrees"][1]); c, n = math.cos(a), math.sin(a)
            p = [q["position"][0]+p[0]*c+p[2]*n, q["position"][1]+p[1], q["position"][2]-p[0]*n+p[2]*c]; g = q["parent"]
        out.append({"id": s["id"], "position": p, "size": s["size"]})
    return out

def workshop():
    d = solids()
    def near(x0, x1, y0, y1, z0, z1):
        return [s["id"] for s in d if all(s["position"][i]+s["size"][i]/2 > a and s["position"][i]-s["size"][i]/2 < b for i, a, b in ((0, x0, x1), (1, y0, y1), (2, z0, z1)))]
    print("\nWorkshop (today's layout)")
    cx, cz = -7.0, 28.5
    site = near(cx-4.2, cx+4.2, .05, 8, cz-5.0, cz+2.7)
    ok("fixed things on the lift's floor besides today's chest and core stands", -len([s for s in site if not s.startswith(("chest_store", "core_store"))]), 0, "")
    core = min(s["position"][2]-s["size"][2]/2 for s in d if s["id"].startswith("core_store")); print(f"     today's core stand reaches {cz+2.7-core:.2f} m into its back; standing room behind the back plates until it goes: {core-cz-1.50:.2f} m")
    print(f"     floor: 8.4 x 7.7 m, x {cx-4.2:.1f}..{cx+4.2:.1f}, z {cz-5.0:.1f}..{cz+2.7:.1f}")
    ok("new rope booms, upper leaves parked open: things in their way", -len(near(3.8, 4.4, 20.2, 22.2, 16, 18.5)+near(21.6, 22.2, 20.2, 22.2, 16, 18.5)), 0, "")
    side = near(7.4, 9.8, 10.5, 20.4, 26.0, 30.3); other = near(16.2, 18.6, 10.5, 20.7, 26.0, 30.3)
    ok("backpack ride platform on the robot's left (world x 7.4..9.8): things in its way", -len(side), 0, "")
    print(f"     the robot's right has {len(other)}")
    ok("chest at the waist, in front of the rear walkway's edge (Z30.3)", 30.3-(26+1.50), 1.0); ok("chest top under the closed upper leaves", 20.4-(1.4+15.62), 1.0)

def crane():
    print("\nCrane: the finished chest, 5.98 x 3.80 x 4.32, against everything fixed")
    d = [s for s in solids() if not s["id"].startswith(("chest_store", "floor", "crane"))]
    path = [(-7, 1.0, 28.5), (-7, 6.2, 28.5), (-7, 6.2, 13), (-7, 12.88, 13), (13, 12.88, 13), (13, 12.88, 26), (13, 12.70, 26)]; worst = (9, "")
    for a, b in zip(path, path[1:]):
        n = max(1, round(math.dist(a, b)/.1))
        for i in range(n+1):
            x, y, z = (a[k]+(b[k]-a[k])*i/n for k in range(3)); c = (x-2.99, x+2.99, y, y+4.32, z-2.30, z+1.50)
            for s in d:
                g = [max(c[2*k]-s["position"][k]-s["size"][k]/2, s["position"][k]-s["size"][k]/2-c[2*k+1], 0) for k in range(3)]
                worst = min(worst, (math.hypot(*g), s["id"]))
    ok(f"nearest fixed thing on the way ({worst[1]})", worst[0], .30)

STEPS = [("Send the bare frame down", "pendant", 0, 1), ("Shoulder sockets", "bolts", 8, 2), ("Back plates", "crane", 0, 2), ("Fit out the cockpit", "by hand", 0, 5),
         ("Ride it in", "pilot's sticks", 0, 0), ("Screens from inside", "by hand", 0, 3), ("Two ties", "bolts", 4, 2), ("Chest front, one piece", "crane", 0, 1),
         ("Through the intakes", "bolts", 4, 2), ("Hatch", "grab", 0, 1), ("Top and collar", "crane", 4, 1), ("Up it comes", "pendant", 0, 0), ("Side covers and belly plates", "by hand", 0, 6),
         ("To the waist", "crane", 0, 0), ("Waist bolts and plugs", "bolts", 4, 0), ("Pull the belly down", "grab", 0, 0), ("Core: bottom shell", "carry", 0, 0), ("Core: panel and ring", "bolts", 0, 0)]

def counts():
    print("\nSteps")
    chest = STEPS[:-2]
    print(f"     {len(chest)} mounting steps, {sum(s[1] == 'crane' for s in chest)} crane trips; pieces, pages and minutes are in parts/whole.py")
    ok("neighbouring steps with the same control", -sum(a[1] == b[1] for a, b in zip(STEPS, STEPS[1:])), 0, "")

# What each action waits for, checked in this order, and what the player is told while it is still to do. A flag set to 0 undoes it.
WAITS = {
    ("base", 1): ("Build the base on the lift first.", ("up", 1)),                    # up to its deck; treads and mounts go on once it is down
    ("mounts", 1): ("Bolt down all four rubber mounts first.", ("base", 1), ("down", 1)),
    ("skeleton", 1): ("Finish the skeleton first.", ("mounts", 1), ("down", 1)),
    ("neck", 1): ("Bolt on the neck mount first.", ("skeleton", 1), ("down", 1)),
    ("cables", 1): ("Run the cables down the skeleton first.", ("neck", 1), ("down", 1)),
    ("dock", 1): ("Build the core dock first.", ("cables", 1), ("up", 1)),
    ("down", 1): ("Send the chest down first.", ("base", 1), ("gauge", 0), ("hooked", 0), ("belly bottom", 0), ("panel", 0), ("belly rails", 0), ("on", 0), ("under", 0)),
    ("core frame", 1): ("Fit the core frame first.", ("dock", 1), ("up", 1)),
    ("sockets", 1): ("Slide in both shoulder sockets first.", ("core frame", 1), ("down", 1)),
    ("socket bolts", 1): ("Bolt the shoulder sockets first.", ("sockets", 1)),
    ("backs", 1): ("Hook on both back plates first.", ("socket bolts", 1)),
    ("cage", 1): ("Finish the cockpit's cage first.",),       # wheels and floor come before it, in whole.py
    ("inner door", 1): ("Hang the cockpit door first.", ("cage", 1)),
    ("seat", 1): ("Fit the pilot's seat first.", ("cage", 1)),
    ("sticks", 1): ("Fit both sticks first.", ("cage", 1)),
    ("pedals", 1): ("Fit the pedals first.", ("cage", 1)),
    ("in", 1): ("Ride the cockpit in first.", ("core frame", 1), ("down", 1), ("inner door", 1), ("seat", 1), ("sticks", 1), ("pedals", 1)),
    ("cockpit plugs", 1): ("Plug in both cockpit cables first.", ("in", 1), ("down", 1)),
    ("side screens", 1): ("Fit both side screens first.", ("in", 1)),
    ("main screen", 1): ("Fit the main screen first.", ("in", 1)),
    ("door", 1): ("Shut the cockpit door first.", ("side screens", 1), ("main screen", 1), ("inside", 0)),
    ("ties", 1): ("Bolt the front ties first.", ("in", 1)),
    ("front", 1): ("Hook on the chest front first.", ("cockpit plugs", 1), ("ties", 1), ("door", 1)),
    ("front bolts", 1): ("Tighten the bolts in both intakes first.", ("front", 1)),
    ("grilles", 1): ("Press in both intake grilles first.", ("front bolts", 1)),
    ("hatch", 1): ("Hang the hatch and pull it shut first.", ("front bolts", 1), ("hatchway", 0)),
    ("top", 1): ("Lower the top on first.", ("backs", 1), ("hatch", 1)),
    ("top bolts", 1): ("Bolt the top down first.", ("top", 1)),
    ("up", 1): ("Bring the chest up first.", ("grilles", 1), ("top bolts", 1), ("on", 0), ("under", 0)),
    ("covers", 1): ("Fit both side covers first.", ("top bolts", 1), ("up", 1)),
    ("belly rails", 1): ("Fit both belly rails first.", ("top bolts", 1), ("up", 1)),       # with the springs and the frame the panel hangs on
    ("panel", 1): ("Fit the under-chest panel first.", ("belly rails", 1), ("up", 1)),
    ("belly bottom", 1): ("Fit the bottom belly plate first.", ("belly rails", 1), ("up", 1)),
    ("belly middle", 1): ("Fit the middle belly plate first.", ("belly bottom", 1)),
    ("belly top", 1): ("Fit the top belly plate first.", ("belly middle", 1)),
    ("hooked", 1): ("Hook the crane onto the chest first.", ("covers", 1), ("panel", 1), ("belly top", 1)),
    ("landed", 1): ("Land the chest on the waist first.", ("hooked", 1), ("gauge", 0), ("leaves", 0)),
    ("bolts", 1): ("Bolt the chest to the waist first.", ("landed", 1), ("leaves", 1)),
    ("plugs", 1): ("", ("landed", 1), ("leaves", 1)),
    ("corners", 1): ("Hook on both corner covers first.", ("bolts", 1), ("leaves", 1)),
    ("held", 0): ("", ("bolts", 1)),                       # the crane lets go of the landed chest
    ("belly down", 1): ("", ("bolts", 1)),
    ("leaves", 0): ("Open the upper leaves first.",), ("leaves", 1): ("Close the upper leaves first.",),
    ("on", 0): ("Step off the lift.",), ("under", 0): ("Step out from under the chest.",),
    ("inside", 0): ("Climb out of the cockpit first.",), ("hatchway", 0): ("Step out of the hatchway first.",),
    ("gauge", 0): ("Pull the round gauge out first.",), ("air", 1): ("", ("gauge", 0)),      # it stands in the core's way in, on its own stand behind the lift
    ("air", 0): ("Set the chest down first.",),            # back onto the lift
    ("hooked", 0): ("Unhook the crane first.", ("air", 0)),
    ("panel", 0): ("Take the under-chest panel off first.", ("hooked", 0)),
    ("belly top", 0): ("Take the top belly plate off first.", ("hooked", 0)),
    ("belly middle", 0): ("Take the middle belly plate off first.", ("belly top", 0)),
    ("belly bottom", 0): ("Take the bottom belly plate off first.", ("belly middle", 0)),
    ("belly rails", 0): ("Take both belly rails off first.", ("panel", 0), ("belly bottom", 0))}
FREE = [("on", 1), ("under", 1), ("inside", 1), ("hatchway", 1), ("part way", 1), ("gauge", 1)]      # where the player walks, letting go of the pendant half way, pushing the round gauge in: never refused in words
FIRST_UP = (("cables", 1), ("on", 0), ("under", 0))      # what "up" waits for until the core dock is in: the bare skeleton rises once so the dock can go in from behind
PLACES = {"on", "under", "inside", "hatchway"}
UPPER = ("sockets", "socket bolts", "backs", "in", "cockpit plugs", "side screens", "main screen", "door", "ties", "front", "front bolts", "grilles", "hatch", "top", "top bolts")
LOW = ("belly rails", "panel", "belly bottom", "belly middle", "belly top")

def refusals():
    """Walk every state the player can reach; follow what each refusal says until the action goes through."""
    print("\nWhat stops a mistake")
    met = lambda w, s: (w[0] in s) == bool(w[1])
    def told(a, s):
        for w in FIRST_UP if a == ("up", 1) and "core frame" not in s else WAITS[a][1:]:
            if not met(w, s): return told(w, s) or w
    def can(a, s):
        if "landed" in s and a[0] in ("down", "up", "part way", "on", "under", "hooked", "air", "gauge", *LOW): return False    # the pendant goes dead with the floor plate up; low parts come off only at the lift
        if a == ("inside", 1): return "in" in s and "door" not in s and a[0] not in s       # the way into the cockpit is open
        if a == ("hatchway", 1): return "front" in s and "hatch" not in s and a[0] not in s
        if a == ("air", 1): return "hooked" in s and a[0] not in s
        if a == ("gauge", 1): return {"cables", "up"} <= s and not {"air", "gauge"} & s      # it goes in from behind, level with a raised chest
        if a == ("held", 0): return "held" in s
        if a == ("part way", 1): return any(not met(d, s) and told(d, s) is None for d in (("down", 1), ("up", 1)))
        return not met(a, s)
    def act(a, s):
        n = set(s)
        if a[0] in ("down", "up", "part way"): n -= {"down", "up"}
        if a[0] in PLACES or a[0] == "in": n -= PLACES
        if a == ("in", 1): n.add("inside")                  # the pilot rode in
        if a == ("landed", 1): n -= {"hooked", "air"}; n.add("held")
        if a[1]: n.add(a[0])
        else: n.discard(a[0])
        return frozenset(n-{"part way"})
    # at the start the lift is empty and up
    start = frozenset({"up", "leaves"}); seen, todo, tries, longest, bad = {start}, [start], 0, 0, set()
    while todo:
        s = todo.pop()
        # what must be true of the real thing, whatever the table says
        if "landed" not in s:
            if any(u in s for u in LOW) and "up" not in s: bad.add("a low part on with the lift not up")
            if any(u in s for u in LOW) and any(u not in s for u in UPPER): bad.add("a low part on an unfinished chest")
            if "hooked" in s and any(u not in s for u in (*UPPER, *LOW, "covers", "up")): bad.add("crane on an unfinished chest")
            if any(u in s for u in UPPER) and any(u not in s for u in UPPER) and "down" not in s: bad.add("lift moved with the upper chest half built")
            if "top" in s and "backs" not in s: bad.add("top on before the back plates")
            if "in" in s and not {"cage", "inner door", "seat", "sticks", "pedals"} <= s: bad.add("ridden in without the seat, sticks, pedals or door")
            if "dock" not in s and any(u in s for u in UPPER): bad.add("something on the skeleton before the core dock, which needs the lift up")
            if "front" in s and "cockpit plugs" not in s: bad.add("chest front on before the cockpit's cables, which nobody can reach after it")
            if "down" in s and "base" not in s: bad.add("lift down with no deck over the pit")
        if {"door", "inside"} <= s or {"hatch", "hatchway"} <= s: bad.add("somebody shut in")
        if "gauge" in s and ("up" not in s or {"air", "landed"} & s): bad.add("the lift or the chest moved with the round gauge in")
        if ("air" in s or "landed" in s) and "up" not in s: bad.add("an open pit after the chest has left")
        if "belly down" in s and "bolts" not in s or "bolts" in s and not {"landed", "covers"} <= s: bad.add("waist steps out of order")
        for a in [*WAITS, *FREE]:
            if not can(a, s): continue
            first = told(a, s) if a in WAITS else None
            if first is None:
                if a[0] in ("down", "up", "part way") and (PLACES | {"hooked"}) & s: bad.add("lift moved with somebody on, in or under it, or with the crane on")
                n = act(a, s)
                if n not in seen: seen.add(n); todo.append(n)
                continue
            tries += 1; t, steps = s, 0
            while first and steps < 60:
                if not WAITS[first][0] or not can(first, t) or told(first, t): bad.add((a, first)); break
                t = act(first, t); first = told(a, t); steps += 1
            if steps >= 60: bad.add((a, "loop"))
            longest = max(longest, steps)
    done = any("belly down" in s and "plugs" in s and "held" not in s for s in seen)
    print(f"     {len(seen)} states the player can reach, {tries} refused tries, the longest puts right in {longest} steps")
    ok("refusals that name something impossible, or states the real chest forbids", -len(bad), 0, ""); ok("the build can be finished", int(done), 1, "(yes)")
    for b in sorted(bad, key=str)[:6]: print("       ", b)
    page = open(os.path.join(HERE, "direction.md"), encoding="utf-8").read(); lost = [w[0] for w in WAITS.values() if w[0] and w[0] not in page]
    ok("lines missing from direction.md's table", -len(lost), 0, "")
    for w in lost: print("       ", w)

if __name__ == "__main__":
    for f in (lift, ride, settled, ways_in, at_the_lift, cockpit_view, gantry, belly, workshop, crane, counts, refusals): f()
    print("\nFAILED: "+", ".join(FAILS) if FAILS else "\nAll checks pass."); sys.exit(bool(FAILS))
