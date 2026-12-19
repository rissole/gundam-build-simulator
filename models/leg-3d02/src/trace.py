"""Revision 2 tracing session on the existing scene. XY below are pixels of the packed crops, top left origin."""

import json
import sys
from pathlib import Path

import bmesh
import bpy

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root.parent / "reference/src"))
from trace_setup import VIEWS, activate, axis, projection

assert Path(bpy.data.filepath) == root / "leg-3d02.blend"
(root / "work/r2").mkdir(parents=True, exist_ok=True)
for key in ("leg_front", "leg_side", "leg_back"):
    centre, rot, look, w, h, width, height = projection(VIEWS[key])
    cam, ref = [bpy.data.objects[prefix + key] for prefix in ("Ortho ", "Trace ")]
    cam.data.ortho_scale = width
    cam.location = centre - look * 60
    cam["pixel_ratio_y_over_x"] = (height / h) / (width / w)
    ref.scale = (width / w, height / h, 1)
    ref.location = centre + look * 3
activate(bpy.context.scene, bpy.data.objects["Ortho leg_front"])
# The front wrap ends on the slant through the side view. The two claws
# flank the ochre knee. Omit the applied black rails and hardware.
nose = [
    (49, 130),
    (68, 109),
    (92, 109),
    (96, 116),
    (165, 116),
    (169, 109),
    (191, 109),
    (211, 129),
    (228, 142),
    (238, 181),
    (218, 287),
    (209, 309),
    (198, 349),
    (175, 351),
    (164, 319),
    (97, 319),
    (85, 351),
    (62, 349),
    (52, 310),
    (38, 288),
    (22, 181),
    (32, 141),
]
wrap = [
    (157, 100),
    (166, 100),
    (223, 122),
    (232, 145),
    (240, 189),
    (220, 311),
    (208, 321),
    (185, 336),
    (157, 339),
    (145, 144),
]
# Side drawing has one visible flank. Follow each shoulder and heel separately
# on the back view. Its left edge is the outer (-X) side.
flank = [
    (90, 111),
    (112, 103),
    (155, 100),
    (144, 144),
    (156, 338),
    (129, 341),
    (103, 314),
    (90, 309),
    (67, 187),
    (72, 155),
]
# Carry the back cover's outside edge across the corner break.
# The flank starts underneath it, and runs down past the cutaway.
outer = [
    (60, 118),
    (62, 120),
    (56, 186),
    (62, 291),
    (75, 319),
    (75, 350),
    (63, 348),
    (49, 314),
    (39, 295),
    (26, 238),
    (26, 159),
]
inner = [
    (206, 117),
    (204, 121),
    (210, 186),
    (204, 291),
    (191, 319),
    (192, 350),
    (204, 347),
    (218, 313),
    (227, 295),
    (241, 238),
    (241, 159),
]
port = [
    (71, 109),
    (99, 109),
    (104, 114),
    (104, 268),
    (81, 321),
    (74, 321),
    (60, 294),
    (54, 187),
    (60, 120),
]
star = [
    (165, 109),
    (197, 109),
    (207, 122),
    (212, 187),
    (206, 294),
    (193, 321),
    (186, 321),
    (162, 268),
    (162, 114),
]
heel = [
    (90, 112),
    (107, 107),
    (87, 157),
    (103, 309),
    (92, 325),
    (81, 314),
    (45, 177),
    (51, 165),
    (68, 132),
]


def prism(key, outline):
    view = VIEWS["leg_" + key]
    u, up, look = map(axis, view["right_up_look"])
    left, top = view["crop_px"][:2]
    sx, sy = view["px_per_m"]
    path = [
        u * ((x + left - view["centre_x_px"]) / sx)
        + up * ((view["zero_row_px"] - y - top) / sy)
        for x, y in outline
    ]
    bm = bmesh.new()
    ring = [bm.verts.new(p - look * 2) for p in path]
    face = bm.faces.new(ring)
    extruded = bmesh.ops.extrude_face_region(bm, geom=[face])["geom"]
    bmesh.ops.translate(
        bm,
        verts=[v for v in extruded if isinstance(v, bmesh.types.BMVert)],
        vec=look * 4,
    )
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new(key)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(key, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


for pid, view, a, b in [
    ("LG-200", "front", nose, wrap),
    ("LG-210-L", "back", outer, flank),
    ("LG-215-L", "back", inner, flank),
    ("LG-220-L", "back", port, heel),
    ("LG-225-L", "back", star, heel),
]:
    first = prism(view, a)
    second = prism("side", b)
    mod = first.modifiers.new("Common volume", "BOOLEAN")
    mod.solver = "EXACT"
    mod.operation = "INTERSECT"
    mod.object = second
    graph = bpy.context.evaluated_depsgraph_get()
    blank = bpy.data.meshes.new_from_object(first.evaluated_get(graph), depsgraph=graph)
    name = bpy.data.objects[pid + "__001"]["trace_mesh"]
    old = bpy.data.meshes[name]
    assert old.use_fake_user and old.users == 1
    bpy.data.meshes.remove(old)
    blank.name = name
    blank.use_fake_user = True
    blank["crop_outlines_px"] = json.dumps({view: a, "side": b})
    bm = bmesh.new()
    bm.from_mesh(blank)
    assert bm.calc_volume() > 0 and all(e.is_manifold for e in bm.edges)
    print(blank.name, len(bm.verts), bm.calc_volume())
    bm.free()
    for o in (first, second):
        mesh = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(mesh)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "work/r2/traced.blend"), compress=True)
