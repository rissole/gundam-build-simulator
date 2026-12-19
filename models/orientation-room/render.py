"""Blender lighting studies from the exported GLBs. See README for usage."""
import json
import sys
import subprocess
import tempfile
from math import pi, radians, tan
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "game/workshop/assets"
OUTPUT = ASSETS.parent / "verification/orientation-polish"
# Feet, view direction. The two spawn cameras are deliberately identical.
SPAWN = ((-34.65,5.04,3.2), (1,0,0))
VIEWS = {
    "old-spawn": SPAWN, "spawn": SPAWN,
    "mid-room": ((-23.8,5.04,3.2),(1,-.07,0)),
    "balcony": ((-12.28,5.04,3.45),(-.17,-.54,1)),
    "landing": ((-12.75,2.52,10.69),(0,-.72,1)),
    "floor": ((-5.9,0,15.5),(-1,.21,-.87)),
}


def xyz(p):
    return Vector((p[0],-p[2],p[1]))


def rgb(hex_string):
    return tuple((int(hex_string[i:i+2],16)/255)**2.2 for i in (0,2,4))


def material(name, color, glow=0):
    m = bpy.data.materials.new(name)
    rgba = (*rgb(color),1)
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Emission Color"].default_value = rgba
    shader.inputs["Emission Strength"].default_value = glow
    return m


def block(mat, pos, size):
    bpy.ops.mesh.primitive_cube_add(size=1,location=xyz(pos))
    obj = bpy.context.object
    obj.dimensions = (size[0],size[2],size[1])
    obj.data.materials.append(mat)


def workshop(rack):
    # Storage and stand silhouettes stand in for procedural game geometry.
    steel = material("Storage","44535e")
    face = material("Drawers","afb7ba")
    bpy.ops.import_scene.gltf(filepath=str(ASSETS/"fabrication-bench.glb"))
    for obj in bpy.context.selected_objects:
        if not obj.parent:
            obj.location += xyz((-21,5.04,1.05))
    for x in (-21.65,-20.35):
        block(steel,(x,5.865,1.05),(.5,.05,.32))
        block(steel,(x,5.86,1.4),(.36,.04,.1))
    for i,x in enumerate([rack-.4,rack+.4]):
        for side in (-1,1):
            block(steel,(x+side*.391,6.135,5.9),(.018,1.91,.6))
        for j,y in enumerate(((.6,1.1,1.6),(.4,.93,1.46))[i]):
            if i==0 and j<2:
                block(face,(x,5.04+y,5.9),(.755,.46,.54))
                block(steel,(x,4.885+y,5.615),(.21,.033,.03))
            else:
                block(steel,(x,5.02+y,5.9),(.78,.04,.58))


def hangar():
    # Only the immediate receiving surfaces and column context, in world metres.
    wall = material("Hangar","57646c")
    floor = material("Concrete","838584")
    beam = material("Column","344452")
    block(floor,(6,-.1,15),(40,.2,48))
    for z,d in [(-3.65,10.7),(21.85,34.3)]:
        block(wall,(-14,12,z),(.3,24,d))
    for y,h in [(2.52,5.04),(16.27,15.46)]:
        block(wall,(-14,y,3.2),(.3,h,3))
    for z in range(-9,39):
        if z not in (2,3,4):
            block(beam,(-13.845,7,z),(.012,14,.022))
    for z in (1,19):
        block(beam,(-12.5,12,z),(.55,24,.55))
        block(beam,(-12.5,.12,z),(.8,.24,.8))
    block(wall,(6,12,-9),(40,24,.3))
    block(wall,(6,12,39),(40,24,.3))
    block(wall,(26,12,15),(.3,24,48))


