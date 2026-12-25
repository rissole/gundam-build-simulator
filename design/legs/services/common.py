"""What the leg's service units share: the engine's parts kit, millimetre helpers, the tested routes, the accepted models and the parts used in more than one unit.

Millimetres, leg-local: X to the leg's inner side, Y to the front, Z up. The loop and the harness are built straight on the bench, in axes of their own.
"""
import fcntl, json, math, os, re, struct, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); LEG = os.path.join(HERE, "..", "..", "..", "models", "leg-3d03")
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import kit
from kit import Page, Piece, Sub, turned
_LOCK = open(os.path.join(tempfile.gettempdir(), "leg-services.lock"), "w")
while True:                                   # one script of this folder at a time
    try: fcntl.flock(_LOCK, fcntl.LOCK_EX | fcntl.LOCK_NB); break
    except OSError: time.sleep(.5)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
neg = lambda d: tuple(-c for c in d)
def P(*v): return tuple(c/1000 for c in v)
def B(x0, x1, y0, y1, z0, z1): return kit.box(*[c/1000 for c in (x0, x1, y0, y1, z0, z1)])
def R(o, d, n, r, r0=0, r2=None, m=24): return kit.rod(P(*o), d, n/1000, r/1000, r0/1000, None if r2 is None else r2/1000, m)  # rod or tube from o along d
def L(a, b, r, m=12): return R(a, [q-p for p, q in zip(a, b)], math.dist(a, b), r, m=m)                                          # rod from a to b
def H(o, d, n, flats): return kit.hexa(P(*o), d, n/1000, flats/1000)
def C(x0, x1, y0, y1, c, axis, lo, hi):
    """Box with its four corners cut by c, as a plate along `axis`; x, y are the other two axes in order."""
    return kit.prism([P(*q) for q in ((x0+c, y0), (x1-c, y0), (x1, y0+c), (x1, y1-c), (x1-c, y1), (x0+c, y1), (x0, y1-c), (x0, y0+c))], axis, lo/1000, hi/1000)
def tube(pts, r, r0=0, m=12):
    """A bent bar through pts; with r0, what to cut to make it a pipe comes second."""
    def one(r, m): return [L(a, b, r, m=m) for a, b in zip(pts, pts[1:])]+[kit.ball(P(*p), r/1000, n=6) for p in pts[1:-1] if min(math.dist(p, pts[0]), math.dist(p, pts[-1])) >= r]      # no ball may bulge out of an open end
    return (one(r, m), one(r0, 8)) if r0 else one(r, m)
def screw(o, d, dia, long, head=None, flats=None):
    """Hexagon screw: o where the head bears, d where it points."""
    return [R(o, d, long, dia/2, m=12), H(o, neg(d), head or dia*.65, flats or dia*1.6)]
def washer(o, d, dia, r, t=2): return [R(o, neg(d), t, r, dia/2+.2, m=18)]
def oring(o, d, r, w=1.6): return [R(tuple(c-w/2*e for c, e in zip(o, d)), d, w, r+w/2, r-w/2, m=24)]
def coil(o, d, n, r, wire, turns, step=8):
    """Coil spring from o along d, n long over all, r to the middle of the wire."""
    _, e, f = kit._basis(d); k = turns*step
    pts = [tuple(o[i]+d[i]*(wire/2+(n-wire)*j/k)+r*(math.cos(2*math.pi*j/step)*e[i]+math.sin(2*math.pi*j/step)*f[i]) for i in range(3)) for j in range(k+1)]
    return [L(a, b, wire/2, m=6) for a, b in zip(pts, pts[1:])]
def ways(*o): return [P(*a) for a in o]

# --- the tested routes: read from the model's own file, which needs Blender only for its vectors ---------------------------------
class _V(tuple):
    def __new__(c, v): return tuple.__new__(c, v)
    x = property(lambda s: s[0]); y = property(lambda s: s[1]); z = property(lambda s: s[2])
    def __add__(s, o): return _V(a+b for a, b in zip(s, o))
    def __sub__(s, o): return _V(a-b for a, b in zip(s, o))
    def __mul__(s, k): return _V(a*k for a in s)
