"""Can the chest's first stage be put together in its order? assets/chest/chest-parts.json on its real meshes.

    python3 game/workshop/tools/chest_assembly_check.py [--page SUB/PAGE] [--piece UID] [--jobs N] [--self]

Walks `order`. Each piece is tried at its seat and along its way in against what is on by then, and must be
seen from somewhere when its turn comes. What is built off the lift (`where` not "lift ...") is tried against
its own workpiece, then carried on as one along the design's way (Sub.mount, Sub.moves). Depth is how far a
surface point of one mesh, inside the other, lies from the other's surface, so touching faces don't count.
Pairs in `fits` may go as deep as squeezes.csv says. Each hit is asked of the design's own solids too
(kit.deepest): the design has it too = Build Sequence's, only the mesh has it = Modelling's.
`ways` are walked from the first offset to the last, then the seat: kit.py's order, which the generator keeps.
Exit 1 on anything not in KNOWN. Only what stands in the game is tried, not chest-rest.json.
--self: moves one piece 5 mm and swaps two pages in memory, and shows that both are found.
"""
import argparse
import json
import math
import multiprocessing
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "design" / "torso" / "chest" / "parts")]
import author_chest_parts as gen  # noqa: E402
import kit  # noqa: E402
from glb_io import read  # noqa: E402

SEAT, WAYTOL = .001, .0015          # deeper than this counts, at the seat and on the way
SPACE = .006                        # surface points this far apart at most; finer on thin pieces
STEP = .010                         # along a way; finer near the seat
AIM = .6                            # free length of a line of sight
SPOTS = sorted(((u / 100, v / 100) for u in (-48, -40, -25, -12, 0, 12, 25, 40, 48) for v in (-48, -40, -25, -12, 0, 12, 25, 40, 48)), key=lambda s: math.hypot(*s))      # across a face, the middle first
# Confirmed findings somebody else has to fix: "sub/page NUMBER NUMBER" (moving, hit) or "sub/page NUMBER view|no way": why.
KNOWN = {"neck/cover CH-371 OR-400": "Build Sequence: the seal is placed before the cover it rides in, so the cover comes up through it (design 5.5 mm)",
         "skeleton/ribcovers H-10040 CH-203": "Build Sequence: the design's solids overlap 1.5 mm too, at its own tolerance; the meshes 1.9 mm",
         "skeleton/posts P-06070 CH-261": "Modelling: the split pin is drawn with its legs already bent, so they brush the hole on the way in (2.9 mm)"}

# Off the lift, then carried on: (sub, page of the carry): (pages whose pieces move, None = all of the sub's off-lift ones; the design's move)
CARRIES = {("mounts", "carry"): (None, None), ("neck", "carry"): (None, None), ("skeleton", "land"): (("beam",), "Beam lands"),
           ("skeleton", "bandpins"): (("bands",), "Bands on"), ("skeleton", "railland"): (("railbuild",), "Rail on")}


def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def times(M, v): return (M[0][0] * v[0] + M[0][1] * v[1] + M[0][2] * v[2], M[1][0] * v[0] + M[1][1] * v[1] + M[1][2] * v[2], M[2][0] * v[0] + M[2][1] * v[1] + M[2][2] * v[2])
def turn(M): return tuple(zip(*M))
def matmul(A, B): return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def godot(p): return (p[0], p[2], -p[1])      # design (X, Y, Z) is (X, Z, -Y)
def design(p): return (p[0], -p[2], p[1])


def matrix(q):
    x, y, z, w = q; n = math.sqrt(x * x + y * y + z * z + w * w); x, y, z, w = x / n, y / n, z / n, w / n
    return ((1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)), (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)), (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)))


def bounds(M, v, lo, hi):
    """The box round a box after M then v."""
    out_lo, out_hi = list(v), list(v)
    for i in range(3):
        for j in range(3):
            a, b = M[i][j] * lo[j], M[i][j] * hi[j]
            out_lo[i] += min(a, b); out_hi[i] += max(a, b)
    return out_lo, out_hi


def tree(rows):
    """A box tree of triangles, each as (box, row): row is (nx, ny, nz, n.a, a, b, c), the plane first, to pass over it quickly."""
    c = list(zip(*(t[0] for t in rows))); box = (min(c[0]), min(c[1]), min(c[2]), max(c[3]), max(c[4]), max(c[5]))
    if len(rows) <= 6: return (*box, None, None, [t[1] for t in rows])
    k = max(range(3), key=lambda i: box[i + 3] - box[i]); rows = sorted(rows, key=lambda t: t[0][k] + t[0][k + 3]); half = len(rows) // 2
    return (*box, tree(rows[:half]), tree(rows[half:]), None)


