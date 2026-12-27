#!/usr/bin/env python3
"""Where the mast stands in the hall: the hall's own check with the mast in it, the ways past it, the arm cart's way in, and the places people stand.

    python3 design/game/rig-redesign/mast_place.py            tests the proposed east site
    python3 design/game/rig-redesign/mast_place.py picture    draws mast-place.jpg

Hall metres: x east, z toward the gantry. The mast looks at the gantry side: hall x = cx - x, hall z = cz + f. The arm rig and the right arm's store are out;
aisles 7, 8 and 9 are open behind the wall as design/game/workshop-upper-body/plan.py has them.
"""
import heapq, math, os, sys
import mast as M
T = os.path.join(M.ROOT, "game/workshop"); sys.path.insert(0, os.path.join(T, "tools")); import workshop_zones as Z
GONE, TRIPS = ("arm_cassette", "right_arm_store"), ("cassette", "right_arm_store")
EAST = (23.70, -4.78)
BAY = (17.30, 18.18, -2.60, -.33)                                               # the arm cart's place, its push bar toward the gantry
MOUTHS = {7: 14.225, 8: 18.275, 9: 22.325}; HALF_MOUTH, BACK, WALL = 1.425, -8.85, 25.85
def solids():
    """What of the mast stands between ankle and head, in its own frame (x0, x1, f0, f1)."""
    return dict(M.PLAN)
def world(q, at): return (at[0]-q[1], at[0]-q[0], at[1]+q[2], at[1]+q[3])
def layout():
    lay, hip = Z.load()
    for k in TRIPS: lay["crane"]["tasks"].pop(k, None)
    return lay, hip
def units(lay, hip, at, bay=BAY, real=Z.units):
    U = {k: u for k, u in real(lay, hip).items() if k not in GONE}
    for k, q in solids().items():
        name = "mast_glove_"+k[-1] if k.startswith("glove") else "mast"; u = U.setdefault(name, Z.Unit(name, "staging")); u.add(world(q, at), 8.86 if name == "mast" else 1.3)
    c = U["arm_cart"] = Z.Unit("arm_cart", "staging")
    center = (bay[0]+bay[1])/2
    c.add((center-CART[0], center+CART[0], bay[2]-.40, bay[3]+.04), 1.65)
    return U
def hall_check(at, bay=BAY):
    """workshop_zones.py's own rules, with the mast's units added; and plain overlaps, which it doesn't look for."""
    lay, hip = layout(); old = Z.units; Z.units = lambda a, b: units(a, b, at, bay, old)
    try: found = Z.violations(lay, hip)
    finally: Z.units = old
    new = {k: v for k, v in found.items() if k not in Z.KNOWN}; U = units(lay, hip, at, bay); mine = [k for k in U if k.startswith(("mast", "arm_cart"))]
    for k in mine:
        for n, u in U.items():
            if n != k and not (n in mine and n < k):
                for a in U[k].rects:
                    for b in u.rects:
                        if Z.overlap(a, b): new[f"stands in: {k} | {n}"] = "x %.2f..%.2f z %.2f..%.2f" % (max(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), min(a[3], b[3]))
    return new, U
