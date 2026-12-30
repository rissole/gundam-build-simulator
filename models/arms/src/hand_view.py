"""Render installed hand models. From the worktree root run

    blender -b --factory-startup --python models/arms/src/hand_view.py -- job.json

Example job (targets and widths in mm, bends in degrees):
{"out":"models/arms/work/fist","size":[900,1000],"poses":[
 {"fingers":[66,84,84],"thumb":[49,2,70],
  "shots":[{"at":[0,100,-6530],"way":[1,0.45,-0.4],"wide":2300}]}]}

Optional "files" lists blend paths. Missing parts use design solids. Flexible
leads are shown only when straight. Counts include only the finished meshes.
"""
import json
import re
import os
import sys

import bpy
from mathutils import Matrix, Vector

with open(sys.argv[sys.argv.index('--') + 1]) as stream:
    job = json.load(stream)
sys.argv = sys.argv[:1]
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand_meshes import ROOT, HandMeshes, models, finger_offset
sys.path.insert(0, os.path.join(ROOT, 'design/arms/parts'))
import kit, finger, thumb, palm

scene = bpy.context.scene
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj)
meshes = HandMeshes(job.get('files', models()))


def material(name, color, roughness, metallic):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    inputs = mat.node_tree.nodes['Principled BSDF'].inputs
    inputs['Base Color'].default_value = (*color, 1)
    inputs['Roughness'].default_value = roughness
    inputs['Metallic'].default_value = metallic
    return mat


steel = material('Steel', (.12, .12, .13), .4, .6)
dark = material('Dark', (.035, .037, .042), .5, 0)


def drawing(number, piece, placement):
    vertices, faces = [], []
    for points, *_ in placement.faces():
        faces.append(range(len(vertices), len(vertices) + len(points)))
        vertices.extend(points)
    mesh = bpy.data.meshes.new(number)
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(dark if piece.mat in ('dark','rubber','frame') else steel)
    return bpy.data.objects.new(number, mesh)


def transform(rotation, offset):
    return Matrix.Translation(offset) @ Matrix(rotation).to_4x4()


def assemble(pose):
    bends, angles = pose['fingers'], pose['thumb']
    objects, drawn = [], set()
    triangles = copies = 0

    def place(parts, shift, motion):
        nonlocal triangles, copies
        for piece in parts:
            number = kit.short(piece.pn)
            source = None
            if number in meshes.parts:
                first = piece.placed[0]
                source, _ = meshes.nearest(number, first, shift)
                local = (transform(first.rot, first.off).inverted()
                         @ Matrix.Translation(shift) @ source.matrix_world)
            elif number in ('AR-557', 'AR-597') and (any(bends) or any(angles)):
                continue
            elif number.startswith('AR-'):
                drawn.add(number)
            for q in piece.placed:
                move = transform(*motion(q.key))
                if source:
                    obj = source.copy()
                    obj.hide_render = False
                    obj.matrix_world = move @ transform(q.rot, q.off) @ local
                    copies += 1
                    source.data.calc_loop_triangles()
                    triangles += len(source.data.loop_triangles)
                else:
                    obj = drawing(number, piece, q)
                    obj.matrix_world = move
                scene.collection.objects.link(obj)
                objects.append(obj)

    if job.get('wrist'):
        import wrist
        place([p for p in wrist.SUB.pieces if p.pn in ('AR-472','AR-480')],
              (0, 0, 0), lambda key: finger.STILL)
    if job.get("form"):
        import hand_form
        return objects + hand_form.blocks(bends, angles, dark, material, transform, pose["study"])
    place(palm.SUB.pieces, (0, 0, 0), lambda key: finger.STILL)
    for index, y in enumerate(finger.ROW):
        short = abs(y) > .3
        sub = finger.sub(short, y)
        moves = finger.pose(sub.at_, bends[index] if len(bends) == 4 else bends)
        place(sub.pieces, finger_offset(y, short), lambda key: moves[finger.segment(key)])
    moves = thumb.pose(angles)
    place(thumb.SUB.pieces, (0, 0, 0), lambda key: moves[thumb.segment(key)])
    print('HAND', copies, 'finished pieces,', triangles, 'triangles. Drawn only:', *sorted(drawn))
    return objects


world = bpy.data.worlds.new('Studio')
scene.world = world
world.use_nodes = True
background = world.node_tree.nodes['Background'].inputs
background[0].default_value = (.75, .78, .82, 1)
background[1].default_value = .5
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
cam.data.lens = 70
cam.data.clip_start = .005
scene.collection.objects.link(cam)
scene.camera = cam
for way, energy in (((-.4, 1, .9), 3), ((1, .3, .5), 1.6), ((.2, -1, .4), 1)):
    light = bpy.data.lights.new('Sun', 'SUN')
    light.energy = energy
    light.angle = .1
    obj = bpy.data.objects.new('Sun', light)
    scene.collection.objects.link(obj)
    obj.rotation_euler = Vector(way).to_track_quat('Z', 'Y').to_euler()
scene.render.engine = next(e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items if 'EEVEE' in e.identifier)
scene.view_settings.view_transform = 'Standard'
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x, scene.render.resolution_y = job.get('size', [900, 1000])
index = 0
for pose in job['poses']:
    objects = assemble(pose)
    if 'geometry' in pose:
        # Share these exact placed copies with the painting comparison.
        bpy.context.view_layer.update()
        with open(pose['geometry'], 'w') as stream:
            for obj in objects:
                mesh = obj.data
                coords = [tuple(obj.matrix_world @ v.co) for v in mesh.vertices]
                for slot, mat in enumerate(mesh.materials):
                    faces = [list(f.vertices) for f in mesh.polygons if f.material_index == slot]
                    print(json.dumps([re.sub(r'\.\d+$','',mat.name), coords, faces]), file=stream)
    for shot in pose['shots']:
        if 'forward' in shot:
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = 'RGBA'
            direction, up = Vector(shot['forward']), Vector(shot['up'])
            cam.location = shot['location']
            cam.rotation_euler = Matrix((up.cross(direction), up, direction)).transposed().to_euler()
            cam.data.shift_x, cam.data.shift_y = shot['shift']
            if shot['distance']:
                cam.data.type = 'PERSP'
                cam.data.lens = cam.data.sensor_width * shot['distance'] / shot['scale']
            else:
                cam.data.type = 'ORTHO'
                cam.data.ortho_scale = shot['scale']
        else:
            way = Vector(shot['way']).normalized()
            cam.location = (Vector(shot['at']) + way * shot['wide'] * 1.95) / 1000
            cam.rotation_euler = way.to_track_quat('Z', 'Y').to_euler()
        scene.render.filepath = os.path.abspath(f"{job['out']}-{index:02d}.png")
        bpy.ops.render.render(write_still=True)
        index += 1
    for obj in objects:
        bpy.data.objects.remove(obj)
