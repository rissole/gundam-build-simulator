"""Bolt and driver room at the front thigh brackets LG-260-A/B, and proof that only they changed.

  blender --background leg-3d02.blend --python-exit-code 1 -P src/bracket_access_check.py -- BASE.blend
  python3 src/bracket_access_check.py OLD.glb NEW.glb
BASE and OLD are the files before the change. Prints one line per measure, then PASS or FAIL.
Leg-local metres. Blender: X inward, Y forward, Z up. Bracket A is on the outer side (X < 0), B its mirror.
"""
import json
import struct
import sys

NAMES = ("LG-260-A__001", "LG-260-B__001")


def glb(path):
    blob = open(path, "rb").read()
    size = struct.unpack_from("<I", blob, 12)[0]
    doc, start = json.loads(blob[20:20 + size]), 28 + size

    def data(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        width = {5121: 1, 5123: 2, 5125: 4, 5126: 4}[a["componentType"]] * {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        step, at = view.get("byteStride", width), start + view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return a["componentType"], a["type"], b"".join(blob[at + k * step:at + k * step + width] for k in range(a["count"]))

    out = {}
    for node in doc["nodes"]:
        rows = []
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            material = doc["materials"][p["material"]]
            rows.append((json.dumps(material, sort_keys=True), data(p["indices"]), {k: data(v) for k, v in sorted(p["attributes"].items())}))
        out[node["name"]] = ({k: v for k, v in node.items() if k != "mesh"}, rows)
    return out


if "bpy" not in sys.modules and not any(a.endswith(".blend") for a in sys.argv):
    old, new = glb(sys.argv[1]), glb(sys.argv[2])
    mesh = sorted(n for n in old.keys() & new.keys() if old[n][1] != new[n][1])
    node = sorted(n for n in old.keys() & new.keys() if old[n][0] != new[n][0])
    print("nodes", len(old), "->", len(new), "| added or lost", sorted(old.keys() ^ new.keys()), "| changed meshes", mesh, "| changed names, places or extras", node)
    good = old.keys() == new.keys() and not node and set(mesh) <= set(NAMES)
    print("PASS: only the brackets' meshes changed" if good else "FAIL")
    sys.exit(not good)

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SEAT_X, SEATS, FACE = 0.370, (6.233, 6.407, 6.813, 6.987), 0.361   # washer seat plane, Blender Y
HEAD, DRIVER = 0.0163, 0.5                                          # middle of the bolt head, driver in front of it
ROOM = 0.029                                                        # free radius: a 58 mm socket
ZONE = (6.660, 7.080)                                               # only here may the bracket differ
WIDE = (0.286, 0.420)                                               # |X| of anything new
bad = []


def say(ok, *what):
    print("ok  " if ok else "FAIL", *what, flush=True)
    if not ok:
        bad.append(what[0])


def tris(mesh):
    mesh.calc_loop_triangles()
    co = np.array([v.co for v in mesh.vertices])
    return co[np.array([t.vertices for t in mesh.loop_triangles])]


def tree(T):
    return BVHTree.FromPolygons([tuple(p) for p in T.reshape(-1, 3)], [(i, i + 1, i + 2) for i in range(0, len(T) * 3, 3)], all_triangles=True)


def clip(poly, k, limit, above):
    out = []
    for i, p in enumerate(poly):
        q = poly[i - 1]
        a, b = (p[k] >= limit) == above, (q[k] >= limit) == above
        if a != b:
            out.append(q + (p - q) * ((limit - q[k]) / (p[k] - q[k])))
        if a:
            out.append(p)
    return out


def radial(T, x, z, y0, y1):
    """Nearest the triangles come to the bolt's axis between two depths (exact), and how far out."""
    best = (9.0, 0.0)
    for t in T[(T[:, :, 1].max(1) > y0) & (T[:, :, 1].min(1) < y1)]:
        p = clip(clip(list(t), 1, y0, True), 1, y1, False)
        if len(p) < 3:
            continue
        P = np.array(p)
        Q = P[:, [0, 2]] - (x, z)
        turn = [Q[i - 1][0] * Q[i][1] - Q[i][0] * Q[i - 1][1] for i in range(len(Q))]
        if min(turn) > 1e-12 or max(turn) < -1e-12:
            best = min(best, (0.0, float(P[:, 1].min())))
            continue
        for i in range(len(Q)):
            a, d = Q[i - 1], Q[i] - Q[i - 1]
            u = 0 if d @ d < 1e-16 else min(1, max(0, -(a @ d) / (d @ d)))
            best = min(best, (float(np.linalg.norm(a + d * u)), float(P[i - 1][1] + u * (P[i][1] - P[i - 1][1]))))
    return best


def pieces(mesh):
    """The closed pieces: vertex sets, volume, and whether every edge is closed."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    seen, out = set(), []
    for first in bm.faces:
        if first in seen:
            continue
        seen.add(first)
        q = [first]
        for f in q:
            for v in f.verts:
                for g in v.link_faces:
                    if g not in seen:
                        seen.add(g)
                        q.append(g)
        vol = sum(f.verts[0].co.dot(f.verts[i].co.cross(f.verts[i + 1].co)) for f in q for i in range(1, len(f.verts) - 1)) / 6
        co = np.array(sorted({tuple(round(c, 6) for c in v.co) for f in q for v in f.verts}))
        out.append((co, vol, all(e.is_manifold and e.is_contiguous for f in q for e in f.edges), min(f.calc_area() for f in q)))
    bm.free()
    return out


def section(T, y):
    """Area of metal cut by a plane across the bolts in the zone (overlapping pieces counted once), mm2."""
    grid, side = 0.0025, 1 if T[:, :, 0].mean() > 0 else -1
    T = T[T[:, :, 1].max(1) > y]
    a, b, c = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    face = b[:, 2] * c[:, 0] - b[:, 0] * c[:, 2]                # above 0: the triangle faces forward
    keep = np.abs(face) > 1e-14
    a, b, c, face = a[keep], b[keep], c[keep], face[keep]
    n = 0
    for x in np.arange(0.28, 0.43, grid) + 1e-5:
        for z in np.arange(*ZONE, grid) + 1e-5:
            dx, dz = side * x - a[:, 0], z - a[:, 2]
            u, v = (dz * c[:, 0] - dx * c[:, 2]) / face, (b[:, 2] * dx - b[:, 0] * dz) / face
            ahead = (u >= 0) & (v >= 0) & (u + v <= 1) & (a[:, 1] + u * b[:, 1] + v * c[:, 1] > y)
            n += np.sign(face[ahead]).sum() > 0                 # inside at least one closed piece
    return n * grid * grid * 1e6


def sight(t, x, z):
    """Eyes on the closed front deck, standing and crouched, that see the bolt head past the bracket."""
    aim, out = Vector((x, FACE + HEAD, z)), []
    for eye in (1.59, 0.89):
        spots = [Vector((x + dx * 0.08, 1.58 + dz * 0.09, 7.04 + eye)) for dz in range(10) for dx in range(-21, 22)]
        spots = [s for s in spots if (s - aim).length < 2.33]
        out.append((sum(t.ray_cast(aim, (s - aim).normalized(), (s - aim).length)[0] is None for s in spots), len(spots)))
    return out


def fingerprint(o):
    m = o.data
    if o.type != "MESH":
        return None

    def grab(seq, field, n):
        flat = np.empty(len(seq) * n, dtype=np.float32)
        seq.foreach_get(field, flat)
        return flat.tobytes()
    return (grab(m.vertices, "co", 3), [tuple(p.vertices) for p in m.polygons], [p.material_index for p in m.polygons],
            [s.name if s else None for s in m.materials], [grab(u.data, "uv", 2) for u in m.uv_layers],
            [grab(c.data, "color", 4) for c in m.color_attributes])


def settings(o):
    props = {k: (list(v) if hasattr(v, "to_list") else v) for k, v in o.items()}
    return props, [tuple(round(c, 6) for c in row) for row in o.matrix_world], [(m.name, m.type) for m in o.modifiers], sorted(c.name for c in o.users_collection)


now = {o.name: o for o in bpy.data.objects}
base = sys.argv[sys.argv.index("--") + 1]
kept = {n: (fingerprint(o), settings(o)) for n, o in now.items()}
new = {n: now[n].data.copy() for n in NAMES}
near = {}
for o in now.values():
    if o.type == "MESH" and o.name not in NAMES and any(c.name in ("thigh_armour", "knee", "context", "calf_armour", "calf_context") for c in o.users_collection):
        o.data.calc_loop_triangles()
        near[o.name] = (np.array([o.matrix_world @ v.co for v in o.data.vertices]), [tuple(t.vertices) for t in o.data.loop_triangles])
arrays = {n: (tris(m), pieces(m), [s.name for s in m.materials], [u.name for u in m.uv_layers], [c.name for c in m.color_attributes]) for n, m in new.items()}
bpy.ops.wm.open_mainfile(filepath=base)
was = {o.name: o for o in bpy.data.objects}
changed = [n for n in was if n in kept and n not in NAMES and (fingerprint(was[n]), settings(was[n])) != kept[n]]
say(was.keys() == kept.keys() and not changed, "every other object is as it was:", len(was), "objects, changed", changed[:5], "added or lost", sorted(was.keys() ^ kept.keys())[:5])

for n in NAMES:
    side = -1 if "-A_" in n else 1
    o = was[n]
    say(settings(o) == kept[n][1], n, "keeps its identity, place, modifiers and custom properties")
    T0, P0 = tris(o.data), pieces(o.data)
    T, P, slots, uvs, masks = arrays[n]
    t0, t = tree(T0), tree(T)
    for k, z in enumerate(SEATS, 1):
        x = side * SEAT_X
        r0, y0 = radial(T0, x, z, FACE + 0.0005, FACE + HEAD + DRIVER)
        r, y = radial(T, x, z, FACE + 0.0005, FACE + HEAD + DRIVER)
        ray = t.ray_cast(Vector((x, FACE + 0.001, z)), Vector((0, 1, 0)), 0.8)
        old = t0.ray_cast(Vector((x, FACE + 0.001, z)), Vector((0, 1, 0)), 0.8)
        length = lambda hit: "open" if hit[0] is None else "%.1f mm" % ((hit[0].y - FACE) * 1000)
        say(ray[0] is None and r >= ROOM - 1e-5, n, "seat %d: centre line %s -> %s, free radius %.1f -> %.1f mm (nearest metal %.0f mm out)" % (k, length(old), length(ray), r0 * 1000, r * 1000, (y - FACE) * 1000))
        s0, s = sight(t0, x, z), sight(t, x, z)
        say(sum(b[0] for b in s) >= 0.9 * sum(a[0] for a in s0), n, "seat %d: eyes that see the head, standing %d -> %d of %d, crouched %d -> %d of %d" % (k, s0[0][0], s[0][0], s[0][1], s0[1][0], s[1][0], s[1][1]))
    a, b = T0.reshape(-1, 3), T.reshape(-1, 3)
    say(max(np.abs(a.min(0) - b.min(0)).max(), np.abs(a.max(0) - b.max(0)).max()) < 1e-5, n, "bounds", b.min(0).round(4).tolist(), b.max(0).round(4).tolist())
    same = sum(any(len(p[0]) == len(q[0]) and np.abs(p[0] - q[0]).max() < 2e-6 for q in P) for p in P0)
    say(same >= 11, n, "%d of the %d old pieces are untouched (11 must be: both foot plates, both pads with their sockets, the lower joint and its two struts)" % (same, len(P0)))
    out = lambda v: not ZONE[0] <= v[2] <= ZONE[1]
    drift = max([u.find_nearest(Vector(v))[3] for V, u in ((a, t), (b, t0)) for v in V if out(v)], default=0)
    say(drift < 1e-4, n, "outside heights %.2f to %.2f m the surface moved %.3f mm" % (*ZONE, drift * 1000))
    fresh = np.array([v for v in b if not out(v) and t0.find_nearest(Vector(v))[3] > 1e-5] or [[0, 0, 0]])
    lead = fresh[:, 1] - np.maximum(0.6572 + 0.124 * (fresh[:, 2] - 6.675), np.where(fresh[:, 2] > 7.0, 0.7392 + 0.0802 * (fresh[:, 2] - 7.48), 0))
    wide = np.abs(fresh[:, 0])
    say(len(fresh) > 1 and wide.min() >= WIDE[0] and wide.max() <= WIDE[1] and lead.max() < 0.0035 and fresh[:, 1].min() > 0.3489, n, "new metal: |X| %.4f to %.4f, from Y %.4f, at most %.1f mm ahead of the old chord fronts" % (wide.min(), wide.max(), fresh[:, 1].min(), lead.max() * 1000))
    v0, v = sum(p[1] for p in P0) * 1e6, sum(p[1] for p in P) * 1e6
    say(v >= 0.93 * v0, n, "metal %.0f -> %.0f cm3" % (v0, v))
    for y in (0.45, 0.50, 0.55):
        c0, c = section(T0, y), section(T, y)
        say(c >= 0.75 * c0, n, "metal cut %.0f mm out from the seats: %.0f -> %.0f mm2" % ((y - FACE) * 1000, c0, c))
    say(all(p[2] and p[1] > 0 and p[3] > 1e-9 for p in P), n, len(P), "closed pieces, all outward")
    say(len(T) <= 2600, n, "triangles %d -> %d" % (len(T0), len(T)))
    say(slots == [s.name for s in o.data.materials] and uvs == [u.name for u in o.data.uv_layers] and masks == [c.name for c in o.data.color_attributes], n, "materials, UV and mask layers", slots, uvs, masks)
    lo, hi = a.min(0) - 0.1, a.max(0) + 0.1
    for name, (co, faces) in sorted(near.items()):
        if (co.min(0) > hi).any() or (co.max(0) < lo).any():
            continue
        u = BVHTree.FromPolygons([tuple(p) for p in co], faces, all_triangles=True)

        def gap(own, points):
            return min([0.3] + [d for ps, w in ((co, own), (points, u)) for q in ps for d in [w.find_nearest(Vector(q), 0.3)[3]] if d is not None]) * 1000
        g0, g, x0, x1 = gap(t0, a), gap(t, b), len(t0.overlap(u)), len(t.overlap(u))
        if g < g0 - 0.05 or x1 > x0:
            say(x1 <= x0 and g >= 10, n, "nearer to %s: %.1f -> %.1f mm, crossing triangles %d -> %d" % (name, g0, g, x0, x1))

A, B = (arrays[n][0].reshape(-1, 3) for n in NAMES)
ta, tb = tree(arrays[NAMES[0]][0]), tree(arrays[NAMES[1]][0])
flip = np.array([-1, 1, 1])
twin = max(max(tb.find_nearest(Vector(v * flip))[3] for v in A), max(ta.find_nearest(Vector(v * flip))[3] for v in B))
say(twin < 2e-4, "B mirrors A within %.3f mm" % (twin * 1000))
print("FAIL: %d" % len(bad) if bad else "PASS")
sys.exit(bool(bad))
