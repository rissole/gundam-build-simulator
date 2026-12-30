"""blender -b --factory-startup --python-exit-code 1 -P models/rigs/head-bench/build.py

Rig kit coordinates in metres, relative to the stand seat. The deck, track
and rear column stay fixed. The script in the game stretches the two falls.
"""
import sys
from math import cos, sin, pi
from pathlib import Path
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1]/"rig-kit"))
import build as kit

kit.reset()
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
S, D, O, A, M, B = "slate", "deep_slate", "ochre", "yellow", "steel", "graphite"
sides = (-1,1)
parts = {}


def add(name, part, at=(0,0,0)):
    parts[name] = kit.obj(name, part, at)


def frame():
    p = kit.Part()
    for x in (.87,2.41):
        for z in (-.52,.62):
            p.box(D,(x,-.734,z),(.186,.032,.16),.005)
            p.box(S,(x,-.38,z),(.09,.68,.09),.004)
            p.box(D,(x,-.085,z),(.115,.09,.115),.004)
            for i in sides:
                p.anchor(x+.067*i,-.718,z)
        p.box(S,(x,-.165,.05),(.072,.102,1.14),.004)
    for z in (-.52,.62):
        p.box(S,(1.64,-.11,z),(1.48,.125,.075),.004)
    # A wheel pocket clears the last 95 mm of descent onto the pilot.
    p.prism("deck",[(.75,-.60),(2.53,-.60),(2.53,.70),(.75,.70),
                    (.75,.209),(.88,.209),(.88,-.126),(.75,-.126)],"y",-.05,0,.004)
    p.box(D,(.70,-.683,0),(.46,.11,1.1),.004)
    p.box(D,(2.47,-.726,.82),(.285,.048,.225),.006)
    for i in sides:
        for j in sides:
            p.anchor(2.47+.108*i,-.702,.82+.078*j)
    p.box(S,(2.47,1.019,.82),(.13,3.442,.13),.005)
    p.box(D,(2.47,-.565,.82),(.17,.28,.17),.006)
    p.box(S,(2.47,2.67,.37),(.13,.14,.77),.005)
    p.prism(S,[(.35,2.60),(.755,2.60),(.755,2.18),(.69,2.18),(.35,2.54)],'x',2.44,2.50,.004)
    p.box(D,(2.47,2.695,.82),(.16,.115,.165),.004)
    add("Bed",p)
    p = kit.Part()
    # Rolled section with bolted stops and two running surfaces.
    p.box(S,(.825,2.53,.045),(3.376,.114,.018))
    for dy in (-.063,.063):
        p.box(D,(.825,2.53+dy,.045),(3.376,.014,.13),.002)
    for x in (-.874,2.524):
        p.box(O,(x,2.525,.045),(.022,.152,.16),.003)
        for i in sides:
            p.rod(B,(x,2.50,.045+i*.04),(x+(.022 if x<0 else -.022),2.50,.045+i*.04),.017)
            p.bolt((x,2.54,.045+i*.081),(0,0,i))
    add("Rail",p)


def carriage():
    p = kit.Part()
    for i in sides:
        p.box(O,(0,.097,i*.084),(.268,.123,.022),.004)
        for x in (-.105,.105):
            p.box(O,(x,.023,i*.084),(.044,.065,.022),.004)
        for x in (-.088,.088):
            p.lathe(M,(x,.126,0),(0,0,i),[(.019,.034),(.024,.037),(.062,.037),(.068,.034)],20)
            p.rod(D,(x,.126,i*.058),(x,.126,i*.099),.022)
            p.bolt((x,.126,i*.099),(0,0,i),.016,.01)
    p.box(D,(0,.022,0),(.27,.026,.18),.004)
    p.lathe("bronze",(0,0,0),X,[(-.09,.054),(-.08,.054),(-.08,.039),(.08,.039),(.08,.054),(.09,.054)],24)
    for i in sides:
        p.box(A,(i*.105,-.015,0),(.024,.11,.15),.007)
        p.hexa(M,(i*.117,0,0),(i,0,0),.022,.009)
    p.rod(S,(.12,0,0),(.178,0,0),.053,16)
    p.box(M,(0,-.058,0),(.202,.014,.088),.003)
    add("Carriage",p,(1.64,2.385,.045))
    p = kit.Part()
    p.rod(M,(0,.112,0),(0,.17,0),.016)
    p.rod(D,(0,.123,-.025),(0,.123,.025),.042,20)
    for i in sides:
        p.box(A,(0,.115,i*.029),(.079,.095,.012),.005)
        p.bolt((0,.123,i*.035),(0,0,i),.015)
    p.sweep(M,[(0,.088,0),(0,.069,0),(-.023,.059,0),(-.022,.042,0),(0,.033,0),(.021,.041,0),(.027,.059,0)],.009,10)
    add("Hook",p,(1.64,1.43,.041))


