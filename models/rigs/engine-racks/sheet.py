"""Isolated eye-level views with WM5 lights and registered loads."""
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'engine-stands'))
from sheet import K, scene, bpy, load, metal, b
KIT = HERE.parents[2]/'game/workshop/assets/rig-kit'
SCRATCH = Path(os.environ['SWARM_SCRATCH'])/'WM6'


def fixture(name):
    bpy.ops.import_scene.gltf(filepath=str(KIT/(name+'.glb')))
    return {o.name:o for o in bpy.context.selected_objects}


def shot(name,eye,target,fov,size):
    K['camera'](eye,target,fov,size)
    K['render'](SCRATCH/(name+'.png'))


def pits():
    for i in range(3):
        scene.hall()
        floor = next(o for o in bpy.context.scene.objects if o.type=='MESH')
        for x,z,w,d in [(0,-5.71,20,10),(0,5.71,20,10),(-5.71,0,10,1.42),(5.71,0,10,1.42)]:
            tile = floor.copy()
            bpy.context.scene.collection.objects.link(tile)
            tile.scale = (w/40,d/40,1)
            tile.location = (x,-z,.0002)
        floor.hide_render = True
        pit = fixture('engine_cart_pit')
        for j in range(2):
            pit['Cover%d'%j].location.y = (1-2*j)*[0,.58,.72][i]
        pit['Platen'].location.z = 0 if i==2 else -1.50
        load('engine_cart',(0,pit['Platen'].location.z,0))
        shot('pit%d'%i,(-.85,1.63,1.83 if i==1 else (-2.98 if i==2 else -2.38)),(0,.67 if i==2 else .02,0),42,(528,482))


def racks():
    from seats import plates, swing, hand
    from math import radians
    for i in (0,1):
        scene.hall()
        nodes = fixture('engine_plate_rack')
        for name,o in nodes.items():
            if name.startswith('Rest') and int(name[-2])<2*i:
                o.rotation_mode = 'XYZ'
                o.rotation_euler.z = radians(swing(name))
        metal(list(plates(b))[2*i:])
        shot('plate%d'%i,(1.07,1.63,2.23),(0,.235,0),37,(792,550))


        scene.hall()
        fixture('engine_hand_rack')
        metal(list(hand(b))[4*i:])
        shot('hand%d'%i,(1.17,1.63,4.85),(0,.85,0),40,(792,438))


if __name__=='__main__':
    sys.path.insert(0,str(HERE))
    racks()
    if "--" not in sys.argv:
        pits()
