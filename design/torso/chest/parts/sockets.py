#!/usr/bin/env python3
"""One shoulder socket, the right one; the left is its mirror image: one bracket comes right and left, all else is the same. It is built on the turning joint (turn.py), and all of it turns with the arm. Page: sockets.md. Run: see kit.py; add `more` for the checks on turning, the ring's trial and the arm's way in."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, turn
from kit import box, rod, prism, ball, Shape, Piece, Page, Sub

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); O_ = turn.O
neg = lambda d: tuple(-v for v in d)
# The shoulder's own directions, from the shoulder specification: u down and out along the arm, e across, f forward; C the ball's centre
S, K = math.sin(math.radians(15)), math.cos(math.radians(15)); C = (2.45, 0, 14.40); U, E, F = (S, 0, -K), (K, 0, S), (0, 1, 0)
def D(t=0, a=0, b=0): return tuple(t*U[i]+a*E[i]+b*F[i] for i in range(3))
def L(t, a, b): return tuple(c+d for c, d in zip(C, D(t, a, b)))
def loc(p): q = [p[i]-C[i] for i in range(3)]; return kit._dot(q, U), kit._dot(q, E), q[1]
cs = lambda g: (math.cos(math.radians(g)), math.sin(math.radians(g)))
def lbox(t0, t1, a0, a1, b0, b1): return kit.bar(L(t0, (a0+a1)/2, (b0+b1)/2), L(t1, (a0+a1)/2, (b0+b1)/2), a1-a0, b1-b0, up=F)
def lrod(t, a, b, d, n, r, r0=0, m=16): return rod(L(t, a, b), D(*d), n, r, r0, m=m)
def cyl(t0, t1, r, r0=0, m=44): return rod(L(t0, 0, 0), U, t1-t0, r, r0, m=m)
def _shape(pts, dep, fs): return Shape([min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)], dep, fs)
def arc(r0, r1, t0, t1, g0, g1, n=None):
    """Piece of a flat ring from angle g0 to g1 (at most 180), angle 0 along e and 90 along f."""
    n = n or max(3, round((g1-g0)/7)); (c0, s0), (c1, s1) = cs(g0), cs(g1)
    def dep(p): t, a, b = loc(p); r = math.hypot(a, b); return min(t-t0, t1-t, r-r0, r1-r, -a*s0+b*c0, a*s1-b*c1)
    P = lambda t, r, g: L(t, r*cs(g)[0], r*cs(g)[1]); G = [g0+(g1-g0)*i/n for i in range(n+1)]; fs = []
    for g, h in zip(G, G[1:]):
        fs += [("soft", [P(t0, r, g), P(t0, r, h), P(t1, r, h), P(t1, r, g)]) for r in (r0, r1)]+[("soft", [P(t, r0, g), P(t, r0, h), P(t, r1, h), P(t, r1, g)]) for t in (t0, t1)]
    fs += [[P(t0, r0, g), P(t1, r0, g), P(t1, r1, g), P(t0, r1, g)] for g in (g0, g1)]; pts = [P(t, r, g) for t in (t0, t1) for r in (r0, r1) for g in G+[k for k in range(-360, 361, 90) if g0 <= k <= g1]]
    return _shape(pts, dep, fs)
def shell(r0, r1, t0, t1, mid=None, gap=0, rho=0, half=45, side=None):
    """Piece of a hollow ball between heights t0 and t1, outside the bore rho; mid: the middle angle of a piece 2 x half wide, short of its edges by gap/2."""
    w = [] if mid is None else [cs(mid-half), cs(mid+half)]
    def dep(p):
        t, a, b = loc(p); r = math.sqrt(t*t+a*a+b*b); v = min(r-r0, r1-r, t-t0, t1-t)
        if rho: v = min(v, math.hypot(a, b)-rho)
        if w: v = min(v, -a*w[0][1]+b*w[0][0]-gap/2, a*w[1][1]-b*w[1][0]-gap/2)
        return v
    g0, g1 = (0, 360) if mid is None else (mid-half, mid+half); n = max(8, round((g1-g0)/9)); fs = []; N = 7
    def P(r, j, g):                                              # j runs 0..1 from one end height (or the bore) to the other
        hi = min(t1, math.sqrt(max(0, r*r-rho*rho))); lo = max(t0, -math.sqrt(max(0, r*r-rho*rho))); x, y = math.acos(max(-1, min(1, lo/r))), math.acos(max(-1, min(1, hi/r))); q = x+(y-x)*j; c = r*math.sin(q)
        e = math.degrees(gap/2/c) if gap and c > gap else 0; h = g0+e+(g1-g0-2*e)*g; return L(r*math.cos(q), c*cs(h)[0], c*cs(h)[1])
    for r in (r0, r1): fs += [("soft", [P(r, i/N, j/n), P(r, i/N, (j+1)/n), P(r, (i+1)/N, (j+1)/n), P(r, (i+1)/N, j/n)]) for i in range(N) for j in range(n)]
    fs += [("soft", [P(r0, i, j/n), P(r0, i, (j+1)/n), P(r1, i, (j+1)/n), P(r1, i, j/n)]) for i in (0, 1) for j in range(n)]
    if w: fs += [("soft", [P(r0, i/N, g), P(r0, (i+1)/N, g), P(r1, (i+1)/N, g), P(r1, i/N, g)]) for i in range(N) for g in (0, 1)]
    pts = [p for f in fs for p in f[1]]; k = .004; q = _shape(pts, dep, fs); q.lo = tuple(v-k for v in q.lo); q.hi = tuple(v+k for v in q.hi); q.dirs = [D(1), D(0, *cs(mid or 0))]; return q
def turned(s, M, o):
    """Shape s, given in (t,a,b) by L, put somewhere else: M maps t, a, b to world directions, o is where C goes."""
    f = lambda p: (lambda q: tuple(o[i]+sum(q[k]*M[k][i] for k in range(3)) for i in range(3)))(loc(p))
    def dep(p): q = [p[i]-o[i] for i in range(3)]; return s.depth(L(*(kit._dot(q, M[k]) for k in range(3))))
    fs = [("soft", [f(v) for v in q[1]]) if q[0] == "soft" else [f(v) for v in q] for q in s.faces]; c = [f((x, y, z)) for x in (s.lo[0], s.hi[0]) for y in (s.lo[1], s.hi[1]) for z in (s.lo[2], s.hi[2])]
    pts = [v for q in fs for v in (q[1] if q[0] == "soft" else q)]; g = _shape(pts or c, dep, fs); g.lo = tuple(v-.002 for v in g.lo); g.hi = tuple(v+.002 for v in g.hi)
    if hasattr(s, "rod"): a, d, n, r = s.rod; b = f(a); g.rod, g.bore, g.far = (b, tuple(y-x for x, y in zip(b, f(tuple(u+v for u, v in zip(a, d))))), n, r), s.bore, s.far
    return g
def bore(p, d, n, dia): return rod(tuple(p[i]-.001*d[i] for i in range(3)), d, n+.002, dia/2000)
def sink(p, d, dia, deep=.06): return rod(p, neg(d), deep, dia*.00075+.001)
P = []
def add(*a, **k): P.append(Piece(*a, **k)); return P[-1]
def screw(tag, page, pts, d, dia, n, job, apart=.15, way=None, joint="", mat="yellow", mirror=""):
    """Screws M dia x n with the underside of the head at pts, driven along d (one direction, or one for each)."""
    m = dia/1000; ds = d if isinstance(d, list) else [d]
    for i, e in enumerate(ds):
        q = pts if len(ds) == 1 else [pts[i]]; p = q[0]
        add(f"{turn.cap(dia, n)}@{tag}{i or ''}", f"M{dia} × {n} screw", page, [rod(p, neg(e), m, m*.75, m=12), rod(p, e, n/1000, m/2, m=12)], job, joint or f"M{dia} thread", "its thread, turned in by hand", way=[tuple(-(way or n/1000+.02)*v for v in e)], at=[tuple(a-b for a, b in zip(r, p)) for r in q],
            mirror=mirror, tool="torque wrench", mat=mat, carry="pocket", apart=apart if isinstance(apart, tuple) else tuple(-apart*v for v in e))

# ==== THE CUP: rim, four petals, crown ====
RB, BOLT = [45, 135, 225, 315], .405                                               # the ring's four M24: angles and radius, from the specification
RIMS = [(m+k) for m in (0, 90, 180, 270) for k in (-22, 22)]; PR = .398             # screws up into the petals
PN = (-.395, .9187); port = lambda g: D(PN[0], PN[1]*cs(g)[0], PN[1]*cs(g)[1])       # the three ports: which way they point
at = lambda n, r: tuple(C[i]+r*n[i] for i in range(3))
def ports(gs): return [rod(at(port(g), .33), port(g), .13, .0052) for g in gs]
JB = [D(-math.cos(math.radians(b))*math.sin(math.radians(a+15)), -math.cos(math.radians(b))*math.cos(math.radians(a+15)), math.sin(math.radians(b))) for a in (2, 22) for b in (-18, 18)]      # the four bolts from inside the cup into the saddle
add("CH-811", "Rim", "rim", [cyl(-.04, .08, .465, .366), cyl(-.055, -.04, .465, .431), cyl(.08, .086, .455, .445)], "the cup's strong edge: the arm's retaining ring bolts to it", "eight screws up into the petals", "the bench, mouth down", carry="crane", made="forged steel", mat="dark", apart=D(.28),
    cut=[*[bore(L(.08, BOLT*cs(g)[0], BOLT*cs(g)[1]), neg(U), .062, 24) for g in RB], *[bore(L(.08, PR*cs(g)[0], PR*cs(g)[1]), neg(U), .13, 16) for g in RIMS], *[sink(L(.02, PR*cs(g)[0], PR*cs(g)[1]), neg(U), 16) for g in RIMS],
         *[lrod(-.031, .368*cs(g)[0], .368*cs(g)[1], (1, 0, 0), .115, .0215) for g in RB], cyl(0, .010, .3752), cyl(.076, .09, .3825, .3715)])
def petal(pn, name, g, extra=(), **k):
    c, s = cs(g); out = D(-.34 if g == 180 else -.10, c*.46, s*.46)
    add(pn, name, "petals", [shell(.366, .43, -.45, -.04, g, .001, .0905)], *k.pop("say"), "the rim's lip and its neighbours", way=[D(-.30)], cut=[cyl(-.46, -.40, .1305), *ports([g] if g != 180 else []), *[bore(L(-.04, PR*cs(h)[0], PR*cs(h)[1]), neg(U), .045, 16) for h in (g-22, g+22)], bore(L(-.42, .115*c, .115*s), U, .05, 12), *extra],
        carry="two-hand", made="cast steel", apart=out, **k)
petal("CH-812", "Back petal", 180, [*[rod(at(n, .33), n, .12, .0105) for n in JB], *[rod(at(n, .33), n, .06, .0165) for n in JB]], say=("the quarter of the shell that takes the whole arm's pull into the root; thicker holes for four big bolts", "two screws from the rim, one from the crown, four bolts into the saddle"), mat="dark")
for g, tag in ((90, "front"), (270, "rear"), (0, "out")): petal(f"CH-813@{tag}", "Side petal", g, say=("a quarter of the shell, with one small port", "two screws from the rim, one from the crown"))
add("CH-814", "Crown", "crown", [cyl(-.40, -.355, .09), cyl(-.425, -.40, .13)], "the keystone: closes the top, and the petals can't lean in or out any more", "four screws, one into each petal", "its step on the petals", way=[D(-.25)], cut=[ball(C, .366), bore(L(-.36, 0, 0), neg(U), .03, 40), bore(L(-.425, 0, 0), U, .025, 20), *[bore(L(-.425, .115*cs(g)[0], .115*cs(g)[1]), U, .03, 12) for g in (0, 90, 180, 270)],
    *[sink(L(-.412, .115*cs(g)[0], .115*cs(g)[1]), U, 12) for g in (0, 90, 180, 270)]], made="forged steel", mat="dark", apart=D(-.52))
screw("crown", "crown", [L(-.412, .115*cs(g)[0], .115*cs(g)[1]) for g in (0, 90, 180, 270)], U, 12, 40, "pulls a petal up against the crown, head sunk", apart=.66)
screw("rim", "rimscrews", [L(.02, PR*cs(g)[0], PR*cs(g)[1]) for g in RIMS], neg(U), 16, 100, "clamps rim and petals together, head deep in the rim", apart=.52, way=.20)
screw("saddle", "inside", [at(n, .39) for n in JB], JB, 20, 100, "carries the arm: through the back petal into the saddle; the liners hide its head", apart=.62, way=.12)

# ==== THE ROOT: a box round the hub motor, on the turning plate ====
RT = turn.RT; GAP = lbox(.078, .60, -.485, 0, -1.2, 1.2)      # what the ring halves need free on their way in
RIMCUT = [ball(C, .4305), cyl(-.0565, .09, .4665)]
def lid(tag, page, z, face, d):
    w = [(1.85, y, face+.013*d[2]) for y in (-.2875, .2875)]+[(1.98, y, face+.013*d[2]) for y in (-.12, .12)]
    add(f"CH-804@{tag}", "Box lid", page, [box(1.765, 2.00, -.30, .30, z, z+.025)], "closes the box; the same plate above and below, turned over", "two screws through the turning plate, four of its own", "stands on the turning plate, against the end plates" if tag == "top" else "stands on the turning plate", way=[(0, 0, .2 if tag == "top" else -.2)], carry="two-hand", apart=(.10, 0, .36 if tag == "top" else -.36),
        cut=[*[bore((1.765, y, z+.0125), X, .043, 12) for y in (-.20, .20)], *[bore((x, y, face), d, .03, 12) for x, y, _ in w], *[sink(p, d, 12) for p in w], GAP, *[bore((1.85, y, z), Z, .03, 20) for y in (-.22, .22)]])
    return w
WB = lid("bottom", "box", 14.10, 14.10, Z); 
add("CH-805", "Saddle", "saddle", [box(1.96, 2.10, -.275, .275, 14.125, 14.695)], "a thick block hollowed to the cup's round back; it takes the whole shoulder", "four screws from the lids, four bolts from inside the cup", "the crane, until its four screws are in", way=[(.3, 0, 0)], carry="crane", made="forged steel", mat="dark", apart=(.36, 0, 0),
    cut=[*RIMCUT, GAP, *[rod(at(n, .42), n, .075, .010) for n in JB], *[bore((1.98, y, z), d, .04, 12) for y in (-.12, .12) for z, d in ((14.125, Z), (14.695, neg(Z)))]])
SF = [(t, a) for t in (-.135, .045) for a in (-.655, -.505)]; PEG = (1.82, 14.30); BR = [(1.83, 14.525), (1.83, 14.63)]; HOLE = (1.855, 14.575)      # where the cables pass: the arm's in front, the two leads behind
EP = [*[bore((1.85, .2875, z), d, .04, 12) for z, d in ((14.125, Z), (14.695, neg(Z)))]]
for s, tag in ((1, "front"), (-1, "rear")):
    add(f"CH-806@{tag}", "End plate", "box", [box(1.743, 2.00, *sorted((s*.275, s*.30)), 14.125, 14.695)], "front and rear wall; the same plate, turned round: its holes take the spine and two leads behind, the peg, the plug and the arm's cable in front", "a screw from each lid", "stands against the turning plate's edge; its first screw", way=[(0, s*.2, 0)], carry="two-hand", apart=(.10, s*.30, 0),
        cut=[GAP, *[bore((1.85, s*.2875, z), d, .04, 12) for z, d in ((14.125, Z), (14.695, neg(Z)))], *[bore(L(t, a, s*.30), (0, -s, 0), .03, 16) for t, a in SF], *[bore((PEG[0]+k, s*.30, PEG[1]), (0, -s, 0), .03, 12) for k in (-.045, .045)], *[bore((x, s*.30, z), (0, -s, 0), .03, 12) for x, z in BR], bore((HOLE[0], s*.30, HOLE[1]), (0, -s, 0), .03, 34)])
WT = lid("top", "lid", 14.695, 14.72, neg(Z))
for tag, page, z in (("floor", "boxbolts", 14.1125), ("roof", "lid", 14.7075)):
    screw(tag, page, [(1.756, y, z) for y in (-.20, .20)], X, 12, 50, "turning plate to lid, head sunk; it passes outside the ball ring", apart=.40); up = -.2 if z < O_ else .2; P[-1].way = [(-.082, 0, up), (-.082, 0, 0), (0, 0, 0)]
screw("base", "boxbolts", WB[:2], Z, 12, 50, "bottom lid to end plates, head sunk", apart=.52); screw("lid", "lid", WT[:2], neg(Z), 12, 50, "top lid to end plates, head sunk", apart=.52)
screw("saddle-base", "saddle", WB[2:], Z, 12, 50, "bottom lid to saddle, head sunk", apart=.52); screw("saddle-lid", "saddle", WT[2:], neg(Z), 12, 50, "top lid to saddle, head sunk", apart=.52)

# ==== THE BEARING: liners, spring ring, grease, sensor ====
def cap(r0, r1, rho):
    """Round patch of a hollow ball about its top."""
    n = 24; q = lambda r, j: math.asin(rho/r)*j; pt = lambda r, j, g: L(-r*math.cos(q(r, j)), r*math.sin(q(r, j))*cs(g)[0], r*math.sin(q(r, j))*cs(g)[1]); G = [360*i/n for i in range(n+1)]
    fs = [("soft", [pt(r, i/3, g), pt(r, i/3, h), pt(r, (i+1)/3, h), pt(r, (i+1)/3, g)]) for r in (r0, r1) for i in range(3) for g, h in zip(G, G[1:])]+[("soft", [pt(r0, 1, g), pt(r0, 1, h), pt(r1, 1, h), pt(r1, 1, g)]) for g, h in zip(G, G[1:])]
    def dep(p): t, a, b = loc(p); r = math.sqrt(t*t+a*a+b*b); return min(r-r0, r1-r, rho-math.hypot(a, b), -t)
    return _shape([p for f in fs for p in f[1]], dep, fs)
add("CH-822", "Crown button", "liners", [cap(.345, .365, .07), lrod(-.362, 0, 0, (-1, 0, 0), .024, .02)], "the bearing's middle, over the arm's end", "its stub pressed into the crown", "its own tight fit", way=[D(.40)], tool="mallet", mat="copper", made="bronze", carry="pocket", apart=D(-.30))
for g in RB:
    c, s = cs(g); add(f"CH-821@{g}", "Cup liner", "liners", [shell(.345, .365, -.36, 0, g, .008, .075), lrod(-.029, .368*c, .368*s, (1, 0, 0), .029, .0105)], "bronze the ball slides on; it wears instead of the steel, and can be changed", "its tab in a slot of the rim, so it can't turn; the spring ring keeps it up", "its tab", way=[D(.42)],
        mat="copper", made="bronze", apart=D(.10, c*.12, s*.12))
add("R-732", "Big spring ring", "snap", [cyl(.0015, .0085, .3745, .352)], "holds all four liners up", "springs out into a groove in the rim", "its own spring", way=[D(.36)], mat="steel", made="spring steel", apart=D(.42))
n = port(90); add("CH-826", "Nipple holder", "ports", [rod(at(n, .37), n, .061, .005, m=10), rod(at(n, .431), n, .010, .010, m=6)], "carries the small nipple in the larger port", "threaded into the front petal's port", "its thread, turned in by hand", way=[tuple(.1*v for v in n)], cut=[rod(at(n, .36), n, .09, .0015), rod(at(n, .4364), n, .01, .003)], mat="brass", made="brass", carry="pocket", apart=tuple(.60*v for v in n))
add("G-01", "Grease nipple", "ports", [rod(at(n, .4365), n, .0045, .003, m=10), rod(at(n, .441), n, .006, .0045, m=10)], "where the grease goes in", "M6 thread in its holder", "its thread, turned in by hand", way=[tuple(.1*v for v in n)], mat="brass", made="brass", carry="pocket", apart=tuple(.72*v for v in n))
n = port(270); add("CH-823", "Angle sensor", "ports", [rod(at(n, .368), n, .073, .005, m=10), rod(at(n, .440), n, .032, .028, m=16)], "feels which way the arm's ball has turned, through a hole beside the liners", "its threaded nose in the rear petal's port, then a lock nut", "its thread, turned in by hand", way=[tuple(.1*v for v in n)], mat="ivory", made="sealed case", carry="pocket", ready="sealed electronics", apart=tuple(.74*v for v in n))
add("N-10", "M10 nut", "ports", [rod(at(n, .4315), n, .008, .0095, .0051, m=6)], "locks the sensor", "M10 thread on the sensor's nose", "sits on the nose", way=[], tool="torque wrench", mat="steel", carry="pocket", apart=tuple(.60*v for v in n))
n = port(0); add("OR-010", "Seal ring 10", "bleed", [rod(at(n, .431), n, .003, .0085, .0052, m=14)], "keeps the grease in", "squeezed under the screw's head", "sits on the screw", way=[tuple(.08*v for v in n)], mat="rubber", made="rubber", carry="pocket", apart=tuple(.60*v for v in n))
screw("bleed", "bleed", [at(n, .434)], neg(n), 10, 50, "shuts the hole the old grease comes out of", apart=.70)

# ==== THE RETAINING RING: two halves, the same part twice ====
def half():
    """One half, where it is when fitted in front (b >= 0). Turned half round about the arm's line it is the rear one."""
    h = L(.08, .43*cs(20)[0], .43*cs(20)[1]); body = [arc(.336, .48, .08, .135, 0, 180), arc(.303, .48, .135, .20, 0, 180), arc(.25, .48, .20, .26, 0, 180)]
    cut = [ball(C, .365), cyl(.07, .27, .2455), cyl(.079, .087, .4565, .4435), *[bore(L(.08, BOLT*cs(g)[0], BOLT*cs(g)[1]), U, .18, 26) for g in (45, 135)], *[rod(L(.228, BOLT*cs(g)[0], BOLT*cs(g)[1]), U, .04, .0235) for g in (45, 135)], bore(h, U, .18, 43),
           lbox(.1545, .1855, .4145, .4455, -.02, .0205), lbox(.1545, .1855, -.4455, -.4145, -.02, .0205), lrod(.17, .43, .02, (0, 0, 1), .03, .004), *[lrod(.11, s*.348, -.01, (0, 0, 1), .0185, .0065) for s in (1, -1)], *[lrod(.11, s*.348, .008, (0, 0, 1), .03, .004) for s in (1, -1)]]
    liner = [shell(.345, .365, .08, .224, 90, .0004, .24, half=90)]; lcut = [lrod(.11, s*.348, -.01, (0, 0, 1), .0185, .0065) for s in (1, -1)]+[lrod(.11, s*.348, .008, (0, 0, 1), .03, .0042) for s in (1, -1)]
    lip = [shell(.3385, .365, .2245, .255, 90, .0004, .243, half=90)]
    key = [lbox(.155, .185, .415, .445, -.015, .015)]; kcut = [lrod(.17, .43, -.02, (0, 0, 1), .05, .0042), lrod(.17, .43, -.02, (0, 0, 1), .0145, .0068)]
    m = lambda s, y0: [lrod(*s, (0, 0, -1), .008, .006, m=12), lrod(*s, (0, 0, 1), y0, .004, m=12)]
    return body, cut, liner, lcut, lip, key, kcut, [m((.11, s*.348, .0085), .020) for s in (1, -1)], [m((.17, .43, -.0055), .030)]
