#!/usr/bin/env python3
"""The drive that swings both boosters apart: hand wheel, worm, worm wheel, a 4.7 m cross shaft in three lengths, a bevel pair on each arm. Page: gears.md. Run: see kit.py; `numbers` prints the hand calculation."""
import copy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, prism, rod, hexa, Shape, Piece, Page, Sub, turned

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
neg = lambda d: tuple(-v for v in d)
flip = lambda s, sh: kit._put(sh, (((s, 0, 0), (0, 1, 0), (0, 0, 1)), (0, 0, 0)))      # a shape for the other side
def both(*sh): return [flip(s, a) for a in sh for s in (1, -1)]
class Kitbag(list):
    """Pieces in the order they are fitted."""
    def add(s, *a, **k): q = Piece(*a, **k); q.mirrored = bool(k.get("mirror")); s.append(q); return q
    def screws(s, tag, page, pts, d, dia, n, job, hosts, mirror="x", way=None, sunk=False, apart=None, around=None, joint=None):
        """Cap screws with their heads' under side at pts, driven along d; cuts their holes in the hosts. sunk: the head lies in the host too."""
        m, p0 = dia/1000, pts[0]; c = []
        for p in pts:
            one = [rod(tuple(p[i]-.0005*d[i] for i in range(3)), d, n+.002, m/2)]+([rod(p, neg(d), .05, m*.75+.001)] if sunk else [])
            if around:
                k, pt, ax, *dg = around; one = [kit._put(o, turned(pt, ax, i*(dg[0] if dg else 360/k))) for o in one for i in range(k)]
            c += one
        for h in hosts: h.cut += c if h.mirrored or not mirror else both(*c)
        return s.add(f"H-{dia:02d}{round(n*1000):03d}@{tag}", f"Screw M{dia}×{round(n*1000)}", page, [rod(p0, neg(d), m*.75, m*.75, m=12), rod(p0, d, n, m/2, m=10)], job, joint or f"M{dia} thread", "its thread, turned in by hand",
                     way=way or [tuple(-(n+.02)*v for v in d)], at=[tuple(a-b for a, b in zip(p, p0)) for p in pts], mirror=mirror, around=around, tool="torque wrench", mat="yellow", carry="pocket", apart=apart)
P = Kitbag(); add, screws = P.add, P.screws
def ring(a0, a1, r0, r1, z0, z1, c=(0, 0), n=8):                      # a piece of a flat ring about an upright axis, angles in degrees
    at = lambda r, a: (c[0]+r*math.cos(math.radians(a)), c[1]+r*math.sin(math.radians(a))); s = (a1-a0)/n
    return [prism([at(r0, a0+i*s), at(r1/math.cos(math.radians(s/2)), a0+i*s), at(r1/math.cos(math.radians(s/2)), a0+i*s+s), at(r0, a0+i*s+s)], "z", z0, z1) for i in range(n)]

# ==== the teeth: one worm thread on 30 teeth, then 16 on 48 ====
HX, HY, CZ, WZ = 2.45, -1.62, 13.42, 13.62                            # hinge line; cross shaft and hand wheel shaft heights
SWING, NW, NP, NG = 48, 30, 16, 48
RW, RS = .058, .142; LEAD = 2*math.pi*RW/NW; M1 = 2*RW/NW             # worm wheel and worm radius where they meet, one turn's climb, tooth size
RG, RP = .135, .045; M2 = 2*RG/NG; CONE = math.hypot(RG, RP); S0 = .885; T20 = math.tan(math.radians(20)); C20 = math.cos(math.radians(20)); PLAY = .0003
inv = lambda a: math.tan(a)-a
def half(r, rp, n, play=None):                                                   # half a tooth's angle at radius r
    rb = rp*C20; return math.pi/2/n+inv(math.radians(20))-(inv(math.acos(rb/r)) if r > rb else 0)-(play or PLAY)/2/rp
WY = (-1.660, -1.584)                                                 # the worm's two ends
def worm_shape():
    def depth(p):
        r = math.hypot(p[0], p[2]-WZ); f = math.atan2(p[0], WZ-p[2])/(2*math.pi); u = (p[1]-HY-LEAD*f+LEAD/2) % LEAD-LEAD/2; h = r-RS
        return min(max(RS-1.2*M1-r, min(RS+M1-r, (LEAD/4-PLAY/2-h*T20-abs(u))*C20)), r-.112, p[1]-WY[0], WY[1]-p[1])
    fs, n = [], 28; at = lambda r, f, y: (r*math.sin(2*math.pi*f), min(WY[1], max(WY[0], y)), WZ-r*math.cos(2*math.pi*f)); lo, hi = RS-1.2*M1, RS+M1
    for i in range(-4*n, 4*n):
        f0, f1 = i/n, (i+1)/n; prof = [(lo, -LEAD/2), (lo, -LEAD/4-.0017), (hi, -LEAD/4+.0014), (hi, LEAD/4-.0014), (lo, LEAD/4+.0017)]; y = lambda f: HY+LEAD*f
        if not WY[0]-LEAD < y(f0) < WY[1]+LEAD: continue
        fs += [[at(r0, f0, y(f0)+a), at(r1, f0, y(f0)+b), at(r1, f1, y(f1)+b), at(r0, f1, y(f1)+a)] for (r0, a), (r1, b) in zip(prof, prof[1:])]
    for y in WY: fs += [[at(.112, i/n, y), at(lo, i/n, y), at(lo, (i+1)/n, y), at(.112, (i+1)/n, y)] for i in range(n)]
    fs += [("soft", [at(.112, i/n, WY[0]), at(.112, i/n, WY[1]), at(.112, (i+1)/n, WY[1]), at(.112, (i+1)/n, WY[0])]) for i in range(n)]
    return Shape((-hi, WY[0], WZ-hi), (hi, WY[1], WZ+hi), depth, fs)
RIMW, RTIP = .034, .0622
def rim_shape():                                                      # hollow-faced, so the worm lies in it; a gap faces up at 0
    rp = lambda x: .2-math.sqrt(RS*RS-x*x)
    def tooth(x, r): return half(max(.03, r-rp(x)+RW), RW, NW)
    def depth(p):
        x, y, z = p[0], p[1]-HY, p[2]-CZ; r = math.hypot(y, z); a = math.atan2(y, z)-LEAD*math.asin(max(-1, min(1, x/RS)))/(2*math.pi)/RW; w = 2*math.pi/NW; u = a % w-w/2
        return min(max(rp(x)-1.2*M1-r, min(rp(x)+M1-r, (tooth(x, r)-abs(u))*r*.9)), r-.044, RIMW-abs(x), RTIP-r)
    fs = []; xs = [-RIMW, -.012, .012, RIMW]
    def pt(x, r, a): b = a+LEAD*math.asin(x/RS)/(2*math.pi)/RW; return (x, HY+r*math.sin(b), CZ+r*math.cos(b))
    for i in range(NW):
        a = (i+.5)*2*math.pi/NW; L = [[(rp(x)-1.2*M1, -math.pi/NW), (rp(x)-1.2*M1, -tooth(x, rp(x)-.004)), (min(RTIP, rp(x)+M1), -tooth(x, rp(x)+M1)), (min(RTIP, rp(x)+M1), tooth(x, rp(x)+M1)), (rp(x)-1.2*M1, tooth(x, rp(x)-.004)), (rp(x)-1.2*M1, math.pi/NW)] for x in xs]
        for x0, x1, A, B in zip(xs, xs[1:], L, L[1:]): fs += [[pt(x0, A[j][0], a+A[j][1]), pt(x0, A[j+1][0], a+A[j+1][1]), pt(x1, B[j+1][0], a+B[j+1][1]), pt(x1, B[j][0], a+B[j][1])] for j in range(5)]
        for x, A in ((xs[0], L[0]), (xs[-1], L[-1])): fs += [[pt(x, .044, a+A[0][1]), pt(x, A[0][0], a+A[0][1]), pt(x, A[-1][0], a+A[-1][1]), pt(x, .044, a+A[-1][1])], [pt(x, r, a+q) for r, q in A[1:5]]]
    return Shape((-RIMW, HY-RTIP, CZ-RTIP), (RIMW, HY+RTIP, CZ+RTIP), depth, fs)
