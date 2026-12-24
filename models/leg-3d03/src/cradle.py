import bpy as b, sys, math, os, re, bmesh
from mathutils import Vector as V, Matrix
from math import sin,cos,pi
D='models/leg-3d03/'
sys.path.insert(0,os.path.abspath('models/kit/src'))
from finish import finish
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
def append(path,cols,objs):
    with b.data.libraries.load(os.path.abspath(path)) as (src,dst):
        dst.collections=cols
        dst.objects=objs
    for c in dst.collections: scene.collection.children.link(c)
    return dst.objects
washer,=append('models/leg-3d02/leg-3d02.blend',['calf_armour','knee','calf_context'],['W-36__001'])
append(D+'shin.blend',['shin'],[])
append('models/kit/kit.blend',['Bolt M36'],[])
b.context.view_layer.update()
# BUILD
for o in list(b.data.collections['calf_context'].all_objects):
    if o.name.startswith(('LG-440.','LG-100.')): b.data.objects.remove(o,do_unlink=True)
def collection(name,parent):
    c=b.data.collections.new(name)
    parent.children.link(c)
    return c
main=collection('cradle',scene.collection)
fits=collection('fittings',main)
frame='LG-440__001'
rear=V((0,-1,0))
R=Matrix.Rotation(math.radians(102),3,'X')
Y=Matrix.Rotation(pi/2,3,'X')
X=Matrix(((0,0,1),(1,0,0),(0,1,0)))
I=Matrix.Identity(3)
w=R.col[2].copy()
centres=[V((0,-865.296,z)) for z in [4025.538,2875.538]]
sides=(-1,1)
# One bolt a foot, those seen from the walkways with the leg rear up. Their numbers are from the first eight-bolt cradle.
feet=[(s*240,z) for s in sides for z in (2976,4126)]
feet_numbers=(2,4,6,8)
receivers=[(s*552,z) for s in sides for z in (2296,4354)]
hangers=[(s*627,z) for s in sides for z in (2900,3400)]
shield=[(s*240,z) for s in sides for z in (3380,3520)]
crown=[(s*100,y) for s in sides for y in (-930,-830)]
def circle(r,n,offset=0):
    return [(r*cos(t*2*pi/n+offset),r*sin(t*2*pi/n+offset)) for t in range(n)]
studs=circle(385,6,pi/6)
def remap():
    for m in list(b.data.materials):
        if re.match(r'K\..+\.\d+$',m.name):
            m.user_remap(b.data.materials[m.name[:-4]])
            b.data.materials.remove(m)
remap()
def tag(o,name,label,owner,d=rear,seat=None):
    o.name=name
    hw=seat is not None
    for k,v in dict(instance_id=name,part_id=name.split('__')[0],part_name=label,
        finish='steel' if hw else 'gunmetal',subassembly='thruster-cradle',
        category='hardware' if hw else 'structure',armor=False,provisional=name!=frame,
        motion_group='shin',merge_group='calf_internal',withdrawal=list(d),owner=owner).items():o[k]=v
    if hw:o['seat'],o['axis']=list(seat),list(d)
    assert o.name==name,o.name
    return o
def prism(poly,a,h,bevel=0,T=I,c=(0,0,0),mat=0,top=None):
    n=len(poly)
    vs=[V(c)+T@V((x,y,z)) for p,z in [(poly,a),(top or poly,h)] for x,y in p]
    fs=[list(reversed(range(n))),list(range(n,2*n))]
    fs+=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    m=b.data.meshes.new('casting')
    m.from_pydata(vs,[],fs)
    for k in ['Frame','Steel','Gap']:m.materials.append(b.data.materials['K.'+k])
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bevel:
        bm.normal_update()
        bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle()>.51],offset=bevel,segments=1,affect='EDGES')
    for f in bm.faces:f.material_index=mat
    bm.to_mesh(m)
    bm.free()
    o=b.data.objects.new('stock',m)
    main.objects.link(o)
    return o
def rect(l,r,a,h):return [(l,a),(r,a),(r,h),(l,h)]
def box(l,r,a,h,b,t,k=0,mat=0):return prism(rect(l,r,a,h),b,t,k,mat=mat)
def cyl(c,T,r,a,h,n=24,k=0,mat=0,end=None):
    return prism(circle(r,n),a,h,k,T,c,mat,circle(end,n) if end else None)
