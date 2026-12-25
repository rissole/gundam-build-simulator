"""PC-140 exterior. From repo root run blender -b -P models/power-core/src/heart.py.
Use heart.blend with -- check or -- evidence to check or render the saved meshes.
Construction and gauges use mm. Only the authored scene uses metres.
"""
import bpy, bmesh, csv, sys
from pathlib import Path
from math import cos, sin, pi, radians, degrees, sqrt, hypot, asin, atan2, ceil
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path('models/kit/src').resolve()))
from skin import skin, material
root=Path('models/power-core').resolve()
work=root/'work/heart'
rows={r['part_id']:r for r in csv.DictReader(open('design/torso/core/core-components.csv'))}
D=bpy.data
S=bpy.context.scene
bars=range(30,360,60)
lugs=(90,210,330)
posts=(30,150,270)
bands=(-220,-380,-540)
N=64
def cs(a):return cos(radians(a)),sin(radians(a))
def point(r,y,a=0,z=0):
    c,s=cs(a)
    return (r*c-z*s,y,r*s+z*c)
def reset():
    global col,S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene
    S.unit_settings.system='METRIC'
    col=D.collections.new('heart')
    S.collection.children.link(col)
    names=['Frame','Chrome','Rubber','Ivory','Ochre']
    with D.libraries.load(str(Path('models/kit/kit.blend').resolve())) as (src,dst):
        dst.materials=['K.'+k for k in names]
    material('K.Copper')
    material('K.CoreGlass')
    bpy.context.preferences.filepaths.save_version=0

def update(m,bm):
    bm.normal_update()
    bm.to_mesh(m)
    bm.free()
    m.update()

def solid(v,f):
    m=D.meshes.new('turn')
    m.from_pydata(v,[],f)
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if e.is_wire],context='EDGES')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    update(m,bm)
    o=D.objects.new('blank',m)
    col.objects.link(o)
    return o

def turn(profile,n=N,a=0,span=360,width=None,origin=(0,0,0),cross=False):
    # Width makes parallel-sided radial key seats instead of wedge-shaped slots.
    closed=span==360 and width is None
    v,f=[],[]
    steps=n if closed else n+1
    for r,y in profile:
        for i in range(steps):
            if width is not None:
                z=width*(i/n-.5)
                x,h,z=point(sqrt(r*r-z*z),y,a,z)
            else:
                x,h,z=point(r,y,a+span*i/n)
            v.append(Vector((h,x,z) if cross else (x,h,z))+Vector(origin))
    for j in range(len(profile)):
        k=(j+1)%len(profile)
        for i in range(n):
            t=(i+1)%steps
            f.append((j*steps+i,k*steps+i,k*steps+t,j*steps+t))
    if not closed:
        for i in [0,n]: f.append([j*steps+i for j in range(len(profile))])
    return solid(v,f)

def band(lo,hi,y0,y1,*args,**kw):
    return turn([(lo,y0),(hi,y0),(hi,y1),(lo,y1)],*args,**kw)

def op(o,c,kind='DIFFERENCE'):
    bpy.context.view_layer.objects.active=o
    mod=o.modifiers.new('machine','BOOLEAN')
    mod.operation=kind
    mod.solver='MANIFOLD'
    mod.object=c
    bpy.ops.object.modifier_apply(modifier=mod.name)
    m=c.data
    D.objects.remove(c,do_unlink=True)
    D.meshes.remove(m)
    assert len(o.data.vertices),'empty boolean'
    return o

def add(o,c):return op(o,c,'UNION')
def drill(o,a,r,d,y0,y1):
    op(o,band(0,d/2,y0,y1,24,origin=point(r,0,a)))
def side(o,y,z,d,x0,x1):
    op(o,band(0,d/2,x0,x1,24,origin=(0,y,z),cross=True))
def bevel(o,w,steps,test):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    edges=[e for e in bm.edges if e.calc_face_angle(0)>.53 and test(*(v.co for v in e.verts))]
    bmesh.ops.bevel(bm,geom=edges,offset=w,segments=steps,affect='EDGES',clamp_overlap=False)
    update(o.data,bm)

