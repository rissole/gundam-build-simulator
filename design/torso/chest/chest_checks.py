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
HOOKS = [(.80, .94, .90, 1.16, 15.12, 15.18), (1.42, 1.56, .90, 1.16, 15.12, 15.18)]          # of the chest front, over the rail
LEGS = [(1.02, 1.18, .945, 1.055, 11.38, 12.45), (1.02, 1.18, -.765, -.655, 11.38, 12.45)]    # lower ribs, outside the waist-bolt windows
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
BACK_PLATE = (1.04, 2.40, -1.50, -1.40, 12.60, 15.20)         # box round its flat part; it leans forward above Z14.50
BACK_EDGE = [(12.60, 1.62), (13.10, 2.05), (14.50, 2.34), (14.80, 2.40), (15.05, 2.25), (15.051, 1.60), (15.20, 1.50)]   # height, outer |X|
BACK_HOOK = (1.10, 1.35, -1.42, -.60, 14.63, 14.70)
back_y = lambda z: T.chest(z)[1]                              # its rear face is the settled outline
FRONT_BOLTS = [(1.55, 1.17, 13.85), (1.60, 1.17, 14.30)]      # in the back wall of a chest front, seen through its intake
INTAKE = [(1.46, 13.62), (1.90, 13.72), (2.06, 14.58), (1.55, 14.44)]
LEAF_Y, LINE_Y, ANCHOR_Z = 2.60, 2.95, 20.40  # closed upper leaf's outer edge, new rope line, height the ropes hang from
PLATES = [(11.70, 12.20), (11.30, 11.80), (10.90, 11.40)]     # belly plates, down
SLOPE = .30 / .80                             # belly outline, forward per metre up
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

def ride():
    print("\nThe cockpit's way in")
    fixed = LEGS+BRACKET+MOUNT+DECK+[LEDGE, (*T.DOCK,), CHEST_TRACK, (0, 1.58, *RAIL[2:]), (0, 1.32, -1.10, -.82, 12.70, 12.95)]+[(1.475, 1.605, y-.055, y+.055, 13.60, 14.85) for y in (-.71, 1.0)]
    body, ears = (0, .70, -.55, 1.00, 12.55, 14.75), (.70, .92, -.40, .82, 12.50, 12.60); worst = (9, "")
    wheel = {k: (x0, x1, y-WHEEL_R, y+WHEEL_R, WHEEL_AXLE-DROP-WHEEL_R, WHEEL_AXLE-DROP+WHEEL_R) for k, (x0, x1, y) in TRACK.items()}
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
    ok("chest's track clear of the under-chest panel", 1.28+.62*(12.22-12.18)/.39-CHEST_TRACK[3], .05)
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
    for z, x in ((12.40, 1.52),): ok("covers would still pass the floor opening, if the lift went down with them on", OPENING[0]-x, .05)
    ok("covers clear of the service plugs below", 11.45-11.25, .10); ok("covers under the moving pauldron", T.BAY_FLOOR[5]-13.25, 0)
    ok("covers outside the ribs", 1.15-LEGS[0][1]+.04, 0); ok("covers over the frame's rear corners, seen from in front", 1.32-1.20, 0)
    ok("under-chest panel on: past the opening's front edge, so the lift must stay up", 2.00-OPENING[2], .0)
    print("\nBack")
    ok("back plates out of the shoulder bay", min(-1.09-(back_y(z)+.10) for z, x in BACK_EDGE if x > 1.601), 0)
    ok("back plates behind the top", -.95-(back_y(15.20)+.10), .03)
    ok("back hooks clear of ribs, brackets and band", min([1.41-BACK_HOOK[1]]+[clear(BACK_HOOK, b) for b in BRACKET]+[1.475-BACK_HOOK[1]]), .04)
    ok("back plate to the backpack pads, sideways", BACK_PLATE[0]-PADS[0][1], .03)
    ok("back plates apart, for the core's lifting line", 2*BACK_PLATE[0], 1.52)
    ok("back plate over the core's way in", BACK_PLATE[4]-12.60, 0)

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
    y = lambda z: 1.10+(z-11.40)*SLOPE
    inner = y(10.90)-.06; ok("last plate, down, in front of the waist band (Y+0.80)", inner-.80, .02)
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
    parts, bolts = sum(s[3] for s in chest), sum(s[2] for s in chest)
    print(f"     {len(chest)} steps, {parts} parts, {bolts} loose bolts, 2 plugs, {sum(s[1] == 'crane' for s in chest)} crane trips")
    ok("neighbouring steps with the same control", -sum(a[1] == b[1] for a, b in zip(STEPS, STEPS[1:])), 0, "")
    trips, near, walk = 15, 4, 2*36/2.8           # hand loads from aisles 3 and 4, about 36 m away, at 2.8 m/s; sockets and covers stand by the lift
    t = trips*(walk+8)+near*20+bolts*6+4*55+2*12+15+150
    print(f"     about {t/60:.0f} minutes, {trips*walk/60:.0f} of them walking to the shelves; each metre nearer saves {trips*2/2.8:.0f} s")

if __name__ == "__main__":
    for f in (lift, ride, settled, at_the_lift, cockpit_view, gantry, belly, workshop, crane, counts): f()
    print("\nFAILED: "+", ".join(FAILS) if FAILS else "\nAll checks pass."); sys.exit(bool(FAILS))