def combine(o,p,cut=False):
    mod=o.modifiers.new('machine','BOOLEAN')
    mod.operation='DIFFERENCE' if cut else 'UNION'
    mod.solver='MANIFOLD'
    mod.object=p
    with b.context.temp_override(object=o,active_object=o):
        b.ops.object.modifier_apply(modifier=mod.name)
    b.data.objects.remove(p,do_unlink=True)
    return o
def bore(o,c,T,r,a,h,n=24):
    combine(o,cyl(c,T,r,a,h,n),True)
def holes(o,pts,r,a,h):
    for x,z in pts:bore(o,(x,0,z),Y,r,a,h)
def complete(o,name,label,owner=frame,d=rear):
    m=o.data
    m.name=name
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.001)
    bm.normal_update()
    for e in bm.edges:
        if not e.is_contiguous:print(len(e.link_faces),*[tuple(round(t,3) for t in v.co) for v in e.verts])
    bad=sum(not e.is_contiguous for e in bm.edges)
    seen=set()
    todo=[bm.verts[:][0]]
    while todo:
        v=todo.pop()
        if v in seen:continue
        seen.add(v)
        todo.extend(e.other_vert(v) for e in v.link_edges)
    tris=sum(len(f.verts)-2 for f in bm.faces)
    print(name,tris,'triangles, bad edges',bad,'disconnected vertices',len(bm.verts)-len(seen))
    assert not bad and len(seen)==len(bm.verts)
    for f in bm.faces:f.smooth=True
    for v in bm.verts:v.co/=1000
    bm.to_mesh(m)
    bm.free()
    finish(m)
    if name!=frame:
        main.objects.unlink(o)
        fits.objects.link(o)
    return tag(o,name,label,owner,d)
def casting():
    o=box(-450,450,-945,-766,3350,3550,9)
    for s in sides:
        combine(o,prism([(-950,2220),(-765,2220),(-720,2265),(-720,4375),(-765,4420),(-950,4420)],410*s,572*s,9,X))
        for a,h in [(2700,3060),(3850,4100)]:
            combine(o,prism([(s*x,y) for x,y in [(282,-360),(472,-360),(572,-460),(570,-752),(417,-752),(405,-550),(356,-442),(282,-426)]],a+1,h-1,8))
            combine(o,box(170*s,300*s,-430,-350.5,a,a+360,9))
            sign=1 if a==2700 else -1
            z=h if sign==1 else a
            combine(o,prism([(-732,z-sign*13),(-528,z-sign*13),(-732,z+sign*191)],471*s,529*s,5,X))
        # One shallow recess in the blank outer side, its mouth broken 10 mm.
        def outline(d):
            l,r,a,h,c=-885-d,-765+d,3060-d,3840+d,10
            return [(l+c,a),(r-c,a),(r,a+c),(r,h-c),(r-c,h),(l+c,h),(l,h-c),(l,a+c)]
        for d,D_,a,h in [(0,0,557,563),(0,14,562,576)]:
            combine(o,prism(outline(d),s*a,s*h,0,X,top=outline(D_)),True)
        for z in [2296,4354]:
            # Flared casting merging into the narrow outboard side of the column
            cone=cyl((s*552,0,z),Y,85,901,975,24,4,end=60)
            combine(cone,cyl((s*552,0,z),Y,60,964,1193.5,24,4))
            combine(o,cone)
        for z in [2900,3400]:
            combine(o,prism([(-901,z-100),(-929,z-100),(-1075,z-40),(-1075,z+40),(-929,z+100),(-901,z+100)],s*558,s*654,5,X))
    combine(o,box(-166,166,-971,-789,4404,4460,8))
    for c in centres:
        combine(o,prism(circle(430/cos(pi/8),8,pi/8),-50,50,9,R,c))
        for i in range(4):
            T=R@Matrix.Rotation(pi/4+i*pi/2,3,'Z')
            combine(o,prism([(400,-104),(535,-69),(535,69),(400,104)],-49,49.5,7,T,c))
            for j in sides:
                p=c+T@V((493.38,j*40,0))
                bore(o,p,R,22,40,110)
                combine(o,cyl(p,R,18,36,49.5,24,2,1))
                bore(o,p,R,8,44,55,6)
        bore(o,c,R,320,-120,120,128)
        bore(o,c,R,445,50.01,270,128)
        for x,y in studs:bore(o,c+R@V((x,y,0)),R,12.25,5,65)
    combine(o,box(-240,240,-1080,-600,4460,4600),True)
    for x,y in crown:bore(o,(x,y,0),I,6.25,4430,4470)
    holes(o,feet,19,330,452)
    holes(o,receivers,18.5,1060,1220)
    holes(o,hangers,12.25,1025,1090)
    holes(o,shield,6.25,915,955)
    for f in o.data.polygons:
        x,y,z=f.center
        if (abs(z-4460)<.003 or any(abs(y+t)<.003 for t in [350.5,430,945,1075,1193.5])
            or any(abs((f.center-c).dot(w)-50)<.003 for c in centres)):f.material_index=1
    return complete(o,frame,'Thruster cradle','LG-100-L__001')
