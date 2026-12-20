"""New FA-02 left foot. Workshop dimensions in mm until mesh finalisation."""
from pathlib import Path
import math,sys,csv
import bpy,bmesh
from mathutils import Matrix,Vector
from math import sin,cos,pi
root=Path.cwd()
dest=root/'models/foot-fa02'
sys.path.insert(0,str(root/'models/kit/src'))
from finish import finish
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
def group(name,parent=scene.collection):
    g=bpy.data.collections.new(name)
    parent.children.link(g)
    return g
shells=group('shells')
groups={n:group(n,shells) for n in ('rear-sole','forefoot-sole','heel-cover','upper-plate')}
context=group('context')
with bpy.data.libraries.load(str(root/'models/leg-lg01/output/leg-lg01.blend')) as (src,to):
    to.collections=['foot-frame','forefoot','ankle','actuators','electrical']
for c in to.collections:
    c.name='lg01_'+c.name
    context.children.link(c)
with bpy.data.libraries.load(str(root/'models/kit/kit.blend')) as (src,to):
    to.materials=[m for m in src.materials if m.startswith('K.')]
    to.collections=[f'{n} M{s}' for s in (12,24) for n in ('Bolt','Washer')]
kit={c.name:c for c in to.collections}
mats={n[2:]:bpy.data.materials[n] for n in bpy.data.materials.keys() if n.startswith('K.')}
rows=list(csv.DictReader(open(root/'design/legs/foot-and-ankle/foot-components.csv')))
bmats=('Ivory','Frame','Rubber','Gap','Ochre','Red','Steel','Grey')
temp=group('tooling')
for c in kit.values():temp.children.link(c)
def activate(o):
    bpy.context.view_layer.objects.active=o
    o.select_set(True)
def apply(o,m):
    activate(o)
    bpy.ops.object.modifier_apply(modifier=m.name)
    o.select_set(False)
def cleanup(o,dist=.0001):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=dist)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return o
def raw(v,f,mat):
    me=bpy.data.meshes.new('blank')
    me.from_pydata(v,[],f)
    for n in bmats:me.materials.append(mats[n])
    for p in me.polygons:p.material_index=bmats.index(mat)
    o=bpy.data.objects.new('forming',me)
    temp.objects.link(o)
    return cleanup(o)
def loft(loops,mat='Frame'):
    n=len(loops[0])
    f=[list(range(n)),list(range(n*(len(loops)-1),n*len(loops)))]
    for j in range(0,n*(len(loops)-1),n):
        for i in range(n):
            k=(i+1)%n
            f.append((j+i,j+k,j+k+n,j+i+n))
    return raw(sum(loops,[]),f,mat)
def cham(x,X,y,Y,d):
    return [(x+d,y),(X-d,y),(X,y+d),(X,Y-d),(X-d,Y),(x+d,Y),(x,Y-d),(x,y+d)] if d else [(x,y),(X,y),(X,Y),(x,Y)]
def plane(p,t,axis):
    u,v=p
    return [(u,v,t),(u,t,v),(t,u,v)][axis]
def prism(poly,a,b,mat='Frame',axis=0):
    return loft([[plane(p,h,axis) for p in poly] for h in (a,b)],mat)
def block(x,X,y,Y,z,Z,mat='Frame',d=0):
    return prism(cham(x,X,y,Y,d),z,Z,mat)
def roundtool(x,y,profile,n=24,mat='Frame',axis=0,stretch=0):
    def ring(h,r):
        return [plane((x+r*cos(t),y+r*sin(t)+(stretch if sin(t)>0 else -stretch)),h,axis) for t in [(i+.5)*2*pi/n for i in range(n)]]
    return loft([ring(h,r) for h,r in profile],mat)
def cyl(x,y,a,b,r,n=24,mat='Frame',axis=0):
    return roundtool(x,y,[(a,r),(b,r)],n,mat,axis)
def boolean(o,t,op='DIFFERENCE',solver='MANIFOLD'):
    m=o.modifiers.new('Press', 'BOOLEAN')
    m.operation=op
    m.solver=solver
    m.object=t
    apply(o,m)
    bpy.data.objects.remove(t,do_unlink=True)
    return o
def add(o,t):return boolean(o,t,'UNION')
def edge(o,d,angle=26,seg=1):
    m=o.modifiers.new('Edge breaks','BEVEL')
    m.width=d
    m.segments=seg
    m.limit_method='ANGLE'
    m.angle_limit=math.radians(angle)
    m.use_clamp_overlap=True
    apply(o,m)
    return o
def join(o,t):
    # Keep flush inlays and kit elements on the owning solid's mesh.
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bm.from_mesh(t.data)
    bm.to_mesh(o.data)
    bm.free()
    bpy.data.objects.remove(t,do_unlink=True)
    return o
