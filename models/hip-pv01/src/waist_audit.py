"""Read mesh triangles from GLBs, including the accepted frame and both armour sets.
Samples, not a proof of continuous clearance. Units are robot millimetres.
"""
import json
import struct
from itertools import combinations
from math import radians, cos, sin, atan2
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
import numpy as np


def load(path):
    with path.open('rb') as stream:
        stream.seek(12)
        n,_ = struct.unpack('<II',stream.read(8))
        doc = json.loads(stream.read(n))
        stream.read(8)
        blob = stream.read()
    def values(i):
        a = doc['accessors'][i]
        v = doc['bufferViews'][a['bufferView']]
        return np.frombuffer(blob,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],
                             count=a['count']*(3 if a['type']=='VEC3' else 1),
                             offset=v.get('byteOffset',0)+a.get('byteOffset',0))
    def visit(i,m):
        node = doc['nodes'][i]
        x,y,z,w = node.get('rotation',(0,0,0,1))
        m = m @ Matrix.LocRotScale(Vector(node.get('translation',(0,0,0))),
                                  Quaternion((w,x,y,z)),Vector(node.get('scale',(1,1,1))))
        if 'mesh' in node:
            verts,faces = [],[]
            for p in doc['meshes'][node['mesh']]['primitives']:
                faces.append(values(p['indices']).astype(int).reshape(-1,3)+len(verts))
                pts = values(p['attributes']['POSITION']).reshape(-1,3)
                verts.extend(pts@np.array(m)[:3,:3].T+np.array(m)[:3,3])
            pts = np.array(verts)[:,[0,2,1]]*[1000,-1000,1000]
            yield node['name'],pts,np.vstack(faces),node.get('extras',{})
        for j in node.get('children',[]):
            yield from visit(j,m)
    for i in doc['scenes'][doc['scene']]['nodes']:
        yield from visit(i,Matrix.Identity(4))


def tree(points,faces):
    return BVHTree.FromPolygons(points.tolist(),faces.tolist(),all_triangles=True)


def rays(geometry):
    verts,faces = [],[]
    for v,f in geometry:
        faces.append(f+len(verts))
        verts.extend(v)
    bvh = tree(np.array(verts),np.vstack(faces))
    # Same interior and wall-graze distinction as waist_daylight.check_rays.
    for name,d in [('front',(0,-1,0)),('back',(0,1,0)),('left',(1,0,0)),('right',(-1,0,0)),
                   ('rear30',(0,cos(radians(30)),-.5))]:
        d = np.array(d)
        u = np.cross(d,[0,0,1])
        u = u/np.linalg.norm(u)
        a,b = np.mgrid[-1300:1301:5,-900:901:5].reshape(2,-1)
        start = [0,0,-50]+a[:,None]*u+b[:,None]*np.cross(u,d)-d*4000
        def interval(lo,hi):
            near,far = [],[]
            for i,k in enumerate(d):
                if k:
                    p,q = (lo[i]-start[:,i])/k,(hi[i]-start[:,i])/k
                    near.append(np.minimum(p,q))
                    far.append(np.maximum(p,q))
                else:
                    near.append(np.where((start[:,i]>=lo[i])&(start[:,i]<=hi[i]),-np.inf,np.inf))
            return np.max(near,axis=0), np.min(far,axis=0)
        entry,end = interval([-1100,-800,-500],[1100,800,349])
        inner,outer = interval([-1039.499,-739.499,-500],[1039.499,739.499,349])
        use = (entry<end)&(inner<outer)&(start[:,2]+np.where(np.isfinite(entry),entry,0)*d[2]>=-300)
        miss = []
        for p,t in zip(start[use],end[use]):
            if bvh.ray_cast(Vector(p),Vector(d),float(t+2))[0] is None:
                miss.append(p+d*((349-p[2])/d[2]) if d[2] else p)
        if miss and name in ('front','left','rear30'):
            u = np.array(miss)[:,1 if name=='left' else 0]
            v = np.array(miss)[:,1 if name=='rear30' else 2]
            for r in range(0,1050,25):
                pick = v[(abs(u)>=r)&(abs(u)<r+25)]
                if len(pick):
                    print('slice',name,r,len(pick),round(min(pick)),round(max(pick)))
        print('rays',name,int(use.sum()),'open',len(miss),np.round(np.percentile(miss,[0,100],axis=0)) if miss else '')


