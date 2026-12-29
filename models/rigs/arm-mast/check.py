"""Hold the arm mast's GLBs against spec.json, then move them against each other and the robot's arm.

    blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check.py -- NAME [NAME ...]

NAME is a model in spec.json, `motion`, or `all` (every model built, then motion). `--dir DIR` reads the GLBs from
another folder. Everything here is in mast metres (x, f, h); a GLB's (X, Y, Z) is (x, h, -f).
"""
import json, math, struct, sys, types
from pathlib import Path
import numpy as np
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.dont_write_bytecode = True
SPEC = json.loads((HERE/"spec.json").read_text()); OUT = HERE/"output"; KIT = ROOT/"models/rig-kit/output"
AX = {"x": 0, "f": 1, "h": 2}
C = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); C3 = C[:3, :3]     # GLB (X, Y, Z) -> (x, f, h)
HASP, LOCK = 200, .130                                          # the jaws' lock, open: the hasp folded back in degrees, its pin drawn in metres


def fmt(p): return "(x %.3f, f %.3f, h %.3f)" % tuple(p)
def seq(v): return v if isinstance(v, list) else [v["from"]+v["step"]*i for i in range(v["n"])]
def move(x, f, h): m = np.eye(4); m[:3, 3] = (x, f, h); return m
def apply(m, t): return t @ m[:3, :3].T + m[:3, 3]
def inverse(m): r = np.eye(4); r[:3, :3] = m[:3, :3].T; r[:3, 3] = -m[:3, :3].T @ m[:3, 3]; return r
def bvh(t): return BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t)*3).reshape(-1, 3).tolist(), all_triangles=True)


