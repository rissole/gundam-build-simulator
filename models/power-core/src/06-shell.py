# blender -b --factory-startup -P models/power-core/src/06-shell.py [-- render]
# manifold3d 4.0, installed in work/06-shell/lib for Blender's Python.
import sys, csv, runpy
from pathlib import Path
from math import sin, cos, pi, radians, ceil, sqrt, atan2, degrees
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Vector
sys.dont_write_bytecode = True
home = Path(__file__).resolve().parents[1]
work = home/'work/06-shell'
sys.path.insert(0,str(work/'lib'))
import manifold3d as md
M = md.Manifold
kit = home.parent/'kit'
sys.path.insert(0,str(kit/'src'))
skin = runpy.run_path(str(kit/'src/skin.py'))['skin']
with (home.parents[1]/'design/torso/core/core-components.csv').open() as f:
    parts = {r['part_id']:r for r in csv.DictReader(f)}
coils = [100,-220,-540,-860]
stands = [300,-230,-760]
ribs = [120,-580]
catches = [370,-30,-430,-830]
ends = [-1015,555]
screws = [450,20,-490,-920]
panels = [(203,219.6,320.4,100),(225,-39.6,46.8,110),(231,46.8,133.2,112)]
# Tool coordinates in mm. R maps local Z outward and X clockwise from the rear.
def R(a,y=0,r=0,x=0,spin=0):
    t=radians(a)
    return Matrix.Translation((x*sin(t)+r*cos(t),y,-x*cos(t)+r*sin(t))) @ Matrix.Rotation(radians(90-a),4,'Y') @ Matrix.Rotation(radians(spin),4,'Z')
def T(x=0,y=0,z=0): return Matrix.Translation((x,y,z))
def Z(a): return Matrix.Rotation(radians(a),4,'Z')
def X(a): return Matrix.Rotation(radians(a),4,'X')
I=Matrix.Identity(4)
turn=T(y=-460) @ Z(180)
def place(m,t): return m.transform(np.array(t,dtype=float)[:3])
def join(*ms): return M.batch_boolean(list(ms),md.OpType.Add)
def cut(m,*tools): return M.batch_boolean([m,*tools],md.OpType.Subtract)
def box(x,u,y,v,z,w): return M.cube((u-x,v-y,w-z)).translate((x,y,z))
def poly(p,lo,hi):
    if sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))<0: p=p[::-1]
    return md.CrossSection([np.array(p,dtype=float)]).extrude(hi-lo).translate((0,0,lo))
def xz(p,lo,hi): return poly(p,-hi,-lo).rotate((90,0,0))
def yz(p,lo,hi): return xz(p,-hi,-lo).rotate((0,0,90))
def cyl(d,z,h,n=36,d2=None):
    return M.cylinder(h-z,d/2,(d if d2 is None else d2)/2,n).translate((0,0,z))
def lathe(p,n=36):
    return md.CrossSection([np.array(p,dtype=float)]).revolve(n)
def capsule(length,width,z,h,n=36):
    a=(length-width)/2
    c=cyl(width,z,h,n)
    return M.batch_hull([c.translate((x,0,0)) for x in (-a,a)])
def radial(a,y,d,z,h,x=0): return place(cyl(d,z,h),R(a,y,x=x))
def axial(a,y,r,d,lo,hi): return place(cyl(d,lo,hi,96 if d==16 else 36),R(a,y,r) @ X(-90))
def sector(a,b,profile,knots=()):
    # Sweep a radial/axial section, indexing important mating angles explicitly.
    keys=sorted(set([a,b]+[v for v in knots if a<v<b]))
    angles=[a]
    for u,v in zip(keys,keys[1:]):
        n=ceil((v-u)*96/360)
        angles.extend(u+(v-u)*j/n for j in range(1,n+1))
    p=np.array(profile,dtype=float)
    if sum(x*v-y*u for (x,y),(u,v) in zip(p,np.roll(p,-1,axis=0)))<0: p=p[::-1].copy()
    vs=[(r*cos(radians(t)),y,r*sin(radians(t))) for t in angles for r,y in p]
    n=len(p)
    last=n*(len(angles)-1)
    fs=[]
    for i,j,k in md.triangulate([p]).astype(int):
        fs += [(k,j,i),(last+i,last+j,last+k)]
    for i in range(last):
        j=i+1 if i%n<n-1 else i+1-n
        fs.extend([(i,j,j+n),(i,j+n,i+n)])
    m=M(md.Mesh64(np.array(vs),np.array(fs,dtype=np.uint64)))
    assert m.volume()>0, (a,b,m.status())
    return m
