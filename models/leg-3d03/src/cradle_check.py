import bpy as b, numpy as np
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
from itertools import product
def objects(c):return [o for o in b.data.collections[c].all_objects if o.type=='MESH']
def mesh(objs):
    p,t=[],[]
    for o in objs:
        t.extend(tuple(len(p)+i for i in f.vertices) for f in o.data.loop_triangles)
        p.extend(o.matrix_world@v.co for v in o.data.vertices)
    return np.array(p)*1000,np.array(t)
def tree(p,t):return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
def sweep(p,t):
    n=len(p)
    edges=np.unique(np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1),axis=0)
    a,c=edges.T
    return tree(np.vstack([p,p-[0,1200,0]]),np.vstack([t,t+n,np.c_[a,c,c+n],np.c_[a,c+n,a+n]]))
allparts=objects('cradle')
p,t=mesh(allparts)
fixed=tree(*mesh(objects('shin')+objects('knee')))
hits=sweep(p,t).overlap(fixed)
print('1200 mm swept intersections',len(hits))
assert not hits
# Use the same triangle gap calculation as fit_check, in mm, restricted to local triangles.
import types
src=open('models/tools/fit_check.py').read()
exec(src[src.index('def crossed('):src.index('report["clearance_mm"]')])
skins={}
def region(p,t):
    idx,inv=np.unique(t,return_inverse=True)
    p,t=p[idx],inv.reshape(-1,3)
    key=len(skins)
    skins[key]=types.SimpleNamespace(p=p,t=t.tolist(),tree=tree(p,t),lo=p.min(0),hi=p.max(0))
    return key
armour=objects('calf_armour')
plates=region(*mesh([o for o in armour if o.name.startswith('LG-') and not o.name.startswith('LG-420')]))
shroud=region(*mesh([b.data.objects['LG-420__001']]))
def check(name,k,other,need):
    hits=skins[k].tree.overlap(skins[other].tree)
    g=need+1
    near=None
    A,B=skins[k],skins[other]
    for a,bx in ((A,B),(B,A)):
        for v in a.p:
            pt,_,_,distance=bx.tree.find_nearest(v,g)
            if distance is not None and distance<g:
                g,near=distance,(v,np.array(pt))
    # Edge interiors. Bin by length so a sphere query bounds each candidate.
    from mathutils.kdtree import KDTree
    def edges(s):
        t=np.array(s.t)
        return s.p[np.unique(np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),axis=1),axis=0)]
    ea,eb=edges(A),edges(B)
    mid=ea.mean(1)
    rad=np.linalg.norm(ea[:,0]-mid,axis=1)
    lengths=np.linalg.norm(eb[:,0]-eb[:,1],axis=1)
    bins=np.ceil(np.log2(lengths+.001))
    for size in set(bins):
        group=eb[bins==size]
        tree2=KDTree(len(group))
        for i,v in enumerate(group.mean(1)):tree2.insert(v,i)
        tree2.balance()
        lo,hi=group.min(1),group.max(1)
        active=np.where(((ea.max(1)+g>=lo.min(0))&(ea.min(1)-g<=hi.max(0))).all(1))[0]
        for j in active:
            u,v=ea[j]
            low,high=np.minimum(u,v)-g,np.maximum(u,v)+g
            for _,i,_ in tree2.find_range(mid[j],float(rad[j]+2**(size-1)+g)):
                if (low>hi[i]).any() or (high<lo[i]).any():continue
                d=crossed(u,v,*group[i])
                if d<g:g,near=d,(u,group[i][0])
    print(name,'hits',len(hits),'gap mm (capped)',round(g,4),near,flush=True)
    assert not hits and g>=need-.002
rails=[o for o in allparts if o.name.startswith('LG-444')]
bar=region(*mesh(rails))
q,f=mesh([o for o in allparts if o not in rails])
a=q[f].mean(1)
boss=(q[f,1].min(1)<-900)&(abs(abs(a[:,0])-552)<86)&(np.minimum(abs(a[:,2]-2296),abs(a[:,2]-4354))<86)
for k,name,need in [(region(q,f[~boss]),'frame',8),(region(q,f[boss]),'boss',2),(bar,'rail',.5)]:
    check(name+' / plates',k,plates,need)
    check(name+' / shroud',k,shroud,.499 if name=='boss' else need)
for o in armour:
    if o.name.startswith('S-36140') and o.get('owner')=='LG-420__001':
        x,y,z=np.array(o.location)*1000
        pts=mesh([o])[0]
        tip=pts[pts[:,1]>-1193.5]
        radius=np.linalg.norm(tip[:,[0,2]]-[x,z],axis=1).max()
        assert radius<18.5*np.cos(np.pi/24) and not tree(p,t).overlap(tree(*mesh([o])))
        g=skins[shroud].tree.find_nearest((x+35,-1193.5,z))[3]
        print(o.name,'gap',round(g,4),'screw radius',round(radius,4),'end',round(tip[:,1].max(),4))
        assert g<=.6
def cylinder(c,d,r,l,h):
    u=np.array([1,0,0])
    v=np.cross(d,u)
    pts=[c+d*z+r*(u*np.cos(a)+v*np.sin(a)) for z in [l,h] for a in np.arange(128)*np.pi/64]
    return BVHTree.FromPolygons(pts,[list(range(128)),list(range(128,256))]+[(i,(i+1)%128,(i+1)%128+128,i+128) for i in range(128)])
body=tree(*mesh([b.data.objects['LG-440__001']]))
assembly=tree(p,t)
for z in (4025.538,2875.538):
    c=np.array([0,-865.296,z])
    d=np.array([0,-.978148,-.207912])
    for r,l,h in [(318,-300,51.5),(352,51.5,96.5)]:
        assert not assembly.overlap(cylinder(c,d,r,l,h)),(z,r)
    for x,dz in product([-240,240],[-100,100]):
        assert not body.overlap(cylinder(np.array([x,0,round(z)+dz]),np.array([0,-1,0]),50.02,430.01,1400)),(z,x,dz)
print('PASS body, flange, wrench paths and assembly')
