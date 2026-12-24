#!/usr/bin/env python3
"""Power core direction: does it fit the dock, the shelves and the rig, does its pressure door shut and
latch, and can every bolt be seen and reached from the floor? Plain geometry, no game. Run: python3 design/torso/core/core_checks.py

World metres on the heavy module rig: x east, y up, z towards the gantry. The core's axis is
x 3.25, y 1.30; robot Y = 13 - z, so the nose points to low z and the flange to high z.
"""
import json, math, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
AX, AY = 3.25, 1.30
EYE, CROUCH, REACH, BODY = 1.63, .93, 2.35, .26            # as F3-space.py and the game
# ---- the proposal -------------------------------------------------------------------------
Z0, Z1, Z2 = 12.43, 14.03, 14.14                           # body front, flange front, flange back
R, RI, RF = .42, .39, .47                                  # shell outside, shell inside, flange
BOTTOM = 50.4                                              # bottom shell: half angle from straight down
PANEL = (360-2*BOTTOM)/3                                   # three identical panels
SEAM_LOW, SEAM_TOP = BOTTOM-90, 90-PANEL/2                 # elevations on the near (east) side
LIP = .30                                                  # shell ends turn in to this radius at the nose
COILS = (12.90, 13.22, 13.54, 13.86); COIL = (.19, .30, .12)
BORE = .19; HEART = (.18, 1.30); HEART_IN = 14.055         # radius, length; back end when home, 5 mm under the door's seat
PUSH = .845; STOPS = (.845, .64, .32, 0)                   # what is left to go at each rest; three coils, three pulls
DISH = (.15, .07)                                          # the heart's hollow back end: radius, depth down to its glass
# ---- the pressure door, in the rear ring --------------------------------------------------
SEAT, WELL, DOOR = Z1+.03, .40, .395                       # floor and radius of the well sunk in the ring; door radius
PAN, RIM = 14.08, .35                                      # floor of the door's dished back; its thick rim from here out
HX, HZ, OPEN = AX-.42, 14.12, 100                          # hinge line (upright, far side); how far it opens
BARREL = (.045, .122, .025)                                # two hinge barrels, above and below the west dock bolt: from, to, radius
EASE = (.388, .045, 14.10)                                 # the rim beside the hinge, between the pockets: eased to this radius, over this half height, from this depth back, or it jams on the ring's wall
LATCH = tuple(22.5+45*k for k in range(8)); LZ, LR = 14.10, .018      # eight latch bolts: angles, depth, radius
TIP, BODY_IN, SLOT = .437, .21, .008                       # bolts home: tip, inner end of the thick part; half width of the slot that shows them home
CAM = (.045, .095, .106, 12.5)                             # slotted disc on the hub: the bolts' pins ride from, to; its radius; last degrees of plain arc
SNAP, WIDE, TANG = 45, .0105, .014                         # the lever is snatched from here on; slot width in the disc; width of a bolt's thin inner end
LEVER = (.415, .050, 14.19, 14.25); UP, SHUT = 90, -22.5   # forged arm: tip, half width at the boss, front, back; hand angle open and shut
GRIP = (.25, .031, 14.235, .034)                           # fat round grip: starts at, radius, depth of its middle; half width of the arm where it meets it
BOSS, HUB, BACK, ROOM, PACK = .075, .035, 14.28, 14.46, 14.50         # the lever's boss; its shaft; rearmost point of the core; as far as T1 lets it reach; the closed backpack
PORT = (.110, .150, 15)                                    # eight windows round the hub: from, to, half angle
NOTCH, GRAB = (.345, .08), (.375, 14.10)                    # cut through the door's free edge: from radius, half height; the grab bar across it
BUFFER = (.155, .178, .010)                                # rubber ring on the door's inner face that presses the heart home: from, to, how proud
YOKE = (.424, .466, 38.6, 51.4, 14.04, 14.16, 14.20, .50, .59)        # the crane's yoke. Two fingers in the ring's upper notches: radius from, to, angle from, to, depth from, to; its arch: to, radius from, to
MAGNET = (.545, .06, 14.29)                                # the crane's magnet on the arch's back: height over the axis, half size, rear face; its line hangs at the middle
PAD_W, PAD_R = .11, .455                                   # front lifting pads: width across the seam, outer radius
PROUD = .06                                                # the lid rests this high until pressed
JAW_LIFT, POST = .25, 2.70                                 # today's clamp stroke; the clamp posts' x
SHELF = {"large": (1.70, .75, .60), "medium": (.78, .60, .50), "small": (.55, .37, .28)}

def rig(jaws):
    """Rig boxes at the core template: (id, centre, half size, roll about z).
    jaws: 'down' closed, 'up' risen 0.25 m as today, 'aside' risen and turned a quarter about the post."""
    W = json.load(open(os.path.join(ROOT, "game/workshop/assets/workshop-layout.json")))["workshop"]
    G, out = W["groups"], []
    def place(name):
        x = y = z = a = 0.0; chain = []
        while name: chain.append(G[name]); name = G[name].get("parent", "")
        for g in reversed(chain):
            p = g.get("position", [0, 0, 0]); c, s = math.cos(a), math.sin(a)
            x += c*p[0]-s*p[1]; y += s*p[0]+c*p[1]; z += p[2]
            a += math.radians(g.get("rotation_degrees", [0, 0, 0])[2])
        return x, y, z, a
    for s in W["solids"]:
        i = s["id"]
        if not i.startswith(("bulky_foot", "bulky_screw", "bulky_inner", "bulky_crossbeam", "bulky_insert_core", "bulky_jaw_core")): continue
        x, y, z, a = place(s["parent"]); p = s["position"]; c, n = math.cos(a), math.sin(a)
        at, half = [x+c*p[0]-n*p[1], y+n*p[0]+c*p[1], z+p[2]], [v/2 for v in s["size"]]
        if "jaw_core" in i and jaws != "down":
            at[1] += JAW_LIFT
            if jaws == "aside": at[2] -= at[0]-POST; at[0] = POST; half = [half[2], half[1], half[0]]
        out.append((i, tuple(at), half, a))
    pads = sorted((b for b in out if "jaw_core" in b[0] and b[0].endswith("contact")), key=lambda b: b[1][2])
    (_, c, h, _), z1 = pads[0], pads[1][1][2]; top, z0 = c[1]+h[1], c[2]
    out.append(("bulky_jaw_core_bar", (c[0], top+.03, (z0-.31+z1)/2), [.03, .03, (z1-z0+.31)/2], 0))         # joins both arms, so they swing as one
    out.append(("bulky_jaw_core_grip", (c[0], top-.16, z0-.29), [.015, .16, .015], 0))                       # hangs clear in front of the nose
    return out