def obstacles(U, skip=()): return [q for k, u in U.items() if k not in skip for q in u.rects if q[1] > 11.5 and q[2] < 6]
def way(U, x, goal_z=.7):
    """The widest way from an aisle's mouth to the front aisle: how wide a strip fits all along (metres)."""
    s = .05; obs = obstacles(U); X0, Z0 = 12.2, BACK; nx, nz = int((WALL-X0)/s)+1, int((goal_z-Z0)/s)+1; clear = {}
    def room(i, j):
        if (i, j) not in clear:
            px, pz = X0+i*s, Z0+j*s; d = min([WALL-px, px-X0+(9 if pz > -.4 else 0)]+[math.hypot(max(q[0]-px, px-q[1], 0), max(q[2]-pz, pz-q[3], 0)) for q in obs])
            # The nearest jamb limits room even at the centre of the mouth.
            d = min(d, math.hypot(max(HALF_MOUTH-min(abs(px-m) for m in MOUTHS.values()), 0), pz-BACK))
            clear[i, j] = d
        return clear[i, j]
    i0 = int(round((x-X0)/s)); best = {(i0, 0): room(i0, 0)}; heap = [(-best[i0, 0], i0, 0)]
    while heap:
        w, i, j = heapq.heappop(heap); w = -w
        if j == nz-1: return 2*w-s
        for a, b in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if 0 <= a < nx and 0 <= b < nz:
                v = min(w, room(a, b))
                if v > best.get((a, b), 0): best[a, b] = v; heapq.heappush(heap, (-v, a, b))
    return 0
CART = (.66, 1.16)                                                              # includes both elbows, longer than bar
def hits(x, z, yaw, obs, grow=.112):
    """The cart about its middle, its bar at +length; and somebody 0.45 behind the bar. yaw 0: bar toward the gantry."""
    c, s = math.cos(yaw), math.sin(yaw); hw, hl = CART[0]+grow, CART[1]+grow; px, pz = x+s*(CART[1]+.45), z+c*(CART[1]+.45)
    # The ball extends 0.388 beyond the bed. Expand the swept box only at its nose.
    # Half a 7.5 degree turn moves the furthest corner by at most 0.111 m.
    x, z, hl = x-.195*s, z-.195*c, hl+.195
    if px > WALL-.26-grow or pz < BACK+.26+grow or z-abs(c)*hl-abs(s)*hw < BACK or x+abs(s)*hl+abs(c)*hw > WALL: return True
    for q in obs:
        if math.hypot(max(q[0]-px, px-q[1], 0), max(q[2]-pz, pz-q[3], 0)) < .26+grow: return True
        dx, dz = (q[0]+q[1])/2-x, (q[2]+q[3])/2-z; a, b = (q[1]-q[0])/2, (q[3]-q[2])/2
        if abs(dx) < a+abs(c)*hw+abs(s)*hl and abs(dz) < b+abs(s)*hw+abs(c)*hl and abs(dx*c-dz*s) < hw+abs(c)*a+abs(s)*b and abs(dx*s+dz*c) < hl+abs(s)*a+abs(c)*b: return True
    return False
def cart_way(U, at, bay=BAY):
    """Pushed like the parts trolley (along its own length, or turned on the spot) from its bay to the mast: metres rolled and degrees turned, or None."""
    obs = obstacles(U, ("arm_cart",))
    x, z = (bay[0]+bay[1])/2, (bay[2]+bay[3])/2
    k = distance = spun = 0
    # Replay the route found on the 0.10 m, 7.5 degree grid. The bar
    # starts toward the gantry, so pushing moves away from it.
    if hits(x, z, 0, obs):
        return None
    for turn, run in ((-8, 1), (-2, 1), (-1, 58), (11, 0)):
        spin = 1 if turn>0 else -1
        for _ in range(abs(turn)):
            k += spin
            spun += 7.5
            if hits(x, z, math.radians(k*7.5), obs):
                return None
        for _ in range(run):
            x -= .10*math.sin(math.radians(k*7.5))
            z -= .10*math.cos(math.radians(k*7.5))
            distance += .10
            if hits(x, z, math.radians(k*7.5), obs):
                return None
    if abs(x-at[0]) > .06 or not 2.45 <= z-at[1] <= 2.56 or k:
        return None
    # Only the receiving fork may overlap the bed in plan. It stands
    # above the bed at both heights. Check the two full detent runs.
    fork = world(M.PLAN["carriage and fork, when low"], at)
    entry = [q for q in obs if q != fork]
    for stop in (.05, -.45):
        target = at[1]+stop+CART[1]
        if any(hits(x+(at[0]-x)*i/50, z+(target-z)*i/50, 0, entry, .03) for i in range(51)):
            return None
    return distance+math.hypot(z-at[1]-.05-CART[1], x-at[0]), spun