def eye(p):
    p.torus(M,(0,.047,0),X,.024,.007)
    p.rod(M,(0,.024,0),(0,.039,0),.011)


def yoke():
    p = kit.Part()
    p.box(O,(0,0,0),(1.56,.064,.085),.005)
    lug = kit.Part()
    eye(lug)
    add("Pickup",lug,(1.64,1.43,.041))
    for i in sides:
        x = .758*i
        p.box(S,(x,-.564,0),(.046,1.13,.073),.004)
        p.box(A,(x,-.035,0),(.068,.14,.096),.006)
        for y in (0,-.075):
            p.bolt((x,y,-.048),(0,0,-1),.015)
        p.lathe(D,(0,-1.14,0),(i,0,0),[(.724,.067),(.781,.067),(.787,.054)],20)
        p.rod(M,(i*.72,-1.14,0),(i*.803,-1.14,0),.041,20)
        p.hexa(M,(i*.8,-1.14,0),(i,0,0),.024,.01)
    add("Yoke",p,(1.64,1.43,.041))
    p = kit.Part()
    p.torus(A,(0,0,0),X,.128,.014,32)
    for i in range(3):
        a = i*2*pi/3
        p.rod(O,(0,0,0),(0,.128*cos(a),.128*sin(a)),.01)
    p.rod(B,(-.029,0,0),(.023,0,0),.032,16)
    p.bolt((.023,0,0),X,.016)
    add("Wheel",p,(2.465,.29,.041))
    p = kit.Part()
    p.rod(D,(0,-.028,0),(0,.028,0),.073,20)
    p.rod(M,(0,0,-.006),(0,.06,-.006),.016)
    for i in sides:
        p.rod(M,(0,0,0),(i*.15,0,0),.021)
        p.box(O,(i*.151,0,0),(.016,.05,.044),.003)
        p.rod("rubber",(.153*i,0,0),(.1608*i,0,0),.012,16)
    add("Mandrel",p,(1.64,.095,.08182))


def gate():
    p = kit.Part()
    p.box(O,(0,0,0),(.061,.052,.51),.004)
    eye(p)
    for i in sides:
        z = i*.205
        for sign in sides:
            p.box(A,(sign*.038,-.027,z),(.016,.11,.056),.004)
        p.rod(M,(-.052,-.062,z),(.052,-.062,z),.013)
        p.torus(M,(0,-.083,z),X,.032,.01)
        p.rod(M,(0,-.11,z),(0,-.178,z),.014)
        p.rod(D,(0,-.174,z),(0,-.205,z),.042,16)
        p.rod(A,(0,-.176,z),(0,-.188,z),.045,16)
    add("Spreader",p,(.18,.76,.045))
    p = kit.Part()
    for side in sides:
        for z in (-.40,-.32,.454,.578):
            p.box(D,((.703 if z<0 else .64)*side,.015,z),(.143,.03,.038),.002)
    add("Rests",p,(1.64,0,0))


frame()
carriage()
yoke()
gate()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.export_scene.gltf(filepath=str(HERE.parents[2]/"game/workshop/assets/rig-kit/head_bench.glb"),
                          export_format="GLB", export_animations=False, export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"head-bench.blend"), compress=True)

# Product view of the turning tackle. The second attachment is shown in
# the detail view. Neither the studio nor the wire is part of the export.
parts["Spreader"].hide_render = True
parts["Rests"].hide_render = True
parts["Mandrel"].hide_render = True
p = kit.Part()
p.rod(M,(1.64,1.60,.041),(1.64,2.35,.041),.008)
kit.obj("Fall",p)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 6
scene.cycles.use_denoising = True
scene.world = bpy.data.worlds.new("Studio")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.47,.49,.51,1)
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
for pos, power in [((3,-4,6),650),((-3,3,4),450)]:
    bpy.ops.object.light_add(type='AREA', location=pos)
    light = bpy.context.object
    light.data.energy = power
    light.data.size = 4
    light.rotation_euler = (Vector((1,0,1))-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.data.type = 'ORTHO'
scene.camera = cam
scene.render.image_settings.file_format = 'JPEG'
scene.render.resolution_percentage = 100
scene.render.resolution_x = scene.render.resolution_y = 900
for name, target, offset, size in [
        ("bench",(.94,0,.96),(3,7,2.8),4.43),
        ("tackle",(1.64,-.04,1.91),(-3,6,-1.45),1.58)]:
    if name=="tackle":
        parts["Spreader"].hide_render = False
        parts["Spreader"].location = (1.64,-.041,1.43)
        parts["Spreader"].rotation_euler.z = .85
        parts["Yoke"].hide_render = parts["Wheel"].hide_render = parts["Pickup"].hide_render = True
    cam.location = Vector(target)+Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = size
    scene.render.filepath = str(HERE/(name+".jpg"))
    bpy.ops.render.render(write_still=True)
