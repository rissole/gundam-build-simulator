"""blender -b models/kit/kit.blend -P models/power-core/src/coil.py [-- evidence]
Install manifold3d==4.0.0 for Blender's Python under work/coil/lib or on sys.path.
"""
from pathlib import Path
import sys,csv,math
from math import pi,sin,cos,radians,sqrt
import bpy,bmesh
from mathutils import Vector
import numpy as np

ROOT=Path.cwd()
DIR=ROOT/'models/power-core'
WORK=DIR/'work/coil'
WORK.mkdir(exist_ok=True,parents=True)
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT/'models/kit/src'),str(WORK/'lib')]
from skin import skin,material
from manifold3d import Manifold as M,CrossSection as C,Mesh64

with open(ROOT/'design/torso/core/core-components.csv',encoding='utf-8-sig') as f:
    parts={r['part_id']:r for r in csv.DictReader(f)}
bpy.context.preferences.filepaths.save_version=0
bpy.data.batch_remove(list(bpy.data.objects)+list(bpy.data.collections))
scene=bpy.context.scene
collection=bpy.data.collections.new('coil')
scene.collection.children.link(collection)
materials={n:bpy.data.materials['K.'+n] for n in ('Gap','Rubber','Frame','Ivory','Chrome')}   # Gap: dark board
materials['Copper']=material('K.Copper')
# Local mm (u,v,axial) to world metres, including change of handedness.
Q=np.array([[1/sqrt(2),0,1/sqrt(2)],[-1/sqrt(2),0,1/sqrt(2)],[0,1,0]])
def world(p):
    return (np.asarray(p)@Q+(0,100,0))*.001

def cyl(a,b,r,u=0,v=0,n=24,end=-1):
    return M.cylinder(b-a,r,end,n).translate((u,v,a))

def drill(a,b,r,y=0,v=0,n=24):
    return cyl(a,b,r,n=n).rotate((0,90,0)).translate((0,v,y))

def box(u,U,v,V,y,Y):
    return M.cube((U-u,V-v,Y-y)).translate((u,v,y))

def at(s,angle):
    return s.rotate((0,0,angle-45))

def lathe(p,n=64):
    return M.revolve(C([p]),n)

def ring(r,R,a,b,n=64):
    return lathe([(r,a),(R,a),(R,b),(r,b)],n)

def prism(p,a,b):
    return M.extrude(C([p]),b-a).translate((0,0,a))

def shell(verts,faces):
    t=[(f[0],f[j],f[j+1]) for f in faces for j in range(1,len(f)-1)]
    s=M(Mesh64(np.array(verts,dtype='d'),np.array(t,dtype=np.uint64)))
    assert s.num_tri() and s.volume()>0,(s.status(),s.volume())
    return s

def loft(loops,closed=False):
    n=len(loops[0])
    f=[]
    for k in range(len(loops) if closed else len(loops)-1):
        a,b=k*n,((k+1)%len(loops))*n
        for i in range(n):
            j=(i+1)%n
            f.append([a+i,a+j,b+j,b+i])
    if not closed:
        f+=[list(reversed(range(n))),list(range(b,b+n))]
    return shell(sum(loops,[]),f)

