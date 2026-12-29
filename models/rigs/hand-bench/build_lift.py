"""Hand bench lifting head, in mast metres. --blocks exports the fit fixture to work/lift."""
import sys, math
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(s)
s.loader.exec_module(kit)
kit.PALETTE["nylon"] = ("e6e2d6", 0, .55, 0)
kit.OUT = HERE/"output"
sys.path.insert(0, str(HERE))
import spec_lift as D
from math import cos, sin, pi
Y,T,S,B,G,R,N = "yellow","steel","slate","bronze","graphite","rubber","nylon"
X,F,Z = D.X,D.Y,D.Z
plain = "--blocks" in sys.argv
WORK = HERE/"work/lift"
WORK.mkdir(parents=True,exist_ok=True)
if plain: kit.OUT = WORK
name = "hand_bench_lifting_head"

def cast(p, mat, a, b, r=.004):
    p.span(mat,a,b,min(r,min(v-u for u,v in zip(a,b))*.22))

def primitive(p,n,q,mat):
    if q[0]=="box":
        cast(p,mat,*q[1:],r=0 if n in ("Slide","Trip") else .002)
    elif q[0]=="rod":
        _,a,d,h,r,bore,count=q
        if bore: ring(p,mat,a,d,[(0,r),(h,r)],bore,count)
        else: p.lathe(mat,a,d,[(0,r),(h,r)],count)
    elif q[0]=="lathe": p.lathe(mat,*q[1:])
    elif q[0]=="prism":
        _,pts,axis,a,b=q
        p.prism(mat,[(y,x) for x,y in pts] if axis=="x" else pts,axis,a,b)

def ring(p,m,a,d,profile,bore,count=32):
    start=len(p.bm.faces)
    p.ring_solid(m,a,d,profile,bore,count)
    faces=list(p.bm.faces)[start:]
    for i,(u,v) in enumerate(zip(profile,profile[1:]+[profile[-1]])):
        if u[0]==v[0]:
            for f in faces[i*count:(i+1)*count]: f.smooth=False
    for f in faces[-count:]: f.smooth=False

RUN=D.spec()["bridge_run"]
def coil(p,draw):
    # Keep the same phase and vertex order as the air line pays out.
    turns=18 if plain else 19
    radius,tube=(.024,.0048) if plain else (.022,.006)
    rings=[]
    for i in range(20*turns+1):
        t=i/(20*turns)
        a=2*pi*turns*t
        y=4.738+(.266-RUN*draw)*t
        z=2.571-4*(.0031+.0969*draw)*t*(1-t)
        for_ring=[]
        for j in range(8):
            r=radius+tube*cos(j*pi/4)
            for_ring.append((.875+r*cos(a),y+tube*sin(j*pi/4),z+r*sin(a)))
        rings.append(for_ring)
    def end(y):
        return [(.875+radius+tube*cos(j*pi/4),y,2.571-tube*sin(j*pi/4)) for j in range(8)]
    p.loft([end(4.73),end(4.732),*rings,end(5.010-RUN*draw),end(5.012-RUN*draw)],R,True)

def material(n,i,j):
    if n.startswith("Pilot"): return B if not i else T
    if n.startswith("Leg_") and n!="Leg_Clamp": return T if i in (0,4) else N if (i,j)==(1,1) else Y
    if n=="Rise": return T if i<4 else Y
    if n=="Head_Base": return "deep_slate" if i in (4,5,6,14) else T if i in (7,8) else Y
    if n=="Air": return R if i>=8 else "deep_slate"
    if n.startswith("Grip_"): return [Y,G,Y,T,B][i]
    if n=="Grip": return G if i==2 else Y
    if n.startswith("Cord"): return R
    return {"Slide":T,"Squeeze":G,"Leg_Clamp":"deep_slate","Rocker":Y}.get(n,T)

