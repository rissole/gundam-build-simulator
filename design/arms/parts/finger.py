#!/usr/bin/env python3
"""A finger of the hand: three segments, and in each a small motor, a pair of gears and a worm that climbs round a dark steel quadrant. Page: finger.md. Run: see kit.py.

Written in the finger's own axes and put in its place by `lay`: x = h, towards the back of the finger; y = f, across it; z = s, along it from the first hinge.
The hinge line is (t 6.60, e +0.06). thumb.py and palm.py use the pieces and `pose` from here."""
import math, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, prism, rod, hexa, Shape, Piece, Page, Sub, turned, meet

LONG, SHORT, L2, L3 = .52, .52*.94, .40, .28
FIST = (66, 88, 84)
ROW = (-.42, -.14, .14, .42)                                          # the four fingers across the palm; the outer two are SHORT
H, F, S = (1, 0, 0), (0, 1, 0), (0, 0, 1); neg = lambda d: tuple(-v for v in d)
RR, EAR, TINE = .085, (.070, .0995), (.104, .132)                     # every knuckle: radius of its ears, the inner ears, the outer ones
M, NQ, RQ, RW = .0036, 28, .0504, .0216; WS = RQ+RW; LEAD = math.pi*M  # quadrant and worm: tooth size, teeth of a full wheel, pitch radii, worm's place, one turn's climb
MS, NP, NG = .002, 18, 44; MOT = WS+MS*(NP+NG)/2                       # motor's gears and the motor's place
PLY = (.0605, .0755)                                                   # upper drive plate; the lower one is the same piece turned over
T20, C20 = math.tan(math.radians(20)), math.cos(math.radians(20))

def spur(m, n, h0, h1, c, turn=0, play=.00015):
    """Straight teeth about an axis along h at (f, s) = c."""
    rp = m*n/2; a, b, w = rp-1.25*m, rp+m, 2*math.pi/n
    def depth(p):
        y, z = p[1]-c[0], p[2]-c[1]; r = math.hypot(y, z); u = ((math.atan2(y, z)-turn+w/2) % w-w/2)*rp
        return min(p[0]-h0, h1-p[0], max(a-r, min(b-r, (math.pi*m/4-play-(r-rp)*T20-abs(u))*C20)))
    at = lambda r, q, h: (h, c[0]+r*math.sin(q), c[1]+r*math.cos(q)); fs = []
    for i in range(n):
        q = turn+i*w; k = [(a, -w/2), (a, -w*.36), (b, -w*.13), (b, w*.13), (a, w*.36), (a, w/2)]
        fs += [[at(r, q+x, h0), at(R, q+X, h0), at(R, q+X, h1), at(r, q+x, h1)] for (r, x), (R, X) in zip(k, k[1:])]
        fs += [[(h, *c)]+[at(r, q+x, h) for r, x in k] for h in (h0, h1)]
    return Shape((h0, c[0]-b, c[1]-b), (h1, c[0]+b, c[1]+b), depth, fs)
def quadrant(a0=-118, a1=27, w=.014):
    """The toothed part of the quadrant: the whole teeth between two angles from +s towards +h, in degrees. A gap faces the worm at 0."""
    lo, hi, st = RQ-1.25*M, RQ+M, 2*math.pi/NQ; skew = LEAD/(2*math.pi*RW)
    teeth = [(i+.5)*st for i in range(-10, 3) if math.radians(a0)+st*.4 < (i+.5)*st < math.radians(a1)-st*.4]; first, last = teeth[0]-st/2, teeth[-1]+st/2
    def depth(p):
        r = math.hypot(p[0], p[2]); u = ((math.atan2(p[0], p[2])-skew*p[1]/RQ) % st-st/2)*RQ
        # The sector stops where its last whole teeth do, and its two end walls lean with the teeth.
        e0, e1 = (side*(math.cos(a+skew*p[1]/RQ)*p[0]-math.sin(a+skew*p[1]/RQ)*p[2]) for a, side in ((first, 1), (last, -1)))
        return min(w-abs(p[1]), e0, e1, max(lo-r, min(hi-r, (math.pi*M/4-.0002-(r-RQ)*T20-abs(u))*C20)))
    fs = []; at = lambda r, q, f: (r*math.sin(q+skew*f/RQ), f, r*math.cos(q+skew*f/RQ))
    for q in teeth:
        k = [(lo, -st/2), (lo, -st*.38), (hi, -st*.13), (hi, st*.13), (lo, st*.38), (lo, st/2)]
        fs += [[at(r, q+x, -w), at(R, q+X, -w), at(R, q+X, w), at(r, q+x, w)] for (r, x), (R, X) in zip(k, k[1:])]+[[(0, f, 0)]+[at(r, q+x, f) for r, x in k] for f in (-w, w)]
    # The two radial walls where the toothed sector stops.
    fs += [[(0, -w, 0), (0, w, 0), at(lo, q, w), at(lo, q, -w)] for q in (first, last)]
    return Shape((-hi, -w, -hi), (hi, w, hi), depth, fs)