def put(o,num,material,ys=None,angles=(0,),flip=(),offset=0):
    pid=f'PC-{num}'
    row=rows[pid]
    m=o.data
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.001)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.0001)
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if e.is_wire],context='EDGES')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    update(m,bm)
    yy=[v.co.y for v in m.vertices]
    cy=(min(yy)+max(yy))/2
    if ys is None:ys=[cy]*len(angles)
    m.transform(Matrix.Scale(.001,4)@Matrix.Translation((-offset,-cy,0)))
    m.name=pid
    m.materials.clear()
    m.materials.append(D.materials['K.'+material])
    if num==435:
        m.materials.append(D.materials['K.Copper'])
        for p in m.polygons:p.material_index=int(p.center.y*1000+cy>233)
    assert len(ys)==len(angles)==int(row['qty'])
    for i,(y,a) in enumerate(zip(ys,angles),1):
        if i==1:
            o.name=pid+'__001'
            skin(o, fine=True)
        else:
            o=D.objects.new(f'{pid}__{i:03}',m)
            col.objects.link(o)
        o.location=Vector(point(offset,y,a))*.001
        o.rotation_euler=(pi if i in flip else 0,-radians(a),0)
        for k,v in dict(instance_id=o.name,part_id=pid,part_name=row['name'],finish=row['finish'],
                         merge_group=row['merge_group'],motion_group='heart',armor=False,provisional=False).items():
            o[k]=v

def rear():
    drum=turn([(150,-1055),(178.5,-1055),(180,-1053.5),(180,-776.5),(178.5,-775),
        (151,-775),(151,-795),(137,-795),(137,-775),(125,-775),(125,-835),
        (155,-835),(155,-935),(132,-935),(132,-950),(137,-950),(137,-944),(140,-944),
        (140,-950),(150,-950)])
    for a in lugs:
        add(drum,band(103,127,-800,-775,4,a-8,16))
        drill(drum,a,118,12,-792,-774)
    for a in bars:
        op(drum,band(159.5,185,-815.5,-792,4,a,width=46))
        op(drum,band(163.5,185,-793,-774,4,a,width=24))
    for z in (-22,22):
        side(drum,-1035,z,13,-181,181)
        for sign in (-1,1):
            side(drum,-1035,z,26,sign*162,sign*181)
    put(drum,401,'Frame')
    put(band(140,150,-790,20),416,'CoreGlass')
    seal=turn([(137,0),(149,0),(149,5),(140,5),(140,11),(137,11)])
    put(seal,415,'Rubber',[-789.5,19.5,-949.5],(0,0,0),(2,))
    put(band(0,149.5,-973,-955,64),427,'CoreGlass')
    ring=band(138,150,-985,-973)
    for a in range(45,360,90):
        op(ring,band(135,151,-986,-979,2,a,width=15))
    put(ring,428,'Chrome')
    # Offset contours around a 10 mm root fillet and the cylindrical feet.
    def outline(d):
        q=[]
        def arc(x,z,r,start,end,n):
            for i in range(n+1):
                c,s=cs(start+(end-start)*i/n)
                q.append((x+r*c,z+r*s))
        theta=degrees(asin(31/145))
        arc(122,23,10+d,-90,0,4)
        arc(136,31,4-d,180,90,3)
        arc(sqrt(145**2-31**2),31,4-d,90,theta,3)
        arc(0,0,149-d,theta,0,3)
        half=q+[(x,-z) for x,z in reversed(q[:-1])]
        return half+[(-x,z) for x,z in reversed(half)]
    v,f=[],[]
    for layer,a in enumerate((-90,-60,-30,0,0,30,60,90)):
        c,s=cs(a)
        y=-1035+(-9 if layer<4 else 9)+4*s
        points=outline(4*(1-c))
        count=len(points)
        v.extend((x,y,z) for x,z in points)
    for i in range(7):
        for j in range(count):
            a=i*count+j
            b=i*count+(j+1)%count
            f.append((a,b,b+count,a+count))
    f.extend([list(range(count)),list(range(7*count,8*count))])
    grab=solid(v,f)
    for z in (-22,22):
        for s in (-1,1):
            side(grab,-1035,z,12,s*(sqrt(149**2-22**2)-15),s*151)
    put(grab,429,'Ochre')

def head():
    h=turn([(151,5),(178.5,5),(180,6.5),(180,76.5),(178.5,78),(146,78),(146,55),
            (52,55),(52,30),(131,30),(131,15),(137,15),(137,25),(151,25)])
    for a in posts:
        add(h,band(0,18,3,31,32,origin=point(80,0,a)))
        drill(h,a,80,26,2,45)
    for a in bars:
        op(h,band(154.5,185,4,42,4,a,width=46))
        op(h,turn([(0,41),(6.5,41),(6.5,60),(13,60),(13,79),(0,79)],24,origin=point(164,0,a)))
    for a in lugs:
        drill(h,a,75,12,41,56)
        drill(h,a,110,16,39,56)
    drill(h,30,118,28,35,56)
    drill(h,30,118,6,24,36)
    put(h,419,'Frame')


