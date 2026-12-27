"""Shared by every booster sub-assembly: solids with holes, the fit and way-in checks, the parts list, the minutes, the weight and the drawings.

A sub-assembly is one file beside this one that makes a `SUB = kit.Sub(...)` and ends with `kit.main(SUB)`:
    python3 design/torso/backpack/parts/NAME.py           checks it and writes NAME.csv
    python3 design/torso/backpack/parts/NAME.py draw      also draws NAME-apart.jpg and NAME-together.jpg
    python3 design/torso/backpack/parts/NAME.py only BP-634 BP-638      quick, while you work: only these part numbers against everything
The chest's kit (design/torso/chest/parts/kit.py) with four things added: pieces set round an axis (`around`), moves that turn (`turned`), shapes given in
booster axes but drawn in robot axes (`on_booster`), and weights. Metres. Pure Python; Pillow only for drawings.
"""
import csv, heapq, itertools, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TOL = .0015                                   # overlap up to this counts as touching
ONLY = {a for a in sys.argv[sys.argv.index("only")+1:]} if "only" in sys.argv else set()
if ONLY: import atexit; atexit.register(print, "QUICK LOOK at a few part numbers: whatever it says above, this is no pass (own checks that want two other pieces to touch fail here).")
# `NAME.py only BP-634 BP-638`: a quick look at these part numbers against everything, while you work; never a pass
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
    return _hull(a+b, depth, fs)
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
    """Plate with a convex outline. pts are (y,z) for axis 'x', (x,z) for 'y', (x,y) for 'z'. Use several for an outline that isn't convex: the checks wouldn't see it, so it is refused."""
    k = "xyz".index(axis); at = lambda q, t: tuple([*q[:k], t, *q[k:]]); area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1]))
    for a, b in zip(pts, pts[1:]+pts[:1]):
        if min(((b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0]))*(1 if area > 0 else -1) for q in pts) < -3e-4*math.dist(a, b): raise ValueError(f"prism outline isn't convex at {a} to {b}")
    E = []
    for a, b in zip(pts, pts[1:]+pts[:1]):
        m = math.dist(a, b); s = 1 if area > 0 else -1; E.append((-(b[1]-a[1])/m*s, (b[0]-a[0])/m*s, a))
    i, j = [n for n in range(3) if n != k]
    def depth(p): return min(p[k]-lo, hi-p[k], min(u*(p[i]-a[0])+v*(p[j]-a[1]) for u, v, a in E))
    r = [[at(q, t) for q in pts] for t in (lo, hi)]; n = len(pts)
    return _hull(r[0]+r[1], depth, r+[[r[0][m], r[0][(m+1) % n], r[1][(m+1) % n], r[1][m]] for m in range(n)])
def loft(*rings):
    """A convex solid through rings of equally many points: what is forged with draft. Each side has to be flat."""
    n = len(rings[0]); fs = [list(rings[0]), list(rings[-1])]+[[a[i], a[(i+1) % n], b[(i+1) % n], b[i]] for a, b in zip(rings, rings[1:]) for i in range(n)]; pts = [p for r in rings for p in r]; c = [sum(p[i] for p in pts)/len(pts) for i in range(3)]; H = []
    for f in fs:
        m = _unit(_cross([q-p for p, q in zip(f[0], f[1])], [q-p for p, q in zip(f[0], f[2])])); d = _dot(m, f[0]); H.append((m, d) if _dot(m, c) > d else (tuple(-v for v in m), -d))
    def depth(p): return min(_dot(m, p)-d for m, d in H)
    return _hull(pts, depth, fs)
# Forged relief on a flat face (build-detail.md, "Structural metal"). at(u, v, h) gives the point h out of the face at u, v; everything starts 3 mm inside the face.
DRAFT, SINK = .12, .003
def rib(at, a, b, w, h, h2=None, swell=.008):
    """A rib from a to b, w wide at its foot, h proud (h2 at b), its sides and ends drafted 7 degrees. swell: how far its foot spreads into the plate; 0 for a rail along an edge."""
    n = math.dist(a, b); d = [(q-p)/n for p, q in zip(a, b)]; h2 = h if h2 is None else h2
    def ring(e, ha, hb): return [at(p[0]+d[0]*(l*(e-DRAFT*z))-d[1]*k*(w/2+e-DRAFT*z), p[1]+d[1]*(l*(e-DRAFT*z))+d[0]*k*(w/2+e-DRAFT*z), z) for p, l, k, z in ((a, -1, -1, ha), (a, -1, 1, ha), (b, 1, 1, hb), (b, 1, -1, hb))]
    return [loft(ring(0, -SINK, -SINK), ring(0, h, h2))]+([loft(ring(swell+SINK, -SINK, -SINK), ring(0, swell, swell))] if swell else [])
