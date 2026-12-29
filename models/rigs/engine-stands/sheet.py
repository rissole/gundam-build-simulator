"""Render exported hardware with registered loads under the chamber sheet lights."""
import sys, os
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from parts import *
sys.path.insert(0,str(ROOT/'models/workshop'))
import chamber_sheet as scene
import bpy


K = scene.kit
scratch = Path(os.environ['SWARM_SCRATCH'])/'WM5'


def load(file, at=(0,0,0)):
    bpy.ops.import_scene.gltf(filepath=str(OUT/(file+'.glb')))
    nodes = {o.name.split('.')[0]:o for o in bpy.context.selected_objects}
    for o in nodes.values():
        if not o.parent:
            o.location += K['bl'](at)
    return nodes


def metal(parts, at=(0,0,0)):
    for uid,v,t in parts:
        data = bpy.data.meshes.new(uid)
        data.from_pydata([K['bl'](pt) for pt in v],[],t)
        tint = {'BP-203':'838d96','BP-204':'c49a59','BP-206':'535e69','BP-202':'9ba2a6'}.get(uid.split('__')[0],'737d84')
        data.materials.append(K['mat']('Metal'+tint,tint,.52,.32))
        o = bpy.data.objects.new(uid,data)
        bpy.context.scene.collection.objects.link(o)
        o.location = K['bl'](at)


def shot(name, eye, target, angle, size):
    K['camera'](eye,target,angle,size)
    K['render'](scratch/(name+'.png'))


def block():
    for i in range(2):
        scene.hall()
        load('axle_block',tuple(-v for v in BLOCK))
        for j,x in enumerate(XS):
            metal(axle((-1)**j,i and j==1),(x,0,0))
        if i:
            shot('pair',(-.06,1.63,1.14),(-.045,.78,0),42,(1360,720))
        else:
            shot('row',(.85,1.63,2.35),(0,.51,0),32,(1360,600))



def stands():
    for i in range(2):
        scene.hall()
        offset = (2.25,0,0)
        for o in bpy.context.scene.objects:
            if o.type=='MESH':
                o.location.z -= .001
        well = load('bed_pit',offset)
        well['Platen'].location.z += 2.82
        # Both covers are now inside the adjacent floor pockets.
        for k in ('Cover0','Cover1'):
            well[k].hide_render = True
        for name in ['axle_block','service_bed','engine_cart','tower_a','tower_b']:
            bed = name in ('axle_block','service_bed')
            nodes = load(name,offset if bed else (0,0,0))
            if not bed:
                pose(nodes,i,i,i,i,i,1)
                controls(nodes,i)
        if i:
            metal(engine())
        shot('stands%d'%i,((-.65 if i else 3.36),2.12,-5.64),(1,1.38,.35),38,(1440,790))



def lifts():
    for kind in ('201','212','axle','transfer'):
        scene.hall()
        name = 'plate' if kind.isdigit() else kind
        load('lift_bridge',(0,.5,0))
        n = load(name+'_head')
        grip(n,1)
        for o in n.values():
            if not o.parent:
                o.location.z += .5
        metal(load_parts(kind),(0,.5,0))
        if kind=='transfer':
            n = load('tower_a',(0,-1.76,0))
            pose(n,1,1,1,1,1)
            shot(kind,(-1.27,1.27,1.29),(-.15,.89,.21),39,(780,780))
        elif kind=='axle':
            shot(kind,(.85,1.32,1.6),(0,.82,0),43,(780,780))
        else:
            shot(kind,(1.18,1.5,2.03),(0,.83,0),40,(780,780))


if __name__=='__main__':
    if 'stands' in sys.argv:
        stands()
    elif 'lifts' in sys.argv:
        lifts()
    else:
        block()