def build(n,d,draw=False):
    p=kit.Part()
    with p.frame(kit.rot(X,-90) @ kit.move(*(-Vector(d["at"])))):
        if n=="Coil": coil(p,draw)
        else:
            for i,g in enumerate(d["groups"]):
                if not plain and detail(p,n,i,g): continue
                for j,q in enumerate(g): primitive(p,n,q,material(n,i,j))
            for q in d["more"]: primitive(p,n,q,T if q[0]=="rod" or n=="Rise" else Y)
            if not plain: finish(p,n)
    return p

def section(a,b,c,d,r):
    """Rounded rectangle, clockwise through the same four quarters at every station."""
    return [(x+r*cos((k+j/4)*pi/2),y+r*sin((k+j/4)*pi/2))
            for k,(x,y) in enumerate(((b-r,d-r),(a+r,d-r),(a+r,c+r),(b-r,c+r)))
            for j in range(5)]

def casting(p,mat,axis,stations):
    # Each station gives the distance, four limits across the arm, and corner radius.
    point = lambda u,v,w: (u,w,v) if axis=="s" else (w,u,v) if axis=="x" else (u,v,w)
    first=len(p.bm.faces)
    p.loft([[point(u,v,w) for u,v in section(*bounds)] for w,*bounds in stations],mat)
    for j,face in enumerate(list(p.bm.faces)[first:-2]):
        face.smooth = j%5 != 0

def roundbox(p,mat,a,b,r,bevel):
    x,y,z=a
    u,v,w=b
    casting(p,mat,"z",[(h,x+k,u-k,y+k,v-k,r-k) for h,k in
            ((z,bevel),(z+bevel,0),(w-bevel,0),(w,bevel))])

def bolt(p,base,axis,r,h):
    p.hexa(T,base,axis,r,h,embed=.0003)

def flange(p,base,axis,r,h,mat=S,count=4):
    a,u,v=kit.basis(axis)
    p.lathe(mat,base,axis,[(0,r),(.75*h,r),(h,r-.002)],32)
    for i in range(count):
        theta=2*pi*(i+.5)/count
        bolt(p,Vector(base)+h*a+.72*r*(u*cos(theta)+v*sin(theta)),axis,r*.155,.004)

