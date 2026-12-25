#!/usr/bin/env python3
"""The mast, the arm's rig: solids to size, the checks behind mast.md, and its pictures (Pillow only; plain blocks, not the look).

    python3 design/game/rig-redesign/mast.py            checks
    python3 design/game/rig-redesign/mast.py pictures   mast-*.jpg beside this file, and the painter's guides

Mast frame, metres: x to the right of somebody looking out along the forearm, f forward (away from the column), h up; 0 on the floor under the ball.
The arm is A3's frozen interfaces as blocks (design/arms/parts/README.md): t down from the ball, e out = x, f forward. B is the ball's height.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", "..")
sys.path[:0] = [os.path.join(ROOT, "design/arms"), os.path.join(ROOT, "design/torso/chest")]
import arm_pictures as P
K, box, tube, move = P.K, P.box, P.tube, P.K.move
SLATE, DEEP, YEL, STEEL, RUB, OCH = (93, 106, 120), (57, 70, 75), (246, 173, 34), (179, 185, 191), (28, 32, 37), (187, 137, 59)
EYE, REACH, BODY, BOLT_UP = 1.63, 2.35, .26, 1.5
B_LOAD, B_RING, B_WORK, B_TOP, DROP = .99, 3.00, 4.50, 7.80, .50
BED, CART = .74, 2.25                                                        # the cart's roller height and length
def bolts(pts, r=.03, h=.03): return [q for p in pts for q in tube(p, (0, 0, 1), [(0, r), (h, r)], STEEL, 6)]
def frame():
    f = box(-1.60, 1.95, -2.55, 1.20, 0, .02, DEEP)
    f += box(.34, .70, -1.80, -1.40, .06, 8.50, SLATE, .02)+box(-.70, -.34, -1.80, -1.40, .06, 8.50, SLATE, .02)
    for s in (1, -1):
        X = lambda a, b: sorted((s*a, s*b))
        f += box(*X(.24, .98), -2.06, -1.30, .02, .06, DEEP)+bolts([(s*x, y, .06) for x in (.80, .92) for y in (-1.98, -1.72, -1.46)], .035, .05)
        f += [([(s*.70, y, .06), (s*.95, y, .06), (s*.70, y, .80)], SLATE) for y in (-1.70, -1.50)]+box(*X(.70, .95), -1.72, -1.68, .06, .34, SLATE)+box(*X(.70, .95), -1.52, -1.48, .06, .34, SLATE)
        f += K.G.beam((s*.52, -1.84, 2.85), (s*.52, -2.36, .16), .20, .18, SLATE)+box(*X(.34, .70), -2.52, -2.14, .02, .08, DEEP)
        f += box(*X(.47, .57), -1.40, -1.34, .45, 8.36, STEEL)+box(*X(.38, .43), -1.40, -1.37, .45, 8.36, OCH)
    for z in (.55, 2.25, 3.95, 5.65, 7.35): f += box(-.70, .70, -1.94, -1.80, z-.13, z+.13, SLATE, .01)
    f += box(-.80, .80, -1.98, -1.34, 8.50, 8.68, SLATE, .02)+[q for x in (-.16, .16) for q in tube((x-.04, -1.52, 8.66), (1, 0, 0), [(0, .20), (.08, .20)], STEEL, 18)]
    f += box(-.42, .42, -2.50, -2.06, .10, .62, DEEP, .02)+tube((-.30, -2.28, .78), (1, 0, 0), [(0, .15), (.45, .15)], SLATE, 16)                      # oil tank, pump motor
    return f
def driver():
    """Right side: the chain's bevel box on its bracket, chain, and the two oil buttons on their post."""
    f = box(.70, 1.46, -1.62, -1.46, 2.42, 2.60, SLATE, .01)+K.G.beam((.70, -1.54, 1.95), (1.28, -1.54, 2.44), .10, .10, SLATE)+box(1.18, 1.44, -1.64, -1.38, 2.38, 2.66, DEEP, .02)
    f += tube((1.30, -1.24, 2.52), (0, 1, 0), [(0, .16), (.05, .16)], YEL, 18)+[q for x in (1.157, 1.443) for q in tube((x, -1.215, .85), (0, 0, 1), [(0, .022), (1.67, .022)], STEEL, 6)]
    return f+box(1.75, 1.85, -1.20, -1.10, .02, .88, SLATE)+box(1.65, 1.95, -1.30, -1.00, .02, .05, DEEP)+K.pitch(box(1.685, 1.915, -1.38, -.92, .90, .97, DEEP, .01), -1.15, .9, -25)+K.pitch([q for y in (-1.26, -1.04) for q in tube((1.80, y, .97), (0, 0, 1), [(0, .075), (.05, .07)], RUB, 14)], -1.15, .9, -25)