def web(at, tri, h):
    """A flat gusset in a corner of the frame, h proud."""
    c = [sum(p[i] for p in tri)/3 for i in range(2)]; return loft([at(*p, -SINK) for p in tri], [at(*[m+(q-m)*.93 for q, m in zip(p, c)], h) for p in tri])

def chunk(pts):
    """The convex solid round a few points, 12 at most: for a rib that slants across a round wall, whose sides are never quite flat."""
    fs = {}; c = [sum(p[i] for p in pts)/len(pts) for i in range(3)]
    for t in itertools.combinations(range(len(pts)), 3):
        a, b, q = (pts[i] for i in t); m = _cross([v-u for u, v in zip(a, b)], [v-u for u, v in zip(a, q)])
        if _dot(m, m) < 1e-18: continue
        m = _unit(m); d = _dot(m, a); m, d = (m, d) if _dot(m, c) > d else (tuple(-v for v in m), -d)
        if all(_dot(m, p) > d-1e-7 for p in pts): fs[tuple(i for i, p in enumerate(pts) if _dot(m, p) < d+1e-7)] = (m, d)
    def ring(on, m): _, u, v = _basis(m); mid = [sum(pts[i][j] for i in on)/len(on) for j in range(3)]; return [pts[i] for i in sorted(on, key=lambda i: math.atan2(_dot([x-y for x, y in zip(pts[i], mid)], v), _dot([x-y for x, y in zip(pts[i], mid)], u)))]
    H = list(fs.values())
    def depth(p): return min(_dot(m, p)-d for m, d in H)
    return _hull(pts, depth, [ring(on, m) for on, (m, d) in fs.items()])

def chain(rings):
    """One solid through flat outlines of the same corners, one after the other, convex from each to the next: a rib that bends round a wall. As single lengths their shared faces leave slivers in a boolean."""
    lengths = [chunk([*a, *b]) for a, b in zip(rings, rings[1:])]; deep = [c.depth for c in lengths]; inner = [set(r) for r in rings[1:-1]]
    def depth(p): return max(d(p) for d in deep)
    return _hull([p for r in rings for p in r], depth, [f for c in lengths for f in c.faces if not any(set(f) <= r for r in inner)])

I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
def _mv(R, v): return (R[0][0]*v[0]+R[0][1]*v[1]+R[0][2]*v[2], R[1][0]*v[0]+R[1][1]*v[1]+R[1][2]*v[2], R[2][0]*v[0]+R[2][1]*v[1]+R[2][2]*v[2])
def _mm(A, B): return tuple(tuple(sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def turned(point, axis, deg, shift=(0, 0, 0)):
    """A turn by deg about the line through point along axis (right hand), then a shift. For `moves` and `around`."""
    x, y, z = _unit(axis); c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg)); k = 1-c
    R = ((c+x*x*k, x*y*k-z*n, x*z*k+y*n), (y*x*k+z*n, c+y*y*k, y*z*k-x*n), (z*x*k-y*n, z*y*k+x*n, c+z*z*k)); q = _mv(R, point); return R, tuple(p-a+d for p, a, d in zip(point, q, shift))
def _booster(s):
    a = _unit((s*.215, .075, 1)); f = _unit(_cross(a, (1, 0, 0))); u = _cross(f, a); return tuple(zip(u, f, a)), (s*1.92, -2.32, 14.25)
BOOSTER = {s: _booster(s) for s in (1, -1)}           # booster axes (sideways, forward, up; middle of the axles) to robot axes; 1 is the robot's right booster
def to_robot(p, s=1): R, o = BOOSTER[s]; return tuple(a+b for a, b in zip(_mv(R, p), o))
def _put(shapes, T0):
    R, o = T0; T = tuple(zip(*R)); one = isinstance(shapes, Shape); out = []
    for g in [shapes] if one else shapes:
        put = lambda v: tuple(a+b for a, b in zip(_mv(R, v), o))
        fs = [("soft", [put(v) for v in f[1]]) if f[0] == "soft" else [put(v) for v in f] for f in g.faces]
        out.append(_hull([v for f in fs for v in (f[1] if f[0] == "soft" else f)], lambda p, g=g: g.depth(_mv(T, (p[0]-o[0], p[1]-o[1], p[2]-o[2]))), fs))
    return out[0] if one else out
def on_booster(shapes, s=1): return _put(shapes, BOOSTER[s])  # shapes written in booster axes, as shapes in robot axes: for arms and swivel
def _bell(s):
    d = _unit((-s*.06, -math.tan(math.radians(6)), -1)); R, _ = BOOSTER[s]; z = tuple(-c for c in _mv(tuple(zip(*R)), d)); y = _unit(_cross(z, (0, 0, 1))); x = _cross(y, z); return tuple(zip(x, y, z)), (0, 0, -2.28)