def _routes():
    src = open(os.path.join(LEG, "src", "service_routes.py"), encoding="utf-8").read(); env = {"Vector": _V, "math": math}
    exec(re.search(r"^W=Vector.*?\n(?=def fillet)", src, re.S | re.M)[0]+src[src.index("ROUTES={}"):], env); return env["ROUTES"], env["RADIUS"], env["LOOPS"]
ROUTES, RADIUS, LOOPS = _routes()
def fillet(pts, r, step=12):
    """The route with its corners rounded, mm; the same rule as the model's `fillet`."""
    pts = [tuple(1000*c for c in p) for p in pts]; out = [pts[0]]; n = len(pts)
    for i in range(1, n-1):
        a, b, c = pts[i-1:i+2]; u, w = kit._unit([p-q for p, q in zip(a, b)]), kit._unit([p-q for p, q in zip(c, b)]); la, lc = math.dist(a, b)*(1 if i == 1 else .5), math.dist(b, c)*(1 if i == n-2 else .5)
        th = math.acos(max(-1, min(1, kit._dot(u, w))))
        if th > math.pi-.02: out.append(b); continue
        t = min((r[i-1] if isinstance(r, (list, tuple)) else r)*1000/math.tan(th/2), la*.99, lc*.99); q = t*math.tan(th/2); m = kit._unit([p+s for p, s in zip(u, w)])
        cc = [p+s*q/math.sin(th/2) for p, s in zip(b, m)]; p0 = [p+s*t-k for p, s, k in zip(b, u, cc)]; ax = kit._unit(kit._cross(p0, [p+s*t-k for p, s, k in zip(b, w, cc)])); k = max(2, math.ceil(math.degrees(math.pi-th)/step))
        out += [tuple(v+c for v, c in zip(kit.turned((0, 0, 0), ax, math.degrees(math.pi-th)*j/k)[0] and kit._mv(kit.turned((0, 0, 0), ax, math.degrees(math.pi-th)*j/k)[0], p0), cc)) for j in range(k+1)]
    return out+[pts[-1]]