def box_d2(n, p):
    x, y, z = p
    dx = n[0] - x if x < n[0] else x - n[3] if x > n[3] else 0.
    dy = n[1] - y if y < n[1] else y - n[4] if y > n[4] else 0.
    dz = n[2] - z if z < n[2] else z - n[5] if z > n[5] else 0.
    return dx * dx + dy * dy + dz * dz


def tri_d2(p, t):
    """Squared distance from a point to a triangle (Ericson)."""
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t; px, py, pz = p
    abx, aby, abz, acx, acy, acz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
    apx, apy, apz = px - ax, py - ay, pz - az
    d1 = abx * apx + aby * apy + abz * apz; d2 = acx * apx + acy * apy + acz * apz
    if d1 <= 0 and d2 <= 0: return apx * apx + apy * apy + apz * apz
    bpx, bpy, bpz = px - bx, py - by, pz - bz
    d3 = abx * bpx + aby * bpy + abz * bpz; d4 = acx * bpx + acy * bpy + acz * bpz
    if d3 >= 0 and d4 <= d3: return bpx * bpx + bpy * bpy + bpz * bpz
    vc = d1 * d4 - d3 * d2
    if vc <= 0 <= d1 and d3 <= 0:
        v = d1 / (d1 - d3) if d1 != d3 else 0.; x, y, z = apx - v * abx, apy - v * aby, apz - v * abz; return x * x + y * y + z * z
    cpx, cpy, cpz = px - cx, py - cy, pz - cz
    d5 = abx * cpx + aby * cpy + abz * cpz; d6 = acx * cpx + acy * cpy + acz * cpz
    if d6 >= 0 and d5 <= d6: return cpx * cpx + cpy * cpy + cpz * cpz
    vb = d5 * d2 - d1 * d6
    if vb <= 0 <= d2 and d6 <= 0:
        w = d2 / (d2 - d6) if d2 != d6 else 0.; x, y, z = apx - w * acx, apy - w * acy, apz - w * acz; return x * x + y * y + z * z
    va = d3 * d6 - d5 * d4
    if va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0:
        s = (d4 - d3) + (d5 - d6); w = (d4 - d3) / s if s else 0.; x, y, z = bpx - w * (cx - bx), bpy - w * (cy - by), bpz - w * (cz - bz); return x * x + y * y + z * z
    s = va + vb + vc
    if not s: return apx * apx + apy * apy + apz * apz
    v, w = vb / s, vc / s; x, y, z = apx - abx * v - acx * w, apy - aby * v - acy * w, apz - abz * v - acz * w
    return x * x + y * y + z * z