def in_box(q, b):
    _, c, h, a = b
    dx, dy = q[0]-c[0], q[1]-c[1]; co, si = math.cos(-a), math.sin(-a)
    return abs(co*dx-si*dy) < h[0] and abs(si*dx+co*dy) < h[1] and abs(q[2]-c[2]) < h[2]

def sector(r0, r1, z0, z1, a0=None, a1=None, dy=0):
    def inside(q):
        x, y, z = q[0]-AX, q[1]-AY-dy, q[2]
        if not z0 < z < z1: return False
        r = math.hypot(x, y)
        return r0 < r < r1 and (a0 is None or (math.degrees(math.atan2(y, x))-a0) % 360 < a1-a0)
    return inside

def shell(a0, a1, dy=0):
    s = [sector(RI, R, Z0, Z1, a0, a1, dy)]+[sector(LIP, R, z, z+.03, a0, a1, dy) for z in (Z0, Z1-.03)]     # rims at both ends
    return lambda q: any(k(q) for k in s)
def bottom():
    s, w = shell(270-BOTTOM, 270+BOTTOM), sector(-1, LIP, Z0, Z0+.03)
    slots = [sector(LIP, RI, z-.07, z+.07, 232, 308) for z in COILS]                                        # the coils sit in these
    return lambda q: s(q) or (w(q) and q[1]-AY < .15) or any(k(q) for k in slots)
near = lambda: shell(SEAM_LOW, SEAM_TOP)
far = lambda: shell(180-SEAM_TOP, 180-SEAM_LOW)
lid = lambda dy=0: shell(SEAM_TOP, 180-SEAM_TOP, dy)
def rear():
    """The ring: a 3 cm floor with the heart's bore, and a wall round the door's well, cut for hinge and latch bolts."""
    floor, wall = sector(BORE, RF, Z1, SEAT), sector(WELL, RF, SEAT, Z2)
    def inside(q):
        if q[2] < Z1 or q[2] > Z2: return False
        if not floor(q) and not wall(q): return False
        x, y = q[0]-AX, q[1]-AY; r, a = math.hypot(x, y), math.degrees(math.atan2(y, x)) % 90; a = min(a, 90-a); side = r*math.sin(math.radians(a))
        if r > .42 and a > 38: return False                                                                   # the four diagonal notches, right through: the dock's guides pass the lower two
        if floor(q): return True
        if BARREL[0]-.002 < side < BARREL[1]+.002 and q[2] > HZ-BARREL[2]-.003: return False                  # hinge pockets, the same pair in every quarter
        w = abs(r*math.sin(math.radians(a-22.5)))                                                             # bolt sockets: round holes with ring behind them, and a narrow slot to see in
        return not (r < TIP+.002 and (math.hypot(w, q[2]-LZ) < LR+.001 or w < SLOT and q[2] > LZ))
    return inside

def bolt(turn):
    """How far the latch bolts stand back from home with the lever `turn` degrees short of shut."""
    return max(0, turn-CAM[3])/(UP-SHUT-CAM[3])*(CAM[1]-CAM[0])

def bolt_points(home, back=0):
    """Points on the latch bolts' outer ends, thrown or drawn, with the whole shut door pulled `back` towards the rear."""
    shift = 0 if home else bolt(UP-SHUT); out = []
    for a in LATCH:
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
        for r in (.37, .41, .42, TIP):
            for t in range(0, 360, 20):
                w, h = LR*math.cos(math.radians(t)), LR*math.sin(math.radians(t)); out.append((AX+(r-shift)*c-w*n, AY+(r-shift)*n+w*c, LZ+h+back))
    return out

def swing(q, deg):
    """Where a point of the shut door goes with the door `deg` open: its free edge comes back towards you."""
    t = math.radians(deg); x, z = q[0]-HX, q[2]-HZ
    return HX+x*math.cos(t)-z*math.sin(t), q[1], HZ+x*math.sin(t)+z*math.cos(t)

def arm(u):
    """Half the lever's width, `u` out from its middle: a tapered arm, then the round grip."""
    return LEVER[1]+(GRIP[3]-LEVER[1])*u/GRIP[0] if u < GRIP[0] else GRIP[1]
def lever_points(a):
    c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(AX+u*c-w*n, AY+u*n+w*c, z) for u in [.415*k/16 for k in range(17)] for w in (-arm(u), arm(u)) for z in ((LEVER[2], LEVER[3]) if u < GRIP[0] else (GRIP[2]-GRIP[1], GRIP[2]+GRIP[1]))]

def yoke(q):
    """The crane's yoke and its magnet, hooked on."""
    x, y, z = abs(q[0]-AX), q[1]-AY, q[2]; r, a = math.hypot(x, y), math.degrees(math.atan2(y, x)); f0, f1, a0, a1, z0, z1, z2, r0, r1 = YOKE
    if f0 < r < f1 and a0 < a < a1 and z0 < z <= z1 or z1 <= z < z2 and (r0 < r < r1 and a > a0 or f0 < r < r1 and a0 < a < a1): return True
    return x < MAGNET[1] and abs(y-MAGNET[0]) < MAGNET[1] and z2 <= z < MAGNET[2] or math.hypot(x, z-(z2+MAGNET[2])/2) < .012 and y > MAGNET[0]
