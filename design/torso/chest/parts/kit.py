"""Shared by every chest sub-assembly: solids with holes, the fit and way-in checks, the parts list, the minutes and the drawings.

A sub-assembly is one file beside this one that makes a `SUB = kit.Sub(...)` and ends with `kit.main(SUB)`:
    python3 design/torso/chest/parts/NAME.py           checks it and writes NAME.csv
    python3 design/torso/chest/parts/NAME.py draw      also draws NAME-apart.jpg and NAME-together.jpg
    python3 design/torso/chest/parts/NAME.py pick CH-955 CH-958     quick: only what touches these pieces; writes nothing
Robot axes, metres: X right, Y forward, Z up. Pure Python; Pillow only for drawings.
"""
import copy, csv, heapq, itertools, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TOL = .0015                                   # overlap up to this counts as touching
FIST = .125                                   # largest side of anything ready-made
COL = {"frame": (128, 130, 131), "dark": (74, 77, 80), "steel": (205, 212, 218), "yellow": (242, 183, 5), "ochre": (196, 126, 22), "ivory": (205, 197, 186), "cockpit": (150, 164, 176),
       "rubber": (44, 46, 49), "copper": (190, 112, 62), "brass": (200, 168, 80), "glass": (70, 150, 190), "leather": (92, 62, 48), "green": (60, 110, 84), "red": (196, 60, 42), "ghost": (222, 224, 226)}

# --- solids: depth(p) is how far p is inside (negative outside); it never changes faster than p moves -------------------
class Shape:
    def __init__(s, lo, hi, depth, faces): s.lo, s.hi, s.depth, s.faces = tuple(lo), tuple(hi), depth, faces
def _unit(v): m = math.sqrt(sum(a*a for a in v)); return tuple(a/m for a in v)
def _cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def _dot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def _basis(d, up=None):
    d = _unit(d); up = up or ((0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)); e = _unit(_cross(d, up)); return d, e, _cross(e, d)
def box(x0, x1, y0, y1, z0, z1):
    def depth(p): return min(p[0]-x0, x1-p[0], p[1]-y0, y1-p[1], p[2]-z0, z1-p[2])
    a, b = [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)]
    return Shape((x0, y0, z0), (x1, y1, z1), depth, [a, b]+[[a[i], a[(i+1) % 4], b[(i+1) % 4], b[i]] for i in range(4)])
def bar(a, b, w, h, up=None):
    """Square bar from a to b: w wide sideways, h high along `up` (default as near Z as it can be)."""
    n = math.dist(a, b); d, e, f = _basis([q-p for p, q in zip(a, b)], up)
    def depth(p): q = (p[0]-a[0], p[1]-a[1], p[2]-a[2]); t = _dot(q, d); return min(t, n-t, w/2-abs(_dot(q, e)), h/2-abs(_dot(q, f)))
    r = [[tuple(c[i]+u*w/2*e[i]+v*h/2*f[i] for i in range(3)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c in (a, b)]
    return _hull(r[0]+r[1], depth, r+[[r[0][i], r[0][(i+1) % 4], r[1][(i+1) % 4], r[1][i]] for i in range(4)])
def _hull(pts, depth, faces): return Shape([min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)], depth, faces)
def rod(o, d, n, r, r0=0, r2=None, m=20):
    """Round bar, tube (inner radius r0) or cone (far radius r2) of length n from o along d."""
    d, e, f = _basis(d); r2 = r if r2 is None else r2; k = 1/math.hypot(1, (r2-r)/n)
    def depth(p):
        q = (p[0]-o[0], p[1]-o[1], p[2]-o[2]); t = _dot(q, d); c = math.sqrt(max(0, _dot(q, q)-t*t)); v = min(t, n-t, (r+(r2-r)*t/n-c)*k); return min(v, c-r0) if r0 else v
    ring = lambda t, s: [tuple(o[i]+t*d[i]+s*(math.cos(2*math.pi*j/m)*e[i]+math.sin(2*math.pi*j/m)*f[i]) for i in range(3)) for j in range(m)]
    a, b = ring(0, r), ring(n, r2); fs = [("soft", [a[i], a[(i+1) % m], b[(i+1) % m], b[i]]) for i in range(m)]
    if r0:
        x, y = ring(0, r0), ring(n, r0); fs += [("soft", [u[i], u[(i+1) % m], v[(i+1) % m], v[i]]) for u, v in ((a, x), (b, y), (x, y)) for i in range(m)]
    else: fs += [a, b]
    out = _hull(a+b, depth, fs); out.rod = (tuple(o), d, n, r); out.bore, out.far = r0, r2; return out
def ball(c, r, r0=0, half=None, n=12):
    """Ball or shell; half=(nx,ny,nz) keeps only the half on that side of the centre."""
    h = _unit(half) if half else None
    def depth(p):
        q = (p[0]-c[0], p[1]-c[1], p[2]-c[2]); m = math.sqrt(_dot(q, q)); v = min(r-m, m-r0) if r0 else r-m; return min(v, _dot(q, h)) if h else v
    d, e, f = _basis(h or (0, 0, 1)); fs = []
    pt = lambda a, b, s=r: tuple(c[i]+s*(math.sin(a)*d[i]+math.cos(a)*(math.cos(b)*e[i]+math.sin(b)*f[i])) for i in range(3))
    A = [(0 if h else -math.pi/2)+j*(math.pi/2 if h else math.pi)/n for j in range(n+1)]; B = [2*math.pi*j/(2*n) for j in range(2*n+1)]
    for s in ([r, r0] if r0 and h else [r]): fs += [("soft", [pt(a0, b0, s), pt(a0, b1, s), pt(a1, b1, s), pt(a1, b0, s)]) for a0, a1 in zip(A, A[1:]) for b0, b1 in zip(B, B[1:])]
    if h: fs += [("soft", [pt(0, b0), pt(0, b1), pt(0, b1, r0), pt(0, b0, r0)]) for b0, b1 in zip(B, B[1:])]
    return Shape([a-r for a in c], [a+r for a in c], depth, fs)
def prism(pts, axis, lo, hi):
    """Plate with a convex outline. pts are (y,z) for axis 'x', (x,z) for 'y', (x,y) for 'z'. Use several for an outline that isn't convex."""
    k = "xyz".index(axis); at = lambda q, t: tuple([*q[:k], t, *q[k:]]); area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1]))
    E = []
    for a, b in zip(pts, pts[1:]+pts[:1]):
        m = math.dist(a, b); s = 1 if area > 0 else -1; E.append((-(b[1]-a[1])/m*s, (b[0]-a[0])/m*s, a))
    i, j = [n for n in range(3) if n != k]
    def depth(p): return min(p[k]-lo, hi-p[k], min(u*(p[i]-a[0])+v*(p[j]-a[1]) for u, v, a in E))
    r = [[at(q, t) for q in pts] for t in (lo, hi)]; n = len(pts)
    return _hull(r[0]+r[1], depth, r+[[r[0][m], r[0][(m+1) % n], r[1][(m+1) % n], r[1][m]] for m in range(n)])

