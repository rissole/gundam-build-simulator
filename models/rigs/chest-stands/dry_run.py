#!/usr/bin/env python3
"""Try build.py without Blender: the shapes are only counted and measured, nothing is written.

    python3 models/rigs/chest-stands/dry_run.py [model ...]
    python3 models/rigs/chest-stands/dry_run.py blocks     the same on plain blocks: must pass
    python3 models/rigs/chest-stands/dry_run.py faults     plain blocks with one planted fault each: every one must be refused
    python3 models/rigs/chest-stands/dry_run.py place      the stands in the hall: lift, hoist, trolley, crane, walkways, empty and loaded

Stands in for bpy, bmesh and mathutils and holds each model against spec.json: nodes, space, seats, turned radii, holes, ways kept open,
triangles, materials, plain boxes, loose solids (by their bounds only). Direct bpy or bmesh calls stop it. check.py, run in Blender, has the last word.
"""
import json, math, sys, types
from pathlib import Path
DIR = Path(__file__).resolve().parent; ALL = json.loads((DIR/"spec.json").read_text()); SPEC = ALL["parts"]; MODE = sys.argv[1] if sys.argv[1:] and sys.argv[1] in ("blocks", "faults", "place") else "build"; ONLY = [a for a in sys.argv[1:] if a != MODE]

class Vector(tuple):
    def __new__(c, v=(0, 0, 0)): return tuple.__new__(c, map(float, v))
    x, y, z = (property(lambda s, i=i: s[i]) for i in range(3))
    def __add__(s, o): return Vector(a+b for a, b in zip(s, o))
    __radd__ = __add__
    def __sub__(s, o): return Vector(a-b for a, b in zip(s, o))
    def __rsub__(s, o): return Vector(b-a for a, b in zip(s, o))
    def __mul__(s, k): return Vector(a*k for a in s)
    __rmul__ = __mul__
    def __truediv__(s, k): return Vector(a/k for a in s)
    def __neg__(s): return Vector(-a for a in s)
    def dot(s, o): return sum(a*b for a, b in zip(s, o))
    def cross(s, o): return Vector((s[1]*o[2]-s[2]*o[1], s[2]*o[0]-s[0]*o[2], s[0]*o[1]-s[1]*o[0]))
    length = property(lambda s: math.sqrt(s.dot(s)))
    def normalized(s): return s/(s.length or 1)
    def copy(s): return s
    def orthogonal(s): i = max(range(3), key=lambda k: abs(s[k])); return Vector((-s[1]-s[2], s[0], s[0])) if i == 0 else Vector((s[1], -s[0]-s[2], s[1])) if i == 1 else Vector((s[2], s[2], -s[0]-s[1]))
