"""Temporary square-pixel render rig and exploded plate study. Never save these transforms."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root.parent / "reference/src"))
from trace_setup import VIEWS, axis

(root / "work/r2").mkdir(parents=True, exist_ok=True)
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
    r.filepath = str(root / "work/r2" / f"{name}.png")
    bpy.ops.render.render(write_still=True)


# A single true-scale model column serves both sheets. Move to robot
# coordinates for the turnaround, using a camera centred on the left hip.
origin = Vector((-1.10, 0, 0))
objects = list(bpy.data.collections["thigh_armour"].objects) + list(
    bpy.data.collections["context"].objects
)
for ob in objects:
    assert not ob.parent
    ob.location += origin
r.use_border = r.use_crop_to_border = False
r.pixel_aspect_x = r.pixel_aspect_y = 1
r.resolution_percentage = 100
r.resolution_x, r.resolution_y = 864, 1296
cam = bpy.data.objects.new("Study", bpy.data.cameras.new("Study"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
cam.data.sensor_fit = "VERTICAL"
cam.data.ortho_scale = 4.5
for name, angle in [("front", 0), ("side", -90), ("back", 180)]:
    right, up, look = map(axis, VIEWS["robot_" + name]["right_up_look"])
    cam.location = origin + up * 7.60 - look * 24
    cam.rotation_euler = Matrix((right, up, -look)).transposed().to_euler()
    light_rig(Matrix.Rotation(math.radians(angle), 3, "Z"))
    for ob, _ in lights:
        ob.location += origin
    render(name)
for ob in objects:
    ob.location -= origin

# Arrange the five removed pieces around the spar, clocked toward the
# viewer so the two handed flanks and both returns can be compared.
r.resolution_x, r.resolution_y = 3000, 1200
cam.data.sensor_fit = "HORIZONTAL"
cam.data.ortho_scale = 12.5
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
        "LG-200": (4.64, -32),
        "LG-210-L": (2.32, -105),
        "LG-215-L": (-1.21, 108),
        "LG-220-L": (-3.33, -166),
        "LG-225-L": (-5.04, -166),
    }[ob["part_id"]]
    ob.rotation_euler.z = math.radians(turn)
    bpy.context.view_layer.update()
    xs = [(ob.matrix_world @ v.co).x for v in ob.data.vertices]
    ys = [(ob.matrix_world @ v.co).y for v in ob.data.vertices]
    ob.location.x = centre - (min(xs) + max(xs)) / 2
    ob.location.y = -(min(ys) + max(ys)) / 2
render("exploded")