def thread(half=.040):
    lo, hi = RW-1.25*M, RW+M
    def depth(p):
        y, z = p[1], WS-p[2]; r = math.hypot(y, z); u = (p[0]-LEAD*math.atan2(y, z)/(2*math.pi)+LEAD/2) % LEAD-LEAD/2
        return min(half-abs(p[0]), max(lo-r, min(hi-r, (LEAD/4-.0002-(r-RW)*T20-abs(u))*C20)))
    n, fs = 16, []; k = [(lo, -LEAD/2), (lo, -LEAD*.38), (hi, -LEAD*.13), (hi, LEAD*.13), (lo, LEAD*.38), (lo, LEAD/2)]
    at = lambda r, i, h: (h+LEAD*i/n, r*math.sin(2*math.pi*i/n), WS-r*math.cos(2*math.pi*i/n))
    def clip(q, side):                                                # keep what lies within half on that side
        out = []
        for a, b in zip(q[-1:]+q[:-1], q):
            u, v = half-side*a[0], half-side*b[0]
            if (u >= 0) != (v >= 0): out.append((side*half, *(a[j]+(b[j]-a[j])*u/(u-v) for j in (1, 2))))
            if v >= 0: out.append(b)
        return out
    for i in range(int(-half/LEAD*n)-n, int(half/LEAD*n)+n):
        for (r, x), (R, X) in zip(k, k[1:]):
            q = clip(clip([at(r, i, x), at(R, i, X), at(R, i+1, X), at(r, i+1, x)], -1), 1)
            if len({tuple(round(c, 6) for c in p) for p in q}) > 2: fs.append(q)
    for end in (-half, half):                                         # a flat face shuts each cut: its corners in order round the axis
        cut = {tuple(round(c, 6) for c in p): p for q in fs for p in q if p[0] == end}
        fs.append(sorted(cut.values(), key=lambda p: math.atan2(p[1], WS-p[2])))
    return Shape((-half, -hi, WS-hi), (half, hi, WS+hi), depth, fs)
def open_solids(pieces):
    """Every edge of a solid or a hole belongs to two faces, or no modelling tool takes it."""
    found = []
    for p in pieces:
        for s in p.add+p.cut:
            edges = Counter()
            for f in s.faces:
                q = [tuple(round(c, 6) for c in v) for v in (f[1] if f[0] == "soft" else f)]
                edges.update(frozenset(e) for e in zip(q, q[1:]+q[:1]) if e[0] != e[1])
            if bad := sum(c != 2 for c in edges.values()): found.append(f"{p.pn} has an open solid: {bad} edges without two faces")
    return found
def disc(s, r, f0, f1): return rod((0, f0, s), F, f1-f0, r, m=28)
def way(*w): return [(w[0], w[1], -w[2])]                              # an offset in the finger's axes
def lay(shapes, o=(.06, 0, 0), z=6.60): return kit._put(shapes, (((1, 0, 0), (0, 1, 0), (0, 0, -1)), (o[0], o[1], -z-o[2])))
OVER = ((1, 0, 0), (0, -1, 0), (0, 0, 1))                              # the same piece on the finger's other side

def cheek(n, L):
    """One side of a segment, at +f. Its upper and lower halves are alike, so the other side is the same piece turned over."""
    e0, e1 = EAR; t0, t1 = TINE
    a = [disc(0, RR, e0, e1), box(-RR, RR, e0, e1, 0, .10), box(-.10, .10, e0, t1, .093, .20)]; c = [disc(0, .022, e0-.01, e1+.01)]
    if L: a += [box(-.10, .10, t0, t1, .19, L-.107), box(-RR, RR, t0, t1, L-.108, L), disc(L, RR, t0, t1)]; c += [disc(L, .0162, t0-.01, t1+.01), disc(L, .0265, .1240, t1+.01), box(-.061, .061, t0-.01, .1125, L-.1435, L-.1265)]
    for k in (-1, 1):
        lo, hi = sorted((k*PLY[0], k*PLY[1])); c += [box(lo-.0004, hi+.0004, e0-.01, .0805, .1495, .1905)]                       # the drive plates' tongues
        c += [rod((k*.068, .0962, .178), F, .05, .0070), rod((k*.068, .06, .178), F, .05, .0041), rod((k*.0605, .1005, .146), (k, 0, 0), .05, .0050)]
    if L: c += [rod((0, .1240, L-.135), F, .05, .0070), rod((0, .10, L-.135), F, .05, .0041)]
    if n == 1: c += [rod((0, .10, s), F, .05, .026) for s in (.243, .311)]
    if n == 0: c += [rod((0, .10, s), F, .05, .020) for s in (.238, .290)]+[box(-.020, .020, .10, .15, .238, .290)]
    return a, c