def cage():
    # Leave stock behind each 9.6-deep tap. A nominal 8 mm web would break through.
    profile=[(164,-775),(180,-775)]
    for y in reversed(bands):
        profile.extend([(180,y-13.6),(178.5,y-12.1),(171.75,y-12.1),
                        (171.75,y+12.1),(178.5,y+12.1),(180,y+13.6)])
    profile.extend([(180,5),(164,5)])
    for y in bands:
        profile.extend([(164,y+12),(161.4,y+8),(161.4,y-8),(164,y-12)])
    bar=turn(profile,4,-7,14)
    bevel(bar,1.5,1,lambda u,v: min(hypot(t.x,t.z) for t in (u,v))>179.99 and abs(u.y-v.y)>50)
    add(bar,band(164,180,-792,-775,4,width=23))
    add(bar,turn([(160,-815),(178.5,-815),(180,-813.5),(180,-792),(160,-792)],4,width=44))
    add(bar,turn([(155,5),(180,5),(180,40.5),(178.5,42),(155,42)],4,width=44))
    drill(bar,0,164,12,12,43)
    for y in bands:
        for z in (-11,11):
            side(bar,y,z,8,sqrt(171.75**2-z*z)-9.6,174)
    put(bar,420,'Frame',angles=bars,offset=167.5)
    hoop=turn([(172,-12),(178.5,-12),(180,-10.5),(180,10.5),(178.5,12),(172,12)])
    op(hoop,band(169,182,-14,14,2,width=2))
    for z in (-11,11):
        seat=sqrt(180**2-z*z)-.5
        op(hoop,turn([(0,169),(4.5,169),(4.5,seat-3.5),(8,seat),(8,182),(0,182)],
                     24,origin=(0,0,z),cross=True))
    put(hoop,421,'Frame',bands,posts)

def centre():
    # Two millimetre radii on the exposed ceramic corners.
    def arc(r,y,a,b):
        return [(r+2*cs(t)[0],y+2*cs(t)[1]) for t in (a,(a+b)/2,b)]
    p=arc(22,5,180,270)+arc(48,5,-90,0)
    p+=[(50,55),(54,55),(54,59),(64,59),(64,55)]+arc(88,57,-90,0)
    p+=arc(88,68,0,90)+[(50,70)]+arc(48,193,0,90)+arc(44,193,90,180)
    p+=[(42,183),(45.2,183),(45.2,180),(42,180),(42,92),(20,92)]
    # Keep the wide flange at 64 divisions. The small neck, groove and bore
    # share 32 divisions with their mating rings.
    v,f=[],[]
    loops=[]
    for r,y in p:
        n=64 if r>=86 else 32
        loops.append(list(range(len(v),len(v)+n)))
        v.extend(point(r,y,360*i/n) for i in range(n))
    for left,right in zip(loops,loops[1:]+loops[:1]):
        if len(left)>len(right):left,right=right,left
        for i,k in enumerate(left):
            j=(i+1)%len(left)
            if len(left)==len(right):f.append((k,left[j],right[j],right[i]))
            else:
                mid=right[2*i+1]
                f.extend([(k,mid,right[2*i]),(k,left[j],mid),(left[j],right[2*j],mid)])
    feed=solid(v,f)
    for a in lugs:drill(feed,a,75,13,54,71)
    put(feed,422,'Ivory')
    put(band(54,64,55,59,32),423,'Rubber')
    socket=turn([(0,5),(18,5),(18,96),(38,96),(38,172),(41.5,172),(41.5,180),
                 (31,180),(31,106),(0,106)],32)
    for a in (90,270):
        op(socket,band(29,36.5,158,181,3,a-9,18))
        op(socket,band(29,36.5,158,170,18,a-9,108))
    put(socket,424,'Copper')
    put(band(22,36,92,96,32),425,'Rubber')
    spring=band(37,45,180,183,32,6,348)
    for a in (-12,12):drill(spring,a,41,5,179,184)
    put(spring,426,'Chrome')