meshes,origins,instances,sizes={},{},{},{}
def piece(num,mat,solid,key=None,idx=1,turn=0,move=(0,0,0),rot=0,center=None,bevel=False):
    key=key or num
    part='PC-'+str(num)
    base=f'{part}__{idx:03}'
    name=base+(f'.turn_{turn:02}' if turn>1 else '')
    group='PC-130' if num<=314 else ('PC-321' if num>=321 or idx==3 else 'PC-131')
    motion=''
    if turn:
        motion=('inner' if num==307 else 'outer')+f'_turn_{turn:02}'
    if num in (319,320):
        motion='lock_'+str(idx)
    first=key not in meshes
    if first:
        s=solid.simplify(.0002)
        assert s.volume()>0 and len(s.decompose())==1,(name,s.status(),len(s.decompose()))
        m=s.to_mesh64()
        p=np.array(m.vert_properties[:,:3])
        origin=np.array(center) if center is not None else (p.min(0)+p.max(0))/2
        origins[key]=origin
        me=bpy.data.meshes.new(name)
        me.from_pydata(((p-origin)@Q*.001).tolist(),[],m.tri_verts[:,::-1].tolist())
        me.materials.append(materials[mat])
        if turn:
            me.materials.append(materials['Rubber'])
            for face,tri in zip(me.polygons,m.tri_verts):
                yy=p[tri,2]
                if (yy.max()<=1.001 if num==307 else yy.min()>=7.999):
                    face.material_index=1
        if bevel:
            bm=bmesh.new()
            bm.from_mesh(me)
            bm.normal_update()
            edges=[e for e in bm.edges if e.calc_face_angle(0)>1 and
                   abs(e.verts[0].co.y-e.verts[1].co.y)<1e-7 and
                   (1 if num==303 else -1)*e.verts[0].co.y>.00299 and
                   min(math.hypot(v.co.x,v.co.z) for v in e.verts)>.209]
            bmesh.ops.bevel(bm,geom=edges,offset=.0005,segments=1,affect='EDGES')
            bm.to_mesh(me)
            bm.free()
        me.update()
        meshes[key]=me
    o=bpy.data.objects.new(name,meshes[key])
    collection.objects.link(o)
    a=radians(rot)
    R=np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1]])
    o.location=world(origins[key]@R+move)
    o.rotation_euler.y=-a
    if turn>1:
        o.parent=instances[base]
        o.location-=o.parent.location
    else:
        o['instance_id']=base
    o['part_id'],o['part_name'],o['finish']=part,parts[part]['name'],parts[part]['finish']
    o['armor']=o['provisional']=False
    o['merge_group']=group+(' '+motion if motion else '')
    o['motion_group']=motion
    if first:
        skin(o, fine=True)
    instances[name]=o
    sizes[name]=(num,idx,turn)
    return o

def bobbin():
    half=[(198,54),(195,54),(195,56.4),(193,56.4),(193,59.6),(195,59.6),(195,60),(190,60)]
    tube=lathe(half+[(x,-y) for x,y in reversed(half)])
    piece(301,'Frame',tube-box(-210,-180,-5.2,5.2,-61,61),center=(0,0,0))
    rim=cyl(-62,62,300,n=64)
    def start(g):
        return (box(212-g,262+g,-15-g,15+g,-60-g,-54+g)+
                box(262-g,304,-34-g,8+g,-60-g,-54+g))
    hub=lathe([(195,-56.4),(199,-56.4),(199,-60),(212,-60),(212,-54),(195,-54)])
    narrow=box(205,305,-20,20,-60,-54)^cyl(-61,-53,297.9,n=96)
    narrow-=box(280,310,-15.3,15.3,-61,-57.9)-cyl(-62,-50,283.8,n=96)
    narrow-=box(280,310,-15.3,15.3,-61,-54.9)^ring(283.8,287.2,-62,-50,96)
    cheek=hub+(box(205,305,-38,38,-60,-54)^rim)+(at(box(205,305,-40,40,-60,-54),270)^rim)
    for d in (105,225,345):
        cheek+=at(narrow,d)
    cheek+=box(-203,-190.6,-5,5,-56.5,-54)
    rear=cheek-start(.2)-cyl(-62,-52,8.5,286,25)-box(255.6,268.4,29.6,33.4,-62,-52)
    piece(302,'Gap',rear,center=(0,0,-57),bevel=True)
    piece(303,'Gap',cheek.mirror((0,0,1)),center=(0,0,57),bevel=True)
    clip=ring(193,198.5,-1.5,1.5)-prism([(0,0),(-210,22.0739),(-210,-22.0739)],-3,3)
    for i,y in enumerate((-58,58),1):
        piece(304,'Chrome',clip,idx=i,move=(0,0,y),center=(0,0,0))
    piece(305,'Ivory',ring(198,201,-54,54))
    bar=(start(0)^rim)+cyl(-54,-46,10,223.5)
    piece(306,'Copper',bar-cyl(-61,-53,4,286,-25)-cyl(-60,-56,8,286,-25,end=4))
    ribs=ring(246,250,-54,54)-box(230,260,-20,20,-55,55)
    for i in range(22):
        ribs+=at(box(249,256,-2,2,-54,54),67+15*i)
    piece(308,'Ivory',ribs^cyl(-55,55,255,n=64))