HB, HC, HL, HLC, HS, HK, HKC, HM, HKS = half()
cg = .262; c20, s20 = .43*cs(20)[0], .43*cs(20)[1]; RHO = -90-math.degrees(math.atan2(cg-s20, -c20)); cr, sr = cs(RHO); M = (Y, (cr, 0, sr), (-sr, 0, cr))      # hanging on its peg, the middle of its weight straight below
def hung(shapes, k):
    o = (PEG[0]-(c20*M[1][0]+s20*M[2][0]), .352-.08+.19*k, PEG[1]-(c20*M[1][2]+s20*M[2][2])); return [turned(s, M, o) for s in shapes]
for k in (0, 1):
    out = (-.55, .55+.55*k, -.25); up = lambda q: tuple(M[2][i]*-q for i in range(3)); ap = lambda q: tuple(a+b for a, b in zip(out, up(q))); go = [(0, .75, 0)] if k == 0 else [(0, .55, 0)]; aw = lambda d: [tuple(M[2][i]*-d for i in range(3))]
    add(f"CH-841@{k}", "Ring half", "ringhalf", hung(HB, k), "half the ring that keeps the arm's ball in its socket", "a tongue-and-key joint to the other half; two M24 with washers into the rim", "timbers, then the socket peg, then the travelling rack", way=go, cut=hung(HC, k), carry="crane", made="forged steel", apart=out)
    add(f"CH-842@{k}", "Ring liner", "ringhalf", hung(HL, k), "bronze under the ball", "two screws in the joint face, half their heads over the liner's edge", "its own shape", way=aw(.10), cut=hung(HLC, k), mat="copper", made="bronze", apart=ap(.18))
    add(f"CH-843@{k}", "Dust lip", "ringlip", hung(HS, k), "wipes the ball, keeps the grease in and grit out", "pressed into the end of the ring", "its own spring", way=aw(.10), mat="rubber", made="rubber", carry="pocket", apart=ap(.30))
    add(f"CH-844@{k}", "Joint key", "ringkeys", hung(HK, k), "lets the halves meet in one place only; each half brings one key and one slot", "let into the half, one screw", "a snug slot", way=aw(.05), cut=hung(HKC, k), mat="yellow", carry="pocket", apart=tuple(a+b for a, b in zip(out, tuple(M[2][i]*-.12+M[1][i]*.10 for i in range(3)))))
    for i, h in enumerate(HM): add(f"H-08020@{k}{i}", "M8 × 20 screw", "ringkeys", hung(h, k), "keeps the liner in the half", "M8 thread, head sunk", "its thread, turned in by hand", way=aw(.06), tool="torque wrench", mat="yellow", carry="pocket", apart=ap(.42))
    add(f"H-08030@{k}", "M8 × 30 screw", "ringkeys", hung(HKS[0], k), "holds the joint key", "M8 thread, head sunk", "its thread, turned in by hand", way=aw(.06), tool="torque wrench", mat="yellow", carry="pocket", apart=tuple(a+b for a, b in zip(out, tuple(M[2][i]*-.22+M[1][i]*.10 for i in range(3)))))
