"""Hand bench pneumatic tooling. Dimensions below in millimetres."""
import json, sys, math
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import bpy
from mathutils import Vector, Matrix

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(s)
s.loader.exec_module(kit)
kit.PALETTE["nylon"] = ("e6e2d6", 0, .55, 0)
kit.OUT = HERE/"output"
MAST = kit.rot((1, 0, 0), -90)
SPEC = json.loads((HERE/"spec_palm.json").read_text())
S,T,B,Y,N,G,R = "slate","steel","bronze","yellow","nylon","graphite","rubber"
X,D,Z = (1,0,0),(0,1,0),(0,0,1)

def at(x,y,z):
    return x,z,-y

def rooms(node):
    return [(Vector(a)*1000, Vector(b)*1000) for a,b in node["rooms"]]

def mid(room):
    return (room[0]+room[1])/2

def bolt(a,d,r=10,h=8):
    with p.frame(Matrix.Scale(1000,4)):
        p.bolt(Vector(a)/1000,d,r/1000,h/1000)

def sleeve(m,x,y,l,h,r,i):
    p.ring_solid(m,(x,y,0),Z,[(l,r),(h,r)],i)

def post(m,x,y,l,h,r,n=16):
    p.rod(m,(x,y,l),(x,y,h),r,n)

def cylinder(room,key=True):
    x,y,_=mid(room)
    l,h=room[0].z,room[1].z
    _,u,v=kit.basis(Z)
    rings=[[Vector((x,y,z))+r*(u*math.cos(i*math.pi/8)+v*math.sin(i*math.pi/8)) for i in range(16)]
           for z,r in [(l,16),(h-12,16),(h-12,12.5),(l+8,12.5)]]
    first=len(p.bm.faces)
    p.loft(rings,T,smooth=True)
    sleeve(B,x,y,h-12,h,15,8.55)
    # Keep the shoulder and both bearing faces planar.
    for face in list(p.bm.faces)[first:]:
        face.normal_update()
        if abs(face.normal.y)>.99:
            face.smooth=False
    if key:
        p.span(T,(x-2.5,y+7.2,h-10),(x+2.5,y+10.2,h-2))

def ram(room,flat=True):
    x,y,_=mid(room)
    l,h=room[0].z,room[1].z
    if flat:
        outline=[(x+8*math.cos(i*math.pi/8),y+min(6.7,8*math.sin(i*math.pi/8))) for i in range(16) if i!=4]
        p.loft([[(u,v,z) for u,v in outline] for z in (l,h-1)],T,smooth=True)
        # The chord between samples 3 and 5 is the key flat.
        list(p.bm.faces)[-len(outline)-2+4].smooth=False
    else:
        post(T,x,y,l,h-4,8)
        p.lathe(B,(x,y,0),Z,[(h-4,7),(h-3,8),(h-1,8),(h,7)],16)

def shoe(a):
    lo,hi=a[0]
    x,y,_=mid(a[0])
    z=lo.z
    ram(a[3])
    p.lathe(Y,(x,y,z),Z,[(-12,10),(-10,12),(-3,12),(0,14)],16)
    p.rod(T,(x-14,y,z-6),(x+14,y,z-6),3,8)
    k=0 if a[1][1].x-a[1][0].x<13 else 1
    j=1-k
    p.span(Y,lo,hi-Vector((0,0,3.5)),2)
    u,v=lo.copy(),hi.copy()
    u.z=v.z-3.5
    u[k]+=10
    v[k]-=10
    u[j]+=1.2
    v[j]-=1.2
    p.span(N,u,v)
    for direction,(l,h) in zip((1,-1),sorted(a[1:3],key=lambda r:r[0][k])):
        b,c=l.copy(),h.copy()
        b.z-=6
        if direction==1:
            c[k]-=3.5
            l[k]=c[k]
        else:
            b[k]+=3.5
            h[k]=b[k]
        p.span(Y,b,c,2.3)
        l[j]+=1.2
        h[j]-=1.2
        h.z-=1
        p.span(N,l,h)

def block(a):
    ram(a[1])
    l,h=a[0]
    p.span(T,l+Vector((1.5,2,0)),(h.x-1.5,h.y-2,l.z+6),1.8)
    # Continuous contact faces with chamfered upper and lower edges
    def face(z,d):
        return [(l.x+d,l.y+d,z),(h.x-d,l.y+d,z),(h.x-d,h.y-d,z),(l.x+d,h.y-d,z)]
    p.loft([face(l.z+6,2),face(l.z+8,0),face(h.z-2,0),face(h.z,2)],N)

