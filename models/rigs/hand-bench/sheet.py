"""blender -b --factory-startup --python-exit-code 1 -P sheet.py"""
from pathlib import Path
import sys, subprocess, math
import bpy
from mathutils import Matrix, Vector
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import assembled as a
h = a.cart
work = a.HERE/'work'/'together'
work.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for name in a.groups:
    bpy.ops.import_scene.gltf(filepath=str(a.OUT/(name+'.glb')))
bpy.context.view_layer.update()
obs = {n:bpy.data.objects[n] for n in a.parts}
rest = {n:o.matrix_world.copy() for n,o in obs.items()}
for o in obs.values():
    o.parent = None

def mat(name,rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*rgb,1)
    return m

# Accepted robot meshes are in the arm's straight frame. Match by part and
# bounds there, before posing. Use design stock for the missing runs.
library = {}
for path in (a.HERE.parents[1]/'arms/output').glob('arms_*.glb'):
    if not path.name.startswith(('arms_hand_','arms_finger_')):
        continue
    g = a.C.Glb(path)
    bpy.ops.import_scene.gltf(filepath=str(path))
    for n,node in g.nodes.items():
        ob = bpy.data.objects[n]
        ob.hide_render = True
        t = a.C.apply(node.world,node.tris) @ a.C.C3.T
        library.setdefault(n.split('__')[0],[]).append((t.min((0,1)),t.max((0,1)),ob.data))

paint = {k:mat(k,c) for k,c in dict(ivory=(.76,.72,.63),steel=(.25,.28,.32),
        dark=(.035,.04,.048),frame=(.107,.126,.15),plug=(.04,.25,.12)).items()}
def stock(q,turn=None,offset=(0,0,0)):
    pn = q.key.split('@')[0]
    rot,shift = h.mast.LEVEL
    m = Matrix.Translation(Vector(shift)+Vector(h.mast.UP)) @ Matrix(rot).to_4x4()
    if turn:
        m = m @ Matrix.Translation(turn[1]) @ Matrix(turn[0]).to_4x4()
    for lo,hi,data in library.get(pn,[]):
        if max(abs(lo-q.lo).max(),abs(hi-q.hi).max()) < .003:
            ob = bpy.data.objects.new(pn,data)
            sc.collection.objects.link(ob)
            ob.matrix_world = Matrix.Translation(offset) @ m
            return ob
    vs,fs = [],[]
    for pts,*_ in q.faces():
        fs.append(range(len(vs),len(vs)+len(pts)))
        vs.extend(pts)
    me = bpy.data.meshes.new(q.key)
    me.from_pydata(vs,[],fs)
    key = q.piece.mat
    colour = ('plug' if pn=='AR-566' else 'ivory' if key in ('ivory','white') else
              'dark' if key in ('black','graphite','rubber','dark') else
              'steel' if key in ('steel','bright') else 'frame')
    me.materials.append(paint[colour])
    ob = bpy.data.objects.new(pn,me)
    sc.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(offset) @ m
    return ob

def add(sub,pages=None,angle=None,offset=(0,0,0)):
    turns = h.finger.pose(sub.at_,(angle,0,0)) if angle is not None else None
    return [stock(q,turns[h.finger.segment(q.key)] if turns else None,offset)
            for p in sub.pieces if (pages is None or p.page in pages)
            and not (angle and p.pn=='AR-557') for q in p.placed]

for q in h.arm_at_mast():
    if q.hi[1]>-1:
        r,t = h.mast.LEVEL
        inv = tuple(zip(*r))
        stock(q.moved((inv,h.kit._mv(inv,tuple(-v for v in h.add(t,h.mast.UP))))))
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,4,-.003))
ground = mat("ground",(.21,.23,.26))
ground.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.96
bpy.context.object.data.materials.append(ground)
sc.world = bpy.data.worlds.new('World')
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes['Background']
bg.inputs[0].default_value = (.55,.57,.6,1)
bg.inputs[1].default_value = .8
for e,angles in ((3,(52,0,32)),(.9,(68,0,-140))):
    bpy.ops.object.light_add(type='SUN',rotation=tuple(map(math.radians,angles)))
    sun = bpy.context.object.data
    sun.energy,sun.angle = e,.21
# Soft front fill opens the dark grip pads without repainting the castings.
bpy.ops.object.light_add(type='AREA',location=(-3.6,6.4,3.5))
fill=bpy.context.object
fill.rotation_euler=(Vector((0,4,1.3))-fill.location).to_track_quat('-Z','Y').to_euler()
fill.data.energy=95
fill.data.size=4
bpy.ops.object.camera_add()
cam = sc.camera = bpy.context.object
sc.render.engine='CYCLES'
sc.cycles.samples=10
sc.cycles.max_bounces=3
sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard'
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'

def shot(name,eye,target,lens,w,height,**kw):
    m,draw = a.pose(**kw)
    for n,o in obs.items():
        o.hide_render = n not in m
        if n in m:
            o.matrix_world = Matrix(m[n]) @ rest[n]
        if n in draw:
            o.data.shape_keys.key_blocks['drawn'].value = draw[n]
    cam.location=eye
    cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens,cam.data.clip_start=lens,.008
    sc.render.resolution_x,sc.render.resolution_y=w,height
    sc.render.filepath=str(work/(name+'.png'))
    bpy.ops.render.render(write_still=True)

pages=[p.id for p in h.palm.SUB.pages]
add(h.palm.SUB,pages[:10])
front = a.posts.run_out(['628'],1)
front.update({n:1 for n in a.posts.NODES if n.startswith('Nose') and n.endswith('R')})
shot('palm',(1.30,4.60,1.63),(0,3.7,1.21),26,530,405,front=front)
add(h.palm.SUB,pages[10:13])
curled = add(h.digit(.14),angle=90)
shot('finger',(1.44,3.85,1.645),(.06,3.89,1.33),34,530,405,row=.14)
for o in curled:
    o.hide_render=True
fingers = [o for r in h.ORDER for o in add(h.digit(r))]
thumb = add(h.thumb.SUB)
shot('thumb',(1.24,4.63,1.63),(0,3.79,1.75),30,530,405,parked=True,bridge=1,dz=0)
for o in fingers:
    o.hide_render=True
for i,u in enumerate((1,.50,0)):
    shot('shoes'+str(i),(.01,4.48,1.60),(0,3.954,1.796),30,530,300,
         parked=True,bridge=1,dz=0,opening=u)
for o in fingers:
    o.hide_render=False
add(h.palm.SUB,pages[13:])
shot('bench',(-6.0,7.85,2.75),(0,3.76,1.95),41,795,650,parked=True)
def row(names):
    return ['(',*[n+'.png' for n in names],'+append',')']
subprocess.run(['magick','(', 'bench.png','(',str(a.HERE/'look.jpg'),'-resize','795x650',
                '-background','#242b33','-gravity','center','-extent','795x650',')','+append',')',
                *row(['palm','finger','thumb']),*row(['shoes0','shoes1','shoes2']),
                '-append','-strip','-quality','95',str(a.OUT/'together.jpg')],cwd=work,check=True)
