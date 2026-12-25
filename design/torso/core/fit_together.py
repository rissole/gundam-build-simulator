#!/usr/bin/env python3
"""Do the power core's door, heart, coils and shell fit each other as really designed? Plain geometry, no game.
Run: python3 design/torso/core/fit_together.py

Installed axes, millimetres: x right, y forward, z up, angles from behind, anticlockwise from +X. The door, heart, coil, lead, cap, nose
disc, plug fork and catch nose are imported from their own check scripts. The rest of the shell exists piece by piece only as numbers: written here
once, from shell.md and model-briefs/06-shell.md and 07-ring.md (the plug's nut and bush are placed by their sizes against the fork).
How: one body is cut into ever smaller boxes, the box that could lie nearest the other body first, until none can come `tol` nearer than the best
point found (0.2 to 2 mm by the size of the pieces, or 0.3 of the gap). So a bite over 1 mm shows, and a gap reads at most that much too big.
It can't see: bits of a door piece under 2 mm across; what happens between two steps of a move; broken edges, the button's 1 mm dome, the laps
between ring quarters, the foot's gussets, threads (left out or plain); the catch hook between pin and nose (taken as a 12 mm bar, and
as long as its body, 66); play, sag, or rubber and copper giving way. A gap past the edge of a cut may read too small, never too big."""
import copy, heapq, math, sys, time
import core_checks as K, door_checks as DR, heart_checks as H, coil_checks as C, shell_checks as S
from heart_checks import R, D, X, cs
from coil_checks import B
hyp, NO = math.hypot, 1e9; good = []

# ---- shapes: a signed distance for each of heart_checks' and coil_checks' solids -----------
def prim(s):
    if callable(s): return s
    if isinstance(s, R):
        r0, r1, (cx, cz) = s.r0 or -NO, s.r1, s.c; ym, yh = (s.y0+s.y1)/2, (s.y1-s.y0)/2
        def tube(x, y, z):
            r = hyp(x-cx, z-cz); a = max(r-r1, r0-r); b = abs(y-ym)-yh; return hyp(a, b) if a > 0 and b > 0 else max(a, b)
        if s.mid is None: return tube
        (c, d), half = cs(s.mid), math.radians(s.half)
        def part_of(x, y, z):
            e = abs(math.atan2(z*c-x*d, x*c+z*d))-half; r = hyp(x, z); return max(tube(x, y, z), r*math.sin(e) if abs(e) < math.pi/2 else math.copysign(r, e))
        return part_of
    if isinstance(s, X):
        def bar(x, y, z):
            a = max(s.x0-x, x-s.x1); b = hyp(y-s.y, z-s.z)-s.r if s.r else max(abs(y-s.y)-s.h[0], abs(z-s.z)-s.h[1], hyp(x, z)-149); return hyp(a, b) if a > 0 and b > 0 else max(a, b)
        return bar
    c, d = cs(s.a)
    if isinstance(s, D):
        def pin(x, y, z):
            u = x*c+z*d; a = max(s.r0-u, u-s.r1); b = hyp(z*c-x*d-s.off, y-s.y)-s.r; return hyp(a, b) if a > 0 and b > 0 else max(a, b)
        return pin
    def block(x, y, z):
        u, v = x*c+z*d, z*c-x*d; k = (max(s.u0-u, u-s.u1), max(s.v0-v, v-s.v1), max(s.y0-y, y-s.y1)); m = max(k); return max(hyp(*(max(0, i) for i in k)) if m > 0 else m, hyp(u, v)-s.rmax)
    return block
def moved(s, y):
    if callable(s): return s                                                                    # only the ring has these, and it stays
    s = copy.copy(s)
    for k in ("y0", "y1") if hasattr(s, "y0") else ("y",): setattr(s, k, getattr(s, k)+y)
    return s
def depth(s):
    """No point of a solid lies deeper in it than this."""
    if callable(s): return s.deep
    if isinstance(s, R): return min(s.r1, (s.y1-s.y0)/2)
    return min(s.r, (s.r1-s.r0)/2) if isinstance(s, D) else s.r or min(s.h) if isinstance(s, X) else min(s.u1-s.u0, s.v1-s.v0, s.y1-s.y0)/2
def zrod(x0, y0, z0, z1, r): f = lambda x, y, z: max(hyp(x-x0, y-y0)-r, z0-z, z-z1); f.deep = r; return f
class Part:
    def __init__(p, id, add, cut=(), y=0):
        p.id, p.add, p.cut = id, [moved(s, y) for s in add], [moved(s, y) for s in cut]; a = [prim(s) for s in p.add]
        c = sorted(((depth(s), prim(s)) for s in p.cut), key=lambda t: -t[0])
        def f(x, y, z, only=None):
            v = only(x, y, z) if only else min([k(x, y, z) for k in a]) if len(a) > 1 else a[0](x, y, z)
            for deep, k in c:
                if v >= deep: break
                v = max(v, -k(x, y, z))
            return v
        p.f = f
