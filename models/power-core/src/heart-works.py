"""Run from the repository root with blender -b -t 8 -P models/power-core/src/heart-works.py
Pass -- evidence to render the five views from the saved file instead.
"""
import csv
import sys
from pathlib import Path
from math import cos, sin, pi, radians, atan2, hypot, degrees, acos
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path('models/kit/src').resolve()))
from skin import skin, material

root = Path('models/power-core').resolve()
work = root / 'work/heart-works'
work.mkdir(exist_ok=True, parents=True)
blend = root / 'heart-works.blend'
rows = {int(r['part_id'][3:]): r for r in csv.DictReader(open('design/torso/core/core-components.csv'))
        if r['part_id'].startswith('PC-') and r['part_id'][3:].isdigit() and r['merge_group']=='PC-140'}
posts = (30,150,270)
gaps = (90,210,330)
D = bpy.data
tau = 2*pi

def materials():
    with D.libraries.load(str(Path('models/kit/kit.blend').resolve())) as (src,dst):
        dst.materials=['K.'+k for k in ('Chrome','Red','Ivory','Frame')]
    material('K.Copper')
    material('K.CoreGlow')

def polar(r,deg):
    return (r*cos(radians(deg)),r*sin(radians(deg)))

def circle(r,n,center=(0,0)):
    return [(center[0]+r*cos(tau*i/n),center[1]+r*sin(tau*i/n)) for i in range(n)]

class Shape:
    def __init__(self):
        self.v=[]
        self.f=[]

    def loop(self,points):
        start=len(self.v)
        self.v.extend(points)
        return list(range(start,len(self.v)))

    def band(self,a,b):
        for j in range(len(a)):
            self.f.append((a[j-1],a[j],b[j],b[j-1]))

    def loft(self,loops,closed=False):
        for a,b in zip(loops,loops[1:]): self.band(a,b)
        if closed:self.band(loops[-1],loops[0])
        else:self.f.extend([loops[0],loops[-1]])

    def flat(self,y,points):
        return self.loop((x,y,z) for x,z in points)

    def turn(self,profile,n=24,hollow=False):
        self.loft([self.flat(y,circle(r,n)) for y,r in profile],hollow)
        return self

    def cap(self,loops):
        ids=sum(loops,[])
        polys=[[Vector((self.v[i][0],self.v[i][2])) for i in loop] for loop in loops]
        self.f.extend(tuple(ids[i] for i in t) for t in tessellate_polygon(polys))

    def plate(self,y,end,ri,ro,bore,centers,radius,window=None):
        # Each through-cut has a separate turned land on each face.
        boundaries=[[],[]]
        def wall(path,bevel):
            a,b,c,d=[self.flat(h,path(offset)) for h,offset in
                     [(y,bevel),(y+bevel,0),(end-bevel,0),(end,bevel)]]
            self.band(a,b);self.band(b,c);self.band(c,d)
            boundaries[0].append(a);boundaries[1].append(d)
        wall(lambda k:circle(ro-k,64),1)
        wall(lambda k:circle(ri+k,64)[::-1],1)
        for ang in centers:
            wall(lambda k:circle(bore+k,24,polar(radius,ang))[::-1],.75)
        if window:
            def sector(k):
                pts=[]
                for rad,direction in [(window[0]-k,1),(window[1]+k,-1)]:
                    half=32+degrees(k/rad)
                    pts.extend(polar(rad,ang+direction*half*(i/6-1)) for i in range(13))
                return pts
            for ang in gaps:wall(sector,1)
        for loops in boundaries:self.cap(loops)
        return self

    def object(self):
        m=D.meshes.new('blank')
        m.from_pydata(self.v,[],self.f)
        bm=bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(m);bm.free();m.update()
        o=D.objects.new('blank',m)
        collection.objects.link(o)
        return o

def boolean(o,tool,op='DIFFERENCE'):
    bpy.context.view_layer.objects.active=o
    mod=o.modifiers.new('Machine','BOOLEAN')
    mod.object=tool
    mod.operation=op
    mod.solver='EXACT'
    bpy.ops.object.modifier_apply(modifier=mod.name)
    D.objects.remove(tool,do_unlink=True)
    return o