def slide(a):
    cylinder(a[0])
    x,y,z=mid(a[0])
    l,h=a[1]
    # Bronze journals with sacrificial rubber end stops
    for rail in frame[31:41]:
        cx,_,cz=mid(rail)
        if not (l.x<cx<h.x and rail[0].y<y<rail[1].y):
            continue
        drive=rail[1].x-cx>8
        bore,stop,r=(10.45,11.1,14) if drive else (6.45,6.8,11)
        base=(cx,0,cz)
        p.ring_solid(B,base,D,[(l.y+4,r),(h.y-4,r)],bore)
        for start in [l.y,h.y-4]:
            p.ring_solid(R,base,D,[(start,r-.6),(start+4,r-.6)],stop,8)
        sign=1 if cx>x else -1
        # Cheeks connect the barrel clamp to the two bushings
        edge=cx-sign*(r-1.5)
        root=x+sign*16
        p.span(Y,(min(root,edge),l.y+6,269),(max(root,edge),h.y-6,295))
    # Horseshoe clamp, open on approach side on the short-nose variant
    front=y-l.y<18
    angles=range(-2,11) if front else range(16)
    rings=[]
    for i in angles:
        c,sn=math.cos(i*math.pi/8),math.sin(i*math.pi/8)
        rings.append([(x+c*r,y+sn*r,t) for r,t in [(16,266),(19.8,266),(19.8,298),(16,298)]])
    p.loft(rings,Y,closed=not front)
    p.span(Y,(x-17,y+15,267),(x+17,h.y-7,297),3)
    for dx in [-10,10]:
        bolt((x+dx,h.y-21,293),Z,4,5)

def mast(room,m,plug=False):
    l,h=room
    x,y,_=mid(room)
    def rim(r,z):
        q=r-2
        return [(x+a,y+b,z) for a,b in [(r,q),(q,r),(-q,r),(-r,q),(-r,-q),(-q,-r),(q,-r),(r,-q)]]
    r=h.x-x
    top=h.z-int(plug)
    p.loft([rim(r-1.6,l.z),rim(r,l.z+1.6),rim(r,top-1.6),rim(r-1.6,top),rim(r-4.4,top),rim(r-6,top-1.6),rim(r-6,l.z+1.6),rim(r-4.4,l.z)],m,closed=True)
    if plug:
        p.loft([rim(r-2,top),rim(r-2,h.z)],Y)

def spider(a):
    mast(a[0],T,True)
    def rounded(lo,hi,r,b):
        return [(lo,r),(hi-b,r),(hi-.293*b,r-.293*b),(hi,r-b)]

    hub=mid(a[1])
    x,y=hub.xy
    top=a[1][1].z
    p.lathe(Y,(x,y,0),Z,rounded(a[1][0].z,top,50,4),40)
    cover=top+4
    p.lathe(S,(x,y,0),Z,[(top-1,36),(cover-1,36),(cover,35)],36)
    for i in range(6):
        t=i*math.pi/3
        bolt((x+27*math.cos(t),y+27*math.sin(t),cover),Z,5,a[2][1].z-cover)

    def arm(room,start,end,w0,w1,inset=0,stop=5,flare=False):
        delta=end-start
        length=delta.xy.length
        lo,hi=room[0].z,room[1].z
        # Rounded rectangular sections perpendicular to the arm centreline.
        def section(d,w):
            r=w/2
            return [(d,sign*(r-u),z+up*v)
                    for sign,z,up in ((1,lo,1),(1,hi,-1),(-1,hi,-1),(-1,lo,1))
                    for u,v in ([(2.5,0),(.732,.732),(0,2.5)] if sign==up
                                else [(0,2.5),(.732,.732),(2.5,0)])]
        stations=[(inset,w0)]
        if flare:
            stations=[(30,54),(45,42),(52,w0)]
        stations.append((length-stop,w1))
        with p.frame(kit.move(start.x,start.y,0) @ kit.rot(Z,math.degrees(math.atan2(delta.y,delta.x)))):
            p.loft([section(d,w) for d,w in stations],Y,smooth=True)

    for side in range(2):
        eye=mid(a[11+side])
        j=13+3*side
        front,back,lip=map(mid,a[j:j+3])
        k=3+4*side
        arm(a[k],hub,eye,34,26,stop=10,flare=True)
        arm(a[k+1],eye,front,24,18,inset=10)
        arm(a[k+2],hub,back,34,20,stop=7.5,flare=True)
        arm(a[k+3],back,lip,18,18,inset=8.4)
        # Recess the boss undersides to avoid coplanar faces with the arms.
        l,h=a[11+side]
        first=len(p.bm.faces)
        p.ring_solid(Y,(eye.x,eye.y,0),Z,rounded(l.z+.4,h.z,14.5,2),7,24)
        for face in list(p.bm.faces)[first:]:
            face.normal_update()
            if abs(face.normal.y)>.99:
                face.smooth=False
        for i in range(j,j+3):
            cx,cy,_=mid(a[i])
            base=(cx,cy,0)
            l,h=a[i]
            p.lathe(Y,base,Z,rounded(l.z+.4,h.z,12,2),24)
            l,h=a[i+6]
            foot=i==j+2
            shoulder=h.z-(4 if foot else 9)
            post(T,cx,cy,l.z,shoulder,8,24)
            if foot:
                post(Y,cx,cy,shoulder,h.z,9.5,24)
            else:
                p.lathe(R,base,Z,rounded(shoulder,h.z,9.5,1.5),24)
    l,h=a[25]
    p.span(Y,(l.x,l.y+3.5,l.z),h,2)
    p.span(N,(l.x+1,l.y,l.z+1),(h.x-1,l.y+3.5,h.z-1))

