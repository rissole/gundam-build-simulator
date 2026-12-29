#!/usr/bin/env python3
"""Writes spec_lift.json: places, rooms, free ways and moves of the lifting head, from the design's own solids.
Run it again when lifting_head.py or hand_cart*.py changes: python3 -B models/rigs/hand-bench/spec_lift.py
`prove` behind it takes the added envelopes and the design solids through the design's whole run with both hands, about 10 minutes.
NODES also holds plain blocks for every node, so that the check can be tried without a finished model."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]/"design/game/rig-redesign"), str(HERE)]
import hand_cart_frame as F, lifting_head as L
P, X, Y, Z = F.THUMB_REAR, (1, 0, 0), (0, 1, 0), (0, 0, 1)
AT = P, L.HANG[1], L.HANG[2]+P-L.HANG[0], L.HANG[3]      # the head over the rear stop, as high as with the thumb seated
b, top, tip, under = AT; low, high = L.PLATE; RX, RF, LX = L.RX, L.RF, L.LX
MOUNT = json.loads((HERE/"spec.json").read_text())["hand_bench"]["empties"]["Mount_Lifting_Head"][1]
AIR_LEG, AIR_SLEEVE = .0386, L.ROD+.0003        # bores: a leg of 24 sides turns in its bush, so this one is wider than the design's
PEG, ACROSS = .0025, .046                       # the slide's pegs, and how far they stand from the axis they turn
TIP, SQUEEZE = 15, 10.7                         # degrees: rocker, squeeze lever
BRACKET = 4.896                                 # s of the finished rear corner bracket's sloping edge, as high as the feeler's nose
def box(x0, x1, s0, s1, z0, z1): return ("box", (min(x0, x1), min(s0, s1), z0), (max(x0, x1), max(s0, s1), z1))
def rod(a, way, long, r, bore=0, n=24): return ("rod", a, way, long, r, bore, n)
def lathe(a, way, prof, n=24): return ("lathe", a, way, prof, n)
def prism(pts, axis, lo, hi): return ("prism", pts, axis, lo, hi)      # outline (x, s) for z, (s, z) for x
def bounds(q):
    if q[0] == "box": return q[1], q[2]
    if q[0] == "prism":
        (u0, v0), (u1, v1) = (tuple(f(p[i] for p in q[1]) for i in (0, 1)) for f in (min, max)); lo, hi = q[3:]
        return ((u0, v0, lo), (u1, v1, hi)) if q[2] == "z" else ((lo, u0, v0), (hi, u1, v1))
    if q[0] == "coil": return q[2]
    a, way = q[1], q[2]; prof = [(0, q[4]), (q[3], q[4])] if q[0] == "rod" else q[3]; w = [abs(v) for v in way]
    pts = [[a[i]+way[i]*t+k*r*(1-w[i]) for i in range(3)] for t, r in prof for k in (-1, 1)]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]
def room(ps):
    q = [bounds(p) for p in ps]; return [[round(f(v[k][i] for v in q), 4)+0. for i in range(3)] for k, f in ((0, min), (1, max))]
def solid(q): return box(q.lo[0], q.hi[0], q.lo[1], q.hi[1], q.lo[2], q.hi[2])
def of(qs, key): return [q for q in qs if q.key == key]
NODES, MOVE, FIXED, CORDS = {}, L.moving(AT), L.fixed(AT), L.cords(AT)
def node(name, parent, at, groups, spare=(), move=None, most=1000, on=None, more=()):
    """groups: lists of blocks, each list fills one room. more: blocks that stand in the spare boxes."""
    NODES[name] = dict(parent=parent, at=[round(v, 4) for v in at], groups=groups, spare=[room([q]) for q in spare], move=move, most=most, on=on, more=list(more))
def bored(x0, x1, s0, s1, z0, z1, holes):
    """A block with upright round holes (x, s, half the square left for the ring, bore), one after another along x."""
    out, x = [], x0
    for hx, hs, w, r in sorted(holes):
        out += [box(x, hx-w, s0, s1, z0, z1), box(hx-w, hx+w, s0, hs-w, z0, z1), box(hx-w, hx+w, hs+w, s1, z0, z1), rod((hx, hs, z0), Z, z1-z0, w+.0008, r)]; x = hx+w
    return out+[box(x, x1, s0, s1, z0, z1)]
def turned(x, s, angle, pts, z0, z1):
    c, n = math.cos(math.radians(angle)), math.sin(math.radians(angle)); return prism([(x+a*c-v*n, s+a*n+v*c) for a, v in pts], "z", z0, z1)
def fork(x, s, inner, z0, z1, angle):
    """A lever 66 long and 18 wide whose end is slit for a peg."""
    slot = PEG+.0003; return [turned(x, s, angle, [(inner, u), (.066, u), (.066, w), (inner, w)], z0, z1) for u, w in ((-.009, -slot), (slot, .009))]

# ---- what stays on the bridge
def base():
    holes = lambda s: [(k*RX, s, .022, AIR_SLEEVE) for k in (-1, 1)]
    g = [bored(-.295, .295, b-.150, b-.045, *L.BOX, holes(b-RF)+[(.150, b-RF, .0145, .0120)]), bored(-.295, .295, b+.045, b+.150, *L.BOX, holes(b+RF))]
    mx, ms = L.MOTOR(b); x0, x1, s0, s1, z0, z1 = .080, .136, b-.145, b-.065, L.BOX[1], 2.775
    valve = [box(x0, x1-.0085, s0, s1, z0, z1), box(x1-.0085, x1, s0, b-RF-.0082, z0, z1), box(x1-.0085, x1, b-RF+.0082, s1, z0, z1), box(x1-.0085, x1, b-RF-.0082, b-RF+.0082, z0, 2.7345), box(x1-.0085, x1, b-RF-.0082, b-RF+.0082, 2.7455, z1)]
    assert room(valve) == room([solid(of(FIXED, "trip valves")[0])])
    g += [[solid(q)] for q in of(FIXED, "gearbox")[2:]]+[[solid(of(FIXED, "gear case")[0])], [rod((mx, ms, L.BOX[1]), Z, .175, .042)], valve]
    g += [[rod((RX, b+v, L.BOX[1]), Z, L.SLEEVE-L.BOX[1], .022, AIR_SLEEVE)] for v in (-RF, RF)]+[[solid(q)] for q in of(FIXED, "arm")]
    g += [[rod((k*LX, tip, L.BOX[0]), Z, L.SLEEVE-L.BOX[0], L.SLIDES, AIR_LEG)] for k in (-1, 1)]+[[solid(of(FIXED, "arm tie")[0])]]
    # The valve block's plate round the trip rod, with its square hole, and the three rollers.
    g += [[box(.1355, .1417, b-RF-.018, b-RF+.018, 2.768, 2.772), box(.1583, .168, b-RF-.018, b-RF+.018, 2.768, 2.772)]+[box(.1417, .1583, b-RF+k*.0083, b-RF+k*.018, 2.768, 2.772) for k in (-1, 1)]]
    spare = [box(-.295, .295, b-.15, b+.15, 2.69, 2.704), box(-.295, .295, b-.15, b+.15, 2.488, 2.5), box(-.295, .295, b-.162, b-.15, 2.5, 2.625), box(-.235, .235, b+.15, b+.162, 2.5, 2.69),
             box(mx-.062, mx+.062, ms-.045, ms+.045, 2.69, 2.712), box(-.245, .080, b-.165, b-.120, 2.69, 2.722), box(.136, .168, b-.123, b-.087, 2.692, 2.7745)]
    for k in (-1, 1):
        spare += [box(k*.295, k*.310, b-.15, b+.30, 2.5, 2.69), box(k*.175, k*.235, b+.15, b+.30, 2.512, 2.588), box(k*LX-.058, k*LX+.058, tip-.058, tip+.058, 2.78, 2.788),
                  box(k*LX-.058, k*LX+.058, tip-.058, tip+.058, 2.492, 2.5), box(k*(LX-.006), k*(LX+.006), tip-.115, tip-.050, 2.59, 2.70)]
    node("Head_Base", None, MOUNT, g, spare, None, 15000, "Bridge")
    node("Trip_Rollers", "Head_Base", (.1365, b-RF, 2.740), [[rod((.1365, b-RF+d-.002, 2.740), Y, .004, .005, 0, 16) for d in (-.005, 0, .005)]+[rod((.1365, b-RF-.0075, 2.740), Y, .015, .002, 0, 8)]], (), dict(x=-.003, turning=True), 250)
def air():
    v, x = b+L.CORD, L.CORD_X; valve, *lugs = of(CORDS, "valve box"); (x0, s0, z0), (x1, s1, z1) = solid(valve)[1:]
    # Two pockets in its underside, 10 deep, where the rocker's rising end goes in to the plunger.
    valve = [box(x0, x1, s0, s1, z0+.010, z1), box(x0, x-.0095, s0, s1, z0, z0+.010), box(x+.0095, x1, s0, s1, z0, z0+.010), box(x-.0095, x+.0095, v-.028, v+.028, z0, z0+.010)]
    g = [[solid(q)] for q in of(CORDS, "air block")]+[[solid(of(CORDS, "cord bar")[0])], valve]+[[solid(q)] for q in lugs]+[[rod((.926, v, 2.487), X, .043, .006, 0, 16)]]+[[solid(q)] for q in of(CORDS, "hoses")]
    spare = [box(.89,.913,b+.381,b+.40,2.560,2.582),box(.885, .925, b+.178, b+.218, 2.546, 2.590), box(.690, .730, b+.152, b+.192, 2.546, 2.590), box(.664, .704, b+.046, b+.086, 2.546, 2.590),
             box(.9075, .925, b+.20, b+.28, 2.541, 2.595), box(.970, .9875, b+.40, b+.79, 2.541, 2.595), box(.30, .67, b+.045, b+.0635, 2.541, 2.595),
             box(.925, .970, b+.28, b+.91, 2.630, 2.637), box(.9075, .913, b+.285, b+.395, 2.507, 2.628), box(.982, .9875, b+.285, b+.395, 2.507, 2.628), box(.982, .9865, b+.795, b+.905, 2.507, 2.608), *[box(q, q+.0045, v-.010, v+.010, 2.477, 2.497) for q in (.9205, .970)]]
    node("Air", "Head_Base", (x, b+L.AIR, 2.575), g, spare, None, 8000)
    arm = of(CORDS, "feeler")[0]; f = b+L.AIR+.030; nose = BRACKET-f-.0005       # shorter than the design's: a bracket stands in front of the leg
    node("Feeler", "Air", (.832, f, 2.575), [[box(arm.lo[0], arm.hi[0]-.0005, arm.lo[1], arm.hi[1], arm.lo[2], arm.hi[2])], [rod((.832, f, 2.575), Y, nose, .005, 0, 16)]], [box(.824, .840, f+nose-.012, f+nose, 2.567, 2.583)], dict(s=.008), 500)
    r, = of(CORDS, "rocker"); half = [box(.940, .955, r.lo[1], v-.0066, 2.480, 2.494), box(.940, .955, v+.0066, r.hi[1], 2.480, 2.494), rod((.940, v, 2.487), X, .015, .0076, .0063, 16)]
    node("Rocker", "Air", (x, v, 2.487), [half], [box(.938, .957, v-.012, v+.012, 2.4765, 2.4975)], dict(turn=["x", -TIP], both=True), 500)
    pull = round(.05*math.tan(math.radians(TIP)), 4)
    for n, (f, z), up in (("Up", L.UP_CORD, 1), ("Down", L.DOWN_CORD, 0)):
        f += b; node("Cord_"+n, "Air", (x, f, 2.480), [[rod((x, f, z+.15), Z, 2.4775-z-.15, .002, 0, 8)]], [box(x-.006, x+.006, f-.006, f+.006, 2.4665, 2.4775)], dict(z=-pull if up else pull, both=True), 150)
        g = [[lathe((x, f, z+(.080 if up else .070)), Z if up else (0, 0, -1), [(0, .032), (.070, .004)])], [rod((x, f, z+(.006 if up else .070)), Z, .074, .014)], [rod((x, f, z+(0 if up else .142)), Z, .008, .020)]]
        if up: g += [[rod((x, f, z+.004), (0, -1, 0), .092, .003, 0, 8)], [rod((x, b+L.DOWN_CORD[0], z), Z, .008, .009, .0045, 16)]]
        node("Grip_"+n, "Cord_"+n, (x, f, z), g, (), None, 1500)
    f0 = b+L.AIR+.06; coil = lambda at, d: [[[round(e[i]+(d if i == 1 else 0), 4) for i in range(3)] for e in (q.lo, q.hi)] for q in L.cords(at) if q.key == "air coil"]
    rest, drawn = coil(AT, 0), coil(L.HANG[:1], P-L.HANG[0]); whole = [[f(q[k][i] for q in rest) for i in range(3)] for k, f in ((0, min), (1, max))]
    node("Coil", "Air", (.875, f0, 2.571), [[("coil", None, whole)]], (), dict(shape="drawn"), 6500); NODES["Coil"]["drawn"] = drawn      # with the bridge at its rear stop again
    y = F.REAR; heads = [box(p, q, *s, 2.405, 2.455) for p, q in ((.745, .765), (.845, .865)) for s in ((y-.066, y-.058), (y+.058, y+.066))]
    node("Leg_Clamp", None, (.805, y, 2.43), [[solid(q)] for q in of(CORDS, "leg clamp")], [*heads, box(.857, .893, y-.05, y-.038, 2.553, 2.589)], None, 700, "Bench")

# ---- the trip rod: what of it stands between two depths under the head plate, as outlines about its middle
GROOVES = dict(shut=((-.005, .030, 1.030), (0, .680, 1.170), (.005, .054, 1.170)), open=((-.005, .030, 1.130), (0, .680, 1.170), (.005, .680, 1.170)))
NECKS = tuple(round(low+dz-2.770, 4) for dz in (0, L.TOP_STOP))
def outline(depth, neck):
    """shut: the grooves on the face that looks to -x; open: on the one that looks to -s and comes round to -x."""
    h, d, w = .008, .003, .0021; e = d-h
    shut = [v for v, a, z in GROOVES["shut"] if a < depth < z]; free = [-v for v, a, z in GROOVES["open"] if a < depth < z]
    if neck:                                    # round, and the grooves run on through it
        out = []
        for k in range(48):
            t = math.radians(k*7.5+3.75); c, n = math.cos(t), math.sin(t); r = .0081
            while any(r*c < e and abs(r*n-v) < w for v in shut) or any(r*n < e and abs(r*c-v) < w for v in free): r -= .0001
            out.append((r*c, r*n))
        return out
    pts, corner = [(h, -h), (h, h), (-h, h)], -.005 in shut and -.005 in free       # both grooves beside this corner: what is left of it falls away
    for v in sorted(shut, reverse=True): pts += [(-h, v+w), (e, v+w)]+([(e, e)] if corner and v < -.004 else [(e, v-w), (-h, v-w)])
    if not corner: pts.append((-h, -h))
    for v in sorted(free): pts += ([] if corner and v < -.004 else [(v-w, -h), (v-w, e)])+[(v+w, e), (v+w, -h)]
    return pts
def trip():
    cuts = sorted({0., 1.20, *(v for g in GROOVES.values() for q in g for v in q[1:]), *(round(n+k*.006, 4) for n in NECKS for k in (-1, 1))})
    return [(round(low-e, 4), round(low-a, 4), outline((a+e)/2, any(abs((a+e)/2-n) < .006 for n in NECKS))) for a, e in zip(cuts, cuts[1:])]+[(low, high+.030, outline(0, False))]

# ---- what rises
def rise():
    g, more = [], []; foot, bore = top+L.SEATED, .022
    for k in (-1, 1):
        for v in (-RF, RF):
            x, s = k*RX, b+v
            g.append([rod((x, s, foot), Z, bore, L.ROD, .0071), rod((x, s, foot+bore), Z, high-.024-foot-bore, L.ROD), rod((x, s, high-.024), Z, .023, L.ROD, .0036)])
            more.append(box(x-.0025, x+.0025, s-.0016, s+.0016, top+.005, foot+bore+.001))           # the wedge
    # The plate keeps out of the rods' way: their tops are bored for the pull rods.
    n = .0119; ends = [(b-.140, b-RF-n), (b-RF+n, b+RF-n), (b+RF+n, tip-.040)]
    for k in (-1, 1): g.append([box(k*(RX+n), k*.2875, b-.140, tip-.040, low, high)]+[box(k*.2025, k*(RX+n), *e, low, high) for e in ends])
    inner = [box(k*(RX-n), k*.2025, *e, low, high) for k in (-1, 1) for e in ((b-.140, b-RF-n), (b-RF+n, b-.080))]
    g += [bored(-RX+n, RX-n, b-.140, b-.080, low, high, [(.150, b-RF, .0145, .0120)])+inner,
          [box(-RX+n, RX-n, b+.080, b+.140, low, high)]+[box(k*(RX-n), k*.2025, *e, low, high) for k in (-1, 1) for e in ((b+.080, b+RF-n), (b+RF+n, b+.140))]]
    def sector(a0, a1):
        t = [math.radians(a0+(a1-a0)*i/8) for i in range(9)]; at = lambda r, v: (LX+r*math.cos(v), tip+r*math.sin(v))
        return prism([at(.058, v) for v in t]+[at(.046, v) for v in reversed(t)], "z", high-.0105, high)
    g += [[rod((-LX, tip, low), Z, high-low, .058, AIR_LEG)], [rod((LX, tip, low), Z, high-low-.0105, .058, AIR_LEG), rod((LX, tip, high-.0105), Z, .0105, .0464, AIR_LEG), sector(-39.1, 39.1), sector(50.9, 180), sector(180, 309.1)]]
    g += [[solid(q)] for q in of(MOVE, "foot bar")]; mid = top+sum(L.FOOT)/2
    screws = [(k*.211, b+f) for k in (-1, 1) for f in (.255, .500)]
    for x, s in screws: more += [rod((x, s, high-.003), Z, .0165, .003, 0, 16), rod((x, s, high+.0125), Z, .006, .0085, 0, 8)]
    spare = [box(k*RX-.0026, k*RX+.0026, b+v-.0021, b+v+.0021, top+.004, top+.060) for k in (-1, 1) for v in (-RF, RF)]+[box(x-.009, x+.009, s-.009, s+.009, high-.004, high+.021) for x, s in screws]
    for k in (-1, 1):
        spare += [box(k*.2875, k*.2975, b-.130, tip-.066, low+.005, high-.005), box(k*.1425, k*.2025, b+.140, b+.200, low+.005, high-.005), box(k*.1425, k*.2025, b+.020, b+.080, low+.005, high-.005)]
        spare += [box(k*.232, k*.241, b+v-.009, b+v+.009, mid-.009, mid+.009) for v in (-RF, RF)]
    node("Rise", "Head_Base", (0, b, 3.46), g, spare, dict(z=[-.626, L.TOP_STOP], with_thumb=L.THUMB_TOP), 26000, None, more)
def legs():
    for k, n in ((1, "R"), (-1, "L")):
        x = k*LX; pad = under-.004
        g = [[rod((x, tip, under-L.SHOE[1]+.001), Z, high+.029-under+L.SHOE[1], L.LEG[0])],
             [box(k*L.GAP, x, tip-.028, tip+.028, under-L.SHOE[1], pad), box(k*(L.GAP+.001), k*(L.ROOT[0]-.001), tip-.027, tip+.027, pad, under), box(k*L.ROOT[0], x, tip-.028, tip+.028, pad, under)],
             [box(k*L.ROOT[0], x, tip-.028, tip+.028, under, under+L.ROOT[1])], [rod((x, tip, high), Z, .012, .043)], fork(x, tip, .036, high+.014, high+.026, 225 if k > 0 else -45)]
        spare = [box(x-.048, x+.048, tip-.048, tip+.048, under-L.SHOE[1], under+.045), box(x-.0425, x+.0425, tip-.0425, tip+.0425, high+.0135, high+.0275)]
        node("Leg_"+n, "Rise", (x, tip, under), g, spare, dict(turn=["z", -90*k]), 1800)
    z, c, e = under+L.HUB, tip+L.BAR, tip+.254
    g = [[rod((LX, tip, z-.030), Z, .060, L.SLIDES, .0384)], [box(LX-.015, LX+.015, tip+.050, c, z-.010, z+.010)], [rod((LX, c, z-.160), Z, .167, .018)]]
    more = [box(LX-.013, LX+.013, tip+.0515, tip+.066, z-.032, z-.0264), *[box(LX+k*.0084, LX+k*.013, tip+.0515, tip+.066, z-.0264, z-.010) for k in (-1, 1)]]      # the mouth the link slides into
    more += [box(LX+k*.0085, LX+k*.0145, e-.009, e+.009, z-.054, z-.010) for k in (-1, 1)]+[rod((LX-.0155, e, z-.044), X, .031, .004, 0, 12)]
    spare = [box(LX-.013, LX+.013, tip+.050, tip+.066, z-.032, z-.010), box(LX-.016, LX+.016, e-.013, e+.013, z-.056, z-.010), box(LX-.030, LX+.030, tip-.068, tip-.040, z-.022, z+.022),
             box(LX-.007, LX+.007, tip+.048, tip+.150, z+.010, z+.030), box(LX-.021, LX+.021, c-.021, c+.021, z-.164, z-.156), box(LX-.021, LX+.021, c-.021, c+.021, z+.010, z+.014)]
    node("Grip", "Leg_R", (LX, tip, z), g, spare, None, 2500, None, more)
    lean = math.tan(math.radians(9)); at = lambda d, w: (e-(d-.024)*lean+w, z-.020-d)      # the squeeze lever: d down from its top
    part = lambda d0, d1: prism([at(d0, -.004), at(d1, -.004), at(d1, .004), at(d0, .004)], "x", LX-.008, LX+.008)
    node("Squeeze", "Grip", (LX, e, z-.044), [[part(.0295, .130), part(.0005, .0185), rod((LX-.008, e, z-.044), X, .016, .0076, .0043, 12)]], [box(LX-.008, LX+.008, e-.009, e+.009, z-.053, z-.035)], dict(turn=["x", SQUEEZE]), 400)
    node("Link", "Grip", (LX, tip+.060, z-.023), [[box(LX-.008, LX+.008, tip+.0585, e-.0045, z-.026, z-.0205)]], (), dict(s=-.0045), 200)
    side = math.radians(45); px, ps = LX+.052*math.cos(side), tip+.052*math.sin(side)
    node("Handle_Pin", "Leg_R", (LX, tip, high+.032), [[turned(LX, tip, 45, [(0, -.010), (.062, -.010), (.062, .010), (0, .010)], high+.032, high+.040)], [rod((px, ps, high-.008), Z, .040, .005, 0, 16)]], [box(LX-.018, LX+.018, tip-.018, tip+.018, high+.032, high+.046)], dict(z=.010), 400)
def slide():
    g, w = [], 2*ACROSS; front, flat, toe, slope, lift, z0, z1 = -.212, -.106, -.0494, .042, L.DRAWN, high, high+.012
    def slots(k): return sorted([(b+v-w-.0036, b+v+.0036, k*RX, .0036) for v in (-RF, RF)]+[(b+f-w-.0035, b+f+.0035, k*.211, .0034) for f in (.255, .500)])
    for k in (-1, 1):
        x0, x1 = sorted((k*.190, k*.220)); at, ps = b+front, []
        for a, e, x, r in slots(k): ps += [box(x0, x1, at, a, z0, z1), box(x0, x-r, a, e, z0, z1), box(x+r, x1, a, e, z0, z1)]; at = e
        g += [ps+[box(x0, x1, at, tip-.030, z0, z1)], [box(k*.220, k*.241, tip-.055, tip-.030, z0, z1)]]
        for v in (-RF, RF):
            c = b+v; prof = [(c+flat, z1-.0005), (c+toe, z1-.0005), (c+toe-slope, z1+lift), (c+flat, z1+lift)]; g.append([prism(prof, "x", *sorted((k*RX+m*.0036, k*RX+m*.0115))) for m in (-1, 1)])
    g += [[box(-.190, .190, b+.30, b+.33, z0, z1)], [box(.085, .125, b-.165, b+.30, z0, z1)]]
    pegs = [(LX-ACROSS, tip-ACROSS), (-LX+ACROSS, tip-ACROSS), (.150-ACROSS, b-RF-ACROSS)]
    node("Slide", "Rise", (0, b, high+.006), g, [box(x-.003, x+.003, f-.003, f+.003, high+.006, high+.0265) for x, f in pegs], dict(s=round(w, 4), law="tan"), 3500, None, [rod((x, f, high+.0065), Z, .0190, PEG, 0, 12) for x, f in pegs])
    node("Trip", "Rise", (.150, b-RF, high), [[prism([(.150+x, b-RF+f) for x, f in o], "z", *v) for *v, o in trip()], fork(.150, b-RF, .007, high+.014, high+.026, 225)],
         [box(.150-.0165, .150+.0165, b-RF-.0165, b-RF+.0165, high+.0135, high+.0335)], dict(turn=["z", -90]), 2200)
def pilots():
    for k, n in ((1, "R"), (-1, "L")):
        for v, e in ((-RF, "F"), (RF, "B")):
            x, s = k*RX, b+v; xs = [L.FLAT*i/4 for i in range(-4, 5)]
            jaws = [prism([(x+u, s+m*math.sqrt(L.JAW**2-u*u)) for u in xs]+[(x+L.FLAT, s+m*.0023), (x-L.FLAT, s+m*.0023)], "z", top+L.BITES[0], top+L.BITES[1]) for m in (-1, 1)]
            node("Pilot_%s%s" % (e, n), "Rise", (x, s, top), [jaws, [rod((x, s, high-.022), Z, .0345, .003, 0, 16), lathe((x, s, high+.012), Z, [(0, .007), (.002, .011), (.008, .011)], 16)]], (), dict(z=L.DRAWN, shape="drawn", contraction=L.SPREAD, late=[.45, .95]), 450)
base(); air(); rise(); legs(); slide(); pilots()

LIMITS = [14000, 60000, 2700]
LOOSE = {n: 2 for n in NODES if n.startswith("Pilot")}      # each jaw by itself, and the pull rod with its cap
def rooms(d): return [room(g) for g in d["groups"]]
def long_one(g): lo, hi = room(g); return g[0][0] == "rod" and max(y-x for x, y in zip(lo, hi)) > .06
def pads():
    """nodes and [point, the way the face looks]. Shoes and pilots for the left hand, the right hand is the mirror image."""
    r = lambda ps: [[round(v, 5) for v in p] for p in ps]; y, h = F.REAR, b+L.AIR
    return {k: dict(nodes=n, at=r(p)) for k, n, p in (
        ("AR-595 on the shoes", ["Leg_R", "Leg_L"], [[v/1000, tip+w, under, 0, 0, 1] for v in (*range(-120, -12, 13), 17, 30, 44) for w in (-.018, 0, .018)]),
        ("AR-592 on the pilots", ["Pilot_FL", "Pilot_BL"], [[-RX, b+v+m*L.JAW, top+z, 0, m, 0] for v in (-RF, RF) for m in (-1, 1) for z in (.007, .017, .026)]),
        ("gearbox on the beam", ["Head_Base"], [[x, b+m*.045, 2.575, 0, -m, 0] for x in (-.25, -.1, 0, .1, .25) for m in (-1, 1)]+[[x, b, z, 0, 0, u] for x in (-.2, 0, .2) for z, u in ((2.52, 1), (2.63, -1))]),
        ("air block on the handle's arm", ["Air"], [[x, h+f, 2.575, u, 0, 0] for f in (-.05, 0, .05) for x, u in ((.925, 1), (.970, -1))]+[[.9475, h+f, 2.61, 0, 0, -1] for f in (-.04, .11, .245)]+[[.9475, h, 2.54, 0, 0, 1]]),
        ("clamp on the rear leg", ["Leg_Clamp"], [[.805, y-.05, 2.43, 0, 1, 0], [.805, y+.05, 2.43, 0, -1, 0], [.765, y, 2.43, 1, 0, 0], [.845, y, 2.43, -1, 0, 0]]))}
def posts(k): return F.front_post(k*F.ASIDE)+F.finger_post(k*F.PARKED)+F.parked_feed(k*F.PARKED)
def spec():
    ns = {n: dict(parent=d["parent"], at=d["at"], rooms=rooms(d), spare=d["spare"], most=d["most"], full=[i for i, g in enumerate(d["groups"]) if long_one(g)], **{k: d[k] for k in ("move", "on", "drawn") if d.get(k)}) for n, d in NODES.items()}
    sections = [[round(z0, 4), round(z1, 4), [[round(u*1000, 2)+0., round(v*1000, 2)+0.] for u, v in o]] for z0, z1, o in trip()]
    return dict(bridge_run=round(F.THUMB_FRONT-P, 4), across=ACROSS, loose=LOOSE, trip=sections, grooves=GROOVES, necks=NECKS, pads=pads(), posts=[room([solid(p)]) for k in (-1, 1) for p in posts(k)],
                hand_bench_lifting_head=dict(limits=LIMITS, nodes=ns, empties={}, void={}))
# ---- the same boxes, whole, through the design's own run
def stroke(o): return ACROSS*(1+math.tan(math.radians(90*o-45)))
def late(o): return max(0, min(1, (o-.45)/.5))
def posed(at, dz=0, opening=0, names=()):
    """Every room and spare box of these nodes as a solid, where the bridge, the head and the handle have it."""
    out = []; d = at[0]-P
    for n in names:
        q, up, chain = NODES[n], n, []
        while up: chain.append(up); up = NODES[up]["parent"]
        z = dz*("Rise" in chain)+L.DRAWN*late(opening)*n.startswith("Pilot"); s = d+stroke(opening)*(n == "Slide"); leg = next((c for c in chain if c in ("Leg_R", "Leg_L", "Trip")), None)
        for index,(lo,hi) in enumerate(rooms(q)+q["spare"]):
            # The design already includes the exact round grip. Filling its corners
            # hides its own near face in the player's sight test.
            if n == "Grip" and index == 2: continue
            if n.startswith("Pilot") and index == 0: continue      # the jaws are the design's own, a box round them fills no round hole
            if leg and opening:
                (cx, cy, _), a = NODES[leg]["at"], math.radians(NODES[leg]["move"]["turn"][1]*opening); c, e = math.cos(a), math.sin(a)
                pts = [(cx+(x-cx)*c-(y-cy)*e, cy+(x-cx)*e+(y-cy)*c+d) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))]; out.append(L.gauge("spec "+n, [L.kit.prism(pts, "z", lo[2]+z, hi[2]+z)]))
            else: out.append(L.block("spec "+n, lo[0], hi[0], lo[1]+s, hi[1]+s, lo[2]+z, hi[2]+z))
    return out
HANGING = ("Air", "Feeler", "Rocker", "Cord_Up", "Grip_Up", "Cord_Down", "Grip_Down")
RISES = [n for n in NODES if n not in (*HANGING, "Head_Base", "Coil", "Leg_Clamp")]
def prove(todo):
    import hand_cart as hc; rises, stays, lines = L.moving, L.fixed, L.cords
    L.moving = lambda at, dz=0, opening=0, jaws=None: rises(at, dz, opening, jaws)+posed(at, dz, opening, RISES)
    L.fixed = lambda at: stays(at)+posed(at, 0, 0, ["Head_Base"])
    L.cords = lambda at, tip=0, cord=L.CORD: lines(at, tip, cord)+(posed(at, 0, 0, ["Air"]) if cord == L.CORD else [])
    a, c = L.free_all_round(posts(-1)+posts(1)); print("Air round what a hand holds %.0f mm, round the rest %.1f" % (a*1000, c*1000), flush=True)
    pages = [p.id for p in hc.palm.SUB.pages][:12]
    for hc.HAND in todo:
        arm = [q for q in hc.for_hand(hc.arm_at_mast()) if q.hi[1] > 2.85]+[q for p in hc.palm.SUB.pieces if p.page in pages for q in hc.seated(p.placed)]
        arm += [q for r in hc.ORDER for p in hc.digit(r).pieces if p.page == "palm" for q in hc.seated(p.placed)]
        hc.thumb_fit(hc.bench(), arm, [q for r in hc.ORDER for q in hc.for_hand(hc.knuckle(r, (90, 0, 0)))]); print("Rooms and spare boxes pass, hand", hc.HAND, flush=True)
if __name__ == "__main__":
    if "prove" in sys.argv: prove({"left": (1,), "right": (-1,)}.get(sys.argv[-1], (1, -1))); raise SystemExit
    text = json.dumps(spec(), separators=(", ", ": "))
    for n in NODES: text = text.replace('"%s": {"parent"' % n, '\n"%s": {"parent"' % n)
    for k in ('"pads"', '"posts"', '"trip"', '"grooves"', '"hand_bench_lifting_head"'): text = text.replace(k, "\n"+k)
    (HERE/"spec_lift.json").write_text(text.replace(" \n","\n")+"\n"); print("spec_lift.json: %d nodes, %d rooms, %d KB" % (len(NODES), sum(len(rooms(d)) for d in NODES.values()), len(text)//1024))