def step():
    f = box(-1.60, -.78, -1.75, -.65, .43, .51, DEEP)+box(-1.60, -.78, -.67, -.62, .45, .515, YEL)+[q for x in (-1.55, -.88) for y in (-1.70, -.75) for q in box(x-.0, x+.10, y-.05, y+.05, .02, .43, SLATE)]
    for i in (1, 2): f += box(-1.60, -.78, -.65+.36*(i-1), -.65+.36*i-.02, .51-.17*i-.04, .51-.17*i, DEEP)+box(-1.60, -.78, -.65+.36*i-.04, -.65+.36*i, .51-.17*i-.045, .51-.17*i+.005, YEL)
    f += [q for x in (-1.60, -.82) for q in K.G.beam((x+.02, -.66, .40), (x+.02, .10, .06), .10, .04, SLATE)]
    r = lambda a, b: K.G.beam(a, b, .048, .048, OCH)
    return f+[q for y in (-1.70, -1.18, -.66) for q in r((-1.57, y, .51), (-1.57, y, 1.61))]+r((-1.57, -1.72, 1.61), (-1.57, -.64, 1.61))+r((-1.57, -1.72, 1.06), (-1.57, -.64, 1.06))
def carriage(B):
    f = box(-.66, .66, -1.32, -1.20, B-.72, B+.58, YEL, .02)+[q for s in (1, -1) for z in (B-.62, B+.36) for q in box(*sorted((s*.44, s*.62)), -1.42, -1.32, z, z+.20, DEEP)]
    for s in (1, -1):
        for x0, x1 in ((.54, .70),):
            a, b = sorted((s*x0, s*x1)); side = [(-.85, B-.10), (-.10, B-.10), (0, B-.125), (.10, B-.08), (.13, B), (.10, B+.08), (0, B+.125), (-.75, B+.20), (-1.20, B+.36), (-1.20, B-.50)]
            f += [([(x, y, z) for y, z in (side if x == b else side[:1]+side[:0:-1])], YEL) for x in (a, b)]+[([(a, *p), (b, *p), (b, *q), (a, *q)], YEL) for p, q in zip(side, side[1:]+side[:1])]
    return f+box(-.26, .26, -1.72, -1.46, 9.0-B-.75, 9.0-B+.75, DEEP, .02)                                                    # the counterweight comes down as it goes up
def head(B, tip=0, open_=0, handle=0):
    """tip 90: mouth forward, to take a lying bone. open_: jaws, degrees. handle 0 closed (stands out), 90 open (hangs)."""
    f = tube((0, 0, .46), (0, 0, -1), [(0, .20), (.06, .34), (.20, .46), (.57, .46), (.57, .36), (.48, .345)], YEL, 28)+tube((0, 0, .54), (0, 0, -1), [(0, .09), (.09, .09)], STEEL, 6)
    f += [q for s in (1, -1) for q in tube((s*.45, 0, 0), (s, 0, 0), [(0, .10), (.30, .10), (.30, .13), (.34, .13)], STEEL, 18)]+box(-.24, .24, -.58, -.40, -.42, .12, YEL, .02)
    for s in (1, -1):
        n = 9; a = [math.radians(-90+180*i/n) for i in range(n+1)]; j = []
        for z0, z1, r0, r1 in ((-.32, -.15, .25, .48), (-.42, -.32, .10, .20)):
            for p, q in zip(a, a[1:]):
                c = lambda r, t, z: (s*r*math.cos(t), r*math.sin(t), z)
                j += [([c(r0, p, z), c(r1, p, z), c(r1, q, z), c(r0, q, z)], YEL if z0 > -.36 else RUB) for z in (z0, z1)]+[([c(r, p, z0), c(r, q, z0), c(r, q, z1), c(r, p, z1)], YEL if r == r1 and z0 > -.36 else RUB) for r in (r0, r1)]
        px, py, w = s*.16, -.50, math.radians(-s*open_); cw, sw = math.cos(w), math.sin(w)
        f += P.mp(j, lambda p: (px+(p[0]-px)*cw-(p[1]-py)*sw, py+(p[0]-px)*sw+(p[1]-py)*cw, p[2]))
    f += box(.40, .62, .20, .40, .22, .38, DEEP, .02)
    g = math.radians(handle); d = (math.cos(g), 0, -math.sin(g)); f += tube((.60, .30, .30), d, [(0, .035), (.35, .035)], YEL, 10)+[q for q in tube((.60+.35*d[0], .15, .30+.35*d[2]), (0, 1, 0), [(0, .022), (.30, .022)], RUB, 8)]
    return move(P.rotx(f, 0, 0, tip), (0, 0, B))