for p in P:                                                     # the left socket has the very same halves: key and peg hole then lie the other way about, and they hang on the peg turned that way
    if p.pn[:6] in ("CH-841", "CH-842", "CH-843", "CH-844") or p.page == "ringkeys": p.alike = PEG[0]
add("OR-754", "Ring seal", "trial", [cyl(.0762, .0815, .382, .372)], "seals the ring against the rim", "squeezed when the ring goes on", "a groove in the rim, with grease", way=[D(.20)], mat="rubber", made="rubber", carry="pocket", apart=D(.50))
# Drawing and exported poses park the hardware in the bare rim after the trial.
# Translate the same pieces along U for the trial and the final drive.
SEAT_SHIFT = .006
RP = [L(.222, BOLT*cs(g)[0], BOLT*cs(g)[1]) for g in RB]
add("W-24@ring", "M24 washer", "trial", [rod(RP[0], U, .004, .022, .0123)], "spreads the bolt's load", "clamped under the bolt", "the bolt, threaded through it", way=[D(.03)], at=[tuple(a-b for a, b in zip(q, RP[0])) for q in RP], mat="steel", carry="pocket", apart=D(.56))
screw("ring", "trial", [L(.226, BOLT*cs(g)[0], BOLT*cs(g)[1]) for g in RB], neg(U), 24, 200, "holds the ring; after the trial it waits in its own hole in the rim", apart=.62, way=.10)
add("CH-845", "Ring peg", "peg", [box(PEG[0]-.065, PEG[0]+.065, .30, .315, PEG[1]-.035, PEG[1]+.035), rod((PEG[0], .315, PEG[1]), Y, .427, .02)], "holds both halves for the hanging check, then stays empty on the socket", "two screws into the front end plate", "its first screw", made="steel 42CrMo4, forged in one, quenched and tempered", way=[(0, .15, 0)], cut=[*[bore((PEG[0]+k, .30, PEG[1]), Y, .02, 12) for k in (-.045, .045)], rod((PEG[0], .7325, PEG[1]), Y, .0025, .03, .0185)], mat="yellow", apart=(-.02, .30, 0))
add("R-40@peg", "Spring ring Ø40", "hang", [rod((PEG[0], .7328, PEG[1]), Y, .0016, .026, .0186)], "retains the halves on the socket peg, then on the rack peg", "springs into the peg's groove", "its own spring", way=[(0, .04, 0)], mat="steel", made="spring steel", carry="pocket", apart=(-.55, 1.35, 0))
screw("peg", "peg", [(PEG[0]+k, .315, PEG[1]) for k in (-.045, .045)], neg(Y), 12, 30, "holds the ring peg", apart=.62)