def bevel(rp, n, frame, teeth, base):
    """Straight bevel teeth; frame(p) gives (radius, angle, distance from the shafts' crossing point along the axis), back(r, a, h) the point again."""
    to, back = frame; g = math.atan2(rp, math.sqrt(CONE*CONE-rp*rp)); cg, sg = math.cos(g), math.sin(g); nv = n/cg; rv = rp/cg; w = 2*math.pi/n
    def depth(p):
        r, a, h = to(p); s = max(.3, (r*sg+h*cg)/CONE); e = r*cg-h*sg; k = round(a/w-.5*(teeth is None))+.5*(teeth is None)
        if teeth is not None: k = max(-teeth, min(teeth, k))
        t = min(.95*s*M2-e, (half(max(.02, rv+e/s), rv, nv, .0012)*(s*rv+e)-abs(a-k*w)*r)*.93); return min(max(-1.2*s*M2-e, t), (s-S0)*CONE, (1-s)*CONE, base(r, a, h))
    fs = []; ks = [i+.5 for i in range(n)] if teeth is None else range(-teeth, teeth+1)
    def pt(s, e, u, k): r = s*rp+e*s*cg; return back(r, k*w+u*n/nv/cg*1.0, s*math.sqrt(CONE*CONE-rp*rp)-e*s*sg)
    for k in ks:
        pr = [(-1.2*M2, -math.pi/n), (-1.2*M2, -half(rv-1.2*M2, rv, nv)), (M2, -half(rv+M2, rv, nv)), (M2, half(rv+M2, rv, nv)), (-1.2*M2, half(rv-1.2*M2, rv, nv)), (-1.2*M2, math.pi/n)]
        fs += [[pt(s0, *pr[j], k), pt(s0, *pr[j+1], k), pt(s1, *pr[j+1], k), pt(s1, *pr[j], k)] for s0, s1 in ((S0, 1),) for j in range(5)]+[[pt(s, *q, k) for q in pr[1:5]] for s in (S0, 1)]
    q = [v for f in fs for v in f]; return Shape([min(v[i] for v in q)-.003 for i in range(3)], [max(v[i] for v in q)+.003 for i in range(3)], depth, fs)
MID = 157.5                                                           # the quarter's middle, degrees from +X about the hinge, boosters shut
def fr_gear():
    b = math.radians(MID)
    def to(p): x, y = p[0]-HX, p[1]-HY; a = (math.atan2(y, x)-b+math.pi) % (2*math.pi)-math.pi; return math.hypot(x, y), a, CZ-p[2]
    return to, lambda r, a, h: (HX+r*math.cos(b+a), HY+r*math.sin(b+a), CZ-h)
def fr_pin(): return (lambda p: (math.hypot(p[1]-HY, p[2]-CZ), math.atan2(p[1]-HY, CZ-p[2]), HX-p[0])), (lambda r, a, h: (HX-h, HY+r*math.sin(a), CZ-r*math.cos(a)))

# ==== 1 worm wheel (bench) ====
hub = add("BP-441", "Worm wheel hub", "wheel", [rod((-.034, HY, CZ), X, .076, .044, m=28), rod((.034, HY, CZ), X, .010, .054, m=28)], "carries the bronze rim on the cross shaft", "a key in the shaft, a clamp ring each side", "the bench", way=[(.10, 0, 0)], cut=[rod((-.04, HY, CZ), X, .09, .025, m=28), box(-.036, .05, HY-.005, HY+.005, CZ+.02, CZ+.029)], mat="steel")
rim = add("BP-442", "Worm wheel rim", "wheel", [rim_shape()], "30 teeth; bronze, so it runs softly on the steel worm", "six screws through the hub's flange", "its close fit on the hub", way=[(-.10, 0, 0)], mat="brass", made="bronze")
screws("rim", "wheel", [(.044, HY, CZ+.049)], neg(X), 6, .02, "holds the rim to its hub", [hub, rim], mirror="", around=(6, (0, HY, CZ), X, 60), apart=(.17, 0, 0))

# ==== 2 gear case, from behind ====
FW, BW, SW, SPLIT = (-1.5545, -1.5505), (-1.715, -1.707), (.155, .163), 13.62
def walls(z0, z1): return [box(-SW[1], SW[1], *FW, z0, z1), box(-SW[1], SW[1], *BW, z0, z1), *both(box(*SW, BW[0], FW[1], z0, z1))]
bush = add("BP-443", "Nose bush", "case", [rod((0, -1.557, WZ), Y, .026, .035, .018, m=28)], "front bearing of the hand wheel's shaft; bronze, sideways load only", "pressed into the spine's blind bore", "its tight fit", way=[(0, -.6, 0)], mat="brass", made="bronze", carry="pocket", tool="mallet")
case = add("BP-444", "Gear case", "case", [box(-SW[1], SW[1], BW[0], FW[1], 13.333, 13.345), *walls(13.335, SPLIT-.002), *both(box(.163, .195, BW[0], -1.570, SPLIT-.012, SPLIT-.002), box(.155, .21, -1.80, BW[0]+.004, 13.262, 13.298), box(.155, .163, -1.80, -1.707, 13.262, 13.40))], "a trough of oil under the worm wheel; its two ears bolt to the webs",
    "two M12 screws into the webs", "slides in between the webs, its half holes round the bush", way=[(0, -.9, 0)], cut=[*both(rod((.15, HY, CZ), X, .02, .036, m=28)), rod((0, -1.5650, WZ), Y, .02, .036, m=28), rod((0, -1.725, WZ), Y, .03, .036, m=28), rod((.0, -1.725, 13.375), Y, .03, .008)], carry="two-hand", mat="green")
screws("ear", "case", [(.150, -1.78, 13.28)], X, 12, .06, "holds the gear case to a web", [case], way=[(-.065, -.5, 0), (-.065, 0, 0)])
case.cut += both(rod((.10, -1.78, 13.28), X, .054, .012))

# ==== 3 middle shaft, from the side ====
KEY = "Key 10×8×40"
def key(tag, page, c, long, up, way, job, mirror="", apart=None, mv=()):
    add("D-108040@"+tag, KEY, page, [kit.bar([a-.02*b for a, b in zip(c, long)], [a+.02*b for a, b in zip(c, long)], .010, .008, up)], job, "sits in two slots, half in each", "its tight fit in the shaft's slot", way=way, mirror=mirror, mat="yellow", carry="pocket", apart=apart)