# Sliding bores have 0.02 mm radial running clearance.
def carrier():
    frame=Shape().plate(-775,-763,104,135,6.5,gaps,118).plate(-710,-690,30.02,100,8.02,posts,80,(42,94))
    legs=Shape()
    for angle in posts:
        def leg(k):
            return [polar(r,angle+sign*(9-degrees(k/r))*(i/2-1))
                    for r,sign in [(90+k,1),(112-k,-1)] for i in range(5)]
        legs.loft([legs.flat(y,leg(k)) for y,k in [(-763,1),(-762,0),(-711,0),(-710,1)]])
    return boolean(frame.object(),legs.object(),'UNION')

def arc(y,r,ry,rr,start,end,count):
    return [(y+ry*sin(t),r+rr*cos(t)) for t in
            (radians(start+(end-start)*i/count) for i in range(count+1))]

def spring(start,end,turns,radius,wire):
    # Close the pitch for the last quarter turn and grind the two bearing faces.
    s=Shape()
    loops=[]
    grind=wire*.32
    for i in range(turns*24+1):
        t=i*tau/24
        u=max(0,min(1,(i-6)/(24*turns-12)))
        y=start+wire-grind+u*(end-start-2*(wire-grind))
        pts=[]
        for j in range(8):
            r=radius+wire*cos(j*pi/4)
            h=min(end,max(start,y+wire*sin(j*pi/4)))
            pts.append((r*cos(t),h,r*sin(t)))
        loops.append(s.loop(pts))
    s.loft(loops)
    return s

def nut():
    # Clip each of the six corners, leaving 24 across the major flats.
    s=Shape()
    def hexagon(size):
        return [(size*cos(a)-v*sin(a),size*sin(a)+v*cos(a))
                for k in range(6) for a in [k*pi/3] for v in (-size/3**.5+.85, size/3**.5-.85)]
    outer=[s.flat(y,hexagon(r)) for y,r in [(-20,11),(-19,12),(-7,12),(-6,11)]]
    inner=[s.flat(y,circle(r,24)[::-1]) for y,r in [(-20,9),(-19,8.02),(-7,8.02),(-6,9)]]
    for seq in [outer,inner]:
        for a,b in zip(seq,seq[1:]):s.band(a,b)
    for i in [0,-1]:s.cap([outer[i],inner[i]])
    return s

def sleeve():
    s=Shape().turn([(5,9),(5,12),(6,13),(34,13),(35,12),(35,8.6),(34.4,8.02),(5.6,8.02)],24,True)
    slots=Shape()
    for i in range(6):
        a=(i+.5)*pi/3
        rect=[(r*cos(a)-x*sin(a),r*sin(a)+x*cos(a)) for r,x in [(6,-1),(15,-1),(15,1),(6,1)]]
        slots.loft([slots.flat(y,rect) for y in (13,37)])
    return boolean(s.object(),slots.object())

def flask():
    profile=[(35,13),(36,14),(54,14),(55,13),(55,12),(86,12)]
    profile+=arc(94,17,8,8,-90,0,4)+arc(168,0,12,25,0,90,8)[:-1]
    profile.append((180,1.5))
    cutters=Shape()
    # The dome meets the two grip planes at sin(theta)=.6.
    for k in (-1,1):
        rect=[(k*x,z) for x,z in [(20,-30),(32,-30),(32,30),(20,30)]]
        cutters.loft([cutters.flat(y,rect) for y in (163.2,182)])
    return boolean(Shape().turn(profile,32).object(),cutters.object())

