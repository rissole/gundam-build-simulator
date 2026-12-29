"""Reads a finished GLB and looks at its solids: closed, joined, bevelled, no two colours in one plane. Taken from the arm mast's checker."""
import json, math, struct, sys, types
from pathlib import Path
import numpy as np
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree

C = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); C3 = C[:3, :3]     # GLB (X, Y, Z) -> (x, f, h)


def fmt(p): return "(x %.3f, f %.3f, h %.3f)" % tuple(p)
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