def peg(a):
    x,y,_=mid(a[0])
    l,h=a[0][0].z,a[0][1].z
    p.lathe(T,(x,y,0),Z,[(a[1][0].z,6.5),(l,6.5),(l+5,6.5)],32)
    y=round(y-.05,2)
    p.lathe(N,(x,y,0),Z,[(l,16.5),(h-2,16.5),(h-.586,15.914),(h,14.5)],32)

def bored(room,holes):
    l,h=room
    y=mid(holes[0]).y
    for side in (-1,1):
        edge=l.y if side<0 else h.y
        outline=[(l.x,edge),(l.x,y)]
        for x in sorted(mid(r).x for r in holes):
            outline.extend((x-16*math.cos(i*math.pi/8),y+side*16*math.sin(i*math.pi/8)) for i in range(9))
        outline.extend([(h.x,y),(h.x,edge)])
        p.prism(S,outline,'z',l.z,h.z,1.6)
    for hole in holes:
        x,y,_=mid(hole)
        sleeve(B,x,y,h.z,h.z+6,21,16)
        sleeve(G,x,y,l.z-8,l.z,21,16)
        cylinder(hole)

def lug(room,face,holes):
    l,h=room
    p.span(S,l,h,2)
    x=h.x if face>0 else l.x
    for y in holes:
        bolt((x,y,280),(face,0,0))
    return x

def hose(*points):
    p.sweep(R,kit.fillet(points,9,2),4,8)

def elbow(x,y,sign):
    p.rod(B,(x+sign*15,y,47),(x+sign*28,y,47),6,6)
    post(T,x+sign*23,y,45,58,5.8,6)
    return x+sign*23,y,56

def shelf(a):
    sign=1 if mid(a[0]).x>0 else -1
    for i in range(2):
        lug(a[i],sign*(1-2*i),[3300,3400,3600,3750])
    p.rod(B,(sign*486,3520,282),(sign*510,3520,282),9,10)
    for i in (2,5):
        bored(a[i],[a[i+1]])
        x,y,_=mid(a[i+1])
        t=elbow(x,y,-sign)
        hose((sign*503,3520,282),(sign*503,y,282),(sign*503,y,235),(t[0],y,235),t)
        p.box(S,(sign*503,(3520+y)/2,282),(32,10,12))

def clamp(room,sign):
    cylinder(room,False)
    x,y,_=mid(room)
    arc=[]
    for i in range(17):
        angle=.115+(math.tau-.23)*i/16
        arc.append([(x-sign*r*math.cos(angle),y+r*math.sin(angle),z)
                    for r,z in [(16,265),(23,265),(23,295),(16,295)]])
    p.loft(arc,S)
    for dy in [-5,5]:
        p.box(S,(x-sign*24,y+dy,280),(11,7,23))
    bolt((x-sign*24,y-8,280),(0,-1,0),6.5,6)
    p.rod(T,(x-sign*24,y-8,280),(x-sign*24,y+8,280),4,6)