def turn(axis, deg):
    """Right-handed about x, f or h (in a GLB's own coordinates "x" is its X)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); i, j = {"x": (1, 2), "f": (2, 0), "h": (0, 1)}[axis]
    m = np.eye(4); m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m


# --- reading a GLB ------------------------------------------------------------------------------
class Glb:
    def __init__(self, path):
        raw = path.read_bytes(); self.kb = len(raw)/1024
        size = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20+size]); data = raw[28+size:]

        def read(i):
            a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]
            kind = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
            wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; one = np.dtype(kind).itemsize*wide
            step = v.get("byteStride", one); start = v.get("byteOffset", 0)+a.get("byteOffset", 0)
            buf = np.frombuffer(data, np.uint8, count=step*(a["count"]-1)+one, offset=start)
            return buf[np.arange(a["count"])[:, None]*step+np.arange(one)].view(kind).reshape(a["count"], wide)

        self.materials = [m.get("name", "") for m in j.get("materials", [])]
        self.textured = bool(j.get("textures") or j.get("images"))
        meshes = []
        for m in j.get("meshes", []):
            tris, mats = [], []
            for p in m["primitives"]:
                pos = read(p["attributes"]["POSITION"]).astype(float)
                idx = read(p["indices"]).ravel().astype(int) if "indices" in p else np.arange(len(pos))
                t = pos[idx].reshape(-1, 3, 3); tris.append(t)
                mats += [self.materials[p["material"]] if "material" in p else ""]*len(t)
            meshes.append((np.concatenate(tris), np.array(mats, object)))

        def local(n):
            if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
            x, y, z, w = n.get("rotation", (0, 0, 0, 1)); m = np.eye(4)
            m[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                                  [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]) @ np.diag(n.get("scale", (1, 1, 1)))
            m[:3, 3] = n.get("translation", (0, 0, 0)); return m

        nodes = j["nodes"]; up = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
        world = lambda i: (world(up[i]) if i in up else np.eye(4)) @ local(nodes[i])
        self.nodes, self.twice = {}, []
        for i, n in enumerate(nodes):
            name = n.get("name", f"node{i}")
            if name in self.nodes: self.twice.append(name)
            tris, mats = meshes[n["mesh"]] if "mesh" in n else (None, None)
            self.nodes[name] = types.SimpleNamespace(parent=nodes[up[i]].get("name") if i in up else None, mesh=n.get("mesh"),
                                                     local=local(n), world=world(i), tris=tris, mats=mats)

    def design(self, name):
        """A node's rest matrix in the model's own (x, f, h)."""
        return C @ self.nodes[name].world @ C.T


# --- geometry -----------------------------------------------------------------------------------
def tri_box(t, lo, hi):
    """Indices of the triangles that really cut the box (separating axes)."""
    if not len(t): return np.zeros(0, int)
    c, e = (lo+hi)/2, (hi-lo)/2
    idx = np.nonzero(np.all((t.min(1) <= hi) & (t.max(1) >= lo), axis=1))[0]
    v = t[idx]-c; edges = np.stack((v[:, 1]-v[:, 0], v[:, 2]-v[:, 1], v[:, 0]-v[:, 2]), 1)
    n = np.cross(edges[:, 0], edges[:, 1]); keep = np.abs(np.einsum("ij,ij->i", n, v[:, 0])) <= np.abs(n) @ e
    for i in range(3):
        for a in range(3):
            axis = np.cross(np.eye(3)[a], edges[:, i]); p = np.einsum("ij,ikj->ik", axis, v); r = np.abs(axis) @ e
            keep &= (p.min(1) <= r) & (p.max(1) >= -r)
    return idx[keep]


def clip(poly, axis, bound, keep_below):
    out = []
    for p, q in zip(poly, poly[1:]+poly[:1]):
        a, b = [(bound-v[axis]) if keep_below else (v[axis]-bound) for v in (p, q)]
        if a >= 0: out.append(p)
        if (a < 0) != (b < 0): out.append(p+(q-p)*(a/(a-b)))
    return out


def clip_box(tri, lo, hi):
    poly = list(tri)
    for a in range(3):
        for bound, below in ((lo[a], False), (hi[a], True)):
            if poly: poly = clip(poly, a, bound, below)
    return poly


def flat_dist(q):
    """From the origin to a convex polygon in two dimensions."""
    q = np.array(q); nx = np.roll(q, -1, 0); e = nx-q; cr = q[:, 0]*nx[:, 1]-q[:, 1]*nx[:, 0]
    if (cr > 1e-12).all() or (cr < -1e-12).all(): return 0.
    s = np.clip(-(q*e).sum(1)/np.maximum((e*e).sum(1), 1e-18), 0, 1)
    return float(np.linalg.norm(q+e*s[:, None], axis=1).min())


def near_round(t, axis, at, r, rng):
    """(distance, piece) for every triangle that comes within r of an axis-parallel line between rng."""
    a = AX[axis]; u, v = [i for i in range(3) if i != a]
    lo, hi = np.array(at, float)-r, np.array(at, float)+r; lo[a], hi[a] = rng
    out = []
    for i in tri_box(t, lo, hi):
        poly = clip(clip(list(t[i]), a, lo[a], False), a, hi[a], True) if t[i][:, a].min() < lo[a] or t[i][:, a].max() > hi[a] else list(t[i])
        if poly:
            d = flat_dist([(p[u]-at[u], p[v]-at[v]) for p in poly])
            if d < r: out.append((d, poly))
    return out


def near_ball(t, c, r, below=None):
    """(distance, point) of the closest place nearer than r to c, or None."""
    c = np.array(c, float); gap = np.maximum(np.maximum(t.min(1)-c, c-t.max(1)), 0); best = None; cv = Vector(c)
    for i in np.nonzero(np.linalg.norm(gap, axis=1) < r)[0]:
        poly = list(t[i])
        if below is not None: poly = clip(poly, 2, below, True)
        for k in range(1, len(poly)-1):
            q = geometry.closest_point_on_tri(cv, Vector(poly[0]), Vector(poly[k]), Vector(poly[k+1])); d = (q-cv).length
            if d < r and (best is None or d < best[0]): best = (d, q)
    return best


class Solid:
    def __init__(self, t, v):
        self.t, self.v = t, v; self.lo, self.hi = v.min(0), v.max(0); self._bvh = None
        d = t-v.mean(0); self.vol = np.einsum("ij,ij->i", d[:, 0], np.cross(d[:, 1], d[:, 2])).sum()/6

    @property
    def bvh(self):
        if self._bvh is None: self._bvh = bvh(self.t)
        return self._bvh

    def holds(self, p):
        if np.any(p < self.lo) or np.any(p > self.hi): return False
        o, d, n = Vector(p), Vector((.5377, .6291, .5611)).normalized(), 0
        while n < 200:
            hit = self.bvh.ray_cast(o, d)[0]
            if hit is None: break
            n += 1; o = hit+d*2e-6
        return n % 2 == 1


def finder(n):
    up = list(range(n))

    def root(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    return up, root


def solids(t):
    """A mesh's closed solids (welded at 0.01 mm), and its open edges' middles."""
    flat = t.reshape(-1, 3)
    uq, first, inv = np.unique(np.round(flat/1e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    pts = flat[first]; f = inv.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    e = np.concatenate((f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]])); n = len(uq)
    key, ki = np.unique(e.min(1)*n+e.max(1), return_inverse=True)
    wrong = key[np.bincount(ki, weights=np.where(e[:, 0] < e[:, 1], 1, -1)) != 0]
    up, root = finder(len(f)); order = np.argsort(ki, kind="stable"); tri = (order % len(f)).tolist(); group = ki[order].tolist()
    for i in range(1, len(tri)):
        if group[i] == group[i-1]: up[root(tri[i])] = root(tri[i-1])
    groups = {}
    for i in range(len(f)): groups.setdefault(root(i), []).append(i)
    out = [Solid(pts[f[g]], pts[np.unique(f[g])]) for g in groups.values()]
    return out, [(pts[k//n]+pts[k % n])/2 for k in wrong]


def touching(a, b):
    if np.any(a.lo > b.hi+.0015) or np.any(b.lo > a.hi+.0015): return False
    if a.bvh.overlap(b.bvh): return True
    for s, o in ((a, b), (b, a)):
        near = s.v[np.all((s.v >= o.lo-.0015) & (s.v <= o.hi+.0015), axis=1)]
        if any(o.bvh.find_nearest(p, .0015)[0] is not None for p in near.tolist()): return True
    return a.holds(b.v[0]) or b.holds(a.v[0])


def floating(sol, stands):
    """The groups of solids that hang on nothing: not joined to the largest group and (if `stands`) not on the floor."""
    up, root = finder(len(sol)); order = sorted(range(len(sol)), key=lambda i: sol[i].lo[0])
    for k, i in enumerate(order):
        for j in order[k+1:]:
            if sol[j].lo[0] > sol[i].hi[0]+.0015: break
            if root(i) != root(j) and touching(sol[i], sol[j]): up[root(i)] = root(j)
    groups = {}
    for i in range(len(sol)): groups.setdefault(root(i), []).append(sol[i])
    box = lambda g: (np.min([s.lo for s in g], 0), np.max([s.hi for s in g], 0))
    gs = sorted(groups.values(), key=lambda g: -np.linalg.norm(box(g)[1]-box(g)[0]))
    return [(len(g), *box(g)) for g in gs[1:] if not (stands and box(g)[0][2] <= .025)]


def square_edges(sol):
    """Outer edges left square: [(metres, middle)]. Counted from .06 long between two faces both wider than .025, if nothing covers them."""
    out = []; box = np.array([(*s.lo, *s.hi) for s in sol])
    for s in sol:
        if np.linalg.norm(s.hi-s.lo) < .06: continue
        uq, inv = np.unique(np.round(s.t.reshape(-1, 3)/1e-5).astype(np.int64), axis=0, return_inverse=True); f = inv.reshape(-1, 3); pts = uq*1e-5
        n = np.cross(s.t[:, 1]-s.t[:, 0], s.t[:, 2]-s.t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
        d = np.einsum("ij,ij->i", n, s.t[:, 0]); plane = [(*k, int(round(v/.0005))) for k, v in zip(np.round(n*50).astype(int).tolist(), d)]
        e = np.concatenate((f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]])); tri = np.tile(np.arange(len(f)), 3)
        order = np.lexsort((e.max(1), e.min(1))); lo, hi = e.min(1)[order], e.max(1)[order]; tri = tri[order]; lines = {}
        for k in np.nonzero((lo[1:] == lo[:-1]) & (hi[1:] == hi[:-1]))[0]:
            i, j = tri[k], tri[k+1]; a, b = pts[lo[k]], pts[hi[k]]
            if n[i] @ n[j] > .5 or (s.t[j].mean(0)-a) @ n[i] > -1e-6: continue
            lines.setdefault(tuple(sorted((plane[i], plane[j]))), []).append((a, b, i, j))
        for parts in lines.values():
            long = sum(np.linalg.norm(b-a) for a, b, _, _ in parts)
            if long < .06: continue
            a, b, i, j = max(parts, key=lambda q: np.linalg.norm(q[1]-q[0])); way = (b-a)/np.linalg.norm(b-a)
            wide = min(np.ptp(s.v[np.abs(s.v @ n[k]-d[k]) < .0005] @ np.cross(n[k], way)) for k in (i, j))
            if wide < .0252: continue
            o = n[i]+n[j]; o /= np.linalg.norm(o); bare = 0
            for q in (.1, .3, .5, .7, .9):
                p = a+(b-a)*q+o*.004; near = np.nonzero(np.all((box[:, :3] <= p) & (box[:, 3:] >= p), axis=1))[0]
                bare += not (o[2] < -.5 and p[2] < .06) and not any(sol[k].holds(p) for k in near)
            if bare > 2: out.append((long, (a+b)/2))
    return sorted(out, key=lambda q: -q[0])


def shared_area(a, b):
    """Area and middle of the overlap of two triangles in a plane."""
    def cross(o, p, q): return (p[0]-o[0])*(q[1]-o[1])-(p[1]-o[1])*(q[0]-o[0])
    if cross(*a) < 0: a = a[::-1]
    poly = list(b)
    for i in range(3):
        o, p = a[i], a[(i+1) % 3]; out = []
        for k in range(len(poly)):
            q, r = poly[k-1], poly[k]; s, t = cross(o, p, q), cross(o, p, r)
            if t >= 0:
                if s < 0: out.append(q+(r-q)*(s/(s-t)))
                out.append(r)
            elif s >= 0: out.append(q+(r-q)*(s/(s-t)))
        poly = out
        if len(poly) < 3: return 0, None
    q = np.array(poly); nx = np.roll(q, -1, 0)
    return abs((q[:, 0]*nx[:, 1]-nx[:, 0]*q[:, 1]).sum())/2, q.mean(0)


def one_plane(t, mats, sol):
    """Faces of two materials lying in one plane, both facing out, where they can be seen: {(mat, mat): [places]}."""
    n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); size = np.linalg.norm(n, axis=1); n /= np.maximum(size, 1e-12)[:, None]
    d = np.einsum("ij,ij->i", n, t[:, 0]); buckets = {}
    for i in np.nonzero(size > 2e-6)[0]:
        buckets.setdefault((tuple(np.round(n[i]*100).astype(int)), int(math.floor(d[i]/.001))), []).append(i)
    found = {}
    for (nk, dk), ids in buckets.items():
        cand = ids+buckets.get((nk, dk+1), [])
        if len(set(mats[cand])) < 2: continue
        nn = n[ids[0]]; u = np.cross(nn, (1., 0, 0) if abs(nn[0]) < .9 else (0, 1., 0)); u /= np.linalg.norm(u); v = np.cross(nn, u)
        p = np.stack((t[cand] @ u, t[cand] @ v), 2); lo, hi = p.min(1), p.max(1); order = np.argsort(lo[:, 0]); first = len(ids)
        for k, a in enumerate(order):
            for b in order[k+1:]:
                if lo[b, 0] >= hi[a, 0]-.001: break
                i, j = cand[a], cand[b]
                if mats[i] == mats[j] or (a >= first and b >= first) or lo[b, 1] >= hi[a, 1]-.001 or lo[a, 1] >= hi[b, 1]-.001: continue
                if n[i] @ n[j] < .9999 or np.abs(t[j] @ n[i]-d[i]).max() >= .0005: continue
                area, mid = shared_area(p[a], p[b])
                if area < 2e-5: continue
                key = tuple(sorted((mats[i], mats[j])))
                if len(found.get(key, [])) >= 40: continue
                at = u*mid[0]+v*mid[1]+n[i]*d[i]
                if not any(s.holds(at+n[i]*.0007) for s in sol): found.setdefault(key, []).append(at)
    return found


# --- one model ----------------------------------------------------------------------------------
class Model:
    def __init__(self, P, M): self.P, self.M, self.trees = P, M, {}

    def pick(self, node=None, mats=None):
        names = [node] if node else list(self.P)
        t = np.concatenate([self.P[n] for n in names if n in self.P] or [np.zeros((0, 3, 3))])
        m = np.concatenate([self.M[n] for n in names if n in self.M] or [np.zeros(0, object)])
        keep = np.isin(m, mats) if mats else np.ones(len(m), bool)
        return t[keep], m[keep]

    def tree(self, node=None, mats=None):
        key = (node, tuple(mats or ()))
        if key not in self.trees: t, m = self.pick(node, mats); self.trees[key] = (bvh(t) if len(t) else None, m)
        return self.trees[key]

    def ray(self, o, d, node=None):
        tree, m = self.tree(node)
        hit = tree.ray_cast(Vector(o), Vector(d)) if tree else (None,)
        return None if hit[0] is None else (hit[3], m[hit[2]])


def unit(i, sign=1.):
    d = [0., 0., 0.]; d[i] = sign; return d


def look(c, m, bad):
    """One exact face or height of the spec."""
    k, what, node, tol = c["k"], c.get("what"), c.get("node"), c.get("tol", .0015)
    say = lambda text: bad(f"{what}: {text}")
    if k == "grid":
        a, s = AX[c["dir"][1]], 1 if c["dir"][0] == "+" else -1; u, v = [i for i in range(3) if i != a]
        good, total, proud, miss = 0, 0, [], None
        for p in seq(c["a"]):
            for q in seq(c["b"]):
                o = [0., 0., 0.]; o[a], o[u], o[v] = c["from"], p, q; hit = m.ray(o, unit(a, s), node); total += 1
                at = None if hit is None else o[a]+s*hit[0]
                if at is not None and abs(at-c["at"]) <= tol and c.get("mat", hit[1]) == hit[1]: good += 1; continue
                if miss is None: miss = (o, at, hit)
                if at is not None and s*(at-c["at"]) < -tol and c.get("proud", True): proud.append((o, at))
        ax = c["dir"][1]
        if proud:
            o, at = proud[0]; o[a] = at; say(f"{len(proud)} of {total} rays stop short of {ax} {c['at']}, first at {fmt(o)}")
        elif good < c["share"]*total:
            o, at, hit = miss
            say(f"only {good} of {total} rays meet it at {ax} {c['at']}; one from {fmt(o)} meets "+("nothing" if at is None else f"{ax} {at:.4f} ({hit[1]})"))
    elif k == "notches":
        half = c["high"]/2; wrong = []; total = 0
        for x in c["x"]:
            for i in range(c["n"]):
                mid = c["first"]+c["step"]*i
                for off, want in ((0, c["floor"]), (half-.003, c["floor"]), (.003-half, c["floor"]), (half+.0035, c["face"]), (-half-.0035, c["face"])):
                    hit = m.ray((x, c["from"], mid+off), (0, -1, 0), node); at = None if hit is None else c["from"]-hit[0]; total += 1
                    if at is None or abs(at-want) > tol: wrong.append((x, mid, mid+off, at, want))
        if wrong:
            x, mid, h, at, want = wrong[0]
            say(f"{len(wrong)} of {total} probes wrong; notch at h {mid:.2f}, x {x}: at h {h:.3f} front is f {'open' if at is None else round(at, 4)}, not {want}")
    elif k in ("radial", "ball"):
        ok, total, got = 0, 0, None; mat = c.get("mat")
        if k == "ball":
            probes = [[(e, a, c["centre"], (math.cos(math.radians(e))*math.cos(math.radians(a)), math.cos(math.radians(e))*math.sin(math.radians(a)), math.sin(math.radians(e))))] for e in c["elev"] for a in seq(c["deg"])]
        else:
            a = AX[c["axis"]]; u, v = {"x": (1, 2), "h": (0, 1), "f": (0, 2)}[c["axis"]]; probes = []
            for deg in seq(c["deg"]):
                d = [0., 0., 0.]; d[u], d[v] = math.cos(math.radians(deg)), math.sin(math.radians(deg))
                probes.append([(al, deg, [al if i == a else c["centre"][i] for i in range(3)], d) for al in c["along"]])
        for tries in probes:
            total += 1
            for al, deg, centre, d in tries:
                far = c.get("inward")
                o = [centre[i]+d[i]*(far or 0) for i in range(3)]
                hit = m.ray(o, [-x for x in d] if far else d, node)
                r = None if hit is None else far-hit[0] if far else hit[0]
                if r is not None and c["r"][0] <= r <= c["r"][1] and (not mat or hit[1] == mat): ok += 1; break
                got = got or (al, deg, r, hit and hit[1])
        if ok < c["share"]*total-1e-9:
            al, deg, r, name = got
            say(f"{ok} of {total} directions right; at {'elevation' if k == 'ball' else c['axis']} {al:.3f}, {deg:.0f} deg: r {'open' if r is None else f'{r:.4f} ({name})'}, want {c['r'][0]}..{c['r'][1]}{' '+mat if mat else ''}")
    elif k == "gap":
        d = unit(AX[c["dir"][1]], 1 if c["dir"][0] == "+" else -1); origins = [list(c["from"])]
        for key in "xfh":
            if key in c: origins = [o[:AX[key]]+[val]+o[AX[key]+1:] for o in origins for val in c[key]]
        got = []
        for o in origins:
            hit = m.ray(o, d, node)
            if hit and c["dist"][0] <= hit[0] <= c["dist"][1] and c.get("mat", hit[1]) == hit[1]: return
            got.append("open" if hit is None else f"{hit[0]:.4f} ({hit[1]})")
        say(f"from {fmt(origins[0])} along {c['dir']} meets {got[0]}, want {c['dist'][0]}..{c['dist'][1]} {c.get('mat', '')}")
    elif k == "plane":
        at, n, u, v = [np.array(c[key], float) for key in ("at", "n", "u", "v")]; good, total, first = 0, 0, None
        for p in c["us"]:
            for q in c["vs"]:
                hit = m.ray(at+n*c["height"]+u*p+v*q, -n, node); total += 1
                if hit and abs(hit[0]-c["height"]) <= tol: good += 1
                elif first is None: first = (at+u*p+v*q, hit)
        if good < c["share"]*total:
            p, hit = first; off = "open" if hit is None else f"{c['height']-hit[0]:+.4f} off"
            say(f"only {good} of {total} rays meet the face; at {fmt(p)} it is {off}")
    elif k in ("reach", "maxr", "width", "mid", "behind"):
        t, _ = m.pick(node, c.get("mats")); V = t.reshape(-1, 3)
        if k == "behind":
            pin = np.array(c["pin"]); d = np.array(c["corner"])-pin; d /= np.linalg.norm(d); nn = np.array((d[1], -d[0]))
            if nn[1] > 0: nn = -nn
            V = V[(V[:, 2] >= c["h"][0]) & (V[:, 2] <= c["h"][1]) & (np.hypot(V[:, 0], V[:, 1]) > c["rmin"]) & (np.hypot(V[:, 0]-pin[0], V[:, 1]-pin[1]) > c["eye"])]
            if len(V):
                s = (V[:, :2]-pin) @ nn; i = s.argmax()
                if s[i] > c["max"]+tol: say(f"reaches {s[i]:.4f} behind, {c['max']} allowed, at {fmt(V[i])}")
            return
        if "box" in c:
            lo, hi = np.array(c["box"][0::2]), np.array(c["box"][1::2]); V = V[np.all((V >= lo) & (V <= hi), axis=1)]
        if k in ("maxr", "width"):
            a = AX[c["axis"]]; u, v = [i for i in range(3) if i != a]; r = np.hypot(V[:, u]-c["centre"][u], V[:, v]-c["centre"][v])
        if k == "width": V = V[r > c["rmin"]]
        if not len(V): say("nothing there to measure"); return
        if k == "reach":
            a = AX[c["axis"]]; i = V[:, a].argmax() if c["side"] == "max" else V[:, a].argmin(); val = V[i, a]
            if "at" in c and abs(val-c["at"]) > tol: say(f"{c['side']} {c['axis']} is {val:.4f}, not {c['at']}, at {fmt(V[i])}")
            if "le" in c and val > c["le"]: say(f"{c['side']} {c['axis']} is {val:.4f}, {c['le']} or less asked")
        elif k == "maxr":
            val = r.max()
            if not c["r"][0] <= val <= c["r"][1]: say(f"largest radius {val:.4f}, want {c['r'][0]}..{c['r'][1]}, at {fmt(V[r.argmax()])}")
        elif k == "width":
            got = (V[:, a].min(), V[:, a].max())
            if max(abs(got[0]-c["ends"][0]), abs(got[1]-c["ends"][1])) > tol: say(f"{c['axis']} {got[0]:.4f}..{got[1]:.4f}, not {c['ends'][0]}..{c['ends'][1]}")
        elif k == "mid":
            val = (V[:, 2].min()+V[:, 2].max())/2
            if abs(val-c["h"]) > .004: say(f"{node} has its middle at h {val:.3f}, not {c['h']}")
    elif k == "has":
        V = m.pick(node, [c["mat"]] if "mat" in c else None)[0].reshape(-1, 3); lo, hi = np.array(c["box"][0::2]), np.array(c["box"][1::2])
        if not np.any(np.all((V >= lo-.0005) & (V <= hi+.0005), axis=1)):
            say(f"no {c.get('mat', 'vertex')} in x {lo[0]}..{hi[0]}, f {lo[1]}..{hi[1]}, h {lo[2]}..{hi[2]}")
    elif k == "near":
        tree, _ = m.tree(node, [c["mat"]] if "mat" in c else None)
        d = tree.find_nearest(Vector(c["at"]))[3] if tree else None
        if d is None or d > c["within"]: say(f"nearest {c.get('mat', '')} is {'absent' if d is None else f'{d:.4f} away'}, {c['within']} allowed")
    elif k == "plates":
        sol = solids(m.pick(node, [c["mat"]])[0])[0] if len(m.pick(node, [c["mat"]])[0]) else []
        n = sum(s.hi[2] <= c["max_h"] and (s.hi[0]-s.lo[0])*(s.hi[1]-s.lo[1]) >= c["min_area"] for s in sol)
        if n < c["n"]: say(f"{n} separate {c['mat']} plates below h {c['max_h']}, {c['n']} or more asked")
    else: say(f"unknown check {k}")


def check_model(name, bad):
    """Returns (triangles, KB)."""
    spec = SPEC["models"][name]; path = OUT/f"{name}.glb"
    if not path.exists(): bad(f"no GLB at {path.parent.name}/{path.name}"); return None
    g = Glb(path)
    for n in sorted(set(g.twice)): bad(f"two nodes are called {n}")
    shares = {}
    for n, s in spec["nodes"].items():
        d = g.nodes.get(n)
        if d is None: bad(f"node {n} is missing"); continue
        W = g.design(n); pos = W[:3, 3]
        if "parent" in s and d.parent != s["parent"]: bad(f"node {n} hangs on {d.parent}, not on {s['parent']}")
        if "at" in s and np.abs(pos-s["at"]).max() > .0015: bad(f"node {n} stands at {fmt(pos)}, not {fmt(s['at'])}")
        if s.get("moving"):
            if d.mesh is None: bad(f"node {n} has no mesh of its own")
            if not np.allclose(d.local[:3, :3], np.eye(3), atol=1e-4): bad(f"node {n} has a rotation or scale at rest")
        if s.get("empty") and d.mesh is not None: bad(f"node {n} should be an empty, it has a mesh")
        for key, col in (("y", 1), ("z", 2)):
            v = C3 @ d.world[:3, col]
            if key in s and np.abs(v-s[key]).max() > .005: bad(f"node {n}: its own {key} points along {fmt(v)}, not {fmt(s[key])}")
        if "share" in s and d.mesh is not None: shares.setdefault(s["share"], {})[n] = d.mesh
    for group in shares.values():
        if len(set(group.values())) > 1: bad(f"{', '.join(group)} must share one mesh, they have {len(set(group.values()))}")
    for n in g.nodes:
        if n not in spec["nodes"]: bad(f"node {n} is not in the brief")

    meshed = {n: d for n, d in g.nodes.items() if d.tris is not None}
    if not meshed: bad("no mesh at all"); return (0, g.kb)
    P = {n: apply(g.design(n), d.tris @ C3.T) for n, d in meshed.items()}; M = {n: d.mats for n, d in meshed.items()}
    used = set(x for m in M.values() for x in m)
    for x in sorted(used):
        if not x: bad("a face has no material")
        elif x not in SPEC["materials"]: bad(f"unknown material {x}")
    for n, colours in M.items():
        if "red" in colours and (name, n) not in {("mast_head", "Lock_Pin"), ("end_seat", "Pin")}:
            bad(f"{n}: red is reserved for a withdrawn locking pin")
    for x in spec.get("mats", []):
        if x not in used: bad(f"material {x} is nowhere on it")
    for n, s in spec["nodes"].items():
        for x in s.get("mats", []):
            if n in M and x not in M[n]: bad(f"{n}: material {x} is nowhere on it")
    if g.textured: bad("it carries textures")
    tris = sum(len(t) for t in P.values()); low, high = spec["tris"]
    if not low <= tris <= high: bad(f"{tris} triangles, {low} to {high} asked")
    if g.kb >= spec["kb"]: bad(f"{g.kb:.1f} KB, under {spec['kb']} asked")

    boxes = [(r[0], np.array(r[1:7], float)) for r in spec["room"]]; filled = [False]*len(boxes)
    own = spec.get("own_room_not_in_the_brief_table", {})
    for n, t in P.items():
        V = t.reshape(-1, 3); out = np.full(len(V), np.inf)
        for i, (_, b) in enumerate(boxes+[("", np.array(o, float)) for o in own.get(n, [])]):
            d = np.maximum(np.maximum(b[0::2]-V, V-b[1::2]), 0).max(1); out = np.minimum(out, d)
            if i < len(boxes) and np.any(d <= .0015): filled[i] = True
        over = out > .0015
        if over.any():
            i = out.argmax(); bad(f"{n}: {len(np.unique(V[over].round(4), axis=0))} points outside its room, worst {out[i]*1000:.1f} mm at {fmt(V[i])}")
    for (what, b), ok in zip(boxes, filled):
        if not ok: bad(f"nothing in the room line '{what}', x {b[0]}..{b[1]}, f {b[2]}..{b[3]}, h {b[4]}..{b[5]}")

    sol = {}
    for n, t in P.items():
        sol[n], holes = solids(t)
        if holes: bad(f"{n}: {len(holes)} open edges, first at {fmt(holes[0])}")
        inward = [s for s in sol[n] if s.vol <= 0]
        if inward: bad(f"{n}: {len(inward)} solids face inward, first at {fmt((inward[0].lo+inward[0].hi)/2)}")
        for count, lo, hi in floating(sol[n], spec.get("floor", False))[:6]:
            bad(f"{n}: {count} solid(s) touching nothing, {'x'.join(f'{v:.3f}' for v in hi-lo)} at {fmt((lo+hi)/2)}")
        square = square_edges(sol[n])
        if square: bad(f"{n}: {len(square)} outer edges left square, {sum(q[0] for q in square):.1f} m; longest " + ", ".join(f"{q[0]:.2f} m at {fmt(q[1])}" for q in square[:4]))

    def empty(n, what, lo, hi):
        t = P[n]; idx = tri_box(t, lo, hi)
        if len(idx):
            poly = clip_box(t[idx[0]], lo, hi); bad(f"{n}: {len(idx)} triangles in {what}, first at {fmt(np.mean(poly or list(t[idx[0]]), axis=0))}")
        else:
            mid = (lo+hi)/2
            for p in [mid]+[mid+(hi-lo)*.4*np.array((i, j, k)) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]:
                if any(s.holds(p) for s in sol[n]): bad(f"{n}: solid through {what} at {fmt(p)}"); break

    def chosen(opt): return [n for n in P if n not in opt.get("except", []) and n in opt.get("only", P)]
    for e in spec.get("empty", []):
        b = np.array(e[1:7], float)
        for n in chosen(e[7] if len(e) > 7 else {}): empty(n, e[0], b[0::2]+.0005, b[1::2]-.0005)
    for o in spec.get("round", []):
        a = AX[o["axis"]]; r = o["r"]-.0008; rng = (o["range"][0]+.0005, o["range"][1]-.0005)
        for n in chosen(o):
            hits = near_round(P[n], o["axis"], o["at"], r, rng)
            if hits:
                d, poly = min(hits, key=lambda h: h[0]); bad(f"{n}: {len(hits)} triangles in {o['what']}, nearest r {d:.4f} (keep {o['r']}) at {fmt(np.mean(poly, axis=0))}"); continue
            for k in (.1, .3, .5, .7, .9):
                p = np.array(o["at"], float); p[a] = rng[0]+(rng[1]-rng[0])*k
                if any(s.holds(p) for s in sol[n]): bad(f"{n}: solid through {o['what']} at {fmt(p)}"); break
    for o in spec.get("ball", []):
        c = np.array(o["at"], float); r = o["r"]-.0008; below = o.get("below")
        for n in chosen(o):
            hit = near_ball(P[n], c, r, below)
            if hit: bad(f"{n}: {o['what']}, r {hit[0]:.4f} (keep {o['r']}) at {fmt(hit[1])}"); continue
            for off in ((0, 0, -.1), (.2, 0, -.05), (-.2, 0, -.05), (0, .2, -.05), (0, -.2, -.05)):
                if any(s.holds(c+off) for s in sol[n]): bad(f"{n}: solid through {o['what']} at {fmt(c+off)}"); break
    for o in spec.get("only", []):
        b = np.array(o["box"], float); lo, hi = b[0::2]+.0005, b[1::2]-.0005; a = AX[o["axis"]]; u, v = [i for i in range(3) if i != a]
        for n, t in P.items():
            worst = (o["r"], None)
            for i in tri_box(t, lo, hi):
                for p in clip_box(t[i], lo, hi):
                    r = math.hypot(p[u]-o["at"][u], p[v]-o["at"][v])
                    if r > worst[0]: worst = (r, p)
            if worst[1] is not None: bad(f"{n}: {o['what']}: r {worst[0]:.4f} (keep within {o['r']}) at {fmt(worst[1])}")
    for o in spec.get("turned", []):
        n = o["node"]
        if n not in P: continue
        piv = g.design(n)[:3, 3]; q = apply(move(*piv) @ turn(o["axis"], o["deg"]) @ move(*-piv), P[n])
        best = (9, None)
        for i in np.nonzero(np.linalg.norm(q[:, :, :2], axis=2).min(1) < o["clear"]+.12)[0]:
            d = flat_dist(q[i][:, :2])
            if d < best[0]: best = (d, q[i].mean(0))
        if best[0] < o["clear"]-.001: bad(f"{n} open {o['deg']} deg comes {best[0]:.4f} from the h axis, {o['clear']} asked, at {fmt(best[1])}")

    m = Model(P, M)
    for c in spec.get("checks", []):
        if c.get("node") and c["node"] not in P: continue
        look(c, m, bad)

    T = np.concatenate(list(P.values())); mats = np.concatenate(list(M.values()))
    for (a, b), places in one_plane(T, mats, [s for x in sol.values() for s in x]).items():
        bad(f"faces of {a} and {b} in one plane, {len(places)}{'+' if len(places) >= 40 else ''} places, first {fmt(places[0])}")
    return (tris, g.kb)


# --- the machine moving -------------------------------------------------------------------------
def arm_module():
    """design/game/rig-redesign/mast.py, whose drawing imports need Pillow: Blender has none, so stand in for it."""
    try: import PIL  # noqa: F401
    except ImportError:
        class Nothing:
            def __init__(s, *a, **k): pass
            def __call__(s, *a, **k): return Nothing()
            def __getattr__(s, n): return Nothing()
        for name in ("PIL", "PIL.Image", "PIL.ImageDraw", "PIL.ImageFont"):
            m = types.ModuleType(name); m.__getattr__ = lambda k: Nothing(); sys.modules[name] = m
        for name in ("Image", "ImageDraw", "ImageFont"): setattr(sys.modules["PIL"], name, sys.modules["PIL."+name])
    sys.path.insert(0, str(ROOT/"design/game/rig-redesign"))
    import mast
    return mast


def triangles(faces):
    return np.array([(q[0][0], q[0][i], q[0][i+1]) for q in faces for i in range(1, len(q[0])-1)], float).reshape(-1, 3, 3)


def arm_parts(mast, part, el):
    """The arm's part as {name: triangles} hanging from the ball at the origin; the bone's ball and neck apart."""
    faces = mast.arm([part], 0, el)
    if part != "bone": return {part: triangles(faces)}
    ball = lambda q: all(math.dist(p, (0, 0, 0)) <= .3385 for p in q[0])
    neck = lambda q: all(math.hypot(p[0], p[1]) <= .1105 and -.4501 <= p[2] <= -.2799 for p in q[0])
    return {"ball": triangles([q for q in faces if ball(q)]), "neck": triangles([q for q in faces if neck(q) and not ball(q)]),
            "bone": triangles([q for q in faces if not ball(q) and not neck(q)])}


class Body:
    def __init__(self, name, t, model):
        self.name, self.t, self.model = name, t, model; self.tlo, self.thi = t.min(1), t.max(1)
        self.mid, self.half = (self.tlo.min(0)+self.thi.max(0))/2, (self.thi.max(0)-self.tlo.min(0))/2


class Rig:
    """Every model that is built, the kit parts on its mounts, and where each node is in a given state."""

    def __init__(self):
        self.models = {n: Glb(OUT/f"{n}.glb") for n in SPEC["rig"]["place"] if (OUT/f"{n}.glb").exists()}
        self.missing = [n for n in SPEC["rig"]["place"] if n not in self.models]
        self.kits = [(k, Glb(KIT/f"{k['model']}.glb")) for k in SPEC["rig"]["kit"]
                     if k["on"] in self.models and ("at" in k or k["mount"] in self.models[k["on"]].nodes) and (KIT/f"{k['model']}.glb").exists()]
        self.bodies = {n: Body(n, d.tris @ C3.T, model) for model, g in self.models.items() for n, d in g.nodes.items() if d.tris is not None}
        for k, g in self.kits:
            self.bodies.update({f"{k['model']}:{n}": Body(f"{k['model']}:{n}", d.tris, "kit on "+k["on"]) for n, d in g.nodes.items() if d.tris is not None})

    def place(self, model, B):
        return [{"B": B, "8.60-B": 8.60-B}.get(v, v) for v in SPEC["rig"]["place"][model]]

    def pose(self, B, tip=0, jaw=0, dog=12, pin=0, handle=-90, hasp=None, lock=None, **_):
        """World matrix of every node at ball height B. The jaws' lock opens before they do: hasp in degrees, its pin in metres."""
        T = {}; hasp = HASP*(jaw > 0) if hasp is None else hasp; lock = LOCK*(jaw > 0) if lock is None else lock
        for model, g in self.models.items():
            base = move(*self.place(model, B)) @ turn("h", SPEC["rig"]["turn"].get(model, 0))
            if model == "mast_head": base = base @ turn("x", tip)
            if model == "capstan_bar": base = base @ np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.]])
            for n in g.nodes:
                W = g.design(n)
                if n.startswith("Sheave"): W = W @ turn("x", math.degrees((B-.99)/.20))
                elif n.startswith("Dog"): W = W @ turn("x", dog)
                elif n == "Tip_Pin": W = W @ move(0, pin, 0)
                elif n in ("Jaw_L", "Jaw_R", "Hasp", "Lock_Pin"): W = jaw_node(g, n, jaw, hasp, lock)
                T[n] = base @ W
        for k, g in self.kits:
            if "y" in k:
                frame = np.eye(4); y, z = np.array(k["y"], float), np.array(k["z"], float)
                frame[:3, 0], frame[:3, 1], frame[:3, 2] = np.cross(y, z), y, z
                on = k["on"]; base = move(*self.place(on, B)) @ (turn("x", tip) if on == "mast_head" else np.eye(4))
                frame = base @ move(*self.models[on].design(k["mount"])[:3, 3]) @ frame
            else: frame = (move(*k["at"]) @ turn("h", k["turn"]) if "at" in k else T[k["mount"]]) @ C
            own = {n: d.world for n, d in g.nodes.items()}
            if k["model"] == "throw_handle": own.update(handle_pose(g, handle))
            for n in g.nodes: T[f"{k['model']}:{n}"] = frame @ own[n]
        return T


