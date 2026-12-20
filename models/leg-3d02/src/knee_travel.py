"""Measure clearance on evaluated triangles in mm. Run from the model directory."""

import ctypes as ct
import hashlib
import json
import math
from pathlib import Path

import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]
lib = ct.CDLL(str(root / "work/q2/mesh.so"))
ptr = ct.c_void_p
lib.index_mesh.argtypes = [ptr, ct.c_int]
lib.index_mesh.restype = ptr
lib.distance_mm.argtypes = [ptr, ptr, ct.c_int, ptr]
lib.distance_mm.restype = ct.c_double
lib.release_mesh.argtypes = [ptr]
lib.release_mesh.restype = None
D = bpy.data
g = bpy.context.evaluated_depsgraph_get()
K = list(D.collections["knee"].objects)
T = list(D.collections["thigh_armour"].objects)
C = list(D.collections["context"].objects)
L = list(D.collections["Clearance | LG-01 calf"].objects)
R = D.objects["knee_cylinder_reserve"]
boss = next(o for o in C if o.name.startswith("LG-100"))
pivot = np.array([0.0, 0.0, 5100.0])


def mesh(o, mode="all"):
    m = o.evaluated_get(g).data
    p = np.array([o.matrix_world @ v.co for v in m.vertices]) * 1000 - pivot
    ids = np.array([tuple(t.vertices) for t in m.loop_triangles])
    if mode != "all":
        marked = np.array(
            [
                any(o.vertex_groups[v.group].name == "02a" for v in x.groups)
                for x in m.vertices
            ]
        )
        ids = ids[(marked[ids].all(1)) == (mode == "new")]
    return p[ids]


parts = {o: mesh(o) for o in K + T + C + L + [R]}


def together(objs):
    return np.concatenate([parts[o] for o in objs])


def assembly(o):
    return together([o] + [a for a in K + T if a.get("axis") and a["owner"] == o.name])


def turn(a):
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def coords(x):
    return np.round(x + pivot, 3).tolist()


def gap(m, f, sweep=False, margin=0):
    # Search each degree, refine the best neighbourhood and any interval whose
    # maximum arc motion could consume the observed gap.
    if len(f) < len(m):
        other = gap(f, m, -int(sweep), margin)
        a = turn(-other["deg"] * int(sweep))
        other["points_mm"] = [
            coords((np.array(q) - pivot) @ a.T) for q in other["points_mm"][::-1]
        ]
        return other
    index = lib.index_mesh(f.ctypes.data, len(f))
    table = {}

    def sample(angle):
        if angle not in table:
            x = np.ascontiguousarray(m @ turn(angle * int(sweep))) if angle else m
            p = np.empty((2, 3))
            d = lib.distance_mm(index, x.ctypes.data, len(x), p.ctypes.data)
            table[angle] = (d, p)
        return table[angle][0]

    sample(0)
    if sweep:
        vals = [sample(i) for i in range(121)]
        for i in [int(np.argmin(vals))]:
            if (i == 0 or vals[i] < vals[i - 1] - 1e-6) and (
                i == 120 or vals[i] <= vals[i + 1] + 1e-6
            ):
                for k in range(max(0, 20 * i - 19), min(2400, 20 * i + 19) + 1):
                    sample(k / 20)
        radius = np.linalg.norm(m[:, :, 1:], axis=2).max()

        def interval(a, b):
            if (
                min(sample(a), sample(b))
                > margin + radius * math.radians(b - a) / 2 + 0.001
            ):
                return
            if b - a <= 0.01:
                assert margin == 0, ("unresolved reserve", a, b)
                return
            mid = (a + b) / 2
            interval(a, mid)
            interval(mid, b)

        for i in range(120):
            interval(i, i + 1)
    lib.release_mesh(index)
    a = min(table, key=lambda t: table[t][0])
    return dict(
        mm=round(table[a][0], 3),
        deg=a,
        points_mm=coords(table[a][1]),
        samples=len(table),
    )


