"""Blender mesh and site checks. No registration or game startup."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from parts import *
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

EPS = 3e-6  # WB4 shared-face float precision


def read(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(file))
    return {o.name:o for o in bpy.context.scene.objects}


def geometry(o):
    data = o.data
    a = np.empty(3*len(data.vertices),'f')
    data.vertices.foreach_get('co',a)
    m = np.array(o.matrix_world)
    v = a.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    v = v[:,[0,2,1]]*[1,1,-1]
    t = np.empty(3*len(data.polygons),'i')
    data.loops.foreach_get('vertex_index',t)
    return v,t.reshape(-1,3)


def tree(v,t):
    return BVHTree.FromPolygons(v.tolist(),np.asarray(t).tolist(),all_triangles=True)


def site():
    w = b.W
    z = w.zones
    l,h = z.load()
    work = l['workshop']
    stands = [(-1.54,1.21,20.60,21.10),(.77,2.43,20.11,20.65)]
    cart = z.rect(*w.CART,1.4,1.4)
    assert min(z.gap(cart,r) for r in stands) >= .9
    obstacles = [(k,r) for k,u in z.units(l,h).items() for r in u.rects]
    for item in work['solids']:
        if item['solid'] and item['parent'] not in ('crane_bridge','crane_trolley'):
            lo,hi = z.world_box(item,work['groups'])
            if hi[1]>.02 and lo[1]<4.4:
                obstacles.append((item['id'],(lo[0],hi[0],lo[2],hi[2])))
    for r in stands+[cart]:
        assert z.inside(r,z.ZONES['module']['rects'])
        for k,q in obstacles:
            assert z.gap(r,q)>=.90,(r,k,q)
    print('Layout floor neighbours and cart aisle clear')


def pockets():
    nodes = read(OUT/'axle_block.glb')
    v,t = geometry(nodes['AxleBlock'])
    v -= BLOCK
    bed = tree(v,t)
    assert abs(v[:,1].min())<EPS and v[:,1].max()<.590
    prev = -10
    for i,x in enumerate(XS):
        side = (-1)**i
        assert np.allclose(nodes['Shoulder%d'%i].location,[x,0,.58],atol=EPS)
        group = list(axle(side))
        assert len(group)==12
        pieces = {uid:np.array(a) for uid,a,_ in group}
        all_v = np.vstack(list(pieces.values()))
        assert x+all_v[:,0].min()-prev>.18
        prev = x+all_v[:,0].max()
        shaft = pieces['BP-203__00%d'%(1 if side==1 else 2)]
        tongue = shaft[shaft[:,1]<.58-EPS]
        assert np.all(np.abs(tongue[:,[0,2]])<=[.052,.143])
        assert abs(tongue[:,1].min()-.55)<EPS
        for dx,dz,y in [(0,0,.55),(-.1,0,.58),(.1,0,.58)]:
            assert abs(bed.ray_cast((x+dx,1,dz),(0,-1,0))[0].y-y)<EPS
        # Above the shoulder, the 150 mm journal clears the outboard bolts. Sweep the tongue.
        for dy in np.linspace(EPS,.031,32):
            assert not bed.overlap(tree(shaft+[x,dy,0],group[0][2]))
        # Nut sweep and socket extension to clear the lip, then 300 mm handle.
        assert .148+.05 < .69-.25
        for uid,a in pieces.items():
            if uid.startswith(('H-10040','H-08040')):
                c = (a.min(0)+a.max(0))/2
                r = np.linalg.norm(c[[0,2]])
                assert r-.014>.10 and abs(c[0])+.014<.69-.25
                assert a[:,1].max()+.09>all_v[:,1].max()+.025
        assert abs(all_v[:,1].max()-.974)<EPS
    print('Four complete axle sets, shoulder and tongue seats, vertical sweeps, tool envelopes')


if __name__=='__main__':
    pockets()
    site()