def yoke_points():
    f0, f1, a0, a1, z0, z1, z2, r0, r1 = YOKE; fan = lambda a, b, n: [a+(b-a)*k/n for k in range(n+1)]
    p = [(r, a, z) for r in fan(f0, f1, 4) for a in fan(a0, a1, 6) for z in fan(z0, z1, 6)]+[(r, a, z) for r in fan(r0, r1, 3) for a in fan(a0, 90, 16) for z in (z1, z2)]+[(r, a, z) for r in fan(f0, r0, 3) for a in fan(a0, a1, 4) for z in (z1, z2)]
    return [polar(r, b, z) for r, a, z in p for b in (a, 180-a)]+[(AX+i*MAGNET[1], AY+MAGNET[0]+j*MAGNET[1], z) for i in (-1, 0, 1) for j in (-1, 0, 1) for z in (z2, MAGNET[2])]

def door(deg=0, lever=UP):
    """The door as a solid, `deg` open. Its latch bolts are left out."""
    c, n, co, si = *[f(math.radians(lever)) for f in (math.cos, math.sin)], *[f(math.radians(deg)) for f in (math.cos, math.sin)]
    def inside(q):
        if q[2] < SEAT-.1: return False
        x, y, z = q[0]-HX, q[1]-AY, q[2]-HZ; x, z = HX-AX+x*co+z*si, HZ-x*si+z*co; r = math.hypot(x, y)              # back onto the shut door
        if r > NOTCH[0] and x > 0 and abs(y) < NOTCH[1]: return False
        if r < DOOR and SEAT < z < PAN or r < (CAM[2] if z < 14.11 else HUB if z < 14.118 else BOSS) and PAN <= z < BACK: return True
        u, w = x*c+y*n, y*c-x*n
        if 0 < u < GRIP[0]+.01 and abs(w) < arm(u) and LEVER[2] < z < LEVER[3] or GRIP[0] <= u < LEVER[0] and math.hypot(w, z-GRIP[2]) < GRIP[1]: return True
        a = (math.degrees(math.atan2(y, x))-22.5) % 45; a = min(a, 45-a)
        return RIM < r < rim_edge(x, y, z) and PAN <= z < Z2 and r*math.sin(math.radians(a)) > LR+.002
    return inside

def rim_edge(x, y, z):
    """The door's outer radius at a point given from its axis: eased between the hinge barrels."""
    return EASE[0] if x < 0 and abs(y) < EASE[1] and z > EASE[2] else DOOR

def door_points():
    """Points on the shut door's skin, hinge arms and lever. The hinge side is sampled every 4 mm: it turns closest to the ring's wall."""
    p = [polar(r, a, z) for a in range(0, 360, 3) for r, zs in ((DOOR, (SEAT+.001, PAN, Z2)), (.38, (SEAT+.001, Z2)), (.30, (SEAT+.001,)), (.20, (SEAT+.001,)), (BOSS, (SEAT+.001, BACK))) for z in zs]
    t = [k*math.pi/6 for k in range(12)]; r = BARREL[2]
    p += [(HX+r*math.cos(k), AY+s*y, HZ+r*math.sin(k)) for k in t for s in (-1, 1) for y in BARREL[:2]]
    for y in [.004*k for k in range(-45, 46)]:
        for z in (SEAT+.001, PAN, EASE[2], EASE[2]+.001, 14.11, 14.12, 14.13, Z2): e = rim_edge(-1, y, z); p.append((AX-math.sqrt(e*e-y*y), AY+y, z))
    return p+[q for a in (UP, SHUT) for q in lever_points(a)]
coils = lambda: [sector(COIL[0], COIL[1], z-COIL[2]/2, z+COIL[2]/2) for z in COILS]
heart = lambda back=HEART_IN: sector(-1, HEART[0], back-HEART[1], back)

def polar(r, deg, z): t = math.radians(deg); return (AX+r*math.cos(t), AY+r*math.sin(t), z)
def out(deg): t = math.radians(deg); return (math.cos(t), math.sin(t), 0)

def stands(boxes, deg=None):
    """Floor spots with room for the player's body beside the rig, the core and, if it is on, the door."""
    good = []
    for i in range(-12, 13):
        for j in range(-14, 17):
            x, z = AX+i*.2, 13+j*.2
            if any(abs(x-c[0]) < h[0]+BODY and abs(z-c[2]) < h[2]+BODY and c[1]-h[1] < 1.8 for _, c, h, a in boxes): continue
            if abs(x-AX) < RF+BODY and 12.35-BODY < z < (14.16 if deg is None else BACK)+BODY: continue
            if deg and min(math.dist((x, z), swing((HX+.082*k, AY, HZ), deg)[::2]) for k in range(11)) < BODY+.09: continue
            good.append((x, z))
    return good

def free(a, b, solids, boxes):
    """Nothing between two points (sampled every centimetre)."""
    v = [b[m]-a[m] for m in range(3)]; n = max(3, int(math.sqrt(sum(k*k for k in v))/.01))
    for k in range(2, n):
        q = tuple(a[m]+v[m]*k/n for m in range(3))
        if any(s(q) for s in solids) or any(in_box(q, x) for x in boxes): return False
    return True

def look(p, n, solids, boxes, spots):
    """Stands from which p, on a face pointing along n, is in reach and in plain sight."""
    found = []
    for eye, pose in ((EYE, "standing"), (CROUCH, "crouched")):
        for x, z in spots:
            v = (x-p[0], eye-p[1], z-p[2]); d = math.sqrt(sum(k*k for k in v))
            if d <= REACH and sum(a*b for a, b in zip(v, n)) >= .17*d and free(p, (x, eye, z), solids, boxes): found.append((d, pose, x, z))
    return found

def hits(moving, path, solids, boxes):
    """First thing a panel touches on its way in: points on the panel against everything present."""
    pts = [polar(r, a, z) for a, r, z in moving]
    for dx, dy, *dz in path:
        for p in pts:
            q = (p[0]+dx, p[1]+dy, p[2]+sum(dz))
            for name, s in solids:
                if s(q): return "HITS the "+name
            for b in boxes:
                if in_box(q, b): return "HITS "+b[0]
    return "clear"

def panel_points(a0, a1):
    n = 24; pts = []
    for i in range(n+1):
        a = a0+.6+(a1-a0-1.2)*i/n
        for z in [Z0+.015+(Z1-Z0-.03)*k/32 for k in range(33)]: pts += [(a, R-.002, z), (a, RI+.002, z)]
        pts += [(a, r, z) for r in (LIP+.003, .34, .38) for z in (Z0+.015, Z1-.015)]
    return pts