def penetration(m, angles):
    # Max signed depth of sampled surface into the cut box. Include broad
    # faces by tessellating triangles whose boxes enter the reserved region.
    samples = []
    for a in angles:
        t = m @ turn(a) if a else m
        depth = 0
        best = None
        while len(t):
            lo = t.min(1)
            hi = t.max(1)
            keep = (
                (lo < [330 - depth, -depth, 1900 - depth])
                & (hi > [-330 + depth, -650 + depth, -400 + depth])
            ).all(1)
            keep &= (
                np.linalg.norm(np.maximum(abs(lo[:, 1:]), abs(hi[:, 1:])), axis=1)
                > 260 + depth
            )
            t = t[keep]
            if not len(t):
                break
            p = t.reshape(-1, 3)
            x, y, z = p.T
            r = np.hypot(y, z)
            ds = np.stack(
                [330 - abs(x), -y, y + 650, z + 400, 1900 - z, r - 260], axis=1
            )
            d = ds.min(1)
            i = d.argmax()
            if d[i] > depth:
                depth = d[i]
                q = p[i].copy()
                j = ds[i].argmin()
                if j == 5:
                    q[1:] *= 260 / r[i]
                else:
                    q[[0, 1, 1, 2, 2][j]] = [
                        math.copysign(330, q[0]),
                        0,
                        -650,
                        -400,
                        1900,
                    ][j]
                best = [coords(p[i]), coords(q)]
            edges = np.roll(t, -1, axis=1) - t
            lengths = (edges * edges).sum(2)
            pick = lengths.max(1) > 16
            if not pick.any():
                break
            a0 = lengths[pick].argmax(1)
            u, v, w = t[pick][
                np.arange(pick.sum())[:, None], (a0[:, None] + [0, 1, 2]) % 3
            ].transpose(1, 0, 2)
            mid = (u + v) * 0.5
            t = np.concatenate([np.stack([u, mid, w], 1), np.stack([mid, v, w], 1)])
        if best:
            samples.append(dict(depth_mm=round(depth, 3), deg=a, points_mm=best))
    if samples:
        return max(samples, key=lambda x: x["depth_mm"])


report = {
    "sha256": hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    "reserve": {},
    "existing": {},
    "flex": {},
}


def emit(section, name, row):
    report[section][name] = row
    print(section, name, row.get("mm", row.get("depth_mm")), row.get("deg"), flush=True)


for o in K + T + [boss]:
    if (
        o in T
        and o.get("axis")
        and o["part_id"] not in ["W-36", "S-36140"]
        and o["owner"].startswith(("LG-26", "LG-27"))
    ):
        continue
    if o in T and not o.get("axis") and not o.get("armor"):
        continue
    if (
        o in K
        and o.get("axis")
        and o["owner"].split("__")[0]
        not in ["LG-330", "LG-155", "LG-320-L", "LG-325-L"]
    ):
        continue
    if (
        o in K
        and not o.get("axis")
        and not o.name.startswith(("LG-110", "LG-155", "LG-310", "LG-32", "LG-330"))
    ):
        continue
    new = o == boss or o.name.startswith(("LG-110", "LG-310"))
    m = mesh(o, "new") if new else parts[o]
    emit(
        "reserve",
        o.name + (" additions" if new else ""),
        gap(m, parts[R], o == boss or o.get("rigid_body") == "shin", 25),
    )
for o in C + K + T:
    if o.name.startswith(
        ("LG-320", "LG-325", "LG-330", "LG-155", "H-12040", "H-24070")
    ):
        continue
    m = (
        mesh(o, "old")
        if o == boss or o.name.startswith(("LG-110", "LG-310"))
        else parts[o]
    )
    moving = o == boss or o.get("rigid_body") == "shin"
    if abs(m[:, :, 0]).min() > 330 and np.ptp(np.sign(m[:, :, 0])) == 0:
        continue
    angles = range(121) if moving else [0]
    row = penetration(m, angles)
    if row:
        if moving:
            row["neutral"] = penetration(m, [0])
        emit("existing", o.name, row)


def compare(a, b, rotate=True):
    emit("flex", a.name + " / " + b.name, gap(assembly(a), assembly(b), rotate))