def paint(o,mat,where):
    o.data.update()
    for p in o.data.polygons:
        if where(*p.center):p.material_index=bmats.index(mat)
def ready(o,name):
    me=o.data
    me.name=name
    me.transform(Matrix.Scale(.001,4))
    me.update()
    used=sorted(set(p.material_index for p in me.polygons))
    for i in reversed(range(len(me.materials))):
        if i not in used:me.materials.pop(index=i)
    me.set_sharp_from_angle(angle=math.radians(38))
    for p in me.polygons:p.use_smooth=True
    m=o.modifiers.new('Plane normals','WEIGHTED_NORMAL')
    m.keep_sharp=True
    m.weight=75
    apply(o,m)
    finish(me)
    me.use_fake_user=True
    bpy.data.objects.remove(o,do_unlink=True)
    return me
down=(0,0,-1)
up=(0,0,1)
aft=(0,-1,0)
def metres(p):return [v*.001 for v in p]
def part(pid,index,mesh,g,loc=(0,0,0),direction=down,use='',owner=None,seat=None,captive=False,source=False):
    row=next(r for r in rows if r['part_id']==pid and use in r['name'])
    iid=f'{pid}__{index:03d}'
    o=bpy.data.objects.new(iid,mesh)
    groups[g].objects.link(o)
    o.location=metres(loc)
    for k,v in dict(instance_id=iid,part_id=pid,part_name=row['name'],finish=row['finish'],armor=row['category']=='armor',merge_group=g,motion_group='forefoot' if g=='forefoot-sole' else 'rear',provisional=row['status'].startswith('provisional'),withdrawal=list(map(float,direction))).items():o[k]=v
    if owner:
        o['owner']=owner
        o['seat']=metres(seat or loc)
        o['axis']=list(map(float,direction))
        o.rotation_euler=Vector(up).rotation_difference(Vector(direction)).to_euler()
    if captive:o['captive']=True
    if source:o['source_id']=iid
    return iid
def fastener(pid,size,length=0):
    h=4 if size==24 else 2.5
    o=None
    bpy.context.view_layer.update()
    for src in list(kit[('Bolt' if length else 'Washer')+f' M{size}'].all_objects):
        vs=[]
        for v in src.data.vertices:
            a=(src.matrix_local@v.co)*1000
            if length:
                a.z-=h
                if src.name.startswith('Plain shank') and a.z < -5:a.z+= (90 if size==24 else 50)-length
            vs.append(tuple(a))
        t=raw(vs,[tuple(p.vertices) for p in src.data.polygons],src.data.materials[0].name[2:])
        if src.name.startswith('Plain shank'):
            bpy.data.objects.remove(t,do_unlink=True)
            t=roundtool(0,0,[(-length,size*.39),(-length+size*.1,size*.483),(0,size*.483)],12,'Steel')
        o=join(o,t) if o else t
    return ready(o,pid)
hardware={p:fastener(p,s,l) for p,s,l in [('H-24070',24,70),('H-24120',24,120),('S-12050',12,50),('W-24',24,0),('W-12',12,0)]}
def mount(owner,g,p,i,j,point,direction,use,heel=False):
    small=p=='S-12050'
    w='W-12' if small else 'W-24'
    bearing=Vector(point)-(2.5 if small else 4)*Vector(direction)
    part(p,i,hardware[p],g,point,direction,use,owner,point,small,heel)
    part(w,j,hardware[w],g,bearing,direction,use,owner,bearing,small,heel)
# Local pad coordinates about the tread centre line.
pads=[(-850,-110,(-750,-210),(-665,-295)),(-70,1220,(30,1120),(250,900)),(1480,2440,(1580,2340),(1720,2200))]
sleeve=ready(boolean(edge(cyl(0,0,0,76,21),.65),cyl(0,0,-1,77,13,16)),'FA-305')
def grip(a,b,holes,locks):
    o=edge(block(-335,335,a,b,0,140,'Rubber',72),20)
    # Across-grain, closed-ended tread. Clip the dies at the two pallet seats.
    count=(b-a-110)//120+1
    for k in range(count):
        y=(a+b)/2+120*(k-(count-1)/2)
        die=loft([[(x,v,z) for x,v in cham(-295+e,295-e,y-15+e,y+15-e,8)] for z,e in [(-5,0),(0,0),(12,3)]],'Gap')
        for ty in locks:
            if abs(y-ty)<126:boolean(die,cyl(0,ty,-8,16,112,32))
        for by in holes:
            if abs(y-by)<60:
                for x in (-235,235):boolean(die,cyl(x,by,-10,18,47,24))
        boolean(o,die)
    for ty in locks:
        die=roundtool(0,ty,[(-3,47.5),(0,47.5),(15,32.5),(32,32.5)],32,'Gap',stretch=30)
        for v in die.data.vertices:
            v.co.x/=cos(pi/32)
            v.co.y=ty+(v.co.y-ty-(30 if v.co.y>ty else -30))/cos(pi/32)+(30 if v.co.y>ty else -30)
        boolean(o,die)
        boolean(o,cyl(0,ty,30,70,70,40,'Gap'))
    for y in holes:
        for x in (-235,235):
            boolean(o,roundtool(x,y,[(-4,37),(0,37),(6,31),(62,31),(64,29),(64,21.15),(145,21.15)],24,'Gap'))
        # Recessed circular mouldings in the rubber edge.
        for s in (-1,1):
            boolean(o,roundtool(y,70,[(s*h,r) for h,r in [(327,24),(331,24),(335,28),(340,28)]],24,'Gap',2))
            add(o,roundtool(y,70,[(s*326,19),(s*331,19),(s*333,17)],20,'Rubber',2))
    # Short, full-height shoulders under the carrier's edge.
    for s in (-1,1):
        for y in (a+165,b-165):
            add(o,edge(block(*sorted((s*300,s*335)),y-48,y+48,94,140,'Rubber',8),3))
    return cleanup(o)
