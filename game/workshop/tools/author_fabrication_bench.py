"""Rebuild with blender -b -t 2 --factory-startup -P game/workshop/tools/author_fabrication_bench.py

Append -- --bench-4 to rebuild the longer bench after author_workshop_blockout.py.
Metres, origin on floor at centre of the original 2.6 m width. Blender -Y faces the player (Godot +Z).
The magnetic stands, controls and loose starting builds are separate in Godot.
"""
import json
import sys
from math import pi
from pathlib import Path

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
assets = Path(__file__).resolve().parents[1] / "assets"
# The fixture grid and drawer stay centred on the stands. Extend the plate
# before boring it, so its triangulation follows the unchanged holes.
reach = 0.0
if "--bench-4" in sys.argv:
    hall = json.loads((assets / "workshop-layout.json").read_text())["workshop"]["parts_hall"]
    bench = next(b for b in hall["benches"] if b["id"] == "bench_4")
    reach = bench["reach"]
    assert abs(bench["x1"] - bench["x0"] - 2.6 - reach) < .0001

front = (pi / 2, 0, 0)
across = (0, pi / 2, 0)


def finish(name, rgb, metal, rough):
    mat = bpy.data.materials.new(name)
    mat.use_backface_culling = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    return mat


paint = finish("Safety orange", (.97, .175, .022), .12, .39)
steel = finish("Ground steel", (.48, .53, .59), .48, .38)
iron = finish("Gunmetal", (.066, .08, .10), .34, .48)
grip = finish("Rubber", (.016, .022, .025), .02, .65)
chrome = finish("Tool steel", (.67, .72, .77), .62, .29)


def bevel(obj, amount):
    mod = obj.modifiers.new("Edge break", "BEVEL")
    mod.width = amount
    mod.segments = 1
    mod.limit_method = "ANGLE"
    mod.angle_limit = .8
    bpy.ops.object.modifier_apply(modifier=mod.name)


def box(mat, xyz, size, edge=.003, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz)
    obj = bpy.context.object
    obj.data.materials.append(mat)
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if edge:
        bevel(obj, edge)
    obj.rotation_euler = rot
    return obj


def pin(mat, xyz, radius, length, rot=(0, 0, 0), sides=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius, depth=length,
                                       location=xyz, rotation=rot)
    obj = bpy.context.object
    obj.data.materials.append(mat)
    return obj


def cut(obj, cutter):
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new("Bore", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "MANIFOLD"
    mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def plate():
    slab = box(steel, (reach / 2, 0, .77), (2.6 + reach, .8, .06), .007)
    drill = pin(iron, (-1.2, -.3, .77), .014, .1, sides=12)
    for count, offset in [(25, (.1, 0, 0)), (7, (0, .1, 0))]:
        array = drill.modifiers.new("Fixture pattern", "ARRAY")
        array.count = count
        array.use_relative_offset = False
        array.use_constant_offset = True
        array.constant_offset_displace = offset
        bpy.ops.object.modifier_apply(modifier=array.name)
    cut(slab, drill)
    bevel(slab, .0014)
    # Dark underside of the tooling plate, visible down the bores.
    box(iron, (reach / 2, 0, .735), (2.53 + reach, .73, .01))


def trestle(side):
    shift = reach if side > 0 else 0.0
    x = side * 1.119 + shift
    for y in [-.25, .25]:
        pin(grip, (x, y, .012), .093, .024)
        pin(steel, (x, y, .032), .086, .016)
        pin(iron, (x, y, .055), .037, .03, sides=8)
        box(paint, (x, y, .401), (.232, .146, .578), .006)
        box(paint, (side * .898 + shift, y, .56), (.092, .106, .397),
            .005, (0, -side * pi / 4, 0))
    for z in [.091, .709]:
        box(paint, (x, 0, z), (.266, .678, .042), .005)
    box(paint, (x, 0, .192), (.12, .5, .09))
    box(iron, (side * 1.04 + shift, 0, .192), (.038, .095, .162))
    for z in [.131, .253]:
        pin(chrome, (side * 1.04 + shift, -.054, z), .011, .014, front, 6)
    for dx in [-.099, .099]:
        for z in [.124, .675]:
            pin(iron, (x + dx, -.329, z), .009, .012, front, 6)


def drawer():
    box(paint, (0, -.086, .644), (1.02, .55, .17), .006)
    box(grip, (0, -.365, .644), (.975, .009, .138))
    box(paint, (0, -.374, .644), (.959, .016, .122))
    for x in [-.149, .149]:
        box(iron, (x, -.386, .644), (.034, .014, .042))
    box(chrome, (0, -.393, .644), (.31, .014, .02))


def spanner(x, length, r):
    # Ring end hanging on a stud, open jaws facing down.
    pin(iron, (x, -.346, .607), .011, .048, front)
    pin(chrome, (x, -.374, .607), .016, .009, front, 6)
    ring = pin(chrome, (x, -.354, .607), r, .018, front, 24)
    cut(ring, pin(iron, ring.location, r * .66, .04, front, 12))
    bevel(ring, .0015)
    box(chrome, (x, -.354, .607 - length / 2), (r * .72, .014, length - r * 1.5))
    jaw = pin(chrome, (x, -.354, .607 - length), r * 1.16, .019, front, 16)
    cut(jaw, box(iron, (x, -.354, jaw.location.z - r * .6), (r * 1.23, .04, r * 1.9)))
    bevel(jaw, .001)


def clamp(x, bottom):
    box(steel, (x, -.354, .409), (.016, .021, .482))
    pin(iron, (x, -.332, .634), .011, .026, front)
    for z in [.634, bottom]:
        box(iron, (x - .029, -.354, z), (.098, .029, .025))
        pin(steel, (x, -.372, z), .007, .008, front)
    pin(chrome, (x - .058, -.354, bottom + .025), .007, .144)
    pin(iron, (x - .058, -.354, bottom + .101), .018, .011)
    pin(grip, (x - .058, -.354, bottom - .10), .019, .115)
    for z in [bottom - .047, bottom - .153]:
        pin(paint, (x - .058, -.354, z), .02, .012)


plate()
for side in [-1, 1]:
    trestle(side)
    box(paint, (reach / 2, side * .25, .694), (1.972 + reach, .082, .072))
box(iron, (reach / 2, 0, .192), (2.042 + reach, .082, .088), .005)
drawer()
clamp(-1.141, .473)
clamp(-1.034, .39)
for i in range(3):
    spanner(reach + 1.045 + i * .077, .36 - .044 * i, .034 - .004 * i)

# One mesh per bench length with one surface per finish.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.join()
bench = bpy.context.object
bench.name = bench.data.name = "FabricationBench"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
assert all(abs(a - b) < .0001 for a, b in zip(bench.dimensions, (2.6 + reach, .8, .8)))
out = assets / ("fabrication-bench-4.glb" if reach else "fabrication-bench.glb")
bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_yup=True)
