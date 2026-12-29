"""Render the closed head at the seat using design solids for the left hand."""
import bpy,sys,subprocess
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True
w=Path(__file__).parent
here=w.parents[1]
sys.path.insert(0,str(here))
import spec_lift as d, hand_cart as h
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def load(path): bpy.ops.import_scene.gltf(filepath=str(path))
load((w if '--blocks' in sys.argv else here/'output')/'hand_bench_lifting_head.glb')
load(here/'output/hand_bench.glb')
load(here/'output/hand_bench_under.glb')
for o in scene.objects:
    if o.name in ['Bridge','Head_Base']: o.location.y+=d.spec()['bridge_run']
    if o.name=='Coil': o.data.shape_keys.key_blocks['drawn'].value=1
def mat(name,rgb):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(*rgb,1)
    return m
ivory=mat('porcelain',(.72,.68,.59)); grey=mat('metal',(.17,.195,.23)); dark=mat('inset',(.055,.07,.09))
thumb=[]
def show(q):
    vs=[];fs=[]
    for pts,*_ in q.faces():
        fs.append(list(range(len(vs),len(vs)+len(pts))))
        vs.extend(pts)
    me=bpy.data.meshes.new(q.key);me.from_pydata(vs,[],fs)
    me.materials.append(ivory if q.key in ('AR-595','AR-592','AR-638','AR-640') or q.piece.mat in ('white','ivory') else dark if q.piece.mat in ('rubber','black','graphite') else grey)
    ob=bpy.data.objects.new(q.key,me);scene.collection.objects.link(ob)
    return ob
pages=[p.id for p in h.palm.SUB.pages][:12]
for sub in [h.palm,h.thumb]+[h.digit(r) for r in h.ORDER]:
    sub=getattr(sub,'SUB',sub)
    for p in sub.pieces:
        if sub==h.palm.SUB and p.page not in pages: continue
        for q in h.seated(p.placed):
            part=show(q)
            if sub==h.thumb.SUB: thumb.append(part)
bpy.ops.mesh.primitive_plane_add(size=60)
bpy.context.object.data.materials.append(mat('floor',(.36,.4,.46)))
scene.world=bpy.data.worlds.new('sky');scene.world.use_nodes=True
sky=scene.world.node_tree.nodes.get('Background')
sky.inputs['Color'].default_value=(.58,.64,.73,1)
sky.inputs['Strength'].default_value=1.0
bpy.ops.object.light_add(type='SUN',rotation=(.5,.6,.3))
sun=bpy.context.object.data;sun.energy=2.6;sun.angle=.18
bpy.ops.object.camera_add();cam=scene.camera=bpy.context.object
scene.render.engine='CYCLES';scene.cycles.samples=6;scene.cycles.use_denoising=True
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=95
scene.view_settings.look='AgX - Medium High Contrast'
def shot(title,eye,target,lens,a,b):
    cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;cam.data.clip_start=.015
    scene.render.resolution_x=a;scene.render.resolution_y=b
    scene.render.filepath=str(w/(title+'.jpg'))
    bpy.ops.render.render(write_still=True)
shot('far',(2.4,5.45,1.63),(0,3.65,1.95),27,640,840)
if '--blocks' not in sys.argv:
    shot('eye',(1.24,4.63,1.63),(0,3.8,1.89),32,960,540)

    shot('crown',(1.05,4.65,4.18),(0,3.62,3.05),30,480,300)

    for obj in thumb+[bpy.data.objects["Rise"]]:
        obj.location.z+=d.L.THUMB_TOP
    shot('shoe',(.46,4.51,2.07),(.0,3.96,2.16),42,480,300)
    shot('under',(.01,4.48,1.95),(0,3.954,2.146),28,640,320)
    def compose(output, *args):
        subprocess.run(['magick',*args,'-quality','95',output],cwd=w,check=True)
    compose('top.jpg','far.jpg','(','eye.jpg','(','shoe.jpg','crown.jpg','+append',')','-append',')','+append')
    compose('strip.jpg','(','../../look.jpg','../../output/spider-sheet.jpg','-resize','480x320!',')','under.jpg','+append')
    compose('../../output/hand_bench_lifting_head.jpg','top.jpg','strip.jpg','-append')