def arc(a,b,lo,hi,y,w,bevel=0,knots=()):
    u,v=y-w/2,y+w/2
    e=bevel
    p=[(lo,u),(hi,u),(hi,v),(lo,v)] if not e else [
        (lo+e,u),(hi-e,u),(hi,u+e),(hi,v-e),(hi-e,v),(lo+e,v),(lo,v-e),(lo,u+e)]
    return sector(a,b,p,knots)
def sink(d,face,end):
    bore,head=(13,24.4) if d==12 else (9,16.4)
    return lathe([(0,face-1),(head/2+1,face-1),(bore/2,face+(head-bore)/2),(bore/2,end),(0,end)])
def rounded(x,u,y,v,z,w,r):
    return M.batch_hull([cyl(2*r,z,w).translate((i,j,0)) for i in (x+r,u-r) for j in (y+r,v-r)])
def seam(a,y,edge):
    return R(a,y,spin=180 if edge==0 else 0)
def seat():
    # Along local X from the joint plane into the panel.
    return join(capsule(64.5,22.4,-1,8).rotate((0,-90,0)).translate((0,0,384.25)).mirror((1,0,0)),
                cyl(8,7,19).rotate((0,90,0)).translate((0,0,366)),
                cyl(10.08,7,23).rotate((0,90,0)).translate((0,0,406)))
def cramp():
    body=capsule(64,22,0,8).rotate((0,90,0)).translate((0,0,384))
    peg=lathe([(0,7),(5,7),(5,20.5),(3.5,22),(0,22)])
    return join(body-sink(8,0,10).rotate((0,90,0)).translate((0,0,366)),
                peg.rotate((0,90,0)).translate((0,0,406)))
def rail(a,side):
    w=20 if side==-1 else 30
    # Positive x points toward the keel on the near rail.
    p=[(0,410),(10,420),(10,435),(w-2,435),(w,437),(w,445),(w-2,447),
       (2-w,447),(-w,445),(-w,437),(2-w,435),(-10,435),(-10,420),(0,420)]
    body=xz([(x*side,r) for x,r in p],-1030,570)
    return place(cut(body,*[cyl(12,405,442).translate((0,y,0)) for y in screws]),R(a))
def bottom_tools():
    for a,s in [(225,-1),(315,1)]:
        # 0.2 normal clearance on the sloped flank.
        yield place(xz([(s*x,r) for x,r in [(-.2,409.8),(.08,409.8),(12.283,422),(-.2,422)]],-1032,572),R(a))
        for y in screws: yield radial(a,y,13,388,424)
    for y in coils:
        yield radial(270,y,12.4,388,398)
        for a in (232,308): yield radial(a,y,12,388,408)
    for y in stands:
        for a in (222.5,317.5):
            for dy in (-30,30): yield radial(a,y+dy,12,388,408)
    yield radial(270,345,30,388,395)
    for x in (-50,50):
        r=sqrt(390**2-x**2)
        yield radial(270,356,12,r-3,r+18,-x)
    yield place(mark(True),R(318.2,160))
def mark(tool=False):
    e=.1 if tool else 0
    plate=arc(318.2-.955-e/8,318.2+.955+e/8,416-e,422 if tool else 420,0,120+2*e,knots=[318.2])
    plate=place(plate,R(318.2).inverted())
    return join(plate,*[cyl(8+2*e,406-2*e,417).translate((0,y,0)) for y in (-45,45)])
def stud_pocket():
    # Looking out, the clockwise sweep goes from +X to +Y. Two swept
    # quadrants have a shallow lead and a square stop against the locked strip.
    slot=capsule(19.6,10.6,388,405)
    barrel=cyl(20,395.9,405,48)
    first=box(-5.12,11,0,11,395,406)
    ramp=yz([(-.1,395.98),(10,397),(10,406),(-.1,406)],-6,11)
    quadrant=barrel ^ first ^ ramp
    return join(slot,quadrant,quadrant.rotate((0,0,180)))
def panel_tools(k):
    side=k==225
    mid=8 if side else 90
    for y in ribs:
        yield radial(mid,y,12.4,388,399)
        for a in (mid-20,mid+20): yield place(stud_pocket(),R(a,y))
    if side:
        for y in stands:
            yield place(lathe([(0,388),(8,388),(8,407),(14,407),(14,423),(0,423)],96),R(-25,y))
        for y in (150,-610): yield radial(42.3,y,12,400,422)
        for y in catches:
            yield arc(40.3,46.5,388,398,y,60,knots=[42.5])
            for s in (-20,20): yield radial(42.5,y+s,8,395,408)
    else:
        for a in (51.3,128.7): yield radial(a,150,12,400,422)
        for y in catches:
            for a in (56.7,123.3):
                yield radial(a,y,14.6,388,409)
                for s in (-22.5,22.5):
                    yield radial(a+(.8 if a<90 else -.8),y+s,8,388,406)