mid = P.add("BP-445", "Middle shaft", "middle", [rod((-.643, HY, CZ), X, 1.286, .025, m=24)], "joins the worm wheel to both side shafts", "two ball bearings in the spine's shaft seats", "lies in both seats' bores and the wheel", way=[(1.30, 0, 0)], mat="steel", carry="two-hand", cut=[box(-.02, .02, HY-.005, HY+.005, CZ+.02, CZ+.03), *both(box(.595, .65, HY-.005, HY+.005, CZ+.02, CZ+.03))])
P.remove(mid); hub.page = rim.page = "wheel"
P.append(mid)
key("wheel", "middle", (0, HY, CZ+.024), X, Z, [(1.30, 0, 0)], "turns the shaft with the worm wheel; goes in with the shaft")
ringc = add("BP-446", "Clamp ring", "middle", [rod((.046, HY, CZ), X, .016, .044, .025, m=24)], "stops the worm wheel sliding along the shaft", "its slit is pulled shut by one screw", "a push fit on the shaft", way=[(.04, 0, .20), (.04, 0, 0)], cut=[box(.04, .07, HY-.0015, HY+.0015, CZ-.05, CZ-.02), rod((.054, HY-.017, CZ-.034), neg(Y), .05, .0062)], mirror="x", mat="dark")
screws("clamp", "middle", [(.054, HY-.017, CZ-.034)], Y, 6, .02, "shuts a clamp ring", [ringc], way=[(0, -.05, 0)])
P[-1].way = [(0, -.060, .20), (0, -.060, 0), (0, 0, 0)]
add("BP-447", "Shaft seal", "middle", [rod((.155, HY, CZ), X, .008, .036, .025, m=28)], "a rubber lip keeps the oil in where the shaft leaves the case", "pressed into the case", "its tight fit", way=[(.46, 0, 0)], mirror="x", mat="rubber", made="rubber on a steel ring", carry="pocket", ready="a lip on a spring in a pressed ring, 72 mm, bought sealed")
add("B-50090", "Bearing 50×90", "middle", [rod((.214, HY, CZ), X, .020, .045, .025, m=28)], "carries the middle shaft beside its gear", "pressed into the spine's shaft seat", "its tight fit", way=[(.40, 0, 0)], mirror="x", mat="steel", carry="pocket", tool="mallet", ready="ground balls and rings, 90 mm, bought sealed")
add("R-50", "Spring ring Ø50", "middle", [rod((.2345, HY, CZ), X, .003, .029, .0235, m=24)], "keeps shaft and bearings together, so the wheel stays under the worm", "sprung into the shaft's groove", "its spring", way=[(.40, 0, 0)], mirror="x", mat="yellow", carry="pocket")
mid.cut += both(rod((.2345, HY, CZ), X, .003, .03, .0235, m=24))

# ==== 4 worm, from behind ====
shaft = add("BP-448", "Worm shaft", "worm", [rod((0, -2.748, WZ), Y, .038, .012), rod((0, -2.711, WZ), Y, .401, .0175, m=24), rod((0, -2.311, WZ), Y, .024, .018, m=24), rod((0, -2.288, WZ), Y, .037, .020, m=24), rod((0, -2.252, WZ), Y, .661, .022, m=24), rod((0, -1.592, WZ), Y, .014, .031, m=24), rod((0, -1.579, WZ), Y, .046, .018, m=24)],
    "the hand wheel turns it; the worm sits against its front collar", "front end in the nose bush, two ball bearings behind", "the nose bush and the case's half hole", way=[(0, -1.1, .165), (0, -.040, .165), (0, -.040, 0)], mat="steel", carry="two-hand", cut=[box(-.005, .005, -1.66, -1.60, WZ+.018, WZ+.03), box(-.005, .005, -2.712, -2.665, WZ+.0135, WZ+.03), rod((0, -1.6645, WZ), Y, .003, .03, .0205, m=24)])
worm = add("BP-449", "Worm", "worm", [worm_shape(), rod((0, -1.632, WZ), Y, .020, .113, .036, m=28), rod((0, -1.661, WZ), Y, .069, .037, .022, m=28)], "one steel thread, six turns long; each turn of the hand wheel moves the worm wheel one tooth on", "on a key, against the shaft's collar; a spring ring behind", "winds itself in: turn it and the worm wheel's teeth pull it forward", way=[(0, -1.1, .165), (0, -.040, .165), (0, -.040, 0)], cut=[box(-.005, .005, -1.67, -1.59, WZ+.02, WZ+.027)], mat="steel", carry="two-hand")
key("worm", "worm", (0, -1.638, WZ+.022), Y, Z, [(0, -1.1, .165), (0, -.040, .165), (0, -.040, 0)], "turns the worm with its shaft")
add("R-44", "Spring ring Ø44", "worm", [rod((0, -1.6645, WZ), Y, .003, .027, .0205, m=24)], "takes the worm's push backward", "sprung into the shaft's groove", "its spring", way=[(0, -1.1, .165), (0, -.040, .165), (0, -.040, 0)], mat="yellow", carry="pocket")

# ==== 5 rear bridge: the bearing that takes the push ====
BB = (-2.288, -2.252)
bridge = add("BP-450", "Bearing bridge", "bridge", [rod((0, -2.288, WZ), Y, .046, .058, m=28), *both(prism([(.035, 13.665), (.198, 13.765), (.198, 13.715), (.035, 13.60)], "y", -2.288, -2.252), prism([(.035, 13.66), (.198, 13.312), (.198, 13.262), (.03, 13.57)], "y", -2.288, -2.252), box(.196, .21, -2.292, -2.248, 13.255, 13.765))], "ties both webs and holds the shaft's rear bearings; the worm's push ends here",
    "four M12 screws into the webs", "slides over the shaft's tail and between the webs", way=[(0, -.6, 0)], cut=[rod((0, -2.29, WZ), Y, .038, .040, m=28), rod((0, -2.26, WZ), Y, .03, .034, m=28)], carry="two-hand", mat="green")
screws("bridge", "bridge", [(.150, -2.27, z) for z in (13.28, 13.74)], X, 12, .06, "holds the bearing bridge to a web", [bridge], way=[(-.065, -.3, 0), (-.065, 0, 0)]); bridge.cut += both(*[rod((.10, -2.27, z), X, .0505, .0105) for z in (13.28, 13.74)])
add("B-40080", "Bearing 40×80", "bridge", [rod((0, BB[0], WZ), Y, .018, .040, .020, m=28)], "slanted ball tracks, one facing each way: together the pair takes the worm's push forward and back", "pressed into the bridge, pulled together by one nut", "its tight fit", way=[(0, -.6, 0)], at=[(0, .018, 0), (0, 0, 0)], mat="steel", carry="pocket", tool="mallet", ready="ground balls and rings, 80 mm, bought sealed", apart=(0, -.6, 0))
add("N-36", "Nut M36", "bridge", [hexa((0, -2.309, WZ), Y, .021, .055)], "pulls both bearings against the shaft's shoulder", "M36 thread on the shaft", "its thread", way=[(0, -.5, 0)], cut=[rod((0, -2.32, WZ), Y, .04, .018, m=24)], mat="yellow", tool="torque wrench")
cap = add("BP-451", "Bearing cap", "bridge", [rod((0, -2.296, WZ), Y, .008, .058, .034, m=28)], "keeps the outer rings in the bridge", "four screws", "the shaft through it", way=[(0, -.5, 0)], mat="dark")
screws("cap", "bridge", [(0, -2.296, WZ+.049)], Y, 6, .02, "holds the bearing cap", [cap, bridge], mirror="", around=(4, (0, 0, WZ), Y, 90), way=[(0, -.45, 0)])

# ==== 6 brackets and arm gears ====
BX = 2.22
brk = add("BP-452", "End bracket", "ends", [box(2.18, 2.26, -1.70, -1.54, 13.0, 13.018), box(2.195, 2.2295, HY-.022, HY+.022, 13.018, 13.385), box(2.205, 2.235, HY-.052, HY+.052, 13.018, 13.075), rod((2.200, HY, CZ), X, .0295, .043, m=28), box(2.20, 2.2295, HY-.062, HY+.062, 13.392, CZ)], "holds the outer end of a side shaft, close beside its bevel gear", "two M12 screws down into the lower eye", "stands on the lower beam", way=[(0, -.35, 0)],
    cut=[box(2.1, 2.3, -1.72, -1.52, CZ, 13.5), rod((2.19, HY, CZ), X, .06, .027, m=28), rod((2.2115, HY, CZ), X, .03, .031, m=28)], mirror="x", mat="green")