class Mesh:
    def __init__(s, key, tris):
        s.key, s.tris = key, tris; rows = []
        for a, b, c in tris:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = a, b, c; ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx; k = 1 / math.sqrt(nx * nx + ny * ny + nz * nz)
            box = (ax if ax < bx and ax < cx else bx if bx < cx else cx, ay if ay < by and ay < cy else by if by < cy else cy, az if az < bz and az < cz else bz if bz < cz else cz,
                   ax if ax > bx and ax > cx else bx if bx > cx else cx, ay if ay > by and ay > cy else by if by > cy else cy, az if az > bz and az > cz else bz if bz > cz else cz)
            rows.append((box, (nx * k, ny * k, nz * k, (nx * ax + ny * ay + nz * az) * k, a, b, c)))
        s.tree = tree(rows); s.lo, s.hi = s.tree[:3], s.tree[3:6]; s.thin = min(h - l for l, h in zip(s.lo, s.hi))
        n = min(96, int(math.sqrt(len(tris))) * 2 + 1); s.y0, s.z0 = s.lo[1] - 1e-6, s.lo[2] - 1e-6
        s.ky, s.kz = n / (s.hi[1] - s.lo[1] + 2e-6), n / (s.hi[2] - s.lo[2] + 2e-6); s.cells = defaultdict(list)
        for box, (*_, a, b, c) in rows:       # for inside(): the triangle seen along X
            e1y, e1z, e2y, e2z = b[1] - a[1], b[2] - a[2], c[1] - a[1], c[2] - a[2]; det = e1y * e2z - e1z * e2y
            if -1e-12 < det < 1e-12: continue
            row = (a[1], a[2], e1y, e1z, e2y, e2z, 1 / det, a[0], b[0] - a[0], c[0] - a[0], 1 if det > 0 else -1)
            for i in range(int((box[1] - s.y0) * s.ky), int((box[4] - s.y0) * s.ky) + 1):
                for j in range(int((box[2] - s.z0) * s.kz), int((box[5] - s.z0) * s.kz) + 1):
                    s.cells[i, j].append(row)

    def inside(s, p):
        """Winding number along +X, so shells that overlap each other still count as solid."""
        x, y, z = p; y += 1.37e-7; z += 2.91e-7; w = 0
        for ay, az, e1y, e1z, e2y, e2z, inv, ax, dx1, dx2, sign in s.cells.get((int((y - s.y0) * s.ky), int((z - s.z0) * s.kz)), ()):
            qy, qz = y - ay, z - az; u = (qy * e2z - qz * e2y) * inv
            if u < 0: continue
            v = (e1y * qz - e1z * qy) * inv
            if v < 0 or u + v > 1: continue
            if ax + u * dx1 + v * dx2 > x: w += sign
        return w != 0

    def near(s, p, stop):
        """Squared distance to the surface; gives `stop` as soon as it is no more than that."""
        x, y, z = p; r = math.sqrt(stop); x0, x1, y0, y1, z0, z1 = x - r, x + r, y - r, y + r, z - r, z + r; stack = [s.tree]
        while stack:      # first only what is in reach: most points lie on a face that touches
            n = stack.pop()
            if n[0] > x1 or n[3] < x0 or n[1] > y1 or n[4] < y0 or n[2] > z1 or n[5] < z0: continue
            if n[8] is None: stack.append(n[6]); stack.append(n[7]); continue
            for nx, ny, nz, k, a, b, c in n[8]:
                if -r <= nx * x + ny * y + nz * z - k <= r and tri_d2(p, (a, b, c)) <= stop: return stop
        best = 1e30; stack = [s.tree]
        while stack:
            n = stack.pop()
            if box_d2(n, p) >= best: continue
            if n[8] is not None:
                for nx, ny, nz, k, a, b, c in n[8]:
                    h = nx * x + ny * y + nz * z - k
                    if h * h < best:
                        d = tri_d2(p, (a, b, c))
                        if d < best: best = d
                continue
            a, b = n[6], n[7]; da, db = box_d2(a, p), box_d2(b, p)
            if da > db: a, b, da, db = b, a, db, da
            if db < best: stack.append(b)
            if da < best: stack.append(a)
        return best

    def within(s, lo, hi):
        stack = [s.tree]
        while stack:
            n = stack.pop()
            if n[0] > hi[0] or n[3] < lo[0] or n[1] > hi[1] or n[4] < lo[1] or n[2] > hi[2] or n[5] < lo[2]: continue
            if n[8] is not None: yield from n[8]
            else: stack += (n[6], n[7])

    def deepest(s, poly, step, best, done):
        """The depth of the deepest point of a flat convex polygon inside this mesh, if more than `best`."""
        for p in spread(poly, step) if len(poly) > 2 else poly:
            key = (round(p[0] * 5000), round(p[1] * 5000), round(p[2] * 5000))
            if key in done: continue
            done.add(key)
            if s.inside(p):
                d = s.near(p, best * best)
                if d > best * best: best = math.sqrt(d)
        return best

    def hit(s, o, d, far):
        """The first distance along the ray o + t d (t up to `far`) that meets the surface, or None."""
        inv = [1 / v if abs(v) > 1e-12 else 1e12 for v in d]; stack = [s.tree]; best = None
        while stack:
            n = stack.pop(); t0, t1 = 0., far if best is None else best
            for i in range(3):
                a, b = (n[i] - o[i]) * inv[i], (n[i + 3] - o[i]) * inv[i]
                if a > b: a, b = b, a
                if a > t0: t0 = a
                if b < t1: t1 = b
            if t0 > t1: continue
            if n[8] is None: stack += (n[6], n[7]); continue
            for *_, a, b, c in n[8]:
                e1, e2 = sub(b, a), sub(c, a); h = kit._cross(d, e2); det = kit._dot(e1, h)
                if abs(det) < 1e-15: continue
                q = sub(o, a); u = kit._dot(q, h) / det
                if u < -1e-9 or u > 1 + 1e-9: continue
                r = kit._cross(q, e1); v = kit._dot(d, r) / det
                if v < -1e-9 or u + v > 1 + 1e-9: continue
                t = kit._dot(e2, r) / det
                if 0 < t <= (far if best is None else best): best = t
        return best


