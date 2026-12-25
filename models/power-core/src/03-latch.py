"""Build in Blender from repo root with -b --factory-startup -P models/power-core/src/03-latch.py.
Pass -- render to make the five-view evidence board from the saved file.
"""
import sys, csv, random, itertools
from math import sin, cos, pi, radians, hypot, sqrt, atan2, tan
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, "design/torso/core")
import door_checks as D
sys.path.insert(0, "models/kit/src")
from skin import skin

ROOT = Path("models/power-core").resolve()
WORK = ROOT / 'work/03-latch'
NAME = '03-latch'
KIT = {'dark steel':'K.Frame', 'bright steel':'K.Chrome', 'bronze':'K.Bronze', 'ochre':'K.Ochre'}
counts = {**dict.fromkeys(range(520,526),8), **dict.fromkeys(range(530,535),1),
          **dict.fromkeys(range(550,557),1),553:5}
with open('design/torso/core/core-components.csv', newline='') as stream:
    parts = {r['part_id']:r for r in csv.DictReader(stream)}
scene = bpy.context.scene
objects = {}
geometry = {}
tau = 2*pi

def init():
    global collection
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global scene
    scene = bpy.context.scene
    bpy.context.preferences.filepaths.save_version = 0
    collection = bpy.data.collections.new(NAME)
    scene.collection.children.link(collection)
    with bpy.data.libraries.load(str(Path("models/kit/kit.blend").resolve())) as (src,dst):
        dst.materials = list(KIT.values())
    scene.unit_settings.system = 'METRIC'

# Construction coordinates are millimetres in the (u,w,d) frame.
def repair(o, clean=False):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    if clean:
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.0003)
        bmesh.ops.dissolve_limit(bm, angle_limit=.0001, verts=list(bm.verts),
                                 edges=list(bm.edges),use_dissolve_boundaries=False)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return o

def solid(v,f):
    m = bpy.data.meshes.new("stock")
    m.from_pydata(v,[],f)
    o = bpy.data.objects.new("stock",m)
    collection.objects.link(o)
    return repair(o)

def loft(sections, closed=False):
    n,k = len(sections[0]),len(sections)
    faces = []
    for i in range(k if closed else k-1):
        a,b = i*n, (i+1)%k*n
        for j in range(n):
            l = (j+1)%n
            faces.append((a+j,a+l,b+l,b+j))
    if not closed:
        faces.extend([list(reversed(range(n))),list(range((k-1)*n,k*n))])
    return solid([p for section in sections for p in section],faces)

def prism(poly,lo,hi,along=False):
    return loft([[(h,x,y) if along else (x,y,h) for x,y in poly] for h in (lo,hi)])

def box(x,X,y,Y,z,Z):
    return prism([(x,y),(X,y),(X,Y),(x,Y)],z,Z)

def turn(profile, n=64, center=(0,0), along=False, tube=False, phase=0):
    angles = [phase+tau*i/n for i in range(n)]
    def ring(h,r):
        return [(h,x,y) if along else (x,y,h) for x,y in
                 [(center[0]+r*cos(a),center[1]+r*sin(a)) for a in angles]]
    return loft([ring(h,r) for h,r in profile],tube)

def cyl(r,a,b,x=0,y=0,n=32):
    return turn([(a,r),(b,r)],n,(x,y))

def bar(profile,d=40,n=64,tube=False):
    return turn(profile,n,(0,d),True,tube)

def apply(o,m):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)
    assert len(o.data.vertices)>0, o.name

def mill(o,*cutters,add=False):
    for c in cutters:
        m = o.modifiers.new("machine","BOOLEAN")
        m.operation = 'UNION' if add else 'DIFFERENCE'
        m.solver = 'MANIFOLD'
        m.object = c
        apply(o,m)
        mesh = c.data
        bpy.data.objects.remove(c,do_unlink=True)
        bpy.data.meshes.remove(mesh)
    return repair(o,True)

def bevel(o,width,steps=2):
    m = o.modifiers.new("edge break","BEVEL")
    m.width,m.segments,m.limit_method = width,steps,'ANGLE'
    m.angle_limit = radians(32)
    m.use_clamp_overlap = True
    apply(o,m)
    return o

def arc(x,y,r,start,end,n):
    return [(x+r*cos(radians(a)),y+r*sin(radians(a))) for a in
            [start+(end-start)*i/n for i in range(n+1)]]