# ==== THE BRIDGE FOR THE DRIVES: shoe, spine, foot, C, clevises, pins ====
A3 = [(100, 1), (180, 1), (260, -1)]; a0b0 = [(.46*cs(g)[0], .46*cs(g)[1]) for g, _ in A3]
FOOT = 219.6; fc, fs_ = cs(FOOT); FB = [FOOT-4.6, FOOT+4.6]; FF = 180-(FOOT-180)
add("CH-831", "Spine shoe", "shoe", [lbox(-.165, .075, -.675, -.485, -.325, -.30), lbox(-.15, 0, -.625, -.535, -.52, -.325), lrod(0, -.58, -.48, (1, 0, 0), .10, .026)], "holds the spine to the back of the root", "four screws into the rear end plate", "its first screw", way=[(0, -.2, 0)], carry="two-hand", made="forged steel", mat="dark", apart=(-.10, -.28, 0),
    cut=[*[bore(L(t, a, -.325), Y, .03, 16) for t, a in SF], lrod(-.17, -.58, -.48, (1, 0, 0), .30, .0085), lrod(.05, -.63, -.4975, (0, 1, 0), .1, .008)])
screw("shoe", "shoe", [L(t, a, -.325) for t, a in SF], Y, 16, 50, "holds the spine shoe", apart=.46)
def wire(pts, r): return [s for a, b in zip(pts, pts[1:]) for s in [rod(a, [q-p for p, q in zip(a, b)], math.dist(a, b), r, m=8)]]+[ball(p, r, n=4) for p in pts[1:-1]]
SOC = (-.36, .455); LW = [(1.847, -.274, 14.575), (1.847, -.34, 14.575), L(-.25, -.58, -.48), L(-.17, -.58, -.48), L(.41, -.58, -.48), L(.47, -.52, -.42), L(.545, -.52, -.13), L(.545, -.52, .13), L(.50, SOC[0], SOC[1]), L(.525, SOC[0], SOC[1])]
add("CH-846", "Drive lead", "lead", wire(LW, .006), "current for the three motors that will turn the arm; it runs down inside the spine", "a plug at each end", "lies in the spine", way=[], mat="ochre", made="cable", apart=(0, -.62, .10), carry="hand")
add("CH-832", "Spine", "spine", [lrod(0, -.58, -.48, (1, 0, 0), .572, .04, .0265, m=24)], "the post the whole bridge hangs from; hollow, for the lead", "sleeved over the shoe's stub, one pin through both", "its fit on the stub", way=[D(.35)], cut=[lrod(.05, -.63, -.4975, (0, 1, 0), .1, .008), lrod(.522, -.63, -.4975, (0, 1, 0), .1, .008), *[lbox(t-.035, t+.035, -.581, -.50, -.481, -.40) for t in (.127, .445)]],
    carry="two-hand", apart=D(.16, -.10, -.30))
add("D-16080@shoe", "Pin Ø16×80", "spine", [lrod(.05, -.62, -.4975, (0, 1, 0), .08, .008)], "locks shoe and spine; it passes beside the lead's bore", "driven through, flush", "its own tight fit", way=[D(0, -.12)], cut=[], tool="mallet", mat="yellow", carry="pocket", apart=D(.0, -.24, -.30))
DIR = (0, fc, fs_); FC = (0, -fc, fs_)
def spoke(t0, t1, r0, r1, g, w): c, s = cs(g); return kit.bar(L((t0+t1)/2, r0*c, r0*s), L((t0+t1)/2, r1*c, r1*s), t1-t0, w, up=D(0, -s, c))
holes = lambda gs, t: [lrod(t-.05, .43*cs(g)[0], .43*cs(g)[1], (1, 0, 0), .12, .0082) for g in gs]; heads = lambda gs: [lrod(.52, .43*cs(g)[0], .43*cs(g)[1], (1, 0, 0), .062, .013) for g in gs]
TW = cs(2*(FOOT-180)); add("CH-833", "Spine foot", "foot", [spoke(.572, .61, .405, .52, FOOT, .10), spoke(.572, .61, .50, .782, FOOT, .078), lrod(.572, -.58, -.48, (-1, 0, 0), .10, .026)], "turns in from the spine to the bridge; of its two pin holes one serves the right socket, one the left", "its stub in the spine, one pin through both", "its fit in the spine", way=[D(.20)], carry="two-hand", made="forged steel", mat="dark", apart=D(.26, -.12, -.20),
    cut=[*holes(FB, .57), *heads(FB), lrod(.522, -.63, -.4975, (0, 1, 0), .1, .008), lrod(.522, -.58-.0175*TW[1]-.05*TW[0], -.48+.0175*TW[0]-.05*TW[1], (0, *TW), .1, .008)])      # the second pin hole: the first one seen in a mirror along the foot
add("D-16080@foot", "Pin Ø16×80", "foot", [lrod(.522, -.62, -.4975, (0, 1, 0), .08, .008)], "locks spine and foot", "driven through, flush", "its own tight fit", way=[D(0, -.12)], tool="mallet", mat="yellow", carry="pocket", apart=D(.22, -.26, -.24))
PORT = lrod(.64, -.46, -.6, (0, 0, 1), 1.2, .04, m=20); a2, b2 = a0b0[1]
pads = [lbox(.59, .69, a-.115, a-.075, b-.043, b+.043) for a, b in (a0b0[0], a0b0[2])]
CV = [(t, a-.105, b) for a, b in a0b0 for t in (.615, .665)]
add("CH-834", "C-bridge", "bridge", [arc(.40, .46, .61, .67, 113, 166), arc(.40, .46, .61, .67, 194, 247), lbox(.56, .72, -.575, -.535, -.12, .12), *[lbox(.56, .72, -.5355, -.405, *sorted((s*.08, s*.12))) for s in (1, -1)], *pads], "a C, open on the outside so the arm can pass; it carries the three motors' fixed ends", "two screws down from the foot, two from the plug arm", "two clamps from the armour stand on its foot, until two screws are in",
    way=[D(.25)], carry="two-hand", made="forged steel", apart=D(.40, .10), cut=[PORT, lbox(.698, .73, -.50, -.39, -.2, .2), *holes(FB+[360-g for g in FB], .60), *[lrod(t, a-.05, b, (0, 1, 0), .1, .0062) for t, a, b in CV], *[lrod(t, a, b, (0, -1, 0), .05, .010) for t, a, b in CV]])
screw("foot", "bridge", [L(.582, .43*cs(g)[0], .43*cs(g)[1]) for g in FB], U, 16, 60, "clamps the C-bridge under the foot, head sunk", apart=.42, way=.10)
NOSE, NEAR_, WIDE = .0315, .038, .056            # from the eye's middle: the bushes' noses, the fork's near cheek and its far one. Every motor leans one way, up to 40 degrees toward the far cheek and 16 the other way
FAR = (-1, -1, 1); gap = lambda i, s: WIDE if s == FAR[i] else NEAR_                   # the rear fork is the same one turned over
for i, (a, b) in enumerate(a0b0):
    lo, hi = gap(i, -1)+.016, gap(i, 1)+.016
    add(f"CH-835@{i}", "Clevis", "clevis", [lbox(.60, .68, a-.075, a-.055, b-.045, b+.045), lbox(.605, .675, a-.075, a-.055, b-lo, b+hi), *[q for s in (1, -1) for y in [sorted((b+s*gap(i, s), b+s*(gap(i, s)+.016)))] for q in (lbox(.605, .675, a-.056, a, *y), lrod(.64, a, y[0], (0, 0, 1), .016, .045, m=20))]], "a fork for one motor's fixed eye, one cheek further out: the motor leans that way", "two screws from behind, through the bridge", "its first screw", way=[D(0, .15)],
        cut=[lrod(.64, a, b-lo-.01, (0, 0, 1), lo+hi+.02, .024), *[lrod(t, a-.08, b, (0, 1, 0), .03, .0062) for t in (.615, .665)]], made="forged steel", mat="dark", apart=D(.62, .16, 0))
    for s in (1, -1):
        g = gap(i, s); add(f"CH-{840 if g == WIDE else 836}@{i}", "Long clevis bush" if g == WIDE else "Clevis bush", "bushes", [lrod(.64, a, b+s*NOSE, (0, 0, s), g-.0034-NOSE, .0232, .0202), lrod(.64, a, b+s*(g-.0035), (0, 0, s), .0035, .0265, .0202), lrod(.64, a, b+s*g, (0, 0, s), .016, .0238, .0202)], "bronze round the pin; its nose keeps the eye in the middle"+(", and it stands on the side the motor leans to" if g == WIDE else ""), "pressed in from inside the fork", "its own tight fit", way=[D(.10, 0, -s*.0170), (0, -s*.0170, 0)],
            tool="mallet", mat="copper", made="bronze", carry="pocket", apart=D(.86, .16, s*.05))
screw("clevis", "clevis", [L(*q) for q in CV], E, 12, 50, "holds a clevis, head sunk", apart=.22)
for i, ((a, b), (_, s)) in enumerate(zip(a0b0, A3)):
    add(f"CH-837@{i}", "Motor pin", "pins", [lrod(.64, a, b-gap(i, -1)-.0185, (0, 0, 1), NEAR_+WIDE+.037, .02)], "the pin one motor will hang from; it comes out again when the arm brings the motor", "slides through both bushes; a spring ring on either end", "a close fit in the bushes", way=[(0, s*.14, 0)], cut=[lrod(.64, a, b+k*(gap(i, k)+.0161), (0, 0, k), .0018, .03, .0185) for k in (1, -1)], mat="yellow", carry="hand", apart=D(1.06, .16, s*.02))
    for k in (1, -1): add(f"R-40@{i}{'a' if k > 0 else 'b'}", "Spring ring Ø40", "pins", [lrod(.64, a, b+k*(gap(i, k)+.0162), (0, 0, k), .0016, .026, .0186)], "keeps the pin in", "springs into the pin's groove", "its own spring", way=[(0, k*.03, 0)], mat="steel", made="spring steel", carry="pocket", apart=D(1.06, .16, k*.10))