BELL = {s: _bell(s) for s in (1, -1)}                 # bell axes (X outward as the bell leans, Z up into the engine) to booster axes
def on_bell(shapes, s=1): return _put(shapes, BELL[s])  # for the parts of the engine that meet the leaning bell
def pipe(pts, r, r0=0, m=12):
    """A bent pipe through pts, as a list of shapes: straight rods and a ball at each bend. Give r0 only for a straight one."""
    return [rod(a, [q-p for p, q in zip(a, b)], math.dist(a, b), r, r0, m=m) for a, b in zip(pts, pts[1:])]+[ball(p, r, n=6) for p in pts[1:-1]]
def hexa(o, d, n, w, up=None):
    """Hexagon bar, w across the flats: nuts and bolt heads."""
    return rod(o, d, n, w/math.sqrt(3), m=6)

CONTACT = (.030, .006, .007, .008, .0005)               # power plugs: pins on this radius, a pin's radius, how far pins and key stand out past the rim, holes this deep, play all round
def contacts(o, d, n, side=(1, 0, 0), up=(0, 0, 1), play=0):
    """The five pins and the key of a power plug (or, with play, the holes they go in), n long from o along d. First pin straight up, the key flat between it and the middle: they go in one way only."""
    r, p = CONTACT[:2]; at = lambda x, z: tuple(a+x*b+z*c for a, b, c in zip(o, side, up)); far = tuple(a+.0125*c+n*e for a, c, e in zip(o, up, d))
    return [rod(at(r*math.cos(math.radians(90+72*i)), r*math.sin(math.radians(90+72*i))), d, n, p+play, m=12) for i in range(5)]+[bar(at(0, .0125), far, .014+2*play, .005+2*play, up)]

def reaches(plug, socket, o, d, side=(1, 0, 0), up=(0, 0, 1), deep=.005):
    """What stops a power plug whose rim lies at o, looking along d, from connecting: each pin and the key must stand in a snug hole of the socket for at least `deep`. [] if nothing does."""
    r, p, out, _, play = CONTACT; bad = []; add = lambda *v: tuple(map(sum, zip(*v))); by = lambda k, v: tuple(k*c for c in v)
    ring = [(math.cos(math.radians(t)), math.sin(math.radians(t))) for t in range(0, 360, 30)]
    pegs = [(f"pin {i+1}", r*math.cos(math.radians(90+72*i)), r*math.sin(math.radians(90+72*i)), [(p*a, p*b, a, b) for a, b in ring]) for i in range(5)]
    pegs += [("the key", 0, .0125, [(.007*a, .0025*b, a, b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))])]
    for name, x, z, rim in pegs:
        for t in (out-.0004, out-deep):
            at = lambda u, v: add(o, by(t, d), by(x+u, side), by(z+v, up))
            if plug.depth(at(0, 0)) <= 0: bad.append(f"{name} isn't there"); break
            if any(socket.depth(at(u*.98, v*.98)) > 0 for u, v, _, _ in rim): bad.append(f"{name} hits the socket's face"); break
            if any(socket.depth(at(u+a*(play+.0006), v+b*(play+.0006))) <= 0 for u, v, a, b in rim): bad.append(f"{name} isn't {deep*1000:.0f} mm deep in a hole that fits"); break
    return bad

class Placed:
    """One real piece: the shapes of a Piece turned (or mirrored) by rot and moved by off."""
    def __init__(s, piece, off, rot=I3, key=None):
        s.piece, s.off, s.rot, s.key = piece, tuple(off), rot, key or piece.pn; s.back = tuple(zip(*rot)); s.plain = rot == I3
        P = [s.put(v) for a in piece.add for f in a.faces for v in (f[1] if f[0] == "soft" else f)]
        s.lo = tuple(min(p[i] for p in P) for i in range(3)); s.hi = tuple(max(p[i] for p in P) for i in range(3))
    def turn(s, v): return v if s.plain else _mv(s.rot, v)
    def put(s, v): v = s.turn(v); return (v[0]+s.off[0], v[1]+s.off[1], v[2]+s.off[2])
    def moved(s, T):
        """The same piece after a move: an offset, or what `turned` gives."""
        R, o = T if len(T) == 2 else (I3, T); return Placed(s.piece, tuple(a+b for a, b in zip(_mv(R, s.off), o)), _mm(R, s.rot), s.key)
    def depth(s, p, o=(0, 0, 0)):
        q = (p[0]-s.off[0]-o[0], p[1]-s.off[1]-o[1], p[2]-s.off[2]-o[2])
        if not s.plain: q = _mv(s.back, q)
        v = max(a.depth(q) for a in s.piece.add)
        for c in s.piece.cut: v = min(v, -c.depth(q))
        return v
    def faces(s, o=(0, 0, 0), k=1.0, at=(0, 0, 0)):
        for a in s.piece.add:
            for f in a.faces:
                soft = f[0] == "soft"; pts = [tuple((c+o[i]-at[i])*k for i, c in enumerate(s.put(v))) for v in (f[1] if soft else f)]
                yield (pts, COL[s.piece.mat], "soft") if soft else (pts, COL[s.piece.mat])