def works(P, i, o, F0=.14, x0=.06, z=6.60, pg=("plates", "motors", "worms")):
    """The drive of joint i (1, 2, 3), its hinge at o along the digit: the same in every segment of fingers and thumb."""
    at = lambda sh: lay(sh, (x0, F0, o), z)
    def add(pn, name, g, a, *r, b="", cut=(), w=(0, 0, 0), app=(0, 0, 0), **kw): P.append(Piece(f"{pn}@{i}{b}", name, pg[g], at(a), *r, cut=at(cut), way=way(*w), apart=way(*app)[0], **kw))
    plate = [box(*PLY, -.0692, .0692, .045, .195), box(*PLY, -.0795, .0795, .150, .190)]
    holes = [rod((.05, 0, WS), H, .04, .0140), rod((.05, 0, MOT), H, .04, .0152), rod((.05, -.032, WS), H, .04, .0080)]+[rod((.068, .04*v, .178), (0, v, 0), .06, .0040) for v in (1, -1)]
    flip = lambda sh: kit._put(sh, (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0, 0, 0)))
    bush = [rod((.0585, 0, WS), H, .017, .0140, .0101), rod((.0565, 0, WS), H, .0039, .0190, .0101)]
    small = dict(carry="pocket")
    add("AR-541", "Drive plate", 0, plate, "Carries worm, motor and sensor", "its tongues stand in the cheeks, two screws", "lies on the bench", w=(.25, 0, 0), cut=holes, mat="dark", made="aluminium", app=(.20, 0, 0), **small)
    add("AR-542", "Worm bush", 0, bush, "The worm turns in it; its collar takes the push", "press fit", "its tight fit", w=(-.12, 0, 0), mat="brass", made="bronze", tool="mallet", app=(.15, 0, 0), **small)
    add("AR-543", "Turn sensor", 0, [rod((.046, -.032, WS), H, .029, .0079), rod((.040, -.032, WS), H, .0195, .0095)], "Counts the gear's holes as they pass", "press fit", "its tight fit", w=(-.1, 0, 0), mat="green", made="plastic, sealed", ready="a coil cast in plastic", app=(.17, -.07, 0), **small)
    add("AR-544", "Finger motor", 1, [rod((-.030, 0, MOT), H, .0900, .0280), rod((.0595, 0, MOT), H, .0165, .0150), rod((.07, 0, MOT), H, .0220, .0050), box(-.022, .004, .024, .0345, MOT-.012, MOT+.012)], "Bends the joint", "two lugs, a quarter turn", "the quarter turn", w=(-.16, 0, 0), mat="dark", made="steel, sealed", ready="wound, geared down and sealed by its maker", app=(.02, 0, .13), **small)
    add("AR-545", "Worm", 2, [thread(), rod((-.0750, 0, WS), H, .1530, .0100), hexa((.077, 0, WS), H, .035, .016)], "Climbs round the quadrant; nothing can push it back", "runs between two bush collars", "a hand under it", w=(-.2, 0, 0), cut=[rod((.0908, 0, WS), H, .0016, .02, .0078)], app=(.01, 0, 0), **small)
    add("AR-542", "Worm bush", 2, flip(bush), "The worm's other end turns in it", "press fit", "its tight fit", b="b", w=(-.25, 0, 0), mat="brass", made="bronze", tool="mallet", app=(-.12, 0, 0), **small)
    add("AR-541", "Drive plate", 2, flip(plate), "The same plate below, turned over", "its tongues stand in the cheeks, two screws", "the worm stands in its bush", b="b", w=(-.25, 0, 0), cut=flip(holes), mat="dark", made="aluminium", app=(-.16, 0, 0), **small)
    add("AR-546", "Motor gear", 2, [spur(MS, NP, .079, .090, (0, MOT), 0)], "The motor's small gear", "pressed on the motor's shaft", "its tight fit", w=(.1, 0, 0), cut=[rod((.07, 0, MOT), H, .04, .0050)], tool="mallet", app=(.13, 0, .06), **small)
    add("AR-547", "Worm gear", 2, [spur(MS, NG, .079, .090, (0, WS), math.pi/NG)], "Turns the worm; six holes for the sensor", "sits on the worm's hexagon", "the hexagon", w=(.1, 0, 0), cut=[hexa((.07, 0, WS), H, .04, .0163)]+[rod((.07, .032*math.sin(j*math.pi/3-math.pi/2), WS+.032*math.cos(j*math.pi/3-math.pi/2)), H, .04, .006) for j in range(6)], mat="brass", made="brass", app=(.12, 0, 0), **small)
    add("AR-567", "Spring ring Ø16", 2, [rod((.0910, 0, WS), H, .0012, .0130, .0079)], "Keeps the gear on", "snaps in its groove", "its groove", w=(.08, 0, 0), made="spring steel", app=(.15, 0, 0), **small)
def quad(P, i, pg, o, F0=.14, x0=.06, z=6.60, w=(0, 0, .15), app=(0, 0, -.02)):
    at = lambda sh: lay(sh, (x0, F0, o), z)
    a = [quadrant(), disc(0, .030, -.014, .014), box(-.028, .028, -.014, .014, -.107, 0), box(-.055, .055, -.030, .030, -.1195, -.1060)]
    c = [disc(0, .0165, -.02, .02)]+[rod((k*.042, 0, -.13), S, .03, .0051) for k in (-1, 1)]
    P.append(Piece(f"AR-548@{i}", "Dark quadrant", pg, at(a), "The next segment's worm climbs round it", "two screws, the hinge pin through it", "two screws, started by hand", cut=at(c), way=way(*w), mat="dark", made="steel", apart=way(*app)[0]))
    P.append(Piece(f"H-10030@{i}", "Screw M10×30", pg, at([rod((.042, 0, -.106), neg(S), .030, .005, m=10), rod((.042, 0, -.106), S, .010, .0075, m=12)]), "Holds the quadrant to its seat", "M10 thread", "its thread, turned in by hand", at=((0, 0, 0), (-.084, 0, 0)), way=way(0, 0, .029), tool="torque wrench", mat="yellow", carry="pocket", apart=way(app[0], .10, app[2])[0]))