def route(name): return fillet(*ROUTES[name])
def length(pts): return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
def cut_at(pts, axis, value):
    """The route in two at the first place where it crosses a plane, e.g. cut_at(route("501a"), 1, 290)."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        if (a[axis]-value)*(b[axis]-value) <= 0 and a[axis] != b[axis]:
            t = (value-a[axis])/(b[axis]-a[axis]); q = tuple(p+(s-p)*t for p, s in zip(a, b)); return pts[:i+1]+[q], [q]+pts[i+1:]
    raise ValueError(value)

# --- the accepted models ---------------------------------------------------------------------------------------------------
class Mesh:
    """An accepted model as triangles, leg-local mm. inside(p): is p in it; off(p): how far p is from its surface, up to 16."""
    CELL = 16
    def __init__(s, glb, node):
        d = open(os.path.join(LEG, "output", glb+".glb"), "rb").read(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20+n]); blob = d[28+n:]; s.tris = []
        def read(i):
            a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; f = {5126: "f", 5123: "H", 5125: "I", 5121: "B"}[a["componentType"]]; k = {"VEC3": 3, "SCALAR": 1}[a["type"]]; size = struct.calcsize(f)*k; step = v.get("byteStride", size); at = v.get("byteOffset", 0)+a.get("byteOffset", 0)
            return [struct.unpack_from("<"+f*k, blob, at+step*t) for t in range(a["count"])]
        for q in j["nodes"]:
            if "mesh" not in q or not q["name"].startswith(node): continue
            t, r = q.get("translation", (0, 0, 0)), q.get("rotation", (0, 0, 0, 1)); assert max(map(abs, r[:3])) < 1e-6 and "matrix" not in q, "a turned node"
            for p in j["meshes"][q["mesh"]]["primitives"]:
                v = [(1000*(a+t[0]), -1000*(c+t[2]), 1000*(b+t[1])) for a, b, c in read(p["attributes"]["POSITION"])]; i = [x[0] for x in read(p["indices"])]; s.tris += [(v[a], v[b], v[c]) for a, b, c in zip(i[::3], i[1::3], i[2::3])]
        assert s.tris, node; s.grid, s.cols = {}, {}; c = s.CELL
        for t in s.tris:
            r = [range(math.floor(min(p[i] for p in t)/c), math.floor(max(p[i] for p in t)/c)+1) for i in range(3)]
            for x in r[0]:
                for y in r[1]:
                    s.cols.setdefault((x, y), []).append(t)
                    for z in r[2]: s.grid.setdefault((x, y, z), []).append(t)
    def inside(s, p):
        x, y, z = p[0]+.0137, p[1]+.0071, p[2]; n = 0
        for a, b, c in s.cols.get((math.floor(x/s.CELL), math.floor(y/s.CELL)), ()):
            k = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if abs(k) < 1e-9: continue
            u = ((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/k; v = ((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/k
            if u >= 0 and v >= 0 and u+v <= 1 and a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]) > z: n += 1 if k > 0 else -1
        return n > 0
    def off(s, p):
        g = [math.floor(c/s.CELL) for c in p]; best = s.CELL; seen = set()
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    for t in s.grid.get((g[0]+x, g[1]+y, g[2]+z), ()):
                        if id(t) not in seen: seen.add(id(t)); best = min(best, _far(p, *t))
        return best
def _far(p, a, b, c):
    u, v, w = [[q-r for q, r in zip(s, a)] for s in (b, c, p)]; uu, uv, vv, wu, wv = kit._dot(u, u), kit._dot(u, v), kit._dot(v, v), kit._dot(w, u), kit._dot(w, v); k = uu*vv-uv*uv
    if k > 1e-9:
        s, t = (vv*wu-uv*wv)/k, (uu*wv-uv*wu)/k
        if s >= 0 and t >= 0 and s+t <= 1: return math.dist(w, [s*x+t*y for x, y in zip(u, v)])
    def edge(m, n): d = [y-x for x, y in zip(m, n)]; h = max(0, min(1, kit._dot([y-x for x, y in zip(m, p)], d)/(kit._dot(d, d) or 1))); return math.dist(p, [x+h*y for x, y in zip(m, d)])
    return min(edge(a, b), edge(b, c), edge(c, a))
def _solid(q, p): v = kit._mv(q.back, [a-b for a, b in zip(p, q.off)]); return max(a.depth(v) for a in q.piece.add)       # as if it had no holes: the model's own hidden faces lie in them
def outline(placed, mesh, edge=3, skip=(), new=lambda p: False):
    """Where the pieces stand out of the accepted model by more than `edge` mm, and where the model's own surface has no piece under it by more than that. new(p): places where something new is meant to show."""
    bad = {}
    for q in placed:
        if kit.short(q.key) in skip: continue
        for f in q.faces():
            for a, b in zip(f[0], f[0][1:]+f[0][:1]):
                for t in (0, .5):
                    p = tuple(1000*(u+(v-u)*t) for u, v in zip(a, b))
                    if q.depth(P(*p)) < -.0004 or new(p): continue                     # a face that a hole takes away
                    d = 0 if mesh.inside(p) else mesh.off(p)
                    if d > max(edge, bad.get(q.key, (0,))[0]): bad[q.key] = (d, p)
    out = [f"{k} stands {d:.1f} mm out of the accepted model at {[round(c) for c in p]}" for k, (d, p) in bad.items()]; miss = {}
    for t in mesh.tris:
        p = tuple(sum(v[i] for v in t)/3 for i in range(3)); d = max(_solid(q, P(*p)) for q in placed)*1000
        if d < -edge: k = tuple(round(c/40) for c in p); miss[k] = min(miss.get(k, (0,)), (d, p))
    return out+[f"nothing within {-d:.1f} mm of the accepted surface at {[round(c) for c in p]}" for d, p in miss.values()]