class Piece:
    """pn: part number. page: the page it goes on. add/cut: its solids and its holes, in place. at: places as offsets; mirror 'x' also puts one at -X ('y' at -Y).
    way: offsets it passes on its way in, ending where it sits, e.g. [(0,0,.2)]. joint: how it is held for good; holds: what holds it until then; job: what it does.
    around: (count, point, axis, degrees) sets that many round an axis, degrees apart (left out: evenly round); the way in and `apart` turn with each one.
    carry: pocket, hand, two-hand or crane. mat: a colour of COL. made: its material in words. ready: why it comes ready-made, for a sealed thing the size of a fist."""
    def __init__(s, pn, name, page, add, job, joint, holds, way=(), cut=(), at=((0, 0, 0),), mirror="", around=None, carry="hand", tool="hand", mat="frame", made="steel", ready="", apart=None, label=True):
        s.pn, s.name, s.page, s.add, s.cut, s.job, s.joint, s.holds, s.carry, s.tool, s.mat, s.made, s.ready, s.label = pn, name, page, list(add), list(cut), job, joint, holds, carry, tool, mat, made, ready, label
        s.way = [tuple(w) for w in way]+[(0, 0, 0)]; s.apart = tuple(apart) if apart else s.way[0]
        spins = [(I3, (0, 0, 0))]
        if around: n, point, axis, *deg = around; spins = [turned(point, axis, i*(deg[0] if deg else 360/n)) if i else spins[0] for i in range(n)]
        flips = [I3]
        for a in mirror: flips += [_mm(tuple(tuple((-1 if i == "xy".index(a) else 1) if i == j else 0 for j in range(3)) for i in range(3)), q) for q in flips]
        s.placed = [Placed(s, _mv(F, tuple(a+b for a, b in zip(_mv(R, o), m))), _mm(F, R)) for o in at for R, m in spins for F in flips]
        s.size = sorted((max(a.hi[i] for a in s.add)-min(a.lo[i] for a in s.add) for i in range(3)), reverse=True)
class Page:
    """control: what the player's hands do (bolts, press, screw in, slide, hang, crane, turn, snap, mallet, wind, plug ...). where: bench, lift up, lift down, floor.
    waits: page ids that must be finished first (default: the page before). tell: the refusal that names this page. kind: build, test, carry, move. extra: seconds beyond handling the pieces."""
    def __init__(s, id, title, control, where, tell, see, waits=None, kind="build", extra=0): s.id, s.title, s.control, s.where, s.tell, s.see, s.waits, s.kind, s.extra = id, title, control, where, tell, see, waits, kind, extra
class Sub:
    """fits: pairs of part numbers meant to overlap, with why (a press fit, a squeezed seal). fixed: neighbours as Shapes. mount: the way the finished thing goes in, checked against fixed.
    moves: (name, part numbers that move, function of 0..1 giving an offset or a `turned`) checked against everything else in the sub-assembly, unless its fourth item names part numbers to leave out.
    loads: (name, page, its pieces as Placed, way): what was built on the bench and goes in as one thing on that page. A bench page's own ways happen on the bench, never at the place they are drawn.
    borne: part numbers whose rest the check can't see, with the reason beside it in the module. down: which way is down where the work doesn't stand upright, e.g. {"rig": (0, -1, 0)} for one lying on its back."""
    def __init__(s, name, title, numbers, room, pages, pieces, fits=(), fixed=(), mount=(), moves=(), view=(35, 20), units=1, borne=(), down=None, loads=()): s.down = down or {}; s.loads = list(loads); s.borne, s.name, s.title, s.numbers, s.room, s.pages, s.pieces, s.fits, s.fixed, s.mount, s.moves, s.view, s.units = set(borne), name, title, numbers, room, pages, pieces, fits, fixed, mount, moves, view, units
    def waits(s, i): p = s.pages[i]; return list(p.waits) if p.waits is not None else ([s.pages[i-1].id] if i else [])
    def on(s, page): return [p for p in s.pieces if p.page == page.id]

# --- checks --------------------------------------------------------------------------------------------------------
def meet(a, b, oa=(0, 0, 0), budget=700):
    """How far a (moved by oa) and b reach into each other at the first place found, in metres; 0 if none past TOL. Inside both, the two depths together are the thickness of the overlap: the smaller one alone is at most half of it. Best-first search, so real clashes show up quickly."""
    if ONLY and not {short(getattr(a, "key", "")), short(getattr(b, "key", ""))} & ONLY: return 0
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
class _Wall(Placed):
    def __init__(s, shape, name): s.shape, s.key, s.lo, s.hi = shape, name, shape.lo, shape.hi
    def depth(s, p, o=(0, 0, 0)): return s.shape.depth([p[i]-o[i] for i in range(3)])