def review(env):
    folder = env['OUT'].parent
    parts = {}
    for tag in ['waist','armour-front','armour-rear','frame']:
        for uid,v,f,info in load(folder/('hip-pv01-'+tag+'.glb')):
            if tag=='waist':
                if uid.endswith('shoes'):
                    shoes = v,f
                    continue
                uid = uid.split('_body')[0]
                frame = env['source'](uid)[0]
            else:
                v[:,2] -= 10900
                if uid.startswith(('PV-101','PV-111','PV-400')):
                    print('stock',uid,np.round(np.ptp(v,axis=0)))
                if v[:,2].max() < -710:
                    continue
                frame = info.get('render_frame','pelvis')
            parts[uid] = v,f,frame,tag
    for num,z,x in [('300',-550,360),('310',-310,360),('320',320,340)]:
        v,f = shoes if num=='300' else parts['PV-'+num+'__001'][:2]
        surface = tree(v,f)
        print('stand',num,[round(surface.ray_cast((i*x,j*(451 if num=='320' else 430),z-50),(0,0,1))[3]-50,3)
                           for i in (-1,1) for j in (-1,1)])
    hardware(env,parts)
    insertion(parts)
    rays([(v,f) for v,f,_,_ in parts.values()])
    # Report triangle contacts separately from the sampled nearest surface gaps.
    seen = set()
    for yaw,lean in [(0,0),(-25,-10),(-25,10),(25,-10),(25,10)]:
        yaw_m = Matrix.Rotation(radians(yaw),3,'Z')
        lean_m = Matrix.Rotation(radians(lean),3,'X')
        data = {}
        for uid,(v,f,frame,tag) in parts.items():
            if uid.startswith('PV-330'):
                # Ideal telescoping stroke at the rod. This motion is only
                # for the audit, the installed game item remains static.
                a = lean_m@Vector((0,520,220))-Vector((0,500,-250))
                rot = Matrix.Rotation(atan2(20,470)-atan2(a.y,a.z),3,'X')
                local = v-[0,500,-250]
                neutral = Vector((0,20,470))
                axial = local@np.array(neutral.normalized())
                # End fitting and rod tip follow the upper eye together.
                local[axial>360] += np.array(neutral.normalized())*(a.length-neutral.length)
                v = local@np.array(rot).T+[0,500,-250]
            elif frame=='hip_lean' or (uid.startswith('PV-P40120') and uid.endswith(('2','4'))):
                v = v@np.array(lean_m).T
            if frame in ('hip_yaw','hip_lean'):
                v = v@np.array(yaw_m).T
            data[uid] = v,f,v.min(0),v.max(0),frame,tag
        trees = {}
        def get(key):
            if key not in trees:
                trees[key] = tree(*data[key][:2])
            return trees[key]
        warnings = []
        for a,b in combinations(data,2):
            va,fa,la,ha,ma,ta = data[a]
            vb,fb,lb,hb,mb,tb = data[b]
            if ta!='waist' or (a,b) in seen or (yaw and ma==mb and not a.startswith('PV-330')):
                continue
            gap = max(np.maximum(la-hb,lb-ha))
            if gap>=15:
                continue
            if gap<-.01 and get(a).overlap(get(b)):
                warnings.append((a,b,'contact'))
                if not yaw:
                    indexes = [i for i,_ in get(a).overlap(get(b))]
                    patch = va[fa[indexes]].mean(axis=1)
                    print('patch',a,b,np.round(patch.min(0)),np.round(patch.max(0)))
                seen.add((a,b))
            elif ma!=mb:
                dist = min(get(key).find_nearest(Vector(p))[3] for key,pts in [(a,vb),(b,va)] for p in pts)
                if dist<15:
                    warnings.append((a,b,round(dist,2)))
        print('pose',yaw,lean,len(warnings),'contacts or close pairs')
        for a,b,d in warnings:
            print(' ',a,b,d)


def hardware(env,parts):
    game = env['game']
    slots = {'pelvis':game['assembly_patches']['pelvis']['add_slots'],
             **{k:game['assemblies'][k]['slots'] for k in ('hip_yaw','hip_lean')}}
    names = {'base_ring':'300','pinion':'301','yaw_stop':'302','ring':'310',
             'lean_stop':'314','cap':'312','key':'321'}
    for group,number in names.items():
        count,failed = 0,[]
        for frame,rows in slots.items():
            for slot,row in rows.items():
                key = slot.split('/')[0]
                if '/washer_' not in slot or not (key==group or key.startswith(group+'_')):
                    continue
                i = 1 if key==group else int(key.split('_')[-1])
                v,f = parts[f'PV-{number}__{i:03}'][:2]
                surface = tree(v,f)
                w = game['sources'][row['pose_source']]
                x,z,y = w['position']
                centre = Vector((x*1000,-y*1000,z*1000-env['frames'][frame]))
                washer = w['primitives'][0]
                normal = Vector((1 if x>0 else -1,0,0) if group=='cap' else (0,0,1))
                axis = Vector((0,1,0))
                seat = centre-normal*washer['length']*500
                count += 1
                r = washer['outer']*1000-1
                hits = [surface.ray_cast(seat+normal*2+r*(axis*cos(a)+normal.cross(axis)*sin(a)),-normal,4)[3]
                        for a in np.arange(8)*np.pi/4]
                if not all(d is not None and abs(d-2)<.2 for d in hits):
                    failed.append(slot)
        print('washer rim',group,count-len(failed),'of',count,'supported',failed[:2])


def insertion(parts):
    # Trial straight approaches in manual order, prior waist parts and frame.
    placed = {uid:(v,f) for uid,(v,f,_,tag) in parts.items() if tag=='frame'}
    trees = {key:tree(*value) for key,value in placed.items()}
    def order(key):
        return key.split('__')[0].split('-')[1]
    for group in '300 301 302 303 403 310 311 314 313 320 312 330 P40120 321 404'.split():
        for key,(v,f,_,tag) in parts.items():
            if tag!='waist' or order(key)!=group:
                continue
            direction = np.array([0,0,1])
            if group in ('311','312','313','404','P40120'):
                direction = np.array([np.sign(v[:,0].mean()),0,0])
            if group=='330':
                direction = np.array([0,1,0])
            touched = {}
            for d in (800,500,300,200,150,100,75,50,25,10,5,1):
                p = v+d*direction
                lo,hi = p.min(0),p.max(0)
                candidate = None
                for uid,(q,_) in placed.items():
                    if uid in touched or np.any(lo>=q.max(0)) or np.any(hi<=q.min(0)):
                        continue
                    if candidate is None:
                        candidate = tree(p,f)
                    if candidate.overlap(trees[uid]):
                        touched[uid] = d
            if touched:
                print('approach',key,touched)
            placed[key] = v,f
            trees[key] = tree(v,f)