def front():
    sleeve=turn([(134,60),(145.8,60),(145.8,78),(178.5,78),(180,79.5),(180,243.5),
                 (178.5,245),(167.5,245),(166,243.5),(166,221),(160,221),(160,84),(134,84)])
    put(sleeve,432,'Frame')
    face=turn([(31.5,221),(165.5,221),(165.5,243.5),(164,245),(130,245),(130,235),
               (90,235),(90,245),(31.5,245)],64)
    for a in (90,270):op(face,band(29,36.5,220,246,3,a-9,18))
    for a in lugs:drill(face,a,110,26.4,220,236)
    put(face,433,'Frame')
    copper=turn([(90,235),(130,235),(130,243.5),(128.5,245),(91.5,245),(90,243.5)],64)
    for a in lugs:
        op(copper,turn([(0,234),(6.5,234),(6.5,239.5),(13,246),(0,246)],24,origin=point(110,0,a)))
    put(copper,434,'Copper')
    starter=turn([(0,108),(30,108),(30,233),(30,243.5),(28.5,245),(0,245)],32)
    for a in (0,180):add(starter,band(28,36,160,168,2,a-7,14))
    for a in (90,270):drill(starter,a,20,10,237,246)
    put(starter,435,'Frame')

def build():
    reset()
    rear()
    head()
    cage()
    centre()
    front()
    bpy.context.view_layer.update()
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_location=(0,-.405,0)
            space.region_3d.view_distance=1.9
            space.region_3d.view_rotation=Vector((1,-.78,-.45)).to_track_quat('-Z','Y')
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'heart.blend'))
    print('Unique triangles',sum(len(m.loop_triangles) for m in {o.data for o in col.objects}))