def build():
    def put(n,mat,shape,mid,positions=None):
        row=rows[n]
        obj=shape.object() if isinstance(shape,Shape) else shape
        mesh=obj.data
        mesh.name=row['part_id']+' '+row['name']
        mesh.transform(Matrix.Scale(.001,4) @ Matrix.Translation((0,-mid,0)))
        mesh.materials.clear()
        mesh.materials.append(D.materials['K.'+mat])
        for i,(r,a,y) in enumerate(positions or [(0,0,mid)],1):
            if i==1:
                o=obj
                skin(o, fine=True)
            else:
                o=D.objects.new('copy',mesh)
                collection.objects.link(o)
            o.name=row['part_id']+'__%03d'%i
            x,z=polar(r,a)
            o.location=(x*.001,y*.001,z*.001)
            for key,value in dict(instance_id=o.name,part_id=row['part_id'],part_name=row['name'],
                    finish=row['finish'],merge_group=row['merge_group'],motion_group='heart',
                    armor=False,provisional=False).items():o[key]=value
            objects[n,i]=o
    def onposts(*ys):
        return [(80,a,y) for y in ys for a in posts]

    put(402,'Copper',carrier(),-732.5)
    rear=[(-710,29),(-709,30),(-690,30),(-690,59),(-689,60),(-677,60),(-676,59),(-676,34)]
    rear+=arc(-605,29,5,5,0,90,4)+[(-600,14),(-601,13.02),(-645,13.02)]
    put(403,'Chrome',Shape().turn(rear,64),-655)
    capsule=arc(-632,0,13,13,-90,0,6)[1:]+[(-623,13),(-622,11),(-620,11),(-619,13)]
    capsule+=arc(-610,0,13,13,0,90,6)[:-1]
    capsule[0]=(-645,1);capsule[-1]=(-597,1)
    put(404,'Red',Shape().turn(capsule,32),-621)
    put(405,'Frame',Shape().turn([(-2,35),(-2,45),(-1,46),(1,46),(2,45),(2,35),(1,34.02),(-1,34.02)],64,True),
        0,[(0,0,-674),(0,0,-68)])
    put(406,'Copper',Shape().turn([(-710,6),(-708,8),(38,8),(40,6)]),-335,onposts(-335))
    ceramic=[(-70,9.5),(-70,13),(-69,14)]
    for y in (-48,-24,0,24,48):
        ceramic.extend([(y-2.5,14),(y-1,12.5),(y+1,12.5),(y+2.5,14)])
    ceramic.extend([(69,14),(70,13),(70,9.5),(69,8.5),(-69,8.5)])
    put(407,'Ivory',Shape().turn(ceramic,24,True),0,onposts(-620,-460,-300,-140))
    put(408,'Frame',Shape().plate(-10,10,48,130,9,posts,80),0,[(0,0,-540),(0,0,-220)])
    put(409,'Chrome',Shape().plate(-390,-370,45.5,100,9,posts,80,(56,92)),-380)
    put(410,'Ivory',Shape().plate(-70,-50,48,100,9,posts,80),-60)
    put(411,'Chrome',spring(-50,-20,5,11.75,2),-35,onposts(-35))
    put(412,'Chrome',nut(),-13,onposts(-13))
    put(413,'CoreGlow',Shape().turn([(-672,36),(-672,45),(-70,45),(-70,36)],64,True),-371)
    front=arc(-135,29,5,5,-90,0,4)+[(-66,34),(-66,45),(-65,46),(-53,46),(-52,45),(-52,11),(-11,11),(-10,10)]
    put(414,'Chrome',Shape().turn(front,64),-75)
    put(417,'Copper',spring(-52,5,6,15.25,2.5),-23.5)
    put(418,'Copper',sleeve(),20,onposts(20))
    put(430,'Chrome',flask(),107.5,[(118,30,107.5)])
    pillar=[(39,7),(40,8),(55,8),(55,12),(56,13)]
    for y in (75,215):pillar.extend([(y-1.5,13),(y-1,11),(y+1,11),(y+1.5,13)])
    pillar.extend([(234,13),(235,12),(235,7),(234,6),(218,6)])
    put(431,'Copper',Shape().turn(pillar),137,[(110,a,137) for a in gaps])
    bpy.context.view_layer.update()


# All dimensions and contact tests below are in mm, measured after finishing.
import numpy as np

def require(test,*info):
    if not test:raise AssertionError('FAIL '+' '.join(map(str,info)))

def xyz(o):
    return np.array([tuple(v.co) for v in o.data.vertices])*1000

def close(a,b):
    return abs(a-b)<.5