SEAT = [rod((k*.042, 0, -.146), S, .045, .005) for k in (-1, 1)]+[rod((.024, .045, -.40), S, .40, .0110)]      # in the piece behind it: two threads, the lead's way
def grommet(P, i, pg, o, F0=.14, x0=.06, z=6.60, app=(0, .12, -.05)): P.append(Piece(f"AR-549@{i}", "Lead ring", pg, lay([rod((.024, .045, -.150), S, .030, .0110, .0062)], (x0, F0, o), z), "Keeps the lead off the metal", "squeezed into its hole", "its tight fit", way=way(0, 0, .04), mat="rubber", made="rubber", carry="pocket", apart=way(*app)[0]))
def hinge(P, i, pg, o, F0=.14, x0=.06, z=6.60):
    at = lambda sh: lay(sh, (x0, F0, o), z)
    P.append(Piece(f"AR-556@{i}", "Hinge pin", pg, at([disc(0, .0160, -.1250, .1305), disc(0, .0220, -.1310, -.1245)]), "The knuckle's axle", "its head on one side, a spring ring on the other", "its head", cut=at([rod((0, .1255, 0), F, .0017, .03, .0146)]), way=way(0, -.32, 0), carry="pocket", apart=(0, -.46, 0)))
    P.append(Piece(f"R-32@{i}", "Spring ring Ø32", pg, at([rod((0, .1257, 0), F, .0014, .0220, .0147)]), "Keeps the pin in", "snaps in its groove", "its groove", way=way(0, .06, 0), made="spring steel", carry="pocket", apart=(0, .52, 0)))
def bridge(P, i, pg, o, F0=.14, x0=.06, z=6.60):
    br = [box(-.075, .075, -.1035, .1035, -.150, -.120), box(-.0605, .0605, -.1120, .1120, -.143, -.127)]
    P.append(Piece(f"AR-550@{i}", "Bridge", pg, lay(br, (x0, F0, o), z), "Ties the segment's far end and carries the quadrant", "its tongues stand in the cheeks, two screws", "lies on the bench", cut=lay(SEAT+[rod((0, v*.06, -.135), (0, v, 0), .06, .004) for v in (1, -1)], (x0, F0, o), z), way=way(.25, 0, 0), mat="dark", made="aluminium", carry="pocket", apart=way(0, 0, -.02)[0]))
def sides(P, i, pn, name, n, L, o, pgs, k=0, F0=.14, x0=.06, z=6.60):
    """Two cheeks with their ear bushes and side screws."""
    low = lambda sh: lay(sh, (x0, F0, o), z); a, c = cheek(n, L); two = lambda: P[-1].placed.append(kit.Placed(P[-1], (0, 2*F0, 0), OVER))
    P.append(Piece(pn, name, pgs[0], low(a), "One side of the segment; both sides are the same piece", "screws from both sides", "its pockets on the plates' tongues", cut=low(c), way=way(0, .2, 0), mat="dark", made="aluminium", apart=(0, .24+.03*k, 0))); two()
    P.append(Piece(f"AR-554@{i}", "Ear bush", pgs[0], low([disc(0, .0220, .0700, .0995), disc(0, .0300, .0992, .1032)]), "The knuckle turns on it", "press fit", "its tight fit", cut=low([disc(0, .0162, 0, .2)]), way=way(0, .1, 0), mat="brass", made="bronze", carry="pocket", tool="mallet", apart=(0, .30+.03*k, 0))); two()
    for h, s, y, tg in [(.068, .178, .0962, "n"), (-.068, .178, .0962, "u")]+([(0, L-.135, .1240, "f")] if L else []):
        P.append(Piece(f"H-08050@{i}{tg}", "Screw M8×50", pgs[1], low([rod((h, y, s), neg(F), .050, .004, m=10), rod((h, y, s), F, .008, .006, m=12)]), "Holds cheek and plate, or cheek and bridge", "M8 thread", "its thread, turned in by hand", way=way(0, .10, 0), tool="torque wrench", mat="yellow", carry="pocket", apart=(0, .42+.03*k, 0))); two()
def _cut(q, a, b):
    """The part of the outline (s, h) between s = a and s = b."""
    out = []
    for p, r in zip(q, q[1:]+q[:1]):
        if a <= p[0] <= b: out.append(p)
        for x in sorted((x for x in (a, b) if min(p[0], r[0]) < x < max(p[0], r[0])), reverse=p[0] > r[0]): out.append((x, p[1]+(r[1]-p[1])*(x-p[0])/(r[0]-p[0])))
    return out
def shell(out, inn, w=.118, g=.110):
    """A cover: outline (s, h), half as wide as w, hollow to g inside but for its two side walls, which stand on the cheeks."""
    side = [prism([(h, s) for s, h in q], "y", *f) for f in ((-g, -.07), (.07, g))
            for q in (_cut(inn, 0, .124), _cut(inn, .168, 9))]
    inner = prism([(h, s) for s, h in inn], "y", -.0735, .0735)
    # Retain the full cheek and driver lands at the screw pair. Both
    # ivory flanks taper to 8 mm of wall at the ends.
    def ring(s, h):
        width = w
        if g == .104:
            width -= .006 * max(0, (.124-s)/.094, (s-.168)/(out[-1][0]-.168))
        return [(x, y, s) for x, y in ((.102,-width), (h,-width), (h,width), (.102,width))]
    edge = out[1:3] + [(s, out[2][1]) for s in (.124, .168)] + out[3:5]
    return [kit.loft(*(ring(*point) for point in edge))], [inner]+side