for k,params in enumerate(pads):
    pid=f'FA-30{k+2}'
    g='forefoot-sole' if k==2 else 'rear-sole'
    mesh=ready(grip(*params),pid)
    for idx,s in enumerate((-1,1)):
        owner=part(pid,idx+1,mesh,g,(360*s,0,0),source=k==0)
        for j,y in enumerate(params[2]):
            for l,r in enumerate((595,125)):
                n=k*8+idx*4+j*2+l+1
                x=s*r
                part('FA-305',n,sleeve,g,(x,y,64),source=k==0)
                mount(owner,g,'H-24120',n if not k else 4992+n,34+n if not k else 5002+n,(x,y,60),down,'Sole pad mounts',not k)
for k,(a,b,ys) in enumerate([(-850,1230,[-670,170,1040]),(1470,2450,[1640,2280])]):
    pid=f'FA-30{k}'
    g='forefoot-sole' if k else 'rear-sole'
    o=edge(block(-685,685,a,b,140,200,'Frame',78),8)
    for s in (-1,1):
        for y in ys:
            x=560*s
            add(o,edge(cyl(x,y,197,210,21.5,24),1))
            boolean(o,roundtool(x,y,[(135,31),(140,31),(143,28),(172,28),(172,13),(216,13)],24,'Gap'))
        for _,_,holes,_ in (pads[2:] if k else pads[:2]):
            for y in holes:
                for r in (595,125):
                    boolean(o,roundtool(s*r,y,[(136,15),(140,15),(143,12.3),(186,12.3),(191,7)],16,'Gap'))
        # Milled indexing channels on the top face.
        boolean(o,block(*sorted((s*316,s*341)),a+65,b-65,196,209,'Gap',9))
    owner=part(pid,1,ready(cleanup(o),pid),g)
    for j,y in enumerate(ys):
        for l,s in enumerate((-1,1)):
            n=5001+6*k+2*j+l
            mount(owner,g,'H-24070',n,n,(560*s,y,168),down,'Sole carrier mounts')
# Form each captive mounting stack along the outward surface normal.
collar=ready(boolean(edge(cyl(0,0,0,5,11,24),.55),cyl(0,0,-1,6,6.4,16)),'FA-405')
def well(o,x,y,h,axis):
    def turn(prof,n=24,mat='Frame'):
        return roundtool(x,y,[(h+(-v if axis else v),r) for v,r in prof],n,mat,axis)
    add(o,turn([(-42,31),(-39,34),(-18,34)]))
    boolean(o,turn([(-45,11.3),(-36.9,11.3),(-36.9,6.6),(-11.8,6.6)],24,'Gap'))
    boolean(o,turn([(-12,16),(-10,18),(-3,18),(0,21),(3,21)],24,'Gap'))
    paint(o,'Ivory',lambda u,v,w:abs(u-x)<38 and abs((w if axis else v)-y)<38 and 19<(-1 if axis else 1)*((v if axis else w)-h)*-1<43 and math.hypot(u-x,(w if axis else v)-y)>26)
def armor(pid,g,o,points,direction,start):
    owner=part(pid,1,ready(cleanup(o),pid),g,direction=direction)
    for n,p in enumerate(points,start):
        pos=Vector(p)
        ring=part('FA-405',n,collar,g,pos-42*Vector(direction),direction,owner=owner,captive=True)
        mount(owner,g,'S-12050',5000+n,5000+n,pos-9.5*Vector(direction),direction,'Armor captive bolts')
def band(o,z):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,plane_co=(0,0,z),plane_no=(0,0,1))
    bm.to_mesh(o.data)
    bm.free()
    paint(o,'Ochre',lambda x,y,h:h<z and y<-787 and abs(x)<701 and h>=200)