def winding():
    # Copper and insulation share a closed wall. A small tape inset preserves
    # the material boundary through boolean simplification.
    inner=lathe([(201,0),(245.96,0),(246,1),(246,8),(245,9),(201,9)])
    outer=lathe([(255,0),(300,0),(300,7),(299,8),(299,9),(255,9)])
    for d in (105,225,345):
        outer-=at(box(297.505,310,-15.5,15.5,-1,10),d)
    plain=outer-box(274,310,-34,34,-1,10)
    notch=plain-at(box(284,310,-17,17,-1,10),270)
    end=outer-box(274,310,-34,14,-1,10)
    end=end-cyl(-1,10,4,286,25)-cyl(0,4,8,286,25,end=4)+box(256,268,30,33,-4,0)
    start=plain+box(246,256,-16,16,0,9)
    for i in range(1,13):
        piece(307,'Copper',inner-cyl(-1,10,10.2,223.5) if i==1 else inner,
              (307,i==1),turn=i,move=(0,0,9*i-63),center=(0,0,4.5))
        typ,s=('start',start) if i==1 else ('end',end) if i==12 else (
            ('notch',notch) if 4<=i<=9 else ('plain',plain))
        piece(309,'Copper',s,(309,typ),turn=i,move=(0,0,54-9*i),center=(0,0,4.5))

def fittings():
    rim=cyl(-65,65,300,n=96)
    cover=box(276,305,-33.5,33.5,-53.5,53.5)^rim
    for y in (-35,35):
        socket=drill(276,301,16,y)^rim
        cover-=drill(270,310,16.3,y)
        if y<0:
            socket+=box(276,296,-32,-10,-54,-36)
            socket-=cyl(-55,-44,4,286,-25)
            cover-=box(270,296.3,-32.3,-9.7,-55,-35.7)
        else:
            socket+=box(276,296,18,32,-45,45)+box(276,296,8,19,26,44)
            socket-=cyl(-46,-37,4,286,25)
            cover-=box(270,296.3,17.7,32.3,-46,45.3)+box(270,296.3,7.7,19.3,25.7,44.3)
        piece(310 if y<0 else 311,'Copper',socket-drill(278,310,13,y))
    piece(312,'Gap',cover-box(270,310,13.7,36,-56,-44.7))
    strap=ring(298,300,-60,60,96)
    for sign in (-1,1):
        lip=ring(284,299,58,60,96)+ring(284,287,55,58,96)
        strap+=lip if sign>0 else lip.mirror((0,0,1))
    strap=strap^box(280,301,-15,15,-61,61)
    for i,d in enumerate((105,225,345),1):
        piece(313,'Frame',strap,idx=i,rot=d-45)
    shoe=(box(284,301,-17,17,-27,27)^rim)-box(288,305,-13,13,-22,22)
    piece(314,'Rubber',shoe,rot=225)


def block(a,b):
    # Four 6 mm longitudinal fillets swept around 4 mm end radii.
    loops=[]
    for side in (-1,1):
        for i in (range(3,-1,-1) if side<0 else range(4)):
            t=i*pi/6
            y=(a+4 if side<0 else b-4)+side*4*sin(t)
            r=2+4*cos(t)
            loops.append([(u+r*cos(phi),v+r*sin(phi),y)
                          for k,(u,v) in enumerate(((340,29),(306.5,29),(306.5,-29),(340,-29)))
                          for phi in [(k+j/3)*pi/2 for j in range(4)]])
    return loft(loops)