def sheet(k,a,b):
    p=[(390,-1030),(418,-1030),(420,-1028),(420,568),(418,570),(390,570),
       (390,560.1),(398.5,560.1),(398.5,549.9),(390,549.9),
       (390,-1009.9),(398.5,-1009.9),(398.5,-1020.1),(390,-1020.1)]
    knots={203:[225,270,315,317.245,318.2,319.155],225:[-25,-12,8,28,42.3],231:[51.3,70,90,110,128.7]}
    body=sector(a,b,p,knots[k])
    tools=list(bottom_tools() if k==203 else panel_tools(k))
    for i,t in enumerate((a,b)):
        bevel=xz([(-1,417.5),(4,422.5),(-1,422.5)],-1032,572)
        tools.append(place(bevel,seam(t,0,i)))
        for y in ends: tools.append(place(seat(),seam(t,y,i)))
    return cut(body,*tools)
def rim(k,a,b,y):
    p=[(302,-15),(389.77,-15),(389.77,-5),(397.98,-5),(397.98,5),
       (389.77,5),(389.77,15),(302,15),(300,13),(300,-13)]
    body=sector(a,b,[(r,u+y) for r,u in p])
    tools=[place(seat(),seam(t,y,i)) for i,t in enumerate((a,b))]
    if k==204:
        tools += [axial(t,y,360,16,-16,16) for t in (248,292)]
        tools += [axial(t,y,330,22,-16,-2) for t in (225,315)]
    if k==205: tools += [axial(t,y,318,12,-16,1) for t in (235,258,282,305)]
    if k==226:
        tools += [axial(t,y,360,16,-16,16) for t in (-22,22)]
        for u,v in [(-16,-2),(2,16)]:
            d=330/sqrt(2)
            tools.extend([axial(45,y,330,22,u,v),box(d-50,d,y+u,y+v,d-11,d+11)])
    return cut(body,*tools)

def wall():
    body=arc(232,308,270,389.76,72,20,1.5,knots=[243,270,297])
    foot=arc(234,306,378,389.76,90,20,1.5,knots=[270])
    slots=[place(box(-20.2,20.2,60,84,305.8,318.2),R(t)) for t in (243,297)]
    return cut(join(body,foot),*slots,axial(270,0,288,22.4,60,69.5),axial(270,0,288,12,60,85))
def foot(a,b,holes,y=0):
    # Trim the four corners in the tangent planes, keeping the curved seat.
    body=arc(a,b,375,389.76,y,44,knots=[holes])
    cutters=[]
    for i,t in enumerate((a,b)):
        square=box(-1,10,12,23,371,393)
        roundcut=square-cyl(20,370,394).translate((10,12,0))
        for s in (-1,1): cutters.append(place(roundcut.scale((1,s,1)),seam(t,y,i)))
    return cut(body,*cutters,radial(holes,y,13,373,392))
def saddle():
    deck=arc(239,301,302,322,0,124,1.5,knots=[243,250,270,290,297])
    spine=place(box(-10,10,-62,62,320,390),R(270)) ^ arc(267,273,319,389.76,0,126,knots=[270])
    peg=place(lathe([(0,389),(6,389),(6,395.5),(4.5,397),(0,397)]),R(270))
    pieces=[deck,spine,peg,foot(230,241,232),foot(299,310,308)]
    for u,v in [(239,241),(299,301)]: pieces.append(arc(u,v,320,377,0,44))
    for t in (243,297):
        tab=box(-20,20,61,98,306,318)
        slot=yz([(80,305),(89.7,305),(88.3,319),(80,319)],-7.2,7.2)
        for rot in (0,180): pieces.append(place(tab-slot,R(t,spin=rot)))
    tools=[place(box(-9.1,9.1,-20.1,20.1,300,306),R(270)),radial(270,0,8,305,321.5)]
    for t in (250,290):
        tools.extend([radial(t,0,22.4,300,310),radial(t,0,12,309,324)])
    return cut(join(*pieces),*tools)
def wedge():
    return yz([(82,284),(96.5,284),(98,285.5),(98,292),(91,292),
               (86.95,332.5),(85.3,334),(82,334)],-7,7)
def dog():
    body=xz([(-7,292),(7,292),(9,294),(9,306),(-9,306),(-9,294)],-20,20)
    end=yz([(17,291),(21,291),(21,295)],-11,11)
    return cut(body,end,end.mirror((0,1,0)),cyl(14,290,300),cyl(9,299,308))
