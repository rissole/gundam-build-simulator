#!/usr/bin/env python3
"""The 3D-model briefs for the booster backpack: which part numbers are modelled together and in what order, their exact contact faces, and whether each number is one shape.

    python3 design/torso/backpack/parts/models.py          writes ../model-briefs/groups.csv (one row a BP- number) and contacts.csv (a few minutes)
    python3 design/torso/backpack/parts/models.py twins    every BP- number must be one rigid shape, holes and all (exit 1 on a fault)
    python3 design/torso/backpack/parts/models.py subs=band,neck out=DIR      quick, while you work: these sub-assemblies only, written into DIR
Everything is read live from the sub-assembly modules; no size is written here. The groups are listed in GROUPS by sub-assembly and page id. Sizes and places are in mm.
Add `loose` to list every pair of our parts that touches and has no face.
contacts.csv: right side only, each face once, the part of the lower group first, places in that part's own sub-assembly axes. `count` is how many such faces there are; the
first is written out, the others by their middles. -R is the piece as its module writes it, -L its mirrored copy.
How a face is found: flats, discs and cylinders are read off the solids' face points, then kept only where the pieces' own depth() says both really have that surface and
stand on opposite sides of it; a round surface built of flat strips (a ring of prisms) counts as round, at the radius of its corners. It can't see: cones, balls, curves
that are none of these, solids drawn without faces, line or point touches, and (twins) differences in shape under 0.8 mm.
"""
import bisect, collections, csv, itertools, math, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit, whole
from kit import _cross as cross, _dot as dot, _mv as mv, _mm as mm, _unit as unit

OUT = os.path.join(HERE, "..", "model-briefs")
AXWORD = {"booster": "Booster", "bell": "Bell", None: "Robot"}

def add(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def mul(a, k): return (a[0]*k, a[1]*k, a[2]*k)
def norm(a): return math.sqrt(dot(a, a))
def tr(R): return tuple(zip(*R))
def app(T, p): return add(mv(T[0], p), T[1])                     # a rigid placing T = (matrix, shift)
def inv(T): R = tr(T[0]); return R, mul(mv(R, T[1]), -1)
def after(A, B): return mm(A[0], B[0]), add(mv(A[0], B[1]), A[1])        # B first, then A
def det(R): return 1 if dot(R[0], cross(R[1], R[2])) > 0 else -1
def bounds(pts): return tuple(min(p[i] for p in pts) for i in range(3)), tuple(max(p[i] for p in pts) for i in range(3))
def meets(a, b, gap): return all(a[0][i] <= b[1][i]+gap and b[0][i] <= a[1][i]+gap for i in range(3))
def key(p): return (round(p[0], 5), round(p[1], 5), round(p[2], 5))
def canon(n):
    for c in n:
        if abs(c) > 1e-6: return n if c > 0 else mul(n, -1)
    return n
def bp(pn): return pn.startswith("BP-")

# --- one solid's faces: flats, discs and cylinders -----------------------------------------------------------------
def circle(P):
    """(centre, normal, radius) when all of five or more points lie on one circle."""
    if len(P) < 5: return None
    a = P[0]; b = max(P, key=lambda p: math.dist(a, p)); u = sub(b, a); c = max(P, key=lambda p: norm(cross(sub(p, a), u))); v = sub(c, a); n = cross(u, v); nn = dot(n, n)
    if nn <= 1e-6*dot(u, u)*dot(v, v) or not nn: return None
    o = add(a, mul(cross(sub(mul(v, dot(u, u)), mul(u, dot(v, v))), n), 1/(2*nn))); r = math.dist(o, a); n = canon(unit(n))
    if not 3e-4 < r < 3: return None
    return (o, n, r) if all(abs(math.dist(o, p)-r) < 5e-5 and abs(dot(sub(p, o), n)) < 5e-5 for p in P) else None

class Faces:
    """What one solid's surface is made of. flats: (normal, offset, corners). discs: (centre, normal, inner r, outer r). cyls: (point on axis nearest 0, axis, from, to, r).
    rings: (centre, r) of every circle met, for matching shapes."""
    def __init__(s, g):
        s.flats, s.discs, s.cyls, s.rings, s.corners = [], {}, {}, {}, {}
        F = [[tuple(v) for v in (f[1] if f and f[0] == "soft" else f)] for f in g.faces]; F = [f for f in F if len(f) >= 3]; done = [False]*len(F); on = {}
        for e1, e2 in (((0, 1), (2, 3)), ((1, 2), (3, 0))):              # opposite edges of the quads, chained: the circles
            up, at = {}, {}
            def find(k):
                while up[k] != k: up[k] = up[up[k]]; k = up[k]
                return k
            for f in F:
                if len(f) != 4: continue
                for i, j in (e1, e2):
                    a, b = key(f[i]), key(f[j]); at[a], at[b] = f[i], f[j]; up.setdefault(a, a); up.setdefault(b, b); up[find(a)] = find(b)
            comps = collections.defaultdict(list)
            for k in up: comps[find(k)].append(k)
            ring = {}
            for ks in comps.values():
                c = circle([at[k] for k in ks])
                if c:
                    for k in ks: ring[k] = c
            for n, f in enumerate(F):
                if done[n] or len(f) != 4: continue
                a, b = [ring.get(key(f[i])) for i in e1]; c, d = [ring.get(key(f[i])) for i in e2]
                if not a or a is not b or not c or c is not d or a is c: continue
                (o1, n1, r1), (o2, n2, r2) = a, c
                if norm(cross(n1, n2)) > 1e-3: continue
                dc = sub(o2, o1); h = dot(dc, n1); m = mul(add(add(f[0], f[1]), add(f[2], f[3])), .25)
                if norm(sub(dc, mul(n1, h))) > 1e-4: continue
                q = sub(m, o1); rad = sub(q, mul(n1, dot(q, n1))); rm = norm(rad)
                if rm < 1e-6: continue
                e = mul(rad, 1/rm); axis = add(o1, mul(n1, dot(q, n1)))
                pt = lambda r: add(axis, mul(e, r))
                if abs(h) > 1e-4:                                             # a cylinder or a cone, if the solid really is round there
                    r = r1+(r2-r1)*dot(q, n1)/h; d = max(.25*(r-rm), 2e-6)
                    if (g.depth(pt(r-d)) > 0) == (g.depth(pt(r+d)) > 0): continue
                    done[n] = True; s.rings[(key(o1), round(r1, 5))] = (o1, r1); s.rings[(key(o2), round(r2, 5))] = (o2, r2)
                    for p in f: on[key(p)] = ring[key(p)]
                    if abs(r1-r2) < 5e-5:
                        t0, t1 = sorted((dot(o1, n1), dot(o2, n1))); anchor = sub(o1, mul(n1, dot(o1, n1))); s.cyls[(key(anchor), key(n1), round(t0, 5), round(t1, 5), round(r1, 5))] = (anchor, n1, t0, t1, r1)
                elif abs(r1-r2) > 1e-4:                                       # a flat ring
                    ri, ro = sorted((r1, r2)); di, do = max(.25*ri*(1-rm/((r1+r2)/2)), 2e-6), max(.25*ro*(1-rm/((r1+r2)/2)), 2e-6)
                    solid = lambda r: g.depth(add(pt(r), mul(n1, 1e-4))) > 0 or g.depth(sub(pt(r), mul(n1, 1e-4))) > 0
                    if not (solid(ro-do) and solid(ri+di) and not solid(ri-di)): continue
                    done[n] = True; s.discs[(key(o1), key(n1), round(ri, 5), round(ro, 5))] = (o1, n1, ri, ro); s.rings[(key(o1), round(r1, 5))] = (o1, r1); s.rings[(key(o1), round(r2, 5))] = (o1, r2)
        for n, f in enumerate(F):
            if done[n]: continue
            a = f[0]; b = max(f, key=lambda p: math.dist(a, p)); u = sub(b, a); c = max(f, key=lambda p: norm(cross(sub(p, a), u))); nv = cross(u, sub(c, a))
            if norm(nv) < 2e-6: continue
            nv = canon(unit(nv)); d = dot(nv, a)
            if any(abs(dot(nv, p)-d) > 5e-5 for p in f): continue
            m = mul(tuple(map(sum, zip(*f))), 1/len(f)); v = add(mul(f[0], .95), mul(m, .05)); d0, d1 = g.depth(m), g.depth(v)
            if len(f) >= 5 and all(key(p) in on for p in f) and len({on[key(p)][0] for p in f}) == 1:   # the flat end of a round bar
                o, _, r = on[key(f[0])]; w = sub(add(f[0], f[1]), mul(o, 2)); w = sub(w, mul(nv, dot(w, nv)))
                if norm(w) > 1e-6:
                    p = add(o, mul(unit(w), r-max(.25*(r-norm(w)/2), 2e-6)))
                    if g.depth(add(p, mul(nv, 1e-4))) > 0 or g.depth(sub(p, mul(nv, 1e-4))) > 0: s.discs[(key(o), key(nv), 0, round(r, 5))] = (o, nv, 0, r); s.rings[(key(o), round(r, 5))] = (o, r); continue
            if abs(d0) > 3e-4 or abs(d0-d1) > 5e-5: continue                    # not on the solid's skin (a drawing line, or a facet of something curved)
            s.flats.append((nv, d, f))
            for p in f: s.corners[key(p)] = p

def spread(k): return sorted(range(k), key=lambda i: (i*.6180339887) % 1)     # 0..k-1, scattered, so a search finds something early
def on_flat(f):
    c = mul(tuple(map(sum, zip(*f))), 1/len(f)); border = list(f)
    for a, b in zip(f, f[1:]+f[:1]):
        k = max(1, min(24, math.ceil(math.dist(a, b)/.006))); border += [add(a, mul(sub(b, a), (i+.5)/k)) for i in range(k)]
    k = max(4, min(60, math.ceil(max(math.dist(c, b) for b in border)/.006)))
    for t in [.998, .5]+[i/k for i in spread(k)]:
        for b in border: yield add(c, mul(sub(b, c), t))
def across_(d):
    e = unit(cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))); return e, cross(d, e)