def dimensions(n,p):
    x,y,z=p.T
    r=np.hypot(x,z)
    def station(a,b,count=1,d=r,tol=.04):
        mask=(abs(y-a)<tol)&(abs(d-b)<tol)
        require(mask.sum()>=count,n,'station',a,b,mask.sum(),count)
        return mask
    def lands(*pairs):
        for a,b in pairs:station(a,b)
    def holes(angles,offset,bore,lo,hi):
        for a in angles:
            u,v=polar(offset,a)
            d=np.hypot(x-u,z-v)
            for h in [lo+.75,hi-.75]:station(h,bore,24,d)
            require(d[(y>=lo-.01)&(y<=hi+.01)].min()>bore-.02,n,a,'bore')
    def windows(r1,r2,lo,hi):
        for a in gaps:
            angles=(np.degrees(np.arctan2(z,x))-a+180)%360-180
            for h in [lo+1,hi-1]:
                for rad in (r1,r2):
                    t=angles[station(h,rad)&(abs(angles)<34)]
                    require(len(t)==13 and close(t.min(),-32) and close(t.max(),32),n,a,'window')
    if n==402:
        lands((-774,104),(-764,135),(-709,30),(-691,100))
        holes(gaps,118,6.5,-775,-763)
        holes(posts,80,8,-710,-690)
        windows(42,94,-710,-690)
        for a in posts:
            angles=(np.degrees(np.arctan2(z,x))-a+180)%360-180
            for rad in (90,112):
                for h in (-762,-711):
                    t=angles[station(h,rad)&(abs(angles)<10)]
                    require(close(t.min(),-9) and close(t.max(),9),n,'leg',a)
    elif n==403:
        lands((-709,30),(-690,30),(-690,59),(-689,60),(-677,60),(-676,59),
              (-676,34),(-605,34),(-600,29),(-601,13),(-645,13))
    elif n==404:
        lands((-645,1),(-632,13),(-622,11),(-620,11),(-610,13),(-597,1))
    elif n==405:lands((-675,34),(-673,46))
    elif n==406:lands((-710,6),(-708,8),(38,8),(40,6))
    elif n==407:
        lands((-689,8.5),(-551,14))
        for a in range(-668,-571,24):lands((a-2.5,14),(a-1,12.5),(a+1,12.5),(a+2.5,14))
    elif n in (408,409,410):
        lo={408:-550,409:-390,410:-70}[n]
        holes(posts,80,9,lo,lo+20)
        lands((lo+1,45.5 if n==409 else 48),(lo+19,130 if n==408 else 100))
        if n==409:windows(56,92,lo,lo+20)
    elif n in (411,417):
        turns,wire,ri,ro=(5,4,9.5,14) if n==411 else (6,5,12.5,18)
        centers=p.reshape(-1,8,3).mean(1)
        angle=np.unwrap(np.arctan2(centers[:,2],centers[:,0]))
        require(abs(angle[-1]-angle[0]-turns*tau)<.001 and close(r.min(),ri) and close(r.max(),ro)
                and np.allclose(np.ptp(r.reshape(-1,8),axis=1),wire,atol=.01),n,'coil')
        require(min((abs(y-h)<.01).sum() for h in [y.min(),y.max()])>=18,n,'spring seats')
    elif n==412:
        for k in range(6):
            u,v=polar(1,k*60)
            require(close(max(x*u+z*v),12),n,'flats')
        station(-19,8,24)
    elif n==413:
        for h in (-672,-70):
            for rad in (36,45):station(h,rad,64)
    elif n==414:
        lands((-140,29),(-135,34),(-66,34),(-66,45),(-65,46),(-53,46),(-52,45),(-52,11),(-11,11))
    elif n==418:
        lands((6,13),(34.4,8))
        for a in range(30,360,60):
            u,v=polar(1,a)
            for side in (-1,1):
                mask=(abs(z*u-x*v-side)<.01)&(x*u+z*v>7)
                require(mask.any() and close(y[mask].min(),13) and close(y[mask].max(),35),n,'slot',a)
    elif n==430:
        lands((36,14),(54,14),(55,12),(86,12),(86,17),(94,25),(168,25),(180,1.5))
        for sign in (-1,1):
            t=y[abs(x-20*sign)<.01]
            require(close(t.min(),163.2) and close(t.max()-t.min(),12),n,'grip')
    elif n==431:
        lands((40,8),(55,8),(56,13),(234,13),(234,6),(218,6))
        for h in (75,215):lands((h-1,11),(h+1,11))

