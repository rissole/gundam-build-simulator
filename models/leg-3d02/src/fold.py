"""Retopology notes as Blender edits on the five saved common volumes.
Keep the original volumes as unlinked mesh data. Work in leg-local metres.
"""

import csv
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
assert Path(bpy.data.filepath) == root / "leg-3d02.blend"
assert not bpy.data.collections.get("thigh_armour")
col = bpy.data.collections.new("thigh_armour")
bpy.context.scene.collection.children.link(col)
with (root.parents[1] / "design/legs/leg-components.csv").open() as f:
    specs = {
        r["part_id"] + ("-L" if r["handed"] == "yes" else ""): r
        for r in csv.DictReader(f)
        if r["category"] == "armor" and r["subassembly"] == "thigh"
    }


def finish(name, colour):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*colour, 1.0)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = 0.39
    shader.inputs["Metallic"].default_value = 0.22
    return mat


ivory = finish("Warm ivory | plain", (0.76, 0.707, 0.622))
inside = finish("Return | shadow", (0.052, 0.058, 0.065))


def cut(pid, z):
    """Cut the actual intersected blank. Return unsigned lateral and signed fore/aft bounds."""
    m = bpy.data.meshes[pid + " | traced intersection"]
    pts = []
    for e in m.edges:
        a, b = [m.vertices[i].co for i in e.vertices]
        if min(a.z, b.z) <= z <= max(a.z, b.z) and a.z != b.z:
            pts.append(a.lerp(b, (z - a.z) / (b.z - a.z)))
    x = [abs(p.x) for p in pts]
    y = [p.y for p in pts]
    return min(x), max(x), min(y), max(y)


def shell(pid, rows, normal, backing=(), omit=()):
    # Surface strips run across each fold. Keep long faces planar where
    # possible, split twisted corners on the shallower diagonal.
    mesh = bpy.data.meshes.new(pid + " | folded skin")
    n = len(rows[0])
    verts = [tuple(p) for row in rows for p in row]
    faces, mat = [], []
    for j in range(len(rows) - 1):
        for i in range(n - 1):
            if (j, i) in omit:
                continue
            k = j * n + i
            faces.append((k, k + 1, k + 1 + n, k + n))
            mat.append(int(i in backing))
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(ivory)
    mesh.materials.append(inside)
    for f, slot in zip(mesh.polygons, mat):
        f.material_index = slot
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(
        bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"
    )
    bm.normal_update()
    if max(bm.faces, key=lambda f: f.calc_area()).normal.dot(Vector(normal)) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.normal_update()
    warped = [
        f
        for f in bm.faces
        if max(abs((v.co - f.verts[0].co).dot(f.normal)) for v in f.verts) > 0.0005
    ]
    bmesh.ops.triangulate(bm, faces=warped, quad_method="BEAUTY")
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = e.calc_face_angle(0) < math.radians(15)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    ob = bpy.data.objects.new(pid + "__001", mesh)
    col.objects.link(ob)
    spec = specs[pid]
    for key, val in {
        "instance_id": ob.name,
        "part_id": pid,
        "part_name": spec["name"],
        "finish": spec["finish"],
        "armor": True,
        "merge_group": "thigh_armour_shell",
        "category": "armor",
        "subassembly": "thigh",
        "trace_mesh": pid + " | traced intersection",
    }.items():
        ob[key] = val
    wall = ob.modifiers.new("Plate wall | 32 mm", "SOLIDIFY")
    wall.thickness = 0.032
    wall.offset = -1
    wall.use_even_offset = True
    wall.use_quality_normals = True
    wall.material_offset = 1
    bevel = ob.modifiers.new("Broken edges | 3 mm", "BEVEL")
    bevel.width = 0.003
    bevel.segments = 1
    bevel.angle_limit = math.radians(19)
    bevel.harden_normals = True
    wn = ob.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    wn.keep_sharp = True
    wn.weight = 65


# LG-200. Pull the central lower edge above the knee and carry the two
# wings lower. Fold the last strip at the crown and toe back into the shell.
# z, width correction per wing, central half-face, shoulder, depth override
front = []
for z, dx, c, s, d in [
    (6.06, 0.063, 0.299, 0.471, None),
    (6.35, 0.023, 0.32, 0.494, None),
    (7.68, 0.082, 0.416, 0.636, 0.900),
    (8.10, 0.077, 0.425, 0.621, 0.881),
]:
    _, w, y, D = cut("LG-200", z)
    w += dx
    D = d or D
    front.append(
        [
            (c, D, z),
            (s, D - 0.132, z),
            (w - 0.079, D - 0.325, z),
            (w - 0.018, 0.275, z),
            (w, y + 0.052, z),
        ]
    )