c, s = cs(FF); add("CH-838", "Plug arm", "plugs", [spoke(.572, .61, .405, .475, FF, .10), kit.bar(L(.591, -.345, .29), L(.591, SOC[0], SOC[1]+.035), .07, .038, up=D(1))], "holds the motors' plug clear of every tool; both faces are the same, so it turns over for the left socket", "two screws into the C-bridge", "its first screw", way=[D(0, 0, .12)], cut=[*holes([360-g for g in FB], .57), *heads([360-g for g in FB]), *[lrod(.600, .43*cs(g)[0], -.43*cs(g)[1], (1, 0, 0), .062, .013) for g in FB], lrod(.56, *SOC, (1, 0, 0), .06, .0205), lrod(.598, *SOC, (1, 0, 0), .03, .0315), lrod(.584, *SOC, (-1, 0, 0), .03, .0315)], apart=D(.36, .02, .22))
screw("arm", "plugs", [L(.582, .43*cs(360-g)[0], .43*cs(360-g)[1]) for g in FB], U, 16, 60, "holds the plug arm, head sunk", apart=D(.10, -.02, .30), way=.10)
add("CH-839", "Motor plug", "plugs", [lrod(.527, *SOC, (1, 0, 0), .071, .020), lrod(.598, *SOC, (1, 0, 0), .008, .030)], "the three motors plug in here from below", "pushed up through the plug arm until it clicks", "its two spring catches", way=[D(.12)], mat="ivory", made="sealed plug", carry="pocket", ready="sealed contacts", apart=D(.56, .02, .22))

# ==== CABLES: sensor lead, arm cable, arm plug, front cover ====
n = port(270); e0 = at(n, .456); SL = [tuple(p+q for p, q in zip(e0, D(0, -.027))), (2.12, -.43, 14.645), (1.90, -.36, 14.60), (1.864, -.33, 14.575), (1.864, -.274, 14.575)]
AF = [(1.615, -.55, 14.225), (1.615, -.55, 14.36), (1.584, -.42, 14.40), (1.584, 0, 14.40), (1.60, 0, 14.40)]      # the arm's cable: this end stays with the chest,
AM = [(1.60, 0, 14.40), (1.945, 0, 14.40)]                                                                          # this stretch lies in the motor's hollow shaft and twists,
AT = [(1.945, 0, 14.40), (1.945, -.14, 14.51), (1.897, -.25, 14.605), (1.897, -.11, 14.605), (1.897, 0, 14.63), (HOLE[0], .24, HOLE[1]), (HOLE[0], .385, HOLE[1]), (2.10, .385, 14.575), (2.25, .40, 14.545), (2.25, .40, 14.47)]      # and this end goes with the arm
AF_ = [*wire(AF, .012), rod((1.615, -.55, 14.165), Z, .06, .025)]; AT_ = [*wire(AT, .012), rod((2.25, .387, 14.46), Y, .025, .015)]
add("CH-847", "Arm cable", "cable", [AF_[-1], *AF_[:-1], *wire(AM, .012), ball(AM[0], .012, n=4), ball(AM[1], .012, n=4), *AT_], "brings current from the chest to the arm, the motors and the sensor; it goes through the middle of the hub motor, where it only twists", "a plug at each end", "lies in the tongue, the hollow shaft and the box", way=[], mat="ochre", made="cable", apart=(.10, 0, .50), cut=[])
add("CH-830", "Junction box", "cable", [box(1.765, 1.885, -.274, -.195, 14.5475, 14.6625), box(1.765, 1.773, -.196, -.155, 14.5475, 14.6625)], "taps the arm's cable for the hub motor, the bridge's motors and the sensor; two of its sockets look out through the hole in the rear wall", "clips over the cable; two screws into the turning plate", "its clip on the cable", way=[(0, 0, .25)], cut=[bore((1.773, y, z), neg(X), .01, 8) for _, y, z in turn.JB], mat="ivory", made="sealed box", ready="sealed contacts", carry="pocket", apart=(.05, -.40, .52))
screw("jb", "cable", turn.JB, neg(X), 8, 20, "holds the junction box to the turning plate", apart=(.30, -.34, .52), way=.09); P[-1].way = [(.16, 0, .3), (.16, 0, 0), (0, 0, 0)]
add("CH-829", "Hub motor lead", "hublead", wire([turn.at(1.8985, .147, 150), turn.at(1.8985, .172, 150), (1.870, -.172, 14.540), (1.860, -.178, 14.575), (1.860, -.195, 14.575)], .005), "current for the hub motor and its brake", "a plug at each end", "its plugs", way=[], mat="ochre", made="cable", carry="pocket", apart=(.30, -.10, .60), ready="Lead: a cable with its plugs on")
add("CH-824", "Sensor lead", "leads", wire(SL, .004), "joins sensor and junction box", "a plug at each end", "its plugs", way=[], mat="ochre", made="cable", carry="pocket", apart=(.05, -.62, .30))
add("CH-848", "Plug bracket", "armplug", [box(1.80, 1.905, .30, .312, 14.50, 14.66), box(1.893, 1.905, .312, .437, 14.50, 14.66), box(1.905, 2.10, .425, .437, 14.50, 14.56), box(2.06, 2.295, .425, .437, 14.425, 14.56)], "holds the arm's plug out where a hand can reach it; its slot goes over the cable", "two screws into the front end plate, above and below the cable", "its first screw", way=[(0, .15, 0)], cut=[*[bore((x, .30, z), Y, .02, 12) for x, z in BR], box(1.79, 1.91, .29, .400, 14.55, 14.60), rod((2.25, .42, 14.46), Y, .03, .0275)], mat="ivory", made="painted steel", apart=(.05, .42, .35), hands=True)
screw("bracket", "armplug", [(x, .312, z) for x, z in BR], neg(Y), 12, 30, "holds the plug bracket", apart=(.05, .56, .35))
add("CH-849", "Arm plug", "armplug", [rod((2.25, .412, 14.46), Y, .025, .027), rod((2.25, .437, 14.46), Y, .008, .038), rod((2.25, .445, 14.46), Y, .030, .030, .020)], "the arm's own cable plugs in here", "pushes on to the cable's end and turns into the bracket", "clicks on the cable", way=[(0, .15, 0)], mat="yellow", made="sealed plug", carry="pocket", ready="sealed contacts", apart=(.20, .66, .35))
add("CH-825", "Dust cap", "dustcap", [cyl(.045, .070, .3675), lbox(.070, .10, -.10, .10, -.012, .012)], "keeps the greased bearing clean until the arm comes", "its rubber edge grips the rim", "its own grip", way=[D(.35)], mat="green", made="rubber on a plate", carry="two-hand", apart=D(.36))
add("D-40270", "Pin", "locate", [rod((1.615, -1.096, 14.34), Y, .270, .020)], "carries the arm's weight, so the bolts only clamp", "driven through the beam into the tongue", "its fit", way=[(0, -.30, 0)], at=[(0, 0, 0), (0, 0, .12)], tool="mallet", mat="steel", carry="hand", apart=(0, -.60, 0))
add("W-24", "M24 washer", "bolt", [rod((1.57, -1.104, 14.27), Y, .004, .022, .0123)], "spreads the bolt's load", "clamped under the bolt", "the bolt, threaded through it", way=[(0, -.03, 0)], at=[(x-1.57, 0, z-14.27) for x, z in RT], mat="steel", carry="pocket", apart=(0, -.50, 0))
screw("root", "bolt", [(x, -1.104, z) for x, z in RT], Y, 24, 300, "holds the shoulder to the beam's end", apart=.70, way=.32)

