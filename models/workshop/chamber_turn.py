"""The game's real ring meshes against the ring stand, turned any way: does anything touch?

    blender -b --factory-startup --python-exit-code 1 --python models/workshop/chamber_turn.py -- [TURNS]

Uses chamber_sheet.pose(). The catch pin is tried home and pulled, the knob pulled. Prints HITS none, or the first turn of each touch.
"""
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
A = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
src = HERE/"chamber_sheet.py"
g={'__file__':str(src),'__name__':'sheet'}; exec(compile(src.read_text(),'sheet','exec'),g)
import bpy
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
C4,C4I=g['C4'],g['C4I']
def load(p,want):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(p)); out={}
    for o in set(bpy.data.objects)-old:
        if o.type=='MESH' and want(o.name): out[o.name]=([C4I@v.co for v in o.data.vertices],[tuple(q.vertices) for q in o.data.polygons])
    return out
st=load(HERE/'output'/'ring_stand.glb',lambda n:True); assert len(st)==4,st.keys()
ring={}
for f in ('boosters_chamber','boosters_small_chamber'):
    for n,(v,q) in load(g['PARTS']/(f+'.glb'),lambda n:n.endswith('__001') and n in g['RINGS']).items():
        m=g['seat'](n); d=Vector((.0135*.70710678,0,-.0135*.70710678)) if n[:6] in('BP-152','BP-155') else Vector()
        ring[n]=([m@p+d for p in v],q)
        if n[:6]=='BP-152': ring['BP-152 home']=([m@p for p in v],q)
print('RING',sorted(ring))
tree=lambda part,m:BVHTree.FromPolygons([m@p for p in part[0]],part[1])
random.seed(4); hits={}; arm=Vector((-1,0,0)); N=int(A[0]) if A else 400; front=0
turns=[Matrix.Identity(4)]+[Quaternion(tuple(random.gauss(0,1) for _ in range(4))).normalized().to_matrix().to_4x4() for _ in range(N)]
for k,R in enumerate(turns):
    P=g['pose'](R,arm); arm=P['Arm'].to_3x3()@Vector((-1,0,0)); front=max(front,arm.z)
    T={n:tree(st[n],P[n]) for n in st}; U={n:tree(ring[n],R) for n in ring}
    for a in ('Base','Arm','Yoke'):
        for n in ring:
            if T[a].overlap(U[n]): hits.setdefault((a,n),k)
    if k==0:
        lift=Matrix.Translation((0,.0008,0))
        for n in ring:
            if T['Cradle'].overlap(tree(ring[n],lift)): hits.setdefault(('Cradle, ring lifted .8 mm',n),k)
    for a,b in (('Cradle','Arm'),('Cradle','Base'),('Yoke','Base')):
        if T[a].overlap(T[b]): hits.setdefault((a,b),k)
print('TURNS',len(turns),'arm at most %.2f to the player'%front,'HITS',hits or 'none')
sys.exit(bool(hits))