class Placed:
    """One real piece: the shapes of a Piece moved to its place, perhaps mirrored."""
    def __init__(s, piece, off, flip=(1, 1, 1)):
        s.piece, s.off, s.flip, s.key = piece, off, flip, piece.pn
        P = [[tuple(f*v for f, v in zip(flip, c)) for c in (a.lo, a.hi)] for a in piece.add]
        s.lo = tuple(min(c[i] for q in P for c in q)+off[i] for i in range(3)); s.hi = tuple(max(c[i] for q in P for c in q)+off[i] for i in range(3))
    def depth(s, p, o=(0, 0, 0)):
        q = [(p[i]-s.off[i]-o[i])*s.flip[i] for i in range(3)]; v = max(a.depth(q) for a in s.piece.add)
        for c in s.piece.cut: v = min(v, -c.depth(q))
        return v
    def faces(s, o=(0, 0, 0), k=1.0, at=(0, 0, 0)):
        for a in s.piece.add:
            for f in a.faces:
                soft = f[0] == "soft"; pts = [tuple((v[i]*s.flip[i]+s.off[i]+o[i]-at[i])*k for i in range(3)) for v in (f[1] if soft else f)]
                yield (pts, COL[s.piece.mat], "soft") if soft else (pts, COL[s.piece.mat])

class Piece:
    """pn: part number. page: the page it goes on. add/cut: its solids and its holes, in place. at: places as offsets; mirror 'x' also puts one at -X ('y' at -Y).
    hands=True: mirrored copies are another shape, so they get a number of their own: CH-110 becomes CH-110-R (as drawn) and CH-110-L. First try to make the piece its own mirror image. `fits`, `moves` and the drawings may go on saying CH-110 for both.
    alike: only where the second unit is the first one's mirror image (Sub, second="mirror"): that unit has this very piece all the same, laid the other way about. Seen in a mirror it sits as drawn here but flipped at X = alike, and the check tries it there too.
    way: offsets it passes on its way in, ending where it sits, e.g. [(0,0,.2)]. joint: how it is held for good; holds: what holds it until then; job: what it does.
    carry: pocket, hand, two-hand, trolley, hoist or crane; what weighs over 25 kg and doesn't say so itself, and all over 60 kg, is listed in HEAVY, which wins. mat: a colour of COL. made: its material in words. ready: why it comes ready-made, for a sealed thing the size of a fist."""
    def __init__(s, pn, name, page, add, job, joint, holds, way=(), cut=(), at=((0, 0, 0),), mirror="", carry="hand", tool="hand", mat="frame", made="steel", ready="", apart=None, label=True, hands=False, alike=None):
        s.pn, s.name, s.page, s.add, s.cut, s.job, s.joint, s.holds, s.carry, s.tool, s.mat, s.made, s.ready, s.label = pn, name, page, list(add), list(cut)+eyecuts(pn, add), job, joint, holds, heavy(pn) or carry, tool, mat, made, ready, label; s.hands, s.was, s.alike, s.share = hands, pn, alike, 1      # share: .5 for one piece to every two units
        m = re.fullmatch(r"(H|C|L|W|N|D|R|P)-(\d\d)(\d{3})?", short(pn))     # shared hardware has one name everywhere; a cone-nosed drift pin isn't a dowel
        if m and not name.startswith("Drift"): d, n = int(m[2]), int(m[3] or 0); s.name = {"H": f"M{d} × {n} screw", "C": f"M{d} × {n} socket screw", "L": f"M{d} × {n} low screw", "W": f"M{d} washer", "N": f"M{d} nut", "D": f"Ø{d} × {n} pin", "R": f"Spring ring Ø{d}", "P": f"Ø{d} × {n} split pin"}[m[1]]
        if not s.ready and pn.startswith("CH-") and re.search(r"(cable|lead|wire|loom)s?$", name, re.I) and max(max(a.hi[i] for a in s.add)-min(a.lo[i] for a in s.add) for i in range(3)) > FIST: s.ready = "Lead: a cable with its plugs on, coiled to the size of a fist"
        s.way = [tuple(w) for w in way]+[(0, 0, 0)]; s.apart = tuple(apart) if apart else s.way[0]
        flips = [(1, 1, 1)]
        for a in mirror: flips += [tuple(-f if i == "xy".index(a) else f for i, f in enumerate(q)) for q in flips]
        s.placed = [Placed(s, tuple(o[i]*f[i] for i in range(3)), f) for o in at for f in flips]
        s.size = sorted((max(a.hi[i] for a in s.add)-min(a.lo[i] for a in s.add) for i in range(3)), reverse=True)
def _hands(p):
    """A piece and its mirror image as two pieces with their own numbers."""
    a, *at = p.pn.split("@"); mid = min(x.lo[0] for x in p.add)+max(x.hi[0] for x in p.add); out = []
    for side, turn in (("R", 1), ("L", -1)):
        q = copy.copy(p); q.pn = "@".join([f"{a}-{side}", *at]); q.placed = [Placed(q, z.off, z.flip) for z in p.placed if z.flip[0]*z.flip[1]*z.flip[2]*(1 if mid >= 0 else -1) == turn]
        if out: q.label = False
        if q.placed: out.append(q)
    return out
def _lefts(pieces):
    """The numbers only the second, mirrored unit has: CH-802-L for a drawn CH-802-R, at its own place on the other side."""
    out = []; have = {p.pn for p in pieces}
    for p in pieces:
        if not p.hands: continue
        a, *at = p.pn.split("@"); pn = "@".join([a[:-1]+{"R": "L", "L": "R"}[a[-1]], *at])
        if pn in have: continue
        q = copy.copy(p); q.pn, q.twin, q.label = pn, p.pn, False; q.placed = [Placed(q, (-z.off[0], *z.off[1:]), (-z.flip[0], *z.flip[1:])) for z in p.placed]; out.append(q)
    return out
def other(sub):
    """The second, mirrored unit as a mirror shows it: the first one, with every `alike` piece flipped where it lies."""
    s = copy.copy(sub); s.pieces = []; s.second = "seen"
    for p in sub.pieces:
        q = copy.copy(p); s.pieces.append(q)
        q.placed = [Placed(q, z.off, z.flip) if p.alike is None else Placed(q, (2*p.alike-z.off[0], *z.off[1:]), (-z.flip[0], *z.flip[1:])) for z in p.placed]
    return s
def across(sub):
    """The second, mirrored unit's pieces at their real place on the other side of the chest."""
    return [Placed(z.piece, (-z.off[0], *z.off[1:]), (-z.flip[0], *z.flip[1:])) for p in other(sub).pieces for z in p.placed]