def save():
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=os.path.abspath(D+'cradle.blend'),compress=True)
context=list(scene.collection.children)
for col in context:
    if col!=main:scene.collection.children.unlink(col)
cradle=casting()
for col in context:
    if col!=main:scene.collection.children.link(col)
import numpy as np
errors=[]
def vertices(o):
    return np.array([o.matrix_world@v.co for v in o.data.vertices])*1000
def measure(o,c,T,r,a,h=None):
    v=(vertices(o)-np.array(c))@np.array(T)
    rim=v[np.abs(np.linalg.norm(v[:,:2],axis=1)-r)<.01]
    for depth in [a]+([] if h is None else [h]):
        p=rim[np.abs(rim[:,2]-depth)<.5]
        assert len(p)>=8,(o.name,c,r,depth,len(p))
        mid=(p.max(0)+p.min(0))/2
        errors.append(np.linalg.norm(mid-[0,0,depth]))
        print(o.name,'Ø',2*r,'centre',np.round(np.array(c)+np.array(T)@mid,4),'plane',round(mid[2],4))
def lands(o,i,*planes):
    v=vertices(o)
    for depth in planes:
        pts=v[np.abs(v[:,i]-depth)<.5,i]
        assert len(pts)>=3,(o.name,i,depth)
        errors.append(abs(pts.mean()-depth))
        print(o.name,'XYZ'[i],round(pts.mean(),4))
def verify():
    print('max error mm',max(errors))
    assert max(errors)<.5
for pts,r,a,h in [(feet,19,350.5,430),(shield,6.25,945,915),(receivers,18.5,1193.5,1060),(hangers,12.25,1075,1025)]:
    for x,z in pts:measure(cradle,(x,0,z),Y,r,a,h)
for x,y in crown:measure(cradle,(x,y,0),I,6.25,4460,4430)
for c in centres:
    measure(cradle,c,R,320,-50,50)
    for x,y in studs:measure(cradle,c+R@V((x,y,0)),R,12.25,50,5)
lands(cradle,1,-950,-945,-1075,-1193.5,-350.5,-430)
lands(cradle,2,4460)
verify()
if '--frame' in sys.argv:
    save()
    sys.exit(0)
def instance(name,label,mesh,p,d=rear,owner=frame,axis=None):
    o=b.data.objects.new(name,mesh)
    fits.objects.link(o)
    o.location=V(p)/1000
    if axis is not None:
        o.rotation_euler=axis.to_euler()
    return tag(o,name,label,owner,d,o.location if axis is not None else None)
# Join the six kit pieces in washer coordinates.
kit=b.data.collections['Bolt M36']
b.ops.object.select_all(action='DESELECT')
for obj in kit.objects:obj.select_set(True)
bolt=next(o for o in kit.objects if o.name.startswith('Plain shank'))
b.context.view_layer.objects.active=bolt
b.ops.object.join()
bolt.data.transform(Matrix.Translation((0,0,.006)))
finish(bolt.data)
families={'H-36140':bolt.data,'W-36':washer.data}
for src in ['H-24070__005','W-24__045','H-12040__001','W-12__001','H-24090__017']:
    families[src.split('__')[0]]=b.data.objects[src].data