def jaw_node(g, n, jaw, hasp, lock):
    """A jaw, or a piece of the lock that rides on one, in the head's own (x, f, h): jaws and hasp in degrees, the pin drawn by `lock` metres."""
    up = n if n.startswith("Jaw") else g.nodes[n].parent; J = g.design(up)
    own = {"Hasp": turn("h", -hasp), "Lock_Pin": move(0, 0, -lock)}.get(n, np.eye(4))
    return J @ turn("h", jaw if up == "Jaw_L" else -jaw) @ inverse(J) @ g.design(n) @ own


def handle_pose(g, deg):
    """The kit's throw handle at `deg` (0 open, -90 closed), its spring and rod pointing at each other."""
    at = lambda n: g.nodes[n].local[:3, 3]; pivot, spring = at("Handle"), at("Spring")
    rod = pivot+turn("x", deg)[:3, :3] @ (at("Rod")-pivot); d = spring-rod
    return {"Handle": move(*pivot) @ turn("x", deg), "Rod": move(*rod) @ turn("x", math.degrees(math.atan2(d[2], d[1]))),
            "Spring": move(*spring) @ turn("x", math.degrees(math.atan2(d[2], d[1])))}


def motion_poses(mast):
    """(state, what it is, arm parts, elbow angle)."""
    notches = [3.0]+[4.5+.25*i for i in range(14)]
    for B in sorted({round(.99+.03*i, 2) for i in range(228)} | set(notches)):
        tip = mast.raising(B)[0]
        st = dict(B=B, tip=tip, dog=0 if any(abs(B-n) < 1e-6 for n in notches) else 12, pin=-.05 if tip > .05 else 0)
        if B < 3-1e-6: yield st, "bare bone", ["bone"], 90
        elif B <= 4.5+1e-6: yield st, "motors and ring", ["bone", "motors", "ring"], 90
        if B >= 4.5-1e-6: yield st, "whole arm", mast.ALL, 90
    for el in range(85, -1, -5): yield dict(B=7.8), f"elbow {el}", mast.ALL, el
    for el in (92, 94, 96, 98, 100): yield dict(B=4.5, dog=0), f"elbow {el}", mast.ALL, el
    for jaw in range(5, 81, 5):
        yield dict(B=1.90, jaw=jaw, handle=-90*(1-jaw/80)), f"jaws {jaw} low", ["bone"], 90
        yield dict(B=7.8, jaw=jaw, handle=-90*(1-jaw/80)), f"jaws {jaw} open at the top", mast.ALL, 0
        yield dict(B=.99, tip=90, jaw=jaw, handle=-90*(1-jaw/80), pin=-.05), f"jaws {jaw} open, lying", ["bone"], 90
    for where, arm, el in ((dict(B=7.8), mast.ALL, 0), (dict(B=.99, tip=90, pin=-.05), ["bone"], 90)):
        for i in range(0, 16): yield dict(where, lock=LOCK*i/15), f"lock pin drawn {LOCK*i/15*1000:.0f} mm", arm, el
        for i in range(0, 41): yield dict(where, lock=LOCK, hasp=HASP*i/40), f"hasp {HASP*i/40:.0f} open", arm, el
    for dog in range(0, 13, 2): yield dict(B=4.5, dog=dog), f"dogs {dog}", mast.ALL, 90
    for pin in (-.0125, -.025, -.0375, -.05): yield dict(B=4.5, dog=0, pin=pin), f"pin {pin} back", mast.ALL, 90
    for i in range(0, 34):
        B = round(.99+.06*i, 2); tip = mast.raising(B)[0]
        yield dict(B=B, tip=tip, jaw=80, handle=0, pin=-.05 if tip > .05 else 0), "empty head, jaws and handle open", [], 90