class Matrix:
    def __init__(s, r): s.r = [list(map(float, q))+[0.]*(4-len(q)) for q in r]; s.r += [[0, 0, 0, 1.]]*(4-len(s.r))
    @staticmethod
    def Identity(n): return Matrix([[float(i == j) for j in range(4)] for i in range(4)])
    @staticmethod
    def Translation(v): return Matrix([[1, 0, 0, v[0]], [0, 1, 0, v[1]], [0, 0, 1, v[2]], [0, 0, 0, 1]])
    @staticmethod
    def Rotation(a, n, axis):
        x, y, z = Vector(axis if not isinstance(axis, str) else {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[axis]).normalized(); c, s = math.cos(a), math.sin(a); t = 1-c
        return Matrix([[t*x*x+c, t*x*y-s*z, t*x*z+s*y], [t*x*y+s*z, t*y*y+c, t*y*z-s*x], [t*x*z-s*y, t*y*z+s*x, t*z*z+c]])
    def __matmul__(s, o):
        if isinstance(o, Matrix): return Matrix([[sum(s.r[i][k]*o.r[k][j] for k in range(4)) for j in range(4)] for i in range(4)])
        return Vector(sum(s.r[i][k]*o[k] for k in range(3))+s.r[i][3] for i in range(3))
    def to_4x4(s): return s
    def inverted(s): return s            # only the kit's axis swap asks for it, and nothing here uses that
class Stop:
    def __init__(s, n="bpy"): s.n = n
    def __getattr__(s, k):
        if k.startswith("__"): raise AttributeError(k)
        return Stop(f"{s.n}.{k}")
    def __call__(s, *a, **k): raise SystemExit(f"FAIL build.py calls {s.n}: use the kit's Part, or leave it out")
for n in ("bpy", "bmesh"):
    m = types.ModuleType(n); m.__getattr__ = lambda k, n=n: (_ for _ in ()).throw(AttributeError(k)) if k.startswith("__") else Stop(f"{n}.{k}"); sys.modules[n] = m
sys.modules["mathutils"] = types.ModuleType("mathutils"); sys.modules["mathutils"].Vector, sys.modules["mathutils"].Matrix = Vector, Matrix
sys.dont_write_bytecode = True; sys.modules["bmesh"].new = lambda: None

NODES, FAULTS, SEEN, QUIET = [], [], set(), []
def loft(s, rings, mat, smooth=False, closed=False, bevel=0):
    m = s.stack[-1]; V = [[m @ Vector(p) for p in r] for r in rings]; n = len(V[0]); assert all(len(r) == n for r in V), "rings of different length"
    F = [[a[i-1], a[i], b[i], b[i-1]] for a, b in (zip(V, V[1:]+V[:1]) if closed else zip(V, V[1:])) for i in range(n)]+([] if closed else [V[0][::-1], V[-1]])
    tris = sum(len(f)-2 for f in F); E = sum(map(len, F))/2; v = n*len(V)
    s.__dict__.setdefault("solids", []).append(dict(mat=mat, pts=[p for r in V for p in r], faces=F, tris=round(tris+2*E+2*E-2*v) if bevel else tris, sharp=not bevel))
def mesh(s, name): return s.solids
def node(name, part=None, at=(0, 0, 0), parent=None, m=None):
    w = Matrix.Translation(at) @ (m or Matrix.Identity(4)); w = parent.w @ w if parent else w; o = types.SimpleNamespace(name=name, w=w, solids=part.solids if part else [], parent=parent); NODES.append(o); return o
def ray(p, d, far, T):
    """How far along d from p the first triangle lies, or None."""
    best = None
    for a, b, c, lo, hi in T:
        if any(max(p[i], p[i]+d[i]*far) < lo[i]-1e-6 or min(p[i], p[i]+d[i]*far) > hi[i]+1e-6 for i in range(3)): continue
        e, f = b-a, c-a; h = d.cross(f); det = e.dot(h)
        if abs(det) < 1e-12: continue
        s = p-a; u = s.dot(h)/det; q = s.cross(e); v = d.dot(q)/det; t = f.dot(q)/det
        if u >= -1e-6 and v >= -1e-6 and u+v <= 1+1e-6 and 0 <= t <= far and (best is None or t < best): best = t
    return best
def blocked(b, points, T):
    """What stands in box b: a point of the mesh, or a face that passes through."""
    q = [v+(.001 if i % 2 == 0 else -.001) for i, v in enumerate(b)]; hit = [p for p in points if all(q[2*i] <= p[i] <= q[2*i+1] for i in range(3))]
    if hit: return "("+", ".join(f"{v:+.3f}" for v in hit[0])+")"
    step = [[q[2*i]+(q[2*i+1]-q[2*i])*k/3 for k in range(4)] for i in range(3)]
    through = any(ray(Vector((x, y, q[4])), Vector((0, 0, 1)), q[5]-q[4], T) is not None for x in step[0] for y in step[1]) or any(ray(Vector((q[0], y, z)), Vector((1, 0, 0)), q[1]-q[0], T) is not None for y in step[1] for z in step[2])
    return "a face through it" if through else ""
def export(name):
    nodes = NODES[:]; NODES.clear(); SEEN.add(name)
    if ONLY and name not in ONLY: return
    if name not in SPEC: FAULTS.append(name); return print(f"FAIL {name}: not in spec.json")
    s, bad, by = SPEC[name], [], {o.name: o for o in nodes}; mm = lambda p: "("+", ".join(f"{v:+.3f}" for v in p)+")"; inside = lambda p, b, t: all(b[2*i]-t <= p[i] <= b[2*i+1]+t for i in range(3)); T, P, tris = [], [], 0
    for n, at in s["nodes"].items():
        if n not in by: bad.append(f"node {n} is missing"); continue
        got = by[n].w @ Vector((0, 0, 0))
        if (got-Vector(at)).length > .0015: bad.append(f"node {n} stands at {mm(got)}, not {mm(at)}")
        if n in s.get("own", []) and not by[n].solids: bad.append(f"node {n} has no mesh of its own")
    for o in nodes:
        B = []
        for k in o.solids:
            pts = [o.w @ p for p in k["pts"]]; lo, hi = [[f(p[i] for p in pts) for i in range(3)] for f in (min, max)]; B.append((lo, hi)); P += [(p, k["mat"]) for p in pts]; tris += k["tris"]; mid = [(a+b)/2 for a, b in zip(lo, hi)]
            if k["mat"] not in kit.PALETTE: bad.append(f"{o.name}: unknown material {k['mat']}")
            if k["sharp"] and len(pts) == 8 and (e := sorted(b-a for a, b in zip(lo, hi)))[1] > .06 and e[0] > .021: bad.append(f"{o.name}: a plain box with sharp edges, {k['mat']}, near {mm(mid)}")
            for f in k["faces"]:
                f = [o.w @ p for p in f]
                for i in range(1, len(f)-1): t = (f[0], f[i], f[i+1]); T.append((*t, *[[g(p[j] for p in t) for j in range(3)] for g in (min, max)]))
        left, todo = set(range(1, len(B))), [0][:len(B)]
        while todo and not s.get("loose"):
            a = B[todo.pop()]; hit = [i for i in left if all(a[0][j] <= B[i][1][j]+.0015 and B[i][0][j] <= a[1][j]+.0015 for j in range(3))]; left -= set(hit); todo += hit
        if not s.get("loose"): bad += [f"{o.name}: a solid, {o.solids[i]['mat']}, from {mm(B[i][0])} to {mm(B[i][1])} touches nothing" for i in sorted(left)[:6]]
    if tris > s["tris"]: bad.append(f"{tris} triangles, {s['tris']} allowed")
    out = [(p, m) for p, m in P if not any(inside(p, b, .0015) for b in s["space"])]
    if out: bad.append(f"{len(out)} points outside its space: "+", ".join(f"{m} {mm(p)}" for p, m in out[::max(1, len(out)//5)][:6]))
    bad += [f"nothing at all in its box {b}" for b in s["space"] if not any(inside(p, b, .0015) for p, _ in P)]
    for x, z, y in s["seats"]:
        t = ray(Vector((x, y+.05, z)), Vector((0, -1, 0)), .3, T)
        if t is None or abs(t-.05) > .0012: bad.append(f"seat at x {x:+.3f}, z {z:+.3f} should be at height {y:+.3f}, is {'open' if t is None else f'{y+.05-t:+.3f}'}")
    for c in s.get("clear", []):
        (x, z), r, (y0, y1) = c["at"], c["r"], c["y"]
        if any(ray(Vector((x+dx*r*.99, y1, z+dz*r*.99)), Vector((0, -1, 0)), y1-y0, T) is not None for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))): bad.append(f"the hole at x {x:+.3f}, z {z:+.3f}, radius {r}, is not open")
    for y, r in s.get("round", []):         # a turned part's radius at height y, seen from eight sides
        got = [ray(Vector((math.cos(k*math.pi/4+.1)*.05, y, math.sin(k*math.pi/4+.1)*.05)), Vector((-math.cos(k*math.pi/4+.1), 0, -math.sin(k*math.pi/4+.1))), .05, T) for k in range(8)]
        if any(t is None or abs(.05-t-r) > .0005 for t in got): bad.append(f"at height {y:.4f} the radius should be {r}, is "+("open" if None in got else f"{.05-max(got):.4f} to {.05-min(got):.4f}"))
    child = lambda o, n: o is not None and (o.name == n or child(o.parent, n)); at_ = lambda ns: [(o.w @ p) for o in nodes if any(child(o, n) for n in ns) for k in o.solids for p in k["pts"]]
    for n, up in s.get("parents", {}).items():
        if n in by and (by[n].parent.name if by[n].parent else "") != up: bad.append(f"node {n} should be "+(f"a child of {up}" if up else "without a parent"))
    for n, b in s.get("within", {}).items():
        out = [p for p in at_([n]) if not inside(p, b, .0005)]
        if out: bad.append(f"{n}: {len(out)} points outside the box it moves in, first {mm(out[0])}")
    if "sinks" in s:
        low = [p-Vector((0, s["sinks"]["by"], 0)) for p in at_(s["sinks"]["nodes"])]+[o.w @ p for o in nodes if not any(child(o, n) for n in s["sinks"]["nodes"]) for k in o.solids for p in k["pts"]]
        if low and max(p[1] for p in low) > s["sinks"]["top"]: bad.append(f"with the stands down something still stands {max(p[1] for p in low):.3f} high, {s['sinks']['top']} allowed")
    if "way" in s:
        w, G = s["way"], []
        for k in by[s["way"]["node"]].solids if s["way"]["node"] in by else []:
            for f in k["faces"]:
                f = [Vector(p) for p in f]
                for i in range(1, len(f)-1): t = (f[0], f[i], f[i+1]); G.append((*t, *[[g(p[j] for p in t) for j in range(3)] for g in (min, max)]))
        for b in w["boxes"]: bad += [f"{w['node']}: something stands in a stand's way down, x {b[0]:.2f}..{b[1]:.2f}: {hit}" for hit in [blocked(b, [p for t in G for p in t[:3]], G)] if hit]
        for x, z in w["bores"]:
            if any(ray(Vector((x+math.cos(k*math.pi/8)*w["r"]*.99, w["y"][1], z+math.sin(k*math.pi/8)*w["r"]*.99)), Vector((0, -1, 0)), w["y"][1]-w["y"][0], G) is not None for k in range(16)): bad.append(f"{w['node']}: the ram's way at x {x:+.3f}, z {z:+.3f}, radius {w['r']}, is not open")
    for x, z in s.get("rods", {}).get("at", []):
        for y in s["rods"]["y"]:
            r, far = s["rods"]["r"], .03; got = [ray(Vector((x+c*(r+far), y, z+q*(r+far))), Vector((-c, 0, -q)), r+far, T) for c, q in ((math.cos(k*math.pi/4+.1), math.sin(k*math.pi/4+.1)) for k in range(8))]
            if any(t is None or abs(far-t) > .0007 for t in got): bad.append(f"the ram at x {x:+.3f}, z {z:+.3f} has not radius {r} at height {y}"); break
    for b in s.get("empty", []):
        hit = blocked(b, [p for p, _ in P], T)
        if hit: bad.append(f"something stands in the way kept free, x {b[0]:.2f}..{b[1]:.2f}, z {b[4]:.2f}..{b[5]:.2f}: {hit}")
    FAULTS.extend(bad)
    if not QUIET: print(f"{'FAIL' if bad else 'PASS'} {name}: {tris} of {s['tris']} triangles, {sum(len(o.solids) for o in nodes)} solids"); [print("  NO", b) for b in bad[:14]]
    if not QUIET and MODE == "build" and not bad and tris < .45*s["tris"]: print(f"  thin: {tris} triangles is less than half of what {name} may use; the brief lists more detail")

import importlib.util
_find = importlib.util.module_from_spec; kit = None
def patched(spec):
    """Whatever module of build.py's loads the kit gets it with these stand-ins in place."""
    m = _find(spec)
    if str(spec.origin).endswith("rig-kit/build.py"):
        run = spec.loader.exec_module
        def ex(mod):
            global kit
            run(mod); kit = mod; mod.Part.loft, mod.Part.mesh, mod.obj, mod.export, mod.reset = loft, mesh, node, export, NODES.clear
        spec.loader.exec_module = ex
    return m
importlib.util.module_from_spec = patched
def end(bad=0):
    print("ALL PASS" if not FAULTS and not bad else f"{len(FAULTS)+bad} FAULTS"); sys.exit(bool(FAULTS or bad))

# --- plain blocks, and the faults planted in them ----------------------------------------------
def blocks(fault=""):
    """Both models as plain bevelled blocks that keep every size of the spec; `fault` spoils one thing."""
    f, Part, X, Y = fault.__eq__, kit.Part, .787, (0, 1, 0); g = Part(); Z = (-.24, .24)
    for a, b in zip((-3.43, -2.88, -2.33, -1.78, -1.23, -.60), (-2.88, -2.33, -1.78, -1.23, -.60, -.10)):
        g.span("deck", (-.1, -.026, a), (.1, .004, b), 0 if f("a cover plate as a sharp box") else .003)
    g.span("deck", (-.637, -.026, -.1), (.637, .004, .1), .003); g.span("deep_slate", (-.112, .003, -.945), (.112, .010, -.655), .002)
    for s in (-1, 1): g.prism("slate", [(-.945, .009), (-.655, .009), (-.655, .048), (-.945, .034)], "x", s*.108-.004, s*.108+.004)
    g.rod("steel", (-.113, .02, -.925), (.113, .02, -.925), .005, 10); stands = {}
    for s, n in ((-1, "L"), (1, "R")):
        x = s*X; B = lambda q, m, a, b, c, d, e, h, bev=.003: q.span(m, (x+a, c, e), (x+b, d, h), bev); top = -.265 if f("a guide plate too high") else -.28
        for i in (-1, 1):
            if not (f("a curb with a side left out") and i > 0): B(g, "yellow", *sorted((i*.11, i*.15)), -.02, .003, -.40, .40)
            B(g, "yellow", -.15, .15, -.02, .003, *sorted((i*.36, i*.40))); B(g, "steel", *sorted((i*.109, i*.12)), -.02, .001, -.37, .37, 0); B(g, "slate", *sorted((i*.11, i*.122)), -.30, -.016, -.372, .372, 0); B(g, "slate", -.111, .111, -.30, -.016, *sorted((i*.36, i*.372)), 0)
        B(g, "deep_slate", -.115, .115, -.30, top, -.365, .365, 0)
        if f("a shutter across the shaft") and s > 0: B(g, "deep_slate", -.11, .11, -.01, .001, -.36, .36)
        for z in Z:
            bore = .044 if f("a gland too tight for its ram") and s > 0 else .0505
            for m, a, b, r in (("steel", -.281, -.266, .086), ("yellow", -.267, -.248, .064), ("rubber", -.249, -.232 if not f("a wiper too high") else -.20, .068)): g.ring_solid(m, (x, a, z), Y, [(0, r), (b-a, r)], bore, 32)
        q = Part(); dx = .004 if f("a stand 4 mm aside") and s > 0 else 0; C = lambda m, a, b, c, d, e, h, bev=.003: q.span(m, (a, c, e), (b, d, h), bev)
        for z in Z:
            q.rod("steel", (0, -.32, z), (0, .67, z), .044 if f("thin rams") else .05, 32); q.lathe("yellow", (0, .632, z), Y, [(0, .06), (.017, .06), (.017, .08), (.033, .08)], 24)
        for a, b in ((.664, .684), (.806, .826)): C("yellow", -.098, .098, a, b, -.348, .348)
        for i in (-1, 1):
            C("yellow", *sorted((i*.058, i*.070)), .683, .807, -.34, .34, .002); C("yellow", *sorted((i*.088, i*.098)), .825, .842, -.348, .348, .002); C("yellow", -.098, .098, .825, .842, *sorted((i*.338, i*.348)), .002)
        if f("a plate between the rams"): C("yellow", -.09, .09, .3, .68, -.01, .01)
        if f("a bolt head in the strap's way"): q.hexa("steel", (.098, .75, 0), (1, 0, 0), .012, .012)
        if f("a rail to the other stand") and s < 0: C("yellow", 0, .8, .70, .73, -.02, .02)
        stands[n] = o = kit.obj("Stand_"+n, q, at=(x+dx, 0, 0)); q = Part(); q.span("rubber" if not f("a colour nobody knows") else "red", (-.086, 0, -.336), (.086, .025 if not f("a pad 3 mm low") else .022, .336), .004)
        loose = f("a pad on no stand") and s > 0; at = (x, .825, 0) if loose else (0, .825, 0)
        if not (f("a pad left out") and s > 0): kit.obj("Pad_"+n, q, at=at, parent=None if loose else o)
        kit.obj("Seat_"+n, None, at=(0, .85, 0), parent=o)
    if f("a post beside the stands"): g.span("slate", (-.05, 0, -.05), (.05, .09, .05), .003)
    kit.obj("Ground", g); q = Part()
    with q.frame(kit.rot((1, 0, 0), -5 if not f("a pedal lying flat") else 0)): q.span("yellow", (-.098, -.003, -.012), (.098, .003, .255), .001)
    kit.obj("Pedal", q, at=(0, .02, -.925))
    kit.export("chest_stands"); p = Part(); L = lambda *a: p.lathe("steel", (0, 0, 0), Y, a, 32)
    head = .016 if f("a head of 32") else .015; h = .010 if f("a head 10 high") else .008
    L((0, head-.002), (.002, head), (h, head)); L((h-.001, .009), (.031, .009)); L((.030, .028), (.036, .028)); L((.035, .009), (.11, .009))
    if f("a thread on the shank"): [p.ring_solid("steel", (0, y/1000, 0), Y, [(0, .010), (.001, .010)], .008, 12) for y in range(12, 28, 3)]
    p.lathe("yellow", (0, .11, -.06), (0, 0, 1), [(0, .009), (.004, .013), (.03, .0115), (.05, .013), (.07, .013), (.09, .0115), (.116, .013), (.12, .009)], 24); kit.obj("Stud", p)
    q = Part(); q.ring_solid("steel", (0, 0, 0), Y, [(0, .031), (.034, .031)], .016 if not f("a bore of 30") else .015, 32); q.lathe("steel", (0, 0, 0), Y, [(0, .017), (.003, .017)], 32); kit.obj("Socket", q, at=(.12, 0, 0)); kit.export("test_stud")
PLANTED = ("a stand 4 mm aside", "a cover plate as a sharp box", "a plate between the rams", "a bolt head in the strap's way", "a rail to the other stand", "a colour nobody knows", "a pad 3 mm low", "a pad left out", "a pad on no stand", "thin rams",
           "a guide plate too high", "a wiper too high", "a gland too tight for its ram", "a shutter across the shaft", "a curb with a side left out", "a post beside the stands", "a pedal lying flat",
           "a head of 32", "a head 10 high", "a thread on the shank", "a bore of 30")

# --- the place in the hall ----------------------------------------------------------------------
def boxes(rig, part): return json.loads((DIR.parent/rig/"spec.json").read_text())["parts"][part]["space"]
def shift(bs, at, turn=False): return [[b[0]+at[0], b[1]+at[0], b[2]+at[1], b[3]+at[1], b[4]+at[2], b[5]+at[2]] for b in bs]
def gap(a, b, band=(.05, 9)):
    """Plan distance of two boxes that share some height, both cut to `band`."""
    lo, hi = max(a[2], b[2], band[0]), min(a[3], b[3], band[1])
    return 99 if hi <= lo else math.hypot(max(a[0]-b[1], b[0]-a[1], 0), max(a[4]-b[5], b[4]-a[5], 0))
def tightest(A, B, tall=False):
    if tall: A, B = ([[*b[:2], -9, 9, *b[4:]] for b in Q if b[3] > .05 and b[2] < 1.8] for Q in (A, B))
    return min((gap(a, b) for a in A for b in B), default=99)
def place(at, loud=True, fit=False):
    """The stands at `at` in the lift's frame. Returns the faults."""
    bad = []; lift = json.loads((DIR.parent/"chest-lift/spec.json").read_text()); own = [b for b in ALL["solids"]]; L = lambda bs: shift(bs, at)
    def rule(what, got, need):
        ok = got >= need-1e-9; bad.extend([] if ok else [f"{what}: {got:.2f}, needs {need:.2f}"]); loud and print(f"{'PASS' if ok else 'FAIL'} {what}: {got:.2f} m, needs {need:.2f}")
    cover = L([min(SPEC["chest_stands"]["space"], key=lambda b: b[4])]); curb = max(b[5] for b in lift["parts"]["lift_pit"]["space"])
    if fit: cover = [[*b[:4], curb, b[5]] for b in cover]              # a planted place gets a cover of its own length, so that only its real fault counts
    rule("cover's end against the outer edge of the pit's curb, off by", -abs(cover[0][4]-curb), -.002); rule("cover keeps to the curb's straight part", 1.65-max(abs(v) for v in cover[0][:2]), .05)
    moving = {n: lift["parts"][n]["space"] for n in ("lift_head", "lift_plate")}; ways = [(n, [0, lift["poses"]["down"][n][1]+k/20*(lift["poses"]["up"][n][1]-lift["poses"]["down"][n][1]), 0]) for n in moving for k in range(21)]
    fixed = [b for n in ("lift_ground", "lift_power", "lift_boom") for b in shift(lift["parts"][n]["space"], lift["poses"]["up"][n][:3])]
    hoist = boxes("chest-hoist", "hoist_base")+shift(boxes("chest-hoist", "hoist_mast"), (0, 1.175/2, 0)); carriage = lambda y: shift(boxes("chest-hoist", "hoist_carriage"), (0, y, 0)); hook = 1.55; man = [-.26, .26, 0, 1.8, .85, 1.37]     # the player, 0.52 thick, half a metre behind the bar
    # what stands about, in the hall's own numbers less the lift's place (-7.40, 10.40)
    hall = {"orientation wreck": [[-9.83, -9.50, 0, 1.75, 16.20, 16.43], [-12.43, -11.07, 0, 1.75, 16.66, 17.97]], "orientation stair": [[-13.73, -11.77, 0, 5, 8.78, 16.56]], "module bay's gallery": [[-2.05, 0, 0, 1.2, 13.09, 14.11]]}; hall = {k: shift(v, (7.40, 0, -10.40)) for k, v in hall.items()}
    for load in (None, "beam", "bands", "rail"):
        me = L(own+(ALL["loads"][load] if load else [])); t = load or "empty"
        rule(f"{t}: to the lift through its whole travel", min(tightest(me, shift(moving[n], w), True) for n, w in ways), .75); rule(f"{t}: to the finished chest's shadow", min(b[4] for b in me if b[3] > .05)-1.50, .75); rule(f"{t}: to the lift's power pack and stops", tightest(me, fixed, True), .75)
        for k, v in hall.items(): rule(f"{t}: walk to the {k}", tightest(me, v, True), .75)
        rule(f"{t}: trolley, 0.70 wide with 0.15 either side, past the east end", (-2.05+7.40)-max(b[1] for b in me), 1.0); rule(f"{t}: trolley past the west end", min(b[0] for b in me)-(-11.77+7.40), 1.0); rule(f"{t}: stays inside the stores zone", 15.80-10.40-max(b[5] for b in me), 0)
        rule(f"{t}: under the crane's leg road, 3.0 high", 3.0-max(b[3] for b in me), 1.0)
        # the hoist at the chest from behind, as far out as any page asks for: the backpack rails, hook at 1.59
        back = [0, 0, 1.59+hook]; rule(f"{t}: hoist and player at the chest's back", min(b[4] for b in me if b[3] > .05)-(back[2]+man[5]), 0)
    work = {"neck pad": ("beam", 0, -.15, (1.55, 2.10)), "left block": ("beam", -1.545, 0, (1.60, 1.70)), "left block, 0.30 out": ("beam", -1.845, 0, (1.60, 1.70)), "right block": ("beam", 1.545, 0, (1.60, 1.70)), "right block, 0.30 out": ("beam", 1.845, 0, (1.60, 1.70)), "left rail half": ("rail", -.787, 0, (1.10, 1.60)), "right rail half": ("rail", .787, 0, (1.10, 1.60))}
    for k, (load, x, z, ys) in work.items():
        o = [at[0]+x, 0, at[2]+z+hook]; me = L(own+ALL["loads"][load]); base = shift(hoist, o); rule(f"hoist at the {k}: its chassis and mast to stands and load", tightest(me, base), .25)
        arm = [b for y in ys for b in shift(carriage(y), o)]; rule(f"hoist at the {k}: its arm over the load", min((b[2] for b in arm if b[4] < at[2]+.3), default=9)-max(b[3] for b in me), .04); rule(f"hoist at the {k}: hook within its travel", min(ys[0]-.40, 2.75-ys[1]), 0)
        rule(f"hoist at the {k}: hoist and player to what stands about", min(tightest(base+shift([man], o), v) for v in hall.values()), .10)
    return bad

if MODE == "place":
    FAULTS += place(ALL["place"]["at"]); print("planted places:")
    for what, (at, why) in {"at the pit's edge": ((.3, 0, 2.2), "chest's back"), "where the hoist stands at the chest's back": ((.3, 0, 3.6), "chest's back"), "the left block's hoist in the wreck": ((0, 0, 5.0), "left block, 0.30 out"), "out in the walkway": ((.3, 0, 5.45), "stores zone"), "too far east for the curb": ((1.6, 0, 5.0), "straight part")}.items():
        got = [g for g in place(at, False, True) if why in g]; print(f"{'refused' if got else 'NOT REFUSED'}: {what}: {got[0] if got else ''}"); got or FAULTS.append(what)
    end()
if MODE != "build":
    s = importlib.util.spec_from_file_location("rig_kit", DIR.parents[1]/"rig-kit/build.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    if MODE == "blocks": blocks(); end()
    QUIET.append(1); missed = 0
    for w in PLANTED:
        FAULTS.clear(); blocks(w); print(f"{'refused' if FAULTS else 'NOT REFUSED'}: {w}: {FAULTS[0] if FAULTS else ''}"[:210]); missed += not FAULTS
    FAULTS.clear(); blocks(); print("the sound blocks:", "pass" if not FAULTS else FAULTS[0]); missed += bool(FAULTS); FAULTS.clear(); end(missed)
src = DIR/"build.py"; sys.argv = [str(src)]; exec(compile(src.read_text(), str(src), "exec"), {"__file__": str(src), "__name__": "__main__"})
miss = [] if ONLY else [n for n in SPEC if n not in SEEN]; [print(f"FAIL {n}: never exported") for n in miss]
end(len(miss))