def door_checks(aside, far_panel, heart):
    """Does the door swing, stop on a proud heart, latch, clear the dock bolts and backpack, and show the glow?"""
    ring, skin = rear(), door_points()+bolt_points(False)+[polar(.31, a+s*6, LZ+.024) for a in LATCH for s in (-1, 1)]; bad = lambda t, solids: next((n for q in skin for n, s in solids if s(swing(q, t))), None)
    print("DOOR  %.0f mm across in a %.0f mm well, %.0f mm thick; metal left inside the dock bolts' seats %.0f mm; %.0f%% of the core's back" % (2000*DOOR, 2000*WELL, 1000*(Z2-SEAT), 1000*(.445-.024-WELL), 100*(DOOR/RF)**2))
    H = [("ring", ring), ("heart", heart()), ("far panel", far_panel)]; stuck = [(t, n) for t in range(0, OPEN+1) for n in [bad(t, H)] if n]
    post = [b[0] for t in range(0, OPEN+1, 5) for q in skin for b in aside if in_box(swing(q, t), b)]
    print("  swings 0..%d deg with the heart home: %s; rig and clamps: %s" % (OPEN, "clear" if not stuck else stuck[:3], "clear" if not post else post[0]))
    for out in (.32, .04, .015):
        t = next((t/4 for t in range(4*OPEN, -1, -1) if bad(t/4, [("heart", heart(HEART_IN+out))])), None); print("  heart %3.0f mm short of home: the door stops on it %s" % (1000*out, "NEVER" if t is None else "%.0f deg open" % t))
    held = lambda home: next(("caught after %d mm" % d for d in range(80) if any(ring(q) for q in bolt_points(home, d/1000))), "free")
    print("  pull the shut door straight back: bolts home, %s; bolts drawn, %s; ring left behind each bolt %.0f mm" % (held(True), held(False), 1000*(Z2-LZ-LR)))
    path = lambda k: [(r*math.cos(math.radians(45*k+u)), r*math.sin(math.radians(45*k+u))) for u in [v/2 for v in range(int(2*(UP-SHUT))+1)] for r in [CAM[1]-bolt(UP-SHUT-u)]]
    print("  cam disc: %.1f mm of metal between neighbouring slots, %.1f mm from slot to hub; %.0f mm between the bolts' inner ends when drawn" % (
        1000*(min(math.dist(p, q) for p in path(0) for q in path(1))-WIDE), 1000*(CAM[0]-WIDE/2-HUB), 1000*(2*CAM[0]*math.sin(math.radians(22.5))-TANG)))
    print("  the heart stops %.0f mm short of the door's plate, and the rubber ring stands %.0f mm proud: pressed %.0f mm" % (1000*(SEAT-HEART_IN), 1000*BUFFER[2], 1000*(BUFFER[2]-SEAT+HEART_IN)))
    turn = UP-SHUT; print("  the bolts reach the ring %.0f deg into the pull; the last %d deg are snatched and drive them %.0f mm; the slots end in plain arcs %.1f deg long, so the bolts can't turn the disc back" % (next(v/10 for v in range(1200) if TIP-bolt(turn-v/10) >= WELL), SNAP, 1000*bolt(SNAP), CAM[3]))
    print("  latch: lever turns %.1f deg; bolts slide %.0f mm, tips from r %.3f (door edge %.3f) to %.3f: %.0f mm into the ring, %.0f mm of ring beyond" % (turn, 1000*bolt(turn), TIP-bolt(turn), DOOR, TIP, 1000*(TIP-WELL), 1000*(RF-TIP)))
    print("  bolts still in the ring with the lever part-way back: "+", ".join("%d deg %.0f mm" % (a, 1000*max(0, TIP-bolt(a)-WELL)) for a in (15, 45, 75, 90)))
    gap = min(math.degrees(abs((a-b+180) % 360-180)*math.pi/180) for a in LATCH for b in (0, 45, 90, 135, 180, 225, 270, 315))
    print("  every bolt is %.1f deg from a dock bolt or ring joint; hinge pockets to bolt sockets %.0f mm; hinge out to r %.3f of %.2f" % (gap, 1000*(WELL*math.sin(math.radians(22.5))-LR*math.cos(math.radians(22.5))-BARREL[1]), math.hypot(AX-HX+BARREL[2], BARREL[1]), RF))
    c = lambda a: min(math.hypot(x-.445*math.cos(math.radians(b)), y-.445*math.sin(math.radians(b))) for b in (0, 90, 180, 270) for r in [.01*k for k in range(42)] for w in (-arm(r), arm(r)) for x, y in [(r*math.cos(math.radians(a))-w*math.sin(math.radians(a)), r*math.sin(math.radians(a))+w*math.cos(math.radians(a)))])
    print("  a dock bolt's seat (24 mm radius) is %.0f mm from the shut lever, %.0f mm from the door, %.0f mm from a hinge barrel" % (1000*c(SHUT)-24, 1000*(.445-DOOR)-24, 1000*BARREL[0]-24))
    eyes = [(AX+.2*i, AY+.2*j, 14.95+.2*k) for i in range(-8, 9) for j in range(-6, 7) for k in range(7)]; shares = [], []
    for a in (0, 90, 180, 270):
        p = polar(.445, a, Z2+.005); e = [e for e in eyes if math.dist(e, p) < REACH]; [s.append(100*sum(free(p, q, w, []) for q in e)/len(e)) for s, w in zip(shares, ([door(0, SHUT)], [door(0, SHUT), yoke]))]
    print("  dock bolts E, N, W, S past the shut lever: seen from %s of the eye places within reach behind the core; with the crane's yoke, magnet and line still on: %s" % tuple(", ".join("%.0f%%" % v for v in s) for s in shares))
    wide = [swing(q, t) for t in range(0, OPEN+1, 5) for q in skin]; face = [q for q in wide if abs(abs(q[0]-AX)-.50) < .05 and abs(q[1]-AY-.23) < .05 and q[2] < 14.19]
    print("  docked, it swings within X %+.2f..%+.2f (chest opening +-0.72) and back to Y %.2f; the dock's two service faces: %s" % (min(q[0] for q in wide)-AX, max(q[0] for q in wide)-AX, 13-max(q[2] for q in wide), "HIT" if face else "clear"))
    print("BEHIND THE RING (robot Y)  ring and door %.2f; lever and boss %.2f, so %.2f m in all; door room ends %.2f; closed backpack %.2f, %.2f m behind the lever; room for fingers in front of the grip %.0f mm" % (
        13-Z2, 13-BACK, BACK-Z2, 13-ROOM, 13-PACK, PACK-BACK, 1000*(GRIP[2]-GRIP[1]-Z2)))
    yoke_checks()
    glow = lambda eye: sum(math.hypot(*(eye[m]+(p[m]-eye[m])*(HEART_IN-DISH[1]-eye[2])/(p[2]-eye[2])-(AX, AY)[m] for m in (0, 1))) < DISH[0] for p in ports)/len(ports)
    ports = [polar(PORT[0]+(PORT[1]-PORT[0])*i/4, 45*k+PORT[2]*j/3, SEAT) for k in range(8) for i in range(5) for j in range(-3, 4)]
    print("  glow: windows clear of the shut lever %.0f%%; of their area, the heart's glass fills %.0f%% from straight behind, %.0f%% from 0.5 m aside at 1.5 m; the rest shows the lit wall of its end" % (
        100*sum(not door(0, SHUT)((p[0], p[1], LEVER[2]+.01)) for p in ports)/len(ports), 100*glow((AX, AY, BACK+1.5)), 100*glow((AX+.5, AY+.2, BACK+1.5))))
    v = math.pi*(WELL**2-BORE**2)*(Z2-SEAT); d = math.pi*(DOOR**2*(PAN-SEAT)+(DOOR**2-RIM**2)*(Z2-PAN)*.8+BOSS**2*(BACK-14.118))+8*math.pi*LR**2*.31+.0021
    print("  metal: %.3f m3 out of the ring, %.3f m3 back as the door" % (v, d))