class Cutter:
    """Which bodies cut which, remembered by their places relative to each other."""

    def __init__(self): self.seen = {}

    def __call__(self, A, TA, B, TB, rules):
        rel = inverse(TA) @ TB; key = (A.name, B.name, rel.round(5).tobytes(), rules)
        if key not in self.seen: self.seen[key] = self.cut(A, B, rel, rules)
        p = self.seen[key]
        return None if p is None else TA[:3, :3] @ p+TA[:3, 3]

    def cut(self, A, B, rel, rules):
        t = apply(rel, B.t); lo, hi = t.min(1), t.max(1)
        mb = np.all((lo <= A.mid+A.half) & (hi >= A.mid-A.half), axis=1)
        if not mb.any(): return None
        ma = np.all((A.tlo <= hi[mb].max(0)) & (A.thi >= lo[mb].min(0)), axis=1)
        if not ma.any(): return None
        ta, tb = A.t[ma], t[mb]; pairs = bvh(ta).overlap(bvh(tb))
        if not pairs: return None
        i, j = np.array(pairs).T; a, b = ta[i], tb[j]

        def depth(p, q):                                       # how far p's corners lie on both sides of q's plane
            n = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
            d = np.einsum("ikj,ij->ik", p-q[:, :1], n)
            return np.minimum(d.max(1).clip(0), (-d.min(1)).clip(0))
        keep = (depth(a, b) > .0002) & (depth(b, a) > .0002)
        for kind, frame, arg in rules:
            to = np.frombuffer(frame).reshape(4, 4) if kind == "seat" else None
            if kind == "seat":                                 # B is the kit part bolted to A here
                q = apply(to, b); keep &= ~np.all((q >= arg[0]) & (q <= arg[1]), axis=(1, 2))
            else:                                              # round a node's own axis: a pin in its eye
                for p in (a, b):
                    q = p if kind == "axis of A" else apply(inverse(rel), p)
                    u, v = [k for k in range(3) if k != frame]
                    keep &= ~np.all(np.hypot(q[:, :, u], q[:, :, v]) <= arg, axis=1)
        return a[keep].mean((0, 1)) if keep.any() else None