def cart(f0, prop=True):
    """f0: its end toward the mast. Rollers to 1.60, the forearm's pad 1.65..1.95, push bar outside; the neck prop drops flat when the bone leaves it."""
    f = box(-.40, .40, f0, f0+2.00, BED-.20, BED-.08, YEL, .02)+[q for y in [.05+.15*i for i in range(11)] for q in tube((-.34, f0+y+.03, BED-.045), (1, 0, 0), [(0, .045), (.68, .045)], RUB, 10)]
    f += [q for x in (-.40, .30) for y in (.10, 1.78) for q in box(x, x+.10, f0+y, f0+y+.12, .20, BED-.20, YEL)]+box(-.40, .40, f0+.05, f0+2.05, .14, .22, YEL, .01)
    f += [q for x in (-.44, .36) for y in (.25, 1.80) for q in tube((x, f0+y, .11), (1, 0, 0), [(0, .11), (.08, .11)], RUB, 16)]+[q for s in (-1, 1) for q in K.G.beam((s*.35, f0+.22, .24), (s*.35, f0+1.76, BED-.22), .06, .05, YEL)]
    f += box(-.26, .26, f0+1.66, f0+1.94, BED-.08, .876, YEL, .01)+box(-.28, .28, f0+1.65, f0+1.95, .876, .896, RUB)
    if prop: f += box(-.10, .10, f0+.52, f0+.63, BED-.06, .82, YEL)+box(-.16, .16, f0+.50, f0+.65, .82, .84, RUB)
    return f+[q for s in (1, -1) for q in K.G.beam((s*.36, f0+2.00, .62), (s*.36, f0+2.23, 1.0), .05, .05, SLATE)]+tube((-.42, f0+2.25, 1.02), (1, 0, 0), [(0, .022), (.84, .022)], RUB, 10)
def capstan(B, g): a = math.radians(g); d = (math.cos(a), math.sin(a), 0); return tube((d[0]*.40, d[1]*.40, B-1.66), d, [(0, .03), (.95, .03)], STEEL, 10)+tube((d[0]*1.10, d[1]*1.10, B-1.66), d, [(0, .042), (.40, .042)], RUB, 10)
def tiebar():
    """On the straight arm: the bar through the fist, a rod each side up to the cuff (the front one clears the thumb), a crane seat at each end."""
    f = tube((-.24, -1.0, -6.86), (0, 1, 0), [(0, .05), (.25, .05), (.25, .08), (1.90, .08), (1.90, .05), (2.05, .05)], YEL, 12)
    for s, r in ((1, .95), (-1, .80)): f += K.G.beam((-.24, s*r, -6.86), (0, s*r, -5.36), .06, .05, YEL)+tube((0, s*.56, -5.40), (0, s, 0), [(0, .02), (r-.48, .02), (r-.48, .05), (r-.46, .05)], STEEL, 10)+box(-.34, -.14, *sorted((s*(r+.13 if s > 0 else 1.0), s*(r+.23 if s > 0 else 1.10))), -6.96, -6.76, DEEP)
    return f
def glove(side, f=4.05):
    x = side*1.30; c = move(box(-.05, .05, -.05, .05, .02, .92, SLATE)+box(-.15, .15, -.15, .15, 0, .03, DEEP)+box(-.13, .13, -.12, .12, .92, 1.0, DEEP, .01), (x, f, 0))
    h = P.mp(P.hand(False, 25), lambda p: (x-side*(p[1]*.26), f+.0+p[0]*.26, 1.02-(p[2]+1.0)*.24)); return c+h+tube((x, f, 1.0), (0, 0, 1), [(0, .075), (.10, .06)], RUB, 12)