def basis(angle):
    return Matrix.Rotation(radians(angle),4,'Z')

def finish(num,o,mid=(0,0,0)):
    pid = f'PC-{num}'
    row = parts[pid]
    assert counts[num] == int(row['qty'])
    repair(o,True)
    m = o.data
    m.name = pid + ' ' + row['name']
    m.materials.clear()
    m.materials.append(bpy.data.materials[KIT[row['finish']]])
    for v in m.vertices:
        v.co = (v.co-Vector(mid))*.001
    m.update()
    skin(o, fine=True)
    m = o.data
    m.calc_loop_triangles()
    bm = bmesh.new()
    bm.from_mesh(m)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges), (pid,'open or inverted edge')
    assert bm.calc_volume(signed=True)>0, pid
    bm.free()
    verts = np.array([tuple(v.co) for v in m.vertices])*1000+mid
    tri = np.array([tuple(t.vertices) for t in m.loop_triangles])
    geometry[num] = (verts,tri)
    print(pid,len(tri),'triangles',flush=True)
    for i in range(counts[num]):
        k = i+1
        inst = f'{pid}__{k:03d}'
        q = o if not i else bpy.data.objects.new(inst,m)
        if i: collection.objects.link(q)
        q.name = inst
        ang = 22.5+45*i if num<530 else 0 if num==530 else -22.5
        offset = Vector(mid)
        if num==553: offset.x += 258+28.8*i
        frame = Matrix.Translation((0,-1.06,0)) @ Matrix.Rotation(pi/2,4,'X') @ basis(ang)
        q.matrix_world = frame @ Matrix.Translation(offset*.001)
        group = ('door' if num in (520,521,530) else 'lever' if num>=531 else
                 f'latch_spring_{k}' if num==523 else f'latch_{k}')
        for key,value in dict(instance_id=inst,part_id=pid,part_name=row['name'],finish=row['finish'],
                merge_group='PC-150 '+group,motion_group=group,armor=False,provisional=False).items():
            q[key] = value
        objects[num,i] = q

def spring():
    # End turns close against their neighbours. Each pentagon stays in a radial plane.
    sections = []
    for i in range(149):
        t = 10*i/148
        a = tau*t
        x = 233.25 + 2.55*t + (53.5-25.5)/8*max(0,min(8,t-1))
        ring = []
        for j in range(5):
            b = tau*j/5 + pi/2
            r = 15.75+1.25*cos(b)
            ring.append((x+1.25*sin(b),r*cos(a),40+r*sin(a)))
        sections.append(ring)
    return loft(sections)

def latch():
    profile = [(-32,18),(32,18),(32,28),(18.5,28),(18.5,60),(14.5,64),
               (-14.5,64),(-18.5,60),(-18.5,28),(-32,28)]
    o = bevel(prism(profile,288,332,True),1.6,3)
    mill(o,bar([(285,15.02),(335,15.02)]),*[cyl(4,16,30,310,y) for y in (-25.3,25.3)],
         *[cyl(6.8,28,34,310,y) for y in (-25.3,25.3)])      # spot faces: the screws' heads sit flat beside the body
    finish(520,o,(310,0,40))
    finish(521,bar([(288,12.45),(288,14.5),(288.5,15),(331.5,15),(332,14.5),
                    (332,12.45),(331.58,12.03),(288.42,12.03)],tube=True),(310,0,40))
    o = bar([(214,11.35),(214.65,12),(382.2,12),(382.2,17),(383.2,18),
             (422.7,18),(423.65,17.68),(436.6,11.2),(437,10.6)])
    mill(o,cyl(6,19,46,223))
    finish(522,o,(325.5,0,40))
    finish(523,spring(),(288,0,40))
    collar = bar([(210,16.8),(211.2,18),(230.8,18),(232,16.8)])
    mill(collar,bevel(box(210,232,-14,14,20.5,40),1.1),
         bevel(prism(arc(95,0,7,90,270,16)+[(212,-7),(212,7)],22,34),.7),add=True)
    mill(collar,bar([(214,12.03),(234,12.03)]),cyl(6,19,40,223),cyl(4,20,36,95))
    finish(524,collar,(160,0,39))
    o = turn([(22.5,3.65),(22.85,4),(34,4),(34,5),(49.6,5),(50,4.6)],32,(95,0))
    mill(o,cyl(5/sqrt(3),45,51,95,0,6))
    finish(525,o,(95,0,36.25))