def air(a):
    # Two rows of seven downward ports over the frame's service channel.
    def port(x,y):
        post(B,x,y,250,263.5,6,6)
        return [(x,y,252),(x,y,243)]
    for s,idx in [(-1,12),(1,23)]:
        for j in range(4):
            x,y,_=mid(a[idx+j*2])
            t=elbow(x,y,-s if j==2 else s)
            lane=t[0] if j!=1 else s*370
            row=[3590,3574,3558,3542][j]
            start=port(s*[72,48,72,48][j],row)
            hose(*start,(lane,row,243),(lane,3516,243),(lane,y,243),(lane,y,47 if j==1 else 56))
            if j==1:
                p.rod(B,(lane,y,47),(t[0],y,47),5,8)
            p.box(S,(lane,3510,246),(12,12,20))
        # Front rail feeds cross the room boundary in a straight ferrule
        lane=s*383
        hose(*port(s*24,3590),(lane,3590,243),(lane,3516,243),(lane,3120,243),(lane,3100,243))
        hose((lane,3100,243),(lane,3086,243),(s*233,3086,243),(s*233,3086,276))
        post(B,s*233,3086,264,279,6,8)
        for y in [3130,3350,3560]:
            p.box(S,(s*391.5,y,244),(22,10,12))
        hose(*port(s*24,3550),(s*24,3616,243),(s*398,3616,243),(s*398,3627.5,243),(s*398,3649,243),(s*398,3649,280))
        post(B,s*398,3649,254,267,6,8)
        p.box(S,(s*224,3620,248),(10,18,24))
    hose(*port(0,3590),(0,3600,243),(33,3600,243),(33,3627.5,243),(33,3648,243),(33,3648,280))
    post(B,33,3648,254,267,6,8)
    hose(*port(0,3542),(0,3520,243),(86,3520,243),(86,3360,243),(86,3360,60))
    p.rod(B,(68,3360,60),(91,3360,60),7,8)

def under(a):
    bored(a[0],[a[i] for i in (16,18,27,29)])
    for i in (2,3,8,41,43,44):
        if i==43:
            l,h=a[i]
            profile=[(l.y+4,l.z),(h.y-4,l.z),(h.y,l.z+4),(h.y,h.z-4),
                     (h.y-4,h.z),(l.y+4,h.z),(l.y,h.z-4),(l.y,l.z+4)]
            p.prism(G,[(z,y) for y,z in profile],'x',l.x,h.x,2)
        else:
            p.span(S,*a[i],2)
    mast(a[42],S)
    for s,i,j in [(-1,9,4),(1,20,6)]:
        x=lug(a[i],-s,[3150,3300,3350,3550,3600])
        lug(a[i+1],-s,[4000,4050])
        p.span(S,*a[i+2],2)
        for t in [j,j+1]:
            l,h=a[t]
            outline=[(l.z+2,l.y),(h.z-2,l.y),(h.z,l.y+2),(h.z,h.y-2),
                     (h.z-2,h.y),(l.z+2,h.y),(l.z,h.y-2),(l.z,l.y+2)]
            p.prism(S,outline,'x',l.x,h.x)
            clamp(a[12+2*(t-j)+(11 if s>0 else 0)],s)
        for t in [0,2,3,8,j,j+1]:
            l,h=a[t]
            p.rod(S,(x,l.y+3,h.z-1),(x,h.y-3,h.z-1),3,4)
        for y in [3294,3426]:
            p.rod(S,(s*70,y,252),(s*70,y,308),2,6)
    for i in range(31,41):
        l,h=a[i]
        x,_,z=mid(a[i])
        r=h.x-x
        p.lathe(T,(x,0,z),D,[(l.y-5,r),(l.y,r),(h.y,r),(h.y+5,r)],16)
        for y in [l.y-8,h.y+8]:
            bolt((x,y,235 if y<3096 else 265),(0,0,-1),5,4)
    air(a)

def plate(a):
    lo,hi=a[0]
    holes=rooms(dict(rooms=spec["void"][name]))
    for l,h in holes:
        l-=Vector((.25,.25,0))
        h+=Vector((.25,.25,0))
    # Merge identical uncut spans across adjacent horizontal bands.
    rows=sorted({lo.y,hi.y}|{q.y for hole in holes for q in hole})
    strips={}
    for y,b in zip(rows,rows[1:]):
        x=lo.x
        for l,h in sorted(holes,key=lambda pair: pair[0].x)+[(hi,hi)]:
            if l!=hi and (l.y>=b or h.y<=y):
                continue
            ends=strips.setdefault((x,l.x),[])
            if ends and ends[-1][1]==y:
                ends[-1][1]=b
            else:
                ends.append([y,b])
            x=h.x
    for (x,r),bands in strips.items():
        for y,b in bands:
            p.span(T,(x,y,lo.z),(r,b,hi.z-.5))
    for axis in (0,1):
        j=1-axis
        count=round((hi[axis]-lo[axis]-32)/200)
        for i in range(count):
            for side in (0,1):
                q=lo.copy()
                q[j]=hi[j]-16 if side else lo[j]+16
                q[axis]+=16+(hi[axis]-lo[axis]-32)*(i if side==0 else count-i)/count
                if all(not (l.x-8<q.x<h.x+8 and l.y-8<q.y<h.y+8) for l,h in holes):
                    post(T,q.x,q.y,hi.z-1.5,hi.z,7,10)

