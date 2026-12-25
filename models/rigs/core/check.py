"""Check the three core GLB as exported: nothing loose, normals outward, sizes in metres.

    blender -b --factory-startup --python-exit-code 1 --python models/rigs/core/check.py

Each GLB is imported alone. Every closed island (plate, bolt, pin, hose...)
must touch or cut into another island, and all islands must form one
connected piece, so no part floats. Islands must be closed with outward
normals (positive signed volume). Writes output/manifest.csv and exits 1 on
any failure.
"""
import csv
from math import cos, radians, sin
from itertools import combinations

import numpy as np
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
TOUCH = .0015   # an island within 1.5 mm of another counts as touching


def godot(v):
    return Vector((v.x, v.z, -v.y))


def islands_of(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    # glTF splits vertices at hard edges; weld them back to recover closed islands.
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-6)
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    bm.faces.index_update()
    seen, result = set(), []
    # Two closed islands welded along a shared edge give it 4 faces; only an
    # odd face count is a hole.
    nonmanifold = sum(1 for e in bm.edges if len(e.link_faces) % 2)
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, group = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop()
            group.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        verts = sorted({v.index for g in group for v in g.verts})
        remap = {i: k for k, i in enumerate(verts)}
        co = [bm.verts[i].co.copy() for i in verts]
        polys = [[remap[v.index] for v in g.verts] for g in group]
        vol = 0.0
        for poly in polys:
            a = co[poly[0]]
            for i in range(1, len(poly)-1):
                vol += a.dot(co[poly[i]].cross(co[poly[i+1]]))/6
        lo = Vector([min(c[i] for c in co) for i in range(3)])
        hi = Vector([max(c[i] for c in co) for i in range(3)])
        result.append(dict(obj=o.name, co=co, bvh=BVHTree.FromPolygons(co, polys), vol=vol,
                           lo=lo, hi=hi, faces=len(polys), polys=polys,
                           material=o.data.materials[group[0].material_index].name))
    bm.free()
    return result, nonmanifold


def touching(a, b):
    if any(a["lo"][i] > b["hi"][i] + TOUCH or b["lo"][i] > a["hi"][i] + TOUCH for i in range(3)):
        return False
    if a["bvh"].overlap(b["bvh"]):
        return True
    small, big = (a, b) if len(a["co"]) < len(b["co"]) else (b, a)
    for c in small["co"]:
        if big["bvh"].find_nearest(c, TOUCH)[0] is not None:
            return True
    for c in big["co"]:
        if small["bvh"].find_nearest(c, TOUCH)[0] is not None:
            return True
    return False