def bodies(parts):
    """Boxes to search, one round each solid: (id, frame, low corner, high corner, test in its frame, key)."""
    out = []
    for p in parts:
        for s in p.add:
            a, u, v, y = 0, None, None, None
            if isinstance(s, R):
                y = (s.y0, s.y1)
                if s.half and s.half < 80: a = s.mid; h = math.radians(s.half); u, v = (s.r0*math.cos(h), s.r1), (-s.r1*math.sin(h), s.r1*math.sin(h))
                else: u, v = ((k-s.r1, k+s.r1) for k in s.c)
            elif isinstance(s, D): a, u, v, y = s.a, (s.r0, s.r1), (s.off-s.r, s.off+s.r), (s.y-s.r, s.y+s.r)
            elif isinstance(s, X): h, k = s.h or (s.r, s.r); u, v, y = (s.x0, s.x1), (s.z-k, s.z+k), (s.y-h, s.y+h)
            else: a, u, v, y = s.a, (s.u0, s.u1), (s.v0, s.v1), (s.y0, s.y1)
            c, d = cs(a); out.append((p.id, ((0, 0, 0), (c, 0, d), (-d, 0, c), (0, 1, 0)), *zip(u, v, y), lambda u, v, w, f=p.f, g=prim(s), c=c, d=d: f(u*c-v*d, w, u*d+v*c, g), (p, s)))
    return out
def door(P, deg=0):
    out = []
    for p in P:
        def at(u, w, d): x, z = DR.world(p, u, w); q = K.swing((K.AX+x/1000, K.AY+z/1000, K.SEAT+d/1000), deg); return 1000*(q[0]-K.AX), 1000*(13-q[2]), 1000*(q[1]-K.AY)
        o = at(0, 0, 0); e = [tuple(i-j for i, j in zip(at(*k), o)) for k in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]; b, f = p[4], p[5]
        r0 = next(r for r in range(400) if any(f(r*cs(a)[0], r*cs(a)[1], d) for a in range(0, 360, 15) for d in (0, 5)))-1 if p[0] in ("PC-514", "PC-515") else -NO      # the two rubbers are rings: skip their middles
        out.append((p[0], (o, *e), b[::2], b[1::2], lambda u, w, d, f=f, r0=r0: r0-hyp(u, w) if hyp(u, w) < r0 else -1 if f(u, w, d) else 0, p))
    return out
def plain(id, test, x, y, z): return (id, ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), *zip(x, y, z), lambda x, y, z: -1 if test(S.rig(x/1000, y/1000, z/1000)) else 0, (id, x, y, z))
def node(A, c, h):
    """A box of body A: middle, half sizes, half diagonal, is its middle solid, its two halves (made when needed). None if nothing of A is in it."""
    at = A[4]; a, m, big = at(*c), hyp(*h), max(h)
    if a > m: return None
    if a == 0 and big < 4:                                                                      # a yes-or-no shape: look every 2 mm or closer
        q = (-.75, -.25, .25, .75) if big > 1.5 else (-.5, .5)
        if not any(at(c[0]+i*h[0], c[1]+j*h[1], c[2]+l*h[2]) < 0 for i in q for j in q for l in q): return None
    return [c, h, m, a < 0, None]
def halves(A, n):
    if n[4] is None:
        i = n[1].index(max(n[1])); h = n[1][:]; h[i] /= 2; n[4] = []
        for s in (-h[i], h[i]): c = n[0][:]; c[i] += s; n[4].append(node(A, c, h))
        n[4] = [k for k in n[4] if k]
    return n[4]