def clip(poly, lo, hi):
    for i in range(3):
        for edge, side in ((lo[i], 1), (hi[i], -1)):
            out = []
            for j, p in enumerate(poly):
                q = poly[j - 1]; dp, dq = (p[i] - edge) * side, (q[i] - edge) * side
                if (dp >= 0) != (dq >= 0):
                    k = dq / (dq - dp); out.append((q[0] + (p[0] - q[0]) * k, q[1] + (p[1] - q[1]) * k, q[2] + (p[2] - q[2]) * k))
                if dp >= 0: out.append(p)
            poly = out
            if not poly: return poly
    return poly


def spread(poly, s):
    """Points over a flat convex polygon, no further apart than s."""
    for k in range(1, len(poly) - 1):
        t = (poly[0], poly[k], poly[k + 1]); i = max(range(3), key=lambda n: math.dist(t[n], t[(n + 1) % 3])); a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
        long = math.dist(a, b)
        if long < 1e-9: yield a; continue
        e, f = sub(b, a), sub(c, a); rows = max(1, math.ceil(math.hypot(*kit._cross(e, f)) / long / s))
        for r in range(rows + 1):
            g = r / rows; p = (a[0] + f[0] * g, a[1] + f[1] * g, a[2] + f[2] * g); q = (b[0] + (c[0] - b[0]) * g, b[1] + (c[1] - b[1]) * g, b[2] + (c[2] - b[2]) * g)
            n = max(1, math.ceil(long * (1 - g) / s))
            for m in range(n + 1):
                h = m / n; yield (p[0] + (q[0] - p[0]) * h, p[1] + (q[1] - p[1]) * h, p[2] + (q[2] - p[2]) * h)


class Inst:
    def __init__(s, uid, family, sub_, mesh, R, T):
        s.uid, s.family, s.sub, s.mesh, s.R, s.T = uid, family, sub_, mesh, R, tuple(T); s.box()

    def box(s): s.lo, s.hi = bounds(s.R, s.T, s.mesh.lo, s.mesh.hi)


def meet(a, b, offset, tol):
    lo, hi = a.lo, a.hi
    for i in range(3):
        if lo[i] + offset[i] > b.hi[i] or hi[i] + offset[i] < b.lo[i]: return False
    return True


CACHE = {}


def depth(a, b, offset, tol):
    """How deep a (moved by offset) and b go into each other, metres; 0 if no deeper than tol."""
    if not meet(a, b, offset, tol): return 0
    back = turn(b.R); M = matmul(back, a.R); v = times(back, sub(add(a.T, offset), b.T))
    key = (a.mesh.key, b.mesh.key, tuple(round(x, 4) for row in M for x in row), tuple(round(x * 1e4) for x in v), tol)
    if key not in CACHE:
        best = tol; Mt = turn(M); w = times(Mt, v)
        for X, Y, N, u in ((a.mesh, b.mesh, M, v), (b.mesh, a.mesh, Mt, (-w[0], -w[1], -w[2]))):
            xlo, xhi = bounds(N, u, X.lo, X.hi)
            lo = [max(xlo[i], Y.lo[i] + tol) for i in range(3)]; hi = [min(xhi[i], Y.hi[i] - tol) for i in range(3)]      # nearer Y's box than tol can't be deeper
            if any(l > h for l, h in zip(lo, hi)): continue
            Nt = turn(N); z = times(Nt, u); rlo, rhi = bounds(Nt, (-z[0], -z[1], -z[2]), lo, hi)
            step = min(SPACE, max(.0015, min(X.thin, Y.thin) / 3)); done = set()
            for row in X.within(rlo, rhi):
                poly = clip([add(times(N, p), u) for p in row[4:]], lo, hi)
                if poly: best = Y.deepest(poly, step, best, done)
        CACHE[key] = best if best > tol else 0
    return CACHE[key]