SLIM = (.118, .104)
WELL = lambda seat, k=1: [rod((k*(seat-.03), v*.1005, .146), (k, 0, 0), .06, .0053) for v in (1, -1)]+[rod((k*seat, v*.1005, .146), (k, 0, 0), .2, .0095) for v in (1, -1)]
def outer(P, i, pn, name, pg, a, c, k, seat, job, mat, app, o, F0=.14, x0=.06, z=6.60):
    at = lambda sh: lay(sh, (x0, F0, o), z); app = way(*app)[0]
    P.append(Piece(pn, name, pg, at(a), job, "two screws into the cheeks", "two screws, started by hand", cut=at(c+WELL(seat, k)), way=way(k*.15, 0, 0), mat=mat, made="aluminium", apart=app))
    P.append(Piece(f"H-10040@{i}{'b' if k > 0 else 'p'}", "Screw M10×40", pg, at([rod((k*seat, .1005, .146), (-k, 0, 0), .040, .005, m=10), rod((k*seat, .1005, .146), (k, 0, 0), .010, .0075, m=12)]), f"Holds the {name.lower()}", "M10 thread", "its thread, turned in by hand", at=((0, 0, 0), (0, -.201, 0)), way=way(k*.20, 0, 0), tool="torque wrench", mat="yellow", carry="pocket", apart=(app[0]+k*.10, app[1], app[2])))
def pad(P, i, pg, spots, d, app, o, F0=.14, x0=.06, z=6.60): P.append(Piece(f"AR-559@{i}", "Grip pad", pg, lay([box(-d-.025, -d, -.122, .122, spots[0], spots[0]+.060)]+[rod((-d-.001, v*.045, spots[0]+.030), H, .014, .0080) for v in (1, -1)], (x0, F0, o), z), "Rubber that takes hold", "two studs snap into the shoe", "its studs", at=[(0, 0, -(s-spots[0])) for s in spots], way=way(-.08, 0, 0), mat="rubber", made="rubber", carry="pocket", apart=way(*app)[0]))
def studs(d, spots): return [rod((-d-.002, v*.045, s+.030), H, .018, .0076) for v in (1, -1) for s in spots]

PADS = {1: (.165, (.226,)), 2: (.135, (.170,)), 3: (.125, (.157, .2185))}      # how deep the shoe's face lies, where the pads start
FEET = ((.115, -.09), (.115, .09), (.165, -.09), (.165, .09))                  # four M12, all on the back side: the curled finger leaves them free
HOLLOW = {1: [box(-.150, -.09, -.108, .108, .168, .330)], 2: [box(-.120, -.09, -.108, .108, .168, .250)], 3: [box(-.113, .085, -.075, .075, .19, .262)]}
# Narrow the end casting beyond the drive. The pad rail stays full width.
def end_ring(t, x, half):
    return [(a,b,t) for a,b in ((-.11,-half),(x,-half),(x,half),(-.11,half))]


TIP = [prism([(-.101, .109), (-.125, .133), (-.125, L3), (-.101, L3)], "y", -.125, .125), kit.loft(
    end_ring(.2015,.1005,.128),end_ring(.234,.1005,.128),
    end_ring(.262,.1005,.110),end_ring(L3,.080,.098))]

def knuckle(i, station, row):
    # The jaws flex out 1.1 mm on entry. Their spring catches locate in
    # the pin wells, clear of the 22 mm head and ring. The saddle bears
    # on both tines so it stays with the upstream link.
    roof = [(.085,-.080),(.097,-.080),(.101,-.056),(.101,.003),
            (.098,.014),(.092,.022),(.087,.022),(.085,.020)]
    a = [prism(roof,"y",-.1365,.1365)]
    for v in (-1,1):
        def span(lo,hi): return sorted((v*lo,v*hi))
        a.append(disc(0,.099,*span(.132,.1365)))
        for k in (-1,1):
            a.append(prism([(k*h,s) for h,s in [(.023,-.006),(.025,-.006),
                (.026,0),(.025,.006),(.023,.006)]],"y",*span(.1309,.133)))
    return Piece(f"AR-568@{i}", "Knuckle cover","backs",
                 lay(a,(.06,row,station)), "Shields the pin and closes the fork",
                 "four catches snap into the pin wells","its spring catches",
                 way=way(.24,0,0),mat="dark",made="composite",apart=(.34,0,0))

def visor(high):
    # A dark return on the moving back. Run inside the previous plate's
    # 23.8 mm short-finger gap, outside the fixed saddle's 104 mm radius.
    return prism([(.109,-.019),(.114,-.019),(high-.006,-.006),
                  (high,.012),(high,.038),(.109,.038)],"y",-.109,.109)


# A wider crown with returns outside the cheeks on both sides.
def tip_shell(width):
    return shell([(.030,.102),(.030,.130),(.070,.161),(.205,.161),(.278,.119),(.278,.102)],
            [(.015,.09),(.050,.124),(.078,.141),(.200,.141),(.246,.116),(.246,.09)],width,.119)