def heel_blank(w,bottom,back,top,break_y,break_z,c):
    p=[(-w+c,back),(w-c,back),(w,back+c),(w,-470),(-w,-470),(-w,back+c)]
    o=prism(p,bottom,top,'Ivory')
    boolean(o,prism([(back-30,break_z-30),(break_y,top),(break_y,top+50),(back-30,top+50)],-800,800,'Ivory',2))
    for s in (-1,1):
        boolean(o,prism([(s*(w-84),top),(s*(w+30),top-114),(s*(w+30),top+30),(s*(w-84),top+30)],-980,-450,'Ivory',1))
    return o
o=heel_blank(730,200,-900,600,-830,530,85)
boolean(o,block(-800,800,-500,-400,100,650,'Ivory'))
boolean(o,heel_blank(710,175,-880,580,-821.716,521.716,73.284))
# Shin U, open at the leading edge, and the rear backbone clearances.
boolean(o,prism([(-589,-440),(-589,-713),(-541,-761),(541,-761),(589,-713),(589,-440)],500,650,'Ivory'))
for s in (-1,1):
    boolean(o,block(*sorted((s*604,s*704)),-705,-452,544,640,'Ivory',15))
    # return hem, rear locating tongues
    add(o,block(*sorted((s*701,s*727)),-766,-503,204,216,'Ivory',3))
    add(o,edge(block(*sorted((s*320,s*380)),-884,-848,360,370,'Ivory',6),1))
    # Side swage, inset with a black return.
    boolean(o,prism([(-751,244),(-728,244),(-599,482),(-622,482)],*sorted((s*727,s*735)),'Gap',2))
edge(o,3.5)
points=[(x,-900,z) for z in (300,500) for x in (-560,560)]
for x,h,z in points:well(o,x,z,h,1)
band(o,300)
boolean(o,prism(cham(-160,160,453,490,7),-904,-897,'Gap',1))
join(o,edge(prism(cham(-149,149,459,484,4),-899.5,-897.1,'Red',1),.7))
for s in (-1,1):
    boolean(o,roundtool(s*182,471,[(-902,11),(-900,11),(-898,9),(-895,9)],16,'Gap',1))
armor('FA-402','heel-cover',o,points,aft,1)
# Folded plate with continuous side flanges outside the three slot pairs.
o=block(-730,730,-500,1210,680,700,'Ivory')
for s in (-1,1):
    side=[(-500,526),(-441,467),(893,467),(1118,507),(1210,568),(1210,690),(-500,690)]
    add(o,prism(side,*sorted((710*s,730*s)),'Ivory',2))
    # Diagonal fold, parallel inner face.
    add(o,prism([(s*694,681),(s*711,664),(s*711,687),(s*694,687)],-500,1210,'Ivory',1))
    boolean(o,prism([(s*703,700),(s*740,663),(s*740,720),(s*703,720)],-505,1230,'Ivory',1))
    boolean(o,prism([(s*653,1210),(s*754,1109),(s*754,1225),(s*653,1225)],405,721,'Ivory'))
    for a,b in [(-540,-440),(460,540),(660,830)]:
        boolean(o,block(*sorted((s*625,s*707)),a,b,635,712,'Gap',3))
    # Scribed arris and a flush side service recess.
    boolean(o,block(*sorted((s*672,s*697)),-395,416,697,710,'Gap',8))
    boolean(o,prism([(-281,516),(-140,516),(-72,625),(-213,625)],*sorted((s*724,s*742)),'Gap',2))
    join(o,edge(prism([(-265,525),(-145,525),(-88,616),(-208,616)],*sorted((s*724.2,s*728)),'Frame',2),1.2))
    add(o,edge(block(*sorted((s*315,s*375)),1141,1151,650,684,'Ivory'),1.5))
# Open rear and outer relief. Preserve the inboard tongue by the actuator.
boolean(o,block(-590,590,-552,550,640,730,'Ivory'))
boolean(o,block(-620,-450,534,870,640,730,'Ivory'))
edge(o,2.5)
points=[(x,y,700) for y in (-300,1060) for x in (-650,650)]
for x,y,h in points:well(o,x,y,h,0)
for s in (-1,1):
    boolean(o,block(*sorted((s*501,s*590)),1122,1137,698,703,'Gap',4))
    join(o,edge(block(*sorted((s*507,s*584)),1125,1134,698.2,699.8,'Red',2),.4))
armor('FA-401-L','upper-plate',o,points,up,5)
bpy.data.collections.remove(temp)
for c in kit.values():bpy.data.collections.remove(c)
for o in shells.all_objects:o.data.use_fake_user=False
bpy.data.orphans_purge(do_recursive=True)
bpy.context.view_layer.layer_collection.children['context'].exclude=True
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'foot-fa02.blend'),compress=True)
