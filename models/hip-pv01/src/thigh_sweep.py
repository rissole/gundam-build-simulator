"""Blender 5.2: --parts front_guard_l front_guard_r --min-mm 15 --hinge 35
or --parts PV-510 --min-mm 25. Check both hands using the actual triangle
surfaces. Angles in degrees. Bisection returns the clear end of a 0.02° bracket.
"""
import argparse,itertools,math,sys
import bpy
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

D=bpy.data
def rot(axis,degrees):
    return np.asarray(Matrix.Rotation(math.radians(degrees),3,axis))
def attitude(s,f,a,t):
    return rot('Y',-s*a)@rot('X',f)@rot('Z',s*t)
def mesh(objects,group=None):
    pts=[];faces=[];offset=0
    for o in objects:
        d=o.data
        p=np.empty(len(d.vertices)*3,'f')
        d.vertices.foreach_get('co',p)
        m=np.array(o.matrix_world)
        p=p.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        f=np.empty(len(d.loop_triangles)*3,'i')
        d.loop_triangles.foreach_get('vertices',f)
        f=f.reshape(-1,3)
        if group:
            ix=o.vertex_groups[group].index
            mask=np.array([any(g.group==ix for g in v.groups) for v in d.vertices])
            f=f[mask[f[:,0]]]
        pts.append(p);faces.append(f+offset);offset+=len(p)
    return np.concatenate(pts),np.concatenate(faces)
def reduce_mesh(p,f):
    idx,inv=np.unique(f.ravel(),return_inverse=True)
    return p[idx],inv.reshape(-1,3)
def bvh(p,f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def pose(p,center,r):
    return (p-center)@r.T+center
def near(tree,p,limit):
    for v in p:
        if tree.find_nearest(v,limit)[0] is not None:return True
    return False
def blocked(tree,p,f,limit):
    # Cover each candidate face by disks. A disk centre farther than r+limit
    # certifies its entire face. Split uncertain triangles along the longest
    # edge. At 0.2 mm conservatively treat remaining uncertainty as blocked.
    stack=list(p[f])
    while stack:
        a,b,c=stack.pop()
        mid=(a+b+c)/3
        r=max(float(q@q) for q in (a-mid,b-mid,c-mid))**.5
        hit=tree.find_nearest(mid,r+limit)
        if hit[0] is None:continue
        if hit[3]<limit or r<.0002:return True
        ab,bc,ca=a-b,b-c,c-a
        e=ab@ab,bc@bc,ca@ca
        if e[1]==max(e):a,b,c=b,c,a
        elif e[2]==max(e):a,b,c=c,a,b
        v=(a+b)*.5
        stack.extend(((a,v,c),(v,b,c)))
    return False
def selected(names):
    out=set()
    for n in names:
        matches=(D.collections[n].all_objects if n in D.collections else
                 [o for o in D.collections['armour_front'].all_objects
                  if o.name==n or o['part_id']==n or o['part_id'].startswith(n+'-') or o['motion_group']==n])
        if not matches:raise ValueError(n)
        out.update(matches)
    return out
def sweep(args):
    limit=args.min_mm/1000
    for s,h in ((-1,'L'),(1,'R')):
        H=np.array((s*1.10,0,9.20));P=np.array((s*1.025,.86,10.29))
        objs=[o for o in selected(args.parts) if s*o.matrix_world.translation.x>0]
        if not objs:continue
        p,f=mesh(objs)
        thigh,tf=mesh(D.objects['thigh_'+h].children)
        # A point below H can rise by at most 1-cos(16) times its
        # depth plus sin(16) times its horizontal radius.
        z=thigh[:,2]-9.2
        high=9.2+z*math.cos(math.radians(16))+np.linalg.norm(thigh[:,:2]-H[:2],axis=1)*math.sin(math.radians(16))
        thigh,tf=reduce_mesh(thigh,tf[high[tf].max(1)>p[:,2].min()-limit-.02])
        tree=bvh(thigh,tf)
        top=high.max()+limit
        p,f=reduce_mesh(p,f[(p[f,2].min(1)<top)])
        worst=-1;count=0
        for fwd,a,t in itertools.product(range(-20,31,5),range(-6,16,3),(0,-10,10)):
            fwd/=2
            if math.hypot(fwd,a)>16:continue
            count+=1
            r=attitude(s,fwd,a,t)
            def collision(angle):
                moving=pose(p,P,rot('X',angle)) if angle else p
                # Compare in the local thigh frame so the tree is immutable.
                q=pose(moving,H,r.T)
                eligible=(q[f,2].min(1)<=8.5061+limit)
                if not eligible.any():return False
                faces=f[eligible]
                if near(tree,q[np.unique(faces)],limit):return True
                return blocked(tree,q,faces,limit)
            angle=0
            if collision(0):
                if not args.hinge or collision(args.hinge):
                    raise RuntimeError(f'FAIL {h} {fwd,a,t} at {args.hinge or 0} deg')
                lo=0;angle=args.hinge
                while angle-lo>.02:
                    mid=(lo+angle)/2
                    if collision(mid):lo=mid
                    else:angle=mid
            if angle>worst:worst=angle;critical=(fwd,a,t)
        print(f'PASS {h}: {count} poses, >= {args.min_mm:g} mm, max guard {worst:.4f} deg at {critical}',flush=True)
def service():
    for s,h in ((-1,'L'),(1,'R')):
        surfaces=[]
        for o in D.collections['armour_front'].all_objects:
            latch=o['part_id']=='PV-511'
            hand=1 if o.location.x>0 else -1
            for g in (['hinge','latch_'+('r' if hand>0 else 'l')] if latch else [None]):
                p,f=reduce_mesh(*mesh([o],g))
                if o['motion_group'].startswith('guard_'):
                    p=pose(p,(hand*1.025,.86,10.29),rot('X',70))
                if o['motion_group'].startswith('outer_plate') or (latch and g!='hinge'):
                    p=pose(p,(hand*1.9,0,10.25),rot('Y',-hand*65))
                surfaces.append((p,f))
        pts=np.concatenate([q for q,_ in surfaces])
        faces=[];offset=0
        for q,f in surfaces:faces.append(f+offset);offset+=len(q)
        tree=bvh(pts,np.concatenate(faces))
        # Cover the pull box with its bounding sphere and each tool tube
        # by balls spaced at most 10 mm along its axis, allowing half a step.
        margins=[tree.find_nearest((s*.78,.94,9.05))[3]-math.sqrt(.2**2*2+.14**2)]
        for x,z,lo,hi,r in [(.71,8.6,.675,1.015,.08)]+[(x,z,.4,1.2,.04) for x in (.58,1.62) for z in (8.43,8.55)]:
            margins.append(min(tree.find_nearest((s*x,y,z))[3] for y in np.linspace(lo,hi,82))-r-.005)
        visible=tree.ray_cast((s*1.88,0,8.60),(s,0,0))[0] is None
        print('Service',h,'conservative distances mm',np.round(np.array(margins)*1000,2),'clevis visible',visible)
        if min(margins)<.01 or not visible:raise RuntimeError('FAIL service')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--parts',nargs='+',required=True)
    parser.add_argument('--min-mm',type=float,required=True)
    parser.add_argument('--hinge',type=float)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    service()
    sweep(args)