END = tip_shell(.1365)
for v in (-1,1):
    END[0].append(prism([(.11,.103),(-.064,.103),(-.098,.135),(-.098,.204),
                         (-.050,.247),(.032,.262),(.11,.246)],"y",*sorted((v*.1325,v*.1365))))

def lead_number(short): return "AR-569" if short else "AR-557"

def build(short=False, F0=.14):
    L1 = SHORT if short else LONG; at = [0, L1, L1+L2]; P = []
    for i in (3, 2, 1): works(P, i, at[i-1], F0)
    P.sort(key=lambda p: ("plates", "motors", "worms").index(p.page))
    for i in (3, 2): quad(P, i, "quads", at[i-1], F0, w=(0, 0, -.07)); bridge(P, i, "quads", at[i-1], F0); P[-1], P[-2] = P[-2], P[-1]; grommet(P, i, "quads", at[i-1], F0)
    sides(P, 3, "AR-553", "Side cheek, tip", 3, None, at[2], ("cheeks", "sides"), 0, F0); sides(P, 2, "AR-552", "Side cheek, middle", 2, L2, at[1], ("cheeks", "sides"), 1, F0)
    sides(P, 1, *(("AR-561", "Side cheek, first, short", 0) if short else ("AR-551", "Side cheek, first", 1)), L1, 0, ("cheeks", "sides"), 2, F0)
    # the foot: two tines, a flange for four M12, a square root that stands in the palm
    foot = [box(-.088, .19, -.132, .132, -.100, -.0875)]+[g for v in (1, -1) for g in (disc(0, RR, *sorted((v*TINE[0], v*TINE[1]))), box(-RR, RR, *sorted((v*TINE[0], v*TINE[1])), -.090, 0))]+[box(-.060, .060, -.060, .060, -.150, -.095)]
    c = SEAT+[disc(0, .0162, -.2, .2), disc(0, .0265, .1240, .15), disc(0, .0265, -.15, -.1240), box(-.056, .056, -.031, .031, -.1200, -.05)]+[rod((h, f, -.13), S, .06, .0066) for h, f in FEET]; fl = lambda sh: lay(sh, (.06, F0, 0))
    quad(P, 1, "hinges", 0, F0, w=(0, 0, -.2), app=(0, 0, -.12)); P.insert(-1, Piece("AR-555", "Finger foot", "hinges", fl(foot), "Stands on the palm and carries the first hinge", "four M12 screws into the palm", "a hand", cut=fl(c), way=way(0, 0, -.25), mat="dark", made="steel", apart=way(0, 0, -.22)[0]))
    grommet(P, 1, "hinges", 0, F0, app=(0, .12, -.2))
    for i in (3, 2, 1): hinge(P, i, "hinges", at[i-1], F0)
    end = at[2]+MOT; P.append(Piece(lead_number(short), "Short finger lead" if short else "Finger lead", "lead", fl([rod((.024, .045, -.200), S, end+.21, .0060, m=10)]+[rod((.024, .045, a+MOT-.014), S, .028, .0095, m=10) for a in at]), "Feeds three motors and brings back three counts", "a sleeve clips on each motor's socket", "three rubber rings", way=way(0, 0, 1.3), mat="ochre", made="copper in rubber", apart=way(0, .30, -.05)[0]))
    sh1 = [prism([(-.101, .109), (-.101, .379), (-.165, .315), (-.165, .173)], "y", -.125, .125)]; sh2 = [prism([(-.101, .109), (-.101, .291), (-.135, .257), (-.135, .143)], "y", -.125, .125)]
    for i, pn, nm, a, x in ((1, "AR-558", "Shoe, first", sh1, 0), (2, "AR-560", "Shoe, middle", sh2, 0), (3, "AR-562", "Fingertip", TIP, .10)):
        d, sp = PADS[i]; outer(P, i, pn, nm, "shoes", a, studs(d, sp)+HOLLOW[i], -1, .111, "Carries the rubber" if i < 3 else "The finger's flat end, with its rubber", "dark", (-.20, 0, x), at[i-1], F0); pad(P, i, "shoes", sp, d, (-.37, 0, x), at[i-1], F0)
    P.extend(knuckle(i, o, F0) for i,o in enumerate(at,1))
    b1 = shell([(.030, .102), (.030, .200), (.070, .250), (.430, .250), (.465, .200), (.465, .102)], [(.015, .09), (.050, .194), (.080, .228), (.420, .228), (.445, .194), (.445, .09)], *SLIM)
    b2 = shell([(.030, .102), (.030, .137), (.058, .170), (.277, .170), (.352, .1267), (.352, .102)], [(.015, .09), (.046, .128), (.069, .149), (.270, .149), (.331, .113), (.331, .09)], *SLIM)      # as square as a fist allows: its tip corner is the fist's front, .866 h + .5 s <= .2865
    for i, pn, nm, (a, c), m in ((1, "AR-563", "Back plate, first", b1, "ivory"), (2, "AR-564", "Back plate, middle", b2, "ivory"), (3, "AR-565", "Tip cover", END, "dark")):
        outer(P, i, pn, nm, "backs", a+[visor((.157,.135,.128)[i-1])], c+([rod((.09, 0, WS), H, .3, .0155)] if i == 1 else []), 1, .121, "Closes the works; the finger's armour" if i < 3 else "Closes the last drive", m, (.26, 0, .06*(i-1)), at[i-1], F0)
    P.append(Piece("AR-566", "Finger plug", "palm", fl([rod((.024, .045, -.235), S, .045, .0140, .0062)]), "The finger's one connection", "clamped on the lead's end by its cap", "its tight fit", way=way(0, 0, -.08), mat="green", made="plastic, sealed contacts", carry="pocket", ready="five contacts cast in plastic", apart=way(0, 0, -.30)[0]))
    P.append(Piece("C-12040", "Screw M12×40", "palm", fl([rod((*FEET[0], -.0875), neg(S), .040, .006, m=10), rod((*FEET[0], -.0875), S, .012, .009, m=12)]), "Holds the finger on the palm", "M12 thread", "its thread, turned in by hand", at=[(h-FEET[0][0], f-FEET[0][1], 0) for h, f in FEET], way=way(0, 0, .055), tool="torque wrench", mat="yellow", carry="pocket", apart=way(.10, 0, .02)[0]))
    return P, at