def slot(k):
    # Offsets of the chordal centreline, including the change of slope at 12.5.
    pts = []
    for i in range(46):
        t = i*2.5
        a = radians(45+45*k-t)
        pts.append(Vector((cos(a),sin(a)))*(95-.5*max(0,t-12.5)))
    tangents = [(q-p).normalized() for p,q in zip(pts,pts[1:])]
    normals = [Vector((-v.y,v.x)) for v in tangents]
    r = 5.25
    def side(sign):
        out = []
        for j in range(1,len(pts)-1):
            a,b = normals[j-1:j+1]
            if sign==1 and j==5:
                start = atan2(a.y,a.x)
                delta = atan2(a.x*b.y-a.y*b.x,a.dot(b))
                out.extend(pts[j]+Vector((cos(start+delta*l/4),sin(start+delta*l/4)))*r
                           for l in range(5))
            else:
                out.append(pts[j]+(a+b)*(sign*r/(1+a.dot(b))))
        return out
    def cap(i,s):
        return [pts[i]+(normals[i]*cos(pi*j/16)+tangents[i]*sin(pi*j/16))*(s*r)
                for j in range(17)]
    return prism(side(1)+cap(-1,1)+side(-1)[::-1]+cap(0,-1),34,52)

def drive():
    finish(530,turn([(13.5,26.04),(13.5,30.4),(14.1,31),(32,31),(32,35.4),
                     (32.6,36),(34.9,36),(35.5,35.4),(35.5,26.04)],96,tube=True),(0,0,24.5))
    nose = cyl(18,8,14,n=64)
    for sign in (-1,1):
        tool = box(14,25,-22,22,6,16)
        tool.data.transform(basis(39+(180 if sign<0 else 0)))
        mill(nose,tool)
    shaft = turn([(13.5,26),(36,26),(36,35),(40,35),(40,30),(50.2,30),
                  (50.2,28.5),(53.2,28.5),(53.2,30),(58,30),(58,27),
                  (194,27),(194,25),(217.4,25),(218,24.4)],96)
    mill(shaft,nose,add=True)
    mill(shaft,box(-40,-22.5,-8,8,41,220),cyl(6,7,25))
    finish(531,shaft)
    finish(532,bevel(box(-34.7,-22.5,-8,8,41,191),.45))
    disc = turn([(36,35.03),(36,105.2),(36.8,106),(49.2,106),(50,105.2),
                 (50,30.03),(40,30.03),(40,35.03)],96,tube=True)
    mill(disc,box(-36,0,-8,8,35,52),*[slot(i) for i in range(8)])
    finish(533,disc)
    ring = turn([(50.2,28.53),(50.2,37),(53.2,37),(53.2,28.53)],96,tube=True)
    mill(ring,box(-40,0,-9,9,49,55),*[cyl(2,49,55,-30,y,24) for y in (-12.5,12.5)])
    finish(534,ring)

def girder():
    # The sides flare into the boss. Machine the circular seat after rounding the blank.
    def width(x): return 50-.064*x
    outline = [(50,-width(50)),(243,-width(243))]
    outline += arc(243,-27,7,-90,0,5)[1:]
    outline += arc(243,27,7,0,90,5)
    outline += [(50,width(50))]
    arm = bevel(prism(outline,130,190),6,4)
    # Tangent corners of the tapered pocket, with a rolled lip and filleted floor.
    def pocket(z,expand):
        pts = []
        for x,y,a,b in [(93,-27.08,180,266.34),(233,-18.12,266.34,360),
                         (233,18.12,0,93.66),(93,27.08,93.66,180)]:
            pts.extend((u,w,z) for u,w in arc(x,y,1+expand,a,b,6))
        return pts
    mill(arm,loft([pocket(z,e) for z,e in [(154,-.32),(154.1,-.09),(154.32,0),(187,0),(188.5,.402),(189.598,1.5),(190,3),(195,3)]]),
        turn([(120,81.04),(130,81.04),(130.46,78.744),(131.757,76.797),
              (133.704,75.50),(136,75.04),(184,75.04),(186.296,75.50),
              (188.243,76.797),(189.54,78.744),(190,81.04),(200,81.04)],96))
    tenon = bevel(box(38,78,-25,25,140,180),1.6,3)
    peg = bar([(246,17),(402,17),(402,15),(412.5,15),(413,14.5)],175)
    # Keep the top of the peg out of the hollow and within the arm envelope.
    mill(peg,box(240,250,-20,20,189.99,195))
    mill(arm,tenon,peg,add=True)
    mill(arm,*[cyl(6,136,178,57,y) for y in (-14,14)])
    return arm