TREE = {}                                                                                       # boxes are kept from step to step of a move
def gap(As, Bs, best=NO, tol=.5, shift=(0, 0, 0)):
    """Least distance from bodies As, moved by shift, to parts Bs, if under `best`: (mm, id, id, where). Below 0: how deep they bite."""
    heap, num, got = [], 0, None; sx, sy, sz = shift; aim = lambda: best-max(tol, .3*min(best, 100)) if best < NO else NO
    for A in As:
        if A[5] not in TREE: TREE[A[5]] = (node(A, [(i+j)/2 for i, j in zip(A[2], A[3])], [(j-i)/2 for i, j in zip(A[2], A[3])]), A)
    new = [(A, TREE[A[5]][0], Bs) for A in As if TREE[A[5]][0]]
    while True:
        for A, n, act in new:
            o, e, g, k = A[1]; (u, v, w), m, goal = n[0], n[2], aim(); x, y, z = o[0]+u*e[0]+v*g[0]+w*k[0]+sx, o[1]+u*e[1]+v*g[1]+w*k[1]+sy, o[2]+u*e[2]+v*g[2]+w*k[2]+sz
            keep, low, b = [], NO, None
            for q in act:
                f = q.f(x, y, z)
                if f-m < goal: keep.append(q)
                if f < low: low, b = f, q
            if not keep: continue
            if n[3] and low < best: best, got = low, (A, n[0], b)
            num += 1; heapq.heappush(heap, (low-m, num, A, n, keep))
        if not heap: break
        key, _, A, n, act = heapq.heappop(heap)
        if key >= aim(): break
        new = [(A, k, act) for k in halves(A, n)] if n[2] >= max(tol, .3*min(key, 100))/2 else ()
    if not got: return (best, "", "", None)
    A, c, b = got; o, e, g, k = A[1]; step = tol; at = lambda c: [o[i]+c[0]*e[i]+c[1]*g[i]+c[2]*k[i] for i in range(3)]; far = lambda p: b.f(p[0]+sx, p[1]+sy, p[2]+sz)
    while step > .005:                                                                          # walk the last bit to the surface
        for i, s in ((i, s) for i in range(3) for s in (-step, step)):
            q = c[:]; q[i] += s; p = at(q)
            if A[2][i] < q[i] < A[3][i] and far(p) < best-1e-6 and A[4](*q) < 0: best, c = far(p), q; break
        else: step /= 2
    return best, A[0], b.id, at(c)
def say(ok, text): good.append(bool(ok)); print(("ok   " if ok else "NO   ")+text)
def show(g): return "%.1f mm %s / %s at (%.0f, %.0f, %.0f)" % (g[0], g[1], g[2], *g[3]) if g[3] else "nothing within %.1f mm" % g[0]
def along(steps, As, Bs, way, best=NO, tol=.5):
    w = (best, "", "", None); t = 0
    for s in steps:
        g = gap(As, Bs, w[0], tol, tuple(s*k for k in way))
        if g[3]: w, t = g, s
    return w, t
pick = lambda P, *ids: [p for p in P if p[0] in ids]; but = lambda P, *ids: [p for p in P if p[0] not in ids]; rod = lambda r, a, y0, y1, rr: R(0, rr, y0, y1, at=(r, a))
blk = lambda a, u0, u1, v0, v1, y0, y1: B(a, u0, u1, v0, v1, y0, y1, NO)
# ---- the ring, from 07-ring.md --------------------------------------------------------------
def ring():
    """Cuts that are open at a face run far past it, or the distance there would read too small."""
    P = []
    for m in (0, 90, 180, 270):
        cut = [blk(m, 300, 700, *sorted((s*43, s*124)), -1400, -1092) for s in (1, -1)]+[D(300, 439, -1100, m+s*22.5, 0, 23) for s in (1, -1)]+[blk(m+s*22.5, 300, 439, -8, 8, -1400, -1100) for s in (1, -1)]+[rod(445, m, -1400, -1120, 15), rod(445, m, -1400, -900, 8.5)]
        if m == 180: cut += [zrod(-420, -1120, *z, 11) for z in ((35, 80), (90, 132), (-80, -35), (-132, -90))]
        floor = [rod(330, m+s*45, -1400, -1050, 14) for s in (1, -1)]+[rod(290, m+s*45, -1400, -1033, 6) for s in (1, -1)]+[rod(360, m+s*22, -1400, -1047, 14) for s in (1, -1)]
        P += [Part("PC-241", [R(400, 420, -1140, -1030, m, 45), R(400, 470, -1140, -1030, m, 38)], cut), Part("PC-241 floor", [R(190, 401, -1060, -1030, m, 45)], floor)]
        P += [Part("PC-242", [D(400, 439, -1100, m+s*22.5, 0, 23)], [D(300, 500, -1100, m+s*22.5, 0, 19), blk(m+s*22.5, 300, 500, -8, 8, -1400, -1100)]) for s in (1, -1)]
        P += [Part("PC-H16-CAPTIVE", [rod(445, m, -1136, -1120, 12), rod(445, m, -1120, -1010, 8)]), Part("PC-H16X30", [rod(330, m+45, -1059, -1050, 12)]), Part("PC-D12X25", [rod(290, m+45, -1058, -1033, 6)])]
    P += [Part("PC-H16X30", [rod(360, a, -1056, -1047, 12)]) for a in (248, 292, 158, 202)]
    return P+[Part("PC-244", [zrod(-420, -1120, *z, 11)], [zrod(-420, -1120, z[0]-99, z[1]+99, 8.25)]) for z in ((35, 43), (124, 132), (-43, -35), (-132, -124))]