pg = [Page("plates", "Drive plates", "press", "bench", "Press the bushes into the drive plates first.", "Three black plates, a gold bush and a green sensor in each"),
      Page("motors", "Motors", "quarter turn", "bench", "Turn the motors into their plates first.", "Three motors hang under their plates, shafts up"),
      Page("worms", "Worms and gears", "push and snap", "bench", "Put the worms and gears in first.", "Spin the brass gear with a finger: the worm turns under it"),
      Page("quads", "Quadrants", "bolts", "bench", "Screw the quadrants to their bridges first.", "Two dark quarter wheels with a tail"),
      Page("cheeks", "Side cheeks", "slide on", "bench", "Close the cheeks over the drives first.", "Tip first, then middle, then first segment: each pair closes over the knuckle before it"),
      Page("sides", "Side screws", "torque", "bench", "Tighten the side screws first.", "Three stiff boxes in a row, still loose at the knuckles", extra=10),
      Page("hinges", "Foot and hinge pins", "pin and ring", "bench", "Push the hinge pins in first.", "One pin a knuckle, a ring snaps on its end: now it is a finger"),
      Page("curl", "First curl", "wind", "bench", "Curl the finger with the crank first.", "Crank on the hexagon in the first knuckle: seven turns, 90 degrees, and it stays there", kind="test", extra=30),
      Page("lead", "Lead", "pull through", "bench", "Pull the lead through the finger first.", "In at the tip, out at the foot; three clicks at the motors", extra=8),
      Page("shoes", "Shoes and grip pads", "bolts and snap", "bench", "Fit the shoes and grip pads first.", "The rubber hides the screws"),
      Page("backs", "Back plates", "drop in and bolt", "bench", "Snap on the knuckle covers and bolt the back plates.", "Light plates over the works, one hole left for the crank"),
      Page("palm", "On the palm", "plug and bolts", "palm", "Curl the finger, then bolt it to the palm.", "Curled 90 degrees, the finger uncovers its four screws", extra=12)]
def usual(ks): return [(f"AR-{a}@{i}{x}", f"AR-{b}@{i}{y}", w) for i in ks for a, b, x, y, w in ((542, 541, "", "", "press"), (542, 541, "b", "b", "press"), (543, 541, "", "", "press"), (546, 544, "", "", "press"), (545, 547, "", "", "hexagon"), (545, 548, "", "", "teeth, checked by `mesh`"))]
def fits(lead): return usual((1, 2, 3))+[(lead, f"AR-{n}@{i}", "soft") for i in (1, 2, 3) for n in (549, 544)]+[("AR-566", lead, "clamped")]
WHERE = {"AR-551": 1, "AR-561": 1, "AR-552": 2, "AR-553": 3, "AR-558": 1, "AR-560": 2, "AR-562": 3, "AR-563": 1, "AR-564": 2, "AR-565": 3}
def segment(key):
    """Which segment a piece moves with: 0 the foot. Quadrant, pin and rings stay with the segment behind their joint."""
    if "@" not in key: return WHERE.get(key, 0)
    a, b = key.split("@"); return int(b[0])-(a in ("AR-548", "AR-549", "AR-550", "AR-556", "AR-568", "R-32", "H-10030"))
def joint(i, at, deg, F0=.14, x0=.06, z=6.60): return turned((x0, F0, -z-at[i]), (0, 1, 0), deg)        # bends towards the palm: from -z to -x
def after(A, B): return kit._mm(A[0], B[0]), tuple(a+b for a, b in zip(kit._mv(A[0], B[1]), A[1]))     # first B, then A
STILL = (kit.I3, (0, 0, 0))
def pose(at, bends):
    """The move of each segment, 0 the foot, for bends at the three joints."""
    T = [STILL]
    for i, b in enumerate(bends): T.append(after(T[-1], joint(i, at, b)))
    return T
def sub(short=False, F0=.14, name="finger"):
    lead = lead_number(short)
    P, at = build(short, F0); K = [p.pn for p in P if p.pn != lead]
    mv = [(f"joint {i+1}, 0 to 90 degrees", [k for k in K if segment(k) > i], lambda q, i=i: joint(i, at, 90*q, F0), [lead]) for i in range(3)]
    s = Sub(name, "Finger"+(", short" if short else ""), (541, 589), (-.35, .36, F0-.137, F0+.137, -7.81, -6.35), pg, P, fits=fits(lead), moves=mv, view=(35, 12), units=4); s.at_ = at; return s