# What each action waits for, checked in this order, and what the player is told while it is still to do. A flag set to 0 undoes it.
WAITS = {
    ("waist", 1): ("Bolt the chest to the waist first.",),
    ("shell", 1): ("Lay the bottom shell first.", ("waist", 1)),
    ("far", 1): ("Bolt on the far panel first.", ("shell", 1)),
    ("ring", 1): ("Bolt on the rear ring first.", ("far", 1)),
    ("contact made", 1): ("Finish the front contact on the workbench first.",),    # every sub-assembly has such a line; these four stand for the rest
    ("contact", 1): ("Bolt in the front contact first.", ("contact made", 1), ("ring", 1)),
    ("door made", 1): ("Finish the pressure door on the workbench first.",),
    ("hung", 1): ("Hang the door first.", ("door made", 1), ("ring", 1)),
    ("coils made", 1): ("Finish the four coils on the workbench first.",),
    ("coils", 1): ("Fit the four coils first.", ("coils made", 1), ("contact", 1)),
    ("leads", 1): ("Plug in the coil leads first.", ("coils", 1)),
    ("nose", 1): ("Slide the nose cover down first.", ("leads", 1)),
    ("joined", 1): ("Finish the heart on the workbench first.",),
    ("in", 1): ("Put the heart in first.", ("joined", 1), ("hung", 1), ("coils", 1)),
    ("home", 1): ("Push the heart home first.", ("in", 1)),
    ("shut", 1): ("Swing the door shut first.", ("home", 1)),
    ("latched", 1): ("Throw the door lever first.", ("shut", 1)),
    ("near", 1): ("Bolt on the near panel first.", ("latched", 1), ("nose", 1)),
    ("lid", 1): ("Lay the lid on first.", ("near", 1)),
    ("over", 1): ("Swing the clamps over the lid first.", ("hooked", 0), ("lid", 1)),
    ("down", 1): ("Press Down to push the lid home first.", ("over", 1)),
    ("front pads", 1): ("Bolt on the front lifting pads first.", ("pressed", 1)),
    ("down", 0): ("Press Up to raise the clamps first.",),
    ("over", 0): ("Swing the clamps aside first.", ("down", 0)),
    ("hooked", 1): ("", ("latched", 1), ("front pads", 1), ("over", 0)),
    ("hooked", 0): ("Unhook the crane first.",),
    ("latched", 0): ("Pull the door lever up first.", ("hooked", 0)),
    ("shut", 0): ("", ("latched", 0)),
    ("home", 0): ("", ("shut", 0)),                        # not refused in words: the shut door hides the heart's bar
    ("in", 0): ("", ("home", 0))}

def refusals(WAITS=WAITS):
    """Walk every state the player can reach; follow what each refusal says until the action goes through."""
    met = lambda w, s: (w[0] in s) == bool(w[1]) or len(w) > 2 and w[2] not in s; do = lambda a: ("down", 1) if a == ("pressed", 1) else a[:2]     # a third entry: only while that is so
    def told(a, s):
        for w in WAITS[a][1:]:
            if not met(w, s): return told(do(w), s) or do(w)
    def act(a, s): return frozenset(s | {a[0]} | ({"pressed"} if a == ("down", 1) else set())) if a[1] else s-{a[0]}-({"pressed"} if a == ("lid", 0) else set())
    seen = {frozenset()}; todo = list(seen); tries = longest = 0; bad = set()
    while todo:
        s = todo.pop()
        for a in WAITS:
            if met(a, s): continue
            first = told(a, s)
            if first is None:
                n = act(a, s)
                if n not in seen: seen.add(n); todo.append(n)
            elif WAITS[a][0] or a not in (("home", 0), ("in", 0)):
                tries += 1; t, steps = s, 0
                while first and steps < 40:
                    if not WAITS[first][0] or met(first, t) or not all(met(w, t) for w in WAITS[first][1:]): bad.add((a, first)); break
                    t = act(first, t); first = told(a, t); steps += 1
                if steps >= 40: bad.add((a, "loop"))
                longest = max(longest, steps)
    print("REFUSALS  %d states the player can reach, %d refused tries: %s; the longest takes %d steps" % (len(seen), tries, "each names something that can be done now, and doing what it says always ends in success" if not bad else "BAD %s" % sorted(bad, key=str)[:4], longest))