# ---- the arm, A3's frozen interfaces as blocks -------------------------------------------------------
GM, GD, IV, OC = P.GM, P.GD, P.IV, P.OC
def bone(): return P.ball((0, 0, 0), .338, STEEL)+tube((0, 0, -.28), (0, 0, -1), [(0, .11), (.17, .11)], STEEL)+box(-.15, .15, -.15, .15, -1.04, -.45, GD)+box(-.21, .21, -.21, .21, -1.55, -1.04, GD)+box(-.25, .25, -.25, .25, -1.58, -1.55, GM)+box(.08, .20, -.33, .33, -.86, -.78, GM)+tube((.15, 0, -1.07), (1, 0, 0), [(0, .30), (.41, .30)], GD, 20)
def motors():
    f = []
    for g, h in ((100, 145), (180, 225), (260, 305)):
        a = (.46*math.cos(math.radians(g)), .46*math.sin(math.radians(g)), -.64); b = (.34*math.cos(math.radians(h)), .34*math.sin(math.radians(h)), -1.5); n = math.dist(a, b); d = [(y-x)/n for x, y in zip(a, b)]; f += tube(a, d, [(0, .05), (.30, .05), (.30, .075), (n, .075)], OC, 12)
    return f
def ring(): return tube((0, 0, -1.58), (0, 0, -1), [(0, .58), (.07, .58), (.07, .54), (.09, .54), (.09, .58), (.16, .58)], P.TURN, 28)
def lower(): return box(-.36, .36, -.40, .30, -2.06, -1.74, GD)+box(-.11, .11, -.36, .30, -2.74, -2.06, GD)+[q for x in (-.12, .06) for q in tube((x, -.38, -2.0), (0, -1, 0), [(0, .035), (.10, .035)], STEEL, 8)]
def link():
    f = [q for z in (-2.75, -3.25) for q in tube((-.66, .2, z), (1, 0, 0), [(0, .20), (.06, .25), (1.26, .25), (1.32, .20)], GM, 20)]
    return f+[q for s in (1, -1) for q in box(*sorted((s*.44, s*.54)), -.02, .42, -3.30, -2.70, GD, .03)+box(*sorted((s*.26, s*.38)), -.76, 0, -3.10, -2.94, GD)]
def rams(el):
    f = []; ear = P.rotx([([(0, -.68, -3.02)], 0)], .2, -2.75, el/2)[0][0][0]
    for x in (-.32, .32):
        a = (x, -.44, -1.86); b = (x, ear[1], ear[2]); n = math.dist(a, b); d = [(q-p)/n for p, q in zip(a, b)]; f += tube(a, d, [(0, .13), (.95, .13), (.95, .06), (n, .06)], P.RAM, 14)
    return f