for a in K:
    if a.get("axis"):
        continue
    if a.name.startswith(("LG-320", "LG-325", "LG-330")):
        for c in L:
            compare(c, a)
        for p in T:
            if p.get("armor"):
                compare(a, p, False)
    if a.name.startswith(("LG-300", "LG-310")):
        for f in K + T:
            if f.get("axis"):
                continue
            if (
                f in T
                and f.get("armor")
                or f in K
                and f.get("rigid_body") == "thigh"
                and not f.name.startswith("LG-135")
            ):
                compare(a, f)
for a in L + [boss]:
    compare(a, D.objects["LG-110-L__001"])
for o in K:
    if o["part_id"] == "LG-155":
        compare(boss, o)
        for ang in [-0.1, 0, 0.01, 0.1, 0.5, 1, 120]:
            emit(
                "flex",
                "land " + o.name + " " + str(ang),
                gap(mesh(boss, "new") @ turn(ang), parts[o]),
            )
for o in K:
    if o["part_id"] in ["LG-320-L", "LG-325-L", "LG-330"]:
        emit(
            "flex",
            o.name + " / legacy drives neutral",
            gap(assembly(o), together([p for p in C if p.name.startswith("LG-34")])),
        )
pin = np.array(
    [[-124, -464, 2300], [-124, -804, 2300], [-124, -634, 2300]], dtype=float
)
emit("flex", "rear pin centreline / thigh kit", gap(pin[None], together(T)))
assert report["flex"]["rear pin centreline / thigh kit"]["mm"] > 80
report["rear_pin_context"] = {
    o.name: gap(pin[None], parts[o])
    for o in C
    if o.name.startswith(("LG-120", "LG-230", "LG-250"))
}


# A capsule also includes points in front of the pin. Clip to the
# withdrawal interval to distinguish a spherical end from a flat face.
def clip_triangles(triangles, axis, planes):
    for tri in triangles:
        poly = list(tri)
        for side, limit in planes:
            cut = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                inside = side * (a[axis] - limit) <= 0
                if inside:
                    cut.append(a)
                if inside != (side * (b[axis] - limit) <= 0):
                    cut.append(a + (b - a) * ((limit - a[axis]) / (b[axis] - a[axis])))
            poly = cut
        for j in range(2, len(poly)):
            yield [poly[0], poly[j - 1], poly[j]]


guard = next(o for o in C if o.name.startswith("LG-230"))
clipped = np.array(list(clip_triangles(parts[guard], 1, [(1, -464), (-1, -804)])))
report["rear_pin_LG230_flat_radial"] = gap(pin[None], clipped) if len(clipped) else None
# Enclose the R460 stop cage and R530 socket in a straight
# cylinder from Z 8380. Coordinates inside the distance kernel are knee-relative.
crown = np.array(list(clip_triangles(together(T), 2, [(-1, 3280)])))
ball_axis = np.array([[[0.0, 0.0, 3280.0], [0.0, 0.0, 4500.0], [0.0, 0.0, 4100.0]]])
report["crown_radial_from_Z8380"] = gap(ball_axis, crown)
assert report["crown_radial_from_Z8380"]["mm"] > 530
# The R680 retaining halves start 430 mm below the ball centre.
report["ring_vertical_clearance_mm"] = round(
    float(9200 - 430 - pivot[2] - crown[:, :, 2].max()), 3
)
assert report["ring_vertical_clearance_mm"] > 0
report["sweep"] = {
    "range_deg": [0, 120],
    "step_deg": 1,
    "refinement_deg": 0.05,
    "reserve_bound_mm": 25,
    "intrusion_surface_pitch_mm": 4,
}

(root / "output/knee/travel.json").write_text(json.dumps(report, indent=2) + "\n")

assert min(r["mm"] for r in report["reserve"].values()) >= 25
for k, r in report["flex"].items():
    if k.startswith("land "):
        if float(k.split()[-1]) > 0:
            assert r["mm"] > 0
        else:
            assert r["mm"] < 0.001
    elif k.startswith("LG-100") and "LG-155" in k:
        assert r["mm"] < 0.001 and r["deg"] == 0
    else:
        assert r["mm"] > 0, k