# ---- a cradle, y from its coil's middle, from 06-shell.md -----------------------------------
def cradle(y=0):
    tab = lambda a, s: blk(a, 306, 318, -20, 20, *sorted((s*61, s*98))); wide = lambda u: 7+(312-u)/10; each = [(a, s) for a in (243, 297) for s in (1, -1)]
    P = [Part("PC-216", [R(302, 322, -62, 62, 270, 31), blk(270, 322, 390, -10, 10, -62, 62)]+[R(321, 390, -22, 22, a, 1) for a in (240, 300)]+[R(375, 390, -22, 22, a, 5.5) for a in (235.5, 304.5)]+[tab(a, s) for a, s in each],
        [D(200, 310, 0, a, 0, 11.2) for a in (250, 290)]+[D(200, 400, 0, a, 0, 6) for a in (250, 290)]+[blk(a, 306+4*k, 310+4*k, -7.2, 7.2, *sorted((s*80, s*(82+wide(306+4*k))))) for a, s in each for k in range(3)], y), Part("PC-217", [blk(270, 292, 306, -9, 9, -20, 20)], (), y)]
    P += [Part("H-12030", [D(363, 375, 0, a, 0, 9)], (), y) for a in (232, 308)]
    P += [Part("PC-222", [blk(a, 284, 292, -7, 7, *sorted((s*82, s*98)))]+[blk(a, 292+7*k, 299+7*k, -7, 7, *sorted((s*82, s*(82+wide(292+7*k))))) for k in range(6)], (), y) for a, s in each]           # its slope in six steps, each as thick as at its inner end
    for s in (1, -1): P += [Part("PC-215", [R(270, 390, *sorted((s*62, s*82)), 270, 38), R(378, 390, *sorted((s*82, s*100)), 270, 36)], [rod(288, 270, *sorted((s*1, s*70.5)), 11.2), rod(288, 270, *sorted((s*1, s*200)), 6)]+[blk(a, 305.8, 318.2, -20.2, 20.2, *sorted((s*1, s*200))) for a in (243, 297)], y)]
    return P+[Part("PC-218 saddle", [D(300, 310, 0, a, 0, 11), D(310, 320, 0, a, 0, 6)], (), y) for a in (250, 290)]+[Part("PC-218 wall", [rod(288, 270, *sorted((s*59.5, s*69.5)), 11), rod(288, 270, *sorted((s*69.5, s*79.5)), 6)], (), y) for s in (1, -1)]
# ---- the front contact, from 07-ring.md, and what stands round it ----------------------------
TIPS = ((0, 0), (110, 45), (110, 165), (110, 285))
def contact():
    P = [Part("PC-251", [R(0, 150, 262, 290), blk(270, 0, 352, -90, 90, 262, 290), blk(45, 0, 250, -30, 30, 262, 290)]), Part("PC-252", [blk(270, 250, 378, -80, 80, 290, 314), R(378, 390, 290, 400, 270, 12), D(389, 394.5, 345, 270, 0, 14.8)])]
    P += [Part("PC-256", [R(95, 125, 290, 300, 45, 120), blk(45, 110, 260, -22, 22, 290, 300), blk(45, 250, 260, -22, 22, 290, 424)]), Part("PC-257", [R(0, 35, 290, 300), blk(90, 30, 78, -4, 4, 290, 485)])]
    P += [Part("PC-258", [blk(45, 260, 300, -22, 22, 366, 404), blk(45, 260, 272, -22, 22, 346, 424)], [D(278, 400, 385, 45, 0, 13)]), Part("PC-H8X20", [D(272, 280, y, 45, 0, 6.5) for y in (355, 415)]), Part("H-12050", [R(0, 12, 247.5, 262, at=C.spot(300, s*50, 270)) for s in (1, -1)])]
    for r, a in TIPS: P += [Part("PC-253", [rod(r, a, 262, 268, 21), rod(r, a, 268, 330, 16)]), Part("PC-214", [rod(r, a, 300, 312, 24.25)]), Part("PC-254", [rod(r, a, 239, 268, 10)])]
    return P
def skins(a, h): return [Part("PC-203" if a == 270 else "PC-231" if a == 90 else "PC-225", [R(390, 420, -1030, 570, a, h)], [D(300, 395, 345, 270, 0, 15)] if a == 270 else ())]
def near_and_lid():
    x, z = 330*cs(45)[0], 330*cs(45)[1]; pocket = [t for y in ((-1200, -1017), (-1013, -900), (400, 553), (557, 700)) for t in (rod(330, 45, *y, 11), blk(0, x-300, x, z-11, z+11, *y))]          # from both faces, open towards -X
    near = skins(3.6, 43.2)+[Part("PC-226", [R(300, 390, *y, 3.6, 43.2)], pocket) for y in ((-1030, -1000), (540, 570))]+[Part("PC-206", [blk(46.8, 352, 416, -8, 0, y-11, y+11)]) for y in (-1015, 555)]
    e = 1000*hyp(*S.E); near += [Part("PC-227", [R(362, 390, 1000*y-13, 1000*y+13, 8, 26)]) for y in S.RIB_Y]+[Part("PC-228", [R(e, 398, 1000*y-30, 1000*y+30, 43.4, 3.1)]) for y in S.CATCH_Y]
    lid = skins(90, 43.2)+[Part("PC-232", [R(300, 390, *y, 90, 43.2)]) for y in ((-1030, -1000), (540, 570))]+[Part("PC-206", [blk(46.8, 352, 416, 0, 8, y-11, y+11)]) for y in (-1015, 555)]+[Part("PC-227", [R(362, 390, 1000*y-13, 1000*y+13, 90, 26)]) for y in S.RIB_Y]
    return near, lid
