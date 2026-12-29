"""Blender -b -P check_together.py. Additional checks against posed export triangles."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import assembled as a
from assembled import C, cart as h, np, pose, posts
import hand_sight as sight
import json, subprocess
from functools import lru_cache
from mathutils.bvhtree import BVHTree

bad = set()

def cross(rig,movers,others,label):
    for n in movers:
        if n not in rig:
            continue
        lo,hi,tree = rig[n]
        for k in others:
            if k not in rig:
                continue
            l,r,t = rig[k]
            if (lo<=r).all() and (hi>=l).all() and tree.overlap(t):
                bad.add((label,n,k))

def robot(hand):
    # The representative arm exports use the shoulder ball as origin.
    # Include these surfaces in addition to the four design rows.
    rot,shift = h.mast.LEVEL
    for path in (a.HERE.parents[1]/'arms/output').glob('arms_*.glb'):
        if path.name.startswith(('arms_hand_','arms_finger_')):
            for n,q in C.Glb(path).nodes.items():
                t = C.apply(q.world,q.tris) @ C.C3.T
                t = (t @ np.asarray(rot).T + shift + h.mast.UP)*[hand,1,1]
                yield n,t.min((0,1)),t.max((0,1)),t


@lru_cache(maxsize=1500)
def mesh(n,transform,draw):
    t = a.faces(({n:np.frombuffer(transform).reshape(4,4)},{n:draw}),n)
    return t.min((0,1)), t.max((0,1)), C.bvh(t)

def scene(state):
    m,draw = state
    return {n:mesh(n,x.tobytes(),draw.get(n,0)) for n,x in m.items()}

def ray(rig,eye,end,what):
    v = np.subtract(end,eye)
    length = np.linalg.norm(v)
    for n,(lo,hi,tree) in rig.items():
        if (lo>np.maximum(eye,end)).any() or (hi<np.minimum(eye,end)).any():
            continue
        if tree.ray_cast(eye,v/length,.95*length)[0] is not None:
            bad.add((what,n))

def surface(q):
    verts,faces = [],[]
    for pts,*_ in q.faces():
        faces.append(range(len(verts),len(verts)+len(pts)))
        verts.extend(pts)
    return BVHTree.FromPolygons(verts,faces)

def test(rig,stock,what,offset=(0,0,0)):
    # Move stock into the bench frame, only building BVHs on broad-phase hits.
    lo,hi = np.array([q.lo for q in stock])+offset,np.array([q.hi for q in stock])+offset
    trees = {}
    for n,(l,r,tree) in rig.items():
        for i in np.nonzero(((lo<=r)&(hi>=l)).all(1))[0]:
            q = stock[i]
            if i not in trees:
                trees[i] = surface(q.moved(offset))
            if tree.overlap(trees[i]):
                bad.add((what,n,q.key))

def trips(hand):
    arm = h.for_hand([q for q in h.arm_at_mast() if q.hi[1]>1.5])
    hall = [h.block(k,x,X,f,F,z,Z) for k,(x,f,z),(X,F,Z) in walls]
    exports = list(robot(hand))
    print(hand,len(exports),"robot meshes",flush=True)
    full = a.palm_stock(19)+a.digits()+a.thumb()
    for leaving in (False,True):
        state = pose(hand,parked=leaving,held=1)
        rig = scene(state)
        for n in ('Rails','Mat'):
            del rig[n]
        stock = arm+hall+(full if leaving else [])
        # Group by node and reject whole swept boxes first. A triangle
        # inside the post's bounding box need not cross the post itself.
        delta = np.array([(-dx,-d,0) for d in h.steps(0,h.frame.AWAY,92)
                          for dx in (-.025,0,.025)])
        for n,(l,r,tree) in rig.items():
            t = a.faces(state,n)
            lo,hi = t.min(1),t.max(1)
            candidates = [(q,q.lo,q.hi,None) for q in stock]
            if leaving:
                candidates.extend(exports)
            for q,ql,qh,tri in candidates:
                starts,ends = delta+ql,delta+qh
                mask = ((starts<=r)&(ends>=l)).all(1)
                if not mask.any():
                    continue
                near = ((lo<=ends[mask].max(0))&(hi>=starts[mask].min(0))).all(1)
                if not near.any():
                    continue
                tl,th = lo[near],hi[near]
                for d in delta[mask]:
                    if not ((tl<=qh+d)&(th>=ql+d)).all(1).any():
                        continue
                    if tree.overlap(surface(q.moved(d)) if tri is None else C.bvh(tri+d)):
                        bad.add(('out' if leaving else 'in',n,q.key if tri is None else q))
                        break
    print(hand,'in/out at centre and ±25 mm',flush=True)

def drivers(hand):
    counts = [0,0,0]
    for i,page in enumerate(h.palm.SUB.pages,1):
        front = {}
        if i in (7,8):
            side = 'L' if hand>0 else 'R'
            front = posts.run_out(['626_'+side],1)
            front['Jaw_626_'+side] = 1
        if i in (9,10):
            front = posts.run_out(['628'],1)
            front.update({n:1 for n in posts.NODES if n.startswith('Nose') and n.endswith('R' if hand>0 else 'L')})
        pn = {1:621,2:622,3:623,4:640,5:624,7:627,8:627,12:629,17:639,19:638}.get(i)
        v = a.hold('AR-'+str(pn),hand) if pn else {}
        if i in (7,8):
            v.update(a.hold('AR-626',hand))
        rig = scene(pose(hand,parked=i>=14,aside=i>10,holders=v,front=front))
        cross(rig,a.pair.P,a.low.P.keys() | a.high.P.keys(),'post at palm '+str(i))
        if i==2:
            for ring in h.heel_heads():
                for floor in (0,h.MAT[2]):
                    ray(rig,(*h.MATS[0],h.CROUCH+floor),h.out(ring),'heel')
        for p in h.palm.SUB.on(page):
            if not hasattr(p,'drive'):
                continue
            heads,d,r,_ = p.drive
            op = h.finger.neg(h.out(h.kit._mv(h.mast.LEVEL[0],d)))
            for j in range(len(p.placed)):
                top = h.out(h.add(h.mast.UP,h.mast.put(h.mast.LEVEL,heads[j])))
                test(rig,[h.shaft('driver',top,op,.30,.95*r)],'palm '+str(i))
                counts[0]+=1
                if i==10:
                    ray(rig,(hand*1.30,4.60,1.63),h.add(top,tuple(.012*u for u in op)),'block')
    floor = h.MAT[2] if hand>0 else 0
    for row in h.ORDER:
        for back in h.steps(0,posts.HANG,36):
            rig = scene(pose(hand,row=row,back=back))
            cross(rig,a.pair.P,a.low.P.keys() | a.high.P.keys(),'feed')

        for stem in h.carrier(row,posts.HANG):
            if stem.key=='stem':
                ray(rig,(-hand*1.30,4.60,1.63),sight.face(stem,False),'sleeve')
        rig = scene(pose(hand,row=row))
        for p in h.digit(row).pieces:
            if p.page!='palm':
                continue
            for q in h.seated(p.placed):
                if p.pn=='AR-566':
                    ray(rig,(hand*1.44,3.50,(h.CROUCH if row>.30 else 1.63)+floor),sight.face(q,False),'finger plug')
                else:
                    x,_,z = np.mean([q.lo,q.hi],0)
                    test(rig,[h.shaft('socket',(x,h.F+6.525,z),h.Y,.30,.013)],'finger')
                    ray(rig,(hand*1.44,3.85,1.63+floor),sight.face(q,True),'finger screw')
                    counts[1]+=1
    for i in (*h.FREE,*h.PINNED):
        rig = scene(pose(hand,parked=True,bridge=1,dz=0) if i in h.FREE else pose(hand,parked=True))
        test(rig,[h.shaft('thumb',(*h.pin_at(i),h.H+.522),h.Z,.40,.013+(.005 if i in h.FREE else 0))],'thumb')
        counts[2]+=1
    print(hand,'driver lanes',counts,flush=True)
    assert counts==[60,16,4]

def bridge(hand):
    # Compare the posed lift, including the drawn coil, against other exports.
    for u in np.linspace(0,1,80):
        for dz,o in ((a.lift.WITH,0),(a.lift.HIGH,1)):
            state = pose(hand,parked=True,bridge=u,dz=dz,opening=o)
            rig = scene(state)
            cross(rig,a.high.P.keys()-{'Leg_Clamp'},a.low.P.keys() | a.pair.P.keys(),'bridge')
    print(hand,'loaded and empty bridge',flush=True)

def floor():
    # Project the real triangles below head height. Keep the hall and the
    # conservative floor study too. Separate the moving stems from parked work.
    bins = {}
    def include(kind,t):
        v = t[t[:,:,2].min(1)<=1.75].reshape(-1,3)
        if len(v):
            bins.setdefault(kind,[]).append((v.min(0),v.max(0)))
    for sign in (1,-1):
        for phase,state in [('ride',pose(sign)),('locked',pose(sign,parked=True,bridge=1,dz=0)),
                            ('hang',pose(sign,row=.14,back=posts.HANG))]:
            for n in state[0]:
                if n in ('Rails','Mat'):
                    continue
                t = a.faces(state,n)
                if n in a.high.P or n.startswith(('Bridge','Trigger')):
                    # The outboard grips occupy only the aft end of the head.
                    outer = (np.abs(t[:,:,0])>.90).any(1)
                    include('locked' if phase=='locked' else 'bridge',t[outer])
                    include('core',t[~outer])
                else:
                    include('frame' if n in a.base.P else 'tail' if phase=='hang' else 'posts',t)
    for n in a.groups['hand_bench_side_arm']:
        include('stems',a.parts[n]['t']-[0,0,a.palm.Q-min(a.palm.WORK.values())])
    projections = []
    for kind,boxes in bins.items():
        x,f,_ = np.min(boxes,axis=(0,1))
        y,g,_ = np.max(boxes,axis=(0,1))
        print(kind,'bounds',np.round([x,y,f,g],4),flush=True)
        projections.append([kind,x,y,f,g])
    return projections

# Hall layout imports Pillow, available to the design Python interpreter.
def design(code,*args):
    return subprocess.check_output(['python3','-B','-c',code,*args],cwd=Path(h.__file__).parent,text=True)

def thumb_sight(hand):
    rig = scene(pose(hand,parked=True,bridge=1,dz=0))
    plug = next(q for p in h.thumb.SUB.pieces if p.page=='palm' for q in h.seated(p.placed))
    x,y,z = np.mean([plug.lo,plug.hi],0)
    for back in (.55,.40,.25,.10,0):
        eye = (*sight.thumb_stand(hand,back),1.63)
        ray(rig,eye,(x+hand*back,y,z-.08),'thumb plug '+str(hand))
    for o in (0,.5,1):
        dy = h.THUMB_BENCH-h.HOME
        h.at_hand(h.pick(a.lift.HIGH,o,dy=dy),dy,a.lift.HIGH,o,
                  ('grip handle','squeeze lever'),('behind',))

walls = json.loads(design('import hand_cart as h,json;print(json.dumps([(q.key,q.lo,q.hi) for q in h.walls()]))'))
for h.HAND in (1,-1):
    drivers(h.HAND)
    thumb_sight(h.HAND)
    print("Sight and tool faults",sorted(bad)[:10],flush=True)
    trips(h.HAND)
    bridge(h.HAND)
    print('Faults',sorted(bad)[:20],flush=True)
assert not bad,len(bad)
print(design('import hand_way as w,json,sys;w.exports(json.loads(sys.argv[1]))',json.dumps(floor())))
