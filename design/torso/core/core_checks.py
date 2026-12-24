#!/usr/bin/env python3
"""Power core direction: does it fit the dock, the shelves and the rig, and can every bolt be
seen and reached from the floor? Plain geometry, no game. Run: python3 design/torso/core/core_checks.py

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
BORE = .19; HEART = (.18, 1.30); HEART_IN = 14.10          # radius, length; back end when home
PUSH = .80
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
rear = lambda: sector(BORE, RF, Z1, Z2)
coils = lambda: [sector(COIL[0], COIL[1], z-COIL[2]/2, z+COIL[2]/2) for z in COILS]
heart = lambda back=HEART_IN: sector(-1, HEART[0], back-HEART[1], back)

def polar(r, deg, z): t = math.radians(deg); return (AX+r*math.cos(t), AY+r*math.sin(t), z)
def out(deg): t = math.radians(deg); return (math.cos(t), math.sin(t), 0)

def stands(boxes):
    """Floor spots with room for the player's body beside the rig and the core."""
    good = []
    for i in range(-12, 13):
        for j in range(-14, 17):
            x, z = AX+i*.2, 13+j*.2
            if any(abs(x-c[0]) < h[0]+BODY and abs(z-c[2]) < h[2]+BODY and c[1]-h[1] < 1.8 for _, c, h, a in boxes): continue
            if abs(x-AX) < RF+BODY and 12.35-BODY < z < 14.16+BODY: continue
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