brk.cut += [box(2.20, 2.24, y-.011, y+.011, 13.018, 13.08) for y in (-1.66, -1.58)]
screws("foot", "ends", [(BX, y, 13.018) for y in (-1.66, -1.58)], neg(Z), 12, .03, "holds an end bracket down", [brk], way=[(0, -.35, .06), (0, 0, .06)]); P[-1].way[0] = (.09, 0, .06)
shoe = add("BP-453", "Arm gear shoe", "ends", ring(120.5, 239.5, .1115, .138, 13.330, 13.342, (HX, HY), 10), "half a ring that takes the toothed quarter; the same part left and right", "three sunk M10 screws into the sleeve's flange", "lies on the flange round the sleeve", way=[(-.16, 0, .05), (-.05, 0, .05), (-.05, 0, .003), (0, 0, .003)], mirror="x", mat="dark")
A = lambda r, a, z: (HX+r*math.cos(math.radians(a)), HY+r*math.sin(math.radians(a)), z)
screws("shoe", "ends", [A(.122, a, 13.3345) for a in (145, 180, 215)], neg(Z), 10, .025, "holds a shoe to the arm's sleeve", [shoe], sunk=True)
quarter = add("BP-454", "Arm gear quarter", "ends", [bevel(RG, NG, fr_gear(), 3, lambda r, a, h: min(CZ-13.342-h, r-.1125, (math.radians(26)-abs(a))*r)), *[g for a0, a1, z in ((MID-37, MID-26, 13.350), (MID-26, MID+26, 13.3668), (MID+26, MID+37, 13.350)) for g in ring(a0, a1, .1150, .1365, 13.342, z, (HX, HY), 3 if z < 13.365 else 8)]], "seven teeth; the pinion walks along them and the arm swings", "two screws into the shoe", "two dowel-tight holes on the shoe", way=[(-.16, 0, .06), (-.05, 0, .06), (-.05, 0, .003), (0, 0, .003)], mirror="x", mat="steel")
screws("quarter", "ends", [A(.1255, MID+a, 13.350) for a in (-31.7, 31.7)], neg(Z), 6, .02, "holds a toothed quarter to its shoe", [quarter, shoe]); shoe.cut += [rod(A(.1255, -MID+a, 13.32), Z, .03, .003) for a in (-31.7, 31.7)]

# ==== 7 couplings: the inner halves ====
def jaw(a, h, x0, x1): c = lambda r, t: (HY+r*math.sin(math.radians(t)), CZ+r*math.cos(math.radians(t))); return prism([c(.022, a-h), c(.045, a-h), c(.0455, a), c(.045, a+h), c(.022, a+h)], "x", x0, x1)
def turned_half(p):                                                   # the outer half is the same part turned end for end about the upright line at the coupling's middle, then half round
    T = turned((.655, HY, CZ), Z, 180); U = turned((0, HY, CZ), X, 180); q = p.placed[0].moved(T).moved(U); return [q, kit.Placed(p, (-q.off[0], q.off[1], q.off[2]), kit._mm(((-1, 0, 0), (0, 1, 0), (0, 0, 1)), q.rot))]
HUB = [rod((.585, HY, CZ), X, .060, .045, m=28), *[jaw(a, 16, .645, .663) for a in (60, 180, 300)]]
HUBC = [rod((.57, HY, CZ), X, .12, .025, m=28), box(.575, .67, HY-.005, HY+.005, CZ+.02, CZ+.029), box(.58, .614, HY-.0015, HY+.0015, CZ-.05, CZ-.02), rod((.600, HY-.017, CZ-.036), neg(Y), .05, .0062)]
hubs = add("BP-458", "Coupling half", "couple", HUB, "three claws that push the star; two alike on each side", "on a key; its slit is pulled shut by one screw", "a push fit on the shaft", way=[(.30, 0, 0)], cut=HUBC, mirror="x", mat="dark")
key("couple", "couple", (.615, HY, CZ+.024), X, Z, [(.30, 0, 0)], "turns a coupling half with its shaft; goes in with it", "x"); k4 = P.pop(); P.insert(P.index(hubs), k4)
hs = screws("half", "couple", [(.600, HY-.017, CZ-.036)], Y, 6, .02, "shuts a coupling half on its shaft", [hubs], way=[(0, -.05, 0)])
star = add("BP-459", "Coupling star", "couple", [rod((.648, HY, CZ), X, .014, .0225, .0115, m=20), *[jaw(30+60*i, 12, .648, .662) for i in range(6)]], "rubber between the claws: soaks up jolts and lets the shafts stand 3 mm out of line; the side shaft's nose drops into its slot", "caught between both halves", "the inner half's claws", way=[(.20, 0, 0)], mirror="x", mat="ochre", made="rubber", cut=[box(.64, .67, HY-.0115, HY+.0115, CZ, CZ+.03)])

# ==== 8 side shafts, laid in from above, the outer half waiting on them ====
IN = [(0, -.35, .12), (0, 0, .12)]
side = add("BP-455", "Side shaft", "side", [rod((.646, HY, CZ), X, .021, .011, m=16), rod((.667, HY, CZ), X, 1.546, .025, m=24), rod((2.2125, HY, CZ), X, .097, .0175, m=24), rod((2.309, HY, CZ), X, .018, .012, m=16)], "carries the turn 1.6 m out to an arm", "a ball bearing in the end bracket, a coupling at the spine", "lies in the end bracket's open half, its nose in the star's slot", way=IN, cut=[box(.66, .715, HY-.005, HY+.005, CZ-.03, CZ-.02), box(2.24, 2.281, HY-.005, HY+.005, CZ+.0135, CZ+.03)], mirror="x", mat="steel", carry="two-hand")
add("B-35062", "Bearing 35×62", "side", [rod((2.213, HY, CZ), X, .014, .031, .0175, m=28)], "carries a side shaft's outer end", "pressed on the shaft, against its shoulder", "its tight fit", way=IN, mirror="x", mat="steel", carry="pocket", tool="mallet", ready="ground balls and rings, 62 mm, bought sealed")
BK = HX-math.sqrt(CONE**2-RP**2)
pin = add("BP-456", "Pinion", "side", [bevel(RP, NP, fr_pin(), None, lambda r, a, h: r-.0225), rod((BK-.004, HY, CZ), X, .010, .0345, m=24), rod((2.2275, HY, CZ), X, .006, .022, m=24), rod((2.232, HY, CZ), X, BK-2.232-.003, .036, m=24)], "16 teeth that drive the quarter's 48: three turns here are one of the arm", "on a key; a nut in its hollow end", "its close fit on the shaft", way=IN, mirror="x", mat="steel", cut=[rod((2.22, HY, CZ), X, .12, .0175, m=24), rod((2.3095, HY, CZ), X, .03, .0225), box(2.22, 2.285, HY-.005, HY+.005, CZ+.01, CZ+.0225)])
key("pinion", "side", (2.260, HY, CZ+.0175), X, Z, IN, "turns a pinion with its shaft", "x")
add("N-24@pinion", "Nut M24", "side", [hexa((2.3095, HY, CZ), X, .019, .036)], "holds a pinion", "M24 thread on the shaft", "its thread", way=IN, cut=[rod((2.30, HY, CZ), X, .04, .012, m=16)], mirror="x", mat="yellow", tool="torque wrench")
bcap = add("BP-457", "Bracket cap", "side", [rod((2.200, HY, CZ), X, .0295, .043, m=28), box(2.20, 2.2295, HY-.062, HY+.062, CZ, CZ+.016)], "shuts the end bracket over the bearing", "two screws", "lies on the bearing", way=[(0, 0, .12)], cut=[box(2.1, 2.3, -1.72, -1.52, 13.3, CZ), rod((2.19, HY, CZ), X, .06, .027, m=28), rod((2.2115, HY, CZ), X, .03, .031, m=28)], mirror="x", mat="green")
screws("bcap", "side", [(BX, HY+s*.0525, CZ+.016) for s in (1, -1)], neg(Z), 10, .025, "holds a bracket cap", [bcap, brk])
for q in (bcap,): q.cut += [box(2.19, 2.25, HY+s*.0525-.009, HY+s*.0525+.009, CZ+.016, CZ+.05) for s in (1, -1)]