def _steps(way):
    for a, b in zip(way, way[1:]):
        n = max(1, min(30, math.ceil(math.dist(a, b)/.012)))
        for i in range(n): yield [p+(q-p)*i/n for p, q in zip(a, b)]
RESTS = re.compile(r"\b(lies|stands|sits|rests|leans)\b", re.I); ELSE = re.compile(r"bench|trestle|floor|rig|cart|turntable|stand\b|prop|hoist|its (own|wide|lower) ", re.I); BYHAND = re.compile(r"\bhands?\b", re.I)
HAND_KG = 25                                  # nothing heavier may be held by a hand while the other hand works
def centre(q, n=3000):
    import random
    r = random.Random(1); ps = [p for p in (tuple(r.uniform(a, b) for a, b in zip(q.lo, q.hi)) for _ in range(n)) if q.depth(p) > 0]
    return [sum(p[i] for p in ps)/len(ps) for i in range(3)] if ps else [(a+b)/2 for a, b in zip(q.lo, q.hi)]
def bears(q, there, down, d=.004, n=500):
    """Points of q that something of `there` holds up: inside q, and inside the other after going down d. n tries at random, or n=0 to search the whole overlap."""
    import random
    r = random.Random(2); out = []
    for b in there:
        lo = [max(q.lo[i], b.lo[i]-d*down[i]) for i in range(3)]; hi = [min(q.hi[i], b.hi[i]-d*down[i]) for i in range(3)]
        if any(h <= l for l, h in zip(lo, hi)): continue
        if not n:                                                          # halve the box again and again, dropping every half that can't hold a contact
            todo = [(lo, hi)]; tries = 60000
            for l, h in todo:
                c = tuple((x+y)/2 for x, y in zip(l, h)); v = min(q.depth(c), b.depth(tuple(x+d*e for x, e in zip(c, down)))); i = max(range(3), key=lambda j: h[j]-l[j])
                if v > 0: out.append(c)
                if v+math.dist(l, h)/2 <= 0 or h[i]-l[i] < .001 or len(todo) > tries: continue
                h2, l2 = list(h), list(l); h2[i] = l2[i] = c[i]; todo += [(l, h2), (l2, h)]
            continue
        for _ in range(n):
            p = tuple(r.uniform(l, h) for l, h in zip(lo, hi))
            if q.depth(p) > 0 and b.depth(tuple(c+d*e for c, e in zip(p, down))) > 0: out.append(p)
    return out
def unsupported(q, there, downs):
    """Why a resting piece would tip or fall, or "": what bears it must lie on both sides of its middle, sideways and lengthways."""
    c = centre(q); why = ""
    for down, n in [(d, n) for d in downs for n in (500, 0)]:            # 500 loose tries miss a thin ring or a small ledge: search properly before calling it a fault
        on = bears(q, there, down, n=n); k = max(range(3), key=lambda i: abs(down[i])); w = "" if on else "nothing under it"
        for i in range(3):
            if on and i != k and q.hi[i]-q.lo[i] > .15:
                lo, hi = min(p[i] for p in on), max(p[i] for p in on)
                if lo > c[i]+.01 or hi < c[i]-.01: w = f"borne only at {'XYZ'[i]} {lo:.2f} to {hi:.2f}, its middle is at {c[i]:.2f}"
        if not w: return ""
        why = why or w
    return why