def cam(foot=False):
    # About the u axis. Locked at zero, unlocked a quarter-turn back.
    # A matching shallow entry seat lets the rod descend the full 3 mm.
    track=[(-94,332.5),(-86,332.5),(-80,333)]
    track+=[(-80+12*j,333+3*j/6) for j in range(1,7)]
    track+=[(-4,335.5),(4,335.5)]
    if foot:
        track=[(-3.8,335.5),(3.8,335.5)]
    loops=[]
    for deg,h in track:
        a=radians(deg)
        lo,hi=(15.1,19.9) if foot else (15,20)
        low,top=(h,340) if foot else (331,h)
        loops.append([(u,r*cos(a),r*sin(a)) for r,u in
                      [(lo,low),(lo,top),(hi,top),(hi,low)]])
    s=loft(loops)
    return s+s.rotate((180,0,0))

def lead():
    bar=box(309,327,-15,15,18,302)
    blank=block(10,310)
    base=box(300.5,309,-31,31,14,306)^blank
    jacket=blank-box(297,309,-31,31,14,306)-bar
    cap=block(-60,-10)-drill(299,307.5,17.2,-35)-drill(305,327,12,-35)
    cap-=box(299,307.5,-21.3,-2.7,-61,-35)
    well=drill(326.9,348,8)+drill(333,348,22,n=32)
    # Cut the lead-in detent only where the feet pass.
    entry=prism([(14.9,-1.5),(20.1,-1.5),(20.1,1.5),(14.9,1.5)],332.5,334)
    entry=entry.rotate((0,90,0))
    well+=entry+entry.rotate((180,0,0))
    ramps=cam()
    for y in (35,285,-35):
        if y>0:
            bar-=drill(308,328,12,y)
            base=base-drill(299,310,12.2,y)-drill(299,305.5,17.2,y)
        housing=jacket if y>0 else cap
        housing=(housing-well.translate((0,0,y)))+ramps.translate((0,0,y))
        if y>0:
            jacket=housing
        else:
            cap=housing
    for num,mat,s in [(315,'Copper',bar),(316,'Rubber',jacket),(317,'Rubber',base),(321,'Rubber',cap)]:
        piece(num,mat,s)

def locks():
    pin=lathe([(9,279),(12.6,279),(12.6,300.5),(17,300.5),(17,305.5),
               (12,305.5),(12,327),(5.3,327),(5.3,294.7),(9,291)],24).rotate((0,90,0))
    pin-=box(278,300.5,-1,1,-14,14)+box(278,300.5,-14,14,-1,1)
    rod=(cyl(282,291,8.9,end=7.5)+cyl(291,352,5)).rotate((0,90,0))
    rim=[((21.5-i%2)*cos(i*pi/24),(21.5-i%2)*sin(i*pi/24)) for i in range(48)]
    knob=prism(rim,336,347).rotate((0,90,0))
    # Underside relief sweeps over the fixed ramp when the lock drops 3 mm.
    knob-=ring(14.7,20.25,335,339.1,24).rotate((0,90,0))
    grip=M.batch_hull([drill(347,359,5,y) for y in (-15,15)])
    knob=knob+grip+cam(True)-drill(332,352,5)
    for idx,y in enumerate((35,285,-35),1):
        for num,mat,s in [(318,'Copper',pin),(319,'Chrome',rod),(320,'Frame',knob)]:
            piece(num,mat,s,idx=idx,move=(0,0,y),center=((s.bounding_box()[0]+s.bounding_box()[3])/2,0,0))

def earth():
    # Section in (u,y), extruded across v. Inner and outer bends are concentric.
    def arc(u,y,r,a,b,n):
        return [(u+r*cos(t),y+r*sin(t)) for t in np.linspace(radians(a),radians(b),n+1)]
    profile=[(307.5,-35)]
    profile+=arc(310.5,-75,3,180,270,4)+arc(325,-83,5,90,0,4)
    profile+=arc(316.5,-130.5,13.5,0,-180,16)+[(303,-124),(305,-124)]
    profile+=arc(316.5,-130.5,11.5,-180,0,16)+arc(325,-83,3,0,90,4)
    profile+=arc(310.5,-75,5,270,180,4)+[(305.5,-35)]
    strip=prism(profile[::-1],3,21).rotate((90,0,0))
    # Round the two free corners of the spring.
    for sign,v in ((1,-6),(-1,-18)):
        cutter=box(302,306,min(v,v+4*sign),max(v,v+4*sign),-127,-123)
        strip-=cutter-drill(301,307,3,-127,v)
    piece(322,'Copper',(strip+drill(305.5,307.5,17,-35))-drill(304,308,12.2,-35))