# Shared hardware, mm: one number is one shape everywhere. Screws: a head 1.5 thread wide and one thread high; a low head is 1.6 wide and 0.7 high. Others: (outer radius, bore radius, thickness).
WASHER = {6: (6, 3.2, 1.6), 8: (8, 4.2, 1.6), 10: (10, 5.2, 2), 12: (12, 6.2, 2.5), 16: (15, 8.3, 3), 20: (18.5, 10.3, 3), 24: (22, 12.3, 4), 36: (33, 18.1, 6)}
NUT = {6: (5.8, 3.1, 5), 8: (7.5, 4.1, 6.5), 10: (9.5, 5.1, 8), 12: (11, 6.1, 10), 16: (13.5, 8.3, 13), 20: (17, 10.3, 16), 24: (20.5, 12.2, 19), 36: (31, 18.1, 29)}
RING = {10: (8.5, 4.5, 1), 12: (9.5, 5.7, 1.3), 20: (13, 9.3, 1.4)}
HEX_LISTS = ("legs/foot-and-ankle/hardware.csv", "legs/leg-components-detailed.csv", "torso/hip-components.csv", "torso/core/core-components.csv"); _hexes = set()
def hexes():
    """The H- numbers the rest of the robot uses for its hex bolts, from its own lists. The chest's screws have a socket head: they may not take one of these."""
    if not _hexes:
        for f in HEX_LISTS:
            with open(os.path.join(HERE, "../../..", f), encoding="utf-8") as h: _hexes.update(re.findall(r"\bH-\d{5}\b", h.read()))
    return _hexes
def screwno(d, n):
    """The number of an M d × n screw with a socket head: H-, or C- where H- is a hex bolt elsewhere."""
    k = f"{d:02d}{n:03d}"; return ("C-" if f"H-{k}" in hexes() else "H-")+k
def standard(p):
    """What is wrong with a shared screw, washer, nut, pin or ring as drawn, or nothing."""
    m = re.fullmatch(r"(H|C|L|W|N|D|R)-(\d\d)(\d{3})?", short(p.pn))
    if p.name.startswith("Drift"): return ""                  # its cone nose is what the number stands for
    if not m or not all(hasattr(a, "rod") for a in p.add): return "is drawn as something else than rods" if m else ""
    d, n = int(m[2]), int(m[3] or 0); got = sorted((round(a.rod[3]*1000, 2), round(a.bore*1000, 2), round(a.rod[2]*1000, 2)) for a in p.add)
    t = {"W": WASHER, "N": NUT, "R": RING}.get(m[1]); want = {"H": [(d/2, 0, n), (.75*d, 0, d)], "C": [(d/2, 0, n), (.75*d, 0, d)], "L": [(d/2, 0, n), (.8*d, 0, .7*d)], "D": [(d/2, 0, n)]}.get(m[1]) or [t.get(d)]
    if want == [None]: return "" if len({z for z in got}) == 1 else "is no plain ring"
    return "" if len(got) == len(want) and all(abs(x-y) < .06 for a, b in zip(got, sorted(want)) for x, y in zip(a, b)) else f"is drawn {got}, the shared one is {sorted(want)} (radius, bore, length in mm)"
class Page:
    """control: what the player's hands do (bolts, press, screw in, slide, hang, crane, turn, snap, mallet, wind, plug ...). where: bench, socket stand, lift up, lift down, floor.
    waits: page ids that must be finished first (default: the page before). tell: the refusal that names this page. kind: build, test, carry, move. extra: seconds beyond handling the pieces.
    up: which way of the drawing points up from this page on; without it the work lies as it did. whole.py wants a machine named wherever more than 60 kg are turned."""
    def __init__(s, id, title, control, where, tell, see, waits=None, kind="build", extra=0, up=None): s.id, s.title, s.control, s.where, s.tell, s.see, s.waits, s.kind, s.extra, s.up = id, title, control, where, tell, see, waits, kind, extra, up
class Sub:
    """fits: pairs of part numbers meant to overlap, with why (a press fit, a squeezed seal) ; how deep, where that is more than 1.5 mm, is in squeezes.csv. fixed: neighbours as Shapes. mount: the way the finished thing goes in, checked against fixed.
    moves: (name, part numbers that move, function of 0..1 giving an offset) checked against everything else in the sub-assembly, unless its fourth item names part numbers to leave out.
    units: how many the chest has; only one is drawn. second: how the next one differs: "same", "turned" (the same thing turned round) or "mirror". Of a mirrored one shapes.py wants every piece to be its own mirror image, soft, `alike` or split with `hands`; `lefts` are the numbers only that one has."""
    def __init__(s, name, title, numbers, room, pages, pieces, fits=(), fixed=(), mount=(), moves=(), view=(35, 20), units=1, second=""):
        s.name, s.title, s.numbers, s.room, s.pages, s.fixed, s.mount, s.view, s.units, s.second = name, title, numbers, room, pages, fixed, mount, view, units, second
        s.pieces = [q for p in pieces for q in (_hands(p) if p.hands else [p])]; s.lefts = _lefts(s.pieces) if second == "mirror" else []; two = {}
        for q in s.pieces: two.setdefault(q.was, []).append(q.pn)
        s.fits = [(a, b, *f[2:]) for f in fits for a in two.get(f[0], [f[0]]) for b in two.get(f[1], [f[1]])]
        s.moves = [(m[0], {a for k in m[1] for a in two.get(k, [k])}, m[2], *({a for k in x for a in two.get(k, [k])} for x in m[3:])) for m in moves]
    def waits(s, i): p = s.pages[i]; return list(p.waits) if p.waits is not None else ([s.pages[i-1].id] if i else [])
    def on(s, page): return [p for p in s.pieces if p.page == page.id]

# --- checks --------------------------------------------------------------------------------------------------------
def meet(a, b, oa=(0, 0, 0), budget=700):
    """How far a (moved by oa) and b reach into each other at the first place found, in metres; 0 if none past TOL. Inside both, the two depths together are the thickness of the overlap: the smaller one alone is at most half of it. Best-first search, so real clashes show up quickly."""
    lo = [max(a.lo[i]+oa[i], b.lo[i]) for i in range(3)]; hi = [min(a.hi[i]+oa[i], b.hi[i]) for i in range(3)]
    if any(h-l <= TOL for l, h in zip(lo, hi)): return 0
    da, db = a.depth, b.depth; n = itertools.count(); heap = []
    def push(l, h):
        c = [(p+q)/2 for p, q in zip(l, h)]; u, w = da(c, oa), db(c); v = min(u, w); r = math.dist(l, h)/2
        if v > 1e-4 and u+w > TOL: return u+w
        if v+r > 1e-4 and u+w+2*r > TOL: heapq.heappush(heap, (-(min(v, (u+w)/2)+r*.5), next(n), l, h))
        return 0
    v = push(lo, hi)
    while heap and not v and budget:
        _, _, l, h = heapq.heappop(heap); budget -= 1; i = max(range(3), key=lambda k: h[k]-l[k]); m = (l[i]+h[i])/2
        h2, l2 = list(h), list(l); h2[i] = l2[i] = m; v = push(l, h2) or push(l2, h)
    return v