def seconds(piece): return {"pocket": 5, "hand": 9, "two-hand": 16, "crane": 55}[piece.carry]*len(piece.placed)
def minutes(sub): return (sum(map(seconds, sub.pieces))+sum(6+p.extra for p in sub.pages))/60
def check(sub, quiet=False):
    bad, say = [], (lambda *a, **k: None) if quiet else print; ids = [p.id for p in sub.pages]; fits = {frozenset(f[:2]) for f in sub.fits}
    lo, hi = sub.numbers; seen = {}
    for p in sub.pieces:
        if p.pn in seen: bad.append(f"{p.pn} is listed twice; use `at` for more of the same, or another number")
        seen[p.pn] = p; m = re.fullmatch(r"BP-(\d{3})(-[A-Z0-9]+)?(@.+)?", p.pn)
        if m and not lo <= int(m[1]) <= hi: bad.append(f"{p.pn} is outside BP-{lo}..{hi}")
        if not m and not re.fullmatch(r"(H|W|N|D|R|OR|P|G|B)-\d+(@.+)?", p.pn): bad.append(f"{p.pn} isn't a part number")
        if p.page not in ids: bad.append(f"{p.pn} is on no page")
        if p.ready and p.size[0] > FIST: bad.append(f"{p.pn} {p.name} is ready-made but {p.size[0]:.2f} m long")
        if not (p.joint and p.holds and p.job): bad.append(f"{p.pn} has no joint, holder or job")
    for i, p in enumerate(sub.pages):
        if p.kind == "build" and not sub.on(p): bad.append(f"page {p.id} fits nothing")
        if i and p.control == sub.pages[i-1].control: bad.append(f"pages {sub.pages[i-1].id} and {p.id} use the same control: {p.control}")
        bad += [f"page {p.id} waits for {w}, which isn't before it" for w in sub.waits(i) if w not in ids[:i]]
        if len([q for x in sub.on(p) for q in x.placed]) > 24: bad.append(f"page {p.id} has more than 24 pieces")
    every = [q for p in sub.pieces for q in p.placed]
    for q in every:
        if any(q.lo[i] < sub.room[2*i]-TOL or q.hi[i] > sub.room[2*i+1]+TOL for i in range(3)): bad.append(f"{q.key} {q.piece.name} leaves its room: {[round(v, 3) for v in q.lo+q.hi]}")
    down, walls = [], [_Wall(w, f"neighbour {i+1}") for i, w in enumerate(sub.fixed)]; clash = set(); load = {id(getattr(q, "stands_for", q)): i for i, l in enumerate(sub.loads) for q in l[2]}
    for page in sub.pages:                                       # build it in order: each piece along its way in, then at rest
        for q in [q for p in sub.on(page) for q in p.placed]:
            way = [q.turn(o) for o in q.piece.way]
            for o in [*_steps(way), (0, 0, 0)]:
                for b in down+(walls if page.where != "bench" else []):
                    if frozenset((q.key, b.key)) in fits or (q.key, b.key) in clash: continue
                    if page.where == "bench" and any(o) and load.get(id(q), 0) != load.get(id(b), 0) and id(q) in load and id(b) in load: continue        # two things on the bench, drawn mated
                    v = meet(q, b, o, 250 if any(o) else 700)
                    if v: clash.add((q.key, b.key)); bad.append(f"{q.key} {q.piece.name} {'on its way in' if any(o) else 'in place'} cuts {v*1000:.0f} mm or more into {b.key}{' '+b.piece.name if hasattr(b, 'piece') else ''} at {[round(x, 3) for x in o]}")
            down.append(q)
        for p in sub.on(page):                                   # what rests has to be borne; what a hand holds has to be light
            if p.carry != "crane" and BYHAND.search(p.holds) and (kg := weight(p, 2000)) > HAND_KG: bad.append(f"{p.pn} {p.name} weighs {kg:.0f} kg and is held by hand: {p.holds}")
            if (not ONLY or short(p.pn) in ONLY) and p.size[0] > .15 and RESTS.search(p.holds) and not ELSE.search(p.holds) and p.pn not in sub.borne:
                for q in p.placed:
                    way = [q.turn(o) for o in p.way]; last = _unit([a-b for a, b in zip(way[-1], way[-2])]) if len(way) > 1 and any(way[-2]) else (0, 0, -1)
                    g = sub.down.get(page.where) or ((0, 0, 1) if page.where == "engine cart" else (0, 0, -1)); w = unsupported(q, [b for b in down if b is not q], [g] if page.where in ("rig", "robot") else [g, last])
                    if w: bad.append(f"{q.key} {p.name} is to rest ({p.holds}) but would fall: {w}"); break
    if walls:
        for o in [*_steps([*map(tuple, sub.mount), (0, 0, 0)]), (0, 0, 0)]:
            for q in every:
                for b in walls:
                    if (q.key, b.key) in clash: continue
                    v = meet(q, b, o, 250)
                    if v: clash.add((q.key, b.key)); bad.append(f"{q.key} {q.piece.name} meets {b.key} by {v*1000:.0f} mm or more, {[round(x, 3) for x in o]} from its place")
    for mv in sub.moves:
        name, pns, f, skip = *mv[:3], set(mv[3]) if len(mv) > 3 else set(); mine = [q for q in every if q.key in pns]; rest = [q for q in every if q.key not in pns and q.key not in skip]+walls; hit = set()
        for i in range(21):
            for q in mine:
                T = f(i/20); g = q.moved(T if len(T) == 2 else q.turn(T))
                for b in rest:
                    if frozenset((q.key, b.key)) in fits or (q.key, b.key) in hit: continue
                    if meet(g, b, budget=300): hit.add((q.key, b.key)); bad.append(f"{name}: {q.key} runs into {b.key} at {i*5}%")
    c = counts(sub); say(f"{sub.title}: {c['pieces']} pieces, {c['numbers']} part numbers, {c['pages']} pages, {c['minutes']:.0f} minutes; ready-made: "+(", ".join(p.name for p in sub.pieces if p.ready) or "nothing"))
    say(f"  Weighs about {kilos(sub):.0f} kg.") if not quiet else None
    say(*(f"  FAIL {b}" for b in bad), sep="\n") if bad else say("  All checks pass."); return bad