def button():
    # Local +Z toward the dome. Contact apex is Z=0.
    return lathe([(0,-20),(4.5,-20),(5.56,-19.56),(6,-18.5),(6,-10),(11,-10),
                  (11,-1),(8,-.52),(4,-.13),(0,0)],24)
def upstand(near):
    a,b,h,f=(311,340.4,335,317.5) if near else (199.6,229,205,222.5)
    body=arc(a,b,378,389.76,0,100,1.5,knots=[h,f])
    tools=[place(sink(12,378,392),R(f,y)) for y in (-30,30)]
    for i,t in enumerate((a,b)):
        trim=box(-2,18,32,52,375,393)-cyl(36,374,394).translate((18,32,0))
        for s in (-1,1): tools.append(place(trim.scale((1,s,1)),seam(t,0,i)))
    if near:
        boss=lathe([(0,366),(13.5,366),(15,367.5),(15,380),(0,380)])
        body=join(body,place(boss,R(h)))
        tools.append(radial(h,0,12,364,392))
    else:
        tools.extend([radial(h,0,17,376,392),radial(h,0,26,376,378.3)])
    return cut(body,*tools)
def rib():
    body=arc(-26,26,362,389.76,0,26,1.5,knots=[-20,0,20])
    peg=lathe([(0,389),(6,389),(6,396.5),(4.5,398),(0,398)])
    tools=[]
    for i,t in enumerate((-26,26)):
        tools.append(place(xz([(-2,359),(15,359),(-2,390)],-15,15),seam(t,0,i)))
    for t in (-20,20):
        tools += [radial(t,0,20.6,360,374),place(capsule(19.6,10.6,373,392),R(t))]
    return cut(join(body,place(peg,R(0))),*tools)
def stud():
    # Clip only the ends of the 19 mm disc strip to fit the insertion slot.
    bar=cyl(19,397,403,96) ^ box(-5,5,-11,11,396,404) ^ capsule(19.35,10.27,396,404).rotate((0,0,90))
    pin=lathe([(0,366),(9,366),(10,367),(10,374),(5,374),(5,398),(0,398)],96)
    return join(pin,bar)-cyl(20/sqrt(3),365,372,6)
def layout():
    # Each definition is built once. Instance transforms preserve the handedness of the mesh.
    solids={201:rail(225,-1),202:rail(315,1),206:cramp(),215:wall(),216:saddle(),
            217:dog(),218:button(),219:upstand(False),220:upstand(True),221:mark(),
            222:wedge(),223:stud(),227:rib()}
    poses=[]
    def add(k,t=I,g=100): poses.append((k,t,g))
    add(201)
    add(202)
    add(221,R(318.2,160))
    for k,a,b,g in panels:
        solids[k]=sheet(k,a,b)
        for hand in ([I,turn] if k==225 else [I]):
            add(k,hand,g)
            for j,y in enumerate(ends):
                num={203:204+j,225:226,231:232}[k]
                if num not in solids: solids[num]=rim(num,a,b,y)
                add(num,hand @ T(y=0 if num==205 else y-ends[0]),g)
                for i,t in enumerate((a,b)): add(206,hand @ seam(t,y,i),g)
            if k!=203:
                mid=8 if k==225 else 90
                for y in ribs:
                    add(227,hand @ T(y=y) @ Matrix.Rotation(radians(-mid),4,'Y'),g)
                    for t in (mid-20,mid+20): add(223,hand @ R(t,y),g)
    for y in stands:
        for k in (219,220): add(k,T(y=y))
    for y in coils:
        add(216,T(y=y))
        add(217,R(270,y))
        for s in (1,-1):
            add(215,T(y=y) @ Z(0 if s==1 else 180))
            add(218,T(y=y+59.5*s,z=-288) @ X(90*s))
            for t in (243,297): add(222,R(t,y,spin=0 if s==1 else 180))
        for t in (250,290): add(218,R(t,y,300) @ X(180))
    for t in (70,110): add(218,R(t,555,301.5),115)
    return solids,poses