def light(spec):
    spot = spec['type']=='spot'
    data = bpy.data.lights.new(spec['id'],'SPOT' if spot else 'POINT')
    obj = bpy.data.objects.new(data.name,data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = xyz(spec['position'])
    data.use_shadow = False
    data.color = rgb(spec['color'][1:])
    data.shadow_soft_size = .32
    data.use_custom_distance = True
    data.cutoff_distance = spec['range']
    # Match the hangar's squared spot falloff. Approximate the default
    # linear omni falloff at the height of the work surface.
    data.energy = spec['energy']*4*pi*pi*(1 if spot else 3.3)
    if spot:
        obj.rotation_euler = xyz(spec['direction']).to_track_quat('-Z','Y').to_euler()
        data.spot_size = radians(spec['spot_angle']*2)
        data.spot_blend = .68


def render(name, source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    outside = name in ('balcony','floor','landing')
    for asset in (('door','balcony','props') if outside else ('annex','door','props','lock')):
        bpy.ops.import_scene.gltf(filepath=str(source/f"orientation-{asset}.glb"))
    if outside:
        hangar()
    else:
        rack = -26 if name=='old-spawn' else json.loads((HERE/'placement-changes.json').read_text()).get('rack',{}).get('x',-26)
        workshop(rack)
        for x in (-31,-24,-17):
            light(dict(id='existing',type='omni',color='#e9f2f7',energy=1.1,range=8,position=(x,9.1,3.2)))
        if name=='mid-room':
            bpy.data.objects["OrientationManual"].hide_render = True
        else:
            # Preview the game-owned cue on both books under comparison.
            cue = material("Preview cue","ffcf60",.85)
            book = bpy.data.objects["OrientationManual"]
            for slot in book.material_slots:
                slot.link = 'OBJECT'
                slot.material = cue
            bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=0,radius2=.11,depth=.24,
                                            location=book.location+Vector((0,0,.34)))
            bpy.context.object.data.materials.append(cue)
    if name!='old-spawn':
        for item in json.loads((ASSETS/'orientation-lights.json').read_text())['lights']:
            if item['group']==('balcony' if outside else 'annex'):
                light(item)
    scene.world = bpy.data.worlds.new('Ambient')
    scene.world.color = (.085,.104,.123) if outside else (.41,.43,.44)
    feet,look = VIEWS[name]
    bpy.ops.object.camera_add(location=xyz(feet)+Vector((0,0,1.63)))
    camera = scene.camera = bpy.context.object
    camera.rotation_euler = xyz(look).to_track_quat('-Z','Y').to_euler()
    camera.data.sensor_fit = 'VERTICAL'
    camera.data.lens = camera.data.sensor_height/(2*tan(radians(37.5)))
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 12
    scene.view_settings.view_transform = 'AgX'
    scene.render.resolution_x,scene.render.resolution_y = 1280,720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = str(OUTPUT/(name+'.png'))
    bpy.ops.render.render(write_still=True)


def wreck_views(name, source):
    """Photos 24 and 25, tighter lenses for inspecting the exported meshes."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    for asset in ('balcony','wreck'):
        root = source if asset=='wreck' else ASSETS
        bpy.ops.import_scene.gltf(filepath=str(root/f"orientation-{asset}.glb"))
    hangar()
    scene.world = bpy.data.worlds.new('Ambient')
    scene.world.color = (.18,.21,.26)
    for spec in json.loads((ASSETS/'orientation-lights.json').read_text())['lights']:
        if spec['group']=='balcony':
            light(spec)
    for pos,power,size in [((-9,6,15),670,4),((-13,4,20),380,3)]:
        bpy.ops.object.light_add(type='AREA',location=xyz(pos))
        lamp = bpy.context.object
        lamp.data.energy, lamp.data.size = power,size
        lamp.rotation_euler = (xyz((-12,0,17))-lamp.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.sensor_fit = 'VERTICAL'
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'AgX'
    scene.render.resolution_x,scene.render.resolution_y = 1440,800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    OUTPUT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        images = []
        for i,(eye,target,fov) in enumerate([
                ((-12.75,4.14,9.89),(-12,.0,17.4),32),
                ((-12.75,1.62,15.75),(-11.94,.42,17.415),54)]):
            cam.location = xyz(eye)
            cam.rotation_euler = (xyz(target)-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.lens = cam.data.sensor_height/(2*tan(radians(fov/2)))
            scene.render.filepath = str(Path(tmp)/f'{i}.png')
            bpy.ops.render.render(write_still=True)
            images.append(scene.render.filepath)
        subprocess.run(['magick',*images,'-append',str(OUTPUT/(name+'.png'))],check=True)


args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if args and args[0] in ('wreck-before','wreck-after'):
    wreck_views(args[0],Path(args[1]) if len(args)>1 else ASSETS)
elif args and args[0]=='old-spawn':
    render('old-spawn',Path(args[1]))
else:
    for view in args or list(VIEWS)[1:]:
        render(view,ASSETS)