_HANDED, HANDED_ALSO = {}, set()          # HANDED_ALSO: part numbers whose difference is too small for the samples (holes, steps); a module adds its own. `models.py twins` compares every number exactly and names any that belongs here or below
ONE_SHAPE = {"BP-331", "BP-454", "BP-582"}  # their mirror image is the same part turned round, along an axis `handed` doesn't try
def handed(piece):
    """True when a piece placed with mirror="x" (or as a mirrored copy) isn't its own mirror image: then it is two parts, -R and -L. Sampled about its middle, in robot, booster and round axes."""
    if id(piece) in _HANDED: return _HANDED[id(piece)]
    det = lambda R: _dot(R[0], _cross(R[1], R[2])); out = False
    if short(piece.pn) in ONE_SHAPE: out = False
    elif len({det(q.rot) > 0 for q in piece.placed}) == 2 and short(piece.pn) in HANDED_ALSO: out = True
    elif len({det(q.rot) > 0 for q in piece.placed}) == 2:
        import random
        r = random.Random(1); one = Placed(piece, (0, 0, 0)); c = [(a+b)/2 for a, b in zip(one.lo, one.hi)]; pts = [tuple(r.uniform(a, b) for a, b in zip(one.lo, one.hi)) for _ in range(6000)]
        ins = [p for p in pts if one.depth(p) > 0][:900]
        if ins:
            c = [sum(p[i] for p in ins)/len(ins) for i in range(3)] if len(ins) > 300 else c; axes = [v for R in (I3, BOOSTER[1][0], BOOSTER[-1][0]) for v in zip(*R)]+[_unit((1, 1, 0)), _unit((1, -1, 0)), _unit((1, 0, 1)), _unit((1, 0, -1)), _unit((0, 1, 1)), _unit((0, 1, -1))]
            for a in axes:                              # a small shift of the plane is allowed for, since the middle is sampled
                for d in (0, .004, -.004, .012, -.012):
                    k = sum(one.depth([p[i]-2*(_dot([x-y for x, y in zip(p, c)], a)-d)*a[i] for i in range(3)]) > -.003 for p in ins)
                    if k > .985*len(ins): break
                else: continue
                break
            else: out = True
    _HANDED[id(piece)] = out; return out