def build(solids,poses):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    coll=bpy.data.collections.new("06-shell")
    scene.collection.children.link(coll)
    finishes={201:'Frame',202:'Frame',206:'Frame',217:'Chrome',218:'Rubber',219:'Frame',
              220:'Frame',221:'Red',222:'Chrome',223:'Chrome'}
    with bpy.data.libraries.load(str(kit/'kit.blend')) as (src,dst):
        dst.materials=['K.'+m for m in set(finishes.values())|{'Ivory'}]
    meshes={}
    counts={}
    objects=[]
    for k,t,g in poses:
        key=f'PC-{k}'
        row=parts[key]
        counts[k]=counts.get(k,0)+1
        name=f'{key}__{counts[k]:03d}'
        if k not in meshes:
            solid=solids[k].as_original().simplify(.002)
            assert solid.status()==md.Error.NoError and solid.volume()>0,(key,solid.status())
            data=solid.to_mesh64()
            v=np.array(data.vert_properties)[:,:3]
            c=(v.min(axis=0)+v.max(axis=0))/2
            me=bpy.data.meshes.new(key)
            me.from_pydata(((v-c)/1000).tolist(),[],data.tri_verts.tolist())
            # Keep broad planar faces together so the kit masks follow actual edges.
            if k in (215,216,227):
                bm=bmesh.new()
                bm.from_mesh(me)
                bmesh.ops.dissolve_limit(bm,angle_limit=.0001,verts=list(bm.verts),edges=list(bm.edges))
                bm.to_mesh(me)
                bm.free()
            me.materials.append(bpy.data.materials['K.'+finishes.get(k,'Ivory')])
            me.update()
            meshes[k]=me,Vector(c)
        me,c=meshes[k]
        ob=bpy.data.objects.new(name,me)
        coll.objects.link(ob)
        mat=t.copy()
        mat.translation=(t@c)/1000
        ob.matrix_world=mat
        group=f'PC-{g}' if g!=110 else 'PC-110_1' if mat.translation.x>0 else 'PC-110_2'   # near, far: fitted one at a time
        for prop,value in dict(instance_id=name,part_id=row['part_id'],part_name=row['name'],
                               finish=row['finish'],merge_group=group,armor=False,provisional=False).items():
            ob[prop]=value
        if counts[k]==1:
            skin(ob, fine=True)
        objects.append(ob)
    bpy.context.view_layer.update()
    return objects,meshes

def main():
    solids,poses=layout()
    objects,meshes=build(solids,poses)
    print('total',sum(len(me.loop_triangles) for me,c in meshes.values()),len(objects))
    verify(objects,meshes,poses)
    bpy.ops.wm.save_as_mainfile(filepath=str(home/'06-shell.blend'))

def measured(me,c):
    me.calc_loop_triangles()
    v=np.array([tuple(v.co) for v in me.vertices],dtype=float)*1000+np.array(c)
    f=np.array([tuple(t.vertices) for t in me.loop_triangles],dtype=np.uint64)
    return M(md.Mesh64(v,f)),v
def verify(objects,meshes,poses):
    actual={}
    problems=[]
    def test(value,*why):
        if not value: problems.append(why)
    for k,(me,c) in meshes.items():
        m,v=measured(me,c)
        actual[k]=m
        test(m.status()==md.Error.NoError and m.volume()>0 and len(m.decompose())==1,k,'closed',m.status(),len(m.decompose()))
        test(len([p for p in poses if p[0]==k])==int(parts[f'PC-{k}']['qty']),k,'quantity')
        test(k<203 or max(np.hypot(v[:,0],v[:,2]))<=420.001,k,'outer radius',max(np.hypot(v[:,0],v[:,2])))
    world=[place(actual[k],t) for k,t,g in poses]
    limits=[m.bounding_box() for m in world]
    def collision(i,m,j,tag):
        a,b=m.bounding_box(),limits[j]
        if any(a[d]>=b[d+3]-.0003 or b[d]>=a[d+3]-.0003 for d in range(3)): return
        common=m ^ world[j]
        if common.volume()>.0005*common.surface_area()+.001:
            test(False,tag,objects[i].name,objects[j].name,round(common.volume(),3),[round(u,2) for u in common.bounding_box()])
    for i,(k,t,g) in enumerate(poses):
        if k==218: continue
        for j in range(i):
            if poses[j][0]!=218: collision(i,world[i],j,'overlap')
    test(len(meshes)==20 and len(objects)==105,'inventory')
    test(sum(len(me.loop_triangles) for me,c in meshes.values())<=40000,'triangle budget')
    gauge(actual,test)
    motions(poses,actual,world,collision,test)
    print('issues',len(problems))
    for p in problems[:15]: print(p)
    assert not problems
    print("PASS dimensions, counts, closed solids, fit, envelope, panel turn, coil clearance and withdrawals")