LAY = [(.05, -.35, .12), (.05, 0, .12), (.05, 0, 0)]                     # pushed back on the shaft while that is laid in, then slid home
def outer(tag, src, name, job, joint, holds, way, **k):
    p = add(tag, name, "side", src.add, job, joint, holds, way=way, cut=src.cut, **k); p.placed = turned_half(p); return p
back = lambda way: [(-x, y, -z) for x, y, z in way]                     # the kit turns a way with its piece, and these lie turned end for end
outer("D-108040@outer", k4, KEY, "turns the outer coupling half; goes in with the shaft", "sits in two slots, half in each", "its tight fit in the shaft's slot", back(IN), mat="yellow", carry="pocket")
outer("BP-458@outer", hubs, "Coupling half", "the same part turned end for end: its claws close over the star's slot", "on a key; its slit is pulled shut by one screw", "a push fit on the shaft: put on first and pushed back, slid home once the shaft lies", back(LAY), mat="dark")
outer("H-06020@outer", hs, "Screw M6×20", "shuts an outer coupling half on its shaft", hs.joint, hs.holds, back([(0, -.05, 0)]), mat="yellow", carry="pocket", tool="torque wrench")

# ==== 9 dial and pointer, on the right end bracket ====
def fan(a0, a1, r0, r1, x0, x1, n): c = lambda r, t: (HY+r*math.sin(math.radians(t)), CZ+r*math.cos(math.radians(t))); s = (a1-a0)/n; return [prism([c(r0, a0+i*s), c(r1, a0+i*s), c(r1, a0+i*s+s), c(r0, a0+i*s+s)], "x", x0, x1) for i in range(n)]
SHUT = -172                                                           # the pointer, boosters shut: nearly straight down, behind; open is 144 degrees on, over the top rear
dial = add("BP-460", "Dial", "dial", [*fan(-190, -15, .070, .088, 2.174, 2.180, 12), box(2.174, 2.180, HY-.02, HY+.02, 13.24, 13.36)], "two notches show shut and open; faces whoever stands at the hand wheel", "two screws in the end bracket", "one hand", way=[(-.10, -.2, 0), (-.10, 0, 0)], mat="ivory", made="aluminium", cut=[*[rod((2.17, HY+.086*math.sin(math.radians(a)), CZ+.086*math.cos(math.radians(a))), X, .02, .006) for a in (SHUT, SHUT+3*SWING)]])
brk.add += [box(2.180, 2.196, HY-.02, HY+.02, 13.24, 13.33)]
brk.placed = [kit.Placed(brk, q.off, q.rot) for q in brk.placed]
screws("dial", "dial", [(2.174, HY, z) for z in (13.262, 13.300)], X, 6, .02, "holds the dial", [dial, brk], mirror="")
ptr = add("BP-461", "Pointer", "dial", [rod((2.150, HY, CZ), X, .018, .038, m=24), *[kit._put(g, turned((0, HY, CZ), X, -SHUT)) for g in (prism([(HY-.012, CZ+.03), (HY+.012, CZ+.03), (HY+.002, CZ+.082), (HY-.002, CZ+.082)], "x", 2.160, 2.168),)]], "turns with the side shaft: down is shut, up is open", "its slit is pulled shut by one screw", "a push fit on the shaft", way=[(-.03, 0, 0)], cut=[rod((2.14, HY, CZ), X, .04, .025, m=24), box(2.14, 2.17, HY-.0015, HY+.0015, CZ+.02, CZ+.05), rod((2.158, HY-.017, CZ+.031), neg(Y), .05, .0055)], mat="ochre")
screws("pointer", "dial", [(2.158, HY-.017, CZ+.031)], Y, 6, .02, "shuts the pointer on the shaft", [ptr], mirror="", way=[(0, -.05, 0)])

# ==== 10 oil and hood: closes last ====
gas = add("BP-462", "Case gasket", "hood", [box(-.195, .195, *BW, SPLIT-.002, SPLIT), box(-SW[1], SW[1], *FW, SPLIT-.002, SPLIT), *both(box(.155, .195, BW[0], -1.570, SPLIT-.002, SPLIT), box(.155, .163, -1.570, FW[1], SPLIT-.002, SPLIT))], "keeps the oil in at the split", "squeezed between case and hood", "lies on the case's edge", way=[(0, -.6, .165), (0, 0, .165)], cut=[rod((0, -1.725, WZ), Y, .18, .036, m=28)], mat="rubber", made="rubber", carry="pocket")
hood = add("BP-463", "Case hood", "hood", [box(-SW[1], SW[1], BW[0], FW[1], 13.775, 13.785), *walls(SPLIT, 13.776), *both(box(.163, .195, BW[0], -1.570, SPLIT, SPLIT+.010), box(.155, .21, -1.80, BW[0]+.004, 13.722, 13.758)), rod((.10, -1.665, 13.785), Z, .010, .016)], "shuts the worm in; oil goes in through its top, reached through the roof's big hole", "four screws down into the case, two into the webs", "sits on the gasket round the shaft", way=[(0, -.6, .168), (0, 0, .168)],
    cut=[rod((0, -1.565, WZ), Y, .02, .036, m=28), rod((0, -1.725, WZ), Y, .03, .036, m=28), rod((.10, -1.665, 13.77), Z, .03, .008)], carry="two-hand", mat="green")
screws("hoodear", "hood", [(.150, -1.78, 13.74)], X, 12, .06, "holds the hood to a web", [hood], way=[(-.065, 0, .3), (-.065, 0, 0)]); hood.cut += both(rod((.10, -1.78, 13.74), X, .054, .012))
screws("split", "hood", [(.180, y, SPLIT+.010) for y in (-1.675, -1.590)], neg(Z), 6, .02, "pulls hood and case together", [hood, gas, case], way=[(0, 0, .1)])
felt = add("BP-464", "Shaft felt", "hood", [rod((0, -1.715, WZ), Y, .008, .036, .022, m=28)], "a split ring that wipes the oil off the shaft", "gripped between hood and case", "its slit springs over the shaft", way=[(0, -.45, 0)], mat="cockpit", made="felt", carry="pocket")
plug = add("BP-465", "Oil plug", "hood", [hexa((.10, -1.665, 13.798), Z, .012, .024), rod((.10, -1.665, 13.773), Z, .026, .008)], "fills the case; a red line inside shows how high", "M16 thread", "its thread, turned in by hand", way=[(0, 0, .15)], mat="yellow", carry="pocket", tool="torque wrench")
add("OR-016", "Round seal Ø16", "hood", [rod((.10, -1.665, 13.795), Z, .003, .012, .008)], "seals the oil plug", "squeezed under its head", "lies on the hood", way=[(0, 0, .15)], mat="rubber", made="rubber", carry="pocket")
P.insert(P.index(plug), P.pop())