def detail(p,n,i,g):
    q=g[0]
    if n=="Head_Base":
        if i in (9,10):
            k=1 if i==10 else -1
            # Shoulder at the gearbox, neck through the span, wide again at the sleeve.
            casting(p,Y,"s",[(s,*sorted((k*a,k*b)),2.55-h,2.55+h,r) for s,a,b,h,r in
                [(4.48,.238,.292,.037,.006),(4.483,.235,.295,.040,.009),(4.54,.235,.295,.040,.009),
                 (4.566,.240,.295,.036,.010),(4.61,.243,.295,.035,.011),
                 (4.80,.243,.295,.035,.011),(4.86,.24,.295,.037,.01),
                 (4.915,.235,.295,.04,.009),(4.9374,.235,.295,.04,.009),(4.9404,.238,.292,.037,.006)]])
            # Radiused inside transition to the transverse beam.
            p.prism(Y,[(k*x,y) for x,y in [(.235,4.48),(.235,4.54),(.232,4.52),
                (.224,4.503),(.211,4.491),(.195,4.484),(.175,4.48)]],"z",2.514,2.586,.0018)
            return True
        if i==13:
            casting(p,Y,"x",[(x,D.tip-r,D.tip+r,2.55-h,2.55+h,.008)
                for x,r,h in [(-.24,.027,.037),(-.237,.03,.04),(-.195,.03,.04),(-.125,.024,.032),
                              (.125,.024,.032),(.195,.03,.04),(.237,.03,.04),(.24,.027,.037)]])
            return True
        if i in (11,12):
            a=q[1]
            ring(p,Y,a,Z,[(0,.050),(.003,.053),(.090,.053),(.11,.051),(.14,.047),
                (.234,.047),(.248,.049),(.255,.053),(.276,.053),(.28,.049)],D.AIR_LEG,48)
            for z,axis in ((2.5,(0,0,-1)),(2.78,Z)):
                ring(p,B,(*a[:2],z),axis,[(0,.048),(.005,.048),(.007,.046)],D.AIR_LEG,48)
            return True
        if i==5:
            a=q[1]
            p.lathe("deep_slate",a,Z,[(0,.042),(.014,.042),(.022,.038),(.139,.038),(.145,.041),
                            (.155,.041),(.165,.037),(.172,.029),(.175,.022)],36)
            for t in range(4):
                theta=t*pi/2+pi/4
                bolt(p,(a[0]+.032*cos(theta),a[1]+.032*sin(theta),2.856),Z,.005,.004)
            return True
        if i==4:
            roundbox(p,"deep_slate",*q[1:],.025,.004)
            return True
        if i in (7,8):
            ring(p,T,q[1],Z,[(0,.022),(.012,.022),(.018,.019),(.075,.019),(.08,.022),(.088,.022),(.09,.020)],q[5])
            return True
    if n=="Rise" and i in (10,11,12):
        roundbox(p,Y,*q[1:],.008,.002)
        return True
    if n in ("Leg_R","Leg_L"):
        k=1 if n=="Leg_R" else -1
        if i==0:
            ring(p,T,q[1],Z,[(.003,.038),(q[3],.038)],.030,40)
            return True
        if i==1:
            for j,part in enumerate(g):
                roundbox(p,N if j==1 else Y,*part[1:],.008 if j!=2 else .004,.00065 if j else .002)
            return True
        if i==2:
            casting(p,Y,"x",[(k*x,D.tip-r,D.tip+r,D.under,D.under+h,.004)
                for x,r,h in [(.195,.026,.009),(.21,.027,.011),(.225,.028,.017),(.24,.028,.027),
                              (.25,.028,.03),(.285,.028,.03)]])
            return True
    if n=="Feeler" and i==1:
        p.lathe(T,q[1],F,[(0,.005),(q[3]-.003,.005)],16)
        return True
    if n=="Grip":
        if i==0:
            ring(p,Y,q[1],Z,[(0,.047),(.003,.051),(.012,.053),(.048,.053),(.057,.051),(.06,.047)],q[5])
        elif i==2:
            p.lathe(G,q[1],Z,[(0,.014),(.003,.018),(.012,.018),(.02,.016),(.12,.016),
                                (.131,.018),(.166,.018),(.167,.017)],28)
        else: return False
        return True
    if n.startswith("Grip_") and i==0:
        p.lathe(Y,q[1],q[2],[(0,.029),(.002,.032),(.007,.032),(.01,.031),(.056,.009),(.063,.006),(.07,.005)],32)
        return True
    if n=="Air" and i>=8:
        a,b=q[1:]
        along=1 if i in (8,10,12) else 0
        for z in ((2.568,) if i==12 else (2.553,2.583)):
            start=Vector(((a[0]+b[0])/2,(a[1]+b[1])/2,z))
            start[along]=a[along]
            p.lathe(R,start,(X,F)[along],[(0,.0065),(b[along]-a[along],.0065)],12)
        if i==12:
            # Saddles on the outside of the push handle.
            for y in (4.748,4.92,5.095):
                cast(p,"deep_slate",(.97,y-.007,2.547),(.987,y+.007,2.589),.0015)
                for z in (2.553,2.583):
                    bolt(p,(.987,y,z),X,.005,.0009)
        return True
    return False