# Enclose each solid in concentric polygonal shells on either side of each
# shoulder. Matching gauges preserve line-to-line fits even on faceted bores.
def bounds(n,o,p):
    faces=o.data.polygons

    # Each band is bounded by the non-axial walls. Ignore end caps.
    parts={402:[-763,-710],403:[-690,-676,-645],414:[-66,-52],431:[55]}.get(n,[])
    limits=[p[:,1].min()]+parts+[p[:,1].max()]
    bands=[]
    for lo,hi in zip(limits,limits[1:]):
        walls=[]
        for f in faces:
            ids=list(f.vertices)
            yy=p[ids,1]
            if yy.max()>lo+.001 and yy.min()<hi-.001 and np.ptp(yy)>.001:
                walls.append(ids)
        q=p[:,[0,2]]
        used=np.unique(sum(walls,[]))
        outer=np.linalg.norm(q[used],axis=1).max()
        bore=(n in (402,405,407,408,409,410,411,412,413,417,418) or (n==403 and lo==-645))
        gauges={}
        for sides in (24,64):
            angles=(np.arange(sides)+.5)*tau/sides
            normals=np.array([np.cos(angles),np.sin(angles)])/cos(pi/sides)
            dots=q@normals
            # One separating plane per wall must certify its whole polygon.
            inside=min(np.min(dots[ids],axis=0).max() for ids in walls) if bore else 0.
            gauges[sides]=(inside,dots[used].max())
        openings=[]
        if n in (402,408,409,410) and lo>=-710.001:
            for a in posts:
                center=np.array(polar(80,a))
                angles=(np.arange(24)+.5)*tau/24
                dots=(q-center)@np.array([np.cos(angles),np.sin(angles)])/cos(pi/24)
                inner=min(np.min(dots[ids],axis=0).max() for ids in walls)
                openings.append((center,inner))
        bands.append((lo,hi,outer,gauges,openings))
    return bands

def separated(a,b,ca,cb):
    _,_,ra,ga,ha=a
    _,_,rb,gb,hb=b
    d=np.linalg.norm(ca-cb)
    if d+.001>=ra+rb:return True
    if d<.001:
        return any(ga[k][1]<=gb[k][0]+.001 or gb[k][1]<=ga[k][0]+.001 for k in ga)
    for holes,other,delta in [(ha,gb,cb-ca),(hb,ga,ca-cb)]:
        for center,hole in holes:
            if np.linalg.norm(center-delta)<.001 and other[24][1]<=hole+.001:return True
    return False