# ==== 11 hand wheel (bench), 12 onto the shaft ====
WYH = -2.68; O = (0, WYH, WZ)
def arc(a0, a1, r, t, n=7):
    c = lambda a: (r*math.sin(math.radians(a)), WYH, WZ+r*math.cos(math.radians(a))); s = (a1-a0)/n; return kit.pipe([c(a0+i*s) for i in range(n+1)], t, m=10)
whub = add("BP-466", "Wheel hub", "rim", [rod((0, -2.712, WZ), Y, .052, .050, m=28)], "takes the four spokes", "on a key, with one nut", "the bench", way=[(0, -.35, 0)], cut=[rod((0, -2.75, WZ), Y, .10, .0175, m=24), box(-.005, .005, -2.72, -2.65, WZ+.01, WZ+.0225)], mat="dark")
spoke = add("BP-467", "Spoke", "rim", [rod((0, WYH, WZ+.036), Z, .215, .010, r2=.012), box(-.030, .030, WYH+.004, WYH+.016, WZ+.246, WZ+.330)], "holds the rim; its flat end takes two rim pieces", "M20 thread in the hub, locked by the rim", "its thread, turned in by hand", way=[(0, 0, .12)], around=(4, O, Y, 90), mat="steel"); spoke.cut += [rod((0, WYH+.02, 13.0), Y, .01, .001)]
whub.cut += [kit._put(rod((0, WYH, WZ+.036), Z, .03, .0105), turned(O, Y, 90*i)) for i in range(4)]
seg = add("BP-468", "Rim quarter", "rim", [*arc(7, 83, .305, .018), *[box(*(sorted((s*.002, s*.036))), WYH-.006, WYH+.004, WZ+.286, WZ+.324) if s > 0 else box(.286, .324, WYH-.006, WYH+.004, WZ+.002, WZ+.036) for s in (1, -1)]], "a quarter of the rim; four alike", "one screw at each end into a spoke", "lies on two spokes' flat ends", way=[(0, -.12, 0)], around=(4, O, Y, 90), mat="yellow")
s1 = screws("rim2", "rim", [(.017, WYH-.006, WZ+.305), (.305, WYH-.006, WZ+.017)], Y, 6, .02, "holds a rim quarter to a spoke", [seg], mirror="", around=(4, O, Y, 90), way=[(0, -.12, 0)])
seg.cut = [rod((.017, WYH-.01, WZ+.305), Y, .03, .003), rod((.305, WYH-.01, WZ+.017), Y, .03, .003)]; spoke.cut += [rod((x, WYH, WZ+.305), Y, .03, .003) for x in (.017, -.017)]
R45 = (.305*math.sin(math.radians(45)), WZ+.305*math.cos(math.radians(45)))
knob = add("BP-469", "Grip", "on", [rod((R45[0], -2.752, R45[1]), Y, .050, .017, .0065, m=20)], "spins in your palm while you wind; twelve turns go quickly", "turns freely on its pin", "its pin", way=[(0, -.12, 0)], mat="ochre", made="hard plastic", carry="pocket")
gpin = add("BP-470", "Grip pin", "on", [rod((R45[0], -2.7585, R45[1]), Y, .006, .012), rod((R45[0], -2.753, R45[1]), Y, .080, .006)], "axle of the grip", "M12 thread in the rim", "its thread, turned in by hand", way=[(0, -.12, 0)], mat="yellow", carry="pocket", tool="torque wrench")
bore45 = rod((R45[0], -2.71, R45[1]), Y, .04, .0062)
seg.cut.append(bore45)
key("hand", "on", (0, -2.690, WZ+.0175), Y, Z, [(0, -.1, 0)], "turns the shaft with the hand wheel")
add("W-24", "Washer M24", "on", [rod((0, -2.716, WZ), Y, .004, .022, .012)], "spreads the nut's pull over the hub", "under the nut", "the shaft through it", way=[(0, -.1, 0)], mat="steel", carry="pocket")
add("N-24@hand", "Nut M24", "on", [hexa((0, -2.735, WZ), Y, .019, .036)], "holds the hand wheel", "M24 thread on the shaft", "its thread", way=[(0, -.1, 0)], cut=[rod((0, -2.74, WZ), Y, .03, .012, m=16)], mat="yellow", carry="pocket", tool="torque wrench")

R = "rig"
pages = [
    Page("case", "Gear case", "slide in", R, "Bolt the gear case between the webs first.", "a green trough goes in from behind and stops at the spine's front", []),
    Page("wheel", "Worm wheel", "bolts", "bench", "Screw the bronze rim to its hub first.", "a gold ring of teeth with a hollow face", []),
    Page("middle", "Middle shaft", "push in", R, "Push the middle shaft through the worm wheel first.", "hold the wheel in the trough and push the shaft in from the side: it comes out on the other side of the spine", ["wheel", "case"]),
    Page("worm", "Worm", "wind in", R, "Wind the worm into the case first.", "a steel drum with one long thread; turn it and it pulls itself forward over the gold teeth", extra=8),
    Page("bridge", "Bearing bridge", "nut", R, "Bolt the bearing bridge behind the worm first.", "two bearings, back to back; from here the shaft turns but no longer slides"),
    Page("ends", "Arm gears", "bolts", R, "Screw the toothed quarters to both arms first.", "out at each arm: a small bracket on the lower beam, seven teeth round the hinge", []),
    Page("couple", "Couplings", "push on", R, "Put a coupling half and a star on both ends of the middle shaft first.", "claws and an ochre star on each end of the shaft; the star's slot looks up and waits", ["bridge"], extra=6),
    Page("side", "Side shafts", "lay in", R, "Lay both side shafts into their brackets first.", "the shaft's nose drops into the star, its pinion settles into the quarter's teeth, a cap shuts over the bearing. Slide the outer claws home: five metres of shaft become one", ["couple", "ends"], extra=6),
    Page("dial", "Dial, and a first turn", "turn", R, "Set the pointer to the lower notch first.", "turn the bare shaft one round by hand: the worm turns once, the gold wheel moves one tooth, both arms 4°", extra=20),
    Page("hood", "Oil and hood", "seal", R, "Shut the gear case and fill it with oil first.", "gasket, felt and hood close over the worm; four screws squeeze it tight, then oil", extra=10),
    Page("rim", "Hand wheel", "screw in", "bench", "Build the hand wheel's rim first.", "four spokes, four quarters: a ring as wide as your shoulders", []),
    Page("on", "Hand wheel on", "nut", R, "Fit the spine's rear cover first, then the hand wheel.", "after the rear cover. Wind it twelve turns: five metres of machine open like a gate", ["hood", "rim"], extra=30),
]
S = "BP-455"
fits = [("BP-449", "BP-442", "meshing teeth; own check"), ("BP-456", "BP-454", "meshing teeth; own check"), ("B-35062", S, "press fit on the bench; both go in as one"), ("BP-456", S, "pushed on at the bench"), ("D-108040@pinion", S, "tight key, fitted at the bench"), ("D-108040@pinion", "BP-456", "tight key, fitted at the bench"),
        ("N-24@pinion", S, "thread, fitted at the bench"), ("N-24@pinion", "BP-456", "sits in the pinion's hollow end"), ("BP-447", "BP-445", "lip squeezed on the shaft"), ("BP-464", "BP-448", "felt, slit, sprung over the shaft"), ("R-44", "BP-448", "spring ring opens to pass"), ("R-50", "BP-445", "spring ring opens to pass"), ("BP-464", "BP-444", "felt squeezed"), ("BP-464", "BP-463", "felt squeezed"),
        ("BP-446", "BP-445", "ring opens to pass over the shaft"), ("BP-470", "BP-468", "thread in the rim"), ("BP-443", "BP-448", "running fit"), ("BP-446", "D-108040@wheel", "slides over the key"), ("BP-448", "BP-445", ""), ("BP-458@outer", S, "on the shaft since the bench, slid along it"), ("BP-458@outer", "D-108040@outer", "slides over its key"), ("D-108040@outer", S, "tight key, fitted at the bench")]