def build():
    bobbin()
    winding()
    fittings()
    lead()
    locks()
    earth()
    bpy.context.view_layer.update()


def read_mesh(o):
    me=o.data
    p=np.array([tuple(o.matrix_world@v.co) for v in me.vertices])
    p=(1000*p-(0,100,0))@Q.T
    tri=np.array([tuple(reversed(t.vertices)) for t in me.loop_triangles],dtype=np.uint64)
    solid=M(Mesh64(p,tri))
    assert solid.volume()>0 and len(solid.decompose())==1,(o.name,solid.status())
    return p,solid

def interfaces(objects,errors):
    # Shoot short sections across the actual mating faces, never the CAD inputs.
    def probe(num,start,end,wanted,idx=1):
        name=f'PC-{num}__{idx:03}'
        hits=objects[name].ray_cast(start,end)
        axis=int(np.argmax(np.abs(np.subtract(end,start))))
        got=[]
        for h in hits:
            x=h.position[axis]
            if not got or abs(x-got[-1])>.001:
                got.append(x)
        if len(got)!=len(wanted) or any(abs(x-y)>.5001 for x,y in zip(got,wanted)):
            errors.append((name,start,np.round(got,3),wanted))
    for sign in (1,-1):
        for y,r in [(53,198),(55,195),(58,193),(59.8,195)]:
            probe(301,(188,.1,sign*y),(200,.1,sign*y),(190,r))
        cheek=303 if sign==1 else 302
        for y,r in [(55,195),(58,199)]:
            probe(cheek,(.1,188,sign*y),(.1,218,sign*y),(r,212))
        probe(304,(188,.1,58*sign),(200,.1,58*sign),(193,198.5),2 if sign==1 else 1)
    probe(301,(-194,-10,0),(-194,10,0),(-5.2,5.2))
    probe(302,(286,15,-57),(286,36,-57),(16.5,33.5))
    probe(302,(262,26,-57),(262,37,-57),(29.6,33.4))
    probe(306,(286,-33,-57),(286,-17,-57),(-30,-20))
    probe(306,(223.5,-12,-49),(223.5,12,-49),(-10,10))
    probe(307,(223.5,-14,-49),(223.5,14,-49),(-10.2,10.2))
    probe(308,(248,-25,0),(248,25,0),(-20,20))
    for i in range(22):
        a=radians(22+i*15)
        probe(308,(244*cos(a),244*sin(a),0),(258*cos(a),258*sin(a),0),
              tuple(r*(cos(a) if abs(cos(a))>abs(sin(a)) else sin(a)) for r in (246,255)))
    probe(309,(241,.05,48),(305,.05,48),(246,274))
    for num,y in [(310,-35),(311,35)]:
        probe(num,(270,.1,y),(305,.1,y),(276,278))
        probe(num,(297,-17,y),(297,17,y),(-16,-13,13,16))
        probe(312,(299,-20,y),(299,20,y),(-16.3,16.3))
    probe(310,(286,-25,-55),(286,-25,-38),(-44,))
    probe(311,(286,25,-46),(286,25,46),(-37,45))
    probe(313,(-305,.1,0),(-295,.1,0),(-300,-298),2)
    probe(313,(-285,.1,53),(-285,.1,62),(55,60),2)
    for y in (35,285):
        probe(315,(318,-14,y),(318,14,y),(-12,12))
        probe(317,(307,-20,y),(307,20,y),(-12.2,12.2))
        probe(317,(303,-20,y),(303,20,y),(-17.2,17.2))
    for y,num in ((35,316),(285,316),(-35,321)):
        probe(num,(330,-23,y),(330,23,y),(-8,8))
        probe(num,(341,-24,y),(341,24,y),(-22,22))
    probe(318,(303,-18,35),(303,18,35),(-17,-5.3,5.3,17))
    probe(318,(320,-15,35),(320,15,35),(-12,-5.3,5.3,12))
    probe(319,(315,-10,35),(315,10,35),(-5,5))
    probe(320,(348,0,35),(362,0,35),(352,359))
    probe(321,(310,-16,-35),(310,16,-35),(-12,12))
    probe(322,(306.5,-22,-35.1),(306.5,22,-35.1),(-21,-12.2,12.2,17))
    probe(322,(316.5,-10,-146),(316.5,-10,-134),(-144,-142))