def on_disc(o, n, ri, ro):
    e, f = across_(n); k = max(3, min(60, math.ceil((ro-ri)/.003)))
    for i in spread(k):
        r = ri+(ro-ri)*(i+.5)/k
        for j in range(36): yield add(o, add(mul(e, r*math.cos(j*math.pi/18)), mul(f, r*math.sin(j*math.pi/18))))
def on_cyl(a, d, t0, t1, r):
    e, f = across_(d); k = max(4, min(80, math.ceil((t1-t0)/.006)))
    for i in [None]+spread(k):
        t = t0+min(1e-4, (t1-t0)/4) if i is None else t0+(t1-t0)*(i+.5)/k
        for j in range(24):
            w = add(mul(e, math.cos(j*math.pi/12)), mul(f, math.sin(j*math.pi/12))); yield add(add(a, mul(d, t)), mul(w, r)), w

def faceted(flats):
    """Round surfaces built of straight strips (rings of prisms): three or more oblongs, side by side, 30 degrees apart or less, round one line.
    -> the strips' places in `flats`, and cylinders (point on axis, axis, from, to, outer r, how far inside it the strips' middles lie)."""
    edges = collections.defaultdict(list)
    for i, (n, _, f) in enumerate(flats):
        if len(f) != 4: continue
        for j in (0, 1):
            a, b, c, d = f[j], f[j+1], f[j+2], f[(j+3) % 4]; u, v = sub(b, a), sub(d, c)
            if norm(u) < .002 or norm(add(u, v)) > 1e-5 or abs(dot(u, sub(c, b))) > 1e-7: continue
            ax = canon(unit(u)); t0, t1 = sorted((dot(a, ax), dot(b, ax))); flat_ = lambda p: sub(p, mul(ax, dot(p, ax))); ends = (flat_(a), flat_(c))
            for end in ends: edges[(key(ax), round(t0, 4), round(t1, 4), key(end))].append((i, ax, t0, t1, ends))
    round_ = collections.defaultdict(dict)
    for v in edges.values():
        for x, y in itertools.combinations(v, 2):
            (i, ax, t0, t1, ea), (k, _, _, _, eb) = x, y
            n1, n2 = flats[i][0], flats[k][0]; turn = cross(n1, n2)
            if i == k or not .008 < norm(turn) < .51: continue
            m1, m2 = mul(add(*ea), .5), mul(add(*eb), .5); o = add(m1, mul(n1, dot(cross(sub(m2, m1), n2), turn)/dot(turn, turn))); r = math.dist(o, ea[0])
            if not .002 < r < 3 or any(abs(math.dist(o, p)-r) > 5e-5 for p in (*ea, *eb)): continue
            c = round_[(key(ax), round(t0, 4), round(t1, 4), round(o[0], 4), round(o[1], 4), round(o[2], 4), round(r, 4))]
            for h, e in ((i, ea), (k, eb)): c[h] = (o, ax, t0, t1, r, r-math.dist(o, mul(add(*e), .5)))
    used, out = set(), []
    for c in round_.values():
        if len(c) < 3: continue
        used |= set(c); o, ax, t0, t1, r, _ = next(iter(c.values())); out.append((o, ax, t0, t1, r, max(x[5] for x in c.values())))
    return used, out

class Shape_:
    """A Piece's solids, faces and surface, in the piece's own coordinates."""
    def __init__(s, piece):
        s.piece = piece; r = random.Random(1)
        def box(g, cut):
            lo, hi = g.lo, g.hi
            if cut:
                big = max(.05, max(h-l for l, h in zip(lo, hi)))
                for _ in range(200):
                    p = tuple(r.uniform(l-big, h+big) for l, h in zip(lo, hi))
                    if any(p[i] < lo[i]-.005 or p[i] > hi[i]+.005 for i in range(3)) and g.depth(p) > 0: return (-9e9,)*3, (9e9,)*3, g.depth
                if not g.faces: return (-9e9,)*3, (9e9,)*3, g.depth
            return tuple(v-.0006 for v in lo), tuple(v+.0006 for v in hi), g.depth
        s.add = [box(g, False) for g in piece.add]; s.cut = [box(g, True) for g in piece.cut]
        s.lo, s.hi = bounds([p for g in piece.add for p in (g.lo, g.hi)])
        s._faces = s.add_faces = None
    def parse(s):
        if s.add_faces is None: s.add_faces = [Faces(g) for g in s.piece.add]; s.cut_faces = [Faces(g) for g in s.piece.cut]
    def inside(s, q):
        x, y, z = q
        for lo, hi, d in s.add:
            if lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and lo[2] <= z <= hi[2] and d(q) > 0: break
        else: return False
        for lo, hi, d in s.cut:
            if lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and lo[2] <= z <= hi[2] and d(q) >= 0: return False
        return True
    def depth(s, q, holes=True):
        x, y, z = q; v = max(d(q) for _, _, d in s.add)
        if holes:
            for lo, hi, d in s.cut:
                if lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and lo[2] <= z <= hi[2]:
                    c = -d(q)
                    if c < v: v = c
        return v
    def sides(s, pts):
        """Which side of a surface the piece's stuff is on, over points (with the surface's normal) of it: {-1}, {1}, both, or nothing where it isn't really there."""
        found, extra = set(), 0
        for p, n in pts:
            x = s.inside((p[0]-E*n[0], p[1]-E*n[1], p[2]-E*n[2]))
            if x != s.inside((p[0]+E*n[0], p[1]+E*n[1], p[2]+E*n[2])): found.add(-1 if x else 1)
            if found: extra += 1
            if len(found) == 2 or extra > 60: break
        return frozenset(found)
    def round_sides(s, a, d, t0, t1, r, sag):
        found, extra = set(), 0
        for p, w in on_cyl(a, d, t0, t1, r):
            x = s.inside(sub(p, mul(w, sag+E)))
            if x != s.inside(add(p, mul(w, E))): found.add(-1 if x else 1)
            if found: extra += 1
            if len(found) == 2 or extra > 60: break
        return frozenset(found)
    def faces(s):
        """(flats, discs, cylinders) of all solids, adds and cuts, only those the piece really has somewhere; each ends with the sides its stuff is on."""
        if s._faces is None:
            s.parse(); every = s.add_faces+s.cut_faces
            flats = {(key(n), round(d, 5), tuple(sorted(map(key, f)))): (n, d, f) for x in every for n, d, f in x.flats}
            discs = {k: v for x in every for k, v in x.discs.items()}; cyls = {}
            for x in every:
                for a, n, t0, t1, r in x.cyls.values(): cyls.setdefault((key(a), key(n), round(r, 5), 0), []).append((t0, t1, a, n, r, 0))
            flats = list(flats.values()); used, strips = faceted(flats); flats = [f for i, f in enumerate(flats) if i not in used]
            for o, n, t0, t1, r, sag in strips:
                a = sub(o, mul(n, dot(o, n))); cyls.setdefault((key(a), key(n), round(r, 4), 1), []).append((t0, t1, a, n, r, sag))
            out = []
            for v in cyls.values():
                v.sort(key=lambda t: t[0]); t0, t1, a, n, r, sag = v[0]
                for u0, u1, *_ in v[1:]:
                    if u0 > t1+5e-4: out.append((a, n, t0, t1, r, sag)); t0, t1 = u0, u1
                    else: t1 = max(t1, u1)
                out.append((a, n, t0, t1, r, sag))
            F = [(n, d, f, s.sides((p, n) for p in on_flat(f))) for n, d, f in flats]
            D = [(o, n, ri, ro, s.sides((p, n) for p in on_disc(o, n, ri, ro))) for o, n, ri, ro in discs.values()]
            C = [(a, n, t0, t1, r, sag, s.round_sides(a, n, t0, t1, r, sag)) for a, n, t0, t1, r, sag in out]
            s._faces = tuple([x for x in v if x[-1]] for v in (F, D, C))
        return s._faces