def check():
    layout={
        402:[(-775,-690)],403:[(-710,-600)],404:[(-645,-597)],405:[(-676,-672),(-70,-66)],
        406:[(-710,40)]*3,407:[(y,y+140) for y in (-690,-530,-370,-210) for _ in posts],
        408:[(-550,-530),(-230,-210)],409:[(-390,-370)],410:[(-70,-50)],411:[(-50,-20)]*3,
        412:[(-20,-6)]*3,413:[(-672,-70)],414:[(-140,-10)],417:[(-52,5)],418:[(5,35)]*3,
        430:[(35,180)],431:[(39,235)]*3}
    require(len(collection.all_objects)==len(objects)==40 and len(layout)==17,'count')
    total=0
    shells={};centers={};extents={}
    for n,positions in layout.items():
        require(len(positions)==int(rows[n]['qty']),n,'CSV qty')
        original=objects[n,1].data
        total+=len(original.loop_triangles)
        bm=bmesh.new();bm.from_mesh(original)
        require(all(e.is_manifold and e.is_contiguous for e in bm.edges)
                and all(v.is_manifold for v in bm.verts) and bm.calc_volume(signed=True)>0,n,'solid')
        seen=set()
        todo=[next(iter(bm.verts))]
        while todo:
            v=todo.pop()
            if v not in seen:
                seen.add(v)
                todo.extend(e.other_vert(v) for e in v.link_edges)
        require(len(seen)==len(bm.verts),n,'disconnected')
        bm.free()
        for i,(lo,hi) in enumerate(positions,1):
            key=(n,i)
            o=objects[key]
            require(o.data==original and not o.parent and o.name==o['instance_id'],o.name,'instance')
            p=xyz(o)
            c=np.array(o.location)*1000
            p[:,1]+=c[1]
            bottom,top=p[:,1].min(),p[:,1].max()
            extents[key]=(bottom,top)
            centers[key]=axis=c[[0,2]]
            expected=(polar(80,posts[(i-1)%3]) if n in (406,407,411,412,418) else
                      polar(118,30) if n==430 else polar(110,gaps[i-1]) if n==431 else (0,0))
            require(close(bottom,lo) and close(top,hi) and close(c[1],(lo+hi)/2)
                    and np.linalg.norm(axis-expected)<.01,key,'location',c,bottom,top)
            if i==1:
                dimensions(n,p)
                template=bounds(n,o,p)
            shift=lo-positions[0][0]
            shells[key]=[(l+shift,h+shift,*rest) for l,h,*rest in template]
            if bottom<3:
                require(np.linalg.norm(p[:,[0,2]]+axis,axis=1).max()<137,key,'case radius')
            if top>3 and bottom<30:
                require(n in (406,418,417) and np.linalg.norm(p[:,[0,2]],axis=1).max()<=
                        (18.001 if n==417 else 13.001),key,'case opening')
    require(total<=25000,'triangles',total)
    print('PASS 17 connected closed solids, 40 pieces, dimensions, instancing, case envelope,',total,'triangles')
    order=[(402,1),(403,1),(404,1),(405,1)]
    def three(n):return [(n,i) for i in range(1,4)]
    order+=three(406)
    for j,plate in enumerate([(408,1),(409,1),(408,2),(410,1)]):
        order+=[(407,j*3+i) for i in range(1,4)]+[plate]
    order+=three(411)+three(412)+[(413,1),(405,2),(414,1),(417,1)]+three(418)+three(431)+[(430,1)]
    require(set(order)==set(objects),'order')
    for j in range(3):
        stack=[(402,1)]+[k for k in order if k[0] in (408,409,410) or
                            (k[0] in (407,411,412) and (k[1]-1)%3==j)]
        for a,b in zip(stack,stack[1:]):
            require(abs(extents[a][1]-extents[b][0])<.001,a,b,'stack')
    print('PASS 3 stacks, 30 joints within 0.001 mm')
    # Certify every 10 mm interval, including its interior, with swept bands.
    steps=0
    for j,key in enumerate(order):
        travel=700 if key[0]==413 else 1100
        steps+=travel//10
        for prev in order[:j]:
            for a in shells[key]:
                for b in shells[prev]:
                    if a[0]>=b[1]-.001 or b[0]>=a[1]+travel-.001:continue
                    if separated(a,b,centers[key],centers[prev]):continue
                    for dy in range(0,travel,10):
                        require(a[0]+dy>=b[1]-.001 or b[0]>=a[1]+dy+10-.001,
                                key,prev,'travel mm',dy,'bands',a[:4],b[:4])
    gap=shells[408,1][0][3][64][0]-shells[413,1][0][3][64][1]
    require(abs(gap-3)<.001,'iron clearance',gap)
    print('PASS 780 pairs, +Y paths in',steps,'swept 10 mm intervals, tube travel 700 mm, iron gap %.3f mm'%gap)


def main():
    global collection,objects
    if 'evidence' in sys.argv or 'verify' in sys.argv:
        collection=D.collections['heart-works']
        objects={(int(o['part_id'][3:]),int(o.name[-3:])):o for o in collection.objects}
        check()
        if 'evidence' in sys.argv:evidence()
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    collection=D.collections.new('heart-works')
    bpy.context.scene.collection.children.link(collection)
    objects={}
    materials()
    build()
    check()
    D.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),check_existing=False)