def deepest(a, b, oa=(0, 0, 0), budget=1500):
    """How far a (moved by oa) and b reach into each other at the deepest place, to 0.2 mm."""
    lo = [max(a.lo[i]+oa[i], b.lo[i]) for i in range(3)]; hi = [min(a.hi[i]+oa[i], b.hi[i]) for i in range(3)]; best = 0; n = itertools.count(); heap = []
    if any(h <= l for l, h in zip(lo, hi)): return 0
    def push(l, h):
        nonlocal best
        c = [(p+q)/2 for p, q in zip(l, h)]; u, w = a.depth(c, oa), b.depth(c); r = math.dist(l, h)/2
        if min(u, w) > 0: best = max(best, u+w)
        if min(u, w)+r > 0 and u+w+2*r > best+.0002: heapq.heappush(heap, (-(u+w+2*r), next(n), l, h))
    push(lo, hi)
    while heap and budget:
        k, _, l, h = heapq.heappop(heap); budget -= 1
        if -k <= best+.0002: break
        i = max(range(3), key=lambda k: h[k]-l[k]); m = (l[i]+h[i])/2; h2, l2 = list(h), list(l); h2[i] = l2[i] = m; push(l, h2); push(l2, h)
    return best
class _Wall(Placed):
    def __init__(s, shape, name): s.shape, s.key, s.lo, s.hi = shape, name, shape.lo, shape.hi
    def depth(s, p, o=(0, 0, 0)): return s.shape.depth([p[i]-o[i] for i in range(3)])
def _steps(way):
    for a, b in zip(way, way[1:]):
        n = max(1, min(30, math.ceil(math.dist(a, b)/.012)))
        for i in range(n): yield [p+(q-p)*i/n for p, q in zip(a, b)]
        if b is way[-1]:                                       # the last 12 mm in 3 mm steps: small clips and lips are met just before home
            m = math.dist(a, b)
            for d in (.009, .006, .003):
                if d < m/n: yield [q+(p-q)*d/m for p, q in zip(a, b)]
def ways(pieces, table):
    """Give pieces their way in by part number: offsets as in Piece, or in words why a straight one can't show it (a part that goes in turned)."""
    for p in pieces:
        w = table.get(p.pn)
        if isinstance(w, str): p.turned = w
        elif w: p.way = [tuple(o) for o in w]+[(0, 0, 0)]
def laid(piece): return bool(getattr(piece, "turned", "")) or piece.ready.startswith("Lead") or piece.name.endswith(" length") or short(piece.pn).startswith("CH-199-")      # soft cables and their ends, made up in the hand: checked at rest only
def seconds(piece): return {"pocket": 5, "hand": 9, "two-hand": 16, "trolley": 22, "hoist": 40, "crane": 55}[piece.carry]*len(piece.placed)
# --- weight: over 25 kg takes both hands, over 60 kg nobody lifts it. Trolley: it lies at the height of the work and is slid or tipped across. Hoist: the wheeled floor hoist, pumped by hand. Crane: from above, with the pendant. ---
ONE_HAND, BY_HAND, ON_TROLLEY, ON_HOIST = 25, 60, 125, 350
HEAVY = {f"CH-{n}": way for way, ns in {
    "two-hand": "129 133 134 136 137 171 207 226 235 242 252 273 821 842 902-A 907 919-H 923 924 927 993 994",
    "trolley": "104 105 106 138 153 203 212 233 272 281 282 361 364 365 803 919-A 922 932-B 938 992",
    "hoist": "802 812 813 816 107 120 111 201 204 214 222 224 227 231 236 243 251 351 352 353 363 367 901 902-C 903 905 908 917 919-B 919-C 919-E 929 930 931 933-D",
    "crane": "202 206 211 244 261 354 355 932-A"}.items() for n in ns.split()}
# --- lifting eyes: one table for floor hoist and crane, first stage (base, skeleton, neck). `whole.py eyes` checks it and writes eyes.csv; chest_machines.py hangs the hoist's loads by it. ---
# The crane lifts with magnets, MAGNETS below: no eye, no thread. The player screws eyes in and out by hand once, on the first CH-107 (BY_HAND_ONCE). From then on they come fitted, with the part off its shelf, and leave with the hook in one action; UNITS names the finished units and what carries them. Places are in the robot, on the piece as drawn; without a height: its highest face.
# Two eyes hang on a two-legged chain, the hoist's own (legs 0.34) or the crane's (legs 1.0, one of them shortened for 205). One eye hangs straight.
EYE = {12: ("E-12020", .020, 340, 240), 16: ("E-16027", .027, 700, 500), 24: ("E-24036", .036, 1800, 1270)}      # M: number, thread's length, kg straight, kg an eye on a chain up to 45 degrees (DIN 580)
UP_, BACK_, DOWN_ = (0, 0, 1), (0, -1, 0), (0, 0, -1)                    # the way an eye looks
EYES = {pn: (by, d, look, pts) for by, d, look, rows in (
    ("hoist", 12, UP_, {"CH-107": [(1.056, -.763), (1.056, -.603)], "CH-120": [(.635, -.054)], "CH-201": [(1.300, 1.000)], "CH-204": [(1.517, 1.000)], "CH-214": [(-.150, -.940), (.150, -.940)], "CH-227": [(.653, -1.080), (1.037, -1.080)], "CH-231": [(.7725, -1.183), (.9875, -1.183)], "CH-236": [(.880, -1.440)],
        "CH-351": [(.250, -.427), (.250, -.043)], "CH-352": [(0, .230)], "CH-353": [(-.192, 0), (.192, 0)], "CH-363": [(-.192, -.110), (.192, -.110)], "CH-367": [(.468, -.459), (.468, -.075)]}),
    ("hoist", 12, BACK_, {"CH-222": [(1.545, -1.06, 14.23), (1.545, -1.06, 14.57)], "CH-224": [(-.160, -1.02, 14.55), (.160, -1.02, 14.55)]}),      # the beam lies with its open back up
    ("crane", 16, UP_, {"CH-356": [(-.110, 0), (.110, 0)]})) for pn, pts in rows.items()}
