"""Headless orthographic studio views of the waist and workshop primitives."""
import bpy
from mathutils import Vector


def studio():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 5
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 94
    scene.world = bpy.data.worlds.new('softbox')
    scene.world.color = (.43,.49,.56)
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    for xyz,power,size,color in [((3,2,5),660,4,(1,.87,.72)),((-4,1,2),390,3,(.8,.9,1)),
                                 ((1,-3,3),880,3,(1,.96,.87))]:
        bpy.ops.object.light_add(type='AREA',location=xyz)
        lamp = bpy.context.object
        lamp.data.energy = power
        lamp.data.color = color
        lamp.data.shape = 'DISK'
        lamp.data.size = size
        lamp.rotation_euler = (-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.object
    scene.camera.data.type = 'ORTHO'
    return scene


def photo(scene,path,objects,w=800,h=600,direction=(3,5,3),scale=None,centre=None):
    cam = scene.camera
    cam.rotation_euler = Vector(direction).to_track_quat('Z','Y').to_euler()
    bpy.context.view_layer.update()
    basis = cam.rotation_euler.to_matrix()
    pts = [basis.transposed() @ (o.matrix_world @ v.co) for o in objects for v in o.data.vertices]
    lo,hi = [Vector(op(x) for x in zip(*pts)) for op in (min,max)]
    if centre is None:
        centre = basis @ ((lo+hi)*.5)
    cam.location = Vector(centre)+Vector(direction).normalized()*6
    cam.data.ortho_scale = scale or max(hi.x-lo.x,(hi.y-lo.y)*w/h)*1.15
    for obj in scene.objects:
        if obj.type=='MESH':
            obj.hide_render = obj not in objects
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(path)+'.jpg'
    bpy.ops.render.render(write_still=True)