b.data.objects.remove(bolt,do_unlink=True)
b.data.collections.remove(kit)
def stack(owner,p,code,i,j,use,T=Y):
    size=code[:2]
    for part,num,label in [('H-'+code,i,'M'+size+'x'+code[2:].lstrip('0')+' bolt'),('W-'+size,j,'M'+size+' washer')]:
        instance(f'{part}__{num:03}',label+' ('+use+')',families[part],p,T.col[2],owner,T)
for n,(x,z) in zip(feet_numbers,feet):
    stack(frame,(x,-430,z),'36140',n,36+n,'cradle to shin')
def retainer():
    # Revolve the stepped section with integral machined edge breaks.
    profile=[(356,50),(426,50),(430,54),(430,76),(426,80),(361,80),
             (361,109),(357.5,112.5),(313,112.5),(310,109.5),(310,97.5),(356,97.5)]
    n=96
    m=b.data.meshes.new('lip')
    m.from_pydata([(x,y,z) for r,z in profile for x,y in circle(r,n)],[],
        [(j*n+i,j*n+(i+1)%n,((j+1)%len(profile))*n+(i+1)%n,((j+1)%len(profile))*n+i)
            for j in range(len(profile)) for i in range(n)])
    for k in ['Frame','Steel','Gap']:m.materials.append(b.data.materials['K.'+k])
    for f in m.polygons:f.material_index=int(f.index//n in (0,6,7,8,10))
    o=b.data.objects.new('lip',m)
    main.objects.link(o)
    for x,y in studs:bore(o,(x,y,0),I,13,40,90,20)
    return complete(o,'LG-441__001','Engine retaining ring',frame,w)
ring=retainer()
for i,c in enumerate(centres):
    r=ring if not i else instance('LG-441__002',ring['part_name'],ring.data,c,w)
    r.location=c/1000
    r.rotation_euler=R.to_euler()
    b.context.view_layer.update()
    for j,(x,y) in enumerate(studs):
        p=c+R@V((x,y,80))
        stack(r.name,p,'24070',9+i*6+j,61+i*6+j,'engine retaining rings',R)
        measure(r,c+R@V((x,y,0)),R,13,50,80)
    measure(r,c,R,310,97.5,109.5)
    measure(r,c,R,356,50,97.5)
    measure(r,c,R,313,112.5)
plate=prism([(-300,-945),(300,-945),(300,-1000),(285,-1000),(285,-960),(-285,-960),(-285,-1000),(-300,-1000)],3340,3540,3)
combine(plate,prism([(-170,3380),(-155,3365),(155,3365),(170,3380),(170,3500),(155,3515),(-155,3515),(-170,3500)],954,966,3,Y))
holes(plate,shield,7,930,980)
for f in plate.data.polygons:
    if abs(f.center.y+960)<.01:f.material_index=1
complete(plate,'LG-442__001','Thruster bay heat shield')
for i,(x,z) in enumerate(shield):
    stack(plate.name,(x,-960,z),'12040',9+i,13+i,'heat shield')
    measure(plate,(x,0,z),Y,7,945,960)
lands(plate,1,-966,-1000)
rail=box(-27,27,-1121,-1075,2480,3860,4)
for z in (2529,3781):
    combine(rail,prism([(-1114,z),(-1180,z),(-1185,z-5),(-1185,z-25),(-1180,z-30),(-1114,z-30)],-27,27,0,X,mat=1))
    combine(rail,prism([(-1115,z-26),(-1164,z-26),(-1115,z-99)],-12,12,3,X))
holes(rail,[(0,2900),(0,3400)],13,1060,1130)
complete(rail,'LG-444__001','Shroud hanger rail')
rail.location.x=-.627
instance('LG-444__002',rail['part_name'],rail.data,(627,0,0))
b.context.view_layer.update()
for i,(x,z) in enumerate(hangers):
    obj=b.data.objects[f'LG-444__00{1+i//2}']
    stack(obj.name,(x,-1121,z),'24090',29+i,73+i,'shroud hangers')
    measure(obj,(x,0,z),Y,13,1075,1121)
    lands(obj,2,2529,3781)
    lands(obj,1,-1185)
verify()
assert len(main.all_objects)==54
remap()
save()