def yoke_checks():
    """The crane's yoke: does it go in, hold, clear the door, dock and clamps, and keep the core level?"""
    rig_aside = [b for b in rig("aside") if "jaw" in b[0]]; p = yoke_points(); parts = [("ring", rear()), ("shut door", door(0, SHUT)), ("latch bolts", lambda q: any(abs(-(q[0]-AX)*n+(q[1]-AY)*c) < LR+.004 and .2 < (q[0]-AX)*c+(q[1]-AY)*n < TIP and abs(q[2]-LZ) < LR+.004 for a in LATCH for c, n in [(math.cos(math.radians(a)), math.sin(math.radians(a)))]))]
    hit = lambda dy=0, dz=0: next((n for q in p for n, s in parts if s((q[0], q[1]+dy, q[2]+dz))), None); way = [hit(0, k/100) for k in range(15)]; up = next((k for k in range(1, 60) if hit(k/1000) == "ring"), None)
    print("CRANE YOKE  hooked on: %s; slid in 0.14 m from behind: %s; pulled up it takes hold of the ring after %s mm; dropped straight down it would hit the %s" % (hit() or "clear", next((h for h in way if h), "clear"), up, next((h for k in range(20, 0, -1) for h in [hit(k/100)] if h), "nothing")))
    f = [q for q in p if q[2] < YOKE[5]]; a = [q for q in p if q[2] >= YOKE[5]]
    print("  in front of the ring's back it stays inside radius %.3f (ring %.2f); behind it, Z up to %.2f (chest opening to 12.55, limit 12.60) and Y %.2f..%.2f (chest frame ends at -1.12)" % (max(math.hypot(q[0]-AX, q[1]-AY) for q in f), RF, 11.95+max(q[1] for q in a)-AY, 13-max(q[2] for q in a), 13-min(q[2] for q in a)))
    y = 13-(YOKE[6]+MAGNET[2])/2; print("  its line hangs at X 0, Y %.3f, Z %.2f (was -1.16, 12.17; the front one is at +0.15, 12.53); it carries %.0f%% of the core's weight (was 29%%); %.0f mm from the magnet to the top dock bolt's middle" % (y, 11.95+MAGNET[0], 100*.65/(.15-y), 1000*(MAGNET[0]-MAGNET[1]-.445)))
    print("  to the dock's service faces %.0f mm; to the lid's rear edge %.0f mm; lifted straight up with the core past the clamps, aside: %s" % (1000*(min(math.hypot(max(.45-abs(q[0]-AX), 0), max(q[1]-AY-.28, 0)) for q in a)), 1000*(YOKE[4]-Z1), next(("HITS "+b[0] for k in range(61) for q in p for b in rig_aside if in_box((q[0], q[1]+k*.02, q[2]), b)), "clear")))