def check():
    from itertools import combinations
    objs=sorted(D.collections['heart'].objects,key=lambda o:o.name)
    def ident(p,i=1):return f'PC-{p}__{i:03}'
    def obj(p,i=1):return D.objects[ident(p,i)]
    counts={401:1,415:3,416:1,419:1,420:6,421:3,422:1,423:1,424:1,425:1,
            426:1,427:1,428:1,429:1,432:1,433:1,434:1,435:1}
    def require(ok,*msg):
        if not ok:raise AssertionError('FAIL '+' '.join(map(str,msg)))
    require([o.name for o in objs]==[ident(p,i+1) for p,n in counts.items() for i in range(n)],'piece list')
    for p,n in counts.items():
        for i in range(1,n+1):
            o=obj(p,i)
            require(o.data==obj(p).data and not o.parent and not o.children and not o.modifiers,o.name,'instance')
            require(o.get('instance_id')==o.name and o.get('part_id')==o.name[:6],o.name,'metadata')
    tris=sum(len(obj(p).data.loop_triangles) for p in counts)
    require(tris<=25000,tris,'triangles')
    vertices,faces,trees,limits={},{},{},{}
    for o in objs:
        bm=bmesh.new()
        bm.from_mesh(o.data)
        require(all(e.is_manifold and e.is_contiguous for e in bm.edges) and
                all(v.is_manifold for v in bm.verts) and bm.calc_volume(signed=True)>0,o.name,'solid')
        bm.free()
        vs=[(o.matrix_world@v.co)*1000 for v in o.data.vertices]
        vv=[hypot(v.x,v.z) for v in vs]
        yy=[v.y for v in vs]
        require(max(vv)<=180.0003 and min(yy)>=-1055.0003 and max(yy)<=245.0003,o.name,'envelope',max(vv))
        vertices[o]=vs
        faces[o]=[tuple(t.vertices) for t in o.data.loop_triangles]
        trees[o]=BVHTree.FromPolygons(vs,faces[o],all_triangles=True)
        limits[o]=(min(yy),max(yy),max(vv))
    print('PASS',len(counts),'types',len(objs),'closed solids',tris,'unique triangles')
    probes=0
    def near(o,label,v,w):
        nonlocal probes
        require(abs(v-w)<=.5001,o.name,label,round(v,4),'expected',w)
        probes+=1
    def hit(o,start,axis,expected):
        q,n,j,t=trees[o].ray_cast(Vector(start)+Vector((.0023,.0031,.0017)),Vector(axis).normalized())
        require(q is not None,o.name,'miss',start,axis,expected)
        near(o,tuple(round(x,2) for x in start),t,expected)
    def radial(p,a,y,r,start=0,s=1,i=1):
        hit(obj(p,i),point(start,y,a),point(s,0,a),s*(r-start))
    def axial(p,a,r,y0,y,z=0,i=1):
        hit(obj(p,i),point(r,y0,a,z),(0,1 if y>y0 else -1,0),abs(y-y0))
    def bore(p,a,r,y,d):
        for k in (-1,1):hit(obj(p),point(r,y,a),point(0,0,a,k),d/2)
    def cross(p,a,x,y,z,d,i=1):
        for k in (-1,1):hit(obj(p,i),point(x,y,a,z),(0,k,0),d/2)
    def sidewall(p,a,y,z,x,start=185,i=1):
        hit(obj(p,i),point(start,y,a,z),point(-1,0,a),start-x)
    def span(p,y0,y1,r,i=1):
        o=obj(p,i)
        for key,v,w in zip(('rear','front','radius'),limits[o],(y0,y1,r)):near(o,key,v,w)

    span(401,-1055,-775,180)
    for y,r in [(-1020,150),(-943,132),(-900,155),(-820,125),(-780,125)]:
        radial(401,0,y,r)
    for r,y0,y in [(135,-1020,-950),(138,-1020,-944),(142,-1020,-950),(140,-760,-795),
                   (150,-760,-795),(153,-760,-775),(145,-900,-935),(145,-900,-835)]:
        axial(401,0,r,y0,y)
    for start,end,s,y in [(138,137,-1,-947),(138,140,1,-947),(142,137,-1,-785),(142,151,1,-785)]:
        radial(401,0,y,end,start,s)
    for a in lugs:
        radial(401,a,-788,103)
        axial(401,a,108,-820,-800)
        axial(401,a,118,-770,-792)
        bore(401,a,118,-785,12)
        for k in (-1,1):
            hit(obj(401),point(110,-790,a+k*12),point(0,0,a+k*8,-k),110*sin(radians(4)))
    for a in bars:
        for y,r,width in [(-785,163.5,24),(-800,159.5,46)]:
            radial(401,a,y,r,185,-1)
            bore(401,a,170,y,width)
        axial(401,a,170,-770,-815.5)
        axial(401,a,170,-800,-792,17)
    for a in (0,180):
        for z in (-22,22):
            cross(401,a,157,-1035,z,13)
            cross(401,a,165,-1035,z,26)
            sidewall(401,a,-1035,z+10,162)
            cross(429,a,139,-1035,z,12)
            sidewall(429,a,-1035,z,sqrt(149**2-22**2)-15)
        sidewall(429,a,-1035,0,149)
        hit(obj(429),point(0,-1035,a,30),point(1,0,a),132)
    for x,z in [(0,13),(138,35)]:
        for k in (-1,1):hit(obj(429),(x,-1035,k*50),(0,0,-k),50-z)
    span(429,-1048,-1022,149)
    span(416,-790,20,150)
    radial(416,0,-380,140)
    for i,(y,s) in enumerate([(-795,1),(25,-1),(-955,1)],1):
        span(415,min(y,y+11*s),max(y,y+11*s),149,i)
        radial(415,0,y+8*s,137,i=i)
        radial(415,0,y+8*s,140,160,-1,i)
        axial(415,0,145,y+s*13,y+s*5,i=i)
    span(427,-973,-955,149.5)
    axial(427,0,0,-990,-973)
    span(428,-985,-973,150)
    radial(428,0,-975,138)
    for a in range(45,360,90):
        axial(428,a,144,-990,-979)
        bore(428,a,144,-982,15)

    span(419,3,78,180)
    for y,r in [(8,151),(20,131),(35,52),(65,146)]:radial(419,0,y,r)
    for r,y in [(165,5),(133,15),(142,25),(100,30)]:axial(419,0,r,0,y)
    axial(419,0,100,80,55)
    radial(419,0,21,137,142,-1)
    radial(419,0,21,151,142,1)
    for a in posts:
        bore(419,a,80,15,26)
        axial(419,a,80,0,45)
        axial(419,a,96,0,3)
        radial(419,a,15,98,108,-1)
    for a in bars:
        radial(419,a,33,154.5,185,-1)
        bore(419,a,164,31,46)
        axial(419,a,174,0,42)
        axial(419,a,174,90,60)
        bore(419,a,164,51,13)
        bore(419,a,164,68,26)
    for a in lugs:
        for r,d,y in [(75,12,41),(110,16,39)]:
            bore(419,a,r,50,d)
            axial(419,a,r,60,y)
    bore(419,30,118,45,28)
    bore(419,30,118,32,6)
    axial(419,30,125,60,35)
    for i,a in enumerate(bars,1):
        span(420,-815,42,180,i)
        for y,r,w in [(-805,160,44),(-784,164,23),(-700,164,2*170*sin(radians(7))/cos(radians(7))),(9,155,44)]:
            radial(420,a,y,r,i=i)
            for k in (-1,1):
                hit(obj(420,i),point(170,y,a,k*30),point(0,0,a,-k),30-w/2)
        for z,y0,y in [(17,-780,-792),(17,-780,-775)]:axial(420,a,168,y0,y,z,i)
        axial(420,a,159,0,5,i=i)
        axial(420,a,164,45,12,i=i)
        hit(obj(420,i),point(164,22,a),point(0,0,a,1),6)
        for y in bands:
            radial(420,a,y,172,185,-1,i)
            cross(420,a,175,y,0,24.2,i)
            for z in (-11,11):
                cross(420,a,167,y,z,8,i)
                sidewall(420,a,y,z,sqrt(172**2-121)-9.6,i=i)
    for i,(a,y) in enumerate(zip(posts,bands),1):
        span(421,y-12,y+12,180,i)
        radial(421,a+30,y,172,i=i)
        for s in (-1,1):
            hit(obj(421,i),point(175,y,a),point(0,0,a,s),1)
            cross(421,a,174,y,11*s,9,i)
            cross(421,a,179.25,y,11*s,16,i)
            cross(421,a,177.2,y,11*s,12,i)


    span(422,3,195,90)
    for y,r in [(40,20),(110,42),(181,45.2)]:radial(422,0,y,r)
    for y,r in [(20,50),(64,90),(115,50)]:radial(422,0,y,r,100,-1)
    for y0,y,r in [(0,55,70),(0,59,60),(80,70,70),(200,92,30),(181,180,44),(181,183,44)]:
        axial(422,0,r,y0,y)
    for s,r in [(-1,54),(1,64)]:radial(422,0,57,r,59,s)
    for a in lugs:bore(422,a,75,64,13)
    span(423,55,59,64)
    radial(423,0,57,54)
    span(424,5,180,41.5)
    for y,r in [(22,18),(140,38),(175,41.5)]:radial(424,0,y,r,55,-1)
    radial(424,0,130,31)
    for r,y0,y in [(25,90,96),(10,190,106),(40,150,172)]:axial(424,0,r,y0,y)
    span(425,92,96,36)
    radial(425,0,93,22)
    span(426,180,183,45)
    radial(426,90,181,37)
    for k in (-1,1):
        bore(426,k*12,41,181,5)
        hit(obj(426),point(40,181),point(0,0,0,k),40*sin(radians(6))/cos(radians(6)))
    span(432,60,245,180)
    for y,r in [(70,134),(81,134),(90,160),(234,166)]:radial(432,0,y,r)
    radial(432,0,70,145.8,160,-1)
    for r,y0,y in [(150,50,78),(150,110,84),(163,250,221)]:axial(432,0,r,y0,y)
    span(433,221,245,165.5)
    radial(433,0,230,31.5)
    axial(433,0,110,250,235)
    for s,r in [(-1,90),(1,130)]:radial(433,0,240,r,110,s)
    span(434,235,245,130)
    radial(434,0,240,90)
    for a in lugs:
        bore(433,a,110,230,26.4)
        bore(434,a,110,237,13)
        bore(434,a,110,244.95,24)
    span(435,108,245,36)
    radial(435,90,120,30,50,-1)
    button=[v.y for f in obj(435).data.polygons if f.material_index==1 for v in
            [vertices[obj(435)][j] for j in f.vertices]]
    near(obj(435),'button',min(button),233)
    for a in (90,270):
        for p,y in [(424,175),(433,230)]:
            radial(p,a,y,36.5)
            bore(p,a,34,y,68*sin(radians(9))/cos(radians(9)))
        for t in range(0,91,5):radial(424,a+t,165,36.5)
        axial(424,a+90,34,165,158)
        axial(424,a+90,34,165,170)
        bore(435,a,20,240,10)
        axial(435,a,20,250,237)
        radial(435,a+90,164,36,45,-1)
        axial(435,a+90,33,140,160)
        axial(435,a+90,33,180,168)
        for k in (-1,1):
            hit(obj(435),point(33,164,a+90,k*10),point(0,0,a+90,-k),10-33*sin(radians(7))/cos(radians(7)))
    print('PASS',probes,'mesh gauges within 0.5 mm')

    # Intersection volumes on triangulated, world-space copies. Coplanar faces
    # can produce sub-micron slivers after the metre to mm round trip.
    def blank(v,f):
        m=D.meshes.new('gauge')
        m.from_pydata(v,[],f)
        m.update()
        o=D.objects.new('gauge',m)
        S.collection.objects.link(o)
        return o
    def drop(o):
        m=o.data
        D.objects.remove(o,do_unlink=True)
        D.meshes.remove(m)
    def test(v,f,b,label):
        cutter=blank(vertices[b],faces[b]) if b in vertices else b
        tmp=blank(v,f)
        mod=tmp.modifiers.new('fit','BOOLEAN')
        mod.operation='INTERSECT'
        mod.solver='MANIFOLD'
        mod.object=cutter
        bpy.context.view_layer.objects.active=tmp
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bm=bmesh.new()
        bm.from_mesh(tmp.data)
        vol=abs(bm.calc_volume(signed=True))
        area=sum(p.calc_area() for p in bm.faces)
        bm.free()
        drop(tmp)
        if b in vertices:drop(cutter)
        require(vol<=.00015*area+.0001,label,b.name,round(vol,5),'mm3')
    def clear(o,others,delta,angle,label):
        matrix=Matrix.Translation(delta)@Matrix.Rotation(radians(angle),4,'Y')
        vs=[matrix@v for v in vertices[o]]
        lo,hi=min(v.y for v in vs),max(v.y for v in vs)
        for b in others:
            if b==o:continue
            y0,y1,r=limits[b]
            if lo>=y1-.0002 or hi<=y0+.0002:continue
            test(vs,faces[o],b,o.name+' '+label)
    for i,o in enumerate(objs):clear(o,objs[:i],(0,0,0),0,'seated')
    print('PASS 351 seated pairs, envelope r180 Y -1055..245')
    def cylinder(r,y0,y1,a=0,offset=0):
        v=[point(offset,y,a) for y in (y0,y1)]
        n=128
        v+=[Vector(point(offset,0,a))+Vector(point(r,y,360*i/n)) for y in (y0,y1) for i in range(n)]
        f=[]
        for i in range(n):
            j=(i+1)%n
            f.extend([(0,2+i,2+j),(1,2+j+n,2+i+n),(2+i,2+i+n,2+j+n),(2+i,2+j+n,2+j)])
        return blank(v,f)
    for r,y0,y1,a,d in [(137,-775,3,0,0),(18,3,5,0,0)]+[(12.99,3,45,a,80) for a in posts]:
        # Inscribe the gauge in the 24-sided boss bore.
        g=cylinder(r if not d else 13*cos(pi/24),y0,y1,a,d)
        for o in objs:
            if limits[o][0]<y1-.0003 and limits[o][1]>y0+.0003:test(vertices[o],faces[o],g,o.name+' works')
        drop(g)
    print('PASS works space, stem and all 3 boss bores')
    steps=0
    def path(o,against,direction,travel,angle=0):
        nonlocal steps
        for mm in range(travel,-1,-10):
            clear(o,against,Vector(direction)*mm,angle,str(mm)+'mm')
            steps+=1
    seated=[obj(401),obj(415)]
    for p in (416,419):
        if p==419:seated.append(obj(415,2))
        path(obj(p),seated,(0,1,0),300)
        seated.append(obj(p))
    for i,a in enumerate(bars,1):
        bar=obj(420,i)
        path(bar,seated,point(1,0,a),80)
        seated.append(bar)
    seated.append(obj(415,3))
    for p in (427,428,429):
        path(obj(p),seated,(0,-1,0),200)
        seated.append(obj(p))
    path(obj(435),objs,(0,1,0),150,90)
    for a in range(85,-1,-5):
        clear(obj(435),objs,(0,0,0),a,str(a)+' degrees')
        steps+=1
    print('PASS',steps,'poses, 10 mm travel, 5 degree starter rotation')
    print('PASS heart')