def stands(U, at):
    """The nearest thing in the hall to anybody standing where a step wants him, wall included; the crane's deck left out."""
    out = []; obs = [q for k, u in U.items() if not k.startswith("mast") for q in u.rects]
    for arm in (1, -1):
        for name, _, (x, f), floor, *_ in M.steps(arm):
            if floor < 1: px, pz = at[0]-x, at[1]+f; out.append((min([WALL-px]+[math.hypot(max(q[0]-px, px-q[1], 0), max(q[2]-pz, pz-q[3], 0)) for q in obs])-M.BODY, name+(" (right arm)" if arm < 0 else "")))
    return sorted(out)
def crane_way(U, at):
    """Check both arm loads through the old upend point, upright throughout."""
    # Zone footprints omit solids above the walking band. Include those too.
    walls = [(k, (*q, 0, u.top)) for k,u in U.items() if not k.startswith("mast") for q in u.rects]
    w = Z.load()[0]["workshop"]
    for solid in w["solids"]:
        if not solid.get("solid",True) or solid["id"].startswith(("arm_cassette", "arm_park_pedestal_", "right_arm_store")):
            continue
        lo, hi = Z.world_box(solid,w["groups"])
        if hi[1] > 0 and hi[0] > 9:
            walls.append((solid["id"], (lo[0],hi[0],lo[2],hi[2],lo[1],hi[1])))
    def clearance(b):
        return min([(WALL-b[1],"east wall"),(b[2]-BACK,"back wall"),(b[4],"floor"),
                    (21.80-b[5],"crane limit")]+[(M.separation(b,q),k) for k,q in walls])
    checks = []
    for side in (1,-1):
        route = list(M.departure(side))
        _, parts, _, high = route[-1]
        west = (at[0]-14.10, M.LEAVE, M.FLIGHT)
        station = (west[0], 9.90-at[1], M.FLIGHT)
        route.extend([("west",parts,high,west),("station",parts,west,station)])
        for phase, pieces, start, end in route:
            for name,b in pieces.items():
                t = M.sweep(b,start,end)
                bounds = (*world(t,at), t[4], t[5])
                checks.append((*clearance(bounds), phase, name, side))
    # The crane deck and load remain upright to this point. Receiver
    # orientation and changing the deck side still need a gantry check.
    for phases in (("lower","extend","engage","drop","advance","rise"), ("west","station")):
        d, obstacle, phase, member, side = min(q for q in checks if q[2] in phases)
        print(f"   crane {phase}: {member} to {obstacle} {d:.3f} m")
    return min(checks)[0] >= .02-1.e-8

def report(name, at, bay=BAY):
    new, U = hall_check(at, bay); print(f"{name}: ball over ({at[0]:.2f}, {at[1]:.2f})"); near = {}
    for k, v in new.items(): print("   AGAINST THE HALL'S RULES ", k, v)
    for n, u in U.items():
        if not n.startswith(("mast", "arm_cart")): near[n] = min(Z.gap(a, b) for k in U if k.startswith("mast") for a in U[k].rects for b in u.rects)
    print("   nearest: "+", ".join("%s %.2f" % (n, d) for n, d in sorted(near.items(), key=lambda p: p[1])[:5])); q = [r for r in U["mast"].rects]
    print("   behind it %.2f to the back wall; %.2f to the east wall" % (min(r[2] for r in q)-BACK, WALL-max(r[1] for r in q)))
    w = {n: way(U, x) for n, x in MOUTHS.items()}; print("   ways out of the aisles behind: "+", ".join("%d %.2f wide" % p for p in w.items())); c = cart_way(U, at, bay)
    print("   arm cart from its bay to the head: "+("%.1f m, %d degrees turned" % c if c else "NO WAY")); s = stands(U, at); print("   tightest stands: "+"; ".join("%s %.2f" % (n, d) for d, n in s[:3]))
    # Test actual tread and rail limits as well as the zone rectangles.
    step = world(M.envelope(M.step()), at)
    column_gap = min(Z.gap(step, q) for q in U["crane_columns"].rects)
    crane_ok = crane_way(U, at)
    ok = not new and min(w.values()) >= Z.WALKWAY and c and s[0][0] >= .05 and column_gap >= .02-1.e-8 and crane_ok; print("   "+("stands" if ok else "DOES NOT STAND")); return ok