def spine(): return box(-.17, .17, -.30, .30, -4.22, -3.40, GD)+tube((0, 0, -4.22), (0, 0, -1), [(0, .45), (.03, .45)], GM, 24)
def tray(out=0): return box(-.45, .45, .25+out, .82+out, -4.22, -3.78, OC, .02)+[q for s in (1, -1) for q in box(*sorted((s*.45, s*.52)), .28+out, .32+out, -4.16, -3.84, RUB)]
def cooler(): return box(.64, .95, -.42, .42, -4.68, -3.72, GM, .02)
def wrist(): return tube((0, 0, -4.25), (0, 0, -1), [(0, .60), (.10, .60), (.10, .45), (.80, .45), (.80, .50), (1.05, .50)], GD, 24)+tube((0, 0, -5.3), (0, 0, -1), [(0, .43), (.50, .43)], RUB, 20)
def shells():
    R8 = lambda t, e0, e1, f0, f1, c, j: [((e0+e1)/2+p, (f0+f1)/2+q, -(t+j*((f0+f1)/2+q))) for p, q in [(w-c, -h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(w, c-h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(w, h-c) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(w-c, h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(c-w, h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(-w, h-c) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(-w, c-h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(c-w, -h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]]
    L = [(3.515, -.72, .84, -.78, .64, .2, .32), (3.90, -.925, 1.075, -.925, .925, .34, 0), (4.60, -.925, 1.075, -.925, .925, .34, 0), (5.20, -.76, .86, -.78, .80, .28, 0), (5.36, -.62, .66, -.64, .68, .22, 0)]
    G = [(-.80, 2.94), (-.52, 2.52), (.62, 2.52), (.92, 2.94), (1.02, 3.9), (-.90, 3.9)]
    return P.loft([R8(*l) for l in L], IV)+[([(e, y, -t) for e, t in (G if y < -.8 else G[::-1])], IV) for y in (-.925, -.64)]+[([(a[0], -.925, -a[1]), (b[0], -.925, -b[1]), (b[0], -.64, -b[1]), (a[0], -.64, -a[1])], IV) for a, b in zip(G, G[1:]+G[:1])]+tube((0, 0, -5.30), (0, 0, -1), [(0, .61), (.20, .61)], GD, 24)
def upper(): return P.loft([P.ring(1.78, .60, .56, .56), P.ring(2.0, .65, .60, .60), P.ring(2.50, .62, .58, .58)], IV)
def hand(curl=(66, 84, 84)):
    f = box(-.42, .44, -.56, .56, -6.50, -5.80, GD, .04)+box(.44, .60, -.62, .62, -6.44, -5.80, IV, .04)+box(.46, .58, -.55, .55, -6.62, -6.44, OC)
    for i, y in enumerate((-.42, -.14, .14, .42)):
        x, z, a = .06, -6.60, 0
        for L, g in zip((.49 if i in (0, 3) else .52, .40, .28), curl):
            a += math.radians(g); d = (-math.sin(a), -math.cos(a)); n = (math.cos(a), -math.sin(a)); c = lambda u, v: (x+d[0]*u+n[0]*v, z+d[1]*u+n[1]*v); q = [c(0, -.2), c(L-.03, -.2), c(L-.03, .2), c(0, .2)]
            f += [([(p[0], y+w, p[1]) for p in (q if w < 0 else q[::-1])], GM) for w in (-.135, .135)]+[([(p[0], y-.135, p[1]), (r[0], y-.135, r[1]), (r[0], y+.135, r[1]), (p[0], y+.135, p[1])], GM) for p, r in zip(q, q[1:]+q[:1])]; x, z = c(L, 0)
    return f+box(-.24, .10, .56, .76, -6.55, -5.95, GD, .03)
def arm(what, B, el=90, curl=(66, 84, 84)):
    f = [q for n in what if n in ("bone", "motors", "ring", "lower", "upper") for q in globals()[n]()]+(rams(el) if "rams" in what else [])+(P.rotx(link(), .2, -2.75, el/2) if "link" in what else [])
    g = [q for n in what if n in ("spine", "tray", "cooler", "wrist", "shells") for q in globals()[n]()]+(hand(curl) if "hand" in what else [])+(tiebar() if "tie" in what else [])
    return move(f+P.bend(g, el), (0, 0, B))
def at(p, B, el=0): q = P.bend([([p], 0)], el)[0][0][0] if p[2] < -3.1 else p; return (q[0], q[1], q[2]+B)
def lying(): return move(P.rotx(bone(), 0, 0, 90), (0, 0, B_LOAD))
def raising(B):
    """While its ball rises the bone's foot rolls in along the cart until it leaves the inner end. Lean from hanging, and where the foot is."""
    if B <= B_LOAD: return 90, 1.58
    a = 90.0
    while a > 0 and B-1.58*math.cos(math.radians(a-.1))-.25*math.sin(math.radians(a-.1)) >= BED: a -= .1
    f = 1.58*math.sin(math.radians(a))-.25*math.cos(math.radians(a)); return (a, f) if f > .05 else (0, 0)
# ---- checks --------------------------------------------------------------------------------------
def tris(fs): return [(q[0][0], q[0][i], q[0][i+1]) for q in fs for i in range(1, len(q[0])-1)]
sub = lambda a, b: (a[0]-b[0], a[1]-b[1], a[2]-b[2]); dot = lambda a, b: sum(x*y for x, y in zip(a, b)); cross = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def seen(eye, p, T, slack=.10):
    d = sub(p, eye); n = math.sqrt(dot(d, d))
    for a, b, c in T:
        e1, e2 = sub(b, a), sub(c, a); h = cross(d, e2); k = dot(e1, h)
        if abs(k) < 1e-12: continue
        s = sub(eye, a); u = dot(s, h)/k
        if not 0 <= u <= 1: continue
        q = cross(s, e1); v = dot(d, q)/k
        if v < 0 or u+v > 1: continue
        w = dot(e2, q)/k
        if .02 < w < 1-slack/n: return False
    return True
def pts(fs, n=6):
    out = []
    for a, b, c in tris(fs):
        m = max(1, min(40, int(max(math.dist(a, b), math.dist(b, c), math.dist(a, c))/.08)))
        out += [tuple(a[k]+(b[k]-a[k])*i/m+(c[k]-a[k])*j/m for k in range(3)) for i in range(m+1) for j in range(m+1-i)]
    return out
def body(stand, S, floor=0): return min((math.dist(p[:2], stand) for p in S if floor+.10 < p[2] < floor+1.70), default=9)-BODY
def room(A, C):
    g = {}; r = .25
    for p in C: g.setdefault(tuple(int(v//r) for v in p), []).append(p)
    best = 9
    for p in A:
        c = tuple(int(v//r) for v in p)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    for q in g.get((c[0]+i, c[1]+j, c[2]+k), ()): best = min(best, math.dist(p, q))
    return best
RIG = lambda B, tip=0, open_=0, handle=0: frame()+driver()+step()+carriage(B)+head(B, tip, open_, handle)
B1, B2, B3 = B_RING, B_WORK, B_TOP
RINGED, ELBOW = ["bone", "motors", "ring", "lower"], ["bone", "motors", "ring", "lower", "link", "spine"]
LIMB = ELBOW+["rams", "tray", "cooler", "wrist"]; ALL = LIMB+["hand", "shells", "tie", "upper"]; HALF = (30, 38, 38)
r_ = lambda n, g, B, t: (n*math.cos(math.radians(g)), n*math.sin(math.radians(g)), B-t)
def tip(i): q = min((p for f in hand(HALF) for p in f[0] if abs(p[1]-(-.42+.28*i)) < .14 and p[2] < -6.6), key=lambda p: p[0]); return (q[0], -.42+.28*i, q[2])
STEPS = [  # name, scene, stand (x, f), floor under the feet, points to be seen and reached, points only to be seen
    ("2 roll the bone in", lambda: RIG(B_LOAD, 90, 80, 90)+cart(.65)+move(lying(), (0, .6, 0)), (0, 3.45), 0, [(.25, 2.85, 1.04)], [(0, .10, B_LOAD+.40)]),
    ("3 close the head", lambda: RIG(B_LOAD, 90, 80, 90)+cart(.05)+lying(), (1.45, .55), 0, [(.60, .05, B_LOAD+.30)], [(.30, .30, B_LOAD+.16)]),
    ("4 haul the bone up", lambda: RIG(1.9, raising(1.9)[0])+cart(.05, False)+move(P.rotx(bone(), 0, 0, raising(1.9)[0]), (0, 0, 1.9)), (1.35, -.40), 0, [(1.157, -1.215, 1.4)], [(.56, 1.07*math.sin(math.radians(raising(1.9)[0])), 1.9-1.07*math.cos(math.radians(raising(1.9)[0])))]),
    ("5 pull the cart away", lambda: RIG(B1)+cart(.05, False)+arm(["bone"], B1), (0, 2.85), 0, [(.25, 2.25, 1.04)], [(.10, .25, B1-1.56)]),
    ("6 motors, ring: outer side", lambda: RIG(B1)+arm(["bone", "motors", "ring"], B1), (1.20, .60), 0, [r_(.58, 10, B1, 1.66), r_(.58, 80, B1, 1.66), r_(.38, 305, B1, 1.42)], []),
    ("6 motors, ring: inner side", lambda: RIG(B1)+arm(["bone", "motors", "ring"], B1), (-1.10, .75), 0, [r_(.58, 170, B1, 1.66), r_(.41, 145, B1, 1.42), r_(.42, 200, B1, 1.0)], []),
    ("6 motors, ring: from the step", lambda: RIG(B1)+arm(["bone", "motors", "ring"], B1), (-1.05, -.95), .51, [r_(.58, 260, B1, 1.66), r_(.41, 225, B1, 1.42)], []),
    ("7 capstan, one end", lambda: RIG(B1)+arm(["bone", "motors", "ring"], B1)+capstan(B1, 50), (1.35, .85), 0, [r_(1.30, 50, B1, 1.66)], [r_(.58, 30, B1, 1.66)]),
    ("7 capstan, other end", lambda: RIG(B1)+arm(["bone", "motors", "ring"], B1)+capstan(B1, 130), (-.70, 1.45), 0, [r_(1.30, 130, B1, 1.66)], [r_(.58, 110, B1, 1.66)]),
    ("8 haul up to work", lambda: RIG(4.0)+arm(RINGED[:3], 4.0), (1.35, -.40), 0, [(1.157, -1.215, 1.5)], [r_(.58, 340, 4.0, 1.66)]),
    ("9 lower bone, bolts from below", lambda: RIG(B2)+arm(RINGED, B2), (1.25, .60), 0, [r_(.40, 30, B2, 1.745), r_(.40, 60, B2, 1.745)], []),
    ("9 the same, inner side", lambda: RIG(B2)+arm(RINGED, B2), (-1.25, .60), 0, [r_(.40, 150, B2, 1.745)], []),
    ("10 roll the forearm in", lambda: RIG(B2)+arm(ELBOW, B2)+cart(-.45, False), (0, 2.45), 0, [(.25, 1.80, 1.04)], [(.30, .44, B2-2.74)]),
    ("11 draw the axles in", lambda: RIG(B2)+arm(ELBOW, B2)+cart(-.45, False), (1.55, .40), 0, [(.67, .20, B2-2.75), (.67, .554, B2-3.104)], []),
    ("12 rams, upper pins, hoses", lambda: RIG(B2)+arm(ELBOW+["rams"], B2)+cart(-.45, False), (1.30, -.15), 0, [(.44, -.42, B2-1.86)], []),
    ("12 the same from the step", lambda: RIG(B2)+arm(ELBOW+["rams"], B2)+cart(-.45, False), (-1.05, -1.05), .51, [(-.44, -.42, B2-1.86), (-.12, -.48, B2-2.0)], []),
    ("13 oil up and down", lambda: RIG(B2)+arm(ELBOW+["rams"], B2, 100)+cart(-.45, False), (1.55, -.35), 0, [(1.80, -1.20, .95), (1.80, -.98, .99)], [(.67, .20, B2-2.75), at((.43, 0, -4.23), B2, 100)]),
    ("14 pull the tray down", lambda: RIG(B2)+arm(ELBOW+["rams"], B2)+move(P.bend(tray(.45), 90), (0, 0, B2)), (1.20, 1.60), 0, [at((.52, .75, -4.0), B2, 90)], [at((.30, .28, -4.225), B2, 90)]),
    ("15 cooler, wrist and hand", lambda: RIG(B2)+arm(LIMB+["hand"], B2, 90, (0, 0, 0)), (1.35, 3.45), 0, [at((.95, .1, -4.6), B2, 90), at((.60, 0, -6.1), B2, 90), at((.27, .42, -6.9), B2, 90), at((.27, -.42, -6.9), B2, 90)], []),
    ("16 forearm shells, latches", lambda: RIG(B2)+arm(LIMB+["hand", "shells"], B2, 90, (0, 0, 0)), (1.85, 1.60), 0, [at((1.07, .2, z), B2, 90) for z in (-3.95, -4.55)]+[at((.86, .2, -5.15), B2, 90)], []),
    ("17 glove, left arm", lambda: RIG(B2)+arm(LIMB+["hand", "shells", "tie"], B2, 90, HALF)+glove(-1)+glove(1), (-1.75, 4.85), 0, [(-1.30, 4.05, 1.15)], [at((-.30, .70, -6.86), B2, 90), at(tip(0), B2, 90), at(tip(3), B2, 90)]),
    ("18 upper shells: outer side", lambda: RIG(B2)+arm(ALL, B2), (1.45, .35), 0, [(.62, .10, B2-1.90), (.62, .10, B2-2.45)], []),
    ("18 upper shells: front", lambda: RIG(B2)+arm(ALL, B2), (1.35, 1.35), 0, [(.35, .59, B2-1.90)], []),
    ("18 upper shells: back, from the step", lambda: RIG(B2)+arm(ALL, B2), (-1.05, -1.25), .51, [(-.40, -.59, B2-1.95), (-.62, -.1, B2-2.4)], []),
    ("19 haul to the top", lambda: RIG(6.5)+arm(ALL, 6.5), (1.35, -.40), 0, [(1.157, -1.215, 1.5)], [(.62, 0, 6.5-2.2), at((1.08, 0, -4.2), 6.5, 90)]),
    ("20 let it sink straight", lambda: RIG(B3)+arm(ALL, B3, 45), (1.55, -.35), 0, [(1.80, -1.20, .95)], [(.67, .2, B3-2.75), at((1.08, 0, -4.2), B3, 45)]),
    ("21 open the head, from the crane's deck", lambda: RIG(B3)+arm(ALL, B3, 0), (2.70, 0), B3-2.12, [(.95, .30, B3+.30), (.60, .30, B3-.05)], [(.45, .10, B3-.22)]),
]
def checks():
    bad = 0
    print("Stands: reach from the eye (at most %.2f), look up or down, sight, room round the body" % REACH)
    for name, scene, (x, y), fl, need, see in STEPS:
        S = scene(); T = tris(S); e = (x, y, fl+EYE); solid = [p for p in pts(S)]; r = max(math.dist(e, p) for p in need); up = max(need, key=lambda p: abs(p[2]-e[2])); a = math.degrees(math.atan2(up[2]-e[2], math.dist(up[:2], e[:2])))
        v = [seen(e, p, T) for p in need]; w = [seen(e, p, T) for p in see]; b = body((x, y), solid, fl); ok = r <= REACH and all(v) and all(w) and b >= 0; bad += not ok
        print(f"  {'ok ' if ok else 'BAD'} {name:42} stand ({x:5.2f}, {y:5.2f}) reach {r:.2f} look {a:+3.0f}  sees {sum(v)}/{len(v)} parts, {sum(w)}/{len(w)} load  room {b:.2f}")
    fixed = pts(frame()+step()+driver()); out = []; free = next(b/100 for b in range(110, 320) if raising(b/100) == (0, 0)); lean = raising(free-.01)[0]
    for i in range(0, 33):
        B = B_LOAD+.02+(free-B_LOAD)*i/32; q = pts(move(P.rotx(bone(), 0, 0, raising(B)[0]), (0, 0, B))); out.append(room(q, [p for p in pts(cart(.05, False)) if p[2] < BED-.06 or p[1] > 2.0]+fixed))
    print("Bone going up: %.2f clear of the cart's frame and the mast; its foot leaves the cart at ball %.2f, leaning %.0f degrees" % (min(out), free, lean))
    for B, bends, what, why in ((B_WORK, range(90, 101, 5), ["link", "spine", "rams"], "lifting off the cart"), (B_WORK, (90,), ALL, "finished, bent 90"), (B_TOP, range(0, 91, 5), ALL, "sinking straight")):
        qs = [pts(arm([w for w in what if w != "upper"], B, b)) for b in bends]; print("Forearm %s: lowest %.2f, nearest the frame and carriage %.2f" % (why, min(min(p[2] for p in q) for q in qs), min(room([p for p in q if p[2] < B-1.75], fixed+pts(carriage(B))) for q in qs)))
    print("Elbow over the cart, forearm on its pad: %.2f" % room(pts(arm(["link", "lower", "rams"], B_WORK)), pts(cart(-.45, False))))
    low = min(p[2] for p in pts(arm(ALL, B_TOP, 0))); print("At the top: lowest %.2f, %.2f after the arm drops %.2f out of the head (its ball needs %.2f)" % (low, low-DROP, DROP, .338+.11))
    leg = [(x, s*y, B_TOP+z/20) for x in (.09, .19) for s in (1, -1) for y in (.64, .72) for z in range(-19, 12)]; toe = [(x, s*y/50, B_TOP-t) for x in (.09, .19) for s in (1, -1) for y in range(15, 36) for t in (.87, .95)]
    print("Crane tongs: legs to head, jaws opening and fork %.2f, toes to motors %.2f" % (min(room(leg, pts(carriage(B_TOP)+head(B_TOP, 0, o, 0))) for o in range(0, 81, 20)), room(toe, pts(move(motors(), (0, 0, B_TOP))))))
    line = [(-.24, y, z/20) for y in (1.13, -1.05) for z in range(24, 190)]; print("Crane lines to the tie bar's ends: %.2f" % room(line, fixed+pts(carriage(B_TOP)+head(B_TOP)+arm([w for w in ALL if w != "tie"], B_TOP, 0))))
    print("Jaws swinging under the fork: %.2f" % min(room(pts([q for q in head(0, 0, o) if max(p[2] for p in q[0]) <= -.149]), pts(carriage(0))) for o in range(0, 81, 10)))
    man = lambda g, s: (1.35*math.cos(math.radians(g))+s*.45*math.sin(math.radians(g)), 1.35*math.sin(math.radians(g))-s*.45*math.cos(math.radians(g))); print("Capstan walk, bar at 50 to 130 degrees, either side of the bar: room %.2f; 80 in and 60 back is %.1f m" % (min(body(man(g, s), fixed) for g in range(50, 131, 5) for s in (1, -1)), 1.4*math.radians(140)))
    print("Uprights 1:%.0f, carriage top %.2f under the crown at 8.50, floor %.2f x %.2f, top %.2f" % (8.44/.36, B_TOP+.58, 3.55, 2.55+4.70, 8.86)); print("BAD: %d" % bad if bad else "all stands ok"); return bad
if __name__ == "__main__":
    if "pictures" in sys.argv: import mast_pictures; mast_pictures.main()
    else: sys.exit(1 if checks() else 0)