fits = [f for f in fits if f[2]]+[(a, b, "joined on the bench; they go in as one") for a, b in (("BP-449", "BP-448"), ("D-108040@worm", "BP-448"), ("D-108040@worm", "BP-449"), ("R-44", "BP-449"), ("D-108040@wheel", "BP-445"))]
spread = {"BP-441": (-.55, 0, .75), "BP-442": (-.85, 0, .75), "H-06020@rim": (-.28, 0, .75), "BP-443": (0, 1.2, .62), "BP-444": (0, 0, -.25), "H-12060@ear": (.12, 0, -.25), "BP-445": (0, 0, -.58), "D-108040@wheel": (-.16, 0, -.48), "BP-446": (.30, 0, -.42), "H-06020@clamp": (.30, 0, -.50), "BP-447": (.40, 0, -.42), "B-50090": (.53, 0, -.42), "R-50": (.68, 0, -.42),
          "BP-448": (0, 0, .28), "BP-449": (0, .75, .28), "D-108040@worm": (0, .38, .45), "R-44": (0, .28, .28), "BP-450": (0, -.75, .28), "H-12060@bridge": (.16, -.75, .28), "B-40080": (0, -1.0, .28), "N-36": (0, -1.18, .28), "BP-451": (0, -1.30, .28), "H-06020@cap": (0, -1.40, .28)}
end = (-.95, 0, -.95); up = lambda x, z: (end[0]+x, 0, end[2]+z)
spread |= {"BP-452": up(-.18, .05), "H-12030@foot": up(-.18, .22), "BP-453": up(.14, .02), "H-10025@shoe": up(.14, .10), "BP-454": up(.14, .18), "H-06020@quarter": up(.14, .26), S: up(-.05, -.42), "B-35062": up(.10, -.42), "BP-456": up(.17, -.42), "D-108040@pinion": up(.09, -.33), "N-24@pinion": up(.28, -.42), "BP-457": up(-.18, .20), "H-10025@bcap": up(-.18, .32),
           "BP-458": (.45, 0, -.24), "D-108040@couple": (.45, 0, -.14), "H-06020@half": (.45, -.12, -.24), "BP-459": (.45, 0, -.02), "BP-458@outer": (-.52, 0, .42), "D-108040@outer": (-.52, 0, .52), "H-06020@outer": (-.52, -.12, .42), "BP-460": up(-.52, .10), "H-06020@dial": up(-.62, .10), "BP-461": up(-.72, .02), "H-06020@pointer": up(-.72, .12),
           "BP-462": (0, 0, .52), "BP-463": (0, 0, .75), "H-12060@hoodear": (.14, 0, .75), "H-06020@split": (.12, 0, .85), "BP-464": (0, -.30, .60), "BP-465": (0, 0, 1.02), "OR-016": (0, 0, .94), "BP-466": (0, -1.5, .30), "BP-467": (0, -1.5, .42), "BP-468": (0, -1.95, .30), "H-06020@rim2": (0, -2.1, .30), "BP-469": (0, -2.25, .30), "BP-470": (0, -2.45, .30), "D-108040@hand": (0, -2.1, .30), "W-24": (0, -2.3, .30), "N-24@hand": (0, -2.45, .30)}
for p in P: p.apart = spread.get(p.pn, p.apart)
spoke.apart = (0, -1.5, .12+.30)
o = [p for p in P if p.pn in ("BP-452", "H-12030@foot")]
for p in o: P.remove(p); P.append(p)             # the arm's gear first, then the bracket beside it
kit.HANDED_ALSO |= {"BP-458"}                                                   # the clamp screw of all four must be reached from behind, so left halves are mirrored ones
SUB = Sub("gears", "Booster drive: hand wheel, worm and arm gears", (441, 479), (-2.70, 2.70, -2.7605, -1.50, 12.96, 13.956), pages, P, fits=fits, view=(205, 22), units=1, borne={"BP-452", "BP-453"})      # borne: they stand on the spine's lower beam and the arm's flange
ARMGEAR = {"BP-453", "BP-454", "H-10025@shoe", "H-06020@quarter"}     # what swings with the arms, screws too

# ==== this drive's own checks ====
def sleeve(s=1): return [kit._Wall(flip(s, g), "the arm's sleeve") for g in (rod((HX, HY, 13.04), Z, .56, .11, m=28), rod((HX, HY, 13.30), Z, .0295, .135, m=28))]
def get(sub, pn): return next(p for p in sub.pieces if p.pn == pn).placed
def past_spine(sub, order=None, move=None, out=()):
    """Every piece along its way in against the spine's own pieces; the rear cover only counts on pages named in `out`. Threads and seats meant to bite are left out by name."""
    import spine
    late = {"cover"}; lid = {"BP-358"}; bad = []; walls = [(q, pg.id) for pg in spine.SUB.pages for p in spine.SUB.on(pg) for q in p.placed if p.pn not in lid]
    for pg in sub.pages:
        for p in sub.on(pg):
            for q in p.placed:
                hit = set()
                for o in [*kit._steps([q.turn(w) for w in p.way]), (0, 0, 0)]:
                    for b, where in walls:
                        if (where in late and pg.id not in out) or b.key in hit or (kit.short(p.pn), b.key) in SEATS: continue
                        v = kit.meet(q, b, o, 300)
                        if v: hit.add(b.key); bad.append(f"{q.key} {p.name} meets the spine's {b.key} {b.piece.name} by {v*1000:.0f} mm at {[round(t, 2) for t in o]}")
    return bad
