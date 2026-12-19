"""Render a scratch tracing scene. Temporary textured planes stand in for viewport-only empties."""

import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trace_setup import ROOT, VIEWS, activate

scene = bpy.context.scene
refs = [o for o in scene.objects if o.type == "EMPTY" and "reference_view" in o]
assert refs
for ref in refs:
    key = ref["reference_view"]
    cam = next(o for o in scene.objects if o.type == "CAMERA" and o.get("reference_view") == key)
    activate(scene, cam)
    bpy.context.view_layer.update()
    w, h = ref.data.size
    assert ref.data.packed_file and ref.empty_display_size == max(w, h)
    for a, b in [(0, 0), (1, 0), (1, 1), (0, 1)]:
        p = ref.matrix_world @ Vector(((a - 0.5) * w, (b - 0.5) * h, 0))
        u, v, _ = world_to_camera_view(scene, cam, p)
        assert max(abs(u - a) * w, abs(v - b) * h) < 0.01, (key, u, v)
    u, v, _ = world_to_camera_view(scene, cam, Vector((0, 0, 0)))
    spec = VIEWS[key]
    assert abs(u * w + spec["crop_px"][0] - spec["centre_x_px"]) < 0.01
    assert abs((1 - v) * h + spec["crop_px"][1] - spec["zero_row_px"]) < 0.01
    print("Verified projection", key)
if "--check-only" in sys.argv:
    sys.exit(0)


def material(name, colour):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    emit = tree.nodes.new("ShaderNodeEmission")
    emit.inputs[0].default_value = (*colour, 1)
    tree.links.new(emit.outputs[0], tree.nodes.get("Material Output").inputs[0])
    return mat, emit


def lines(name, colour, segments, radius):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = radius
    data.materials.append(material(name, colour)[0])
    for start, end in segments:
        line = data.splines.new("POLY")
        line.points.add(1)
        line.points[0].co = (*start, 1)
        line.points[1].co = (*end, 1)
    scene.collection.objects.link(bpy.data.objects.new(name, data))


for ref in refs:
    if ref["reference_view"] not in ("leg_front", "leg_side"):
        continue
    w, h = ref.data.size
    bpy.ops.mesh.primitive_plane_add(size=1)
    board = bpy.context.object
    board.matrix_world = ref.matrix_world
    board.scale.x *= w
    board.scale.y *= h
    bpy.context.view_layer.update()
    mat, emit = material(ref.name, (1, 1, 1))
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = ref.data
    mat.node_tree.links.new(tex.outputs[0], emit.inputs[0])
    board.data.materials.append(mat)
    corners = [
        board.matrix_world @ Vector((a * 0.5, b * 0.5, 0))
        for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]
    lines("Reference frame", (0.05, 0.69, 0.86), zip(corners, corners[1:] + corners[:1]), 0.015)

grid = []
for n in range(-20, 21):
    if n:
        grid.extend([((n, -20, 0), (n, 20, 0)), ((-20, n, 0), (20, n, 0))])
lines("Metre grid", (0.115, 0.148, 0.18), grid, 0.006)
lines("X", (0.65, 0.13, 0.10), [((-20, 0, 0), (20, 0, 0))], 0.011)
lines("Y", (0.09, 0.54, 0.24), [((0, -20, 0), (0, 20, 0))], 0.011)
scene.world = bpy.data.worlds.new("Viewport")
scene.world.color = (0.036, 0.053, 0.075)
bpy.ops.object.camera_add(location=(16, 17, 10))
cam = scene.camera = bpy.context.object
cam.rotation_euler = (Vector((0, 0, 4.8)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.type = "ORTHO"
cam.data.ortho_scale = 13
scene.render.engine = "CYCLES"
scene.cycles.samples = 6
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 2
scene.render.resolution_x, scene.render.resolution_y = 1200, 1200
scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = 0
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 96
scene.render.filepath = str(ROOT / "baseline/tracing.jpg")
bpy.ops.render.render(write_still=True)