# Diagonal corner leading to a clipped toe. Mirror around the broad centre.
front.insert(
    0,
    [
        (0.282, 0.666, 5.987),
        (0.42, 0.536, 5.797),
        (0.561, 0.416, 5.72),
        (0.618, 0.246, 5.72),
        (0.621, 0.139, 5.75),
    ],
)
front.insert(
    0,
    [
        (0.282, 0.603, 5.987),
        (0.389, 0.486, 5.797),
        (0.505, 0.378, 5.72),
        (0.561, 0.231, 5.72),
        (0.561, 0.139, 5.75),
    ],
)
# Swept crown leaves the service block and forward cartridge behind the brow.
front += [
    [
        (0.303, 0.851, 8.431),
        (0.518, 0.836, 8.518),
        (0.63, 0.64, 8.493),
        (0.661, 0.416, 8.47),
        (0.68, 0.258, 8.46),
    ],
    [
        (0.303, 0.788, 8.431),
        (0.493, 0.777, 8.518),
        (0.58, 0.618, 8.493),
        (0.613, 0.405, 8.47),
        (0.63, 0.258, 8.46),
    ],
]
shell(
    "LG-200", [[(-x, y, z) for x, y, z in row[::-1]] + row for row in front], (0, 1, 0)
)


# Aft split. The two vertical inner edges follow the guard opening. Chamfer
# into the narrow lower tips, leaving the drives exposed below the covers.
def rear_section(pid, z):
    l, r, y, _ = cut(pid, z)
    depth = {
        6.06: 0.727,
        6.35: 0.751,
        6.6: 0.792,
        7.68: 0.900,
        8.10: 0.876,
        8.50: 0.826,
    }[z]
    return l, r, min(-y + 0.050, depth) if z < 7 else depth


for sign, side, rear in [(-1, "LG-210-L", "LG-220-L"), (1, "LG-215-L", "LG-225-L")]:
    cover = []
    for z in (6.06, 6.35, 6.6, 7.68, 8.10, 8.50):
        l, r, d = rear_section(rear, z)
        if z == 8.50:
            r -= 0.055
        bevel = min(0.064, (r - l) * 0.25)
        cover.append(
            [
                (l, -d + 0.093, z),
                (l, -d + 0.032, z),
                (l + bevel, -d, z),
                (r - bevel, -d, z),
                (r, -d + min(0.064, bevel), z),
            ]
        )

    # Return into the cable channel; don't bridge it.
    def handed(rows, sign=sign):
        return [[(x * sign, y, z) for x, y, z in row] for row in rows]

    shell(rear, handed(cover), (0, -1, 0))

    # Side cheeks. A rebated tongue sits behind each adjoining panel.
    # Break away from the barrel and its hard line beneath the aft lap.
    cheek = []
    for z, correct in [
        (5.75, 0.031),
        (6.06, 0.001),
        (6.35, -0.019),
        (6.6, -0.017),
        (7.68, 0.072 if sign < 0 else 0.066),
        (8.10, 0.061),
        (8.50, 0.048),
    ]:
        _, w, _, seam = cut(side, z)
        w += correct
        seam += 0.032
        if z == 8.50:
            seam = -0.115
        if z < 6.6:
            y = {5.75: -0.135, 6.06: -0.236, 6.35: -0.273}[z]
            end = w - 0.037
        else:
            _, r, d = rear_section(rear, z)
            y = -d + 0.074
            end = r + 0.052
            if z == 8.50:
                y += 0.029
                end -= 0.044
        middle = seam + 0.55 * (y - seam)
        cheek.append(
            [
                (w - 0.068, seam + 0.105, z),
                (w - 0.068, seam, z),
                (w, seam, z),
                (w - 0.013, middle, z),
                (
                    max(w - 0.037, end + 0.063) if z >= 6.6 else w - 0.031,
                    seam + 0.87 * (y - seam),
                    z,
                ),
                (end, y, z),
                (end - 0.035, y + 0.108, z),
                (end - 0.109, y + 0.108, z),
            ]
        )
    # Stop the laps before the shoulder. Recess the outer
    # forward shoulder away from the oblique LG-240 cylinder path.
    if sign < 0:
        cheek[-2][2] = (0.835, -0.015, 8.10)
    else:
        cheek[-1][2] = (0.642, 0.117, 8.50)
    omitted = {(j, i) for j in (0, 1, 2) for i in (5, 6)}
    omitted.update((j, i) for j in (5,) for i in (5, 6))
    omitted.update((j, i) for j in (4, 5) for i in (0, 1))
    omitted.update((0, i) for i in (0, 1))
    shell(side, handed(cheek), (sign, 0, 0), backing=(0, 6), omit=omitted)

bpy.context.view_layer.update()
for o in bpy.context.selected_objects:
    o.select_set(False)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)