def gauge(actual,test):
    # Compare section crossings from the finished triangles against drawing datums.
    def check(k,t,axis,u,v,expected):
        d=[0,0,0]
        d[axis]=1
        d=t.to_3x3() @ Vector(d)
        a=t.translation
        hits=actual[k].ray_cast(a+d*u,a+d*v)
        values=[u+(v-u)*h.distance for h in hits]
        test(all(any(abs(w-q)<=.5 for w in values) for q in expected),k,axis,expected,[round(w,3) for w in values])
    def depth(k,t,*points): check(k,t,2,240,470,points)
    def width(k,t,r,*points): check(k,t @ T(z=r),0,-90,90,points)
    def length(k,t,r,*points): check(k,t @ T(z=r),1,-1200,700,points)
    for k,a,s,w in [(201,225,-1,20),(202,315,1,30)]:
        t=R(a,-100)
        width(k,t,440,-w,w)
        width(k,t,428,-10,10)
        width(k,t,415,0,s*5)
        depth(k,t @ T(x=1*s),411,447)
        length(k,R(a,x=8),440,-1030,570)
        for y in screws:
            depth(k,R(a,y),442)
            width(k,R(a,y),430,-6,6)
            width(203,R(a,y),402,-6.5,6.5)
        width(203,t,415,-.2*s,5.283*s)
    for k,a,b,g in panels:
        mid=(a+b)/2
        depth(k,R(mid,-350),390,420)
        length(k,R(mid),405,-1030,570)
        for y in ends:
            length(k,R(mid),394,y-5.1,y+5.1)
            depth(k,R(mid,y),398.5)
            for i,t in enumerate((a,b)):
                width(k,seam(t,y,i),406,23)
                width(k,seam(t,y,i),410.5,23)
                width(k,seam(t,y,i),400,8)
        for i,t in enumerate((a,b)):
            width(k,seam(t,-490,i),404,0)
        if k==203: continue
        m=8 if k==225 else 90
        for y in ribs:
            depth(k,R(m,y),399)
            width(k,R(m,y),395,-6.2,6.2)
            for t in (m-20,m+20):
                depth(k,R(t,y),405)
                width(k,R(t,y),392,-9.8,9.8)
                length(k,R(t),392,y-5.3,y+5.3)
                length(k,R(t),401,y-10,y+10)
    for k,a,b,y in [(204,219.6,320.4,-1015),(205,219.6,320.4,555),
                    (226,-39.6,46.8,-1015),(232,46.8,133.2,-1015)]:
        t=(a+b)/2
        length(k,R(t),350,y-15,y+15)
        length(k,R(t),394,y-5,y+5)
        depth(k,R(t,y),300,398)
        depth(k,R(t,y+8),390)
        for i,r in enumerate((a,b)):
            width(k,seam(r,y,i),366,19)
            width(k,seam(r,y,i),375,8)
    for k,angles in [(204,[248,292]),(226,[-22,22])]:
        for a in angles: width(k,R(a,-1015),360,-8,8)
    for a in (225,315): length(204,R(a),330,-1017)
    length(226,R(45),330,-1017,-1013)
    for a in (235,258,282,305): length(205,R(a),318,556)
    depth(206,T(x=4,y=1),352,416)
    width(206,I,376,8)
    width(206,I,406,22)
    length(206,T(x=3),382,-11,11)
    length(206,T(x=14),406,-5,5)
    length(206,T(x=6),366,-4,4)
    length(206,T(x=.1),366,-8.1,8.1)
    for y in coils:
        for t in (232,308): depth(203,R(t,y),408)
        depth(203,R(270,y),398)
    depth(203,R(270,345),395)
    width(203,R(270,345),393,-15,15)
    for x in (-50,50): depth(203,R(270,356,x=x),sqrt(390**2-50**2)+18)
    for y in stands:
        for t in (222.5,317.5):
            for s in (-30,30): depth(203,R(t,y+s),408)
        depth(225,R(-25,y,x=11),407)
        width(225,R(-25,y),414,-14,14)
        width(225,R(-25,y),399,-8,8)
    length(221,I,418,-60,60)
    width(221,I,418,-7,7)
    depth(221,I,416,420)
    depth(203,R(318.2,160),416)
    for s in (-45,45):
        depth(221,T(y=s),406)
        width(221,T(y=s),411,-4,4)
        depth(203,R(318.2,160+s),406)
    for k,a,h in [(219,205,222.5),(220,335,317.5)]:
        depth(k,R(h),378,390)
        length(k,R(h),387,-50,50)
        width(k,R(a),384,*((-8.5,8.5) if k==219 else (-6,6)))
        for s in (-30,30):
            width(k,R(h,s),385,-6.5,6.5)
            width(k,R(h,s),378.15,-12.05,12.05)
    depth(219,R(205,x=11),378.3)
    depth(220,R(335,x=10),366)
    width(220,R(335),371,-15,15)
    for a in (243,297):
        width(215,R(a,72),312,-20.2,20.2)
        depth(215,R(a,72),270,305.8,318.2,390)
        for s in (-1,1):
            width(216,R(a,s*72),312,-20,20)
            depth(216,R(a,s*72),306,318)
            length(216,R(a),307,s*80,s*89.5,s*98)
            length(216,R(a),317,s*80,s*88.5,s*98)
            width(216,R(a,s*85),312,-7.2,7.2)
    length(215,R(270),352,62,82)
    depth(215,R(270,92),378,390)
    width(215,R(270,64),288,-11.2,11.2)
    width(215,R(270,74),288,-6,6)
    length(215,R(270,x=8),288,69.5)
    depth(216,R(260),302,322)
    length(216,R(260),311,-62,62)
    depth(216,R(270),321.5,397)
    width(216,R(270),395,-6,6)
    width(216,R(270),340,-10,10)
    width(216,R(270),304,-9.1,9.1)
    length(216,R(270),304,-20.1,20.1)
    depth(216,R(270,x=6),306)
    for a in (250,290):
        depth(216,R(a,x=8),310)
        width(216,R(a),305,-11.2,11.2)
        width(216,R(a),315,-6,6)
    for a in (232,308):
        width(216,R(a),380,-6.5,6.5)
        depth(216,R(a,x=8),375,390)
        length(216,R(a,x=(-8 if a==232 else 8)),380,-22,22)
    depth(222,T(y=83),284,334)
    width(222,T(y=85),310,-7,7)
    length(222,I,286,82,98)
    length(222,I,300,82,90.2)
    length(222,I,330,82,87.2)
    depth(217,T(y=12),292,306)
    width(217,I,296,-9,-7,7,9)
    length(217,I,302,-20,-4.5,4.5,20)
    depth(217,T(x=6),300)
    check(218,I,2,-25,5,[-20,0])
    check(218,T(x=8),2,-25,5,[-10])
    width(218,I,-6,-11,11)
    width(218,I,-15,-6,6)
    for y in catches:
        length(225,R(42.5),395,y-30,y+30)
        depth(225,R(42.5,y),398)
        for s in (-20,20): depth(225,R(42.5,y+s),408)
        for a in (56.7,123.3):
            depth(231,R(a,y),409)
            width(231,R(a,y),402,-7.3,7.3)
            for s in (-22.5,22.5): depth(231,R(a+(.8 if a<90 else -.8),y+s),406)
    for y in (150,-610): depth(225,R(42.3,y),400)
    for a in (51.3,128.7): depth(231,R(a,150),400)
    depth(227,R(0),362,398)
    length(227,R(0),380,-13,13)
    width(227,R(0),395,-6,6)
    for a in (-20,20):
        width(227,R(a),370,-10.3,10.3)
        width(227,R(a),383,-9.8,9.8)
        length(227,R(a),383,-5.3,5.3)
        depth(227,R(a,y=8),374)
    depth(223,T(x=7),366,374)
    depth(223,T(y=8),397,403)
    depth(223,I,372)
    length(223,I,370,-10,-5,5,10)
    width(223,I,390,-5,5)
    width(223,I,400,-5,5)
    length(223,I,400,-9.5,9.5)