def evidence():
    """Temporary inspection rig. The source blend retains only the 40 parts."""
    sys.path.insert(0,str(root/'src'))
    from studio import Studio
    studio=Studio(bpy.context.scene,work)
    axis=Vector((0,1,0))
    def shot(name,w,h,angle,tilt,standing=False,focus=None):
        x,z=polar(cos(radians(tilt)),angle)
        eye=Vector((x,sin(radians(tilt)),z))
        seen=[o for o in objects.values() if not o.hide_render]
        target,scale=focus or (None,None)
        studio.view(name,(w,h),eye,seen,up=axis if standing else eye.cross(axis),padding=1.075,target=target,scale=scale)

    shot('front',432,980,69,32,True)
    shot('rear',432,980,120,-34,True)
    shot('middle',728,980,84,36,True,(Vector((0,-.38,0)),.305))

    # Bisect a copy of each solid through the flask and first post.
    originals={o:o.data for o in objects.values()}
    x,z=polar(1,-60)
    normal=Vector((x,0,z))
    for o in objects.values():
        offset=normal.dot(o.location)
        v=[normal.dot(v.co)+offset for v in o.data.vertices]
        if max(v)<0:continue
        if min(v)>0:
            o.hide_render=True
            continue
        o.data=o.data.copy()
        bm=bmesh.new()
        bm.from_mesh(o.data)
        result=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
            dist=1e-7,plane_co=-offset*normal,plane_no=normal,clear_outer=True)
        edges=[e for e in bm.edges if e.is_boundary]
        cut=bmesh.ops.holes_fill(bm,edges=edges,sides=0)
        # The newly exposed cross section has no exterior texture or UV wear.
        base=o.data.materials[0]
        face_mat=D.materials.get(base.name+' section')
        if face_mat is None:
            face_mat=D.materials.new(base.name+' section')
            face_mat.diffuse_color=base.diffuse_color
            face_mat.metallic=base.metallic*.55
            face_mat.roughness=.5
            p=next(n for n in face_mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            for key,value in [('Base Color',base.diffuse_color),('Metallic',face_mat.metallic),('Roughness',.5)]:
                p.inputs[key].default_value=value
        o.data.materials.append(face_mat)
        for f in cut['faces']:
            f.smooth=False
            f.material_index=1
        bm.normal_update()
        bm.to_mesh(o.data);bm.free()
        if o.data.has_custom_normals:
            o.data.normals_split_custom_set([(0.,0.,0.)]*len(o.data.loops))
    bpy.context.view_layer.update()
    shot('section',1600,390,-60,0)
    for o,data in originals.items():
        o.data=data
        o.hide_render=False

    # Keep the three post lines in register. Separate ranks in projected Y
    # so the rims and the small contact hardware don't obscure one another.
    def rank(n,first=1,count=1):return [objects[n,i] for i in range(first,first+count)]
    ranks=[rank(n) for n in (402,403,404,405)]+[rank(406,1,3)]
    for j,(n,i) in enumerate([(408,1),(409,1),(408,2),(410,1)]):
        ranks.extend([rank(407,j*3+1,3),rank(n,i)])
    ranks+=[rank(411,1,3),rank(412,1,3),rank(413),rank(405,2),rank(414),rank(417),
            rank(418,1,3),rank(430),rank(431,1,3)]
    a,t=-30,22
    x,z=polar(cos(radians(t)),a)
    eye=Vector((x,sin(radians(t)),z))
    right=eye.cross(axis).cross(eye).normalized()
    cursor=-1.75
    for group in ranks:
        xs=[right.dot(o.matrix_world@v.co) for o in group for v in o.data.vertices]
        for o in group:o.location.y+=(cursor-min(xs))/right.y
        cursor+=max(xs)-min(xs)+.034
    bpy.context.view_layer.update()
    shot('exploded',1600,202,a,t)
    places=[('front',0,0),('rear',436,0),('middle',872,0),('section',0,984),('exploded',0,1378)]
    studio.board(root/'output/heart-works.png',places,(1600,1580))
    print('PASS five views',root/'output/heart-works.png')

if __name__=='__main__':main()
