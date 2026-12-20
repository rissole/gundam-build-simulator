"""Temporary square-pixel render rig and exploded plate study. Never save these transforms."""

import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root.parent / "reference/src"))
from trace_setup import VIEWS, axis

(root / "work/detail").mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
r = scene.render
r.engine = "CYCLES"
scene.cycles.samples = int(os.getenv("SPP", "16"))
scene.view_settings.exposure = -0.04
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
    (1120, 3.0, (3.4, 3.6, 4.4)),
    (325, 3.5, (-4, 3.2, 1.7)),
    (840, 2.5, (-2.1, -3, 3.3)),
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
    if (
        name
        not in os.environ.get(
            "SHOTS",
            "front side back exploded hero socket release face service outer grip inner stays",
        ).split()
    ):
        return
    r.filepath = str(
        root / os.environ.get("CAPTURE_DIR", "work/detail") / f"{name}.png"
    )
    bpy.ops.render.render(write_still=True)


# A single true-scale model column serves both sheets. Move to robot
# coordinates for the turnaround, using a camera centred on the left hip.
origin = Vector((-1.10, 0, 0))
objects = list(bpy.data.collections["thigh_armour"].objects) + list(
    bpy.data.collections["context"].objects
)
for ob in bpy.data.collections["knee"].objects:
    ob.hide_render = True
for ob in objects:
    assert not ob.parent
    ob.location += origin
r.use_border = r.use_crop_to_border = False
r.pixel_aspect_x = r.pixel_aspect_y = 1
r.resolution_percentage = int(os.getenv("SCALE", "100"))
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

poses = {o: o.matrix_world.copy() for o in objects}
offsets = {}
plates = {ob["part_id"]: ob for ob in objects if ob.get("trace_mesh")}
for part, (centre, turn) in {
    "LG-200": (4.64, -24),
    "LG-210-L": (2.32, -105),
    "LG-215-L": (-1.21, 108),
    "LG-220-L": (-3.33, -166),
    "LG-225-L": (-5.04, -166),
}.items():
    ob = plates[part]
    rotation = Matrix.Rotation(math.radians(turn), 4, "Z")
    pts = [rotation @ v.co for v in ob.data.vertices]
    x, y = [(max(a) + min(a)) / 2 for a in zip(*pts)][:2]
    offsets[part] = Matrix.Translation((centre - x, -y, 0)) @ rotation
for ob in objects:
    part = ob["part_id"] if ob.get("trace_mesh") else ob.get("owner", "").split("__")[0]
    ob.matrix_world = offsets.get(part, Matrix.Translation((0.58, 0, 0))) @ poses[ob]
render("exploded")
for ob in objects:
    ob.matrix_world = poses[ob]

# Oblique study of the service field and the corner wear strip.
cam.data.ortho_scale = 2.04
cam.location = (-4.70, 0.89, 8.74)
cam.rotation_euler = (
    (Vector((-1.01, -0.29, 7.66)) - cam.location).to_track_quat("-Z", "Y").to_euler()
)
r.resolution_x, r.resolution_y = 1200, 1500
cam.data.sensor_fit = "VERTICAL"
for ob, _ in lights:
    ob.data.energy /= 4
    ob.data.size /= 2