def names(piece): return [short(piece.pn)+h for h in ("-R", "-L")] if handed(piece) else [short(piece.pn)]
def short(pn): return pn.split("@")[0]        # H-10025@door is the same screw as H-10025, used in a second place
def counts(sub): return {"pieces": sum(len(p.placed) for p in sub.pieces), "numbers": len({n for p in sub.pieces for n in names(p)}), "pages": len(sub.pages), "minutes": minutes(sub)}
def table(sub, path=None):
    with open(path or os.path.join(HERE, sub.name+".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("page,title,control,where,part_no,name,count,size_mm,material,job,joint,held_until_then_by,tool,carry,ready_made_because".split(","))
        for g in sub.pages:
            for p, pn in [(p, pn) for p in sub.on(g) for pn in names(p)] or [(None, "")]:
                w.writerow([g.id, g.title, g.control, g.where]+([pn, p.name, len(p.placed)//len(names(p)), "x".join(f"{v*1000:.0f}" for v in p.size), p.made, p.job, p.joint, p.holds, p.tool, p.carry, p.ready] if p else [""]*11))

DENSITY = (("rubber", 1200), ("felt", 300), ("plastic", 1200), ("ceramic", 2500), ("alumin", 2700), ("titan", 4500), ("composite", 1700), ("copper", 8900), ("brass", 8400), ("bronze", 8700), ("glass", 2500), ("lining", 2000))
def weight(piece, tries=600):
    """Kilograms of one of it, sampled: a rough figure for the crane and the hinge, 5% or so."""
    import random
    r = random.Random(piece.pn); lo = [min(a.lo[i] for a in piece.add) for i in range(3)]; hi = [max(a.hi[i] for a in piece.add) for i in range(3)]; one = Placed(piece, (0, 0, 0)); v = math.prod(h-l for l, h in zip(lo, hi))
    return v*sum(one.depth([r.uniform(l, h) for l, h in zip(lo, hi)]) > 0 for _ in range(tries))/tries*next((d for k, d in DENSITY if k in piece.made), 7800)
def kilos(sub): return sum(weight(p)*len(p.placed) for p in sub.pieces)

# --- drawings ------------------------------------------------------------------------------------------------------
def draw(sub, path, apart=1.0, only=None, view=None, size=(1536, 1150), title=None, names=True, extra=(), fit=.62):
    """One picture. apart: 0 together, 1 each piece at its `apart` offset. only: part numbers to show. names: True for all, or a set of part numbers."""
    from PIL import Image
    G = _guides()
    ps = [p for p in sub.pieces if only is None or p.pn in only]; put = [(q, tuple(c*apart for c in q.turn(p.apart))) for p in ps for q in p.placed]
    lo = [min(q.lo[i]+o[i] for q, o in put) for i in range(3)]; hi = [max(q.hi[i]+o[i] for q, o in put) for i in range(3)]; mid = [(a+b)/2 for a, b in zip(lo, hi)]; k = 5/max(h-l for l, h in zip(lo, hi))
    w, h = size; az, el = view or sub.view; probe = G.View(az, el, 1, (0, 0), (0, 0, 0)); fs = [f for q, o in put for f in q.faces(o, k, mid)]+[([tuple((v[i]-mid[i])*k for i in range(3)) for v in f[0]], *f[1:]) for f in extra]
    P = [probe(v) for f in fs for v in f[0]]; xs, ys = [p[0]/G.SS for p in P], [p[1]/G.SS for p in P]; s = min(w*fit/(max(xs)-min(xs)), (h-110)*.94/(max(ys)-min(ys)))
    v = G.View(az, el, s, (w/2-s*(max(xs)+min(xs))/2, h/2+28-s*(max(ys)+min(ys))/2), (0, 0, 0)); g = Panel(w, h); g.draw(fs, v); g.say(24, 18, title or sub.title, 24, bold=True)
    if names:
        spots, done = [], set()
        for p in ps:
            if short(p.pn) in done or not p.label or (names is not True and p.pn not in names): continue
            done.add(short(p.pn)); q, o = min(((q, o) for q, o in put if q.piece is p), key=lambda t: -v([(a+b)/2*1-m for a, b, m in zip(t[0].lo, t[0].hi, mid)])[2])
            n = sum(len(z.placed) for z in ps if short(z.pn) == short(p.pn)); at = v([((a+b)/2+d-m)*k for a, b, d, m in zip(q.lo, q.hi, o, mid)]); spots.append((at, p.name+(f" ×{n}" if n > 1 else "")))
        spots.sort(key=lambda t: t[0][0]); half = len(spots)//2
        for side, col in ((0, spots[:half]), (1, spots[half:])):
            col.sort(key=lambda t: t[0][1]); step = min(46, (h-90)/max(1, len(col))); y = 64
            ideal = [t[0][1]/G.SS-10 for t in col]; ys = []
            for i, t in enumerate(ideal): ys.append(max(t, ys[-1]+step if ys else y))
            over = max(0, (ys[-1] if ys else 0)-(h-34)); ys = [a-over for a in ys]
            for i in range(len(ys)-2, -1, -1): ys[i] = min(ys[i], ys[i+1]-step)
            for (at, t), yy in zip(col, ys): g.name(at, 236 if side == 0 else w-236, yy, t, anchor="ra" if side == 0 else "la")
    g.im.resize((w, h), Image.LANCZOS).save(path, quality=88)
INK, PAPER, FACE = (34, 38, 44), (246, 246, 244), "/System/Library/Fonts/Helvetica.ttc"
def _guides(): sys.path[:0] = [os.path.join(HERE, "..", "..", "images")]; import ch01_guides as G; return G
class Panel:
    def __init__(s, w, h, bg=PAPER):
        from PIL import Image, ImageDraw
        s.G = _guides(); s.G.W, s.G.H = w, h; s.im = Image.new("RGB", (w*s.G.SS, h*s.G.SS), bg); s.d = ImageDraw.Draw(s.im)
    def tri(s, *a): s.G.Page.tri(*a)
    def draw(s, faces, view): s.G.Page.draw(s, faces, view)
    def say(s, x, y, t, size=17, fill=INK, anchor="la", bold=False):
        from PIL import ImageFont
        k = s.G.SS; s.d.multiline_text((x*k, y*k), t, fill=fill, font=ImageFont.truetype(FACE, size*k, index=1 if bold else 0), anchor=anchor, spacing=4*k)
    def name(s, at, x, y, name, anchor="la"):
        k = s.G.SS; r = 3.5*k; s.d.line([at[0], at[1], (x+(-7 if anchor[0] == "l" else 7))*k, (y+10)*k], fill=INK, width=2); s.d.ellipse([at[0]-r, at[1]-r, at[0]+r, at[1]+r], fill=INK); s.say(x, y, name, 18, anchor=anchor, bold=True)
_HELD = []
def _turn():
    """At most two of these run at once, over all booster work on this machine: checks, quick looks and pictures alike."""
    import fcntl, tempfile, time
    while not _HELD:
        for i in (0, 1):
            f = open(os.path.join(tempfile.gettempdir(), f"booster-kit-{i}.lock"), "w")
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); _HELD.append(f); break
            except OSError: f.close()
        else: time.sleep(.5)
    return _HELD[0]
if os.path.dirname(os.path.abspath(sys.argv[0] or ".")) == HERE: _turn()      # any script of this folder waits for its turn before it does anything
def main(sub):
    turn = _turn(); bad = check(sub); table(sub)
    if "draw" in sys.argv: draw(sub, os.path.join(HERE, sub.name+"-apart.jpg")); draw(sub, os.path.join(HERE, sub.name+"-together.jpg"), 0, names=False, size=(1100, 900))
    sys.exit(bool(bad))