def lever():
    boss = turn([(58,27.03),(58,71),(58.54,73),(60,74.46),(62,75),(197,75),
                 (199.68,74.47),(201.95,72.95),(203.47,70.68),(204,68),
                 (204,47.5),(202,45.5),(194,45.5),(194,27.03)],96,tube=True)
    mill(boss,box(-36,0,-8,8,57,195),box(38,80,-25,25,140,180),
         *[turn([(55,9.5),(128,9.5),(128,6),(145,6)],32,(57,y)) for y in (-14,14)])
    finish(550,boss)
    finish(551,girder())
    finish(552,bar([(250,17.2),(250,28.5),(250.73,30.27),(252.5,31),
            (255.5,31),(257.27,30.27),(258,28.5),(258,23),(401,23),
            (402,22),(402,17.2)],175,tube=True))
    finish(553,bar([(0,23.2),(0,27),(0.536,29),(2,30.464),(4,31),(16,31),
            (18,30.464),(19.464,29),(20,27.5),(27.3,27.5),(28.36,27.06),
            (28.8,26),(28.8,23.2)],175,tube=True))
    cap = bar([(402,32),
            (402.88,34.12),(405,35),(410,35),(412.5,34.33),(414.33,32.5),(415,30)],175)
    finish(554,mill(cap,bar([(400,15.02),(413,15.02)],175)))
    washer = turn([(194,25.2),(194,44),(197,44),(197,25.2)],96,tube=True)
    mill(washer,box(-28,-23,-7,7,194,197),box(38.2,41.2,-12,12,196,206),add=True)
    finish(555,washer)
    nut = turn([(197,76/sqrt(3)),(218,76/sqrt(3)),(220,72/sqrt(3))],6,phase=pi/6)
    mill(nut,turn([(195,25.03),(218.7,25.03),(220,26.33),(222,26.33)],96))
    finish(556,nut)

def build():
    init()
    latch()
    drive()
    lever()
    bpy.context.view_layer.update()
    total = sum(len(f) for v,f in geometry.values())
    print('Triangles',total,'spring',len(geometry[523][1]),'objects',len(objects),flush=True)
    assert len(objects)==64 and len(collection.objects)==64 and len(geometry)==18
    assert total<=35000 and len(geometry[523][1])<=1500
    assert len({o.data for (num,i),o in objects.items() if num<530})==6
    for (num,i),o in objects.items():
        assert o.data==objects[num,0].data


def tree(v,f):
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)