def visible(eye, target, obstacles):
    """Fraction of the isolated silhouette visible through the rest of the assembly."""
    eye = np.array(eye)
    direction = target.mean((0,1))-eye
    direction /= np.linalg.norm(direction)
    u = np.cross(direction,[0,0,1])
    u /= np.linalg.norm(u)
    basis = np.array([u,np.cross(direction,u)])
    pts = target.reshape(-1,3)-eye
    screen = (pts @ basis.T)/(pts @ direction)[:,None]
    tree = bvh(target)
    seen = total = 0
    for p in np.linspace(screen.min(0),screen.max(0),27)[1:-1]:
        for q in np.linspace(screen[:,1].min(),screen[:,1].max(),27)[1:-1]:
            ray = Vector(direction+np.array([p[0],q]) @ basis)
            dist = tree.ray_cast(Vector(eye),ray)[3]
            if dist is None: continue
            total += 1
            block = obstacles.ray_cast(Vector(eye),ray)[3]
            seen += int(block is None or block >= dist-.00001)
    if not total: raise ValueError("Empty silhouette")
    return seen/total


def lock_sight(rig,bad):
    pin = rig.models["mast_head"].nodes["Lock_Pin"]
    for stroke, swing in ((0,0),(LOCK,0),(LOCK,HASP)):
        W = rig.pose(.99,tip=90,pin=-.05,lock=stroke,hasp=swing)
        scene = {n:apply(W[n],body.t) for n,body in rig.bodies.items()}
        tree = bvh(np.concatenate(list(scene.values())))
        for colour in ("yellow","red"):
            share = visible((1.50,.50,1.63),scene["Lock_Pin"][pin.mats==colour],tree)
            if (share>0 if colour=="red" and not stroke else share<1/3):
                bad(f"lock {stroke}, hasp {swing}: {colour} {share:.1%} visible")