def picture():
    from PIL import Image, ImageDraw, ImageFont
    _, U = hall_check(EAST); S = 50; X, Y = lambda x: (x-11.9)*S, lambda z: (z+10.6)*S+60; im = Image.new("RGB", (730, 900), (250, 249, 245)); d = ImageDraw.Draw(im); K = M.K; F = lambda n, b=0: ImageFont.truetype(K.FONT, n, index=b); INK = (30, 30, 30)
    box = lambda q, f, o=None, w=1: d.rectangle([X(q[0]), Y(q[2]), X(q[1]), Y(q[3])], fill=f, outline=o, width=w); box((12.2, WALL, BACK, 5.2), (238, 238, 234)); say = lambda x, z, t, n=15, b=0: d.multiline_text((X(x), Y(z)), t, fill=INK, font=F(n, b), anchor="mm", align="center")
    for n, x in MOUTHS.items(): box((x-HALF_MOUTH, x+HALF_MOUTH, -10.6, BACK), (222, 230, 238)); say(x, -9.75, "aisle %d" % n)
    for a, b in ((12.2, MOUTHS[7]-HALF_MOUTH), (MOUTHS[7]+HALF_MOUTH, MOUTHS[8]-HALF_MOUTH), (MOUTHS[8]+HALF_MOUTH, MOUTHS[9]-HALF_MOUTH), (MOUTHS[9]+HALF_MOUTH, WALL)): d.line([X(a), Y(BACK), X(b), Y(BACK)], fill=(90, 100, 110), width=6)
    d.line([X(WALL), Y(BACK), X(WALL), Y(5.2)], fill=(90, 100, 110), width=6)
    for k, u in U.items():
        for q in u.rects:
            if q[1] > 12.2 and q[2] < 5.2 and not k.startswith(("mast", "arm_cart")): box((max(q[0], 12.2), q[1], q[2], min(q[3], 5.2)), (176, 184, 190))
    for x0, x1, f0, f1 in M.PLATE: box(world((x0, x1, f0, f1), EAST), (208, 214, 220))
    box(world((-.93, 1.08, -.2, 4.7), EAST), (222, 214, 204), (120, 110, 100))
    for k, q in solids().items(): box(world(q, EAST), (246, 173, 34), (60, 60, 60))
    x, z = EAST; d.ellipse([X(x)-17, Y(z)-17, X(x)+17, Y(z)+17], fill=(90, 100, 112)); box(U["arm_cart"].rects[0], (252, 214, 130), (60, 60, 60)); say(sum(BAY[:2])/2, sum(BAY[2:])/2, "arm\ncart"); say(x, z+3.0, "arm, bent"); say(20, -6.1, "right foot\nstore"); say(20, -1.9, "pallet\nrest"); say(20.6, 1.75, "benches"); say(20.6, 4.4, "benches"); say(14.4, -4, "free once today's\narm rig goes")
    d.text((14, 12), "Where the mast stands", fill=INK, font=F(24, 1)); d.text((14, 42), "Seen from above; the gantry is below. Yellow is the mast, aisles 7 to 9 are planned", fill=(70, 70, 70), font=F(15)); im.save(os.path.join(M.HERE, "mast-place.jpg"), quality=90)
if __name__ == "__main__":
    if "picture" in sys.argv: picture()
    else:
        ok = report("East, proposed", EAST)
        sys.exit(0 if ok else 1)
