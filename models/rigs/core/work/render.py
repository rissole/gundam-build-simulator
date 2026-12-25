"""Five proof views of the exported files. Run after check.py in the same Blender invocation."""
import bpy
import math
import numpy as np
import sys
from pathlib import Path
from mathutils import Vector
from importlib.util import spec_from_file_location, module_from_spec

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parents[1]
spec = spec_from_file_location("core", here/"build.py")
core = module_from_spec(spec)
spec.loader.exec_module(core)
kit = core.kit
xyz = lambda v: Vector(kit.xyz(v))
out = here/"output"
sheet = np.full((1192, 1600, 4), .96, dtype=np.float32)
sheet[:, :, 3] = 1


def view(n, x, y, w, h, camera, aim, width):
    kit.reset()
    for name in (["clamps"] if n < 3 else ["bridge", "yoke"] if n==3 else ["yoke"]):
        bpy.ops.import_scene.gltf(filepath=str(out/f"core_{name}.glb"))
    objects = bpy.data.objects
    if n == 1:
        objects["Lift"].location.z = .25
        a = math.radians(100)
        for k in ("Arm_1", "Arm_2"):
            objects[k].rotation_mode = 'XYZ'
            objects[k].rotation_euler.z = a
        objects["Bar"].location = xyz((.58*(math.cos(a)-1), 0, -.58*math.sin(a)))
    drum = kit.Part()
    drum.lathe("slate", (0, 0, 0), core.Z, [(-.57, .412), (-.562, .42), (1.13, .42)], 128)
    if n == 1:
        core.sector(drum, "slate", .419, .48, 0, 180, -.57, 1.03, 80, .003)
    if n == 3:
        for a, b in [(39, 54), (126, 141)]:
            core.sector(drum, "deep_slate", .418, .455, a, b, -.25, -.05, 16, .002)
    for a, b in [(52, 128), (142, 398)]:
        core.sector(drum, "deep_slate", .416, .47, a, b, 1.03, 1.14, round((b-a)/2), .002)
    drum.rod("slate", (0, 0, 1.12), (0, 0, 1.28), .075, 48)
    drum.bolt((0, .445, 1.14), core.Z, .018, .012)
    kit.obj("Fixture", drum)
    for mat, color in [("slate", (.27, .295, .32)), ("deep_slate", (.14, .162, .18))]:
        kit.MATS[mat].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.world = bpy.data.worlds.new("Diffuse")
    scene.world.use_nodes = True
    world = scene.world.node_tree
    env = world.nodes["Background"]
    env.inputs[0].default_value = (.52, .56, .61, 1)
    camera_ray = world.nodes.new("ShaderNodeLightPath")
    blend = world.nodes.new("ShaderNodeMixRGB")
    blend.inputs[1].default_value = (.52, .56, .61, 1)
    blend.inputs[2].default_value = (.39, .43, .46, 1)
    world.links.new(camera_ray.outputs["Is Camera Ray"], blend.inputs[0])
    world.links.new(blend.outputs[0], env.inputs[0])
    def point(o, pos):
        o.location = xyz(pos)
        o.rotation_euler = (xyz(aim)-o.location).to_track_quat('-Z', 'Y').to_euler()
    for pos, energy, size in [((2.2, 3, -2.8), 290, 3), ((-2.6, 1.8, .7), 220, 2),
                              ((1.2, 2.2, 3.1), 240, 2.5)]:
        bpy.ops.object.light_add(type='AREA')
        light = bpy.context.object
        light.data.energy = energy
        light.data.shape = 'DISK'
        light.data.size = size
        point(light, pos)
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.object
    point(scene.camera, camera)
    cam = scene.camera.data
    cam.sensor_fit = 'HORIZONTAL'
    if n == 2:
        cam.lens = 36*(xyz(camera)-xyz(aim)).length/width
    else:
        cam.type = 'ORTHO'
        cam.ortho_scale = width
        if n in (0, 1, 3):
            bpy.context.view_layer.update()
            inv = scene.camera.matrix_world.inverted()
            verts = np.array([inv @ (o.matrix_world @ v.co)
                              for o in scene.objects if o.type == "MESH" for v in o.data.vertices])
            mid = (verts.min(axis=0)+verts.max(axis=0))*.5
            scene.camera.location += scene.camera.rotation_euler.to_matrix() @ Vector((mid[0], mid[1], 0))
            cam.ortho_scale = max(np.ptp(verts[:, 0]), np.ptp(verts[:, 1])*w/h)*1.11
    path = here/"work"/f"view{n}.png"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    frame = bpy.data.images.load(str(path))
    frame.colorspace_settings.name = 'Non-Color'
    pixels = np.empty(w*h*4, dtype=np.float32)
    frame.pixels.foreach_get(pixels)
    sheet[1192-y-h:1192-y, x:x+w] = pixels.reshape(h, w, 4)
    path.unlink()


view(0, 0, 0, 555, 620, (2.4, 1.65, -2.8), (-.18, -.04, .23), 2.08)
view(1, 561, 0, 555, 620, (-3.6, 1.25, -2.45), (-.20, .065, -.05), 2.39)
view(2, 1122, 0, 478, 620, (1.30, .33, -.85), (0, .365, -.614), .565)
view(3, 0, 626, 838, 566, (3.4, 1.75, 2.45), (0, .13, .34), 2.22)
view(4, 844, 626, 756, 566, (.16, .34, 4.3), (0, .326, 1.18), 1.17)
result = bpy.data.images.new("Five views", width=1600, height=1192, alpha=False)
result.colorspace_settings.name = 'Non-Color'
result.pixels.foreach_set(sheet.ravel())
result.filepath_raw = str(out/"contact-sheet.jpg")
result.file_format = 'JPEG'
result.save(quality=95)
print("Rendered five views")
