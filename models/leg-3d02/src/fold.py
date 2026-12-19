"""Retopology notes as Blender edits on the five saved common volumes.
Keep the original volumes as unlinked mesh data. Work in leg-local metres.
"""

import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
assert Path(bpy.data.filepath) == root / "work/r2/traced.blend"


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
    ob = bpy.data.objects[pid + "__001"]
    mesh = ob.data
    assert mesh.name == pid + " | folded skin" and len(mesh.materials) == 2
    mesh.clear_geometry()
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


# R2. The centre of the knee opening stays on the fork. Bias the top
# towards the outer leg. Trim both sides to the same seam in profile.
front = []
for sign, side, rear in [(-1, "LG-210-L", "LG-220-L"), (1, "LG-215-L", "LG-225-L")]:
    outer = sign < 0

    def handed(rows, sign=sign):
        return [[(sign * x, y, z) for x, y, z in row] for row in rows]

    # Corrections to the back trace at the leading edge of the side.
    stations = [
        (5.75, 0.063, 0.001),
        (6.06, 0.041, -0.043),
        (6.35, 0.018, -0.074),
        (6.60, 0.035, -0.075),
        (7.68, 0.160, 0.000),
        (8.10, 0.148, -0.009),
        (8.50, 0.211, 0.012),
    ]
    cheek, cover, wing = [], [], []
    for z, outward, inward in stations:
        _, w, _, seam = cut(side, z)
        w += outward if outer else inward
        seam += 0.014
        if z == 8.50:
            seam = 0.133
        # The lower ends fold over the exposed knee cylinders.
        if z == 5.75:
            end, y = w - 0.045, -0.164
        else:
            l, r, aft, _ = cut(rear, z)
            # Centre the channel on the guard. Turn the long faces
            # around the aft corner before they meet the side skins.
            l -= 0.028
            if z <= 8.10:
                r += 0.105 if outer else 0.052
            else:
                r += 0.056 if outer else -0.071
            if z < 6.6:
                r = min(r, w - 0.125)
                l -= 0.055
            d = {
                6.06: -aft + 0.048,
                6.35: -aft + 0.029,
                6.60: -aft + 0.015,
                7.68: 1.0,
                8.10: 0.935,
                8.50: 0.827,
            }[z]
            cover.append(
                [
                    (l, -d + 0.098, z),
                    (l, -d + 0.033, z),
                    (l + 0.038, -d, z),
                    (r - 0.060, -d, z),
                    (r, -d + 0.065, z),
                ]
            )
            end, y = r + 0.034, -d + 0.087
        if z == 6.06:
            # Keep the leading skirt ahead of the outboard pipe,
            # sweeping back to the cover alongside the upper drive eye.
            end = w - 0.047
            y = -0.325
        if z == 6.35:
            end = max(end, 0.731)
        cheek.append(
            [
                (w - 0.078, seam + 0.105, z),
                (w - 0.078, seam, z),
                (w, seam, z),
                (w - 0.013, seam + 0.51 * (y - seam), z),
                (w - 0.036, seam + 0.79 * (y - seam), z),
                (end, y, z),
                (end - 0.038, y + 0.092, z),
                (end - 0.113, y + 0.092, z),
            ]
        )

        if z == 5.75:
            wing.extend(
                [
                    [
                        (0.32, 0.655, 5.987),
                        (0.452, 0.517, 5.797),
                        (w - 0.132, 0.404, 5.72),
                        (w - 0.082, 0.243, 5.72),
                        (w - 0.060, 0.148, z),
                    ],
                    [
                        (0.32, 0.720, 5.987),
                        (0.483, 0.573, 5.797),
                        (w - 0.081, 0.441, 5.72),
                        (w - 0.016, 0.259, 5.72),
                        (w, 0.148, z),
                    ],
                ]
            )
        elif z == 8.50:
            wing.extend(
                [
                    [
                        (0.372, 0.870, 8.431),
                        (0.595, 0.859, 8.518),
                        (w - 0.066, 0.673, 8.493),
                        (w - 0.024, 0.429, 8.47),
                        (w, 0.196, 8.46),
                    ],
                    [
                        (0.372, 0.807, 8.431),
                        (0.570, 0.800, 8.518),
                        (w - 0.115, 0.651, 8.493),
                        (w - 0.074, 0.414, 8.47),
                        (w - 0.055, 0.196, 8.46),
                    ],
                ]
            )
        else:
            _, span, y0, nose = cut("LG-200", z)
            c = {6.06: 0.347, 6.35: 0.371, 6.60: 0.397, 7.68: 0.485, 8.10: 0.496}[z]
            shoulder = span * 0.74
            if outer:
                c += 0.048
                shoulder += 0.065
            else:
                shoulder -= 0.040
            d = {7.68: 1.000, 8.10: 0.952}.get(z, nose)
            wing.append(
                [
                    (c, d, z),
                    (shoulder, d - 0.137, z),
                    (w - 0.086, d - 0.347, z),
                    (w - 0.021, 0.296, z),
                    (w, y0 + 0.051, z),
                ]
            )
    front.append(handed(wing))
    shell(rear, handed(cover), (0, -1, 0))
    # End the hidden laps before the drive fittings and the crown.
    omitted = {(j, i) for j in (0, 1, 2, 5) for i in (5, 6)}
    omitted.update((j, i) for j in (0, 5) for i in (0, 1))
    shell(side, handed(cheek), (sign, 0, 0), backing=(0, 6), omit=omitted)

shell("LG-200", [a[::-1] + b for a, b in zip(*front)], (0, 1, 0))
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "work/r2/fitted.blend"), compress=True)