def check():
    assert len(instances)==53 and sum(o.parent is None for o in instances.values())==31
    assert len({o['part_id'] for o in instances.values()})==22
    pmap,objects={},{}
    for name,o in instances.items():
        pmap[name],objects[name]=read_mesh(o)
    count=sum(len(o.data.loop_triangles) for name,o in instances.items() if sizes[name][1]==1)
    turns=sum(len(o.data.loop_triangles) for name,o in instances.items() if sizes[name][2])
    print('Triangles',count,'turns',turns,flush=True)
    errors=[]
    interfaces(objects,errors)
    def bounds(name,p,lo,hi):
        a,b=p.min(0),p.max(0)
        if max(abs(a-np.array(lo)).max(),abs(b-np.array(hi)).max())>.5001:
            errors.append((name,'bounds',a.round(3),b.round(3)))
    def local(p,angle):
        a=radians(angle-45)
        return p@np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
    # Independent station limits on the evaluated, skinned meshes.
    radial={301:(190,198, -60,60),302:(190.6,300,-60,-54),303:(190.6,300,54,60),
            305:(198,201,-54,54),308:(246,255,-54,54),313:(284,300,-60,60)}
    stations={306:(212,-34,-60,300,15,-46),310:(276,-32,-54,300,16,-19),
              311:(276,-16,-45,300,32,51),312:(276,-33.5,-53.5,300,33.5,53.5),
              314:(284,-17,-27,300,17,27),315:(309,-15,18,327,15,302),
              316:(300.5,-35,10,346,35,310),317:(300.5,-31,14,309,31,306),
              318:(279,-17,-17,327,17,17),319:(282,-8.9,-8.9,352,8.9,8.9),
              320:(335.5,-21.5,-21.5,359,21.5,21.5),321:(300.5,-35,-60,346,35,-10),
              322:(303,-21,-144,330,17,-18)}
    for name,p in pmap.items():
        num,idx,t=sizes[name]
        r=np.linalg.norm(p[:,:2],axis=1)
        if num<=314:
            if r.min()<189.5 or r.max()>300.5 or abs(p[:,2]).max()>60.5:
                errors.append((name,'coil envelope',r.min(),r.max()))
        if num==322 and (r.min()<302.5 or r.max()>331.5):
            errors.append((name,'tongue radius'))
        if num in radial or num==304 or t:
            if num==304:
                a,b,c,d=(193,198.5,-59.5,-56.5) if idx==1 else (193,198.5,56.5,59.5)
            elif t:
                if num==307:
                    a,b,c,d=201,246,9*t-63,9*t-54
                else:
                    a,b,c,d=math.hypot(246,16) if t==1 else 255,300,-58 if t==12 else 54-9*t,63-9*t
                o=instances[name]
                assert ('instance_id' in o)==(t==1)
                assert (len(o.children)==11 and not o.parent) if t==1 else (o.parent==instances[name.split('.')[0]] and not o.children)
                assert len(o.data.materials)==2 and {f.material_index for f in o.data.polygons}=={0,1}
            else:
                a,b,c,d=radial[num]
            bounds(name,np.column_stack((r,p[:,2])),(a,c),(b,d))
        else:
            if num==314:
                p=local(p,270)
            if num in (318,319,320):
                p=p-(0,0,(35,285,-35)[idx-1])
            vals=stations[num]
            bounds(name,p,vals[:3],vals[3:])
    def hit(a,b):
        A,B=a.bounding_box(),b.bounding_box()
        if any(A[i+3]<=B[i]+.0001 or B[i+3]<=A[i]+.0001 for i in range(3)):
            return 0
        # Integrated volume divided by both contact faces estimates penetration.
        overlap=a^b
        vol=overlap.volume()
        if vol>.0005 and 2*vol>overlap.surface_area()*.00015:
            return round(vol,5)
        return 0
    for i,(name,s) in enumerate(objects.items()):
        for other in list(objects)[i+1:]:
            volume=hit(s,objects[other])
            if volume:
                errors.append((name,other,volume))
    for idx,num in ((1,311),(3,310)):
        pin=objects[f'PC-318__{idx:03}']
        socket=objects[f'PC-{num}__001']
        gap=pin.min_gap(socket,1)
        print(f'PC-{num} socket gap {gap:.4f} mm')
        if abs(gap-.4)>.01:
            errors.append((num,'socket gap',gap))
    for idx,station in enumerate((35,285,-35),1):
        moving={f'PC-{num}__{idx:03}' for num in (319,320)}
        for name in moving:
            s=objects[name].translate((-3,0,-station)).rotate((-90,0,0)).translate((0,0,station))
            for other in objects.keys()-moving:
                vol=hit(s,objects[other])
                if vol:
                    errors.append((name,other,'unlocked',vol))
    # Remove retainers before the components they capture.
    remaining=set(objects)
    def select(*nums):
        return {name for name,(num,idx,t) in sizes.items() if num in nums}
    def travel(group,axis,mm):
        remaining.difference_update(group)
        for d in range(5,mm+1,5):
            for name in sorted(group):
                s=objects[name].translate(tuple(x*d for x in axis))
                for other in sorted(remaining):
                    v=hit(s,objects[other])
                    if v:
                        errors.append((name,other,d,v))
                        return
    plugs=select(318,319,320)
    cap=select(321,322)|{n for n in plugs if sizes[n][1]==3}
    travel(select(315,316,317)|(plugs-cap),(1,0,0),60)
    travel(cap,(1,0,0),60)
    for num in (312,310,311):
        travel(select(num),(1,0,0),80)
    travel(select(314),(-1/sqrt(2),-1/sqrt(2),0),60)
    remaining.difference_update(select(304,313))
    travel(select(303),(0,0,1),100)
    travel(select(302),(0,0,-1),100)
    if count>32000:
        errors.append(('triangles',count))
    for error in errors[:30]:
        print('FAIL',*error)
    assert not errors,len(errors)
    print('PASS 22 types, 31 pieces, 24 closed turns, dimensions, solids, contacts, 5 mm paths')
    return count,turns