def open_way(name, pts, placed, r=0):
    """Is the drilled way through pts free of every piece? Name what stands in it."""
    out = []
    for a, b in zip(pts, pts[1:]):
        for i in range(max(2, int(math.dist(a, b)/2))+1):
            p = tuple(u+(v-u)*i/max(2, int(math.dist(a, b)/2)) for u, v in zip(a, b))
            for q in placed:
                if q.depth(P(*p)) > .0002 and q.key not in out: out.append(q.key)
    return [f"{name}: {k} stands in the way" for k in out]
def apart(lines, wall=2):
    """Drilled ways {name: (points, radius)} must keep a wall between them."""
    bad = []; near = lambda p, a, b: math.dist(p, [x+max(0, min(1, kit._dot([q-r for q, r in zip(p, a)], [q-r for q, r in zip(b, a)])/math.dist(a, b)**2))*(y-x) for x, y in zip(a, b)])
    names = list(lines)
    for i, m in enumerate(names):
        for n in names[i+1:]:
            (p, r), (q, s) = lines[m], lines[n]; d = min(near(tuple(u+(v-u)*k/20 for u, v in zip(a, b)), c, e) for a, b in zip(p, p[1:]) for k in range(21) for c, e in zip(q, q[1:]))
            if d < r+s+wall: bad.append(f"{m} and {n}: only {d-r-s:.1f} mm of wall between them")
    return bad

# --- the dry-break valve, four in the block's port and four in the loop's free end ------------------------------------------------
CELL = dict(bore=9, seat=10, chamber=8, floor=40, way=3.5, stroke=6)      # seat's thread radius and depth, chamber's radius, its floor, the drilled way behind it, how far a probe pushes
def cell(o, d):
    """Cuts for one valve: o in the middle of its mouth, d pointing in."""
    at = lambda t: tuple(p+t*q for p, q in zip(o, d)); return [R(at(-1), d, 11.2, 9.05), R(at(9), d, 31, 8)]
def cell_seat(o, d): at = lambda t: tuple(p+t*q for p, q in zip(o, d)); return [R(at(0), d, 10, 9)], [R(at(-1), d, 5.1, 4.3), R(at(4), d, 6.1, 4.3, r2=6.8), kit.bar(P(*[p-8.9*q for p, q in zip(at(.7), kit._basis(d)[1])]), P(*[p+8.9*q for p, q in zip(at(.7), kit._basis(d)[1])]), .0025, .0015, d)]
def cell_poppet(o, d): at = lambda t: tuple(p+t*q for p, q in zip(o, d)); return [R(at(.5), d, 3.6, 3.6), R(at(4), d, 6, 4, r2=6.4), R(at(10), d, 9.8, 6.4), R(at(19.8), d, 10, 3.2)], [B(*[c for i in range(3) for c in sorted((at(9.5)[i]+(0 if d[i] else 5*s if i == next(k for k in range(3) if not d[k]) else -9) , at(20.5)[i]+(0 if d[i] else 9*s if i == next(k for k in range(3) if not d[k]) else 9)))]) for s in (1, -1)]
def cell_spring(o, d): at = lambda t: tuple(p+t*q for p, q in zip(o, d)); return coil(at(19.9), d, 20, 5.4, 1.6, 5)
SHARED = {"LG-710": ("Valve poppet", "bronze", "brass"), "LG-711": ("Valve spring", "spring steel", "yellow"), "LG-712": ("Valve seat", "stainless steel", "steel")}
def run(subs, extra, name):
    """Checks for a unit's file: every Sub, then the unit's own faults; writes NAME.csv from them all."""
    bad = [b for s in subs for b in kit.check(s)]; own = [] if kit.ONLY else extra(); print(*(f"  FAIL {b}" for b in own), sep="\n") if own else None; bad += own
    if not kit.ONLY:
        rows = []
        for i, s in enumerate(subs): t = os.path.join(tempfile.gettempdir(), f"leg-services-{s.name}.csv"); kit.table(s, t); rows += open(t, encoding="utf-8").read().splitlines()[1 if i else 0:]
        open(os.path.join(HERE, name+".csv"), "w", encoding="utf-8").write("\n".join(rows)+"\n"); print("ALL CLEAR" if not bad else f"{len(bad)} faults")
    return bad