# The socket stand turns the work about a line from back to front, past these x and z, 1.10 m above the floor; the crane carries the finished socket by three eyes, two in the top lid and one in the crown; the front one is a swivel eye rated 2.5 t.
TIMBERS = [(-.32, -.22), (.22, .32)]      # under the ring halves, across the two trestles: this far to either side of a half's middle
AXIS, STAND_UP = (1.85, 14.40), 1.10; EYES = [(1.85, -.22, 14.72), (1.85, .22, 14.72), L(-.425, 0, 0)]
BOLTS = "torque wrench"
ST = "socket stand"; ARM = X      # what lies up: the arm's side, U the mouth and a ring half's small end, neg(U) the crown, Z as on the robot
PAGES = [
 Page("rim", "Rim", "crane", "bench", "Lay the rim on the trestles first.", "A heavy ring lies mouth down on the neck's two trestles, with a lip round its top.", waits=[], up=neg(U)),
 Page("petals", "Four petals", "set in", "bench", "Set all four petals on the rim first.", "Four curved quarters stand up inside the lip and lean on each other like an arch.", up=neg(U)),
 Page("crown", "Crown", "drop in, then bolts", "bench", "Screw the crown in first.", "The keystone drops in and nothing leans any more: a bowl, upside down.", up=neg(U)),
 Page("rimscrews", "Rim screws", "bolts from below", "bench", "Screw the rim to the four petals first.", "Eight heads go up into the rim from under the trestles. Rim, petals and crown can leave the ground together.", up=neg(U)),
 Page("box", "Box round the motor", "stack", ST, "Stand the box's first three walls round the motor first.", "The motor still points up. Three walls stand up round it: one of the two lids and both ends.", waits=[], up=ARM),
 Page("boxbolts", "Box screws", BOLTS, ST, "Screw the three walls together first.", "Two from below through the turning plate, two into the ends. One side and the top are still open.", up=ARM),
 Page("cable", "Arm cable", "thread through", ST, "Thread the arm cable through the motor first.", "Push the cable in under the tongue; a hand in the round window turns it into the shaft, and it comes out in the box, past the motor. A small white box bites on it beside the motor.", up=ARM),
 Page("hublead", "Hub motor lead", "plug", ST, "Plug the hub motor's lead into the junction box first.", "Two clicks. The motor's brake clacks open and shut once.", up=ARM),
 Page("lid", "Fourth wall", BOLTS, ST, "Screw the box's fourth wall on first.", "The cables vanish behind it. Four heads; the motor looks out of a square well.", up=ARM),
 Page("saddle", "Saddle", "crane, then bolts", ST, "Screw the saddle between the box's walls first.", "A thick block with a round hollow comes down between the four walls. The crane holds it until four heads have sunk away; now the box is one block.", waits=["lid"], up=ARM),
 Page("marry", "Cup on the root", "hand wheel, then crane", ST, "Bring the cup to the root first.", "The wheel lays the hollow on its side. The crane lifts the cup by the eye in its crown, mouth down as it was built, and pushes it in from outside: its back settles into the hollow without a gap.", waits=["rimscrews", "saddle"], kind="move", extra=85, up=neg(U)),
 Page("inside", "Four big screws inside", BOLTS, ST, "Tighten the screws inside the cup first.", "Look up into the bowl: four big bolts go through its back into the saddle. The crane lets go after the last one.", up=neg(U)),
 Page("liners", "Bronze liners", "hand wheel, then lay in", ST, "Lay the four bronze liners in first.", "Half a turn of the stand, and the cup is a dish. Steel turns to bronze; the bolt heads vanish. Four thin gaps are left between: the grease grooves.", extra=20, up=U),
 Page("snap", "Spring ring", "snap", ST, "Snap in the big spring ring first.", "Squeeze, let go: it jumps into its groove all the way round.", up=U),
 Page("ports", "Nipple and sensor", "screw in by hand", ST, "Screw in the grease nipple and the angle sensor first.", "Three small ports outside: nipple in front, sensor behind, the outer one still open.", up=U),
 Page("pump", "First grease", "pump", ST, "Pump grease into the cup first.", "Grease creeps along all four gaps, round the button, and comes out of the open port.", kind="test", extra=20, up=U),
 Page("bleed", "Bleed screw", "screw in by hand", ST, "Shut the open port with the bleed screw first.", "One wipe, one screw.", up=U),
 Page("ball", "Drop in the test ball", "crane", ST, "Try the wooden test ball in the cup first.", "The crane lets the ball down by its eye. It sinks, slows on the grease and stops without a knock. Push its handle: it glides and stays where you leave it. The sensor's lamp follows.", kind="test", extra=35, up=U),
 Page("ringhalf", "Ring halves", "push in", "bench", "Push the liners into both ring halves first.", "The crane lays two half rings flat on two timbers across the trestles, small end up: the same part twice. Bronze slides along the timbers into each open side.", waits=["marry"], up=U),
 Page("ringkeys", "Joint keys", BOLTS, "bench", "Screw the joint keys into both ring halves first.", "Each half gets one yellow key and keeps one empty slot.", up=U),
 Page("ringlip", "Dust lips", "press", "bench", "Press the dust lips into both ring halves first.", "A black lip at the small end of each half.", waits=["ringkeys"], up=U),
 Page("trial", "Ring on trial", "crane, then bolts", ST, "Try the ring round the test ball first.", "A black cord round the rim. The crane lowers one half after the other round the ball, key meets slot, four bolts pull them home. Then hook the crane to the ball and pull up until its dial says 500 kg: the ring won't let go. Slack again, the ball still turns.", waits=["ringlip", "inside", "ball"], extra=90, up=U),
 Page("ringoff", "Ring and ball off", "unbolt, then hoist", ST, "Take the ring and the test ball off again first.", "Bolts out; the floor hoist sets one half, then the other on their timbers, the ball comes out, and the bolts go back in their own holes. The ring is proven.", waits=["trial"], kind="move", extra=130, up=U),
 Page("dustcap", "Dust cap", "press", ST, "Press the dust cap into the cup first.", "The mouth is shut.", waits=["ringoff"], up=U),
 Page("peg", "Ring peg", "hand wheel, then wrench", ST, "Screw the ring peg on first.", "The wheel turns the cup's mouth down, as on the robot. A long yellow peg stands out in front: something heavy will hang here.", waits=["dustcap"], extra=20, up=Z),
 Page("hang", "Ring on its peg", "hoist, then snap", ST, "Secure both ring halves on the travelling rack first.", "Check both halves on the socket peg with the spring ring fitted. Trap the inner half and take the outer half on the hoist. Remove the spring ring. Hoist each half to the rack, outer first. Clamp each saddle and fit the same spring ring to the rack peg.", waits=["ringoff", "peg"], extra=160, up=Z),
 Page("shoe", "Spine shoe", BOLTS, ST, "Screw the spine shoe to the root first.", "A block with a stub, leaning like the arm will.", waits=["hang"], up=Z),
 Page("spine", "Spine", "mallet", ST, "Pin the spine to its shoe first.", "A tube goes up over the stub; one pin.", up=Z),
 Page("foot", "Spine foot", "slide", ST, "Push the spine foot in and pin it first.", "The post gets a foot that points at the cup.", up=Z),
 Page("lead", "Drive lead", "thread through", ST, "Thread the drive lead through the spine first.", "An ochre cable goes in at the shoe and comes out of a slot near the foot.", up=Z),
 Page("bridge", "C-bridge", "clamp and screw", ST, "Screw the C-bridge under the foot first.", "A big C hangs under the cup, open on the outside, where the arm will pass.", up=Z),
 Page("clevis", "Three clevises", BOLTS, ST, "Screw the three clevises to the C-bridge first.", "Three forks, front, inside and rear.", waits=["bridge"], up=Z),
 Page("bushes", "Clevis bushes", "press", ST, "Press the bushes into the three clevises first.", "Six bronze rings; steel never rubs on steel.", up=Z),
 Page("pins", "Motor pins", "push through", ST, "Push the three motor pins in first.", "Three yellow heads; a spring ring clicks on behind each.", up=Z),
 Page("leads", "Two small plugs", "plug", ST, "Plug in the sensor lead and the drive lead first.", "Both go in through one hole in the rear wall. Two clicks; the sensor's lamp turns green.", waits=["lid", "ports", "lead"], up=Z),
 Page("plugs", "Motor plug", "torque wrench", ST, "Screw the plug arm to the C-bridge first.", "The drive lead ends in a plug that faces down.", waits=["bridge", "leads"], up=Z),
 Page("armplug", "Arm plug", "turn", ST, "Fit the arm plug first.", "A yellow collar in front, a quarter turn.", waits=["hang"], up=Z),
 Page("side", "Into the shoulder", "crane", "lift down", "Bring the shoulder socket to the frame with the crane first.", "The crane takes it by three eyes, two in the top lid and one in the crown; then the stand's four bolts come out. It goes in from the side, 0.80 m; the tongue slips in front of the beam's end.", waits=["dustcap", "pins", "plugs", "armplug", "hang", "leads"], kind="move", extra=90),
 Page("locate", "Two locating pins", "mallet", "lift down", "Drive in the shoulder's two pins first.", "From behind; the socket stops rocking."),
 Page("bolt", "Four big bolts", BOLTS, "lift down", "Bolt the shoulder socket to the beam first.", "From behind, through the beam. The crane holds the socket until the last one is tight, then lets go: the skeleton has a shoulder."),
 Page("power", "Shoulder power", "plug", "lift down", "Push the shoulder cable's plug into the socket under the tongue first.", "The dock's plug waits beside the rear rib; it goes up into the arm cable's end. The sensor's lamp comes on.", kind="test", extra=10),
]
import skeleton                                              # the real pieces the socket slides in between
FIXED = [q for p in skeleton.P for q in p.placed if q.hi[0] > 1.05 and q.hi[2] > 13.2]
of = lambda *pages: {p.pn for p in P if p.page in pages}; CUP, ROOT = of("rim", "petals", "crown", "rimscrews"), of("box", "boxbolts", "lid", "saddle", "cable", "hublead")
LATE_ = ("locate", "bolt"); LATE = of(*LATE_)
# The drawing retains the intermediate peg poses for the hanging check.
# During the socket flight all 15 pieces have a separate support.
RACK = of("ringhalf", "ringkeys", "ringlip", "hang")
FLIGHT_SKIP = LATE | RACK
kit.ways(P, {'N-10': 'spun on along its screw'})
SUB = Sub("sockets", "Shoulder socket", ((804, 806), (811, 814), (821, 826), (829, 849)), (1.39, 2.99, -1.135, .75, 13.40, 14.865), PAGES, P, view=(35, 14), units=2, second="mirror", fixed=FIXED,
    fits=[("CH-824", "CH-823", "the lead's plug, 3 mm into the sensor's socket"), ("CH-825", "CH-811", "a rubber edge squeezed into the rim"), ("R-732", "CH-811", "a split spring ring: squeezed small to pass the rim's edge, then it springs out into the groove; `more` checks that it sits free there")],
    # the way in from the side, 0.8 m in two halves so the steps are 20 mm; the pins and bolts from behind aren't in yet
    moves=[*[(f"Into the shoulder, {n} half", {p.pn for p in P}-FLIGHT_SKIP, (lambda t, a=a: (a+.4*(1-t), 0, 0)), FLIGHT_SKIP) for n, a in (("first", .4), ("second", 0))], ("Cup onto the root", CUP, lambda t: tuple(.3*(1-t)*v for v in E), {p.pn for p in P}-CUP-ROOT)])

