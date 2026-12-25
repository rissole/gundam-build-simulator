"""Rebuild the serviceable knee-cylinder internals. Run from the repository root."""
import csv
from collections import Counter
from math import asin, cos, hypot, pi, sin, sqrt, tau
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("models/kit/src").resolve()))
from finish import finish

root = Path(__file__).resolve().parents[1]
path = str(root / "knee-drive.blend")
bpy.ops.wm.open_mainfile(filepath=path)
b = bpy.data
c1, c2 = (b.collections["cylinder_" + i] for i in "12")
if "K.Bronze" not in b.materials:
    with b.libraries.load(str(root.parent / "kit/kit.blend")) as (_, dst):
        dst.materials = ["K.Bronze"]
for m in list(b.materials):
    base, _, num = m.name.rpartition(".")
    if base.startswith("K.") and num.isdigit() and base in b.materials:
        m.user_remap(b.materials[base])
        b.materials.remove(m)

bar, gland, rod, end, valve = ("LG-%d__001" % i for i in (341,342,343,344,349))
ref = b.objects[bar]
origin = ref.location.copy()
R = ref.rotation_euler.to_matrix()
X, Y, Z = (Vector(v) for v in Matrix.Identity(3))
down = R @ Z
pivot2 = Vector((.46,-.56,6.55))
spin = Matrix.Translation(pivot2) @ Matrix.Rotation(pi,4,down) @ Matrix.Translation(-origin)
added = {"LG-%d" % i for i in range(355,366)}
for col in (c1,c2):
    for obj in list(col.objects):
        if obj["part_id"] in added:
            mesh = obj.data
            b.objects.remove(obj, do_unlink=True)
            if not mesh.users:
                b.meshes.remove(mesh)

def raw(v,f,steel=0,bev=0):
 m=b.meshes.new('casting');m.from_pydata([Vector(p)*.001 for p in v],[],f)
 for mat in ['K.Frame','K.Steel','K.Chrome','K.Rubber','K.Gap','K.Bronze']:m.materials.append(b.materials[mat])
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bev:bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=bev*.001,segments=1,affect='EDGES',clamp_overlap=True)
 bm.to_mesh(m);bm.free()
 for p in m.polygons:p.material_index=steel
 o=b.objects.new('cast',m);c1.objects.link(o);return o
def loft(rows,a=2,**kw):
 v=[];f=[];n=len(rows[0][1])
 for t,ps in rows:
  for u,w in ps:v.append([(t,u,w),(w,t,u),(u,w,t)][a])
 for j in range(0,len(v)-n,n):
  for i in range(n):
   k=j+i;l=j+(i+1)%n;f.append((k,l,l+n,k+n))
 return raw(v,[list(range(n)),list(range(len(v)-n,len(v)))]+f,**kw)
def rect(x,X,y,Y,c=0):
 if not c:return [(x,y),(X,y),(X,Y),(x,Y)]
 return [(x+c,y),(X-c,y),(X,y+c),(X,Y-c),(X-c,Y),(x+c,Y),(x,Y-c),(x,y+c)]
def extr(p,z,Z,a=2,**kw):return loft([(z,p),(Z,p)],a,**kw)
def box(x,X,y,Y,z,Z,c=0,**kw):return extr(rect(x,X,y,Y,c),z,Z,**kw)
def ring(u,v,r,n=24):return [(u+r*cos(i*tau/n),v+r*sin(i*tau/n)) for i in range(n)]
def cyl(a,u,v,r,t,T,n=24,**kw):return extr(ring(u,v,r,n),t,T,a,**kw)
def op(o,q,cut=False):
 mod=o.modifiers.new('forge','BOOLEAN');mod.operation='DIFFERENCE' if cut else 'UNION';mod.object=q;mod.solver='MANIFOLD'
 bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
 mesh=q.data;b.objects.remove(q,do_unlink=True);b.meshes.remove(mesh);assert len(o.data.vertices)
def join(o,*qs):
 for q in qs:op(o,q)
 return o
def cut(o,*qs):
 for q in qs:op(o,q,True)
 return o
def turn(a,profile,n=64,mat=0,u=0,v=0):
 return loft([(t,ring(u,v,r,n)) for t,r in profile],a,steel=mat)