def check(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    objs = list(bpy.context.scene.objects)
    meshes = [o for o in objs if o.type == 'MESH']
    isl, nonman, tris = [], 0, 0
    for o in meshes:
        r, n = islands_of(o)
        isl += r
        nonman += n
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
    parent = list(range(len(isl)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(len(isl)):
        for j in range(i+1, len(isl)):
            if find(i) != find(j) and touching(isl[i], isl[j]):
                parent[find(i)] = find(j)
    groups = {}
    for i in range(len(isl)):
        groups.setdefault(find(i), []).append(i)
    for o in meshes:
        ids = [i for i, k in enumerate(isl) if k["obj"] == o.name]
        remaining = set(ids)
        components = 0
        while remaining:
            components += 1
            stack = [remaining.pop()]
            while stack:
                k = isl[stack.pop()]
                linked = {i for i in remaining if touching(k, isl[i])}
                stack.extend(linked)
                remaining -= linked
        assert components == (2 if o.name == "Lift" else 1), (o.name, components)
    inspect_model(path.stem, objs, isl, tris)
    inverted = [k for k in isl if k["vol"] <= 0]
    lo = Vector([min(k["lo"][i] for k in isl) for i in range(3)])
    hi = Vector([max(k["hi"][i] for k in isl) for i in range(3)])
    glo, ghi = godot(lo), godot(hi)
    size = Vector([abs(ghi[i]-glo[i]) for i in range(3)])
    gmin = Vector([min(glo[i], ghi[i]) for i in range(3)])
    nodes = []
    for o in sorted(objs, key=lambda o: o.name):
        loc = godot(o.matrix_world.translation)
        nodes.append(f"{o.name}{'*' if o.type == 'EMPTY' else ''}@({loc.x:+.3f},{loc.y:+.3f},{loc.z:+.3f})")
    loose = []
    if len(groups) > 1:
        main = max(groups.values(), key=len)
        for g in groups.values():
            if g is not main:
                c = isl[g[0]]
                ctr = godot((c["lo"]+c["hi"])/2)
                loose.append(f"{c['obj']} island near ({ctr.x:+.3f},{ctr.y:+.3f},{ctr.z:+.3f}) x{len(g)}")
    ok = len(groups) == 1 and not inverted and nonman == 0
    return dict(name=path.stem, ok=ok, tris=tris, islands=len(isl), pieces=len(groups),
                inverted=len(inverted), nonmanifold=nonman, size=size, min=gmin,
                materials=sorted({m.name for o in meshes for m in o.data.materials}),
                nodes=nodes, loose=loose)


def main():
    rows, failed = [], False
    for name in ("bridge", "clamps", "yoke"):
        path = OUT/f"core_{name}.glb"
        r = check(path)
        rows.append(r)
        flag = "PASS" if r["ok"] else "FAIL"
        failed |= not r["ok"]
        s = r["size"]
        print(f"{flag} {r['name']:22s} {r['tris']:5d} tris  {r['islands']:3d} islands  "
              f"{r['pieces']} piece(s)  inverted {r['inverted']}  open edges {r['nonmanifold']}  "
              f"size {s.x:.3f} x {s.y:.3f} x {s.z:.3f} m")
        for line in r["loose"][:8]:
            print("     loose:", line)
        print("     nodes:", " ".join(r["nodes"]))
    with open(OUT/"manifest.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["glb", "triangles", "islands", "pieces", "size_x_m", "size_y_m", "size_z_m",
                    "min_x_m", "min_y_m", "min_z_m", "materials", "nodes"])
        for r in rows:
            s, m = r["size"], r["min"]
            w.writerow([r["name"] + ".glb", r["tris"], r["islands"], r["pieces"],
                        f"{s.x:.3f}", f"{s.y:.3f}", f"{s.z:.3f}", f"{m.x:.3f}", f"{m.y:.3f}", f"{m.z:.3f}",
                        " ".join(r["materials"]), " ".join(r["nodes"])])
    assert not failed, "Kit checks failed"
    crane_motion()
    print("ALL PASS")


# Imported world-space vertices in metres. Keep a separate copy across Blender resets.
crane = {}
ZERO = (0., 0., 0.)
TOL = .001001


def near(actual, expected):
    assert np.max(np.abs(np.asarray(actual)-expected)) <= TOL, (actual, expected)


def bounds(v):
    return np.concatenate([v.min(axis=0), v.max(axis=0)])


def expect(parts, lo, hi, mat=None):
    box = np.array((*lo, *hi))
    candidates = [a for a in parts if not mat or a["material"] == mat]
    a = min(candidates, key=lambda k: max(abs(bounds(k["v"])-box)))
    near(bounds(a["v"]), box)
    return a["v"]


def mesh(parts):
    vs, fs, offset = [], [], 0
    for a in parts:
        vs.append(a["v"])
        fs.append(np.array(a["polys"])+offset)
        offset += len(a["v"])
    return np.vstack(vs), np.vstack(fs)


def tree(m, delta=ZERO):
    return BVHTree.FromPolygons((m[0]+delta).tolist(), m[1].tolist(), all_triangles=True)


def separate(trees):
    for (a, x), (b, y) in combinations(trees.items(), 2):
        hit = x.overlap(y)
        assert not hit, (a, b, hit[:3])


def polar(r, a, z):
    return (r*cos(radians(a)), r*sin(radians(a)), z)


def obstacle(r0, r1, a, b, front, rear):
    # Tessellate circular boundaries to <0.006 mm chord error.
    verts, faces = [], []
    for t in np.linspace(a, b, int((b-a)*2)+1):
        n = len(verts)
        verts.extend(polar(r, t, z) for r, z in ((r0, front), (r1, front), (r1, rear), (r0, rear)))
        if n:
            for j in range(4):
                k = (j+1)%4
                faces.append((n+j-4, n+k-4, n+k, n+j))
        elif b-a < 360:
            faces.append((0, 1, 2, 3))
    if b-a < 360:
        faces.append(tuple(range(n, n+4)))
    return BVHTree.FromPolygons(verts, faces)


def minimum_radius(m):
    # Minimise over projected edges, including chords between arc samples.
    v, f = m
    edges = v[f, :2]
    d = np.roll(edges, -1, axis=1)-edges
    t = np.clip(-(edges*d).sum(2)/np.maximum((d*d).sum(2), 1e-20), 0, 1)
    return np.linalg.norm(edges+d*t[:, :, None], axis=2).min()


def clamp_motion(nodes, beam, hub):
    fixed = tree(nodes["Base"])
    home = obstacle(.0001, .42, 0, 360, -.57, 1.03)
    lid = obstacle(.0001, .48, 0, 180, -.57, 1.03)
    ring = obstacle(.001, .47, 0, 360, 1.03, 1.14)
    def pose(y, angle):
        c, s = cos(radians(angle)), sin(radians(angle))
        shift = np.array((.58*(c-1), y, -.58*s))
        placed = {"Base": nodes["Base"]}
        for name, (vertices, faces) in nodes.items():
            if name == "Base":
                continue
            if name.startswith("Arm"):
                z = -.35 if name == "Arm_1" else .75
                pivot = np.array((-.58, .47, z))
                v = (vertices-pivot) @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) + pivot + (0, y, 0)
                axis = pivot+(.58*c, y, -.58*s)
                near(axis, shift+(0, .47, z))
            else:
                v = vertices + (shift if name == "Bar" else (0, y, 0))
            placed[name] = (v, faces)
        moving = {k: tree(m) for k, m in placed.items() if k != "Base"}
        try:
            separate(dict(moving, Base=fixed))
            for name, item in dict(moving, Base=fixed).items():
                assert not item.overlap(ring), name
                if y == .25:
                    assert not item.overlap(lid), name
                if y == 0 and name.startswith("Arm"):
                    # At home only the rubber tangent line may bear on the drum.
                    assert minimum_radius(placed[name]) >= .419999
                else:
                    assert not item.overlap(home), name
        except AssertionError as e:
            raise AssertionError((y, angle, e.args)) from e
        if 82 <= angle <= 98:
            near((beam+shift)[:, 1].min() - (hub[:, 1].max()+y), .02)
        return placed
    for mm in [*range(0, 251, 20), 250]:
        pose(mm/1000, 0)
    for angle in sorted({*range(0, 101, 5), 82, 98}):
        parked = pose(.25, angle)
    clearance = min(minimum_radius(m) for m in parked.values())-.42
    assert clearance >= .09, clearance
    print(f"Clamp rise and swing clear, parked radial clearance {clearance*1000:.2f} mm")


def check_clamps(by_node, nodes):
    base = by_node["Base"]
    v = nodes["Base"][0]
    assert max(v[v[:, 1] > -.45, 0]) <= -.519999
    # Also intersect every crossing triangle edge with the keep-out plane.
    t = v[nodes["Base"][1]]
    d = np.roll(t, -1, axis=1)-t
    mask = (t[:, :, 1] <= -.45) & ((t+d)[:, :, 1] > -.45)
    cut = t[mask]+d[mask]*((-.45-t[mask, 1])/d[mask, 1])[:, None]
    assert max(cut[:, 0]) <= -.519999
    expect(base, (-.409, -.59, .058), (-.291, -.574, .342))
    assert sum(a["material"] == "rubber" and np.ptp(a["v"][:, 2]) > .25 for a in base) == 4
    bar = by_node["Bar"]
    tie = expect(bar, (-.03, .56, -.66), (.03, .62, .75), "yellow")
    expect(bar, (-.015, .2, -.66), (.015, .567, -.63))
    expect(bar, (-.16, .344, -.661), (.16, .376, -.629), "graphite")
    for i, z in enumerate((-.35, .75), 1):
        sleeve = [a for a in base if abs(a["v"][:, 2].mean()-z) < .11]
        near(bounds(mesh(sleeve)[0])[[1, 4]], [-.71, .3])
        expect(base, (-.625, -.666, z-.045), (-.535, .264, z+.045))
        expect(base, (-.426, -.709, z-.102), (-.41, -.591, z+.102))
        rod = expect(by_node["Lift"], (-.61, -.4002, z-.03), (-.55, .3998, z+.03))
        near(np.hypot(rod[:, 0]+.58, rod[:, 2]-z)*2, .06)
        arm = by_node[f"Arm_{i}"]
        expect(arm, (-.635, .4, z-.055), (-.525, .54, z+.055))
        near(bounds(mesh(arm)[0])[[1, 4]], [.40, .54])
        pad = expect(arm, (-.06, .42, z-.075), (.06, .47, z+.075), "rubber")
        flat = pad[abs(pad[:, 1]-.42) < 1e-6]
        assert min(flat[:, 0]) < 0 < max(flat[:, 0])
        assert minimum_radius(mesh([a for a in arm if a["material"] != "rubber"])) > .42
        expect(arm, (-.06, .47, z-.075), (.06, .482, z+.075), "steel")
        expect(arm, (-.1, .482, z-.04), (.05, .54, z+.04), "yellow")
        beam = max(arm, key=lambda a: np.ptp(a["v"][:, 0]))["v"]
        near(bounds(beam)[[1, 2, 4, 5]], [.42, z-.05, .54, z+.05])
        expect(bar, (-.013, .483, z-.013), (.013, .564, z+.013))
    hub = np.vstack([a["v"] for a in by_node["Arm_1"] if a["v"][:, 0].max() < -.52])
    clamp_motion(nodes, tie, hub)


def arc_size(v, r0, r1, start, end, z0, z1):
    x, y, z = v.T
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    near([r.min(), r.max(), z.min(), z.max()], [r0, r1, z0, z1])
    near([a.min()*r1, a.max()*r1], [radians(start)*r1, radians(end)*r1])


def check_crane(name, parts, m):
    crane[name] = m
    v = m[0]
    if name == "Yoke":
        expect(parts, (-.06, .485, 1.20), (.06, .605, 1.29), "deep_slate")
        near(v[:, 1].max(), .64)
        arch = max(parts, key=lambda a: np.ptp(a["v"][:, 0]))
        arc_size(arch["v"], .5, .59, 38.6, 141.4, 1.16, 1.20)
        assert minimum_radius(mesh([arch])) >= .499
        for a in parts:
            if a["v"][:, 1].max() > .610001:
                assert a["v"][:, 1].min() > .6
            if minimum_radius(mesh([a])) < .48:
                x, y, z = a["v"].T
                theta = np.degrees(np.arctan2(y, abs(x)))
                assert theta.min() >= 38.59 and theta.max() <= 51.41 and z.min() >= 1.039999
    else:
        near(bounds(v), [-.48*cos(radians(41)), .29, -.17, .48, .61, -.07])
        expect(parts, (-.35, .55, -.17), (.35, .61, -.13))
        handle = [a for a in parts if a["v"][:, 0].min() >= .35999]
        near(bounds(mesh(handle)[0]), [.36, .29, -.17, .48, .35, -.13])
    for sign in (-1, 1):
        side = [a for a in parts if a["v"][:, 0].mean()*sign > .2]
        if name == "Yoke":
            finger = min(side, key=lambda a: a["v"][:, 2].min())
            web = max(side, key=lambda a: np.ptp(a["v"][:, 1]))
            f = finger["v"]*[sign, 1, 1]
            arc_size(f, .424, .466, 38.6, 51.4, 1.04, 1.16)
            arc_size(web["v"]*[sign, 1, 1], .424, .5, 38.6, 51.4, 1.16, 1.2)
            tip = f[f[:, 2] < 1.041]
            near(np.unique(f[:, 2])[1], 1.046)
            arc_size(tip, .43, .46, 39.38, 50.65, 1.04, 1.04)
            bearing = f[(f[:, 2] > 1.045) & (np.arctan2(f[:, 1], f[:, 0]) > radians(51))]
            assert len(bearing) == 4
            travel = bearing[:, 0]*np.tan(radians(52))-bearing[:, 1]
            assert max(abs(travel-.008)) < .000002, travel
        else:
            shoe = [a for a in side if np.ptp(a["v"][:, 2]) > .099]
            assert len(shoe) == 2
            arc_size(mesh(shoe)[0]*[sign, 1, 1], .458, .480, 41, 53, -.17, -.07)
            leg = max(side, key=lambda a: np.ptp(a["v"][:, 1]))
            near(bounds(leg["v"]*[sign, 1, 1])[[0, 3, 4]], [.28, .34, .553])


def crane_motion():
    targets = [obstacle(.0001, .42, 0, 360, -.57, 1.14),
               obstacle(.0001, .075, 0, 360, 1.14, 1.28)]
    targets.extend(obstacle(.42, .455, a, b, -.25, -.05) for a, b in [(39, 54), (126, 141)])
    ring = [obstacle(.42, .47, a, b, 1.03, 1.14) for a, b in [(52, 128), (142, 398)]]
    path = [(mm, 140) for mm in range(800, -1, -20)] + [(0, mm) for mm in range(120, -1, -20)]
    for y, z in path:
        placed = {name: tree(m, (0, y/1000, z/1000)) for name, m in crane.items()}
        separate(placed)
        for name, obj in placed.items():
            for i, target in enumerate(targets+ring):
                assert not target.overlap(obj), (name, y, z, i)
    for lift in (.00799, .00801):
        hook = tree(crane["Yoke"], (0, lift, 0))
        assert bool(hook.overlap(ring[0])) == (lift > .008)
    print(f"Crane clear at {len(path)} poses. Both upper notch contacts at 8.00 mm.")


def inspect_model(name, objs, islands, tris):
    for a in islands:
        a["v"] = np.array([godot(c) for c in a["co"]])
    by_node = {o.name: [a for a in islands if a["obj"] == o.name] for o in objs if o.type == "MESH"}
    nodes = {k: mesh(v) for k, v in by_node.items()}
    if name == "core_clamps":
        assert tris <= 9000
        spec = {"Base": (None, ZERO), "Lift": ("Base", ZERO), "Bar": ("Lift", ZERO),
                "Arm_1": ("Lift", (-.58, .47, -.35)), "Arm_2": ("Lift", (-.58, .47, .75)),
                "Hand": ("Bar", (0, .36, -.645))}
        check_clamps(by_node, nodes)
    else:
        assert tris <= 3000
        root = name[5:].title()
        spec = {root: (None, ZERO), "Line": (root, (0, .545, 1.245) if root == "Yoke" else (0, .58, -.15))}
        if root == "Bridge":
            spec["Hand"] = (root, (.42, .32, -.15))
        check_crane(root, by_node[root], nodes[root])
    assert {o.name for o in objs} == set(spec)
    for o in objs:
        parent, location = spec[o.name]
        assert (o.parent.name if o.parent else None) == parent
        assert (o.type == "EMPTY") == (o.name in ("Hand", "Line"))
        near(godot(o.matrix_world.translation), location)


main()