def motions(poses,actual,world,collision,test):
    def indices(*keys): return [i for i,(k,t,g) in enumerate(poses) if k in keys]
    def sweep(i,transforms,targets,tag):
        for t in transforms:
            m=place(actual[poses[i][0]],t)
            for j in targets:
                if i!=j: collision(i,m,j,tag)
    # A half turn interchanges the two ends and maps each counterbore to
    # the far bracket at the opposite station. Both poses must recover the skin.
    side,far=indices(225)
    test(max(abs(a-b) for a,b in zip(place(world[far],turn).bounding_box(),
                                    world[side].bounding_box()))<.001,'turned outline')
    for y in stands:
        t=R(205,y)
        for m,r,diam in [(world[far],401,16),(world[indices(219)[stands.index(y)]],385,17)]:
            hits=m.ray_cast(t@Vector((-20,0,r)),t@Vector((20,0,r)))
            test(len(hits)==2 and all(abs(h.distance*40-20-x)<.5 for h,x in zip(hits,(-diam/2,diam/2))),'turned bore',y)
    lifts=[.05,.5,1,2,3,5,7,9,11,13,15,20,30,60,120,200,300]
    for i in indices(203,204,205,216):
        k,t,_=poses[i]
        targets=indices(201,202) if k==203 else indices(201,202,203)
        sweep(i,[T(z=d)@t for d in lifts],targets,'vertical')
    for y in coils:
        coil=place((cyl(600,-60,60,96)-cyl(380,-61,61,96)),T(y=y)@X(90))
        for i in indices(215):
            l=world[i].bounding_box()
            gap=max(l[1]-y-60,y-60-l[4])
            if gap<5:
                test(abs(gap-2)<.01 and (world[i]^coil).volume()<.01,'coil gap',gap)
        i=indices(217)[coils.index(y)]
        test(abs(world[i].bounding_box()[5]+292)<.01,'dog height',y)
    for i in indices(222):
        k,t,g=poses[i]
        sweep(i,[t @ T(z=-d) for d in (.1,1,3,5,8,12,16,20,24,28,32,40,52)],
              indices(215,216,217,222),'wedge')
    for i in indices(215):
        k,t,g=poses[i]
        sweep(i,[t @ T(y=d) for d in (.1,1,4,8,12,16,20,24,28,32,36,36.5)],
              indices(203,204,205,215,216,217,219,220),'slide')
    for i in indices(223):
        k,t,g=poses[i]
        targets=indices(225,227,231)
        sweep(i,[t @ Z(-d) for d in range(2,91,2)],targets,'unlock')
        sweep(i,[t @ Z(-90) @ T(z=-d) for d in range(1,46,2)],targets,'withdraw')
        stop=place(actual[k],t@Z(4))
        test(any((stop^world[j]).volume()>1 for j in indices(225,231)),'missing stop',i)
