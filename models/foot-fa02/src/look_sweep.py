"""Headless Blender: -P look_sweep.py -- --shells shells.
Minimise over relative poses. Each transform shared by a rigid group is applied
once. BVH triangle intersection, vertex/face and segment-interior distances.
"""
import argparse,itertools,math,re,sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

def core(o):
    n=o.name.split('.')[0]
    if n in ('FA-201','FA-220-D'):return 'roll'
    if n in ('FA-200','FA-203','FA-205','FA-207','FA-209','FA-220-B','FA-220-C','FA-230-C','FA-230-D') or re.fullmatch('FA-5.*-B',n):return 'pitch'
    return None

def turn(axis,deg,c):
    t=Matrix.Translation(c)
    return t@Matrix.Rotation(math.radians(deg),4,axis)@t.inverted()
def pose(phi,rho,theta):
    c=(0,0,1)
    p=turn('X',-phi,c)
    r=p@turn('Y',rho,c)
    return dict(pitch=p,roll=r,calf=r,rear=Matrix.Identity(4),
                forefoot=turn('X',theta,(0,1.340,.350)))

def dot(a,b):return np.einsum('ij,ij->i',a,b)
class Surface:
    def __init__(self,objects):
        vertices,triangles,self.names=[],[],[]
        for o in objects:
            k=len(vertices)
            vertices.extend(tuple(o.matrix_world@v.co) for v in o.data.vertices)
            triangles.extend(tuple(k+i for i in t.vertices) for t in o.data.loop_triangles)
            self.names.extend([o.name.split(' ')[0]]*len(o.data.loop_triangles))
        self.v=np.array(vertices)
        self.t=np.array(triangles)
        self.bvh=BVHTree.FromPolygons(vertices,triangles,all_triangles=True)
        # Spatially order triangle edges for bottom-up box pruning.
        e=np.unique(np.sort(self.t[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
        mid=self.v[e].mean(1)
        q=np.floor((mid-mid.min(0))/np.maximum(np.ptp(mid,axis=0),1e-8)*1023).astype(np.int64)
        key=sum(((q[:,j]>>i)&1)<<(3*i+j) for i in range(10) for j in range(3))
        self.e=e[key.argsort()]
        self.lo=self.v.min(0)
        self.hi=self.v.max(0)
        self.boxes=self.hierarchy(self.v)
    def hierarchy(self,v):
        a,b=v[self.e.T]
        lo,hi=np.minimum(a,b),np.maximum(a,b)
        boxes=[(lo,hi)]
        while len(lo)>1:
            ix=np.arange(0,len(lo),2)
            lo=np.minimum.reduceat(lo,ix)
            hi=np.maximum.reduceat(hi,ix)
            boxes.append((lo,hi))
        return boxes

def edges(a,b,v,bound):
    # Prune complete blocks of edge pairs; endpoint minima are covered by BVH queries.
    aa=a.boxes
    bb=b.hierarchy(v)
    i=j=np.array([0])
    for level in reversed(range(max(len(aa),len(bb))-1)):
        l,h=aa[min(level,len(aa)-1)]
        m,n=bb[min(level,len(bb)-1)]
        if level<len(aa)-1:
            i=np.concatenate((2*i,2*i+1)); j=np.tile(j,2)
        if level<len(bb)-1:
            j=np.concatenate((2*j,2*j+1)); i=np.tile(i,2)
        ok=(i<len(l))&(j<len(m))
        i,j=i[ok],j[ok]
        d=np.maximum(0,np.maximum(l[i]-n[j],m[j]-h[i]))
        ok=dot(d,d)<bound*bound
        i,j=i[ok],j[ok]
        if not len(i):return bound
    p,u=a.v[a.e[i].T]
    q,w=v[b.e[j].T]
    u,w,r=u-p,w-q,q-p
    cross=np.cross(u,w)
    den=dot(cross,cross)
    s=dot(np.cross(r,w),cross)
    t=dot(np.cross(r,u),cross)
    good=(s>0)&(s<den)&(t>0)&(t<den)
    if np.any(good):
        bound=min(bound,np.min(abs(dot(r[good],cross[good]))/np.sqrt(den[good])))
    return bound

def transform(v,m):
    return v@m[:3,:3].T+m[:3,3]
def nearby(a,v,d):
    delta=np.maximum(0,np.maximum(a.lo-v,v-a.hi))
    return v[dot(delta,delta)<d*d]
def gap(a,b,m,limit):
    # Work in A's rest frame. Only B moves.
    v=transform(b.v,np.array(m))
    delta=np.maximum(0,np.maximum(a.lo-v.max(0),v.min(0)-a.hi))
    if np.linalg.norm(delta)>=limit:return limit
    if not delta.any():
        other=BVHTree.FromPolygons(v.tolist(),b.t.tolist(),all_triangles=True)
        hits=a.bvh.overlap(other)
        if hits:
            print("    intersection",sorted({(a.names[i],b.names[j]) for i,j in hits})[:8],flush=True)
            return 0.
    for surface,cloud in ((a,v),(b,transform(a.v,np.array(m.inverted())))):
        for point in nearby(surface,cloud,limit):
            d=surface.bvh.find_nearest(point,limit)[3]
            if d is not None and d<limit:limit=d
    return edges(a,b,v,limit)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--shells',nargs='+',required=True)
    p.add_argument("--by-role",action="store_true",help="Supplemental pass separating shared actuator parts by source role")
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.context.view_layer.layer_collection.children['context'].exclude=False
    bpy.context.view_layer.update()
    collections=bpy.data.collections
    groups={o['merge_group'] for name in args.shells for o in collections[name].all_objects}
    objects={g:list(collections[g].all_objects) for g in groups}
    motion={g:os[0]['motion_group'] for g,os in objects.items()}
    for k in ('pitch','roll'):
        objects[k]=[o for o in collections['context'].all_objects if core(o)==k]
        motion[k]=k
    objects['calf']=list(collections['lg01_calf'].all_objects)
    motion['calf']='calf'
    if args.by_role:
        # Shared FA-526/527-B eyes 3 and 4 belong to the fixed and moving
        # forefoot clevises. Use their respective actual hinge parents here.
        for index,role in [('003','rear'),('004','forefoot')]:
            key='eye-'+index
            objects[key]=[o for o in objects['pitch'] if '/F_' in o.get('source_role','') and o.name.split(' ')[0].endswith(index)]
            objects['pitch']=[o for o in objects['pitch'] if o not in objects[key]]
            motion[key]=role
            assert len(objects[key])==2
    surfaces={k:Surface(os) for k,os in objects.items()}
    pairs=[(g,k,25) for g in sorted(groups) for k in ('pitch','roll','calf')]
    if args.by_role:pairs.extend((g,k,25) for g in sorted(groups) for k in ('eye-003','eye-004'))
    if {'toe-cap' ,'upper-plate'}<=groups:pairs.append(('toe-cap','upper-plate',10))
    failures=0
    for a,b,required in pairs:
        active={motion[a],motion[b]}
        angles=[range(-20,21,5) if active & {'pitch','roll','calf'} else (0,),
                range(-10,11,5) if active & {'roll','calf'} else (0,),
                range(0,31,5) if 'forefoot' in active else (0,)]
        best=100.
        for xyz in itertools.product(*angles):
            m=pose(*xyz)
            d=gap(surfaces[a],surfaces[b],m[motion[a]].inverted()@m[motion[b]],best)
            if d<best:best,worst=d,xyz
        ok=best*1000>=required
        failures+=int(not ok)
        print('PASS' if ok else 'FAIL',a,b,'%.3f mm'%(best*1000),'phi,rho,theta',worst,flush=True)
    print('315 configurations, %d pairs, %d failures'%(len(pairs),failures),flush=True)
    if failures:raise RuntimeError('Sweep clearance below spec')
if __name__=='__main__':main()