def in_hook(q):
    """The catch hook across the axis: its nose as shell_checks has it, and a 12 mm bar from there to its pin."""
    x, z = q[0]-K.AX, q[1]-K.AY; c = False; n = S.NOSE
    for (a, b), (e, f) in zip(n, n[1:]+n[:1]):
        if (b > z) != (f > z) and x < a+(z-b)/(f-b)*(e-a): c = not c
    (a, b), (e, f) = S.PIVOT, (.263, .279); t = min(1, max(0, ((x-a)*(e-a)+(z-b)*(f-b))/((e-a)**2+(f-b)**2))); return c or hyp(x-a-t*(e-a), z-b-t*(f-b)) < .006
def hooks(): return [plain("PC-234", in_hook, (218, 273), (1000*y-33, 1000*y+33), (262, 310)) for y in S.CATCH_Y]
def of(P, y=0, only=lambda p: True): return [Part(p["part"], p["add"], p["cut"], y) for p in P if only(p)]

def main():
    import random
    t0 = time.time(); rnd = random.Random(4); HP, CP, LP, EP = H.pieces(), C.coil(), C.lead(), C.cap(); RG, FC = ring(), contact(); heart = of(HP); rear = of(HP, 0, lambda p: p["y"][0] < -940); front = of(HP, 0, lambda p: p["y"][1] > 200)
    shut, drawn = DR.pieces(0), DR.pieces(DR.TURN); out = lambda p: max(hyp(*DR.world(p, u, w)) for u in p[4][:2] for w in p[4][2:4])   # how far out a door piece can reach
    print("0 IS IT ME? Known contacts and the designers' own tests"); bad = 0
    for P, own in ((HP, H.inside), (CP, C.inside), (LP, C.inside), (EP, C.inside)):
        for p, q in zip(P, of(P)):
            for s in p["add"]:
                for w in s.points(24): w = [k+rnd.uniform(-3, 3) for k in w]; f = q.f(*w); bad += abs(f) > .1 and (f < 0) != own(p, w)
    say(bad == 0, "my distances and the designers' own tests agree on what is inside, at 24 points round every solid of heart, coil, lead and cap: %d differ" % bad)
    c = S.contact(); bad = {}
    for _ in range(20000):
        x, y, z = rnd.uniform(-150, 220), rnd.uniform(236, 490), rnd.uniform(-389, 220); f, i = min((p.f(x, y, z), p.id) for p in FC); mine = f < 0
        if abs(z-x) < 33 and 345 < y < 425 and 255 < (x+z)*.7071 < 281: continue                 # contact() draws the socket's floor and two screws plainer
        if abs(f) > 1 and mine != bool(c(math.hypot(x, z)/1000, math.degrees(math.atan2(z, x)) % 360, x/1000, y/1000, z/1000)): bad[i] = bad.get(i, 0)+1
    say(not bad, "front contact from the brief and shell_checks' contact(): 20000 points, differing %s" % (bad or "none"))
    g = gap(door(pick(shut, "PC-515")), rear, tol=2); seat = min(p[4][4] for p in shut if out(p) > 190 and p[0] not in ("PC-514", "PC-515"))
    h = gap(door(pick(shut, "PC-514")), [p for p in RG if "floor" in p.id], tol=2); say(abs(g[0]+5) < .1 and seat == 0 and abs(h[0]+3) < .1, "door's seat on the ring's floor at Y -1060; heart's rubber presses %s; outer seal presses %s" % (show(g), show(h)))
    print("1 DOOR AND HEART"); w, line = [], []
    for name, ids in (("cover", ("PC-545", "PC-540", "PC-541", "PC-542", "PC-543", "PC-544", "PC-F8X16", "PC-F12X25")), ("windows", ("PC-511", "PC-512", "PC-513")), ("outer seal", ("PC-514",)), ("grab bar", ("PC-505",)), ("all else", None)):
        g = gap(door(pick(shut, *ids) if ids else but(shut, "PC-515")), rear); w.append(g); line.append("%s %s" % (name, show(g)))
    s = gap(door(but(shut, "PC-515")), [p for p in rear if p.id in ("H-12030", "W-12")]); say(min(w)[0] > .5, "shut and latched: %s; to the heart's bar screws %s" % ("; ".join(line), show(s)))
    B2 = RG+rear; sw, ts = (NO, "", "", None), 0; free = but(drawn, "PC-508"); outer = lambda P: [p for p in P if p[4][4] < 0 or out(p) > 340]                       # the rest is inside these
    for t in [24]+[*range(2, 24, 2), *range(26, K.OPEN+1, 2)]:                                     # the tightest first: the rest then go quickly
        g = gap(door(outer(free), t), B2, sw[0])
        if g[3]: sw, ts = g, t
    g0 = gap(door(outer(but(free, "PC-514", "PC-515"))), [p for p in B2 if "floor" not in p.id]); say(min(sw[0], g0[0]) > .3, "swing: at 0 deg, bolts drawn, seat and rubbers apart, %s; 2 to 100 deg: %s, %d deg open" % (show(g0), show(sw), ts))
    print("2 DOOR AND RING"); wall = [p for p in RG if p.id == "PC-241"]
    A = door(pick(shut, "PC-508")); g = gap(A, [p for p in RG if p.id == "PC-244"], tol=.2); s = gap(A, wall); say(g[0] > .1 and s[0] > .1, "hinge pins: %s, all round; to the ring behind the bush %s" % (show(g), show(s)))
    r = [gap(door([p for p in shut if p[0] == "PC-522" and p[1] == 45*k+22.5]), [p for p in RG if p.id == "PC-242"]) for k in range(8)]
    s = gap(door(pick(shut, "PC-522")), wall); say(min(r)[0] > .3, "eight latch bolts home: each %.2f to %.2f mm from its sleeve, %.1f across; least %s; tip to ring %s" % (min(r)[0], max(r)[0], 2*min(r)[0], show(min(r)), show(s)))
    A = door(shut); g = gap(A, [p for p in RG if p.id == "PC-H16-CAPTIVE"]); say(g[0] > 1, "dock bolts' heads: "+show(g))
    g, s = (gap(A, [p for p in RG if p.id == i]) for i in ("PC-H16X30", "PC-D12X25")); say(min(g[0], s[0]) > .3, "under the seat: ring bolts' heads %s; dowels %s" % (show(g), show(s)))
    g = gap(door(outer(but(shut, "PC-508", "PC-522"))), wall+[p for p in RG if p.id in ("PC-242", "PC-244")]); say(g[0] > .5, "everything else of the door in the well and pockets: "+show(g))
    print("3 HEART'S FRONT AND THE FRONT CONTACT"); one = {p.id: p for p in front if p.id in ("PC-434", "PC-435", "PC-433")}; heads = [p for p in front if p.id == "PC-F12X25"]; tips = [p for p in FC if p.id == "PC-254"]; ok = True; line = []
    for (r, a), tip in zip(TIPS, tips):
        x, z = r*cs(a)[0], r*cs(a)[1]; on = [p.id for p in front if p.f(x, 244.5, z) < 0]; push = -gap(bodies(front), [tip])[0]; want = "PC-435" if r == 0 else "PC-434"
        near = lambda F: next((k/2 for k in range(400) for b in range(0, 360, 5) if min(f(x+k/2*cs(b)[0], 244.5, z+k/2*cs(b)[1]) for f in F) < 0), 200)
        head, hole, edge = near([p.f for p in heads]), near([prim(s) for s in one["PC-435"].cut]), near([one["PC-433"].f]); ok &= on == [want] and abs(push-6) < .1 and min(head, hole, edge) > 10
        line.append("r %d at %d deg on %s, %.1f deep, from its middle %.0f to a screw head, %.0f to a finger hole, %.0f to PC-433" % (r, a, "+".join(on) or "nothing", push, head, hole, edge))
    say(ok, "tips, 10 mm in radius: "+"; ".join(line))
    rest = [p for p in FC if p.id != "PC-254"]; g, t = along(range(0, 101, 5), bodies(front), rest, (0, -1, 0)); d = [gap(bodies(front), tips, shift=(0, -s, 0))[0] for s in (10, 5, 0)]
    say(g[0] > 1, "last 100 mm: least %s with %d mm to go; to the tips %.1f, %.1f, %.1f mm with 10, 5, 0 to go" % (show(g), t, *d))
    print("4 HEART'S SLIDE, all 845 mm: a straight move, so its widest radius against each neighbour's narrowest")
    rmax = lambda s: (s.at[0] if s.at else 0)+s.r1 if isinstance(s, R) else hyp(s.r1, abs(s.off)+s.r) if isinstance(s, D) else hyp(max(abs(s.x0), abs(s.x1)), abs(s.z)+s.r) if s.r else 149
    rmin = lambda s: (s.at[0]-s.r1 if s.at else s.r0) if isinstance(s, R) else s.r0 if isinstance(s, D) else s.u0
    wide, who = max((rmax(s), p.id) for p in heart for s in p.add); coil = min((rmin(s), p["part"]) for p in CP for s in p["add"]); cheek = min(rmin(s) for p in CP if p["part"] == "PC-304" for s in p["add"]); bore = min((rmin(s), p.id) for p in RG if p.id in ("PC-241", "PC-241 floor") for s in p.add)
    ahead = min((min(p.f(r*cs(a)[0], 245, r*cs(a)[1]) for r in range(0, 181, 10) for a in range(0, 360, 10) ), p.id) for p in rest); g = gap(door(drawn, K.OPEN), [Part("PC-140", [R(0, 180, -1900, -1055)])])
    say(coil[0]-wide > 1 and bore[0]-wide > 1 and ahead[0] > 1 and g[0] > 1, "%.1f mm %s / %s; cheek rings %.1f; ring's bore %.1f mm %s / %s; front contact, tips aside, %.0f mm %s; the door, open 100 deg, %s" % (coil[0]-wide, who, coil[1], cheek-wide, bore[0]-wide, who, bore[1].split()[0], *ahead, show(g)))
    print("5 COIL IN ITS CRADLE: the four are alike"); CR = cradle(); cb = bodies(of(CP)); by = lambda *i: [p for p in CR if p.id in i]
    same = [1000*c for c in S.SLOTS] == list(C.MIDDLES) and all(abs(13-c/1000-k) < 1e-9 for c, k in zip(C.MIDDLES, K.COILS)); say(same, "coils and cradles have the same four middles, Y %s" % ", ".join("%+d" % c for c in C.MIDDLES))
    g = [gap(cb, by(i), tol=1.8) for i in ("PC-216", "PC-215", "PC-217", "PC-222", "H-12030")]; say(min(g)[0] > .5, "saddle %s; walls %s; dog in notch %s; wedges %s; saddle bolts %s" % tuple(map(show, g)))
    g, s = gap(cb, by("PC-218 saddle"), tol=.4), gap(cb, by("PC-218 wall"), tol=.4); say(-2 < g[0] <= .05 and -1.5 < s[0] <= .05, "rubber buttons (below 0: pressed): %s; %s" % (show(g), show(s)))
    F = [p.f for p in of(CP)]; free = lambda r, y, v, a=45: min(f(r*cs(a)[0]-v*cs(a)[1], y, r*cs(a)[1]+v*cs(a)[0]) for f in F); ok = []
    for y in (-35, 35):
        ins = min(free(r, y+12.9*cs(k)[0], 12.9*cs(k)[1]) for r in (278.1, 285, 292, 299.9) for k in range(0, 360, 15)); rim = max(free(r, y+13.3*cs(k)[0], 13.3*cs(k)[1]) for r in (285, 296) for k in range(0, 360, 15)); ok.append(ins > 0 and rim < 0 and free(277.8, y, 0) < 0 and free(300.2, y, 0) > 0)
    say(all(ok), "terminals' mouths: 26 across, r 278 to 300 at 45 deg, Y c -35 and +35, copper all round")
    lift = [2*k for k in range(1, 11)]+list(range(30, 401, 10)); g, t = along(lift, cb, by("PC-216", "PC-217", "PC-218 saddle"), (cs(75)[0], 0, cs(75)[1]), tol=.3); wide = max(abs(y) for p in CP for s in p["add"] for y in ((s.y0, s.y1) if hasattr(s, "y0") else (s.y-s.r, s.y+s.r)))
    say(g[0] > 0 and 59.5-wide >= -.6, "dropped 400 mm along 75 deg: least %s, %d mm from home; walls %.1f and their buttons %.1f mm from its ends all the way (below 0: pressed)" % (show(g), t, 62-wide, 59.5-wide))
    print("6 LEADS AND CAP: three leads alike, the front one apart"); near, lid = near_and_lid(); C0, C1, C4 = of(CP, 100), of(CP, -220), of(CP, -860); L0, L1, E = bodies(of(LP, 100)), bodies(of(LP, -220)), bodies(of(EP, -860)); term = [p for p in FC if p.id == "PC-258"]
    pins = lambda A: [a for a in A if a[0] in ("PC-318", "PC-319")]; g = [gap(pins(A), [p for p in B if p.id in ("PC-258", "PC-310", "PC-311", "PC-312")], tol=.4) for A, B in ((L1, C0+C1), (L0, term), (E, C4))]; say(min(g)[0] > .1, "pins, relaxed, in their sockets: middle leads %s; front lead in the front contact %s; cap %s" % tuple(map(show, g)))
    g = [gap([a for a in A if a not in pins(A)], B) for A, B in ((L1, C0+C1), (L0, C0+FC), (E, C4))]; say(min(g)[0] > .3, "bodies: middle leads %s; front lead %s; cap and tongue %s" % tuple(map(show, g)))
    every = [a for y in C.MIDDLES for a in bodies(of(LP, y))]+E; tongue = [a for a in E if a[0] == "PC-322"]; rest = [a for a in every if a[0] != "PC-322"]
    g = gap(rest, lid); h = gap(hooks(), [p for y in C.MIDDLES for p in of(LP, y)]+of(EP, -860), tol=.3); s = gap(tongue, lid, tol=.2); say(min(g[0], h[0]) > 1 and s[0] > .1, "lid %s; hooks %s; tongue to lid %s" % (show(g), show(h), show(s)))
    g = [(i, gap(rest, [p for p in near if p.id == i])) for i in ("PC-225", "PC-226", "PC-206", "PC-227", "PC-228")]; say(min(k[1][0] for k in g) > 1, "near panel home: "+"; ".join(show(k[1]) for k in g))
    rim = [p for p in near if p.id == "PC-226"]; g = gap(tongue, rim, tol=.2); s = gap(tongue, [p for p in near if p.id != "PC-226"]+RG)
    T = [p.f for p in of(EP, -860) if p.id == "PC-322"][0]; on = [v/2 for v in range(-46, 20) if any(T(x, -1003.7, z) < 0 and min(p.f(x, -1003.7, z) for p in rim) < 0 for u in range(303, 331) for x, z in [(u*cs(45)[0]-v/2*cs(45)[1]*.99, u*cs(45)[1]+v/2*cs(45)[0]*.99)])]
    say(abs(g[0]+4) < .2 and len(on) > 36*.9, "earth tongue on the near rim: %s; its crest bears on %.0f of its 18 mm width (%s); to all else of panel and ring %s" % (show(g), len(on)/2, "%.1f to %.1f across, + towards the lid" % (on[0], on[-1]) if on else "none", show(s)))
    print("7 FRONT CONTACT DOWN, NOSE COVER DOWN"); far = skins(176.4, 43.2)+[Part("PC-226", [R(300, 390, 540, 570, 176.4, 43.2)]), Part("PC-227", [R(362, 390, 107, 133, 172, 26)]), Part("PC-219", [R(378, 390, 250, 350, 214.3, 14.7)])]
    nose = [plain("PC-207", S.nose, (-335, 335), (528, 570), (-335, 335)), plain("PC-210", S.nose, (-125, 125), (515, 528), (-125, 125)), plain("PC-213", S.nose, (-30, 30), (495, 505), (-30, 80)), plain("PC-213", S.nose, (-30, 30), (440, 495), (32.1, 80))]
    plug = [Part("PC-214", [rod(0, 0, 483, 495, 24.25)]), Part("PC-212", [rod(0, 0, 478, 515, 16)]), Part("PC-211", [rod(0, 0, 505, 521, 30)])]; steps = list(range(0, 60, 3))+list(range(60, 421, 10)); fb = bodies(FC); link = [p for p in FC if p.id == "PC-257"]; others = [p for p in FC if p.id != "PC-257"]
    g = along(steps, fb, cradle(100)+far+plug, (0, 0, 1)); h = along(steps, nose[:3], FC, (0, 0, -1)); s = along(steps, nose[3:], others, (0, 0, -1)); b = along(range(0, 60, 5), nose[3:], link, (0, 0, -1), best=-.5); f = along(steps, fb, skins(270, 50.4), (0, 0, 1), best=-.5)
    c = gap(fb, cradle(100)); say(min(g[0][0], h[0][0], s[0][0]) > 1 and not b[0][3] and not f[0][3], "lowered 420 mm: cradle, plug and far panel %s, %d up; nose %s; blade between the fork's jaws %s; foot on the skin %s; to the front cradle at home %s" % (show(g[0]), g[1], show(min(h[0], s[0])), show(b[0]) if b[0][3] else "touches, no bite", show(f[0]) if f[0][3] else "touches, no bite", show(c)))
    cover = [Part("PC-271", [blk(90, 150, 298, -199, 199, 540, 570)]), Part("PC-272", [blk(90, 143, 158, -180, 180, 551, 559)]), Part("PC-218", [D(291, 301.5, 555, a, 0, 11) for a in (70, 110)])]; g, t = along(range(0, 301, 5), bodies(cover), of(LP, 100)+FC, (0, 0, 1)); s = [gap(bodies(cover), B, NO) for B in (of(LP, 100), [p for p in FC if p.id == "PC-256"])]
    say(g[0] > 1, "nose cover from 300 mm up: least %s, %d up; at home to the front lead %s, to the ring bar %s" % (show(g), t, *map(show, s)))
    print("%s in %.0f s" % ("ALL OK" if all(good) else "%d of %d are NO" % (good.count(False), len(good)), time.time()-t0)); return not all(good)
if __name__ == "__main__": sys.exit(main())