def main():
    aside, up, down = rig("aside"), rig("up"), rig("down")
    ok = lambda c: "ok " if c else "NO "
    print("ANGLES bottom shell %.1f deg; three panels %.1f deg each; seams %.1f and +%.1f deg from level" % (2*BOTTOM, PANEL, SEAM_LOW, SEAM_TOP))
    w = math.degrees(PAD_W/2/R); print("DOCK, against upper-body-interfaces.md and the receiving ring in author_core.py")
    for name, ours, wanted in (("body back", 13-Z1, -1.03), ("body front", 13-Z0, .57), ("body dia", 2*R, .84), ("flange back", 13-Z2, -1.14), ("flange dia", 2*RF, .94), ("nose tip", 13-12.35, .65)):
        print("  %s%-12s %+.2f (table %+.2f)" % (ok(abs(ours-wanted) < .0005), name, ours, wanted))
    print("  %sfront pads span %.1f..%.1f deg at radius %.3f (ring cut away 35..55 deg to 0.495)" % (ok(SEAM_TOP-w > 35 and SEAM_TOP+w < 55 and PAD_R < .495), SEAM_TOP-w, SEAM_TOP+w, PAD_R))
    print("  %srearmost point, the lever %+.2f (was -1.16; T1 allows %.2f)" % (ok(BACK <= ROOM), 13-BACK, 13-ROOM))
    print("  %srails to radius 0.447 (ring cut away to 0.477); shell %.3f in a 0.425 ring" % (ok(R < .425), R))
    s = lambda r, a: 2*r*math.sin(math.radians(a))
    one = R-LIP*math.cos(math.radians(PANEL/2)); stack = one+2*(R-LIP+.005)
    parts = [("bottom shell with nose", "large", (Z1-12.35, s(R, BOTTOM), .15+.447)), ("panel x3, nested", "large", (Z1-Z0, s(R, PANEL/2), stack)),
             ("coil x4, two boxes of two", "medium", (.60, .60, 2*COIL[2])), ("rear ring quarter x4, stacked", "medium", (s(RF, 45), RF-BORE*math.cos(math.radians(45)), 4*(Z2-Z1))),
             ("heart cell", "medium", (.78, .36, .36)), ("heart back end", "small", (.36, .36, .28)), ("heart contact end", "small", (.36, .36, .24)),
             ("lead x4", "small", (.34, .08, .08)), ("nose cover", "small", (.40, .15, .03)),
             ("front lifting pad x2", "small", (.20, PAD_W, .05)), ("bolt x18", "small", (.06, .03, .03))]
    print("SHELVES")
    for name, size, d in parts:
        fit = all(a <= b+1e-6 for a, b in zip(sorted(d), sorted(SHELF[size])))
        print("  %s%-30s %-6s %.2f x %.2f x %.2f" % (ok(fit), name, size, *d))
    print("  types: %d large, %d medium, %d small (budget 2, 3, 12)" % tuple(sum(p[1] == k for p in parts) for k in SHELF))
    d, t = 2*DOOR, BACK-SEAT; leans = lambda s: d <= s[0] and any(d*math.cos(k)+t*math.sin(k) <= s[1] and d*math.sin(k)+t*math.cos(k) <= s[2] for k in [math.radians(v/4) for v in range(361)])
    print("  door %.2f x %.2f x %.2f, flat or leaning at any angle: medium %s, large %s (large types already used: %d of 2)" % (d, d, t, *("fits" if leans(SHELF[k]) else "NO" for k in ("medium", "large")), sum(p[1] == "large" for p in parts)))
    pads = [b for b in up if "pad" in b[0] and "saddle" in b[0]]
    print("RIG  pads at z", sorted({round(b[1][2], 2) for b in pads}), "| bottom shell, with both rails, covers z %.2f..%.2f" % (Z0, Z1))
    jaw = lambda s: [b for b in s if "jaw_core" in b[0] and not b[0].endswith(("bar", "grip"))]; head = [b for b in up if b[0].endswith("contact") and "jaw" in b[0]]; low = min(b[1][1]-b[2][1] for b in head)
    print("  clamps raised as today: underside y %.2f, over the middle of the core; lid resting on its catches: top y %.2f" % (low, AY+R+PROUD))
    print("  clamps turned aside: arms at x %.2f..%.2f (shell starts at %.2f), underside y %.2f, over z %s; posts %.2f m off the far panel" % (
        min(b[1][0]-b[2][0] for b in jaw(aside)), max(b[1][0]+b[2][0] for b in jaw(aside)), AX-R, min(b[1][1]-b[2][1] for b in jaw(aside) if "back" not in b[0]),
        ", ".join("%.2f..%.2f" % (min(b[1][2]-b[2][2] for b in jaw(aside) if k in b[0]), max(b[1][2]+b[2][2] for b in jaw(aside) if k in b[0])) for k in ("core_-0.35", "core_0.75")),
        AX-R-max(b[1][0]+b[2][0] for b in up if b[0].endswith("back"))))
    B, F = ("bottom shell", bottom()), ("far panel", far()); C = [("coil", c) for c in coils()]; E = ("rear ring", rear()); N = ("nose cover", sector(-1, LIP, Z0, Z0+.03)); H = ("heart", heart())
    line = lambda a, b, y: [(a+(b-a)*k/60, y) for k in range(61)]; fall = lambda a, b: [(0, a+(b-a)*k/60) for k in range(61)]
    fp, np_, lp = panel_points(180-SEAM_TOP, 180-SEAM_LOW), panel_points(SEAM_LOW, SEAM_TOP), panel_points(SEAM_TOP, 180-SEAM_TOP)
    top = [B, F, E, N, H, ("near panel", near())]+C
    arc = [(z-.55*math.cos(math.radians(t))) for t in range(0, 91, 3) for z in (12.65-.29+.015,)]
    print("  one bar joins both arms and swings with them, over the lid resting on its catches: arms %.2f m above it; the grip stays %.2f m in front of the nose end" % (low-(AY+R+PROUD), Z0-max(arc)))
    print("WAYS IN (sampled points)")
    print("  far panel, straight in from the west:", hits(fp, line(-1.2, 0, 0), [B], aside))
    print("  far panel, across the empty bottom shell from the east:", hits(fp, [(x, .09, .04) for x, _ in line(1.8, 0, 0)]+[(0, .09-.005*k, .04) for k in range(19)]+[(0, 0, .04-.005*k) for k in range(9)], [B], aside), "(9 cm up and 4 cm to the rear, then down and forward; the rear ring goes on after it)")
    print("  near panel from the east:", hits(np_, line(1.2, 0, 0), [B, F, E, N, H]+C, aside))
    print("  lid straight down, clamps aside:", hits(lp, fall(.80, PROUD), top, aside), "| clamps only raised:", hits(lp, fall(.80, PROUD), top, up))
    print("  lid slid in from the east under raised clamps, 0.10 m up, then down:", hits(lp, line(1.4, 0, .10)+fall(.10, PROUD), top, up))
    print("  lid pressed home:", hits(lp, fall(PROUD, 0), top, []))
    drum = [(a, r, z) for a in range(0, 360, 6) for r, z in [(R, Z0+.05+.1*k) for k in range(16)]+[(RF, Z1+.05)]]
    for name, b in (("clamps aside", aside), ("clamps only raised", up)): print("  finished core lifted straight up, %s:" % name, hits(drum, fall(.002, 1.2), [], [x for x in b if "jaw" in x[0]]))
    start = HEART_IN+PUSH; print("  heart: %.2f m push; offered up with %.2f m inside, through %d coil; bore gap %.0f mm; on a bench it reaches %.2f m from its middle (long hold 0.80)" % (PUSH, Z2-(start-HEART[1]), sum(z > start-HEART[1] for z in COILS), 1000*(BORE-HEART[0]), math.hypot(HEART[1]/2, .20)))
    door_checks(aside, F[1], heart)
    spots = stands(aside, OPEN); base = [bottom(), far(), rear(), door(OPEN), *coils()]; shut = [bottom(), far(), rear(), door(0, SHUT), *coils(), heart(), near(), lid()]
    rows = [("far panel bolt, from inside, z %.2f" % z, polar(RI-.03, 207, z), out(27), [bottom(), far()]) for z in (12.70, 13.23, 13.76)]
    rims = (158, 202, 248, 292); print("  rear ring bolts that meet a shell rim already there: %d of %d; the other 4 join the quarters" % (sum(bottom()(polar(.36, a, Z1-.015)) or far()(polar(.36, a, Z1-.015)) for a in rims), len(rims)))
    rows += [("rear ring bolt %d deg" % a, polar(r, a, SEAT+.01), (0, 0, 1), [bottom(), far(), rear()]) for r, g in ((.36, rims), (.33, (45, 135, 225, 315))) for a in g]
    rows += [("lead plug on coil z %.2f" % z, polar(.335, 45, z), out(45), base) for z in COILS]
    rows.append(("nose cover slot", (AX+.18, AY+.17, Z0-.015), (.5, .6, -.6), base))
    rows += [("door hinge, %s" % n, (HX+.05, AY+s*.09, HZ+.03), (.7, 0, .7), base) for n, s in (("upper", 1), ("lower", -1))]
    rows += [("near panel bolt z %.2f" % z, polar(R+.01, -25, z), out(-25), shut[:-1]) for z in (12.70, 13.23, 13.76)]
    rows += [("front pad bolt %s into the %s" % (("east", "west")[w], "lid" if k > 0 else "panel"), polar(PAD_R+.01, 180-SEAM_TOP-k if w else SEAM_TOP+k, z), out(180-SEAM_TOP-k if w else SEAM_TOP+k), shut) for w in (0, 1) for z, k in ((12.85, 4.5), (12.85, -4.5))]
    print("SIGHT AND REACH from %d floor spots 0.2 m apart, past the core, clamps and posts (standing / crouched spots, nearest eye)" % len(spots)); bad = old = 0
    for name, p, n, solids in rows:
        f = look(p, n, solids, down if name.startswith("front pad") else aside, spots); st = sum(k[1] == "standing" for k in f); bad += not st
        g = f if name.startswith("front pad") else look(p, n, solids, up, spots); old += not any(k[1] == "standing" for k in g)
        print("  %s%-36s %4d / %4d   %.2f m" % (ok(st), name, st, len(f)-st, min(f)[0] if f else 9))
    print("  each with the parts that are there at its step; the ring's bolts go in before the door hangs, their heads flush in its floor")
    print("  %d targets: %d not seen standing with the clamps aside, %d with them only raised" % (len(rows), bad, old))
    share = lambda eye, pts, solids, boxes: 100*sum(free(p, eye, solids, boxes) for p in pts)/len(pts)
    print("MOMENTS")
    x, z = 3.95, 15.60; eye = (x, EYE, z); spot = not any(abs(x-c[0]) < h[0]+BODY and abs(z-c[2]) < h[2]+BODY and c[1]-h[1] < 1.8 for _, c, h, a in aside) and min(math.dist((x, z), swing((HX+.082*k, AY, HZ), OPEN)[::2]) for k in range(11)) > BODY+.09 and z > HEART_IN+PUSH+BODY
    print("  push stand (%.2f, %.2f): %s" % (x, z, "free floor" if spot else "BLOCKED"))
    for left in STOPS:
        back = HEART_IN+left; d = math.dist(eye, (AX, AY, back-.02)); k = DISH[1]/(z-back+DISH[1]); seen = 0; glass = [polar(r, a, back-DISH[1]) for r in (.03, .07, .11, .145) for a in range(0, 360, 20)]
        for g in glass: q = (g[0]+(eye[0]-g[0])*k, g[1]+(eye[1]-g[1])*k, back+.002); seen += math.hypot(q[0]-AX, q[1]-AY) < DISH[0] and free(q, eye, base, aside)
        side = [polar(HEART[0]+.01, a, w) for a in (0, 25, 50) for w in [back-HEART[1]+.05*k for k in range(1, 26)] if w < Z1]
        print("  push, %.2f m to go: grab bar %.2f m from the eye, the heart moves off %.0f deg from straight ahead (seen from above); %.0f%% of its end glass in view, %.0f%% of its side inside the core" % (left, d, math.degrees(math.atan2(x-AX, z-back+.02)), 100*seen/len(glass), share(eye, side, base, aside)))
    eye = (3.65, EYE, 15.25); grab = lambda t: swing((AX+GRAB[0], AY, GRAB[1]), t)
    print("  swing: from (3.65, 15.25) the door's grab bar is %.2f m away open, %.2f half way, %.2f shut; in view %d of 3; you stand %.2f m outside its sweep" % (*(math.dist(eye, grab(t)) for t in (OPEN, OPEN/2, 0)), sum(free(grab(t), eye, [heart(), rear(), door(t)], aside) for t in (OPEN, OPEN/2, 0)), math.dist((eye[0], eye[2]), (HX, HZ))-(AX+DOOR-HX)-BODY))
    hand = lambda a: polar(.34, a, LEVER[3]); seen = [(p[0]-w*math.sin(math.radians(a)), p[1]+w*math.cos(math.radians(a)), p[2]) for a in LATCH for r in (.215, .24, .265, .34, .365, .39) for w in (-.012, 0, .012) for p in [polar(r, a, LZ+LR+.001)]]
    print("  lever: grip %.2f m up open, %.2f shut, %.2f to %.2f m from the eye; bolts in view %s with it up, %s with it shut" % (hand(UP)[1], hand(SHUT)[1], *sorted(math.dist(eye, hand(a)) for a in (UP, SHUT)),
        *("%.0f%%" % share(eye, seen, [heart(), rear(), door(0, a)], aside) for a in (UP, SHUT))))
    eye = (4.55, EYE, 12.15); lidup = shut[:-1]+[lid(PROUD)]
    print("  press: from (4.55, 12.15) %.0f%% of the closing seam in view (clamps down); clamp heads in view %d of 2; button (4.15, 12.20) %.2f m from the eye, clamps %.1f and %.1f m" % (
        share(eye, [polar(R+.01, SEAM_TOP, 12.5+.1*k) for k in range(16)], lidup, down), sum(free((b[1][0]+b[2][0]+.01, b[1][1], b[1][2]), eye, lidup, up) for b in head), math.dist(eye, (4.15, 1.04, 12.20)), *sorted(math.dist(eye, b[1]) for b in head)))
    for name, rigged in (("aside", aside), ("over the lid", up)):
        g = next(b for b in rigged if b[0].endswith("core_grip")); print("  clamp bar %s: grip %.2f m up, %.2f m from the eye, %s" % (name, g[1][1], math.dist(eye, g[1]), "in view" if free((g[1][0]+.02, g[1][1], g[1][2]), eye, lidup, [b for b in rigged if b is not g]) else "HIDDEN"))
    hands = 1+3+4+1+4+4+3+1+2; trips = 1+3+4+1+2+1+1+1+1; walk = trips*2*16.8+25.5+19.4; t = 22*5+hands*7+walk/2.8+100+240
    refusals()
    print("TIME (estimate) %d parts, 18 loose and 4 captive bolts, %d shelf trips, %.0f m walked: about %.0f min" % (hands, trips, walk, t/60))

if __name__ == "__main__": main()