_SHAPES = {}
def shape(piece):
    if id(piece) not in _SHAPES: _SHAPES[id(piece)] = Shape_(piece)
    return _SHAPES[id(piece)]

# === twins ===========================================================================================================
FAR = .0004                                   # nearer a surface than this: not compared
class Body:
    """One placed piece of a sub-assembly (its own axes, mirrored if it is), for comparing shapes."""
    def __init__(s, q): s.q, s.S, s.T = q, shape(q.piece), (q.rot, q.off); s.back = inv(s.T); s._pts, s._feat = {}, None
    def depth(s, p, holes): return s.S.depth(app(s.back, p), holes)
    def samples(s, holes):
        """Points of this body, away from every surface, with inside or not: close round each hole, close round each solid, and all through."""
        if holes not in s._pts:
            S = s.S; r = random.Random(3); out = []
            def near(g, want, keep):
                tris = []
                for f in g.faces:
                    f = f[1] if f and f[0] == "soft" else f
                    for i in range(1, len(f)-1):
                        a = norm(cross(sub(f[i], f[0]), sub(f[i+1], f[0])))
                        if a > 1e-10: tris.append((a, f[0], f[i], f[i+1]))
                got = 0; cum = list(itertools.accumulate(t[0] for t in tris))
                for _ in range(want*8):
                    if got >= want: break
                    if tris:
                        _, a, b, c = tris[min(len(tris)-1, bisect.bisect(cum, r.random()*cum[-1]))]; u, v = r.random(), r.random()
                        if u+v > 1: u, v = 1-u, 1-v
                        j = r.choice((.0009, .002, .004)); p = tuple(a[i]+u*(b[i]-a[i])+v*(c[i]-a[i])+r.uniform(-j, j) for i in range(3))
                    else:
                        p = tuple(r.uniform(max(g.lo[i], S.lo[i]-.002), max(min(g.hi[i], S.hi[i]+.002), max(g.lo[i], S.lo[i]-.002))) for i in range(3))
                        if abs(g.depth(p)) > .004: continue
                    if keep and S.depth(p, False) < FAR: continue
                    d = S.depth(p, holes)
                    if abs(d) > FAR: out.append((p, d > 0)); got += 1
            if holes:
                for g in s.q.piece.cut: near(g, max(80, 2500//len(s.q.piece.cut)), True)
            for g in s.q.piece.add: near(g, max(60, 2000//len(s.q.piece.add)), False)
            for _ in range(1500):
                p = tuple(r.uniform(S.lo[i]-.003, S.hi[i]+.003) for i in range(3)); d = S.depth(p, holes)
                if abs(d) > FAR: out.append((p, d > 0))
            s._pts[holes] = [(app(s.T, p), i) for p, i in out]
        return s._pts[holes]
    def features(s):
        """Labelled points of the body without its holes: corners of flats, middles of rings (with their radius)."""
        if s._feat is None:
            s.S.parse(); out, near = [], collections.defaultdict(list)
            def put(p, label):                                   # once each, though two solids give it a hair apart: the middle of them all must not move
                c = tuple(math.floor(v*1000) for v in p)
                if any(m == label and math.dist(p, q) < 5e-5 for d in itertools.product((-1, 0, 1), repeat=3) for q, m in near.get((c[0]+d[0], c[1]+d[1], c[2]+d[2]), ())): return
                near[c].append((p, label)); out.append((app(s.T, p), label))
            for x in s.S.add_faces:
                for p in x.corners.values(): put(p, 0)
                for c, r in x.rings.values(): put(c, max(1, round(r*2000)))
            s._feat = out
        return s._feat

def mismatch(A, B, T, holes, limit=1, note=None):
    n = 0; back = inv(T)
    for body, other, M in ((A, B, T), (B, A, back)):
        for p, inside in body.samples(holes):
            d = other.depth(app(M, p), holes)
            if abs(d) > FAR and (d > 0) != inside:
                n += 1
                if note is not None: note.append((body, app(body.back, p), other, app(other.back, app(M, p))))
                if n >= limit: return n
    return n

def frame(a, b):
    x = unit(a); z = unit(cross(x, b)); return tr((x, cross(z, x), z))
PERMS = [tuple(tuple(sg[i] if j == p[i] else 0 for j in range(3)) for i in range(3)) for p in itertools.permutations(range(3)) for sg in itertools.product((1, -1), repeat=3)]

def candidates(A, B, hand):
    """Placings (matrix of determinant `hand`, shift) that might take A onto B, likeliest first."""
    seen = set()
    def new(R, t):
        k = tuple(round(v, 3) for row in R for v in row)+tuple(round(v, 4) for v in t)
        if k in seen: return False
        seen.add(k); return True
    # about the middles of the two boxes, turned by the sides of the boxes: every mirrored copy of a squarely drawn part
    ca, cb = (app(X.T, mul(add(X.S.lo, X.S.hi), .5)) for X in (A, B))
    for M in [PERMS[0]]+PERMS:
        R = mm(B.T[0], mm(M, tr(A.T[0])))
        if det(R) != hand: continue
        t = sub(cb, mv(R, ca))
        if new(R, t): yield R, t
    FA, FB = A.features(), B.features()
    if not FA or not FB: return
    oa, ob = (mul(tuple(map(sum, zip(*[p for p, _ in F]))), 1/len(F)) for F in (FA, FB))
    grid = collections.defaultdict(list)
    for p, l in FB: grid[tuple(math.floor(v*500) for v in p)].append((p, l))
    def lands(R, t):
        for p, l in FA:
            q = app((R, t), p); c = tuple(math.floor(v*500) for v in q)
            if not any(m == l and math.dist(q, b) < 3e-4 for d in itertools.product((-1, 0, 1), repeat=3) for b, m in grid.get((c[0]+d[0], c[1]+d[1], c[2]+d[2]), ())): return False
        return True
    p1, l1 = max(FA, key=lambda f: (round(math.dist(f[0], oa), 4), f[1]))
    r1 = math.dist(p1, oa)
    if r1 < 5e-4: return
    a1 = sub(p1, oa); p2, l2 = max(FA, key=lambda f: norm(cross(a1, sub(f[0], oa))))
    if norm(cross(a1, sub(p2, oa)))/r1 > .002:                           # not all in one line: two points fix it
        r2, gap, tried = math.dist(p2, oa), math.dist(p1, p2), 0; Fa = frame(a1, sub(p2, oa))
        for q1, m1 in FB:
            if m1 != l1 or abs(math.dist(q1, ob)-r1) > 6e-4: continue
            for q2, m2 in FB:
                if m2 != l2 or abs(math.dist(q2, ob)-r2) > 6e-4 or abs(math.dist(q1, q2)-gap) > 6e-4: continue
                Fb = frame(sub(q1, ob), sub(q2, ob))
                if hand < 0: Fb = tuple((r[0], r[1], -r[2]) for r in Fb)
                R = mm(Fb, tr(Fa)); t = sub(ob, mv(R, oa))
                if new(R, t) and lands(R, t):
                    yield R, t; tried += 1
                    if tried > 60: return
        return
    # round about one line: the turn comes from what is off the line, holes too
    ua = unit(a1); q1 = max((f for f in FB), key=lambda f: math.dist(f[0], ob))[0]
    if math.dist(q1, ob) < 5e-4: return
    ub = unit(sub(q1, ob))
    def off(X, o, u):
        X.S.parse(); pts = []
        for x in X.S.add_faces+X.S.cut_faces:
            for p in [*x.corners.values(), *[c for c, _ in x.rings.values()]]:
                w = sub(app(X.T, p), o); w = sub(w, mul(u, dot(w, u))); rr = norm(w)
                if rr > 1e-3: pts.append((rr, unit(w)))
        return list({(round(rr, 4), key(w)): (rr, w) for rr, w in pts}.values())
    PA = off(A, oa, ua); PA.sort(key=lambda t: -t[0])
    for flip in (1, -1):
        u = mul(ub, flip); PB = off(B, ob, u); e = unit(cross(u, (0, 0, 1) if abs(u[2]) < .9 else (0, 1, 0))); n = 0
        ea = unit(cross(ua, (0, 0, 1) if abs(ua[2]) < .9 else (0, 1, 0)))
        ways = [(ea, e)]+[(wa, wb) for rr, wa in PA[:4] for r2, wb in PB if abs(rr-r2) < 6e-4]
        for wa, wb in ways[:300]:
            Fa = tr((ua, wa, cross(ua, wa))); Fb = tr((u, wb, mul(cross(u, wb), hand))); R = mm(Fb, tr(Fa)); t = sub(ob, mv(R, oa))
            if new(R, t): yield R, t

PAINTED = lambda p: p.mat in ("ivory", "ochre") and sorted(p.size)[1] > .15; ROUND_AXIS = {"shells", "nose", "fins", "topframe"}                     # sheets with a finished outside (a small part like the ochre hook BP-633 is painted all over), and the sub-assemblies drawn round the booster's own axis
def outside_kept(A, B, T):
    """False when a painted sheet only fits with its paint inside: outside is the way out from the booster's axis, and up for a sheet that lies flat."""
    ok = True
    if all(math.hypot(*[(a+b)/2 for a, b in zip(X.q.lo, X.q.hi)][:2]) > .15 for X in (A, B)):
        a, b = [unit((*[(l+h)/2 for l, h in zip(X.q.lo, X.q.hi)][:2], 0)) for X in (A, B)]; ok = dot(mv(T[0], a), b) > 0
    flat = lambda X: X.q.hi[2]-X.q.lo[2] < .3*min(X.q.hi[i]-X.q.lo[i] for i in (0, 1))
    return dot(mv(T[0], (0, 0, 1)), (0, 0, 1)) > 0 if flat(A) and flat(B) else ok
def same(A, B, hand=1, holes=True, painted=False):
    """A placing that takes A onto B (hand -1: mirrored), or None. painted: the outside must stay outside."""
    for i, T in enumerate(candidates(A, B, hand)):
        if not mismatch(A, B, T, holes) and (not painted or outside_kept(A, B, T)): return T
        if i > 500: break
    return None

def odd_ones(A, B, T):
    """The holes of either that don't land on the other under T."""
    note = []; mismatch(A, B, T, True, 10**6, note); found = {}
    for body, p, other, q in note:
        for X, at in ((body, p), (other, q)):
            for i, g in enumerate(X.q.piece.cut):
                if g.depth(at) > 0: found.setdefault(X is A, set()).add(i)
    out = []
    for first, ids in sorted(found.items(), reverse=True):
        S = (A if first else B).S; S.parse(); c = collections.Counter()
        for i in ids:
            r = sorted({round(y[4]*2000, 1) for y in S.cut_faces[i].cyls.values()}); g = S.piece.cut[i]
            c["Ø"+"/".join(f"{v:g}" for v in r) if r else "slot "+"x".join(f"{v*1000:.0f}" for v in sorted((h-l for l, h in zip(g.lo, g.hi)), reverse=True))] += 1
        out.append(f"of the {'first' if first else 'second'}: "+", ".join(f"{n}x {k}" for k, n in sorted(c.items())))
    return "; ".join(out) or "added solids, not holes"

def differs(A, B):
    size = lambda X: "x".join(f"{v*1000:.0f}" for v in X.q.piece.size)
    mirror = same(A, B, -1) is not None; best = None
    for i, T in enumerate(candidates(A, B, 1)):
        if not mismatch(A, B, T, False):
            n = mismatch(A, B, T, True, 300)
            if best is None or n < best[0]: best = (n, T)
        if i > 400 or best and i > 100: break
    if best: return ("mirror images, told apart only by holes or pockets" if mirror else "same outline, different holes")+f" (don't land: {odd_ones(A, B, best[1])})"
    if mirror: return "mirror images, outline and all"
    return "outline mirrored, holes differ too" if same(A, B, -1, False) else f"different outline ({size(A)} against {size(B)} mm)"

def selftest():
    P = lambda add_, cut=(), mirror="x": kit.Piece("BP-999", "test", "x", add_, "x", "x", "x", cut=cut, mirror=mirror)
    def pair(a, b=None): return (Body(a.placed[0]), Body((b or a).placed[-1 if b is None else 0]))
    plate = P([kit.prism([(0, 0), (.12, 0), (.12, .05), (0, .08)], "z", 0, .006)])
    slab = [kit.box(0, .12, 0, .08, 0, .006)]
    blind = P(slab, [kit.rod((.03, .02, .006), (0, 0, -1), .003, .004)])
    through = P(slab, [kit.rod((.03, .02, -.001), (0, 0, 1), .008, .004)], "")
    other = P(slab, [kit.rod((.03, .02, .030), (0, 0, -1), .060, .004)], "")
    disc = [kit.rod((0, 0, 0), (0, 0, 1), .01, .06)]; hole = lambda a, r=.005: kit.rod((.04*math.cos(a), .04*math.sin(a), -.001), (0, 0, 1), .012, r)
    fa = P(disc, [hole(.3), hole(1.5), hole(3.9)], ""); fb = P(disc, [hole(a+2.2) for a in (.3, 1.5, 3.9)], ""); fc = P(disc, [hole(2.5), hole(3.7), hole(6.1, .007)], "")
    wants = [("a plain plate and its mirror image", pair(plate), True), ("a plate with one off-centre blind hole and its mirror image", pair(blind), False),
             ("a through-hole drilled from the other side", pair(through, other), True), ("a round flange with its uneven holes turned round", pair(fa, fb), True), ("the same flange with one hole bigger", pair(fa, fc), False)]
    sheet = lambda *c: P([kit.prism([(.05, 0), (.35, 0), *c, (.05, .40)], "x", .395, .400)])      # stands beside the axis; its mirror image stands on the other side
    square, clipped = sheet((.35, .40)), sheet((.35, .30), (.25, .40))
    ok = True; keep = lambda q: (Body(q.placed[0]), Body(q.placed[1]))
    for what, q, paint, want in (("a painted sheet, the same both ways", square, True, True), ("a bare sheet with one corner cut off", clipped, False, True), ("the same, painted on its outside", clipped, True, False)):
        got = same(*keep(q), painted=paint) is not None; ok &= got == want; print(f"  test: {what}: {'one shape' if got else 'two shapes'}{'' if got == want else '  WRONG'}")
    for what, (a, b), want in wants:
        got = same(a, b) is not None; ok &= got == want; print(f"  test: {what}: {'one shape' if got else 'two shapes'}{'' if got == want else '  WRONG'}")
    assert ok, "the shape test itself is wrong"

def split_of(S):
    """Numbers that are two parts, -R and -L, by kit.handed."""
    out = set()
    for s in S.values():
        for p in s.pieces:
            if bp(p.pn) and kit.handed(p): out.add(kit.short(p.pn))
    return out
def hand_name(number, q, split): return number+(("-R" if det(q.rot) > 0 else "-L") if number in split else "")

def twins(S):
    selftest(); t0 = time.time(); split = split_of(S); nums = collections.OrderedDict()
    for n, s in S.items():
        for p in s.pieces:
            if not bp(p.pn): continue
            for sign in (1, -1):
                qs = [q for q in p.placed if det(q.rot) == sign]
                if qs: nums.setdefault(kit.short(p.pn), []).append((n, p, qs))
    faults, already, one = [], [], 0
    for number, uses in nums.items():
        classes = []                                        # [body, [(sub, piece, placed, pieces)]]
        for n, p, qs in uses:
            b = Body(qs[0])
            for c in classes:
                if c[1][0][1] is p and det(c[0].q.rot) == det(qs[0].rot) or same(c[0], b, painted=n in ROUND_AXIS and PAINTED(p)): c[1].append((n, p, qs)); break
            else: classes.append([b, [(n, p, qs)]])
        names = [{hand_name(number, qs[0], split) for n, p, qs in c[1]} for c in classes]
        each = collections.Counter(x for v in names for x in v); shared = [x for x, k in each.items() if k > 1]; doubled = any(len(v) > 1 for v in names)
        if len(classes) == 1 and not doubled: one += 1; continue
        where = lambda c: "; ".join(f"{sum(len(qs) for m, p, qs in c[1] if (m, p.page, p.pn) == k)*S[k[0]].units}x in {k[0]} page {k[1]}{' as '+k[2] if k[2] != number else ''}{' mirrored' if det(c[0].q.rot) < 0 else ''}" for k in dict.fromkeys((m, p.page, p.pn) for m, p, qs in c[1]))
        lines = [f"{number} {uses[0][1].name}: {len(classes)} shape{'s'*(len(classes) > 1)}"+(f", called {'/'.join(sorted(each))}" if number in split else "")]
        for i, c in enumerate(classes): lines.append(f"    shape {i+1}: {where(c)}"+(f"  -- against shape 1: {differs(classes[0][0], c[0])}" if i else ""))
        (faults if shared or doubled else already).append((lines, "one shape under two names" if doubled else f"not split: {', '.join(shared)} is more than one shape" if shared else "already split"))
    print(f"\n{len(nums)} BP- numbers: {one} are one shape, {len(already)} are two hands that kit.names already splits, {len(faults)} faults ({time.time()-t0:.0f} s)")
    for title, group in (("Already split by kit.names", already), ("FAULTS: kit.names misses or wrongly splits these", faults)):
        if group: print(f"\n{title}:")
        for lines, why in group: print("  "+lines[0]+f"  [{why}]", *lines[1:], sep="\n")
    return bool(faults)

# === groups ===========================================================================================================
def R(pre, a, b): return tuple(f"{pre}{i}" for i in range(a, b+1))
def names_(*v): return lambda ids: [i for i in ids if i in v] if not [x for x in v if x not in ids] else sys.exit(f"no page {[x for x in v if x not in ids]} among {ids}")
def span(a, b): return lambda ids: ids[ids.index(a):ids.index(b)+1]
def starts(*v): return lambda ids: [i for i in ids if i[0] in v]
ALL, REST = (lambda ids: list(ids)), None                 # REST: whatever pages of the sub-assembly no other group names
GROUPS = [("01", "thrust", names_(*R("t", 1, 7))), ("02", "thrust", names_(*R("t", 8, 18))), ("03", "chamber", names_(*R("c", 1, 7))), ("04", "chamber", names_(*R("c", 8, 15))),
          ("05", "pump", names_(*R("p", 1, 7))), ("06", "pump", names_(*R("p", 8, 14))), ("07", "bell", ALL), ("08", "topframe", names_(*R("t", 1, 6))), ("09", "topframe", names_(*R("t", 7, 15))),
          ("10", "band", ALL), ("11", "spine", names_("first", "shut", "webs", "tubes", "ribs", "front", "sides")), ("12", "spine", REST), ("13", "arms", span("box", "cups")), ("14", "arms", REST),
          ("15", "swivel", ALL), ("16", "gears", names_("case", "wheel", "middle", "worm", "bridge", "hood")), ("17", "gears", REST), ("18", "beam", REST), ("19", "beam", names_("springs", "rods", "struts", "rodsin")),
          ("20", "lines", names_("blocks", "carrier", "wings", "ends", "caps")), ("21", "lines", REST), ("22", "shells", starts("r")), ("23", "shells", starts("a")), ("24", "shells", starts("b")),
          ("25", "shells", starts("c")), ("26", "shells", starts("d", "e")), ("27", "nose", names_(*R("n", 1, 8))), ("28", "nose", REST), ("29", "fan", names_(*R("p", 1, 7))), ("30", "fan", REST), ("31", "fins", ALL),
          ("32", "neck", ALL), ("32", "brow", ALL)]

def pages_of(S):
    """(sub, page) -> group."""
    out = {}
    for n, s in S.items():
        ids = [p.id for p in s.pages]; rest = None
        for g, m, pick in GROUPS:
            if m != n: continue
            if pick is REST: rest = g; continue
            for i in pick(ids):
                assert (n, i) not in out, f"{n} page {i} is in groups {out[(n, i)]} and {g}"
                out[(n, i)] = g
        for i in ids:
            if (n, i) not in out and rest: out[(n, i)] = rest
    return out

def numbers(S):
    """BP- number -> (group, sub, page, its pieces): the group of the first page it is on."""
    group = pages_of(S); found = collections.defaultdict(list)
    for n, s in S.items():
        at = {p.id: i for i, p in enumerate(s.pages)}
        for k, p in enumerate(s.pieces):
            if bp(p.pn): found[kit.short(p.pn)].append((whole.NAMES.index(n), at[p.page], k, n, p))
    out = {}
    for number, v in found.items():
        v.sort(key=lambda t: t[:3]); n, page = v[0][3], v[0][4].page
        assert len({t[3] for t in v}) == 1, f"{number} is in several sub-assemblies: {sorted({t[3] for t in v})}; it would be in two groups"
        assert (n, page) in group, f"{number} on {n} page {page} is in no group"
        out[number] = (group[(n, page)], v[0])
    assert set(out) == {kit.short(p.pn) for s in S.values() for p in s.pieces if bp(p.pn)}, "a number is left out"
    return out

def write_groups(S, nums, split, out):
    rows, seq = [], collections.Counter(); order = sorted(nums.items(), key=lambda t: (t[1][0], t[1][1][:3]))
    for number, (g, (_, _, _, n, first)) in order:
        pieces = [p for p in S[n].pieces if kit.short(p.pn) == number]; placed = [q for p in pieces for q in p.placed]; signs = [det(q.rot) for q in placed]
        hands = [("-R", "right", signs.count(1)), ("-L", "left", signs.count(-1))] if number in split else [("", "both" if len(set(signs)) == 2 else "", len(signs))]
        for suffix, lr, count in hands:
            seq[g] += 1
            rows.append([g, seq[g], number+suffix, first.name, n, first.page, count*S[n].units, "x".join(f"{v*1000:.0f}" for v in first.size), first.made, first.mat, AXWORD[whole.AXES.get(n)], lr])
    with open(os.path.join(out, "groups.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("group,order,part_no,name,sub_assembly,first_page,count,size_mm,material,colour,axes,left_right".split(",")); w.writerows(rows)
    print(f"groups.csv: {len(rows)} rows for {len(nums)} BP- numbers, {len(split)} of them in two hands")
    print("  numbers a group: "+", ".join(f"{g} {k}{' (OVER 26)' if k > 26 else ''}" for g, k in sorted(seq.items())))

# === contacts =========================================================================================================
PLANE, E = .0016, .00015                      # two flats this near one plane touch; how far either side of a surface is asked
PAR = math.cos(math.radians(.5))
AX = ("X", "Y", "Z")
def num(v, keep=False):
    t = f"{round(v*1000, 1)+0:.1f}"; return t if keep or not t.endswith(".0") else t[:-2]
def span_(a, b): return f"{num(a)}..{num(b)}"
def vec(n): return "("+", ".join(f"{round(v, 3)+0:.3f}" for v in n)+")"

class Inst:
    """One real piece on the right side or the middle: q in its sub-assembly's axes, g in robot axes."""
    def __init__(s, n, p, q, g, group, name):
        s.n, s.p, s.q, s.g, s.group, s.name, s.S = n, p, q, g, group, name, shape(p); s.hard = not bp(p.pn); s._own = None
    def own(s):
        """Its faces in its sub-assembly's axes."""
        if s._own is None: s._own = placed_faces(s.S, (s.q.rot, s.q.off))
        return s._own

def placed_faces(S, T):
    flats, discs, cyls = S.faces(); F, C = [], []
    def turn(n, sides):
        w = mv(T[0], n); m = canon(w); return m, sides if dot(m, w) > 0 else frozenset(-x for x in sides)
    for n, d, pts, sides in flats:
        v = [app(T, p) for p in pts]; m, sides = turn(n, sides); F.append((m, dot(m, v[0]), v, None, bounds(v), sides))
    for o, n, ri, ro, sides in discs:
        o2 = app(T, o); m, sides = turn(n, sides); e, f = across_(m)
        k = max(range(3), key=lambda i: abs(m[i]))
        if abs(m[k]) > .9999: e, f = [tuple(float(i == j) for i in range(3)) for j in range(3) if j != k]
        v = [add(o2, add(mul(e, ro*math.cos(i*math.pi/36)), mul(f, ro*math.sin(i*math.pi/36)))) for i in range(72)]
        F.append((m, dot(m, o2), v, (o2, ri, ro), bounds(v), sides))
    for a, n, t0, t1, r, sag, sides in cyls:
        a2 = app(T, a); d = mv(T[0], n)
        if canon(d) != d: d, t0, t1 = mul(d, -1), -t1, -t0
        shift = dot(a2, d); base = sub(a2, mul(d, shift)); t0 += shift; t1 += shift
        ext = tuple(r*math.sqrt(max(0, 1-d[i]*d[i])) for i in range(3)); p0, p1 = add(base, mul(d, t0)), add(base, mul(d, t1))
        C.append((base, d, t0, t1, r, (tuple(min(p0[i], p1[i])-ext[i] for i in range(3)), tuple(max(p0[i], p1[i])+ext[i] for i in range(3))), sides, sag))
    return F, C

def hull2(P):
    P = sorted(set((round(x, 7), round(y, 7)) for x, y in P)); H = []
    if len(P) < 3: return P
    for S in (P, P[::-1]):
        h = []
        for p in S:
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0]) <= 0: h.pop()
            h.append(p)
        H += h[:-1]
    return H                                   # anticlockwise
def left(a, b, p): return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
def clip(P, Q):
    for a, b in zip(Q, Q[1:]+Q[:1]):
        out = []
        for p, q in zip(P, P[1:]+P[:1]):
            u, v = left(a, b, p), left(a, b, q)
            if u >= -1e-10: out.append(p)
            if (u > 1e-10 and v < -1e-10) or (u < -1e-10 and v > 1e-10): t = u/(u-v); out.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
        P = out
        if len(P) < 3: return []
    return P
def width(P):
    return min((max(abs(left(a, b, p)) for p in P)/math.dist(a, b) for a, b in zip(P, P[1:]+P[:1]) if math.dist(a, b) > 1e-6), default=0)

def push(real, at, end, step):
    """The last coordinate that is still real going from `at` (real) towards `end`."""
    good = at
    while abs(end-good) > 1e-6:
        nxt = good+max(-step, min(step, end-good))
        if real(nxt): good = nxt; continue
        bad = nxt
        for _ in range(14):
            m = (good+bad)/2; good, bad = (m, bad) if real(m) else (good, m)
        break
    return good
def cells(a, b, size, least, most):
    n = max(least, min(most, math.ceil((b-a)/size))); i = min(5e-5, (b-a)/4)
    return [a+i]+[a+(b-a)*(k+.5)/n for k in range(n)]+[b-i], (b-a)/n

def flat_touch(A, B, TA, TB, fa, fb):
    """Where flat face fa of A and fb of B lie against each other. TA, TB: from A's sub-assembly axes to each piece's own."""
    n, d, va, disc_a, _, sa = fa; m, e, vb, disc_b, _, sb = fb
    if dot(m, n) < 0: m, sb = mul(m, -1), frozenset(-x for x in sb)
    if len(sa | sb) < 2 or abs(dot(n, vb[0])-d) > PLANE: return None
    k = max(range(3), key=lambda i: abs(n[i])); square = abs(n[k]) > .99999
    if square: U, V = [tuple(float(i == j) for i in range(3)) for j in range(3) if j != k]
    else: U = unit(cross(n, (0, 0, 1) if abs(n[2]) < .9 else (0, 1, 0))); V = cross(n, U)
    flat = lambda pts: [(dot(p, U), dot(p, V)) for p in pts]
    P = clip(hull2(flat(va)), hull2(flat(vb)))
    if not P or width(P) < .003: return None
    lo = [min(p[i] for p in P) for i in (0, 1)]; hi = [max(p[i] for p in P) for i in (0, 1)]
    off = lambda pl, u, v: tuple(pl*n[i]+u*U[i]+v*V[i] for i in range(3))
    eb = dot(n, vb[0])
    na, nb = mv(TA[0], n), mv(TB[0], n)
    holes = [((dot(x[0], U), dot(x[0], V)), x[1]) for x in (disc_a, disc_b) if x and x[1]]
    edges = list(zip(P, P[1:]+P[:1]))
    def real(u, v):
        if any(left(a, b, (u, v)) < -2e-9 for a, b in edges): return 0
        if any(math.dist((u, v), c) < r for c, r in holes): return 0
        p = app(TA, off(d, u, v)); x = A.S.inside((p[0]-E*na[0], p[1]-E*na[1], p[2]-E*na[2]))
        if x == A.S.inside((p[0]+E*na[0], p[1]+E*na[1], p[2]+E*na[2])): return 0
        q = app(TB, off(d, u, v)); j = eb-d; q = (q[0]+j*nb[0], q[1]+j*nb[1], q[2]+j*nb[2]); y = B.S.inside((q[0]-E*nb[0], q[1]-E*nb[1], q[2]-E*nb[2]))
        if y == B.S.inside((q[0]+E*nb[0], q[1]+E*nb[1], q[2]+E*nb[2])) or x == y: return 0
        return -1 if x else 1                                   # which way A's face looks along n
    def out_normal(sign): return mul(n, -sign)                      # x True (A's stuff on the -n side) -> looks +n
    # a round face lying wholly on the other: ask round its middle, and give it as a ring
    for disc in (disc_a, disc_b):
        if not disc: continue
        c, ri, ro = disc; cu, cv = dot(c, U), dot(c, V)
        if any(math.dist(p, (cu, cv)) > ro+1e-5 for p in P) or max(p[0] for p in P)-min(p[0] for p in P) < 2*ro*.997: continue
        rs, dr = cells(ri, ro, .0012, 6, 30); angles = [2*math.pi*i/36 for i in range(36)]
        at = lambda r, a: real(cu+r*math.cos(a), cv+r*math.sin(a))
        hit = [(r, a, at(r, a)) for a in angles for r in rs]; hit = [h for h in hit if h[2]]
        if not hit: return None
        rmin, rmax = min(h[0] for h in hit), max(h[0] for h in hit)
        if len({h[1] for h in hit}) < 34: break                      # not a whole ring: give it as a rectangle
        for h in [x for x in hit if x[0] == rmax][:4]: rmax = max(rmax, push(lambda r: at(r, h[1]), h[0], ro, dr))
        for h in [x for x in hit if x[0] == rmin][:4]: rmin = min(rmin, push(lambda r: at(r, h[1]), h[0], ri, dr))
        if rmax-rmin < .0015 or 2*rmax < .003: return None
        sign = 1 if sum(h[2] for h in hit) > 0 else -1
        ro_, ri_ = (ro if ro-rmax < 1.5e-4 else rmax), (ri if rmin-ri < 1.5e-4 else rmin)
        return dict(kind="flat", n=out_normal(sign), d=d, U=U, V=V, ring=(cu, cv, ri_, ro_), box=[cu-ro_, cu+ro_, cv-ro_, cv+ro_], fill=1)
    for grid in (14, 48):
        us, du = cells(lo[0], hi[0], .004, 4, grid); vs, dv = cells(lo[1], hi[1], .004, 4, grid); hit, asked = [], 0
        mid = [sum(p[i] for p in P)/len(P) for i in (0, 1)]
        extra = [tuple(p[i]+(mid[i]-p[i])*min(.5, 8e-5/max(1e-9, math.dist(p, mid))) for i in (0, 1)) for p in P]
        for u, v in itertools.chain(itertools.product(us, vs), extra):
            if any(left(a, b, (u, v)) < -2e-9 for a, b in edges): continue
            asked += 1; s = real(u, v)
            if s: hit.append((u, v, s))
        if hit or max(hi[0]-lo[0], hi[1]-lo[1]) < .1: break
    if not hit: return None
    box = [min(h[0] for h in hit), max(h[0] for h in hit), min(h[1] for h in hit), max(h[1] for h in hit)]
    for side, (axis, want, end, step) in enumerate(((0, min, lo[0], du), (0, max, hi[0], du), (1, min, lo[1], dv), (1, max, hi[1], dv))):
        if abs(box[side]-end) < 1.2e-4: box[side] = end; continue
        ext = [h for h in hit if h[axis] == box[side]]
        for h in ext[::max(1, len(ext)//4)][:5]:
            box[side] = want(box[side], push(lambda x, h=h, axis=axis: real(x, h[1]) if axis == 0 else real(h[0], x), h[axis], end, step))
        if abs(box[side]-end) < 1.2e-4: box[side] = end
    if box[1]-box[0] < .003 or box[3]-box[2] < .003: return None
    sign = 1 if sum(h[2] for h in hit) > 0 else -1
    area = len(hit)/max(1, asked)*abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in edges))/2
    return dict(kind="flat", n=out_normal(sign), d=d, U=U, V=V, ring=None, box=box, fill=min(1, area/((box[1]-box[0])*(box[3]-box[2]))))

def round_touch(A, B, TA, TB, ca, cb):
    """Where cylinder ca of A and cb of B sit one in the other."""
    a, d, t0, t1, r, _, sa, ga = ca; b, f, u0, u1, s, _, sb, gb = cb
    if dot(d, f) < 0: f, u0, u1 = mul(f, -1), -u1, -u0
    if len(sa | sb) < 2 or norm(cross(d, f)) > .009 or abs(r-s) > .002: return None
    lo, hi = max(t0, u0), min(t1, u1)
    if hi-lo < .003: return None
    mid = (lo+hi)/2; w = sub(add(b, mul(f, mid)), add(a, mul(d, mid)))
    if norm(sub(w, mul(d, dot(w, d)))) > .001: return None
    e1 = unit(cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))); e2 = cross(d, e1)
    k = max(36, min(96, math.ceil(2*math.pi*r/.01)))
    def real(t, ang):
        e = add(mul(e1, math.cos(ang)), mul(e2, math.sin(ang))); ea = mv(TA[0], e); eb = mv(TB[0], e)
        ia, ib = ga+E, gb+E
        p = app(TA, add(add(a, mul(d, t)), mul(e, r))); x = A.S.inside((p[0]-ia*ea[0], p[1]-ia*ea[1], p[2]-ia*ea[2]))
        if x == A.S.inside((p[0]+E*ea[0], p[1]+E*ea[1], p[2]+E*ea[2])): return 0
        q = app(TB, add(add(b, mul(f, t)), mul(e, s))); y = B.S.inside((q[0]-ib*eb[0], q[1]-ib*eb[1], q[2]-ib*eb[2]))
        if y == B.S.inside((q[0]+E*eb[0], q[1]+E*eb[1], q[2]+E*eb[2])) or x == y: return 0
        return 1 if x else -1                                   # 1: A is inside (its stuff towards the axis)
    ts, dt = cells(lo, hi, .004, 4, 30)
    hit = [(t, i, v) for i in range(k) for t in ts for v in [real(t, 2*math.pi*i/k)] if v]
    if not hit and hi-lo > .12:
        ts, dt = cells(lo, hi, .002, 4, 200); hit = [(t, i, v) for i in range(0, k, 3) for t in ts for v in [real(t, 2*math.pi*i/k)] if v]
    if not hit: return None
    inner = 1 if sum(h[2] for h in hit) > 0 else -1; hit = [h for h in hit if h[2] == inner]
    tmin, tmax = min(h[0] for h in hit), max(h[0] for h in hit)
    ends = []
    for val, end, want in ((tmin, lo, min), (tmax, hi, max)):
        if abs(val-end) < 1.2e-4: ends.append(end); continue
        ext = [h for h in hit if h[0] == val]; got = val
        for h in ext[::max(1, len(ext)//4)][:5]: got = want(got, push(lambda t, h=h: real(t, 2*math.pi*h[1]/k), h[0], end, dt))
        ends.append(end if abs(got-end) < 1.2e-4 else got)
    arc = len({h[1] for h in hit})/k
    if ends[1]-ends[0] < .003 or arc*2*math.pi*min(r, s) < .003: return None
    return dict(kind="round", a=a, d=d, lo=ends[0], hi=ends[1], ra=r, rb=s, inner=inner, arc=arc, strips=(ga > 0, gb > 0))

def join_patches(found):
    """One face once: patches of the same plane (or cylinder) that touch become one."""
    groups = collections.defaultdict(list)
    for c in found:
        if c["kind"] == "flat": k = ("f", key(c["n"]), round(c["d"]*5000), c["ring"] and (round(c["ring"][0], 4), round(c["ring"][1], 4)))
        else: k = ("r", key(c["a"]), key(c["d"]), round(c["ra"]*20000), round(c["rb"]*20000), c["inner"])
        groups[k].append(c)
    out = []
    for k, v in groups.items():
        if k[0] == "r":
            v.sort(key=lambda c: c["lo"]); cur = dict(v[0])
            for c in v[1:]:
                if c["lo"] > cur["hi"]+5e-4: out.append(cur); cur = dict(c)
                else: cur["hi"] = max(cur["hi"], c["hi"]); cur["arc"] = max(cur["arc"], c["arc"])
            out.append(cur)
        elif k[3]:
            c = dict(v[0]); ri = min(x["ring"][2] for x in v); ro = max(x["ring"][3] for x in v); c["ring"] = (c["ring"][0], c["ring"][1], ri, ro); c["box"] = [c["ring"][0]-ro, c["ring"][0]+ro, c["ring"][1]-ro, c["ring"][1]+ro]; out.append(c)
        else:
            boxes = [(list(c["box"]), c["fill"]*(c["box"][1]-c["box"][0])*(c["box"][3]-c["box"][2])) for c in v]; merged = True
            while merged:
                merged = False
                for i, j in itertools.combinations(range(len(boxes)), 2):
                    (x, p), (y, q) = boxes[i], boxes[j]
                    if x[0] <= y[1]+5e-4 and y[0] <= x[1]+5e-4 and x[2] <= y[3]+5e-4 and y[2] <= x[3]+5e-4:
                        over = max(0, min(x[1], y[1])-max(x[0], y[0]))*max(0, min(x[3], y[3])-max(x[2], y[2]))
                        boxes[i] = ([min(x[0], y[0]), max(x[1], y[1]), min(x[2], y[2]), max(x[3], y[3])], max(p, q, p+q-over)); del boxes[j]; merged = True; break
            for box, area in boxes: out.append(dict(v[0], box=box, fill=min(1, area/((box[1]-box[0])*(box[3]-box[2])))))
    return out

def words(c):
    """(what makes two faces the same face, the text, the short place of another one)."""
    if c["kind"] == "flat":
        n, U, V, d = c["n"], c["U"], c["V"], c["d"]; k = max(range(3), key=lambda i: abs(n[i])); square = abs(n[k]) > .99999
        if square:
            face = f"faces {'+' if n[k] > 0 else '-'}{AX[k]} at {AX[k]} {num(d, True)}"; names_uv = [AX[i] for i in range(3) if i != k]
            box = c["box"]; mid = ((box[0]+box[1])/2, (box[2]+box[3])/2)
            if c["ring"]:
                cu, cv, ri, ro = c["ring"]; size = f"disc Ø{num(2*ro, True)}" if ri < 1e-4 else f"ring Ø{num(2*ro, True)} with Ø{num(2*ri, True)} inside"
                return (face, size), f"{face}, {size}, centre {names_uv[0]} {num(cu)}, {names_uv[1]} {num(cv)}", f"{names_uv[0]} {num(cu)} {names_uv[1]} {num(cv)}"
            part = "" if c["fill"] > .9 else f" (about {c['fill']*100:.0f}% of that rectangle)"
            sig = (face, round((box[1]-box[0])*2000), round((box[3]-box[2])*2000), part)
            return sig, f"{face}, {names_uv[0]} {span_(box[0], box[1])}, {names_uv[1]} {span_(box[2], box[3])}{part}", f"{names_uv[0]} {num(mid[0])} {names_uv[1]} {num(mid[1])}"
        d_out = d if dot(n, canon(n)) > 0 else -d
        face = f"faces {vec(n)} at {num(d_out, True)} along it"
        box = c["box"]; corner = [tuple(n[i]*d_out+u*U[i]+v*V[i] for i in range(3)) for u in box[:2] for v in box[2:]]; mid = mul(tuple(map(sum, zip(*corner))), .25)
        if c["ring"]:
            cu, cv, ri, ro = c["ring"]; o = tuple(n[i]*d_out+cu*U[i]+cv*V[i] for i in range(3)); size = f"disc Ø{num(2*ro, True)}" if ri < 1e-4 else f"ring Ø{num(2*ro, True)} with Ø{num(2*ri, True)} inside"
            return (face, size), f"{face}, {size}, centre "+", ".join(f"{AX[i]} {num(o[i])}" for i in range(3)), " ".join(f"{AX[i]} {num(o[i])}" for i in range(3))
        sig = (face, round((box[1]-box[0])*2000), round((box[3]-box[2])*2000))
        text = f"{face}, {num(box[1]-box[0])}x{num(box[3]-box[2])}, "+", ".join(f"{AX[i]} {span_(min(p[i] for p in corner), max(p[i] for p in corner))}" for i in range(3))
        return sig, text, "middle "+" ".join(f"{AX[i]} {num(mid[i])}" for i in range(3))
    a, d, lo, hi = c["a"], c["d"], c["lo"], c["hi"]; k = max(range(3), key=lambda i: abs(d[i])); square = abs(d[k]) > .99999
    da, db = (f"Ø{num(2*c[k], True)}"+(" (flat strips)" if strips else "") for k, strips in zip(("ra", "rb"), c["strips"])); size = f"{da} {'in' if c['inner'] > 0 else 'round'} {db}"; arc = "" if c["arc"] > .94 else f", over {c['arc']*360:.0f}° of the circle"
    if square:
        others = [i for i in range(3) if i != k]; thru = ", ".join(f"{AX[i]} {num(a[i], True)}" for i in others)
        sig = (size, AX[k], round((hi-lo)*2000), arc)
        return sig, f"{size}, axis along {AX[k]} through {thru}, {AX[k]} {span_(lo, hi)}{arc}", " ".join(f"{AX[i]} {num(a[i])}" for i in others)+f" {AX[k]} {span_(lo, hi)}"
    p, q = add(a, mul(d, lo)), add(a, mul(d, hi)); pt = lambda v: ", ".join(f"{AX[i]} {num(v[i])}" for i in range(3))
    return (size, key(d), round((hi-lo)*2000), arc), f"{size}, axis {vec(d)} from ({pt(p)}) to ({pt(q)}){arc}", f"({pt(p)})"

def across(piece, S):
    """Width of a piece of hardware: round ones by their biggest diameter, others by their second side."""
    S.parse(); rings = [r for f in S.add_faces for _, r in f.rings.values()]
    return max(2*max(rings), 0) if rings and all(f.rings for f in S.add_faces) else piece.size[1]

def contacts(S, nums, split, out, loose_all=False):
    t0 = time.time(); inst = []
    for n, s in S.items():
        for p in s.pieces:
            for q in p.placed:
                g = whole.in_place(n, q, 1)
                if max(g.lo[0], g.hi[0]) < -.05: continue                        # this side and the middle
                number = kit.short(p.pn)
                inst.append(Inst(n, p, q, g, nums[number][0] if bp(number) else "hardware", hand_name(number, q, split) if bp(number) else number))
    frames = {}
    for x in inst:
        if x.n not in frames: z = whole.in_place(x.n, kit.Placed(x.p, (0, 0, 0)), 1); frames[x.n] = (z.rot, z.off)
    wide = {}
    def big(x):
        if id(x.p) not in wide: wide[id(x.p)] = across(x.p, x.S) >= .0199
        return wide[id(x.p)]
    inst.sort(key=lambda x: x.g.lo[0]); live, pairs = [], []
    for x in inst:
        live = [y for y in live if y.g.hi[0]+PLANE > x.g.lo[0]]
        for y in live:
            if x.group == y.group or not meets((x.g.lo, x.g.hi), (y.g.lo, y.g.hi), PLANE): continue
            A, B = sorted((x, y), key=lambda z: (z.hard, z.group, z.name, z.n))
            if B.hard and not big(B): continue
            pairs.append((A, B))
        live.append(x)
    pairs.sort(key=lambda t: (t[0].group, t[0].name, t[1].group, t[1].name, t[0].q.off, t[1].q.off))
    print(f"contacts: {len(inst)} pieces on the right and middle, {len(pairs)} pairs near enough to ask ({time.time()-t0:.0f} s)", flush=True)
    rows, moved, loose = collections.OrderedDict(), {}, []
    for i, (A, B) in enumerate(pairs):
        if i and not i % 500: print(f"  {i} pairs, {len(rows)} faces, {time.time()-t0:.0f} s", flush=True)
        Fa = frames[A.n]; BtoA = after(inv(Fa), (B.g.rot, B.g.off)); TA = inv((A.q.rot, A.q.off)); TB = inv(BtoA)
        k = (id(B.q), id(B.n), A.n)
        if k not in moved: moved[k] = placed_faces(B.S, BtoA)
        (FA, CA), (FB, CB) = A.own(), moved[k]
        boxA = bounds([app((A.q.rot, A.q.off), v) for v in itertools.product(*zip(A.S.lo, A.S.hi))]); boxB = bounds([app(BtoA, v) for v in itertools.product(*zip(B.S.lo, B.S.hi))])
        both = (tuple(max(boxA[0][j], boxB[0][j])-PLANE for j in range(3)), tuple(min(boxA[1][j], boxB[1][j])+PLANE for j in range(3)))
        fa = [f for f in FA if meets(f[4], both, 0)]; fb = [f for f in FB if meets(f[4], both, 0)]
        ca = [c for c in CA if meets(c[5], both, 0)]; cb = [c for c in CB if meets(c[5], both, 0)]
        found = []
        for x in fa:
            for y in fb:
                if abs(dot(x[0], y[0])) < PAR or not meets(x[4], y[4], PLANE): continue
                c = flat_touch(A, B, TA, TB, x, y)
                if c: found.append(c)
        for x in ca:
            for y in cb:
                if abs(x[4]-y[4]) > .002 or not meets(x[5], y[5], .002): continue
                c = round_touch(A, B, TA, TB, x, y)
                if c: found.append(c)
        if not found:
            if not B.hard: loose.append((A, B))
            continue
        for c in join_patches(found):
            sig, text, brief = words(c)
            r = rows.setdefault((A.group, A.name, B.group, B.name, c["kind"], AXWORD[whole.AXES.get(A.n)], sig), {"text": text, "brief": brief, "others": [], "count": 0})
            if r["count"]: r["others"].append(brief)
            r["count"] += 1
    with open(os.path.join(out, "contacts.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("group,part_no,other_group,other_part_no,kind,where_and_size_mm,axes,count".split(","))
        for (g, a, h, b, kind, axes, sig), r in sorted(rows.items(), key=lambda t: (t[0][0], t[0][1], t[0][2], t[0][3], t[0][4], t[1]["text"])):
            w.writerow([g, a, h, b, kind, r["text"]+("; the same again at "+" / ".join(r["others"]) if r["others"] else ""), axes, r["count"]])
    hard = sum(1 for k in rows if k[2] == "hardware"); kinds = collections.Counter(k[4] for k in rows)
    print(f"contacts.csv: {len(rows)} rows ({kinds['flat']} flat, {kinds['round']} round; {hard} against hardware), {len({(k[1], k[3]) for k in rows})} pairs of part numbers ({time.time()-t0:.0f} s)")
    # pairs of our own parts that touch and have no face above: slanted-on-edge, cones, balls, faceless solids
    have = {(k[1], k[3]) for k in rows}; bare, asked = collections.OrderedDict(), collections.Counter()
    for A, B in loose:
        k = (A.name, B.name)
        if k in have or k in bare or asked[k] > 3: continue          # four places of a pair are enough to ask
        asked[k] += 1
        if whole.touch(A.g, B.g, PLANE, 300): bare[k] = (A, B)
    print(f"  {len(bare)} pairs of BP- numbers in different groups come within {PLANE*1000} mm with no flat or round face: "+("" if loose_all else "(add `loose` for all)"))
    for (a, b), (A, B) in list(bare.items())[:None if loose_all else 8]: print(f"    {a} {A.p.name} ({A.group}) / {b} {B.p.name} ({B.group})")
    blind = sorted({f"{kit.short(p.pn)} ({n})" for n, s in S.items() for p in s.pieces if any(not g.faces for g in p.add+p.cut)})
    if blind: print("  solids without faces, so unseen: "+", ".join(blind))

def main():
    args = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); words_ = [a for a in sys.argv[1:] if "=" not in a]
    if "subs" in args:
        S = {n: __import__(n).SUB for n in whole.NAMES if n in args["subs"].split(",")}
        if "twins" not in words_ and "out" not in args: sys.exit("subs= needs out=DIR: a part of the backpack never goes into model-briefs")
    else: S = whole.subs()
    if "twins" in words_: sys.exit(twins(S))
    out = args.get("out", OUT); os.makedirs(out, exist_ok=True); t0 = time.time()
    nums = numbers(S); split = split_of(S)
    write_groups(S, nums, split, out)
    contacts(S, nums, split, out, "loose" in words_)
    print(f"done in {time.time()-t0:.0f} s")
if __name__ == "__main__":
    turn = kit._turn(); main()