def finish(p,n):
    if n=="Head_Base":
        # Inspection plugs on the bottom, through bolts at the parting faces.
        for k in (-1,1):
            for y in (4.21,4.45):
                for z in (2.532,2.659):
                    bolt(p,(.295*k,y,z),(k,0,0),.013,.009)
            for x in (.087,.264):
                for z in (2.524,2.602):
                    bolt(p,(k*x,4.18,z),(0,-1,0),.011,.008)
            for y in (4.225,4.435):
                ring(p,B,(k*.205,y,2.5),(0,0,-1),[(0,.032),(.007,.032),(.009,.029)],.0124)
                for dx in (-.024,.024):
                    bolt(p,(k*.205+dx,y,2.493),(0,0,-1),.005,.004)
            for z in (2.527,2.573):
                bolt(p,(k*.295,4.50,z),(k,0,0),.011,.008)
            for x in (.07,.165):
                bolt(p,(k*x,4.48,2.656),F,.012,.008)
        flange(p,(0,4.33,2.5),(0,0,-1),.042,.007)
    if n=="Rise":
        for k in (-1,1):
            for y in (4.225,4.435):
                bolt(p,(k*.232,y,1.7574),(k,0,0),.008,.006)
                for z in (3.444,3.476):
                    bolt(p,(k*.2875,y,z),(k,0,0),.011,.007)
    if n in ("Leg_R","Leg_L"):
        x=D.NODES[n]["at"][0]
        a=(x,D.tip,D.under-.020)
        p.lathe(Y,a,Z,[(.0015,.043),(.005,.047),(.041,.047),(.052,.045),(.057,.044),(.059,.042)],32)
        side=1 if x>0 else -1
        bolt(p,(x+side*.045,D.tip,D.under+.006),(side,0,0),.011,.003)
        bolt(p,(x,D.tip+.045,D.under+.006),F,.011,.003)
        for j in range(4):
            a=pi/4+j*pi/2
            bolt(p,(x+.041*cos(a),D.tip+.041*sin(a),D.under+.039),Z,.004,.004)
        p.lathe(S,(x,D.tip,D.high+.014),Z,[(0,.032),(.006,.032),(.008,.03)],24)
        bolt(p,(x,D.tip,D.high+.022),Z,.011,.005)
    if n=="Grip":
        flange(p,(D.LX,D.tip-.047,D.under+D.L.HUB),(0,-1,0),.019,.011)
        flange(p,(D.LX,D.tip+.3,D.under+.03),(0,0,-1),.016,.002,G,0)
    if n=="Feeler":
        p.lathe(N,(.832,4.884,2.575),F,[(0,.007),(.002,.008),(.008,.008),(.0115,.005)],16)
    if n=="Leg_Clamp":
        for x in (.755,.855):
            for z in (2.416,2.444):
                for y,k in ((5.012,-1),(5.128,1)):
                    bolt(p,(x,y,z),(0,k,0),.008,.005)
    if n=="Air":
        cast(p,"deep_slate",(.89,4.711,2.56),(.913,4.73,2.582),.002)
        for x,y in ((.918,4.515),(.697,4.515),(.697,4.383)):
            for z in (2.553,2.583):
                p.lathe(B,(x,y,z-.007),Z,[(0,.0068),(.014,.0068)],8)
        for x in (.415,.615):
            cast(p,"deep_slate",(x-.008,4.376,2.543),(x+.008,4.393,2.593),.001)
        for y in (4.63,4.71,5.15,5.21):
            bolt(p,(.9475,y,2.63),Z,.007,.005)
        for x,k,ys in ((.913,-1,(4.626,4.714)),(.982,1,(4.626,4.714,5.14,5.22))):
            for y in ys:
                for z in (2.521,2.597):
                    bolt(p,(x,y,z),(k,0,0),.007,.004)
        for x,k in ((.925,-1),(.97,1)):
            bolt(p,(x,5.18,2.487),(k,0,0),.008,.004)

kit.reset()
objects={}
for n,d in D.NODES.items():
    parent=d["parent"]
    x,y,z=Vector(d["at"])-Vector(D.NODES[parent]["at"] if parent else (0,0,0))
    obj=objects[n]=kit.obj(n,build(n,d),at=(x,z,-y),parent=objects.get(parent))
    if n=="Coil" or n.startswith("Pilot"):
        obj.shape_key_add(name="Basis")
        key=obj.shape_key_add(name="drawn")
        if n=="Coil":
            mesh=build(n,d,True).mesh("extended")
            for point,v in zip(key.data,mesh.vertices): point.co=v.co
            bpy.data.meshes.remove(mesh)
        else:
            for point in key.data:
                if point.co.z<.04: point.co.y-=math.copysign(D.L.SPREAD,point.co.y)
kit.export(name)