SUB = sub()
SOLID = ("AR-551", "AR-561", "AR-552", "AR-553", "AR-558", "AR-560", "AR-562", "AR-563", "AR-564", "AR-565", "AR-555", "AR-559", "AR-568")
def body(s, bends, move=STILL):
    """The outer pieces of a finger in a pose: (segment, placed piece)."""
    T = [after(move, t) for t in pose(s.at_, bends)]; return [(segment(q.key), q.moved(T[segment(q.key)])) for p in s.pieces if p.pn.split("@")[0] in SOLID for q in p.placed]
def touch(A, B): return [(a.key, b.key, round(v*1000, 1)) for _, a in A for _, b in B if (v := meet(a, b, budget=400))]
def corners(q): return [q.put(v) for a in q.piece.add for fc in a.faces for v in (fc[1] if fc[0] == "soft" else fc)]
def mesh():
    """The worm in its quadrant every 6 degrees: how far they reach into each other, and that 1.5 degrees either way makes them meet."""
    by = {p.pn: p for p in SUB.pieces}; q, w = by["AR-548@1"].placed[0], by["AR-545@1"].placed[0]
    pts = [(h*.0012, f*.0045, RQ-.0045+r*.0016) for h in range(-14, 15) for f in range(-2, 3) for r in range(6)]
    def deep(b, err):
        T = joint(0, SUB.at_, b); W = w.moved(turned((.06, .14, -6.60-WS), H, (b+err)*NQ)).moved(T); m = 0
        for h, f, s in pts: p = kit._mv(T[0], (.06+h, .14+f, -6.60-s)); p = tuple(x+y for x, y in zip(p, T[1])); m = max(m, min(q.depth(p), W.depth(p)))
        return m
    r = [(deep(b, 0), min(deep(b, 1.5), deep(b, -1.5))) for b in range(0, 91, 6)]; return max(a for a, _ in r), min(b for _, b in r)
def bar(s): return kit._Wall(rod((-.24, -.70, -6.86), F, 1.4, .08, m=40), "the bar")
def grip(s):
    """The three bends that lay the finger round the bar, first joint first."""
    A = [0, 0, 0]
    for i in range(3):
        lo, hi = 0, 0
        def hits(b): return any(meet(q, bar(s)) for g, q in body(s, A[:i]+[b]+[0]*(2-i)) if g == i+1)
        while hi < 90 and not hits(hi): lo, hi = hi, hi+3
        for _ in range(7): m = (lo+hi)/2; lo, hi = (lo, m) if hits(m) else (m, hi)
        A[i] = hi
    return A
def more():
    bad = open_solids(SUB.pieces); a, b = mesh(); print(f"  Worm and quadrant, every 6 degrees: at most {a*1000:.2f} mm into each other; 1.5 degrees off and they meet by {b*1000:.2f} mm or more.")
    if a > .0006 or b < .0002: bad.append("worm and quadrant don't mesh")
    s2 = sub(True, .42); ps = [("finger", SUB), ("short finger", s2)]
    for nm, s in ps:
        for bends in [(90*i/6,)*3 for i in range(7)]+[FIST, (0, 90, 90), (90, 0, 90), (90, 90, 0)]:
            B = body(s, bends); hit = [t for i in range(4) for j in range(i+1, 4) for t in touch([x for x in B if x[0] == i], [x for x in B if x[0] == j])]
            if hit: bad.append(f"{nm} at {bends}: {hit[:3]}")
    lo = min(v[0] for _, s in ps for _, q in body(s, FIST) for v in corners(q)); print(f"  Fist: the fingers' front is at e {lo:.3f}; the palm's plate ends at +0.60.")
    if lo < -.7015: bad.append(f"fist reaches e {lo:.3f}")
    for i in range(13):                                               # neighbours side by side, one bending past the other
        for A, B in (((90*i/12,)*3, (0, 0, 0)), (tuple(a*i/12 for a in FIST), FIST)):
            hit = touch(body(SUB, A), body(s2, B))+touch(body(SUB, B), body(s2, A))
            if hit: bad.append(f"neighbours {A} {B}: {hit[:3]}")
    for nm, s in ps:                                                  # round the bar: each joint closes until its own segment presses 1.5 mm into it
        A = grip(s); on = {seg: [q.key.split("@")[0] for g, q in body(s, A) if g == seg and meet(q, bar(s))] for seg in (1, 2, 3)}; print(f"  Round the bar the {nm} stands at {A[0]:.0f}, {A[1]:.0f}, {A[2]:.0f} degrees; it touches with {on}.")
        if any("AR-559" not in v for v in on.values()): bad.append(f"{nm} doesn't hold the bar with three pads")
    k = kit.check(s2, quiet=True); print("  The short finger by itself:", "passes" if not k else k); return bad+k
if __name__ == "__main__":
    bad = more() if not kit.ONLY else []
    if bad: print(*("  FAIL "+b for b in bad), sep="\n"); kit.check(SUB); sys.exit(1)
    if not kit.ONLY: kit.table(sub(True, name="finger-short"))
    kit.main(SUB)
