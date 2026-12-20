"""Temporary square-pixel knee studies in leg coordinates. Never save display poses."""

import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
r = scene.render
r.engine = "CYCLES"
r.resolution_percentage = int(os.getenv("SCALE", "100"))
r.pixel_aspect_x = r.pixel_aspect_y = 1
r.use_crop_to_border = r.use_border = False
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGBA"
r.film_transparent = True
scene.cycles.samples = int(os.getenv("SPP", "12"))
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.19
world = bpy.data.worlds.new("Softbox")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.52, 0.57, 0.69, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.34
scene.world = world
lights = []
for i in range(3):
    light = bpy.data.lights.new("Area", "AREA")
    light.shape = "DISK"
    ob = bpy.data.objects.new("Softbox", light)
    scene.collection.objects.link(ob)
    lights.append(ob)
cam = bpy.data.objects.new("Study", bpy.data.cameras.new("Study"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
cam.data.sensor_fit = "VERTICAL"


def aim(location, target):
    cam.location = location
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )


def rig(target, settings):
    for ob, (power, size, location, tint) in zip(lights, settings):
        ob.data.energy = power
        ob.data.size = size
        ob.data.color = tint
        ob.location = location
        ob.rotation_euler = (
            (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()
        )


def render(name):
    if os.getenv("SHOTS") and name not in os.environ["SHOTS"].split():
        return
    r.filepath = str(
        root / os.environ.get("CAPTURE_DIR", "work/knee") / (name + ".png")
    )
    bpy.ops.render.render(write_still=True)


def study(name, direction, target, height=2.7, size=(1152, 1080)):
    aim(Vector(target) + Vector(direction).normalized() * 15, target)
    cam.data.ortho_scale = height
    r.resolution_x, r.resolution_y = size
    turn = Matrix.Rotation(math.atan2(-direction[0], direction[1]), 3, "Z")
    rig(
        target,
        [
            (pow, sz, Vector(target) + turn @ Vector(loc), tint)
            for pow, sz, loc, tint in [
                (970, 3, (3.1, 3.5, 4.4), (1, 0.94, 0.86)),
                (343, 3, (-4, 3.2, 1.7), (0.78, 0.87, 1)),
                (1080, 2.7, (-2.1, -3, 3.3), (1, 0.96, 0.92)),
            ]
        ],
    )
    render(name)


D = bpy.data
knee = list(D.collections["knee"].objects)
thigh = list(D.collections["thigh_armour"].objects)
context = list(D.collections["context"].objects)
objects = knee + thigh + context
origin = Vector((0, 0, 5.1))
poses = {o: o.matrix_world.copy() for o in objects}


def reset():
    for o, p in poses.items():
        o.matrix_world = p
        o.hide_render = False


# Isolate a seated pair for the thickness comparison. The earlier source
# uses the old family code and has no cylinder reserve.
fastener = next(o for o in thigh if o.name in ("LG-H36140__013", "S-36140__013"))
for o in objects:
    o.hide_render = o != fastener and o.name != "W-36__013"
study(
    "washer",
    (-1, 0, 0),
    Vector(fastener["seat_m"]) + Vector((0, -0.003, 0)),
    0.09,
    (1080, 900),
)
reset()
if "knee_cylinder_reserve" not in D.objects and os.getenv("SHOTS") == "washer":
    sys.exit(0)
study("cover", (-1, 0.065, 0.06), (-0.74, 0, 5.1), 0.77, (1080, 900))
for o in knee:
    if o.name == "LG-330__001" or o["owner"] == "LG-330__001":
        o.hide_render = True
study("bore", (-1, 0.065, 0.06), (-0.74, 0, 5.1), 0.77, (1080, 900))
reset()
study("rake", (-0.86, -1, 0.29), (0, 0, 5.32))
study("above", (-0.26, -0.55, 1.7), (0, 0, 8.28), 3, (1450, 1392))
for name, d in [("front", (0, 1, 0)), ("side", (1, 0, 0)), ("back", (0, -1, 0))]:
    study(name, d, (0, 0, 5.32))
for o in knee:
    o.hide_render = True
for o in context:
    if o.name.startswith(("LG-345", "LG-346", "LG-100")):
        o.hide_render = True
study("rear", (-0.86, -1, 0.29), (0, 0, 7.07), 3.79, (1380, 1632))
reset()
for o in thigh + context:
    o.hide_render = True
study("joint", (-0.78, 1, 0.45), origin, 2, (1512, 1080))
for o in knee:
    if o["merge_group"] != "thigh_frame" and o["part_id"] != "LG-130":
        o.hide_render = True
# Hide the four bolts and washers normally seated above the missing spar.
for o in knee:
    if o.get("axis") and o["owner"] == "LG-110-L__001":
        o.hide_render = True
study("fork", (0.87, 1, 0.55), (0, -0.08, 5.46), 2.28, (1420, 1080))
study("cap", (1, 0.085, 0.12), (0.54, 0, 5.10), 0.49, (1016, 918))
for o in context:
    if o.name.startswith("LG-100"):
        o.hide_render = False
study("stop", (-0.69, 1, 0.38), (-0.35, 0.26, 5.43), 0.62, (1340, 1040))
reset()
# Partially removed guard, supported independent of bearing cover.
for o in knee:
    if o["part_id"] == "LG-320-L" or o["owner"] == "LG-320-L__001":
        o.location.x -= 0.43 + (0.034 if o.name.startswith("S-") else 0)
study("mount", (-0.36, -1, 0.57), (-0.825, -0.4, 5.18), 1.28, (1536, 1080))
study("release", (0.48, -1, 0.19), (-1.04, -0.42, 5.12), 1.17, (1350, 1080))
reset()
for o in thigh + context:
    o.hide_render = True
for o in knee:
    p = o["owner"].split("__")[0] if o.get("axis") else o["part_id"]
    if p in ("LG-320-L", "LG-325-L", "LG-330", "LG-300"):
        s = (
            1
            if p == "LG-325-L" or o.name == "LG-330__002" or o["owner"] == "LG-330__002"
            else -1
        )
        x, y, angle = {
            "LG-300": (3.16, 0, 26),
            "LG-330": (s * 1.12, 0, s * 67),
            "LG-320-L": (-2.16, 0, 61),
            "LG-325-L": (2.09, 0, -110),
        }[p]
        c = Vector(
            (0, 0.78, 5.1)
            if p == "LG-300"
            else (s * 0.775, 0 if p == "LG-330" else -0.14, 5.1)
        )
        o.matrix_world = (
            Matrix.Translation((x, y, 5.1))
            @ Matrix.Rotation(math.radians(angle), 4, "Z")
            @ Matrix.Translation(-c)
            @ poses[o]
        )
study("exploded", (0, 1, 0.31), (0.5, 0, 5.2), 2.29, (3030, 968))
reset()


def swing(o, angle):
    o.matrix_world = (
        Matrix.Translation(origin)
        @ Matrix.Rotation(math.radians(-angle), 4, "X")
        @ Matrix.Translation(-origin)
        @ poses[o]
    )


for angle in (0, 60, 120):
    for o in knee + context:
        if o.get("rigid_body") == "shin" or o.name.startswith("LG-100"):
            swing(o, angle)
        if o.name.startswith("LG-34"):
            o.hide_render = True
    study(f"travel-{angle}", (-0.27, 1, -0.39), (0, 0, 5.24), 2.86, (850, 952))
study("flex", (-1, 0.31, 0.10), (0, -0.14, 5.41), 3.14, (1360, 1392))
reset()
for o in context:
    if o.name.startswith("LG-34"):
        o.hide_render = True
study("pad", (-1, 0.12, 0.17), (-0.8, 0.02, 6.1), 0.87, (1300, 1050))


# Reserve study. Render the same material and geometry twice with the front
# layers ghosted to show the clearance zone behind the installed assembly.
def translucent(m, fraction):
    tree = m.node_tree
    dest = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
    mix = tree.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = fraction
    tree.links.new(dest.inputs[0].links[0].from_socket, mix.inputs[1])
    tree.links.new(
        tree.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[2]
    )
    tree.links.new(mix.outputs[0], dest.inputs[0])


reserve = D.objects["knee_cylinder_reserve"]
reserve.users_collection[0].hide_render = False
reserve.hide_render = False
mat = D.materials.new("Drive clearance")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.012, 0.56, 0.99, 1)
bsdf.inputs["Emission Color"].default_value = (0, 0.35, 0.85, 1)
bsdf.inputs["Emission Strength"].default_value = 1.25
translucent(mat, 0.53)
reserve.data.materials.append(mat)
study("reserve-back", (0, -1, 0), (0, -0.18, 5.78), 3, (1152, 1200))
for o in thigh + context + knee:
    if (
        o.name.startswith(("LG-230", "LG-120", "LG-100", "LG-34"))
        or o in thigh
        or o.get("axis")
        or o["part_id"] in ("LG-320-L", "LG-330", "LG-140", "LG-130", "LG-135")
    ):
        o.hide_render = True
study("reserve-outer", (-1, -0.15, 0.17), (0, -0.18, 5.78), 3, (1152, 1200))
reserve.users_collection[0].hide_render = True
reset()
r.film_transparent = False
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
    (0, 0, 5.68),
    [
        (1210, 2.7, (-2.8, 3.6, 8.65), (1, 0.72, 0.45)),
        (728, 3.15, (-4.3, -2, 5.31), (0.47, 0.72, 1)),
        (1750, 2.25, (2.85, -1.66, 9.46), (0.72, 0.88, 1)),
    ],
)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.18
scene.view_settings.exposure = -0.73
cam.data.type = "PERSP"
cam.data.lens = 40
aim((-4.33, 4.67, 3.81), (-0.05, 0, 6.12))
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = 6.12
cam.data.dof.aperture_fstop = 0.82
r.resolution_x, r.resolution_y = 1440, 1800
render("hero")