def offsets(way):
    """Offsets along a way, from its first to just short of the seat."""
    pts = [*map(tuple, way), (0, 0, 0)]
    for n, (a, b) in enumerate(zip(pts, pts[1:])):
        long = math.dist(a, b)
        if not long: continue
        if n == len(pts) - 2:
            back = [d for d in (.001, .002, .004, .006, .008, .011, .014, .017, .020) if d < long]
            back += [.02 + STEP * i for i in range(1, int((long - .02) / STEP) + 1)] + [long]
        else: back = [long * i / math.ceil(long / STEP) for i in range(1, math.ceil(long / STEP) + 1)]
        for d in sorted(set(back), reverse=True): yield tuple(q + (p - q) * d / long for p, q in zip(a, b))


class Chest:
    def __init__(s, data):
        s.data = data; meshes = {}; files = {}; s.inst = {}
        for uid, src in data["sources"].items():
            model, node = src["model"], src["node"]
            if (model, node) not in meshes:
                if model not in files: files[model] = read(ROOT / "game" / "workshop" / data["models"][model].replace("res://", ""))
                meshes[model, node] = Mesh((model, node), triangles(*files[model], node))
            s.inst[uid] = Inst(uid, src["family"], src["sub"], meshes[model, node], matrix(src["quaternion"]), src["position"])
        s.fits = {frozenset(f) for f in data["fits"]}
        s.squeeze = {}
        for (name, pair), v in kit.squeezes().items():
            key = frozenset(kit.short(p) for p in pair); old = s.squeeze.get(key, (0, 0)); s.squeeze[key] = (max(old[0], v[0]), max(old[1], v[1]))
        s.designed = s.design()

    def design(s):
        """uid: the design's own placed piece, for asking it the same question."""
        out = {}
        for entry, (name, page, units) in zip(s.data["order"], (p[:3] for p in gen.pages() if p[3])):
            if (entry["sub"], entry["page"]) != (name, page.id): break
            slots = list(entry["slots"])
            for unit in units:
                for piece in gen.SUBS[name].on(page):
                    for q in piece.placed:
                        if not slots or s.data["sources"][slots[0]]["family"] != kit.short(piece.pn): continue
                        out[slots.pop(0)] = s.moved(q, unit) if name == "mounts" else q
        return out

    def moved(s, q, unit):
        side, y = gen.MOUNTS[unit]; k = 1 if side > 0 else -1
        off = (k * (q.off[0] - .82) + .82 * side, k * (q.off[1] + .30) + y, q.off[2])
        return kit.Placed(q.piece, off, (k * q.flip[0], k * q.flip[1], q.flip[2]))

    def jobs(s):
        """(pools of instances in the order they arrive, the things to try against them)."""
        pools = defaultdict(list); jobs = []; offs = defaultdict(list); gone_by = Counter()      # offs: (sub, unit, where, how many finished things have left there) -> [(page, inst)]
        ways = s.data["ways"]; moves = {m[0]: m[2](0) for m in gen.SUBS["skeleton"].moves}
        for number, entry in enumerate(s.data["order"]):
            name, page, where = entry["sub"], entry["page"], entry["where"]; label = f"{name}/{page}"; units = entry.get("unit", [0])
            if (name, page) in CARRIES:
                pages, move = CARRIES[name, page]
                way = godot(moves[move] if move else gen.SUBS[name].mount[0])
                for key in [k for k in offs if k[0] == name]:
                    gone = [(p, i) for p, i in offs[key] if pages is None or p in pages]
                    for p, i in gone:
                        jobs.append(dict(kind="carry", page=label, number=number, uid=i.uid, pool="on", n=len(pools["on"]), way=[way]))
                    offs[key] = [t for t in offs[key] if t not in gone]
                    if gone and not offs[key]: gone_by[key[0], key[2]] += 1
                    pools["on"] += [i for _, i in gone]
            per = len(entry["slots"]) // len(units)
            for at, uid in enumerate(entry["slots"]):
                lift = where.startswith("lift"); key = "on" if lift else (name, units[at // per] if name == "mounts" else 0, where, gone_by[name, where])
                if label == "intake/drawer":
                    # The loose drawer has its own local neighbours. Once loaded,
                    # sweep each member against everything already on the cartridge.
                    tray = ("tray", number)
                    if at:
                        jobs.append(dict(kind="piece", page=label, number=number, uid=uid, pool=tray, n=at, way=ways[uid]))
                    pools[tray].append(s.inst[uid])
                    jobs.append(dict(kind="carry" if at else "piece", page=label, number=number,
                                     uid=uid, pool=key, n=len(pools[key])-at, way=ways[entry["slots"][0]]))
                else:
                    jobs.append(dict(kind="piece", page=label, number=number, uid=uid, pool=key, n=len(pools[key]), way=ways.get(uid)))
                pools[key].append(s.inst[uid])
                if not lift: offs[key].append((page, s.inst[uid]))
        s.left = sorted({f"{k[0]} {p}" for k, v in offs.items() for p, _ in v})      # built off the chest and never brought to it
        return pools, jobs

    def tol(s, a, b):
        pair = frozenset((a.family, b.family))
        if pair not in s.fits: return SEAT, WAYTOL
        v = s.squeeze.get(pair, (kit.TOL, kit.TOL)); return max(SEAT, v[0] + .0003), max(WAYTOL, v[1] + .0003)

    def sweep(s, a, there, way):
        """{uid hit on the way: (depth, offset)} of a against `there`."""
        steps = list(offsets(way)); pts = [(0, 0, 0), *way]
        lo = [a.lo[i] + min(p[i] for p in pts) for i in range(3)]; hi = [a.hi[i] + max(p[i] for p in pts) for i in range(3)]
        near = [b for b in there if all(lo[i] <= b.hi[i] and hi[i] >= b.lo[i] for i in range(3))]; worst = {}
        for o in steps:
            for b in near:
                v = depth(a, b, o, s.tol(a, b)[1])
                if v > worst.get(b.uid, (0,))[0]: worst[b.uid] = (v, o)
        return worst

    def one(s, job, pool):
        a = s.inst[job["uid"]]; there = pool[:job["n"]]; carry = job["kind"] == "carry"; found = []
        def say(kind, b="", v=0, o=(0, 0, 0), note=""): found.append(dict(kind=kind, page=job["page"], a=a.uid, b=b, v=v, o=o, note=note))
        seat = {}
        for b in there:      # two of one piece in one place have no surface inside each other
            if b.mesh is a.mesh and math.dist(a.T, b.T) < .002 and math.dist(sum(a.R, ()), sum(b.R, ())) < .01: say("in the same place as", b.uid, math.inf)
        for b in there:
            v = depth(a, b, (0, 0, 0), s.tol(a, b)[0])
            if v: seat[b.uid] = v; say("carried to its seat" if carry else "at the seat", b.uid, v)
        # A length feeds along its centreline. Its mesh above already follows
        # that entire path, so translating the whole laid shape is meaningless.
        flexible = s.data["sources"][a.uid].get("line")
        if flexible:
            if len(flexible) < 2:
                raise ValueError(f"{a.uid} has no feed path")
        elif job["way"]:
            for uid, (v, o) in s.sweep(a, there, job["way"]).items():
                if uid not in seat or v > 2 * seat[uid] + .001: say("on the carry" if carry else "on the way", uid, v, o)
        elif not carry and there:
            free = []
            for d in ((0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
                if not any(u not in seat for u in s.sweep(a, there, [tuple(.5 * c for c in d)])): free.append(d)
            if not free and not getattr(s.designed.get(a.uid) and s.designed[a.uid].piece, "turned", ""):
                say("no way in", note="no straight way in from any of the six sides")
        if not carry and there:
            # The arm screws are gripped at the start of the 32 mm wind.
            # Keep the seated mesh for interference and subsequent pieces.
            grip = a
            if a.family == "H-12080" and a.sub == "dock":
                grip = Inst(a.uid, a.family, a.sub, a.mesh, a.R, add(a.T, times(a.R, (0, .032, 0))))
            blockers = s.unseen(grip, there)
            if blockers is not None: say("cannot be aimed at", note="hidden by " + ", ".join(f"{k} x{n}" for k, n in blockers.most_common(4)))
        return found

    def unseen(s, a, there):
        """None if a line of AIM metres leaves the middle of some outer face (a screw: its head) freely; else what stops the lines."""
        lo = [a.lo[i] - AIM for i in range(3)]; hi = [a.hi[i] + AIM for i in range(3)]
        near = [a] + [b for b in there if all(lo[i] <= b.hi[i] and hi[i] >= b.lo[i] for i in range(3))]; stop = Counter(); m = a.mesh
        mid = [(l + h) / 2 for l, h in zip(m.lo, m.hi)]; faces = []
        screw = a.family.split("-")[0] in ("H", "C", "L")
        for k, side in [(1, 1)] if screw else [(k, side) for k in (1, 0, 2) for side in (1, -1)]:
            n = [0, 0, 0]; n[k] = side; i, j = [c for c in range(3) if c != k]
            if screw: faces.append(((0, m.hi[1] + .0005, 0), tuple(n))); continue
            got = 0
            for u, v in SPOTS:      # the middle, or the nearest places to it where the piece is (a ring, a frame, a bore)
                p = list(mid); p[k] = (m.hi if side > 0 else m.lo)[k] + side * .002; p[i] += u * (m.hi[i] - m.lo[i]); p[j] += v * (m.hi[j] - m.lo[j])
                t = m.hit(tuple(p), tuple(-c for c in n), m.hi[k] - m.lo[k] + .004)
                if t is not None:
                    p[k] += -side * t + side * .001; faces.append((tuple(p), tuple(n))); got += 1
                    if got == 5: break
        for p, n in faces:
            origin = add(times(a.R, p), a.T); n = times(a.R, n); _, e, f = kit._basis(n)
            for lean in (0, 30, 55, 80):
                for around in range(0, 360, 45 if lean else 360):
                    c, w = math.cos(math.radians(lean)), math.sin(math.radians(lean)); cx, cy = math.cos(math.radians(around)), math.sin(math.radians(around))
                    d = tuple(c * n[i] + w * (cx * e[i] + cy * f[i]) for i in range(3)); end = add(origin, tuple(AIM * v for v in d))
                    for b in near:
                        if any(max(origin[i], end[i]) < b.lo[i] or min(origin[i], end[i]) > b.hi[i] for i in range(3)): continue
                        back = turn(b.R)
                        if b.mesh.hit(times(back, sub(origin, b.T)), times(back, d), AIM) is not None: stop[b.family] += 1; break
                    else: return None
        return stop

    def ask_design(s, f):
        a, b = s.designed.get(f["a"]), s.designed.get(f["b"])
        return None if a is None or b is None else kit.deepest(a, b, design(f["o"]))


def triangles(data, blob, name):
    import struct
    node = next(n for n in data["nodes"] if n["name"] == name); out = []
    def values(index, form, many):
        a = data["accessors"][index]; view = data["bufferViews"][a["bufferView"]]; step = view.get("byteStride", many * struct.calcsize(form)); start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return [struct.unpack_from(f"<{many}{form}", blob, start + i * step) for i in range(a["count"])]
    for p in data["meshes"][node["mesh"]]["primitives"]:
        at = values(p["attributes"]["POSITION"], "f", 3); i = [v[0] for v in values(p["indices"], {5121: "B", 5123: "H", 5125: "I"}[data["accessors"][p["indices"]]["componentType"]], 1)]
        out += [t for t in ((at[a], at[b], at[c]) for a, b, c in zip(i[::3], i[1::3], i[2::3])) if math.hypot(*kit._cross(sub(t[1], t[0]), sub(t[2], t[0]))) > 1e-12]
    return out


WORK = None


def work(n):
    chest, pools, jobs = WORK
    return n, chest.one(jobs[n], pools[jobs[n]["pool"]])


def run(chest, keep=lambda job: True, procs=1):
    global WORK
    pools, jobs = chest.jobs(); WORK = chest, pools, jobs
    try:
        chosen = [n for n, j in enumerate(jobs) if keep(j)]
        if procs > 1 and len(chosen) > 20:
            with multiprocessing.get_context("fork").Pool(procs) as pool: results = dict(pool.imap_unordered(work, chosen, 1))
        else: results = dict(map(work, chosen))
        return [f for n in chosen for f in results[n]], len(chosen)
    finally:
        # The fork workers have joined. Release the mesh trees before interpreter shutdown.
        WORK = None


def report(chest, found):
    """Findings grouped by cause, worst first; returns how many causes aren't in KNOWN."""
    groups = defaultdict(list); order = {"in the same place as": 0, "at the seat": 0, "on the way": 1, "carried to its seat": 2, "on the carry": 3, "no way in": 4, "cannot be aimed at": 5}
    for f in found:
        a = chest.inst[f["a"]].family; b = chest.inst[f["b"]].family if f["b"] else ""
        groups[f["page"], a, b, f["kind"]].append(f)
    rows = []
    for (page, a, b, kind), fs in groups.items():
        worst = max(fs, key=lambda f: f["v"]); theirs = chest.ask_design(worst) if b else None
        whose = "" if not b else "design ?" if theirs is None else "Modelling (mesh only)" if theirs < .0005 else "Build Sequence (design too)" if theirs > .5 * worst["v"] else "both (mesh deeper)"
        key = f"{page} {a} {b}" if b else f"{page} {a} {'view' if kind == 'cannot be aimed at' else 'no way'}"
        rows.append((order[kind] // 4, -worst["v"], page, a, b, kind, len(fs), worst, theirs, whose, key))
    rows.sort(key=lambda r: r[:6])
    title = lambda n: next((v["short_title"] for v in chest.data["parts"].values() if v["family"] == n), n)      # noqa: E731
    head = None
    for group, _, page, a, b, kind, count, f, theirs, whose, key in rows:
        if (whose or kind) != head and group: head = kind; print(f"\n== {kind}")
        known = f"  [known: {KNOWN[key]}]" if key in KNOWN else ""
        if b:
            at = "" if f["o"] == (0, 0, 0) else " at offset " + str([round(c, 3) for c in f["o"]])
            print(f"{f['v'] * 1000:6.1f} mm  {page}  {a} {title(a)} ({f['a']}) {kind} hits {b} {title(b)} ({f['b']}){at}; x{count}; design {'?' if theirs is None else f'{theirs * 1000:.1f} mm'}: {whose}{known}")
        else: print(f"  {page}  {a} {title(a)} ({f['a']}) x{count}: {f['note']}{known}")
    return sum(r[-1] not in KNOWN for r in rows), rows


def self_test(data):
    import copy
    ok = True
    def only(uid): return lambda j: j["uid"] == uid
    uid = next(o["slots"][0] for o in data["order"] if o["page"] == "flange")
    chest = Chest(data); before, _ = run(chest, only(uid)); a = chest.inst[uid]; a.T = add(a.T, (.005, 0, 0)); a.box(); after, _ = run(chest, only(uid))
    hits = [f for f in after if f["b"] and f["kind"] == "at the seat"]
    print(f"{uid} where it belongs: {len(before)} findings; moved 5 mm sideways: {len(hits)} hits at the seat, worst {max((f['v'] for f in hits), default=0) * 1000:.1f} mm")
    ok = ok and len(hits) > 0 and not before
    swapped = copy.deepcopy(data); o = swapped["order"]; i, j = [next(n for n, e in enumerate(o) if (e["sub"], e["page"]) == ("base", p)) for p in ("first", "cross")]; o[i], o[j] = o[j], o[i]
    mine = set(data["order"][i]["slots"]); chest = Chest(data); before, _ = run(chest, lambda x: x["uid"] in mine); chest.data = swapped; after, _ = run(chest, lambda x: x["uid"] in mine)
    hits = [f for f in after if f["b"] and f["kind"] == "on the way"]
    print(f"first and cross swapped: the side beams had {len(before)} findings, now {len(hits)} blocked ways, worst {max((f['v'] for f in hits), default=0) * 1000:.1f} mm")
    return 0 if ok and hits else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument("--page", help="SUB/PAGE"); ap.add_argument("--piece", help="UID")
    ap.add_argument("--jobs", type=int, default=min(6, os.cpu_count() or 1)); ap.add_argument("--self", action="store_true")
    args = ap.parse_args(); start = time.time(); data = json.loads((gen.OUT / "chest-parts.json").read_text())
    if args.self: sys.exit(self_test(data))
    chest = Chest(data)
    keep = lambda j: (not args.page or j["page"] == args.page) and (not args.piece or j["uid"] == args.piece)      # noqa: E731
    found, tried = run(chest, keep, args.jobs)
    if not tried: sys.exit("Nothing to check: no such page or piece")
    new, rows = report(chest, found)
    print(f"\n{tried} seats, ways and carries of {len(chest.inst)} pieces on {len(data['order'])} pages: {len(found)} findings, {len(rows)} causes, {new} not in KNOWN; {time.time() - start:.0f} s")
    if chest.left and not args.page and not args.piece: print("Built off the chest and never brought to it: " + ", ".join(chest.left))
    sys.exit(bool(new))


if __name__ == "__main__":
    main()