def dimensions():
    # Check actual faces from inside clear spaces, including blind depths and shoulders.
    bv = {n:tree(v,f) for n,(v,f) in geometry.items()}
    def hit(n,p,axis,where):
        direction = Vector((0,0,0))
        j = abs(axis)-1
        direction[j] = 1 if axis>0 else -1
        q = bv[n].ray_cast(p,direction)[0]
        assert q is not None and abs(q[j]-where)<=.5,(n,p,axis,where,q)
    for n,(v,f) in geometry.items():
        lo,hi = np.min(v,axis=0),np.max(v,axis=0)
        want = np.array(D.S[f'PC-{n}'][2],float).reshape(3,2)
        # Boxes in S include the round shoulders, flats and key gap before machining.
        if n==531: want[0,0]=-35
        if n==534: want[0,0]=-sqrt(37**2-9**2)
        if n==551: want[1]=(-46.2,46.2)
        if n==556:
            want[0]=(-38,38)
            want[1]=(-76/sqrt(3),76/sqrt(3))
        assert np.max(np.abs(want-np.stack((lo,hi),axis=1)))<=.5,(n,lo,hi,want)
    for n,x,r in [(520,310,15),(521,310,12),(524,228,12),(552,300,17.2),
                  (553,10,23.2),(554,405,15)]:
        hit(n,(x,0,40 if n<530 else 175),2,r)
    for s in (-1,1):
        hit(520,(310,25.3*s,23),1,314)
        hit(550,(57,14*s,100),1,66.5)
        hit(550,(57,14*s,133),1,63)
        hit(550,(64,14*s,100),3,128)
        hit(551,(57,14*s,130),3,178)
        hit(551,(57,14*s,150),1,63)
        hit(534,(-30,12.5*s,51),1,-28)
    for n,p,a,h in [
        (520,(300,40,45),-2,18.5),(520,(310,21,35),-3,28),
        (522,(223,0,20),3,46),(522,(223,0,34),1,229),
        (522,(301,30,40),-2,12),(522,(350,16,40),1,382.2),
        (522,(430,30,40),-2,14.5),(524,(223,0,24),1,229),
        (524,(223,0,40),-1,214),(524,(95,0,26),1,99),
        (524,(150,0,12),3,22),(524,(150,0,40),-3,34),
        (525,(95,0,52),-3,45),(525,(95,0,48),2,2.5),
        (525,(105,0,29),-1,99),(525,(100.5,0,40),-1,100),
        (530,(0,0,22),1,26),(530,(34,0,25),3,32),
        (531,(0,0,10),3,25),(531,(0,0,17),1,6),
        (531,(-40,0,105),1,-22.5),(531,(-24,0,80),2,8),
        (531,(-25,0,68),-3,41),(531,(35,0,51),-1,28.5),
        (533,(0,0,38),1,35),(533,(0,0,45),1,30),(533,(-32,0,42),-1,-36),
        (534,(0,0,51),1,28.5),(534,(-32,0,51),2,9),
        (550,(0,0,120),1,27),(550,(0,0,201),1,45.5),
        (550,(-30,0,80),-1,-36),(550,(70,0,155),-1,38),
        (550,(60,0,160),2,25),(550,(60,0,160),3,180),(550,(60,0,160),-3,140),
        (551,(165,0,200),-3,154),(551,(165,0,165),2,34-.064*165),
        (551,(165,0,165),1,234),(551,(165,0,165),-1,92),
        (551,(300,30,175),-2,17),(551,(407,30,175),-2,15),
        (552,(278,30,175),-2,23),(552,(300,26,175),-1,258),
        (553,(24,35,175),-2,27.5),(553,(27,28,175),-1,20),
        (554,(400,0,175),1,413),(555,(0,0,196),-1,-23),
        (555,(0,0,196),1,25.2),(555,(0,0,201),1,38.2),
        (556,(0,0,210),1,25),(556,(50,0,219),-1,37)]:
        hit(n,p,a,h)
    for z,r in [(20,26),(38,35),(45,30),(95,27),(206,25)]:
        hit(531,(50,0,z),-1,r)
    for a in (39,219):
        v = Vector((cos(radians(a)),sin(radians(a)),0))
        q = bv[531].ray_cast(v*24+Vector((0,0,10)),-v)[0]
        assert abs(q.dot(v)-14)<.5,('shaft flats',q)
    print('PASS dimensions',flush=True)
    return bv

def samples(bv):
    rng = np.random.default_rng(30523)
    for n,(v,f) in geometry.items():
        # Uniform rejection sampling with ray parity on the closed, oriented surface.
        good = []
        ray = Vector((.735,-.373,.566)).normalized()
        for batch in range(100):
            for p in rng.uniform(v.min(0),v.max(0),(2500,3)):
                pt,norm,index,dist = bv[n].ray_cast(p,ray)
                if pt is not None and norm.dot(ray)>0:
                    good.append(p)
                    if len(good)==1000: break
            if len(good)==1000: break
        assert len(good)==1000,n
        for x,y,d in good:
            a = radians(22.5 if n<530 else 0 if n==530 else -22.5)
            u = x+258 if n==553 else x
            assert D.holds(f'PC-{n}',(u*cos(a)-y*sin(a))/1000,-1.06-d/1000,
                           (u*sin(a)+y*cos(a))/1000),(n,x,y,d)
    print('PASS D.holds, 1000 random interior points per mesh',flush=True)