# The crane's magnets: the middle of each one's face on the piece as drawn, in the robot. The face lies on one plane, at least 75 % of it on steel on the finished model (`eyes_on_models.py`); it may bridge a bolt hole, not a recess under its middle. The load's middle lies between two, or under one, at most 20 mm off.
MAGNET = (.12, .09, .75, .020)                               # its square face, its height, the least share on steel, how far off the load's middle may lie
MAGNETS = {pn: (look, pts) for look, rows in (
    (UP_, {"CH-101": [(.830, -.680, 11.40), (.830, .680, 11.40)], "CH-102": [(-.400, .570, 11.40), (.400, .570, 11.40)], "CH-127": [(0, .770, 12.40), (0, 1.200, 12.40)], "CH-131": [(1.200, -1.040, 11.74), (1.200, -.880, 11.74)], "CH-132": [(1.200, -.960, 12.70)],
        "CH-202": [(.400, -.960, 12.722), (1.000, -.960, 12.722)], "CH-205": [(1.470, -.710, 14.18), (1.600, -.710, 14.10)], "CH-206": [(1.540, 1.000, 14.585)], "CH-211": [(-.145, -.960, 13.09), (.145, -.960, 13.09)],
        "CH-241-R": [(1.540, -.160, 14.842), (1.540, .480, 14.842)], "CH-241-L": [(-1.540, -.160, 14.842), (-1.540, .480, 14.842)], "CH-244": [(1.540, -.140, 14.757), (1.540, .460, 14.757)], "CH-261": [(1.150, .650, 15.43)],
        "CH-354": [(0, -.740, 15.333), (0, .350, 15.340)], "CH-355": [(0, -.330, 15.384), (0, .330, 15.384)]}),
    (BACK_, {"CH-221": [(-.500, -.673, 14.40), (.500, -.673, 14.40)]}),      # inside, on its front wall: it lies with its open back up
    ) for pn, pts in rows.items()}
def magnets_of(pn): return MAGNETS.get(short(pn)) or MAGNETS.get(re.sub(r"-[RL]$", "", short(pn)))
def gear(at, look, apart=.75):                               # 0.75: over the leg heads beside the first spine block
    """What the crane has over a load on magnets at these places: magnet, its holder, the rod up, and the beam over them all."""
    out = []; k = max(range(3), key=lambda i: abs(look[i]))
    def block(p, half, a, b): lo, hi = [v-half for v in p], [v+half for v in p]; lo[k], hi[k] = sorted((p[k]+a*look[k], p[k]+b*look[k])); return _Wall(box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), "magnet")
    for p in at: out += [block(p, MAGNET[0]/2, .001, MAGNET[1]), block(p, .05, MAGNET[1], .19), block(p, .02, .19, apart)]
    lo, hi = [min(p[i] for p in at)-.10 for i in range(3)], [max(p[i] for p in at)+.10 for i in range(3)]; top = max(p[k]*look[k] for p in at); lo[k], hi[k] = sorted((look[k]*(top+apart), look[k]*(top+apart+.20)))
    return out+[_Wall(box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), "crane's beam")]
MIDDLE = {"CH-354": (0, -.190)}                             # the middle of the finished model's weight, X Y, where a recess moves it more than 10 mm from this shape's
SLACK = .015                                                # how much fuller than the finished model a shape here may be under a magnet
TURNED = {"CH-107": (11.30, DOWN_), "CH-227": (14.18, DOWN_)}                         # one of the two lies the other way up, so the underside has the same threads: both sets on both pieces, __001 hangs by the upper one, __002 by this
NO_EYE = {"CH-111": "the hoist's lift pin, through its own cross hole", "CH-251": "two 50 mm straps round it, 0.195 either side of its middle, on the hoist's chain", "CH-243": "one 50 mm strap round its thick end, at |X| 1.257, its loop 0.12 over the bracket, on the hoist's hook; the hoist stands in front of the chest for the front pair, behind it for the rear pair"}
# The finished units: list, page they fly on, name, how many, machine, gear, the pages they are made on, the part under the magnets, its places on the robot (look up; the last copies stand mirrored), and in words. BAR: the lifting bar, two chains 1.0 long at 0.50 either side of its middle; fetched and put back on each of its pages.
BAR, BAR_PAGES = (.50, 1.0), {("neck", "spoke"), ("neck", "carry"), ("skeleton", "land")}
UNITS = [("skeleton", "land", "Shoulder beam", 1, "crane", "bar", ("beam",), None, (), "two 50 mm straps round it at 0.50 either side of its middle, on the lifting bar; they turn it upright too"),
         ("skeleton", "bandpins", "Top band with its lugs", 2, "crane", "magnet", ("bands",), ("CH-241-R",), ((1.520, -.270, 14.842), (1.520, .480, 14.842)), "one at a time; the lugs move the middle, so not the band's own two places; the left band mirrored"),
         ("skeleton", "railland", "Front rail", 1, "crane", "magnet", ("railbuild",), ("CH-251",), ((-1.340, 1.040, 15.12), (1.340, 1.040, 15.12)), "one magnet near each end, beside the riser"),
         ("skeleton", "ties", "Front tie", 2, "hoist", "strap", ("tiebuild",), None, (), "one 50 mm strap round its turnbuckle, on the hoist's hook"),
         ("neck", "plates", "Nest of webs", 1, "crane", "magnet", ("nest", "flange", "flangebolts", "spoke", "ring"), ("CH-354",), ((.355, .395, 15.340), (-.335, -.530, 15.333)), "on the top plate, one in its front right corner, one behind on the left, past the flange"),
         ("neck", "carry", "Foot", 1, "crane", "bar", ("foot",), None, (), "two 30 mm straps, one a side through both pin holes of its lugs, on the lifting bar; they turn it over in the air"),
         ("neck", "footup", "Neck", 1, "crane", "magnet", ("nest", "flange", "flangebolts", "spoke", "ring", "plates", "tray", "sides", "cover", "frontkey", "window"), ("CH-354", "CH-355"), ((0, -.555, 15.333), (0, .330, 15.384)), "one on the top plate behind, one in the flange's groove in front; off when all four pins are in")]
BY_HAND_ONCE = "CH-107"                                     # on the first of the two the player screws both eyes in and out; every other eye comes fitted
PLUGGED = {"CH-367": [UP_]}                # which threads get a plug, by hand: those that still look at open air in the finished chest. The rest lie under a later part within a metre
BARE = {"CH-356": "under the head", "CH-236": "on the lip's top, under the backpack", "CH-107": "underside, towards the lift", "CH-227": "underside of the beam, in front of the rail"}      # threads that stay open without a plug, and why
def eyed(pn): pn = short(pn); return pn if pn in EYES else re.sub(r"-[RL]$", "", pn)      # CH-908 stands for CH-908-R and CH-908-L too
def threads(pn):
    """(place on the face, the way the eye looks, M) of each thread cut for a lifting eye; no height: None."""
    if pn not in EYES: return []
    _, d, look, pts = EYES[pn]; t = [((*p, None)[:3], look, d) for p in pts]; return t+[((*p[:2], TURNED[pn][0]), TURNED[pn][1], d) for p in pts if pn in TURNED]
def eyes_of(pn):
    """An eye's number, name, how many at a time, size and machine, or None."""
    e = EYES.get(eyed(pn))
    if e: d = e[1]; return EYE[d][0], f"M{d} lifting eye", len(e[3]), {12: "73x54x30", 16: "90x63x35", 24: "126x90x50"}[d], e[0]
def eyecuts(pn, add):
    out = [rod(tuple((max(a.hi[2] for a in add) if c is None else c)+.001*v for c, v in zip(p, look)), tuple(-v for v in look), EYE[d][1]+.004, d/2000) for p, look, d in threads(pn)]
    for c in out: c.eye = True                               # joints.py asks nothing of it
    return out
