"""Check every rig-kit GLB as exported: nothing loose, normals outward, sizes in metres.

    blender -b --factory-startup --python-exit-code 1 --python models/rig-kit/check.py

Each GLB is imported alone. Every closed island (plate, bolt, pin, hose...)
must touch or cut into another island, and all islands must form one
connected piece, so no part floats. Islands must be closed with outward
normals (positive signed volume). Writes output/manifest.csv and exits 1 on
any failure.
"""
import csv
import sys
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
                           lo=lo, hi=hi, faces=len(polys)))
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
    for path in sorted(OUT.glob("*.glb")):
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
    print("ALL PASS" if not failed else "FAILURES")
    sys.exit(1 if failed else 0)


main()
