"""Temporary calibrated render rig and exploded plate study. Never save these transforms."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root.parent / "reference/src"))
from trace_setup import VIEWS, activate

scene = bpy.context.scene
r = scene.render
r.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
r.film_transparent = True
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
world = bpy.data.worlds.new("Softbox")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.52, 0.57, 0.69, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.31
scene.world = world
lights = []
for power, size, offset in [
    (780, 3.0, (4.4, 2.6, 4.7)),
    (100, 3.5, (-4, 3.2, 1.7)),
    (680, 2.5, (-2.1, -3, 3.3)),
]:
    light = bpy.data.lights.new("Area", "AREA")
    light.energy = power
    light.shape = "DISK"
    light.size = size
    obj = bpy.data.objects.new("Area", light)
    scene.collection.objects.link(obj)
    lights.append((obj, Vector(offset)))


def light_rig(turn):
    for ob, p in lights:
        v = turn @ p
        ob.location = v + Vector((0, 0, 7.25))
        ob.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()


def render(name):
    r.filepath = str(root / "work" / f"{name}.png")
    bpy.ops.render.render(write_still=True)


for name, angle in [("front", 0), ("side", -90), ("back", 180)]:
    key = "leg_" + name
    cam = bpy.data.objects["Ortho " + key]
    activate(scene, cam)
    r.resolution_percentage = 300
    r.use_border = r.use_crop_to_border = True
    w, h = cam["resolution"]
    cx = VIEWS[key]["centre_x_px"] - VIEWS[key]["crop_px"][0]
    r.border_min_x = (cx - 130) / w
    r.border_max_x = (cx + 130) / w
    r.border_min_y = 1 - 368 / h
    r.border_max_y = 1 - 12 / h
    light_rig(Matrix.Rotation(math.radians(angle), 3, "Z"))
    render(name)

# Arrange the five removed pieces around the spar, clocked toward the
# viewer so the two handed flanks and both returns can be compared.
r.use_border = r.use_crop_to_border = False
r.pixel_aspect_x = r.pixel_aspect_y = 1
r.resolution_percentage = 100
r.resolution_x, r.resolution_y = 2760, 1104
cam = bpy.data.objects.new("Study", bpy.data.cameras.new("Study"))
scene.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 11.5
cam.location = (0, 24, 10.45)
cam.rotation_euler = (
    (Vector((0, 0, 7.46)) - cam.location).to_track_quat("-Z", "Y").to_euler()
)
scene.camera = cam
for ob, p in lights:
    ob.data.energy *= 4
    ob.data.size *= 2
    v = p * 2
    ob.location = v + Vector((0, 0, 7.25))
    ob.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
for ob in bpy.data.collections["context"].objects:
    ob.location.x += 0.58
for ob in bpy.data.collections["thigh_armour"].objects:
    centre, turn = {
        "LG-200": (4.26, -37),
        "LG-210-L": (2.13, -105),
        "LG-215-L": (-1.14, 108),
        "LG-220-L": (-3.17, -164),
        "LG-225-L": (-4.65, -164),
    }[ob["part_id"]]
    ob.rotation_euler.z = math.radians(turn)
    bpy.context.view_layer.update()
    xs = [(ob.matrix_world @ v.co).x for v in ob.data.vertices]
    ys = [(ob.matrix_world @ v.co).y for v in ob.data.vertices]
    ob.location.x = centre - (min(xs) + max(xs)) / 2
    ob.location.y = -(min(ys) + max(ys)) / 2
render("exploded")