def plugs(pieces):
    """A low screw for each thread that stays open to view, turned in when the eye comes out."""
    out = []
    for p in pieces:
        pn = short(p.pn)
        for look in PLUGGED.get(eyed(pn), ()):
            at = sorted({tuple(round((max(a.hi[2] for a in p.add) if c is None else c)*f+o, 6) for c, f, o in zip(t, q.flip, q.off)) for t, l, _ in threads(eyed(pn)) if l == look for q in p.placed}); a = at[0]; n = tuple(-v for v in look)
            out.append(Piece(f"L-12016@{pn[3:]}{'u' if look == DOWN_ else ''}", "", p.page, [rod(a, n, .016, .006), rod(a, look, .0084, .0096)], "closes the thread the lifting eye came out of", "M12 thread", "its thread, turned in by hand", way=[tuple(.036*v for v in look)], at=[tuple(x-y for x, y in zip(b, a)) for b in at], tool="hex key", mat="dark", carry="pocket", label=False))
    return out
def heavy(pn): return HEAVY.get(short(pn)) or HEAVY.get(re.sub(r"-[RL]$", "", short(pn)))      # CH-908 stands for CH-908-R and CH-908-L too
DENSITY = (("foam core", 500), ("foam", 300), ("leather", 300), ("aluminium section", 1100), ("aluminium", 2700), ("sandwich", 1500), ("circuit", 2000), ("rubber", 1200), ("bronze", 8800), ("paper", 150), ("copper in a plastic", 4000), ("copper", 8900), ("glass", 2500), ("plastic", 1200), ("nylon", 1150), ("woven wire", 4000))      # the first that fits: a panel of two 1.5 mm skins on foam, a pad of foam in leather, a hollow section drawn solid, all rounded up
def kg(p, cells=90000):
    """A piece's weight from its volume, on a grid of at most 90000 points, or 400000 where that says 50 to 70 kg, near the 60 a person may lift; what isn't in DENSITY counts as steel, and what is hollow but drawn solid as solid."""
    q = p.placed[0]; n = [max(4, min(160 if cells == 90000 else 600, math.ceil((h-l)/.0025))) for l, h in zip(q.lo, q.hi)]; d = [(h-l)/k for l, h, k in zip(q.lo, q.hi, n)]
    while n[0]*n[1]*n[2] > cells: i = max(range(3), key=lambda k: n[k]); n[i] = max(4, n[i]//2 if cells == 90000 else n[i]*9//10); d[i] = (q.hi[i]-q.lo[i])/n[i]
    c = sum(q.depth((q.lo[0]+(i+.5)*d[0], q.lo[1]+(j+.5)*d[1], q.lo[2]+(k+.5)*d[2])) > 0 for i in range(n[0]) for j in range(n[1]) for k in range(n[2])); m = c*d[0]*d[1]*d[2]*density(p); return kg(p, 400000) if cells == 90000 and BY_HAND-10 < m < BY_HAND+10 else m
_STOCK = {}
def stock_kg(p):
    """The finished model's weight, as the game's stock has it: the one weight of a part. Before there is a model, the drawing's."""
    if not _STOCK:
        import json
        with open(os.path.join(HERE, "../../../../game/workshop/assets/chest/chest-parts.json"), encoding="utf-8") as f: _STOCK.update({k: v["kg"] for k, v in json.load(f)["parts"].items() if "kg" in v and v["family"].startswith("CH-")})
    return _STOCK.get(short(p.pn).lower()) or kg(p)
def density(p): return next((d for w, d in DENSITY if w in p.made), 7850)
def on_trolley(size):
    """Fits the parts trolley (parts_trolley.gd): a deck 1.20 × 0.60 with 0.95 above it, flat or on edge, or the side rack, 3.0 long, 1.0 high, 0.45 deep."""
    a, b, c = sorted(size, reverse=True); return a <= 1.205 and (b <= .605 or b <= .955 and c <= .605) or 1.205 < a <= 3.0 and b <= 1.0 and c <= .45
def minutes(sub): return (sum(map(seconds, sub.pieces))+sum(6+p.extra for p in sub.pages))/60
def check(sub, quiet=False, pick=()):
    """pick: part numbers; then only what touches one of them is tried, which is quick."""
    chosen = lambda *k: not pick or any(p in (x, short(x)) for x in k for p in pick)
    bad, say = [], (lambda *a, **k: None) if quiet else print; ids = [p.id for p in sub.pages]; fits = {frozenset(f[:2]): squeezes().get((sub.name, frozenset(f[:2])), (TOL, TOL)) for f in sub.fits}; pressed = {}
    def planned(q, b, o=(0, 0, 0), moving=False):
        """A pair meant to overlap: note how deep it goes, on the way in too."""
        k = frozenset((q.key, b.key))
        if k not in fits: return False
        if chosen(q.key, b.key) and meet(q, b, o, 120): w = any(o) and not moving; pressed[k, w] = max(pressed.get((k, w), (0,)), (deepest(q, b, o, 200 if w else 1500), q.key, b.key, o), key=lambda t: t[0])
        return True
    seen = {}
    if sub.units > 1 and not sub.second: bad.append("says nothing of how its next unit differs: second=\"same\", \"turned\" or \"mirror\"")
    for p in sub.pieces+sub.lefts:
        if p.pn in seen: bad.append(f"{p.pn} is listed twice; use `at` for more of the same, or another number")
        seen[p.pn] = p; m = re.fullmatch(r"CH-(\d{3})(-[A-Z])?(@.+)?", p.pn)
        if m and not m[3] and not within(sub.numbers, m[1]): bad.append(f"{p.pn} is outside its numbers {sub.numbers}")
        if not m and not re.fullmatch(r"(H|C|L|W|N|D|R|OR|P|G)-\d+(@.+)?", p.pn) or not GAME.search(short(p.pn)): bad.append(f"{p.pn} isn't a part number the game accepts: letters, three digits, at most one letter behind them")
        if standard(p): bad.append(f"{p.pn} {p.name} {standard(p)}")
        if short(p.pn) in hexes(): bad.append(f"{p.pn} is a hex bolt in the foot, legs, hip or core, and a hexagon won't go into this socket screw's round pocket: call it {short(p.pn).replace('H-', 'C-')}")
        if p.tool in ("trolley", "hoist", "crane") and p.tool != p.carry: bad.append(f"{p.pn} {p.name} is set by {p.tool} but comes by {p.carry}")
        if p.page not in ids: bad.append(f"{p.pn} is on no page")
        if p.ready and p.size[0] > FIST and not p.ready.startswith("Lead"): bad.append(f"{p.pn} {p.name} is ready-made but {p.size[0]:.2f} m long")
        if p.carry not in ("pocket", "hand") and p.size[0] > .3 and re.search(r"\b(hands?|hold)\b", p.holds) and "thread" not in p.holds: bad.append(f"{p.pn} {p.name} is held by hand while it is fixed, {p.size[0]:.2f} m long")
        if not (p.joint and p.holds and p.job): bad.append(f"{p.pn} has no joint, holder or job")
    for i, p in enumerate(sub.pages):
        if p.kind == "build" and not sub.on(p): bad.append(f"page {p.id} fits nothing")
        if i and p.control == sub.pages[i-1].control: bad.append(f"pages {sub.pages[i-1].id} and {p.id} use the same control: {p.control}")
        bad += [f"page {p.id} waits for {w}, which isn't before it" for w in sub.waits(i) if w not in ids[:i]]
        if len([q for x in sub.on(p) for q in x.placed]) > 24: bad.append(f"page {p.id} has more than 24 pieces")
    every = [q for p in sub.pieces for q in p.placed]
    for q in every:
        if any(q.lo[i] < sub.room[2*i]-TOL or q.hi[i] > sub.room[2*i+1]+TOL for i in range(3)): bad.append(f"{q.key} {q.piece.name} leaves its room: {[round(v, 3) for v in q.lo+q.hi]}")
    by = {p.id: p for p in sub.pages}; down, walls = [], [_Wall(w, f"neighbour {i+1}") for i, w in enumerate(sub.fixed)]; clash = set()
    need = {}
    for k, g in enumerate(sub.pages): need[g.id] = {g.id}.union(*[need.get(w, set()) for w in sub.waits(k)])
    gone = lambda old, new: any(old in need[g.id] and g.id in need[new] and g.where.startswith("lift") for g in sub.pages)      # built at the same place, but on the lift by now
    for page in sub.pages:                                       # build it in order: each piece along its way in, then at rest
        for q in [q for p in sub.on(page) for q in p.placed]:
            way = [tuple(o[i]*q.flip[i] for i in range(3)) for o in q.piece.way]
            off = not page.where.startswith("lift"); there = [b for b in down if not (off and (by[b.piece.page].where != page.where or gone(b.piece.page, page.id)))]      # what is built off the lift goes together clear of what already stands elsewhere; at rest it is checked against that too
            near = [b for b in there if all(q.lo[i]-.001 < b.hi[i] and b.lo[i]-.001 < q.hi[i] for i in range(3))]
            if len(way) == 1 and near and not laid(q.piece): bad.append(f"{q.key} {q.piece.name} has no way in, but goes against {near[0].key}")
            for o in [*_steps(way), (0, 0, 0)]:
                for b in (there if any(o) else down)+(walls if page.where not in ("bench", "socket stand") else []):
                    if (q.key, b.key) in clash or planned(q, b, o) or not chosen(q.key, b.key): continue
                    v = meet(q, b, o, 250 if any(o) else 700)
                    if v: clash.add((q.key, b.key)); bad.append(f"{q.key} {q.piece.name} {'on its way in' if any(o) else 'in place'} cuts {v*1000:.0f} mm or more into {b.key}{' '+b.piece.name if hasattr(b, 'piece') else ''} at {[round(x, 3) for x in o]}")
            down.append(q)
    if walls:
        for o in [*_steps([*map(tuple, sub.mount), (0, 0, 0)]), (0, 0, 0)]:
            for q in every:
                for b in walls:
                    if (q.key, b.key) in clash or planned(q, b, o) or not chosen(q.key): continue
                    v = meet(q, b, o, 250)
                    if v: clash.add((q.key, b.key)); bad.append(f"{q.key} {q.piece.name} meets {b.key} by {v*1000:.0f} mm or more, {[round(x, 3) for x in o]} from its place")
    for mv in sub.moves:
        name, pns, f, skip = *mv[:3], set(mv[3]) if len(mv) > 3 else set(); mine = [q for q in every if q.key in pns]; rest = [q for q in every if q.key not in pns and q.key not in skip]+walls; hit = set()
        for i in range(21):
            for q in mine:
                for b in rest:
                    o = tuple(v*k for v, k in zip(f(i/20), q.flip))
                    if (q.key, b.key) in hit or planned(q, b, o, True) or not chosen(q.key, b.key): continue
                    if meet(q, b, o, 300): hit.add((q.key, b.key)); bad.append(f"{name}: {q.key} runs into {b.key} at {i*5}%")
    bad += [f"{a} and {b} are planned to overlap by up to {fits[k][w]*1000:g} mm{' on the way in' if w else ''}, but go {v*1000:.1f} mm into each other at {[round(x, 3) for x in o]}" for (k, w), (v, a, b, o) in pressed.items() if v > fits[k][w]+.0003]; sub.pressed = pressed
    if sub.second == "mirror":                                   # the second unit differs from a mirror image only in its `alike` pieces: try those where they lie there
        those = [p.pn for p in sub.pieces if p.alike is not None and chosen(p.pn)]; bad += [f"in the second unit, seen in a mirror: {b}" for b in (check(other(sub), True, those) if those else []) if b not in bad]
    c = counts(sub); say(f"{sub.title}: {c['pieces']} pieces, {c['numbers']} part numbers, {c['pages']} pages, {c['minutes']:.0f} minutes; ready-made: "+(", ".join(p.name for p in sub.pieces if p.ready) or "nothing"))
    say(*(f"  FAIL {b}" for b in bad), sep="\n") if bad else say("  All checks pass."); return bad
def squeezes(table={}):
    """squeezes.csv: how deep each planned pair may go into each other, in place and on the way in, where that is more than 1.5 mm. On the way in something soft may bend, still hang loose or be turned aside."""
    if not table:
        with open(os.path.join(HERE, "squeezes.csv"), encoding="utf-8") as f: table.update({(r["sub_assembly"], frozenset((r["a"], r["b"]))): (float(r["in_place_mm"])/1000, float(r["way_in_mm"])/1000) for r in csv.DictReader(f)})
    return table
GAME = re.compile(r"^[A-Z]+(-[A-Z])?-[A-Z]?[0-9]+(-[A-Z])?$")      # game/workshop/tests/robot_content_test.gd refuses anything else
def within(numbers, n): return any(a <= int(n) <= b for a, b in (numbers if isinstance(numbers[0], tuple) else (numbers,)))      # numbers: (first, last), or several such pairs
def short(pn): return pn.split("@")[0]        # H-10025@door is the same screw as H-10025, used in a second place
def counts(sub): return {"pieces": sum(len(p.placed) for p in sub.pieces), "numbers": len({short(p.pn) for p in sub.pieces+sub.lefts}), "pages": len(sub.pages), "minutes": minutes(sub)}
def needed(sub, often):
    """How many of each piece the chest takes, where often(page id) is how often that page is done. Of a mirrored pair half are right and half are left."""
    twin = {q.twin: q for q in sub.lefts}; out = []
    for p in sub.pieces: n = round(len(p.placed)*often(p.page)*p.share); out += [(p, n//2), (twin[p.pn], n//2)] if p.pn in twin else [(p, n)]
    return out
def table(sub, path=None):
    """One unit's pieces. Where the second unit is a mirror image, a last column says which pieces only the right or the left one has."""
    pair = sub.second == "mirror"; twin = {q.twin: q for q in sub.lefts}
    with open(path or os.path.join(HERE, sub.name+".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("page,title,control,where,part_no,name,count,size_mm,material,job,joint,held_until_then_by,tool,carry,ready_made_because".split(",")+["only_in"]*pair)
        for g in sub.pages:
            for p in [q for p in sub.on(g) for q in ([p, twin[p.pn]] if p.pn in twin else [p])] or [None]:
                w.writerow([g.id, g.title, g.control, g.where]+([short(p.pn), p.name, len(p.placed), "x".join(f"{v*1000:.0f}" for v in p.size), p.made, p.job, p.joint, p.holds, p.tool, p.carry, p.ready] if p else [""]*11)+([{"R": "right", "L": "left"}[short(p.pn)[-1]] if p and p.hands else ""] if pair else []))
                if p and (e := eyes_of(p.pn)): w.writerow([g.id, g.title, g.control, g.where, e[0], e[1], e[2], e[3], "forged steel", f"workshop gear: the {'floor hoist' if e[4] == 'hoist' else 'crane'} takes {short(p.pn)} by it", e[1].split()[0]+" thread", "on the first foot in and out by hand; on the second it comes fitted and leaves with the hook" if short(p.pn) == BY_HAND_ONCE else "comes fitted, all four" if short(p.pn) == "CH-355" else "comes fitted, stays in when the hook goes" if eyed(p.pn).startswith("CH-241") else "comes fitted, leaves with the hook", "hand", "pocket", "used again and again"]+[""]*pair)

# --- drawings ------------------------------------------------------------------------------------------------------
def draw(sub, path, apart=1.0, only=None, view=None, size=(1536, 1150), title=None, names=True, extra=(), fit=.62):
    """One picture. apart: 0 together, 1 each piece at its `apart` offset. only: part numbers to show. names: True for all, or a set of part numbers."""
    sys.path[:0] = [os.path.join(HERE, "..", "..", "images"), os.path.join(HERE, "..")]
    import ch01_guides as G, chest_pictures as C
    from PIL import Image
    ps = [p for p in sub.pieces if only is None or p.pn in only or p.was in only]; put = [(q, tuple(p.apart[i]*q.flip[i]*apart for i in range(3))) for p in ps for q in p.placed]
    lo = [min(q.lo[i]+o[i] for q, o in put) for i in range(3)]; hi = [max(q.hi[i]+o[i] for q, o in put) for i in range(3)]; mid = [(a+b)/2 for a, b in zip(lo, hi)]; k = 5/max(h-l for l, h in zip(lo, hi))
    w, h = size; az, el = view or sub.view; probe = G.View(az, el, 1, (0, 0), (0, 0, 0)); fs = [f for q, o in put for f in q.faces(o, k, mid)]+[([tuple((v[i]-mid[i])*k for i in range(3)) for v in f[0]], *f[1:]) for f in extra]
    P = [probe(v) for f in fs for v in f[0]]; xs, ys = [p[0]/G.SS for p in P], [p[1]/G.SS for p in P]; s = min(w*fit/(max(xs)-min(xs)), (h-110)*.94/(max(ys)-min(ys)))
    v = G.View(az, el, s, (w/2-s*(max(xs)+min(xs))/2, h/2+28-s*(max(ys)+min(ys))/2), (0, 0, 0)); g = C.Panel(w, h, C.BG); g.draw(fs, v); g.say(24, 18, title or sub.title, 24, bold=True)
    if names:
        spots, done = [], set()
        for p in ps:
            if short(p.pn) in done or not p.label or (names is not True and p.pn not in names and p.was not in names): continue
            done.add(short(p.pn)); q, o = min(((q, o) for q, o in put if q.piece is p), key=lambda t: -v([(a+b)/2*1-m for a, b, m in zip(t[0].lo, t[0].hi, mid)])[2])
            n = sum(len(z.placed) for z in ps if short(z.was) == short(p.was)); at = v([((a+b)/2+d-m)*k for a, b, d, m in zip(q.lo, q.hi, o, mid)]); spots.append((at, p.name+(f" ×{n}" if n > 1 else "")))
        spots.sort(key=lambda t: t[0][0]); half = len(spots)//2
        for side, col in ((0, spots[:half]), (1, spots[half:])):
            col.sort(key=lambda t: t[0][1]); step = min(46, (h-90)/max(1, len(col))); y = 64
            ideal = [t[0][1]/G.SS-10 for t in col]; ys = []
            for i, t in enumerate(ideal): ys.append(max(t, ys[-1]+step if ys else y))
            if ys: ys[-1] = min(ys[-1], h-34)
            for i in range(len(ys)-2, -1, -1): ys[i] = min(ys[i], ys[i+1]-step)
            for (at, t), yy in zip(col, ys): g.name(at, 236 if side == 0 else w-236, yy, t, anchor="ra" if side == 0 else "la")
    g.im.resize((w, h), Image.LANCZOS).save(path, quality=88)
def _turn():
    """At most two chest checks run at once on one machine; the rest wait."""
    import fcntl, tempfile, time
    while True:
        for i in (1, 0):
            f = open(os.path.join(tempfile.gettempdir(), f"chest-kit-{i}.lock"), "w")
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return f
            except OSError: f.close()
        time.sleep(.5)
if os.path.dirname(os.path.abspath(sys.argv[0])) == HERE and __import__("multiprocessing").parent_process() is None: TURN = _turn()      # taken before the file's own checks begin
def page_says(sub):
    """The page's own count and its controls against the data."""
    f = os.path.join(HERE, sub.name+".md")
    if sub.name not in ("skeleton", "neck") or not os.path.exists(f): return []
    t = open(f, encoding="utf-8").read(); c = counts(sub); m = re.search(r"(\d+) pieces, (\d+) part numbers.*?(\d+) pages, about (\d+) minutes", t); want = (c["pieces"], c["numbers"], c["pages"], round(c["minutes"])); bad = [] if m and tuple(map(int, m.groups())) == want else [f"{sub.name}.md's first line should say {want}"]
    rows = {int(r[0]): r[1].strip().lower() for r in re.findall(r"^\| (\d+) \| [^|]+ \| ([^|]+) \|", t, re.M)}
    return bad+[f"{sub.name}.md page {i+1}: control is {rows.get(i+1)}, the data says {p.control}" for i, p in enumerate(sub.pages) if rows.get(i+1) != p.control.lower()]
def main(sub, more=()):
    """more: what else the sub-assembly's own file found wrong."""
    if "pick" in sys.argv: sys.exit(bool(check(sub, pick=sys.argv[sys.argv.index("pick")+1:])))
    bad = [*check(sub), *more, *(said := page_says(sub))]; table(sub); print(*("  "+b for b in said), sep="\n")
    if "draw" in sys.argv: draw(sub, os.path.join(HERE, sub.name+"-apart.jpg")); draw(sub, os.path.join(HERE, sub.name+"-together.jpg"), 0, names=False, size=(1100, 900))
    sys.exit(bool(bad))