def build():
    global p,name,spec,frame
    frame=rooms(SPEC["hand_bench_under"]["nodes"]["Under_Frame"])
    for model in ("hand_bench_under","hand_bench_slots"):
        kit.reset()
        nodes={}
        spec=SPEC[model]
        for name,node in spec["nodes"].items():
            origin=Vector(node["at"])
            parent=node["parent"]
            relative=origin-Vector(spec["nodes"][parent]["at"]) if parent else origin
            p=kit.Part()
            a=rooms(node)
            with p.frame(MAST @ Matrix.Translation(-origin) @ Matrix.Scale(.001,4)):
                if name=="Under_Frame":
                    under(a)
                elif name.startswith("Under_Shelf"):
                    shelf(a)
                elif model.endswith("slots"):
                    plate(a)
                elif name.startswith("Lift"):
                    mast(a[0],T)
                elif name.startswith("Pin"):
                    ram(a[0],False)
                else:
                    globals()[name.split('_')[0].lower()](a)
            obj=kit.obj(name,p,at=at(*relative),parent=nodes.get(parent))
            nodes[name]=obj
            tris=sum(len(f.vertices)-2 for f in obj.data.polygons)
            if tris>node["most"] or name in ("Under_Frame","Under_Shelf_R","Slide_626","Spider"):
                print(name,tris,node["most"],flush=True)
        kit.export(model)
        print(model,kit.triangles(),(kit.OUT/(model+".glb")).stat().st_size,flush=True)



def pictures():
    folder=HERE/"work"/"under"
    folder.mkdir(exist_ok=True,parents=True)
    kit.reset()
    sc=bpy.context.scene
    for model in ("hand_bench_under","hand_bench_slots"):
        bpy.ops.import_scene.gltf(filepath=str(kit.OUT/(model+".glb")))
    objects={o.name:o for o in sc.objects}
    for k,a in SPEC["hand_bench_under"]["nodes"].items():
        move=a.get("move",{})
        objects[k].location+=Vector((move.get("x",0),move.get("s",0),
                                     move.get("z",0)+SPEC["lift"]*move.get("lift",0)))
    bpy.ops.mesh.primitive_plane_add(size=200)
    floor=bpy.context.object
    grey=bpy.data.materials.new("floor")
    grey.diffuse_color=(.23,.24,.255,1)
    floor.data.materials.append(grey)
    sc.world=bpy.data.worlds.new("sky")
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value=(.77,.85,1,1)
    bg.inputs[1].default_value=.85
    bpy.ops.object.light_add(type="SUN",location=(3,1,5))
    sun=bpy.context.object
    sun.rotation_euler=Vector((-3,2,-5)).to_track_quat('-Z','Y').to_euler()
    sun.data.energy=3.5
    sun.data.angle=.24
    sun.data.color=(1,.93,.82)
    bpy.ops.object.camera_add()
    cam=bpy.context.object
    sc.camera=cam
    cam.data.type="ORTHO"
    cam.data.clip_start=.002
    sc.render.engine="CYCLES"
    sc.cycles.samples=12
    sc.cycles.use_denoising=True
    sc.render.resolution_x,sc.render.resolution_y=900,600
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format="PNG"
    sc.view_settings.view_transform="AgX"
    sc.view_settings.look="AgX - Medium High Contrast"
    def shot(label,eye,target,width):
        cam.location=eye
        cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=width
        sc.render.filepath=str(folder/(label+".png"))
        bpy.ops.render.render(write_still=True)
    shot("assembly",(1.2,1.9,1.4),(0,3.50,.68),2.66)
    def isolate(prefixes):
        for k,o in objects.items():
            o.hide_render=not k.startswith(prefixes)
    isolate(("Slide_621_R","Shoe_621_R","Under_Frame"))
    objects["Shoe_621_R"].location.z-=.245
    shot("shoe",(.53,2.94,.63),(.20,3.377,.35),.302)
    isolate(("Spider","Peg_","Lift_4"))
    shot("spider",(.31,2.91,1.81),(0,3.36,1.43),.351)
    isolate(("Under","Slide","Lift","Spider","Peg","Shoe","Pin","Block"))
    shot("frame",(.92,1.82,.09),(0,3.53,.22),1.89)

if __name__=="__main__":
    if "--pictures" in sys.argv:
        pictures()
    else:
        build()