def save():
    # Drop unused kit samples. Keep the original materials and their textures.
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='MILLIMETERS'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active.region_3d
            view.view_location=(0,.15,0)
            view.view_rotation=Vector((-.95,1.2,-.45)).to_track_quat('-Z','Y')
            view.view_distance=1.18
            area.spaces.active.clip_start=.001
    bpy.ops.wm.save_as_mainfile(filepath=str(DIR/'coil.blend'),compress=True)


def evidence():
    """Temporary staging only, after saving. Keep the collection unmodified on disk."""
    from mathutils import Matrix
    stage=bpy.data.scenes.new('Coil proof')
    bpy.context.window.scene=stage
    stage.collection.children.link(collection)
    sys.path.insert(0,str(DIR/'src'))
    from studio import Studio
    studio=Studio(stage,WORK)

    def shot(label,w,h,direction,framing=None):
        seen=[o for o in collection.objects if not o.hide_render]
        if framing:
            studio.view(label,(w,h),(1,0,-1),[],up=(1,0,1),target=framing[0],scale=framing[1])
        else:
            studio.view(label,(w,h),direction,seen)

    shot('assembled',590,580,(1.36,-1,.35))
    shot('rear',505,580,(0,-1,0))
    for n,o in instances.items():
        num,idx,t=sizes[n]
        o.hide_render=num>309 or (num==309 and t>6) or num==302 or (num==304 and idx==1)
    shot('six',505,580,(1.12,-1,.6))
    # Separate in axial order. Preserve the pitch and the hierarchy of both coils.
    exploded={301:0,302:-1090,303:1190,305:235,306:-770,307:465,308:700,
              309:940,310:-525,311:-420,312:-235,313:1440,314:1600,315:1950,
              316:2360,317:2770,321:-1620,322:-1900}
    for n,o in instances.items():
        num,idx,t=sizes[n]
        o.hide_render=False
        if o.parent:
            continue
        if num==304:
            dy=-1310 if idx==1 else 1330
        elif num in (318,319,320):
            dy=(-2100-(num-318)*97) if idx==3 else (3090+(num-318)*400)
        else:
            dy=exploded[num]
        o.location.y+=dy*.001
    shot('apart',1600,357,(1,-.39,.22))
    for n,o in instances.items():
        num,idx,t=sizes[n]
        if not o.parent:
            o.location.y-=((-1310 if idx==1 else 1330) if num==304 else
                ((-2100-(num-318)*97) if idx==3 else (3090+(num-318)*400))
                if num in (318,319,320) else exploded[num])*.001
    bpy.context.view_layer.update()
    # Cut parallel to Y, looking along the tangent. The cut passes through both
    # terminals. Temporary cut surfaces use the corresponding kit base colours.
    for name,o in instances.items():
        p,s=read_mesh(o)
        half=s^box(185,370,-1.1,370,-170,191)
        if half.is_empty():
            o.hide_render=True
            continue
        m=half.to_mesh64()
        cut=bpy.data.meshes.new('Section')
        cut.from_pydata(world(m.vert_properties[:,:3]).tolist(),[],m.tri_verts[:,::-1].tolist())
        mat=o.data.materials[0]
        flat=bpy.data.materials.get('Section '+mat.name)
        if not flat:
            flat=bpy.data.materials.new('Section '+mat.name)
            flat.use_nodes=True
            rgb={'K.Rubber':(.025,.031,.04),'K.Copper':(.76,.29,.094),
                 'K.Chrome':(.62,.68,.75),'K.Frame':(.10,.12,.14),
                 'K.Gap':(.05,.055,.065),'K.Ivory':(.88,.8,.65)}[mat.name]
            bsdf=flat.node_tree.nodes.get('Principled BSDF')
            bsdf.inputs['Base Color'].default_value=(*rgb,1)
            bsdf.inputs['Roughness'].default_value=.6
            shade=flat.copy()
            shade.name='Shade '+mat.name
            shade.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=tuple(x*.45 for x in rgb)+(1,)
        cut.materials.append(flat)
        cut.materials.append(bpy.data.materials['Shade '+mat.name])
        for face,tri in zip(cut.polygons,m.tri_verts):
            if max(m.vert_properties[tri,1])>-1.099:
                face.material_index=1
        if len(o.data.materials)>1:
            cut.materials.append(materials['Rubber'])
            t=sizes[name][2]
            for f,tri in zip(cut.polygons,m.tri_verts):
                y=m.vert_properties[tri,2].mean()
                if (y<9*t-62 if sizes[name][0]==307 else y>62-9*t):
                    f.material_index=2
        o.parent=None
        o.matrix_world=Matrix.Identity(4)
        o.data=cut
    shot('section',1600,644,None,(world((297,0,0)),.36))
    studio.board(DIR/'output/coil.png',[('assembled',0,0),('rear',590,0),('six',1095,0),('apart',0,580),('section',0,937)],(1600,1581))

def checkpoint(lines):
    (WORK/'CHECKPOINT.md').write_text('\n'.join(lines)+'\n')

# Run build
if __name__=='__main__':
    build()
    count,turns=check()
    save()
    if 'evidence' in sys.argv:
        checkpoint(['Round 2 | models/power-core/coil.blend saved from src/coil.py.',
                    f'PASS 31 pieces, 53 closed meshes in scene, {count} triangles ({turns} turns).',
                    'PASS envelopes, contacts, unlock endpoints and 5 mm paths.',
                    'Round 1 showed clipped rim and obscured sockets. Review corrected montage and export.',
                    'Leave all other runs untouched.'])
        evidence()