def mass(ps):
    """Weight in kg and mass centre of these placed pieces, from 2,000 points in each."""
    r = random.Random(1); out = []
    for q in ps:
        t = [x for x in ([r.uniform(l, h) for l, h in zip(q.lo, q.hi)] for _ in range(2000)) if q.depth(x) > 0]; w = math.prod(h-l for l, h in zip(q.lo, q.hi))*len(t)/2000*kit.density(q.piece)
        if t: out.append((w, [sum(x[i] for x in t)/len(t) for i in range(3)]))
    w = sum(a for a, _ in out); return w, [sum(a*c[i] for a, c in out)/w for i in range(3)]
def on_stand(joint):
    """The socket stand's sums: how far the work hangs out of its turning line on every page that turns it, how low it swings, and whether the finished socket's weight lies between the crane's three eyes."""
    bad = set(); ids = [g.id for g in PAGES]; deg = lambda u: math.degrees(math.atan2(u[2], u[0])); mine = [q for p in P if p.page not in LATE_ and p.page not in ("ringhalf", "ringkeys", "ringlip") for q in p.placed]; was = X
    for g in PAGES:
        if g.where != ST or "hand wheel" not in g.control: was = g.up if g.where == ST else was; continue
        on = joint+[q for q in mine if ids.index(q.piece.page) < ids.index(g.id) and not (g.id == "marry" and q.piece.page in ("rim", "petals", "crown", "rimscrews"))]
        w, c = mass(on); far = math.hypot(c[0]-AXIS[0], c[2]-AXIS[1]); a, b = 90-deg(was), 90-deg(g.up); a, b = [(v+90) % 360-90 for v in (a, b)]; low = 0      # the drawing's x points this many degrees up: from a to b, always over the top
        for q in on:
            for f in q.faces():
                for v in f[0]:
                    r, t = math.hypot(v[0]-AXIS[0], v[2]-AXIS[1]), math.degrees(math.atan2(v[2]-AXIS[1], v[0]-AXIS[0])); low = min(low, *(r*math.sin(math.radians(t+a+(b-a)*k/16)) for k in range(17)))
        print(f"     {g.id}: {w:.0f} kg, {far*1000:.0f} mm off the stand's turning line, {w*9.81*far/1000:.1f} kNm; from {a:.0f} to {b:.0f} degrees its lowest point stays {STAND_UP+low:.2f} m above the floor"); was = g.up
        if STAND_UP+low < .10: bad.add(f"{g.id} swings into the floor")
    w, c = mass(joint+[q for p in P if p.pn not in FLIGHT_SKIP for q in p.placed]); (x0, y0, _), (_, y1, _), (x2, _, _) = EYES; t = (c[0]-x0)/(x2-x0); room = min((1-t)*y1-c[1], c[1]-(1-t)*y0, c[0]-x0, x2-c[0]); a = w*(1-t); f = a*(c[1]-y0*(1-t)-0)/((y1-y0)*(1-t))
    print(f"     finished: {w:.0f} kg, centre at {tuple(round(v, 3) for v in c)}, {room*1000:.0f} mm inside the triangle of its three eyes; they carry {f:.0f} in front, {a-f:.0f} behind, {w*t:.0f} kg at the crown")
    if room < .03 or c[2] > min(e[2] for e in EYES): bad.add("the finished socket tips in the crane")
    return bad
def rack_pickup(sub):
    """The controlled pull to the floor hoist. The rack study continues at Y = 1.

    Use the second socket as seen in a mirror, so only the 'alike' parts
    change sides. The sling is an 8 mm clearance envelope, held plumb by
    the rigid bridle. Bend and load limits belong to the hoist.
    """
    bad = set()
    ids = [g.id for g in sub.pages]
    ready = {p.pn for p in sub.pieces if ids.index(p.page) <= ids.index("hang")}
    waiting = [q for p in sub.pieces if p.pn in ready-RACK for q in p.placed]
    halves = [[q for p in sub.pieces if p.pn in RACK and p.pn.split("@")[1][0] == str(k)
               for q in p.placed] for k in (0, 1)]
    stop = kit._Wall(rod((PEG[0], .5345, PEG[1]), Y, .005, .030, .0205), "split stop")
    if any(kit.meet(stop, q) for q in waiting+halves[0]+halves[1]):
        bad.add("inner stop cannot close")
    # Hang both halves first. R-40 comes off once the outer sling is taut
    # and the stop traps the inner half. Only then can the outer half leave.
    for k in (1, 0):
        pack = halves[k]
        if len(pack) != 7:
            bad.add(f"incomplete half {k}")
        body = next(q for q in pack if q.key == f"CH-841@{k}")
        # Centreline of the 45 degree M24 through-hole adjacent to the peg.
        r = BOLT / math.sqrt(2)
        dx, dz = [M[1][i]*(r-c20)+M[2][i]*(r-s20) for i in (0, 2)]
        x, z = PEG[0]+body.flip[0]*dx, PEG[1]+dz
        back = .352 + k*.19
        tip, tail = back-.005, back+.185
        sling = [kit._Wall(rod((x, tip, z), Y, tail-tip, .004), "sling in bore")]
        sling.extend(kit._Wall(rod((x, y, z), Z, .4, .004), "sling leg") for y in (tip, tail))
        fixed = waiting + (halves[0]+[stop] if k else [])
        for a in sling:
            for b in pack+fixed:
                if kit.meet(a, b):
                    bad.add(f"{a.key} into {b.key}")
        # Keep the 1.5 mm radial play on CH-845 until the bore clears the
        # nose. The second handoff waits for the first saddle to be locked.
        for j in range(101):
            offset = (0, (1-back)*j/100, 0)
            for a in pack+sling:
                for b in fixed:
                    if kit.meet(a, b, offset, 200):
                        bad.add(f"{a.key} into {b.key}")
    return bad