SEATS = {("BP-443", "BP-334"), ("B-50090", "BP-332"), ("H-12030", "BP-324")}   # pressed or screwed into the spine; the M12 threads in the eyes are promised by spine.md, not drawn
def shaft_turn(sw): return 3*sw
def own():
    bad = past_spine(SUB, out={"on"}); near = {}
    tol, kit.TOL = kit.TOL, .0003
    rimq, wq, qr, pr = get(SUB, "BP-442")[0], get(SUB, "BP-449")[0], get(SUB, "BP-454"), get(SUB, "BP-456")
    def pair(sw, da=0, dw=0, s=0):                                    # overlap of both pairs at a swing; da, dw: turn one of them a little too far
        T = turned((0, HY, CZ), X, SX*3*sw); g = pr[s].moved(T); a = qr[s].moved(turned((HX*(1, -1)[s], HY, 0), Z, (1, -1)[s]*(sw+da))); w = wq.moved(turned((0, 0, WZ), Y, SWM*(3*sw*NW+dw)))
        return kit.meet(a, g, budget=5000), kit.meet(rimq.moved(T), w, budget=5000)
    for sw in range(0, SWING+1, 2):
        for s in (0, 1):
            b, w = pair(sw, s=s)
            if b or w: bad.append(f"teeth cut into each other at {sw} degrees, {'left' if s else 'right'}: bevel {b*1000:.1f}, worm {w*1000:.1f} mm")
        if sw % 6 == 0:
            for d in (1, -1):
                if not pair(sw, da=1.0*d)[0]: bad.append(f"bevel teeth don't hold at {sw}")
                if not pair(sw, dw=60*d)[1]: bad.append(f"worm teeth don't hold at {sw}")
    kit.TOL = tol
    still = [q for p in P if p.pn not in ARMGEAR and p.page != "on" for q in p.placed if abs(q.lo[0]) > 2 or abs(q.hi[0]) > 2]
    for sw in range(0, SWING+1, 6):
        for q in [q for p in P if p.pn in ARMGEAR for q in p.placed]:
            s = 1 if q.lo[0] > 0 else -1; g = q.moved(turned((s*HX, HY, 0), Z, s*sw))
            for b in still:
                if (q.key, b.key) == ("BP-454", "BP-456"): continue
                if kit.meet(g, b): bad.append(f"{q.key} meets {b.key} at {sw} degrees")
            import spine
            for b in [b for p in spine.SUB.pieces for b in p.placed]:
                if kit.meet(g, b): bad.append(f"{q.key} meets the spine's {b.key} at {sw} degrees")
    for q in [q for p in P for q in p.placed]:
        for w in sleeve(1)+sleeve(-1):
            if q.key not in ("H-10025@shoe",):
                for o in [*kit._steps([q.turn(v) for v in q.piece.way]), (0, 0, 0)] if q.key != "BP-445" else [(0, 0, 0)]:
                    if kit.meet(q, w, o): bad.append(f"{q.key} meets the arm's sleeve at {[round(v, 2) for v in o]}"); break
    turning = [("cross shaft", {"BP-441", "BP-442", "H-06020@rim", "BP-446", "H-06020@clamp", "BP-458", "H-06020@half", "BP-458@outer", "H-06020@outer", "BP-459", "BP-461", "H-06020@pointer", "N-24@pinion", "BP-456"}, lambda t: turned((0, HY, CZ), X, SX*144*t), {"BP-445", S, "D-108040@wheel", "D-108040@couple", "D-108040@outer", "D-108040@pinion", "R-50"}),
               ("worm shaft", {"BP-449", "R-44", "N-36", "BP-466", "BP-467", "BP-468", "BP-469", "BP-470", "H-06020@rim2"}, lambda t: turned((0, 0, WZ), Y, 90*t), {"BP-448", "D-108040@worm", "D-108040@hand", "W-24", "N-24@hand"})]
    for name, mine, f, skip in turning:
        rest = [q for p in P if p.pn not in mine | skip | {"BP-454"} for q in p.placed]
        for i in range(13):
            for q in [q for p in P if p.pn in mine for q in p.placed]:
                g = q.moved(f(i/12))
                for b in rest:
                    if frozenset((q.key, b.key)) not in {frozenset(x[:2]) for x in fits} and kit.meet(g, b, budget=300): bad.append(f"{name}: {q.key} runs into {b.key}")
    if max(q.hi[1] for p in P for q in p.placed) > -1.50: bad.append("something stands in the chest's zone")
    bad = list(dict.fromkeys(bad)); print(*(f"  FAIL own {b}" for b in bad), sep="\n") if bad else print("  Own checks pass: both gear pairs every 2 degrees of 0..48, left and right; turning parts clear; every way in past the spine; sleeves and chest zone clear."); return bad
SX, SWM = -1, -1                                                      # which way the cross shaft and the worm turn to open the right arm anticlockwise

def numbers():
    """Hand force. Boosters 2.5 t, 0.9 m from the post; greased bronze .08, oiled steel on bronze .06 (.05 to .10)."""
    W, mu, mw = 2500*9.81, .08, .06; side = W*.9/1.10; T = mu*(W*.095+2*side*.08); shaftT = 2*T/3/.95; F = shaftT/RW; lam = math.atan(LEAD/(2*math.pi*RS)); tw = F*RS*math.tan(lam+math.atan(mw))+F*.03*.004; twb = F*RS*math.tan(lam+math.atan(.10))
    print(f"arm: {T:.0f} Nm each; cross shaft {shaftT:.0f} Nm; worm push {F/1000:.1f} kN; climb {LEAD*1000:.1f} mm a turn, {math.degrees(lam):.2f} deg; hand wheel {tw:.0f} Nm = {tw/.305:.0f} N at the rim ({twb/.305:.0f} N if badly oiled)")
    print(f"wheel:arm {NW*3}:1, {360/NW/3:.1f} deg a turn, {SWING*3*NW/360:.0f} turns; the load turns the worm only under a friction of {math.tan(lam):.3f}; oiled is .05 or more ({.05/math.tan(lam):.1f} times); efficiency {math.tan(lam)/math.tan(lam+math.atan(mw))*100:.0f} %")
    print(f"tooth stress: bevel {T/.127/(CONE*(1-S0)*M2*.94*.30)/1e6:.0f} MPa, worm wheel {F/2/(2*RIMW*M1*.38)/1e6:.0f} MPa with two teeth sharing; side shaft {16*T/3/.95/(math.pi*.035**3)/1e6:.0f} MPa; twist over 5 m {math.degrees(T/3/.95*1.6/(80e9*math.pi*.05**4/32))/3:.2f} deg at an arm; 3 mm off line is {math.degrees(.003/1.56):.2f} deg at a coupling")

# ==== pictures ====
def only(sub, test):
    s = copy.copy(sub); s.pieces = []
    for p in sub.pieces:
        c = copy.copy(p); c.placed = [copy.copy(q) for q in p.placed if test(q)]
        for q in c.placed: q.piece = c
        if c.placed: s.pieces.append(c)
    return s
def pale(test, k):                                                    # the spine as a ghost
    import spine
    return [(f[0], kit.COL["ghost"], *f[2:]) for p in spine.SUB.pieces for q in p.placed if test(q) for f in q.faces()]
def pictures():
    from PIL import Image, ImageDraw
    here = kit.HERE; tmp = os.path.join(here, "gears-%s.tmp.jpg")
    kit.draw(only(SUB, lambda q: q.lo[0] > -.75 and not (q.piece.pn in () )), os.path.join(here, "gears-apart.jpg"), size=(1900, 1500), fit=.64, title="Booster drive, apart. The left end is the same as the right and not shown; counts are of what you see")
    middle = {p.pn for p in P if p.pn not in ("BP-444", "H-12060@ear") and p.page in ("wheel", "case", "middle", "worm", "bridge", "couple", "rim", "on")}; ends = {p.pn for p in P if p.page in ("ends", "side", "dial")}-{S}
    a, b, c = tmp % "a", tmp % "b", tmp % "c"
    kit.draw(SUB, a, 0, names=False, size=(1700, 480), title="Booster drive: from arm to arm, 4.7 m", fit=.94)
    kit.draw(SUB, b, 0, only=middle, names={"BP-449", "BP-442", "BP-448", "BP-450", "BP-441", "BP-458", "BP-459", "BP-468", "BP-469", "BP-445"}, size=(960, 700), title="In the spine, gear case left out", view=(215, 24), fit=.47)
    kit.draw(only(SUB, lambda q: q.lo[0] > 1.9), c, 0, only=ends, names={"BP-452", "BP-456", "BP-454", "BP-453", "BP-460", "BP-461", "BP-457"}, size=(740, 700), title="At the right arm", view=(228, 32), fit=.33)
    im = Image.new("RGB", (1700, 1180), kit.PAPER)
    for f, at in ((a, (0, 0)), (b, (0, 480)), (c, (960, 480))): im.paste(Image.open(f), at); os.remove(f)
    im.save(os.path.join(here, "gears-together.jpg"), quality=88)
if __name__ == "__main__":
    if "numbers" in sys.argv: numbers(); sys.exit()
    turn = kit._turn(); bad = kit.check(SUB); kit.table(SUB); bad += own()
    if "draw" in sys.argv: pictures()
    print("All checks pass." if not bad else f"{len(bad)} faults"); sys.exit(bool(bad))