def transverse(a,b):
    # Clip each edge of a against b's plane, excluding coincident seats.
    v,w = b[:,1]-b[:,0], b[:,2]-b[:,0]
    normal = np.cross(v,w)
    def dot(x,y): return np.einsum('ij,ij->i',x,y)
    norm2 = dot(normal,normal)
    eps = .0005*np.sqrt(norm2)
    distances = np.einsum('ijk,ik->ij',a-b[:,:1],normal)
    reverse = np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    sep = np.einsum('ijk,ik->ij',b-a[:,:1],reverse)
    tol = .0005*np.linalg.norm(reverse,axis=1)
    two_sided = (sep.min(1)<-tol)&(sep.max(1)>tol)
    for j in range(3):
        k = (j+1)%3
        s,t = distances[:,j],distances[:,k]
        mask = two_sided & (((s>eps)&(t< -eps))|((s< -eps)&(t>eps)))
        if not mask.any(): continue
        x = a[mask,j]-b[mask,0]+(a[mask,k]-a[mask,j])*(s[mask]/(s[mask]-t[mask]))[:,None]
        u = dot(np.cross(x,w[mask]),normal[mask])/norm2[mask]
        z = dot(np.cross(v[mask],x),normal[mask])/norm2[mask]
        hits = (u>1e-6)&(z>1e-6)&(u+z<1-1e-6)
        if hits.any():
            h = np.where(mask)[0][np.argmax(hits)]
            print('intersection',a[h].round(5).tolist(),b[h].round(5).tolist(),distances[h],flush=True)
            return True
    return False

def motion():
    static = {}
    verified = set()
    min_gap = 100
    max_tip = max_depth = 0
    for step in range(46):
        t = step*2.5
        retreat = max(t-12.5,0)*.5
        pose = {}
        for key,o in objects.items():
            n,i = key
            g = o['motion_group']
            if key in static:
                pose[key] = static[key]
                continue
            v,f = geometry[n]
            v = v.copy()
            if n==523:
                v[:,0] = 288+(v[:,0]-288)*(56+retreat)/56
            elif g.startswith('latch_'):
                v[:,0] -= retreat
            if n==553: v[:,0] += 258+28.8*i
            if g=='lever':
                max_tip = max(max_tip,np.linalg.norm(v[:,:2],axis=1).max())
                max_depth = max(max_depth,v[:,2].max())
            angle = radians(22.5+i*45 if n<530 else 0 if n==530 else -22.5+t)
            c,s = cos(angle),sin(angle)
            v = v @ np.array([[c,s,0],[-s,c,0],[0,0,1]])
            pose[key] = [v,f,v.min(0),v.max(0),g,None]
            if g=='door': static[key] = pose[key]
        def bvh(key):
            item = pose[key]
            if item[5] is None: item[5] = tree(*item[:2])
            return item[5]
        for i in range(8):
            follower = pose[525,i][0]
            roller = follower[(follower[:,2]>=34)&(follower[:,2]<=49.7)]
            a = radians(22.5+i*45)
            center = Vector(((95-retreat)*cos(a),(95-retreat)*sin(a),43))
            radius = np.linalg.norm(roller[:,:2]-np.array(center[:2]),axis=1).max()
            assert abs(radius-5)<.01
            q,normal,_,distance = bvh((533,0)).find_nearest(center)
            gap = distance-radius
            assert (center-q).dot(normal)>0 and gap>=.2,('PC-525','PC-533',i,t,gap)
            min_gap = min(gap,min_gap)
        for ka,kb in itertools.combinations(pose,2):
            if (ka,kb) in verified: continue
            va,fa,la,ha,ga,_ = pose[ka]
            vb,fb,lb,hb,gb,_ = pose[kb]
            if ga==gb and 'spring' not in ga: verified.add((ka,kb))
            if np.any(np.minimum(ha,hb)-np.maximum(la,lb)<.0005): continue
            ta,tb = bvh(ka),bvh(kb)
            overlap = ta.overlap(tb)
            if overlap:
                ia,ib = np.array(overlap).T
                a,b = va[fa[ia]],vb[fb[ib]]
                assert not (transverse(a,b) or transverse(b,a)),('overlap',ka,kb,t)
            # Catch nesting even when the surfaces have no transverse intersection.
            for v,f,other,lo,hi in [(va,fa,tb,lb,hb),(vb,fb,ta,la,ha)]:
                if np.any(v.min(0)<lo-.001) or np.any(v.max(0)>hi+.001): continue
                a,b,c = v[f[0]]
                p = Vector((a+b+c)/3)-Vector(np.cross(b-a,c-a)).normalized()*.01
                ray = Vector((.315,.173,.892)).normalized()
                q,normal,_,dist = other.ray_cast(p,ray)
                assert q is None or normal.dot(ray)<0,('nested',ka,kb,t)
    bolt = geometry[522][0]
    shoulder = bolt[np.linalg.norm(bolt[:,1:]-[0,40],axis=1)>15,0].min()
    end_gap = shoulder-retreat-geometry[520][0][:,0].max()
    assert abs(end_gap-.2)<.001 and max_tip<=416.6 and abs(max_depth-220)<.001
    print(f'PASS 46 poses, 8 rollers: min gap {min_gap:.4f}, shoulder {end_gap:.4f}, '
          f'tip {max_tip:.4f}, depth {max_depth:.3f} mm',flush=True)