def more():
    """What the kit can't see: turning, the ring's trial, the arm's way in, the motors' room."""
    bad = []; say = lambda name, hits: (print(f"{'FAIL' if hits else 'ok  '} {name}"+(": "+", ".join(sorted(hits)) if hits else "")), bad.extend(hits))
    thing = lambda name, add, cut=(): kit.Placed(Piece(name, name, "x", add, "x", "x", "x", cut=cut), (0, 0, 0)); ZERO = (0, 0, 0)
    RINGS = of("ringhalf", "ringkeys", "ringlip"); every = [q for p in P for q in p.placed]; stay = lambda *out: [q for q in every if q.key not in set().union(*out)]
    def travel(mine, way, rest, step=1): return {f"{m.key} into {b.key}" for o in [*[o for i, o in enumerate(kit._steps(way)) if i % step == 0], ZERO] for m in mine for b in rest if kit.meet(m, b, o, 300)}
    hit = set()                                                  # a ring half and its liner lie on the timbers by their big end: does each stay put?
    for name, add_, cut_ in (("ring half", HB, HC), ("ring liner", HL, HLC)):
        q = thing(name, add_, cut_); at = [(a/200, b/200) for a in range(-98, 99) for b in range(99)]; solid = lambda t, a, b: q.depth(L(t, a, b)) > 0
        body = [b for t in (.09, .12, .15, .18, .21, .24) for a, b in at if solid(t, a, b)]; mid = sum(body)/len(body); on = [b for a, b in at if any(l <= a <= h for l, h in TIMBERS) and solid(.082, a, b)]
        print(f"     {name} on its timbers: its middle lies {(mid-min(on))*1000:.0f} and {(max(on)-mid)*1000:.0f} mm inside what they carry")
        if min(mid-min(on), max(on)-mid) < .05 or any(solid(.078, a, b) for a, b in at): hit.add(f"{name} tips off its timbers")
    say("ring halves and liners lie flat on the timbers", hit)
    ball_ = thing("ball", [ball(C, .34)]); neck = thing("neck", [cyl(.30, 1.05, .11)]); no = {"CH-825"}; bolts = of("trial")-{"OR-754"}
    def inside(name, keys, lim): got = [(min if i % 2 == 0 else max)((q.lo, q.hi)[i % 2][i//2] for q in every if q.key in keys) for i in range(6)]; say(f"{name} within {lim}: {[round(v, 3) for v in got]}", {f"side {i}" for i in range(6) if (got[i]-lim[i])*(-1 if i % 2 == 0 else 1) > .0025})
    inside("box", of("box", "boxbolts", "lid", "saddle"), (1.53, 2.10, -.88, .30, 14.10, 14.72)); inside("cup", of("rim", "petals", "crown", "rimscrews", "ports", "bleed", "inside"), (1.96, 2.99, -.48, .48, 13.95, 14.85))
    inside("bridge", of("spine", "foot", "bridge", "clevis", "bushes", "pins", "plugs"), (1.81, 2.67, -.53, .51, 13.50, 14.46)); inside("spine shoe", of("shoe"), (1.53, 2.10, -.52, .30, 14.10, 14.72))
    ring, rim = [next(q for q in every if q.key == k) for k in ("R-732", "CH-811")]; say("the big spring ring sits free in its groove", {"R-732 into CH-811"} if kit.meet(ring, rim, ZERO, 6000) else set())
    say("test ball drops in 0.5 m and sits", travel([ball_], [D(.5), ZERO], stay(no, RINGS, of("hang"))))
    say("the arm comes up 1.13 m along its own line, rings on rack and bolts in tools", travel([ball_, neck], [D(1.13), ZERO], stay(no, RACK, bolts)))
    tilt = lambda d, g: (lambda r, a: (math.cos(r), math.sin(r)*cs(a)[0], math.sin(r)*cs(a)[1]))(math.radians(d), g)
    flip = ((U), neg(E), neg(F)); halves = []
    for k, s in enumerate((1, -1)):
        f = (lambda q: q) if s > 0 else (lambda q: [turned(a, flip, C) for a in q]); hm = [a for m in HM for a in m]
        halves.append([thing(f"half {k}", f(HB), f(HC)), thing(f"ring liner {k}", f(HL), f(HLC)), thing(f"dust lip {k}", f(HS)), thing(f"key {k}", f(HK), f(HKC)), thing(f"screws {k}", f([*hm, *HKS[0]]))])
    rest = stay(no, RINGS, bolts, of("hang"), {"OR-754"}); arm = [thing("ball", [ball(C, .338)]), neck]
    for h, s in zip(halves, (1, -1)): say(f"ring half slides in {'from the front' if s > 0 else 'from behind'} round the ball, 12 mm low, then up", travel(h, [D(.012, 0, s*.55), D(.012), ZERO], rest+arm, 2))
    say("the two halves, the same part twice, meet key in slot", {f"{a.key} into {b.key}" for a in halves[0] for b in halves[1] if kit.meet(a, b)})
    both = halves[0]+halves[1]
    # Use the four actual pairs twice, in the trial and after the arm ride.
    washers, screws = [next(p.placed for p in P if p.pn == key) for key in ("W-24@ring", "H-24200@ring")]
    assert len(washers) == len(screws) == len(RB) == 4
    for g, washer, screw in zip(RB, washers, screws):
        seat = []
        for q, face in ((washer, .228), (screw, .232)):
            z = kit.Placed(q.piece, tuple(x+y for x, y in zip(q.off, D(SEAT_SHIFT))))
            expected = L(face, BOLT*cs(g)[0], BOLT*cs(g)[1])
            origin = tuple(x+y for x, y in zip(z.off, z.piece.add[0].rod[0]))
            assert math.dist(origin, expected) < 1e-8
            seat.append(z)
        # A parked washer left in its drawing pose would cut the forging.
        assert any(kit.meet(washer, b) for b in both)
        say(f"  washer and bolt at {g} deg, 6 mm from park", travel(seat, [D(.3), D(.068), ZERO], both+rest+arm))
    lean = [thing("neck", [rod(L(*(.30*v for v in tilt(20, g))), D(*tilt(20, g)), .5, .11)]) for g in range(0, 360, 20)]; say("neck leans 20 deg any way in the ring", {f"{n.key} into {b.key}" for n in lean for b in both+rest if kit.meet(n, b)})
    hit = set(); skip = of("pins")                                # the motors: a ball of 78, 62 wide, in an eye 90 across and 16 wide, a neck of 28 for the first 140 mm, then a body of 100
    for i, g in enumerate((100, 180, 260)):
        a = (.64, .46*cs(g)[0], .46*cs(g)[1]); B0 = (1.5, .34*cs(g+45)[0], .34*cs(g+45)[1])
        for d, w, tw in [(0, 0, 0)]+[(dd, ww, tt) for dd in (8, 15) for ww in range(0, 360, 45) for tt in (-5, 0, 5)]:
            r, x = math.radians(d), cs(w); ax = (0, -x[1], x[0]); q = B0; ct, st = cs(tw); q = (q[0], q[1]*ct-q[2]*st, q[1]*st+q[2]*ct)
            cr_ = kit._cross(ax, q); k = kit._dot(ax, q)*(1-math.cos(r)); b = tuple(q[j]*math.cos(r)+cr_[j]*math.sin(r)+ax[j]*k for j in range(3)); v = [p-o for p, o in zip(b, a)]; n = math.sqrt(sum(c*c for c in v)); v = [c/n for c in v]
            f = (-v[2]*v[0], -v[2]*v[1], 1-v[2]*v[2]); k = math.sqrt(sum(c*c for c in f)); f = [c/k for c in f]      # the eye leans with its motor and turns on the ball
            m = [thing(f"motor {g}", [ball(L(*a), .039)], [lbox(a[0]-.05, a[0]+.05, a[1]-.05, a[1]+.05, *sorted((a[2]+s*.031, a[2]+s*.05))) for s in (1, -1)]), thing(f"motor {g}", [ rod(L(*(p-.008*c for p, c in zip(a, f))), D(*f), .016, .045), rod(L(*(p+.044*c for p, c in zip(a, v))), D(*v), .096, .014), rod(L(*(p+.14*c for p, c in zip(a, v))), D(*v), n-.24, .05)])]
            hit |= {f"{z.key} into {t.key}" for z in m for t in stay(skip, no, RINGS, of("hang")) if kit.meet(z, t, ZERO, 200)}
    say("motors clear everything, arm leaning up to 15 deg any way and twisting 5", hit)
    # the ring halves on their way to the peg, before the bridge is fitted, and swinging on it: the hoist's sling is in the bolt hole next to the peg's, so a half arrives turned by 21 degrees
    hit = set(); wait = [q for q in every if (i := [g.id for g in PAGES].index(q.piece.page)) < [g.id for g in PAGES].index("hang") and q.key not in RINGS]
    for k in (0, 1):
        q = [z for z in every if z.key in RINGS and z.key.split("@")[1][0] == str(k)]; front = [z for z in every if z.key in RINGS and z.key.split("@")[1][0] < str(k)]; hit |= travel(q, [(0, .75 if k == 0 else .55, 0), ZERO], wait+front, 2)
        for g in (7, 14, 21, -7):
            r = (Y, *[(math.cos(math.radians(g))*u[0]-math.sin(math.radians(g))*u[2], 0, math.sin(math.radians(g))*u[0]+math.cos(math.radians(g))*u[2]) for u in (X, Z)]); turnit = lambda v: tuple(sum(v[i]*(r[1], Y, r[2])[i][j] for i in range(3)) for j in range(3)); M2 = tuple(turnit(m) for m in M)
            o = (PEG[0]-(c20*M2[1][0]+s20*M2[2][0]), .352-.08+.19*k, PEG[1]-(c20*M2[1][2]+s20*M2[2][2])); h = thing(f"half {k}, {g} degrees", [turned(s, M2, o) for s in HB], [turned(s, M2, o) for s in HC]); hit |= {f"{h.key} into {b.key}" for b in wait+front if kit.meet(h, b, ZERO, 400)}
    say("the ring halves go on their peg from the front, before the bridge is there, and swing to rest", hit)
    for side, sub in (("right", SUB), ("left", kit.other(SUB))):
        say(f"{side} socket: both seven-piece halves and sling clear the peg, outer first", rack_pickup(sub))
    say("on the socket stand and in the crane", on_stand([q for p in turn.P for q in p.placed]+turn.motor()[0]))
    # with the turning joint and the hub motor, which are other sub-assemblies
    joint = [q for p in turn.P for q in p.placed]; hub, what = turn.motor(); B = ("box", "boxbolts", "cable", "hublead", "lid", "saddle"); hit = set()
    for q in every:
        for o in ([*kit._steps([tuple(v*f for v, f in zip(w, q.flip)) for w in q.piece.way])] if q.piece.page in B else [])+[ZERO]: hit |= {f"{q.key} into {b.key}" for b in joint+hub if b.key != "D-201" and not (q.key == "CH-847" and b in hub) and kit.meet(q, b, o, 300)}
    say(f"the box goes together round the turning joint and the hub motor ({what}), and nothing else touches them", hit)
    say("with joint and motor it slides 0.80 m into the shoulder", travel(joint+hub, [(.8, 0, 0), ZERO], FIXED))
    return bad
def pictures():
    """Apart in three stages. The assembled drawing keeps the peg check poses."""
    from PIL import Image
    A, B = {"rim", "petals", "crown", "rimscrews", "inside", "liners", "snap", "ports", "bleed", "dustcap", "trial"}, {"ringhalf", "ringkeys", "peg", "hang", "box", "boxbolts", "lid", "saddle", "locate", "bolt"}; ims = []
    DISH = [([(2.101+.36, .25*math.cos(math.radians(g)), 14.40+.25*math.sin(math.radians(g))) for g in range(0, 360, 10)], (38, 40, 42))]      # the hollow, which the kit can't draw
    for pn, m in (("CH-846", LW[4]), ("CH-847", (1.95, .385, 14.575)), ("CH-824", (2.12, -.43, 14.645)), *((f"CH-84{i}@{k}", tuple(hung([ball(L(t, 0, b), .001)], k)[0].lo)) for k in (0, 1) for i, t, b in ((1, .26, .42), (2, .15, .32), (3, .24, .255)))):        # point the names of cables and half rings at the thing itself
        q = next(p for p in P if p.pn == pn).placed[0]; q.lo, q.hi = m, m
    for t, on, v, h in (("Shoulder socket 1: the cup and its bearing", lambda p: p.page in A or p.pn == "OR-754", (52, 10), 1250), ("Shoulder socket 2: the root's box, the ring on its peg", lambda p: p.page in B or p.pn.startswith("CH-843"), (28, 18), 1050), ("Shoulder socket 3: the bridge for the motors, cables, plugs", lambda p: p.page not in A | B and p.page != "ringlip", (318, 12), 1050)):
        f = os.path.join(kit.HERE, "sockets-apart.jpg"); kit.draw(SUB, f, only={p.pn for p in P if on(p)}, title=t, view=v, size=(1536, h), extra=DISH if "root" in t else ()); ims.append(Image.open(f).copy())
    out = Image.new("RGB", (1536, sum(i.height for i in ims))); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height
    out.save(f, quality=85)
if __name__ == "__main__":
    if "more" in sys.argv: sys.exit(bool(more()))
    try: kit.main(SUB)
    finally: "draw" in sys.argv and pictures()