def evidence():
    # All staging is transient. Run on the saved file with -- evidence.
    import subprocess
    global col
    col=D.collections['heart']
    parts=list(col.objects)
    pose={o:o.matrix_world.copy() for o in parts}
    S.render.engine='CYCLES'
    S.cycles.samples=12
    S.cycles.use_denoising=True
    S.cycles.max_bounces=6
    S.cycles.transparent_max_bounces=10
    S.render.resolution_percentage=100
    S.render.image_settings.file_format='PNG'
    S.render.image_settings.color_mode='RGB'
    S.view_settings.view_transform='AgX'
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=-.35
    world=D.worlds.new('Studio')
    S.world=world
    if not world.node_tree:world.use_nodes=True
    tree=world.node_tree
    bg=tree.nodes['Background']
    mix=tree.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value=(.14,.155,.185,1)
    mix.inputs[2].default_value=(.036,.046,.064,1)
    tree.links.new(tree.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
    tree.links.new(mix.outputs[0],bg.inputs[0])
    def link(data):
        o=D.objects.new(data.name,data)
        S.collection.objects.link(o)
        return o
    camera=link(D.cameras.new('Ortho'))
    S.camera=camera
    camera.data.type='ORTHO'
    lights=[]
    for power,w,h,colour,position in [
        (49,2.8,.92,(1,.87,.73),(-1.2,1.5,1.6)),
        (32,2,.42,(.74,.86,1),(1.3,-1,1)),
        (88,3,.42,(.85,.92,1),(.4,1.5,-1)),
        (20,1.6,.65,(1,.8,.62),(-1.6,-.3,-.4))]:
        l=link(D.lights.new('Softbox','AREA'))
        l.data.shape='RECTANGLE'
        l.data.size=w
        l.data.size_y=h
        l.data.color=colour
        l.data.energy=power
        lights.append((l,Vector(position),power))
    tiles=[]
    def render(name,size,eye,up=(0,0,1),padding=1.09,only=None):
        e=Vector(eye).normalized()
        right=Vector(up).cross(e).normalized()
        vertical=e.cross(right)
        basis=Matrix([right,vertical,e]).transposed()
        camera.rotation_euler=basis.to_euler()
        vs=[basis.transposed()@(o.matrix_world@v.co) for o in (only or parts) for v in o.data.vertices]
        lo=Vector(map(min,zip(*vs)))
        hi=Vector(map(max,zip(*vs)))
        target=basis@((lo+hi)*.5)
        camera.location=target+e*8
        w,h=size
        S.render.resolution_x=w
        S.render.resolution_y=h
        scale=max((hi.x-lo.x),(hi.y-lo.y)*w/h)*padding
        camera.data.ortho_scale=scale
        for l,pos,power in lights:
            factor=max(1,scale/2.4)
            l.location=target+(basis@pos)*factor
            l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler()
            l.data.energy=power*factor**2
        path=work/(name+'.png')
        S.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        tiles.append(path)
    render('front-left',(798,550),(-1,1.12,.52))
    render('rear-right',(798,550),(.68,-1.55,.56))
    render('face',(436,436),(0,1,0),only=[o for o in parts if o['part_id']=='PC-432'])
    # Separate the components axially. Fan the six long bars around their axis
    # so the near bars do not hide the far bars in orthographic projection.
    order=[429,428,427,(415,3),401,(415,1),416,420,(421,3),(421,2),(421,1),
           (415,2),419,423,422,425,424,426,432,433,434,435]
    cursor=0
    for entry in order:
        p,i=entry if isinstance(entry,tuple) else (entry,1)
        o=D.objects[f'PC-{p}__{i:03}']
        if p==420:
            for j,a in enumerate(bars,1):
                bar=D.objects[f'PC-420__{j:03}']
                bar.location=Vector(point(.365,cursor+.4285+.015*j,a))
            cursor+=.947
        else:
            length=max(v.co.y for v in o.data.vertices)-min(v.co.y for v in o.data.vertices)
            o.location.y=cursor+length/2
            cursor+=length
        cursor+=.138
    bpy.context.view_layer.update()
    render('parts',(1600,330),(.966,-.345,.259),(-.259,0,.966),1.045)
    for o,m in pose.items():
        o.matrix_world=m
    bpy.context.view_layer.update()
    # Plane contains the Y axis and the 30 degree radial. The offset avoids
    # cutting directly down an existing vertex row.
    u=Vector(point(1,0,30))
    normal=Vector(point(1,0,-60))
    v=[u*x+Vector((0,y,0))+normal*z for x in (-1,1) for y in (-2,1) for z in (.00001,1)]
    cutter=solid(v,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)])
    for o in parts:
        if o.data.users>1:o.data=o.data.copy()
        mod=o.modifiers.new('Section','BOOLEAN')
        mod.solver='MANIFOLD'
        mod.operation='DIFFERENCE'
        mod.object=cutter
    cutter.hide_render=True
    render('cut',(1160,436),normal+Vector((0,.075,0))+u*.08,u,1.06)
    montage=root/'output/heart.png'
    a,b,c,d,e=map(str,tiles)
    subprocess.run(['magick','-size','1600x1324','xc:#10151d',a,'-geometry','+0+0','-composite',
        b,'-geometry','+802+0','-composite',e,'-geometry','+0+554','-composite',
        c,'-geometry','+1164+554','-composite',d,'-geometry','+0+994','-composite',str(montage)],check=True)
    assert subprocess.check_output(['magick','identify','-format','%wx%h',str(montage)])==b'1600x1324'
    for path in tiles:path.unlink()
    print('PASS five views',montage)

if __name__=='__main__':
    mode=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'build'
    if mode=='build':build()
    if mode in ('build','check','evidence'):check()
    if mode=='evidence':evidence()