light_rig(Matrix.Rotation(math.radians(122), 3, "Z"))
render("service")
# Check the leading joint and look across the recessed grip.
for view, location, target, height in [
    ("outer", (-6.5, 0, 7.13), (-1, 0, 7.13), 3.16),
    ("grip", (-2.98, -3.02, 7.82), (-1.04, -0.605, 7.24), 1.05),
]:
    cam.data.ortho_scale = height
    cam.location = location
    cam.rotation_euler = (
        (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    )
    render(view)

# Matching profile and plate-off studies for the second repair review.
cam.data.ortho_scale = 3.16
cam.location = (6.5, 0, 7.13)
cam.rotation_euler = Vector((-1, 0, 0)).to_track_quat("-Z", "Y").to_euler()
light_rig(Matrix.Rotation(math.radians(-122), 3, "Z"))
render("inner")

hidden = [ob for ob in objects if ob.get("merge_group") == "thigh_armour_shell"]
for ob in hidden:
    ob.hide_render = True
cam.data.ortho_scale = 2.46
cam.location = (-4.7, -5.8, 8.3)
cam.rotation_euler = (
    (Vector((-0.08, -0.16, 7.1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
)
light_rig(Matrix.Rotation(math.radians(161), 3, "Z"))
render("stays")
for ob in hidden:
    ob.hide_render = False
cam.data.sensor_fit = "HORIZONTAL"

# Hold the rear outer cover off its seats. Back out all four screws to the
# captive position. The washers stay on the well seats.
for ob in objects:
    if ob == plates["LG-220-L"] or ob.get("owner") == "LG-220-L__001":
        ob.location.y -= 0.36
        if ob.name.startswith("S-36140"):
            ob.location.y -= 0.059


def aim(location, target):
    cam.location = location
    cam.rotation_euler = (
        (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    )


def rig(target, settings):
    for (ob, _), (power, size, location, tint) in zip(lights, settings):
        ob.data.energy = power
        ob.data.size = size
        ob.data.color = tint
        ob.location = location
        ob.rotation_euler = (
            (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()
        )


white = (1, 0.955, 0.90)
cool = (0.61, 0.78, 1)
r.resolution_x, r.resolution_y = 1560, 1040
r.film_transparent = False
scene.view_settings.exposure = -0.15
rig(
    (-0.5, -1.1, 7.93),
    [
        (90, 0.74, (-1.4, -1.66, 9.1), white),
        (60, 0.52, (-0.21, -1.08, 8.83), cool),
        (54, 0.66, (-1.31, -1.05, 7.38), white),
    ],
)
cam.data.ortho_scale = 1.18
aim((-0.53, -1.58, 9.94), (-0.52, -1.02, 7.94))
render("socket")
aim((-0.80, -0.96, 9.51), (-0.535, -1.045, 7.925))
cam.data.ortho_scale = 0.85
render("release")
aim((-1.2, -2.7, 8.26), (-0.50, -1.315, 7.927))
cam.data.ortho_scale = 0.664
render("face")
for ob in objects:
    ob.matrix_world = poses[ob]

# Temporary bay. At the actual leg datum the service deck is at 5.4 m.
# Catwalk handrails at 1.1 m and ladder rungs on 300 mm centres give scale.
bay = bpy.data.collections.new("Studio / high bay")
scene.collection.children.link(bay)


def finish(name, colour, power=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*colour, 1)
    bsdf.inputs["Roughness"].default_value = 0.46
    bsdf.inputs["Emission Color"].default_value = (*colour, 1)
    bsdf.inputs["Emission Strength"].default_value = power
    return m


wall = finish("Wall", (0.035, 0.06, 0.085))
beam = finish("Beam", (0.072, 0.097, 0.126))
shadow = finish("Shadow", (0.014, 0.019, 0.026))
rail = finish("Rail", (0.67, 0.27, 0.024))
strip = finish("Diffuser", (0.62, 0.87, 1), 6)
amber = finish("Beacon", (1, 0.26, 0.042), 4)


def bar(location, size, mat, tilt=0):
    x, y, z = (v * 0.5 for v in size)
    mesh = bpy.data.meshes.new("Bay")
    mesh.from_pydata(
        [(u, v, w) for u in (-x, x) for v in (-y, y) for w in (-z, z)],
        [],
        [
            (0, 1, 3, 2),
            (4, 6, 7, 5),
            (0, 4, 5, 1),
            (2, 3, 7, 6),
            (0, 2, 6, 4),
            (1, 5, 7, 3),
        ],
    )
    mesh.materials.append(mat)
    ob = bpy.data.objects.new("Bay", mesh)
    bay.objects.link(ob)
    ob.location = location
    ob.rotation_euler.y = tilt
    bevel = ob.modifiers.new("Edge", "BEVEL")
    bevel.width = min(0.013, min(size) * 0.16)
    bevel.segments = 2


bar((0, -7.1, 8), (38, 0.3, 20), wall)
bar((9, 0, 8), (0.6, 26, 20), wall)
for x in range(-9, 13, 3):
    bar((x, -6.7, 8), (0.48, 0.5, 19), beam)
    bar((x, -6.43, 8), (0.24, 0.08, 19), shadow)
    for z in (5, 10, 15):
        bar((x + 1.5, -6.55, z), (2.9, 0.14, 0.165), beam)
        bar((x + 1.5, -6.61, z + 2.5), (0.23, 0.23, 5.67), beam, 0.51)
        bar((x, -6.34, z - 1), (0.09, 0.07, 1.36), strip)
for level in (5.4, 10.15):
    bar((0, -3.42, level - 0.17), (26, 1.34, 0.34), beam)
    bar((0, -2.74, level - 0.14), (26, 0.06, 0.18), shadow)
    bar((0, -2.68, level - 0.057), (26, 0.038, 0.056), rail)
    for x in range(-8, 12):
        bar((x, -2.84, level + 0.54), (0.046, 0.05, 1.1), rail)
        bar((x, -2.695, level - 0.14), (0.135, 0.05, 0.056), amber)
        bar((x, -2.91, level - 0.53), (0.12, 0.19, 0.72), beam, 0.64)
    for h in (0.53, 1.1):
        bar((0, -2.84, level + h), (26, 0.05, 0.049), rail)
    for x in range(-8, 12, 3):
        bar((x, -3.07, level - 0.355), (1.78, 0.26, 0.03), strip)
for x in (-0.03, 0.54):
    bar((x, -2.55, 7.25), (0.055, 0.09, 6.4), beam)
for i in range(21):
    bar((0.255, -2.54, 4.2 + i * 0.30), (0.55, 0.052, 0.035), beam)
for x in (-1.78, 2.03, 5.83):
    bar((x, -4.06, 7), (0.46, 0.55, 16), shadow)
    bar((x, -3.77, 7), (0.5, 0.066, 16), beam)
    for z in (4.2, 8.65, 12.7):
        bar((x, -3.715, z), (0.15, 0.07, 1.4), strip)
        for dz in (-0.87, 0.87):
            bar((x, -3.77, z + dz), (0.58, 0.14, 0.15), shadow)
rig(
    (0, 0, 7.35),
    [
        (1160, 2.75, (-2.6, 3.3, 10.5), (1, 0.76, 0.51)),
        (575, 3.4, (-4.3, -2, 7.31), (0.47, 0.71, 1)),
        (1770, 2.35, (2.76, -2.1, 10.44), (0.73, 0.89, 1)),
    ],
)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.22
scene.view_settings.exposure = -0.73
cam.data.type = "PERSP"
cam.data.sensor_fit = "VERTICAL"
cam.data.lens = 37.8
aim((-5.34, 4.99, 5.18), (-0.08, 0, 7.14))
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = 6.85
cam.data.dof.aperture_fstop = 0.86
r.resolution_x, r.resolution_y = 1600, 2000
render("hero")
