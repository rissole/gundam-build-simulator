"""Before/after crops for polish.py (EEVEE, square pixels, <= 1600 px). Headless:
  blender --background SCENE.blend -P models/foot-fa02/src/polish_views.py -- OUTDIR PREFIX 1 2 3 4 5 6
Digits pick the review r3 polish items; lights match the r3 reviewer's views."""
import bpy, math, sys
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
out=args[0].rstrip("/")+"/"; prefix=args[1]; jobs=args[2:]
sc=bpy.context.scene
sc.render.pixel_aspect_x=sc.render.pixel_aspect_y=1.0
sc.render.resolution_x=1200; sc.render.resolution_y=900; sc.render.resolution_percentage=100
sc.render.engine='BLENDER_EEVEE'
try: sc.eevee.taa_render_samples=32
except Exception: pass
w=sc.world or bpy.data.worlds.new("rv"); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes.get("Background"); bg.inputs[0].default_value=(0.78,0.79,0.81,1); bg.inputs[1].default_value=0.9
sc.view_settings.view_transform='AgX'
for o in [o for o in sc.objects if o.type in('LIGHT','CAMERA')]: bpy.data.objects.remove(o)
def sun(rot,e):
    l=bpy.data.lights.new("s",'SUN'); l.energy=e; l.angle=0.1
    o=bpy.data.objects.new("s",l); sc.collection.objects.link(o); o.rotation_euler=[math.radians(a) for a in rot]
sun((50,0,-140),3.2); sun((60,0,60),1.2); sun((-120,0,0),0.5)
lc=bpy.context.view_layer.layer_collection.children['context']; lc.exclude=False
for c in lc.children: c.exclude=False
cd=bpy.data.cameras.new("rc"); cam=bpy.data.objects.new("rc",cd); sc.collection.objects.link(cam); sc.camera=cam
def show(hide=(),only=None):
    for o in bpy.data.objects: o.hide_render=False
    for c in hide:
        for o in bpy.data.collections[c].all_objects: o.hide_render=True
    if only:
        for o in bpy.data.objects:
            if o.type=='MESH': o.hide_render=True
        for c in only:
            for o in bpy.data.collections[c].all_objects: o.hide_render=False
def shot(name,loc,target,ortho=None,lens=50,res=(1200,900)):
    sc.render.resolution_x,sc.render.resolution_y=res
    cam.location=Vector(loc); d=Vector(target)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    if ortho: cd.type='ORTHO'; cd.ortho_scale=ortho
    else: cd.type='PERSP'; cd.lens=lens
    cd.clip_end=200
    sc.render.filepath=out+prefix+"_"+name+".png"; bpy.ops.render.render(write_still=True)
CTX=('lg01_calf',)
if '1' in jobs:   # fender slit
    show(only=('upper-plate',))
    shot("1_fender_side",(-8,1.0,0.47),(0,1.0,0.47),ortho=0.75)
    show(CTX)
    shot("1_fender_q",(-1.9,2.5,0.75),(-0.6,1.1,0.45),lens=45)
    show(only=('upper-plate',))
    shot("1_fender_inside",(0.2,1.0,0.25),(-0.72,1.1,0.45),lens=40)
if '2' in jobs:   # heel streak
    show(CTX)
    shot("2_heel_rear",(0.25,-4.0,0.55),(0.25,-0.8,0.42),lens=60)
if '3' in jobs:   # normals: plate and heel shading, painted and in clay
    clay=bpy.data.materials.new("clay"); clay.use_nodes=True
    b=clay.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value=(.62,.62,.6,1); b.inputs["Roughness"].default_value=.3
    for mo in (None,clay):
        tag="" if mo is None else "_clay"
        bpy.context.view_layer.material_override=mo
        show(only=('upper-plate',))
        shot("3_plate_top"+tag,(-1.5,2.3,1.6),(-0.15,0.55,0.62),lens=40)
        shot("3_plate_skirt"+tag,(-2.6,0.9,0.75),(-0.73,0.45,0.5),lens=45)
        show(only=('heel-cover',))
        shot("3_heel_q"+tag,(1.5,-2.5,1.0),(0.15,-0.85,0.42),lens=45)
    bpy.context.view_layer.material_override=None
if '4' in jobs:   # toe ridge, guard nub
    show(only=('toe-cap',))
    shot("4_toe_side",(-8,1.9,0.5),(0,1.9,0.5),ortho=1.2)
    show(only=('outer-guard','inner-guard','upper-plate'))
    shot("4_guard_nub_side",(-8,0.85,0.95),(0,0.85,0.95),ortho=0.7)
    show(CTX)
    shot("4_guard_nub_q",(-2.2,2.6,1.6),(-0.7,0.85,0.9),lens=50)
if '5' in jobs:   # outer guard service detail
    show(only=('outer-guard',))
    shot("5_og_out",(-6,0.1,1.1),(-0.7,0.1,1.1),ortho=2.0)
    shot("5_og_in",(2.5,1.5,1.4),(-0.7,0.35,0.95),lens=45)
    show(CTX)
    shot("5_vent_close",(-2.4,1.5,1.25),(-0.73,0.5,0.88),lens=50)
    show(only=('inner-guard',))
    shot("5_ig_out",(6,0.1,1.1),(0.7,0.1,1.1),ortho=2.0)
if '6' in jobs:   # edge wear
    show(CTX)
    shot("6_toe_nose",(-1.7,3.4,1.0),(-0.4,2.3,0.4),lens=50)
    shot("6_plate_front",(-1.3,2.4,0.95),(-0.35,1.15,0.5),lens=45)
    shot("6_overall_q",(-5.5,6.5,3.2),(0,0.75,0.8),lens=50,res=(1600,1200))