def motion(bad):
    rig = Rig()
    if rig.missing: print("motion without the models not built yet:", ", ".join(rig.missing))
    if not rig.bodies: bad("motion: no model to move"); return
    if "Lock_Pin" in rig.bodies: lock_sight(rig,bad)
    mast = arm_module(); cutter = Cutter(); parts = {}; found = {}; ball_seen = {}
    park = [np.array(b, float) for b in SPEC["rig"]["park"]]; park_seen = {}
    moving = lambda b: b.model in ("mast_carriage", "mast_head", "kit on mast_head")
    names = list(rig.bodies)
    rigpairs, standing = [], []                                # standing: neither ever moves, so one pose will do
    for i, a in enumerate(names):
        for b in names[i+1:]:
            A, B = rig.bodies[a], rig.bodies[b]
            if a.split(":")[0] == b.split(":")[0] and ":" in a: continue
            turning = a.startswith("Sheave") or b.startswith("Sheave")
            if moving(A) or moving(B) or turning or "mast_weight" in (A.model, B.model):
                rigpairs.append((a, b))
            elif A.model != B.model: standing.append((a, b))
    headnodes = [n for n in names if rig.bodies[n].model == "mast_head"]

    def arm_bodies(part, el):
        key = (part, el)
        if key not in parts:
            parts[key] = {(n, s): Body(f"{n} {s} {el}", t*(1 if s == "right" else np.array((-1, 1, 1.))), "arm")
                          for n, t in arm_parts(mast, part, el).items() if len(t) for s in ("right", "left")}
        return parts[key]

    def note(what, B, state, point):
        found.setdefault(what, []).append((B, state, point))

    def rules(a, b, T, st):
        """What may enter what, for the pair (a, b)."""
        out = []
        for r in SPEC["rig"]["enter"]:
            if (a, b) == (r["node"], r["other"]): out.append(("axis of A", AX[r["axis"]], r["r"]))
            if (b, a) == (r["node"], r["other"]): out.append(("axis of B", AX[r["axis"]], r["r"]))
        for k, _ in rig.kits:
            if "seat" in k and b.startswith(k["model"]+":") and a in headnodes:
                box = np.array(k["seat"], float); head = T["Head"] if "Head" in T else T[k["mount"]]
                out.append(("seat", (inverse(head) @ T[a]).round(6).tobytes(), (tuple(box[0::2]), tuple(box[1::2]))))
        return tuple(out)

    count = 0
    for state, label, arm, el in motion_poses(mast):
        st = dict(B=0, tip=0, jaw=0, dog=12, pin=0, handle=-90); st.update(state); B = st["B"]; T = rig.pose(**st); count += 1
        where = {n: (np.abs(T[n][:3, :3]) @ rig.bodies[n].half, T[n][:3, :3] @ rig.bodies[n].mid+T[n][:3, 3]) for n in names}
        meet = lambda p, q: bool(np.all(np.abs(p[1]-q[1]) <= p[0]+q[0]))
        if count == 1:                                         # lifted 2 mm off their seats, so that contact isn't a cut
            off = {n: move(*SPEC["rig"]["apart"].get(rig.bodies[n].model, (0, 0, 0))) @ T[n] for n in names}
            for a, b in standing:
                p = cutter(rig.bodies[a], off[a], rig.bodies[b], off[b], ()) if meet(where[a], where[b]) else None
                if p is not None: note(f"{a} cuts {b}", B, "standing", p)
            for what, x, f, r, h0, h1, but in SPEC["rig"]["free"]:
                for n in names:
                    if rig.bodies[n].model in ("mast_weight", "mast_carriage", "mast_head", "kit on mast_head") or n.split(":")[0] == but: continue
                    hits = near_round(apply(T[n], rig.bodies[n].t), "h", (x, f, 0), r, (h0, h1))
                    if hits: d, poly = min(hits, key=lambda q: q[0]); note(f"{n} stands in the way of {what}", B, "standing", np.mean(poly, axis=0))
        for a, b in rigpairs:
            if not meet(where[a], where[b]): continue
            if {a, b} == {"Tip_Pin", "Head"} and st["tip"] <= .05: continue
            if b in headnodes and a not in headnodes and ":" in a: a, b = b, a
            p = cutter(rig.bodies[a], T[a], rig.bodies[b], T[b], rules(a, b, T, st))
            if p is not None: note(f"{a} cuts {b}", B, label, p)
        angle = st["tip"]
        frame = move(0, 0, B) @ turn("x", angle)
        for (part, side), A in ((k, v) for n in arm for k, v in arm_bodies(n, el).items()):
            at = (np.abs(frame[:3, :3]) @ A.half, frame[:3, :3] @ A.mid+frame[:3, 3])
            for n in names:
                if part in ("ball", "neck") and n in headnodes: continue
                if not meet(where[n], at): continue
                p = cutter(rig.bodies[n], T[n], A, frame, ())
                if p is not None: note(f"{n} cuts the arm's {part} ({side})", B, label, p)
        if "bone" in arm:
            for n in headnodes:                                # the ball and neck turn with the head: 1 mm of contact allowed
                rel = inverse(frame) @ T[n]; key = (n, rel.round(5).tobytes())
                if key not in ball_seen:
                    t = apply(rel, rig.bodies[n].t); hit = near_ball(t, (0, 0, 0), .337); got = []
                    if hit: got.append((f"{n} is {(.338-hit[0])*1000:.1f} mm into the arm's ball", np.array(hit[1])))
                    neck = near_round(t, "h", (0, 0, 0), .109, (-.45, -.28))
                    if neck:
                        d, poly = min(neck, key=lambda h: h[0]); got.append((f"{n} is {(.11-d)*1000:.1f} mm into the arm's neck", np.mean(poly, axis=0)))
                    ball_seen[key] = got
                for what, p in ball_seen[key]: note(what, B, label, apply(frame, p))
        for n in names:
            for box in park:
                lo, hi = box[0::2]+.0005, box[1::2]-.0005
                if not meet(where[n], ((hi-lo)/2, (hi+lo)/2)): continue
                key = (n, T[n].round(5).tobytes(), lo[0])
                if key not in park_seen:
                    t = apply(T[n], rig.bodies[n].t); idx = tri_box(t, lo, hi)
                    park_seen[key] = np.mean(clip_box(t[idx[0]], lo, hi) or list(t[idx[0]]), axis=0) if len(idx) else None
                if park_seen[key] is not None: note(f"{n} enters the elbow hold's parked place", B, label, park_seen[key])
    for what, hits in sorted(found.items(), key=lambda kv: -len(kv[1])):
        B, state, p = hits[0]
        bad(f"{what}: {len(hits)} poses, B {min(h[0] for h in hits):.2f}..{max(h[0] for h in hits):.2f}; first B {B:.2f} ({state}) at {fmt(p)}")
    print(f"motion: {count} poses, {len(rig.bodies)} moving and standing meshes")


def main(argv):
    global OUT
    if "--dir" in argv:
        i = argv.index("--dir"); OUT = Path(argv[i+1]).resolve(); argv = argv[:i]+argv[i+2:]
    models = list(SPEC["models"]); todo = []
    for a in argv:
        if a == "all":
            built = [n for n in models if (OUT/f"{n}.glb").exists()]
            if len(built) < len(models): print("not built yet:", ", ".join(n for n in models if n not in built))
            todo += built+["motion"]
        else: todo.append(a)
    if not todo: print("name a model, `all` or `motion`:", ", ".join(models)); sys.exit(1)
    failed, sizes = [], []
    for name in todo:
        bad = lambda text, name=name: failed.append(f"{name}: {text}")
        if name == "motion": motion(bad)
        elif name not in SPEC["models"]: bad("no numbers in spec.json")
        else:
            got = check_model(name, bad)
            if got: sizes.append(f"{name}: {got[0]} triangles, {got[1]:.1f} KB")
    for line in failed[:40]: print("NO", line)
    if len(failed) > 40: print(f"... and {len(failed)-40} more")
    for line in sizes: print(line)
    print("ALL PASS" if not failed else f"FAILED {len(failed)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