def main():
    aside, up, down = rig("aside"), rig("up"), rig("down")
    ok = lambda c: "ok " if c else "NO "
    print("ANGLES bottom shell %.1f deg; three panels %.1f deg each; seams %.1f and +%.1f deg from level" % (2*BOTTOM, PANEL, SEAM_LOW, SEAM_TOP))
    w = math.degrees(PAD_W/2/R); print("DOCK, against upper-body-interfaces.md and the receiving ring in author_core.py")
    for name, ours, wanted in (("body back", 13-Z1, -1.03), ("body front", 13-Z0, .57), ("body dia", 2*R, .84), ("flange back", 13-Z2, -1.14), ("flange dia", 2*RF, .94), ("nose tip", 13-12.35, .65), ("rear pad", 13-Z2-.02, -1.16)):
        print("  %s%-12s %+.2f (table %+.2f)" % (ok(abs(ours-wanted) < .0005), name, ours, wanted))
    print("  %sfront pads span %.1f..%.1f deg at radius %.3f (ring cut away 35..55 deg to 0.495)" % (ok(SEAM_TOP-w > 35 and SEAM_TOP+w < 55 and PAD_R < .495), SEAM_TOP-w, SEAM_TOP+w, PAD_R))
    print("  %srails to radius 0.447 (ring cut away to 0.477); shell %.3f in a 0.425 ring" % (ok(R < .425), R))
    s = lambda r, a: 2*r*math.sin(math.radians(a))
    one = R-LIP*math.cos(math.radians(PANEL/2)); stack = one+2*(R-LIP+.005)
    parts = [("bottom shell with nose", "large", (Z1-12.35, s(R, BOTTOM), .15+.447)), ("panel x3, nested", "large", (Z1-Z0, s(R, PANEL/2), stack)),
             ("coil x4, two boxes of two", "medium", (.60, .60, 2*COIL[2])), ("rear ring quarter x4, stacked", "medium", (s(RF, 45), RF-BORE*math.cos(math.radians(45)), 4*(Z2-Z1))),
             ("heart cell", "medium", (.78, .36, .36)), ("heart lock end, pins folded", "small", (.36, .36, .28)), ("heart contact end", "small", (.36, .36, .24)),
             ("lead x4", "small", (.34, .08, .08)), ("nose cover", "small", (2*math.sqrt(LIP**2-.15**2), .15, .03)),
             ("front lifting pad x2", "small", (.20, PAD_W, .05)), ("rear lifting pad", "small", (.22, .16, .02)), ("bolt x20", "small", (.06, .03, .03))]
    print("SHELVES")
    for name, size, d in parts:
        fit = all(a <= b+1e-6 for a, b in zip(sorted(d), sorted(SHELF[size])))
        print("  %s%-30s %-6s %.2f x %.2f x %.2f" % (ok(fit), name, size, *d))
    print("  types: %d large, %d medium, %d small (budget 2, 3, 12)" % tuple(sum(p[1] == k for p in parts) for k in SHELF))
    pads = [b for b in up if "pad" in b[0] and "saddle" in b[0]]
    print("RIG  pads at z", sorted({round(b[1][2], 2) for b in pads}), "| bottom shell, with both rails, covers z %.2f..%.2f" % (Z0, Z1))
    jaw = lambda s: [b for b in s if "jaw_core" in b[0]]; head = [b for b in up if b[0].endswith("contact") and "jaw" in b[0]]; low = min(b[1][1]-b[2][1] for b in head)
    print("  clamps raised as today: underside y %.2f, over the middle of the core; lid resting on its catches: top y %.2f" % (low, AY+R+PROUD))
    print("  clamps turned aside: arms at x %.2f..%.2f (shell starts at %.2f), underside y %.2f, over z %s; posts %.2f m off the far panel" % (
        min(b[1][0]-b[2][0] for b in jaw(aside)), max(b[1][0]+b[2][0] for b in jaw(aside)), AX-R, min(b[1][1]-b[2][1] for b in jaw(aside) if "back" not in b[0]),
        ", ".join("%.2f..%.2f" % (min(b[1][2]-b[2][2] for b in jaw(aside) if k in b[0]), max(b[1][2]+b[2][2] for b in jaw(aside) if k in b[0])) for k in ("core_-0.35", "core_0.75")),
        AX-R-max(b[1][0]+b[2][0] for b in up if b[0].endswith("back"))))
    B, F = ("bottom shell", bottom()), ("far panel", far()); C = [("coil", c) for c in coils()]; E = ("rear ring", rear()); N = ("nose cover", sector(-1, LIP, Z0, Z0+.03)); H = ("heart", heart())
    line = lambda a, b, y: [(a+(b-a)*k/60, y) for k in range(61)]; fall = lambda a, b: [(0, a+(b-a)*k/60) for k in range(61)]
    fp, np_, lp = panel_points(180-SEAM_TOP, 180-SEAM_LOW), panel_points(SEAM_LOW, SEAM_TOP), panel_points(SEAM_TOP, 180-SEAM_TOP)
    top = [B, F, E, N, H, ("near panel", near())]+C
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
    spots = stands(aside); base = [bottom(), far(), rear(), *coils()]; shut = base+[near(), lid(), heart()]
    rows = [("far panel bolt, from inside, z %.2f" % z, polar(RI-.03, 207, z), out(27), [bottom(), far()]) for z in (12.70, 13.23, 13.76)]
    rims = (158, 202, 248, 292); print("  rear ring bolts that meet a shell rim already there: %d of %d; the other 4 join the quarters" % (sum(bottom()(polar(.36, a, Z1-.015)) or far()(polar(.36, a, Z1-.015)) for a in rims), len(rims)))
    rows += [("rear ring bolt %d deg" % a, polar(r, a, Z2+.01), (0, 0, 1), [bottom(), far(), rear()]) for r, g in ((.36, rims), (.33, (45, 135, 225, 315))) for a in g]
    rows += [("lead plug on coil z %.2f" % z, polar(.335, 45, z), out(45), base) for z in COILS]
    rows.append(("nose cover slot", (AX+.2, AY+.17, Z0-.015), (.5, .6, -.6), base))
    rows += [("rear pad bolt x %+.2f" % x, (AX+x, AY+.335, Z2+.03), (0, 0, 1), base+[heart()]) for x in (-.05, .05)]
    rows += [("near panel bolt z %.2f" % z, polar(R+.01, -25, z), out(-25), base+[near(), heart()]) for z in (12.70, 13.23, 13.76)]
    rows += [("front pad bolt %s into the %s" % (("east", "west")[w], "lid" if k > 0 else "panel"), polar(PAD_R+.01, 180-SEAM_TOP-k if w else SEAM_TOP+k, z), out(180-SEAM_TOP-k if w else SEAM_TOP+k), shut) for w in (0, 1) for z, k in ((12.79, 4.5), (12.91, -4.5))]
    print("SIGHT AND REACH from %d floor spots 0.2 m apart, past the core, clamps and posts (standing / crouched spots, nearest eye)" % len(spots)); bad = old = 0
    for name, p, n, solids in rows:
        f = look(p, n, solids, down if name.startswith("front pad") else aside, spots); st = sum(k[1] == "standing" for k in f); bad += not st
        g = f if name.startswith("front pad") else look(p, n, solids, up, spots); old += not any(k[1] == "standing" for k in g)
        print("  %s%-36s %4d / %4d   %.2f m" % (ok(st), name, st, len(f)-st, min(f)[0] if f else 9))
    print("  %d targets: %d not seen standing with the clamps aside, %d with them only raised" % (len(rows), bad, old))
    share = lambda eye, pts, solids, boxes: 100*sum(free(p, eye, solids, boxes) for p in pts)/len(pts)
    print("MOMENTS")
    for back in (HEART_IN+PUSH, HEART_IN+PUSH/2, HEART_IN):
        eye = (4.60, EYE, back-.30); pts = [polar(HEART[0]+.01, a, z) for a in (0, 25, 50) for z in [back-HEART[1]+.05*k for k in range(1, 26)] if z < Z1]
        print("  push, %.2f m to go: from (4.60, %.2f) %.0f%% of the heart's near side inside the core in view; hand %.2f m away" % (back-HEART_IN, eye[2], share(eye, pts, base, aside), math.dist(eye, polar(.40, 0, back))))
    d = [math.dist((3.35, EYE, 14.95), polar(.40, a, 14.18)) for a in range(0, 360, 60)]; print("  turn: from (3.35, 14.95) the lock ring's pins are %.2f..%.2f m away, straight ahead" % (min(d), max(d)))
    eye = (4.55, EYE, 12.15); lidup = base+[near(), lid(PROUD)]
    print("  press: from (4.55, 12.15) %.0f%% of the closing seam in view (clamps down); clamp heads in view %d of 2; button (4.15, 12.20) %.2f m from the eye, clamps %.1f and %.1f m" % (
        share(eye, [polar(R+.01, SEAM_TOP, 12.5+.1*k) for k in range(16)], lidup, down), sum(free((b[1][0]+b[2][0]+.01, b[1][1], b[1][2]), eye, lidup, up) for b in head), math.dist(eye, (4.15, 1.04, 12.20)), *sorted(math.dist(eye, b[1]) for b in head)))
    hands = 1+3+4+4+4+3+1+3; trips = 1+3+4+2+1+1+1+1; walk = trips*2*16.8+25.5+19.4; t = 24*5+hands*7+walk/2.8+90+240
    print("TIME (estimate) %d parts, 20 loose and 4 captive bolts, %d shelf trips, %.0f m walked: about %.0f min" % (hands, trips, walk, t/60))

if __name__ == "__main__": main()