def skin(o):
 m=o.data
 for f in m.polygons:f.use_smooth=True
 bm=bmesh.new();bm.from_mesh(m);bm.normal_update()
 for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle()<.53
 bm.to_mesh(m);bm.free()
 mod=o.modifiers.new('Weighted','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=75;mod.mode='FACE_AREA_WITH_ANGLE'
 bpy.context.view_layer.objects.active=o
 bpy.ops.object.modifier_apply(modifier=mod.name)
 finish(m)
 # Long narrow facets of a round are not edges: no wear on them.
 bm=bmesh.new();bm.from_mesh(m);bm.normal_update();lay=bm.loops.layers.float_color['COLOR_0']
 for f in bm.faces:
  es=sorted(f.edges,key=lambda e:-e.calc_length())
  if len(es)==4 and es[0].calc_length()>.02 and all(e.is_manifold and abs(e.calc_face_angle_signed(0))<.12 for e in es[:2]):
   for l in f.loops:
    q=l[lay];l[lay]=(.08,q[1],q[2]-.21*(q[0]-.08),1)
 bm.to_mesh(m);bm.free()
 # Preserve planar shading across the triangulated webs of the forgings.
 if o.name.startswith(('LG-345','LG-346')):
  normals=[x.vector[:] for x in m.corner_normals]
  for f in m.polygons:
   if max(abs(v) for v in f.normal)>.999999:
    for l in f.loop_indices:normals[l]=f.normal[:]
  m.normals_split_custom_set(normals)
 print(o.name,len(m.loop_triangles))
def ident(p,i):return p+'__%03d'%i
rows=list(csv.DictReader(open('design/legs/leg-components-detailed.csv')))
def eye(o,a):
 join(o,turn(0,[(-50,97),(-42,105),(42,105),(50,97)],v=a))
 cut(o,cyl(0,0,a,75,-35.5,60,64),cyl(0,0,a,66,-60,-34,64))
def land(l,r,t,T,w,k):
 return extr([(t+k,l),(t,l+k),(t,r-k),(t+k,r),(T-k,r),(T,r-k),(T,l+k),(T-k,l)],-w,w,1,bev=3)

def replace(o, name):
    # Preserve both original instances, transforms and all their assembly metadata.
    old = b.objects[name].data
    assert old.users == 2
    skin(o)
    data = o.data
    for j in (1,2):
        b.objects[ident(name[:-5],j)].data = data
    b.meshes.remove(old)
    b.objects.remove(o,do_unlink=True)
    data.name = name[:-5]

def put(o,n,d,owner,i=1):
    p = 'LG-%d' % n
    row = next(r for r in rows if r['part_id']==p and r['subassembly']=='knee-cylinder')
    side = 'rod' if n in (355,356,357) or (n==365 and i==2) else 'barrel'
    name = ident(p,i)
    o.name = name
    assert o.name == name
    o.rotation_euler = ref.rotation_euler
    o.location = origin + R @ o.location
    for k,v in dict(instance_id=name,part_id=p,part_name=row['name'],finish=row['finish'],
                    category=row['category'],subassembly='knee-cylinder',armor=False,
                    provisional=True,motion_group='knee_'+side+'_1',merge_group='knee_cylinder_'+side,
                    withdrawal=list(R @ d),owner=owner).items():
        o[k] = v
    if i==1:
        o.data.name = p
        skin(o)
    return name

def twin(n,offset,d,owner):
    o = b.objects.new('copy',b.objects[ident('LG-%d'%n,1)].data)
    c1.objects.link(o)
    # The same upper-eye base transform, with the repeat expressed as a delta.
    o.delta_location = R @ (.001*offset)
    if n==365:
        o.delta_rotation_euler=(R @ Matrix.Rotation(pi/2,3,'X') @ R.transposed()).to_euler()
    return put(o,n,d,owner,2)

def radial(o,a):
    o.data.transform(Matrix.Translation(.001*a*Z) @ Matrix.Rotation(-pi/4 if a else -3*pi/4,4,'X'))
    return o

def drill_eye(o,a):
    bit = turn(2,[(72,2),(82,2),(82,4.2),(90,4.2),(90,13),(110,13)],24)
    cut(o,radial(bit,a))

ports = (265,315)
o=turn(2,[(170,73),(177,80),(392,80),(396,84),(418,84),(422,80),(887,80),(891,84),(913,84),(917,80),(921,80),(925,76)])
join(o,turn(2,[(50,44),(56,50),(122,50),(128,44),(145,44),(170,50),(180,50)]))
eye(o,0)
join(o,land(-100,-36,190,390,60,10),land(60,115,800,880,23,12))
for a in (455,855):join(o,land(-84,-56,a-23,a+23,20,7))
cut(o,cyl(2,0,0,62,190,940,64),cyl(0,0,840,10.5,84,125,32))
for a in (215,365):
 for y in (-45,45):cut(o,cyl(0,y,a,6.25,-110,-79,32))
for a in (455,855):cut(o,cyl(0,0,a,6.25,-90,-68,32))
for a in ports:
    cut(o,turn(0,[(-102,13.2),(-96.5,13.2),(-96.5,6),(-59,6)],24,v=a))
drill_eye(o,0)
replace(o,bar)
ref['withdrawal'] = list(R @ -Z)
ref['owner'] = rod

o=turn(2,[(875.5,59),(878,61.5),(936,61.5)])
join(o,turn(2,[(935,82),(941,88),(979,88),(985,82)],8,1))
cut(o,cyl(2,0,0,45.5,870,990,64),cyl(2,0,0,55,970,990,64))
cut(o,cyl(2,0,0,54,874,890,64))
replace(o,gland)

grooves = [(801,812.5,57.8),(816,826.5,53.8),(830,844,52.8),(847.5,859,57.8)]
profile = [(795,58),(798.5,61.5)]
for lo,hi,r in grooves:
    profile.extend([(lo-.5,61.5),(lo,61),(lo,r),(hi,r),(hi,61),(hi+.5,61.5)])
profile.extend([(861.5,61.5),(865,58),(865,45),(1629,45),(1629,35),(1677,35),(1680,32)])
def lathe(profile,mat,closed=True,low=None,axis=2,center=(0,0)):
    # Zip adjacent loops of different densities, retaining full resolution
    # on bearing surfaces. Low-density loops are indexed in profile order.
    verts,faces,loops = [],[],[]
    for j,(t,r) in enumerate(profile):
        n = (low or {}).get(j,64)
        loops.append(list(range(len(verts),len(verts)+n)))
        for u,v in ring(*center,r,n):
            verts.append((u,v,t) if axis==2 else (t,u,v))
    if not closed:
        faces.extend([loops[0],loops[-1]])
    for a,b_ in zip(loops,loops[1:]+loops[:int(closed)]):
        i=j=0
        m,n=len(a),len(b_)
        while i<m or j<n:
            f=[a[i%m]]
            da,db=(i+1)*n,(j+1)*m
            if da<=db:
                i+=1
                f.append(a[i%m])
            if db<=da:
                f.append(b_[(j+1)%n])
            f.append(b_[j%n])
            if db<=da:
                j+=1
            faces.append(f)
    return raw(verts,faces,mat)

# Keep the groove floors and shaft at 64. Narrow edge breaks share a
# 48-sided land and a 32-sided inner edge under the seal lips.
density = {2+6*i+j:n for i in range(4) for j,n in [(0,48),(1,32),(4,32),(5,48)]}
o=lathe(profile,2,False,density)
for f in o.data.polygons:
 if f.center.z<.865 or f.center.z>1.629:f.material_index=1
replace(o,rod)
o=turn(2,[(1629.5,81),(1633.5,85),(1645,85),(1650,80),(1668,50),(1730,50)])
eye(o,1779)
cut(o,cyl(2,0,0,35.5,1625,1683,64))
for y in (-66,66):cut(o,cyl(2,0,y,6.25,1620,1647,32))
drill_eye(o,1779)
replace(o,end)

o=extr(rect(-60,60,200,380,10),-119.5,-100.5,0,bev=3)
join(o,extr(rect(-52,52,234,346,12),-165,-114,0,bev=5))
for a in (215,365):
    for y in (-45,45):
        cut(o,cyl(0,y,a,7,-124,-97,32))
for a in ports:
    cut(o,turn(0,[(-168,16),(-160,16),(-160,10.2),(-151.5,10.2),
                  (-151.5,6),(-98,6)],24,v=a))
cut(o,turn(1,[(-26,12),(51,12),(52,13),(55,13)],24,u=290,v=-139))
replace(o,valve)

def split_band(lo,hi,ri,ro,wear):
    # The gap lies between two parallel planes, including on the slanted cut.
    c = 1 if wear else .6
    profile = [(ro,lo+c),(ro,hi-c),(ro-c,hi),(ri,hi),(ri,lo),(ro-c,lo)]
    if wear:
        profile[3:5]=[(ri+c,hi),(ri,hi-c),(ri,lo+c),(ri+c,lo)]
    mid=(lo+hi)/2
    slope=.55 if wear else 0
    phi=2.58
    w=1.5*sqrt(1+slope*slope)
    v,f,discs=[],[],[]
    # Give each flush magnet its own circular border within one surface patch.
    # A single solid with inlaid faces avoids coincident caps or buried shells.
    slots = {round((i+.5)*64/12-.5):phi+(i+.5)*tau/12 for i in range(12)} if not wear else {}
    m=len(profile)
    for i in range(65):
        for r,z in profile:
            left=asin(((z-mid)*slope+w)/r)
            right=tau+asin(((z-mid)*slope-w)/r)
            ang=phi+left+(right-left)*i/64
            v.append((r*cos(ang),r*sin(ang),z))
    f.extend([list(range(m)),list(range(64*m,65*m))])
    for i in range(64):
        for j in range(m):
            a,b_=i*m+j,i*m+(j+1)%m
            if j or i not in slots:
                f.append((a,a+m,b_+m,b_))
                continue
            # 6 mm is just wider than a regular facet. Widen this patch by
            # moving its boundary meridians a fraction of a degree.
            for k,sgn in [(i,-1),(i+1,1)]:
                for h in range(m):
                    r,z=profile[h]
                    theta=slots[i]+.059*sgn
                    v[k*m+h]=(r*cos(theta),r*sin(theta),z)
            angle=slots[i]
            start=len(v)
            for k in range(24):
                t=k*tau/24
                u=angle+asin(3*cos(t)/ro)
                v.append((ro*cos(u),ro*sin(u),mid+3*sin(t)))
            rim=[start+k for k in range(24)]
            # Four fans meet at the diagonals of the patch.
            corners=[b_+m,b_,a,a+m]
            for k in range(24):
                h=((k+3)//6)%4
                f.append((corners[h],rim[k],rim[(k+1)%24]))
                if k%6==3:
                    f.append((corners[h-1],corners[h],rim[k]))
            discs.append(len(f))
            f.append(rim)
    o=raw(v,f,5 if wear else 0)
    for j in discs:
        o.data.polygons[j].material_index=1
    return o

put(split_band(801.25,812.25,58,61.8,True),355,-Z,rod)
twin(355,46.5*Z,-Z,rod)
put(split_band(816.25,826.25,54,61.3,False),356,-Z,rod)

def lip_seal(z,h,ri,ro,depth,double):
    # Each lip ends in a quarter circle. The V runs between its two tangents.
    c=1.5
    d=c*(1-1/sqrt(2))
    mid=(ro+ri)/2
    p=[(z+c,ro),(z+d,ro-d),(z,ro-c),(z+depth,mid),(z,ri+c),(z+d,ri+d),(z+c,ri)]
    p+=[(2*z+h-t,r) for t,r in reversed(p) if double or r!=mid]
    low={i:32 for i,(_,r) in enumerate(p) if r in (ro-d,ri+d,mid)}
    return lathe(p,3,low=low)

put(lip_seal(830.5,13,53,61.9,4,True),357,-Z,rod)
put(lip_seal(876.5,13,45.5,53.7,5,False),358,Z,rod)

def oring(t,r,s,axis=2,center=(0,0)):
    p=[(t+s*sin(i*tau/12),r+s*cos(i*tau/12)) for i in range(12)]
    return lathe(p,3,low={2:48,10:48},axis=axis,center=center)

put(oring(930,66.3,4.5),359,-Z,gland)
o=turn(1,[(-26,4),(-19,11),(-.6,11),(0,10.4),(0,6),(5.5,6),(6,5.5)],24,2,290,-139)
cut(o,cyl(0,-14.5,290,3,-154,-124),cyl(2,-139,-5.5,3,275,305))
poppet=put(o,360,Y,valve)

def coil():
    v,f=[],[]
    # Closed end turns with a level bearing arc at either end.
    for i in range(121):
        t=i*tau/20
        y=1.6+34.8*min(1,max(0,(i-7)/106))
        for j in range(8):
            u=j*tau/8
            r=8.4+1.6*cos(u)
            v.append((-139+r*cos(t),y+1.6*sin(u),290+r*sin(t)))
            if i:
                a=8*i+j
                b_=8*i+(j+1)%8
                f.append((a,b_,b_-8,a-8))
    return raw(v,[list(range(8)),list(range(960,968))]+f,1)

put(coil(),361,Y,poppet)

def hex_head(axis,t,T,af,u=0,v=0):
    # Hexagon flats perpendicular to a for the check-valve plug.
    def hexagon(flat):
        a=flat/2
        h=a/sqrt(3)
        return [(u+x,v+y) for x,y in [(a,h),(0,2*h),(-a,h),(-a,-h),(0,-2*h),(a,-h)]]
    return loft([(t,hexagon(af-1)),(t+.5,hexagon(af)),
                 (T-.5,hexagon(af)),(T,hexagon(af-1))],axis,steel=1)

o=hex_head(1,52,60,27,290,-139)
join(o,turn(1,[(38,11.1),(38.7,11.8),(52.2,11.8)],24,1,290,-139))
put(o,362,Y,valve)

o=turn(0,[(-165,14.4),(-164.4,15),(-160.5,15),(-160,14.5),
          (-160,10),(-152.6,10),(-152,9.4)],24,1,v=265)
cut(o,turn(0,[(-166,13/sqrt(3)),(-165,13/sqrt(3)),(-164.5,12/sqrt(3)),
              (-161,12/sqrt(3))],6,1,v=265))
put(o,363,-X,valve)
twin(363,50*Z,-X,valve)
put(oring(-98.5,11,2,0,(0,265)),364,-X,bar)
twin(364,50*Z,-X,bar)

o=hex_head(2,90,95,14)
for f in o.data.polygons:
    f.material_index=5
join(o,turn(2,[(83,3.5),(83.5,4),(90.2,4)],24,5),
     turn(2,[(94.8,3),(95.35,3),(96,3.464),(97,3.873),(98,4),
             (99,3.873),(100,3.464),(101,2.646),(101.7,1.52),(102,.4)],24,5))
put(radial(o,0),365,(Y-Z).normalized(),bar)
twin(365,1779*Z,(Y+Z).normalized(),end)
bpy.context.view_layer.update()
counts=Counter(o['part_id'] for o in c1.objects)
names={'LG-345-A__001':'LG-345-B__001'}
for o in c1.objects:
    p=o['part_id']
    names[o.name]=ident(p,int(o.name[-3:])+counts[p])
for o in list(c1.objects):
    if o['part_id'] not in added:
        continue
    q=o.copy()
    c2.objects.link(q)
    q.name=names[o.name]
    q['instance_id']=q.name
    q.delta_location=spin.to_3x3() @ o.delta_location
    q.delta_rotation_euler=(spin.to_3x3() @ o.delta_rotation_euler.to_matrix() @ spin.to_3x3().transposed()).to_euler()
    q.matrix_world=spin @ o.matrix_world
    q['owner']=names[o['owner']]
    q['motion_group']=o['motion_group'][:-1]+'2'
    q['withdrawal']=list(spin.to_3x3() @ Vector(o['withdrawal']))
bpy.context.view_layer.update()

# Verification runs on the assembled objects, including all instance offsets.
def check(condition,*detail):
    if not condition:
        print("FAIL",*detail,flush=True)
        raise AssertionError(detail)

def near(label,value,target,tol=.3):
    check(abs(value-target)<=tol,label,value,target)

def span(label,values,lo,hi):
    vs=list(values)
    near(label,min(vs),lo)
    near(label,max(vs),hi)

def local(o):
    m=ref.matrix_world.inverted() @ o.matrix_world
    return [1000*(m @ v.co) for v in o.data.vertices]

def inspect_meshes():
    check([len(c.objects) for c in (c1,c2,b.collections['drive'])]==[49,49,52],"counts")
    worst=0
    sizes={}
    meshes={}
    for o in c1.objects:
        q=b.objects[names[o.name]]
        p=o['part_id']
        check(q.name in c2.objects and q.data==o.data==meshes.setdefault(p,o.data),o.name,q.name)
        a=spin @ o.matrix_world
        err=max((a @ v.co-q.matrix_world @ v.co).length for v in o.data.vertices)*1000
        worst=max(err,worst)
        near((o.name,q.name),err,0,.05)
        bm=bmesh.new()
        bm.from_mesh(o.data)
        check(all(e.is_manifold and e.is_contiguous for e in bm.edges)
              and all(v.is_manifold for v in bm.verts) and bm.calc_volume(signed=True)>0,o.name,"closed")
        bm.free()
        if p in added or o.name in (bar,gland,rod,end,valve):
            cap={'LG-341':7500,'LG-361':2500}.get(p,1500 if p in added else 3500)
            sizes[p]=len(o.data.loop_triangles)
            check(sizes[p]<=cap,p,sizes[p],cap)
    print("PASS 49+49 closed, drive 52, shared meshes, max spin error %.5f mm"%worst)
    print("PASS triangles",sizes)

def seating():
    # Test solid intersections, including containment. Coincident faces can
    # produce numerical slivers. Bound the mean penetration on each overlap
    # by the tolerance for float transforms back from world metres to mm.
    objects=list(c1.objects)
    boxes={}
    for o in objects:
        points=local(o)
        boxes[o]=[(min(s),max(s)) for s in zip(*points)]
    dg=bpy.context.evaluated_depsgraph_get()
    pairs=0
    for i,o in enumerate(objects):
        for q in objects[:i]:
            if any(min(a1,b1)-max(a0,b0)<.002 for (a0,a1),(b0,b1) in zip(boxes[o],boxes[q])):
                continue
            pairs+=1
            test=o.copy()
            c1.objects.link(test)
            mod=test.modifiers.new('contact','BOOLEAN')
            mod.operation='INTERSECT'
            mod.solver='MANIFOLD'
            mod.object=q
            bpy.context.view_layer.update()
            bm=bmesh.new()
            bm.from_mesh(test.evaluated_get(dg).data)
            bm.transform(Matrix.Scale(1000,4))
            vol=abs(bm.calc_volume(signed=True))
            area=sum(f.calc_area() for f in bm.faces)
            check(vol<=.001*area+.00001,o.name,q.name,vol,area)
            bm.free()
            b.objects.remove(test,do_unlink=True)
    print("PASS seated, 1176 pairs, %d solid intersection tests"%pairs)

def points(n,i=1):
    return local(b.objects[ident('LG-%d'%n,i)])

def axial(vs,axis,center=(0,0)):
    u,v=center
    return [(p[axis],hypot(p[(axis+1)%3]-u,p[(axis+2)%3]-v)) for p in vs]

def section(label,vs,profile):
    # Check requested cylindrical boundaries directly in axial section.
    for t,r in profile:
        near((label,t,r),min(hypot(t-a,r-b_) for a,b_ in vs),0)

def check_sizes():
    for n,i,lo,hi,bore,od in [(355,1,801.25,812.25,116,123.6),(355,2,847.75,858.75,116,123.6),
                              (356,1,816.25,826.25,108,122.6),(357,1,830.5,843.5,106,123.8),
                              (358,1,876.5,889.5,91,107.4),(359,1,925.5,934.5,123.6,141.6)]:
        vs=points(n,i)
        tr=axial(vs,2)
        span(n,(t for t,r in tr),lo,hi)
        span(n,(2*r for t,r in tr),bore,od)
        if n in (355,356):
            normal=Vector((-sin(2.58),cos(2.58),-.55 if n==355 else 0)).normalized()
            width=8 if n==355 else 6
            for a,b_ in zip(vs[:width],vs[64*width:65*width]):
                near((n,"split"),(a-b_).dot(normal),3)
            faces=b.objects[ident("LG-%d"%n,i)].data.polygons
            check(not any(min(f.vertices)<width and max(f.vertices)>=64*width
                          for f in faces),n,"gap")
        if n in (357,358):
            c=(bore+od)/4
            section(n,tr,[(lo+4,c),(hi-4,c)] if n==357 else [(lo+5,c)])
            for t in (lo,hi):
                for r,s in ((bore/2,1),(od/2,-1)):
                    section(n,tr,[(t,r+1.5*s),(t+(1.5 if t==lo else -1.5),r)])
        if n==359:
            for t,r in tr:
                near(n,2*hypot(t-930,r-66.3),9)
    magnets=[f for f in b.objects['LG-356__001'].data.polygons if f.material_index==1]
    check(len(magnets)==12,"magnets",len(magnets))
    vs=points(356)
    for f in magnets:
        disk=[vs[j] for j in f.vertices]
        center=sum(disk,Vector())/len(disk)
        for p in disk:
            near("magnet dia",2*(p-center).length,6)
            near("flush",hypot(p.x,p.y),61.3)

    for a,h,r in grooves:
        section(343,axial(points(343),2),[(a-.5,61.5),(a,61),(a,r),(h,r),(h,61),(h+.5,61.5)])
    section(342,axial(points(342),2),[(875.5,54),(878,61.5),(890,54),(890,45.5)])
    for n in (349,362):
        vs=points(n)
        check(min(p.x for p in vs)>=-165.003 and max(abs(p.y) for p in vs)<=60.003,n,"outline")
    for i,a in enumerate(ports,1):
        def port(n,j=1):
            return axial(points(n,j),0,(0,a))
        section(341,port(341),[(-100,13.2),(-96.5,13.2),(-96.5,6),(-62,6)])
        section(349,port(349),[(-165,16),(-160,16),(-160,10.2),(-151.5,10.2),(-151.5,6),(-100.5,6)])
        section(363,port(363,i),[(-165,14.4),(-164.4,15),(-160,10),(-152,9.4),(-161,12/sqrt(3))])
        span(364,(t for t,r in port(364,i)),-100.5,-96.5)
        span(364,(r for t,r in port(364,i)),9,13)
        for t,r in port(364,i):
            near(364,2*hypot(t+98.5,r-11),4)
    for n,expected in [(349,[(-26,12),(51,12),(52,13)]),
                       (360,[(-26,4),(-19,11),(-.6,11),(0,6),(6,5.5)]),
                       (362,[(38,11.1),(38.7,11.8),(52,26/sqrt(3)),(60,26/sqrt(3))])]:
        section(n,axial(points(n),1,(290,-139)),expected)
    span(362,(p.z for p in points(362) if p.y>52.4),276.5,303.5)
    for axis,center in [(0,(-14.5,290)),(2,(-139,-5.5))]:
        tr=axial(points(360),axis,center)
        near(360,2*min(r for t,r in tr),6)
        check(sum(abs(r-3)<.01 for t,r in tr)>=48,360,"cross hole",axis)
    wire=axial(points(361),1,(290,-139))
    span(361,(t for t,r in wire),0,38)
    span(361,(r for t,r in wire),6.8,10)
    check(len(wire)==8*(6*20+1),361,"turns")
    for i in range(0,len(wire),8):
        section8=wire[i:i+8]
        mid=sum(t for t,r in section8)/8
        for t,r in section8:
            near(361,2*hypot(t-mid,r-8.4),3.2)
    for i,(a,host) in enumerate([(0,341),(1779,344)],1):
        rot=Matrix.Rotation(pi/4 if a else 3*pi/4,3,'X')
        def rim(n,j=1):
            return [rot @ (p-a*Z) for p in points(n,j)]
        section(host,axial(rim(host),2),[(90,13),(90,4.2),(82,4.2),(82,2),(75,2)])
        vs=rim(365,i)
        span(365,(v.z for v in vs),83,102)
        span(365,(v.x for v in vs if 90.3<v.z<94.7),-7,7)
        section(365,axial(vs,2),[(83,3.5),(83.5,4),(90,4),(90,13/sqrt(3)),
                                 (95,13/sqrt(3)),(95,3),(98,4),(102,.4)])
        check(max(v.length for v in vs)<105,365,"rim")
    print("PASS mesh dimensions within 0.3 mm, open splits, 12 flush magnets, outline")

inspect_meshes()
check_sizes()
seating()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=path)
