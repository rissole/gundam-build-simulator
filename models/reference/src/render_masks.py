"""Background Blender worker. Render opaque, unlit evaluated meshes in a clean scene."""

import fnmatch
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trace_setup import VIEWS, activate, axis, camera

folder = Path(sys.argv[-1])
job = json.loads((folder / "job.json").read_text())
source = bpy.context.scene
collections = [bpy.data.collections[name] for name in job["collection"]]
objects = set(source.objects)
for col in collections:
    if not any(o.type == "MESH" and o in objects for o in col.all_objects):
        raise ValueError(f"Empty or unrelated collection {col.name}")
if collections:
    objects &= {o for col in collections for o in col.all_objects}
objects = sorted(
    (
        o
        for o in objects
        if o.type == "MESH"
        and fnmatch.fnmatchcase(o.name, job["glob"])
        and not any(fnmatch.fnmatchcase(o.name, g) for g in job["exclude"])
    ),
    key=lambda o: o.name,
)
if not objects:
    raise ValueError("No matching meshes")
graph = bpy.context.evaluated_depsgraph_get()
scene = bpy.data.scenes.new("Silhouettes")
mat = bpy.data.materials.new("Opaque")
mat.use_nodes = True
mat.node_tree.nodes.clear()
emit = mat.node_tree.nodes.new("ShaderNodeEmission")
out = mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
mat.node_tree.links.new(emit.outputs[0], out.inputs["Surface"])
bounds = []
for obj in objects:
    evaluated = obj.evaluated_get(graph)
    mesh = bpy.data.meshes.new_from_object(evaluated, depsgraph=graph)
    mesh.materials.clear()
    mesh.materials.append(mat)
    copy = bpy.data.objects.new(obj.name, mesh)
    scene.collection.objects.link(copy)
    pose = evaluated.matrix_world.copy()
    pose.translation.x += job.get("offset_x_m", 0.0)
    mesh.transform(pose)
    bounds.extend(pose @ Vector(p) for p in evaluated.bound_box)

bpy.context.window.scene = scene
r = scene.render
r.engine = "CYCLES"
scene.cycles.samples = 1
scene.cycles.use_denoising = False
scene.cycles.pixel_filter_type = "GAUSSIAN"
r.filter_size = 0.01
r.film_transparent = True
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGBA"
result = {"mesh_count": len(objects), "padding": {}}
for key in job["views"]:
    v = VIEWS[key]
    left, top, end, bottom = v["crop_px"]
    right, up, look = map(axis, v["right_up_look"])
    sx, sy = v["px_per_m"]
    # Expand the raster without rescaling or re-centring, including oversize models.
    pad = 8
    for p in bounds:
        x = v["centre_x_px"] + p.dot(right) * sx
        y = v["zero_row_px"] - p.dot(up) * sy
        if not -59 < p.dot(look) < 189:
            raise ValueError("Geometry outside camera depth range")
        pad = max(pad, int(max(left - x, x - end, top - y, y - bottom)) + 8)
    if pad > 2048:
        raise ValueError("Geometry far outside crop. Check units and object selection.")
    result["padding"][key] = pad
    activate(scene, camera(scene.collection, key, pad))
    r.filepath = str(folder / f"{key}.png")
    bpy.ops.render.render(write_still=True)
(folder / "render.json").write_text(json.dumps(result))