def main():
    build()
    samples(dimensions())
    motion()
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(NAME+'.blend')))

if __name__=='__main__' and 'render' not in sys.argv:
    main()

def render():
    """Evidence only. Transforms for open, close and parts views are never saved."""
    root = Vector((0,-1.06,0))
    items = {(n,i):bpy.data.objects[f'PC-{n}__{i+1:03d}']
             for n,count in counts.items() for i in range(count)}
    home = {k:o.matrix_world.copy() for k,o in items.items()}
    sys.path.insert(0,str(ROOT/'src'))
    from studio import Studio
    studio = Studio(scene,WORK)
    def shot(idx,target,eye,width,height,span):
        studio.view(str(idx),(width,height),eye,[],target=target,scale=span)
    shot(1,root+Vector((0,-.086,0)),(.88,-1,.42),534,534,.94)
    shot(2,root,(0,-1,0),533,534,.928)
    for (n,i),o in items.items():
        if o['motion_group']=='lever':
            o.matrix_world = (Matrix.Translation(root) @ Matrix.Rotation(radians(-112.5),4,'Y')
                              @ Matrix.Translation(-root) @ home[n,i])
        elif n==523: o.scale.x = 106/56
        elif n in (522,524,525): o.location -= o.matrix_world.to_3x3() @ Vector((.05,0,0))
    shot(3,root,(0,-1,0),533,534,.905)
    for (n,i),o in items.items():
        o.hide_render = n>=530 or i!=0
        o.matrix_world = Matrix.Translation(root) @ Matrix.Rotation(radians(22.5),4,'Y') @ Matrix.Translation(-root) @ home[n,i]
    shot(4,root+Vector((.2625,-.041,0)),(.22,-1,.55),1600,308,.384)
    # Lay out the six components in each of the eight radial sets and the two drive rows.
    def row(seq,cx,z,spacing):
        packed = []
        for key in seq:
            n,i = key
            o = items[key]
            o.hide_render = False
            turn_part = -69 if n in (530,531,532,534,550,555,556) else -18 if n!=533 else 0
            rot = Matrix.Rotation(radians(66),4,'X') @ Matrix.Rotation(radians(turn_part),4,'Y')
            pts = np.array([tuple(rot @ v.co) for v in o.data.vertices])
            size = np.ptp(pts,axis=0)
            center = Vector((pts.min(0)+pts.max(0))/2)
            packed.append((o,rot,center,size[0]))
        x = cx-(sum(p[-1] for p in packed)+(len(seq)-1)*spacing)*.5
        for o,rot,center,w in packed:
            o.matrix_world = Matrix.Translation(root+Vector((x+w/2,0,z))-center) @ rot
            x += w+spacing
    row([(n,0) for n in (530,531,532,533,534,550,555,556)],0,.219,.042)
    row([(551,0),(552,0)]+[(553,i) for i in range(5)]+[(554,0)],0,.055,.038)
    for i in range(8):
        row([(n,i) for n in (525,524,523,521,520,522)],(-.345,.345)[i//4],-.043-(i%4)*.081,.021)
    shot(5,root,(0,-1,0),1600,758,1.4)
    studio.board(ROOT/'output/03-latch.png',[('1',0,0),('2',534,0),('3',1067,0),('4',0,534),('5',0,842)],(1600,1600))

if __name__=='__main__' and 'render' in sys.argv:
    render()