def evidence(which):
    Studio=runpy.run_path(str(home/'src/studio.py'))['Studio']
    scene=bpy.context.scene
    studio=Studio(scene,work,samples=8)
    objects=list(bpy.data.collections['06-shell'].objects)
    original={o:o.matrix_world.copy() for o in objects}
    def view(name,size,eye,arrange,**framing):
        if which!='all' and name!=which: return
        visible=[]
        for o in objects:
            k=int(o['part_id'][3:])
            n=int(o.name[-3:])
            g=int(o['merge_group'][3:6])
            p=original[o].translation
            offset=arrange(k,n,g,p)
            o.hide_render=offset is None
            if offset is not None:
                o.matrix_world=T(*offset) @ original[o]
                visible.append(o)
        bpy.context.view_layer.update()
        studio.view(name,size,eye,visible,**framing)
        print('tile',name,studio.tiles[name],flush=True)
    stay=(0,0,0)
    def open_drum(k,n,g,p):
        if g==112: return (0,0,.39)
        if g==110 and p.x>0: return (.65,.04,.025)
        return stay
    def cradle(k,n,g,p):
        if k not in (215,216,217,218,222) or abs(p.y-.1)>.11: return
        if k==222 and p.y<.1: return (-p.x*.20,0,-p.z*.20)
        if p.y<.05 and k in (215,218): return (0,-.085,0)
        return stay
    def joint(k,n,g,p):
        if k in (203,204) or (k==206 and n==2): return stay
    def exploded(k,n,g,p):
        sign=1 if p.x>0 else -1
        end=1 if p.y>-.23 else -1
        if k in (201,202): return (.06*sign,0,-.16)
        if k==221: return (.09,0,-.06)
        if k==203: return stay
        if k in (204,205): return (0,end*.25,0)
        if k in (219,220): return (.1*sign,0,.13)
        if k in (215,216,217,222) or (k==218 and g==100):
            y=min((.1,-.22,-.54,-.86),key=lambda v:abs(v-p.y))
            return ((-p.x*.29 if k==222 else 0),
                    (p.y-y)*.46,.46+{216:-.16,217:.2,222:.15,218:.05}.get(k,0))
        if g==115: return (0,.36,.29)
        if g==110:
            shift={225:1.05,226:1.05,206:1.05,227:.79,223:.62}[k]
            return ((shift+.95)*sign,sign*.8+end*(.34 if k==226 else .16 if k==206 else 0),.12)
        if g==112:
            return (0,end*(.24 if k==232 else .11 if k==206 else 0),
                    .64 if k==227 else .55 if k==223 else .83)
        return (0,.105*end,0)
    view('together',(790,500),(1.15,-1,.63),lambda *args:stay)
    view('open',(800,500),(1.15,-1,.68),open_drum)
    view('cradle',(940,470),(.46,-1,1.42),cradle)
    view('joint',(650,470),(.55,-.65,1),joint,target=(.295,-1.009,-.245),scale=.155)
    view('apart',(1600,600),(.72,-1,.62),exploded)
    if which in ('all','board'):
        places=[('together',0,0),('open',800,0),('cradle',0,510),('joint',950,510),('apart',0,990)]
        for name,x,y in places: studio.tiles.setdefault(name,work/(name+'.png'))
        studio.board(home/'output/06-shell.png',places,(1600,1590))
if __name__=='__main__':
    if '--' in sys.argv and sys.argv[-1] in ('all','together','open','cradle','joint','apart','board'):
        evidence(sys.argv[-1])
    else:
        main()
