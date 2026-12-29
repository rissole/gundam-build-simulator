"""Forearm oil manifold and valve gear, arm coordinates in mm."""
import sys
sys.path.insert(0, 'models/arms/src')
from arms import *
from math import sin, cos, pi, atan2, tan, acos, sqrt

r = Run('arms_tray')
r.relieve(381)
r.as_drawn(389, 'a ground spool')
r.as_drawn(390, 'a turned tube')
r.as_drawn(382, 'a turned oil tail')


def begin(obj, number):
    global o, origin
    o = obj
    origin = Vector(r.parts['AR-'+str(number)].at)
    r.body(o)


def position(v):
    return (v.co + origin) * 1000


def work(mesh, action):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    action(bm)
    bm.normal_update()
    bm.to_mesh(mesh)
    mesh.update()
    bm.free()


def bevel(size, select=lambda p, d: True, segments=1, mesh=None, limit=True):
    def edges(bm):
        bmesh.ops.dissolve_limit(bm, angle_limit=.0002, verts=list(bm.verts),
                                 edges=list(bm.edges))
        chosen = []
        for edge in bm.edges:
            a, b = map(position, edge.verts)
            if edge.calc_face_angle(0) > .55 and select((a+b)/2, (a-b).normalized()):
                chosen.append(edge)
        if chosen:
            bmesh.ops.bevel(bm, geom=chosen, offset=size/1000, segments=segments,
                            affect='EDGES', clamp_overlap=limit, profile=.5)
    work(o.data if mesh is None else mesh, edges)


def loft(axis, sections):
    # Closed parallel sections, including drafted walls and the lip of a pocket.
    verts, faces = [], []
    n = len(sections[0][1])
    for w, ring in sections:
        assert len(ring) == n
        j = len(verts)
        for a, b in ring:
            xyz = [a,b]
            xyz.insert('xyz'.index(axis), w)
            verts.append(r.local(o, tuple(x/1000 for x in xyz)))
        if j:
            for i in range(n):
                h = (i+1) % n
                faces.append((j-n+i, j-n+h, j+h, j+i))
    faces.extend([list(range(n)), list(range(j,j+n))])
    m = bpy.data.meshes.new('die')
    m.from_pydata(verts, [], faces)
    work(m, lambda bm: bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)))
    return m


def prism(axis, a, b, line):
    return loft(axis, [(a,line), (b,line)])


def rect(x, X, y, Y):
    return [(x,y), (X,y), (X,Y), (x,Y)]


def rounded(line, radius, steps=3):
    result = []
    for i, p in enumerate(line):
        c = Vector(p)
        a = (Vector(line[i-1])-c).normalized()
        b = (Vector(line[(i+1)%len(line)])-c).normalized()
        half = acos(max(-1,min(1,a.dot(b)))) / 2
        rad = radius[i] if isinstance(radius, tuple) else radius
        if not rad:
            result.append(p)
            continue
        centre = c + (a+b).normalized()*rad/sin(half)
        start = c + a*rad/tan(half) - centre
        angle = atan2(start.y, start.x)
        turn = (pi-2*half)*(1 if b.cross(a)>0 else -1)
        for t in range(steps+1):
            f = angle + turn*t/steps
            result.append((centre.x+rad*cos(f), centre.y+rad*sin(f)))
    return result


def replace(m):
    o.data.clear_geometry()
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def circle(x,y,radius,n=24):
    return [(x+radius*cos(i*2*pi/n),y+radius*sin(i*2*pi/n)) for i in range(n)]


def field(axis,face,depth,a,b,c,d,rad=10,draft=2,steps=3):
    def section(t):
        h = t*draft
        return face+t*depth, rounded(rect(a+h,b-h,c+h,d-h),rad-h,steps)
    return loft(axis,[section(-1/abs(depth)),section(1)])


def bed(obj):
    begin(obj,381)
    replace(prism('y',250,356,rect(-240,240,-4202,-3790)))
    bevel(4,lambda p,d: p.z > -4201 or abs(d.x)<.9)
    bevel(1.35,lambda p,d: p.z < -4201 and abs(d.x)>.9)
    def section(y,h):
        k = h*1.35/4
        return y,[(234,-4049+h),(339-.414*h,-4049+h),
                  (355-k,-4033+.414*k),(355-k,-3967-.414*k),
                  (339-.414*h,-3951-h),(234,-3951-h)]
    wing = loft('y',[section(280,4),section(284,0),section(351,0),section(355,4)])
    r.join(o,wing)

    # Split the core along two oil headers and a central spine.
    bosses = [(-138.6,-3965,34),(125,-3965,34),(-80,-4050,34),
              (65,-4050,34),(0,-4143,58)]
    bosses += [(x,z,32) for x in (-202,202) for z in (-3916,-4122)]
    for a,b in [(-205,-7),(7,205)]:
        for c,d in [(-4182,-4057),(-4043,-3972),(-3958,-3810)]:
            die = field('y',250,26,a,b,c,d,13)
            for x,z,rad in bosses:
                if a-rad<x<b+rad and c-rad<z<d+rad:
                    trim(die,loft('y',[(248,circle(x,z,rad+.1)),(278,circle(x,z,rad+2.5))]))
            if c == -4182:
                trim(die,prism('y',248,278,rect(-58,58,-4190,-4143)))
            r.cut(o,die)

    for a,b,c,d in [(-190,-150,-3888,-3844),(150,190,-3888,-3844),
                    (-222,-156,-4096,-4026),(-222,-156,-4012,-3942),
                    (150,222,-3980,-3942),(150,222,-4096,-4020)]:
        r.cut(o,field('y',356,-16,a,b,c,d))
    r.cut(o,field('y',356,-9,-104,104,-3949,-3917))
    for s in (-1,1):
        ends = [(-4132,-4058),(-3942,-3868)]
        if s<0:
            ends.append((-4044,-3956))
        for a,b in ends:
            r.cut(o,field('x',240*s,-10*s,262,344,a,b))
        for z,h in [(-4202,12),(-3790,-12)]:
            r.cut(o,field('z',z,h,*sorted([92*s,224*s]),262,318))
    for s in (-1,1):
        def wing_core(t):
            h = 2*t
            return 280+t*14,rounded([(256+h,-4000+s*(7+h)),(344-h,-4000+s*(7+h)),
                                     (344-h,-4000+s*(18-.414*h)),(324-.414*h,-4000+s*(38-h)),
                                     (256+h,-4000+s*(38-h))],8-h)
        r.cut(o,loft('y',[wing_core(-.1),wing_core(1)]))
    def split(bm):
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    work(o.data,split)
    r.holes(o)
    work(o.data,split)




def trim(mesh,cutter):
    part = o.data
    try:
        o.data = mesh
        r.cut(o,cutter)
    finally:
        o.data = part

def valve(obj,ram):
    begin(obj,388 if ram else 387)
    z = -3870 if ram else -4000
    bevel(3)
    for s in (-1,1):
        # Core the spaces between the vertical webs. The curved top of
        # each core follows the barrel where it emerges from the flank.
        face = z+42*s
        for upper in (False,True):
            fins = ([-28,28] if ram else []) if upper else ([-56,0,56] if ram else [-56,-28,0,28,56])
            for a,b in zip([-60]+[x+6 for x in fins],[x-6 for x in fins]+[60]):
                if b-a<10:
                    continue
                low,high = (480,526) if upper else (370,480)
                tool = field('z',face,-14*s,a,b,low,high,min(10,(b-a)/2-1),1.8,2)
                # Circular crown tangent to the original flank.
                trim(tool,prism('x',-65,65,circle(480,z+19*s,22,24)))
                r.cut(o,tool)
        r.cut(o,field('x',92*s,-8*s,370,440,z-26,z+26))
        # Face off around the tube seat, leaving a clean raised annulus.
        die = loft('x',[(s*x,circle(480,z,rad)) for x,rad in [(93,33),(90,30)]])
        trim(die,loft('x',[(s*x,circle(480,z,rad)) for x,rad in [(94,24),(89,29)]]))
        r.cut(o,die)
    if ram:
        for a,b in [(-58,-48),(-8,8),(48,58)]:
            r.cut(o,field('y',540,-8,a,b,z-26,z+26,3,1,2))
    else:
        r.cut(o,field('y',540,-12,-56,56,z-22,z+22))
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: abs(n.x)>.999 and abs(p.x)>.0919 and
            (p.y*1000-480)**2+(p.z*1000-z)**2<29**2)

def twist(obj):
    valve(obj,False)


def ram_block(obj):
    valve(obj,True)


r.shape(381,bed)
r.shape(387,twist)
r.shape(388,ram_block)

def board(obj):
    begin(obj,385)
    # Outline of the laminate, including the right branch.
    line = [(-141,-4198),(141,-4198),(141,-4180),(140,-4180),
            (140,-4009),(261,-4009),(261,-3991),(140,-3991),
            (140,-3825),(116,-3825),(116,-4180),(-116,-4180),
            (-116,-3825),(-140,-3825),(-140,-4180),(-141,-4180)]
    replace(prism('y',356,364,line))
    bevel(1.42,lambda p,d: abs(d.y)<.1,limit=False)
    contact = prism('y',340,357,rect(250,270,-4008,-3992))
    bevel(1.42,mesh=contact)
    r.join(o,contact)
    # Recess either side of the copper and keep the screw pads whole.
    def track(a,b,c,d,vertical=False):
        r.cut(o,prism('y',362,365,rect(a,b,c,d)))
        pad = rect(a+6,b-6,c,d) if vertical else rect(a,b,c+4,d-4)
        r.join(o,prism('y',360,363.8,pad))
    for x in (-128,128):
        track(x-9,x+9,-4173,-3844,True)
    track(-118,118,-4195,-4183)
    track(140,258,-4006,-3994)

    def spring(x,z,s):
        def section(y,a,b,d,t=0):
            lo,hi = sorted((z+s*(5-t),z+s*(d+t)))
            h = 1.31
            if b-a>7:
                return y,rect(a,b,lo,hi)
            if a<x:
                return y,[(a+h,lo),(b,lo),(b,hi),(a+h,hi),(a,hi-h),(a,lo+h)]
            return y,[(a,lo),(b-h,lo),(b,lo+h),(b,hi-h),(b-h,hi),(a,hi)]
        r.join(o,loft('y',[section(y,x-8,x+8,-5) for y in (363,380)]))
        for a in (x-8,x+1.5):
            r.join(o,loft('y',[section(y,a,a+6.5,d,t) for y,d,t in
                              [(379,-5,0),(386,-1,0),(438,-1,0),
                               (444,-5,0),(446,-5,2)]]))
    for x in (-128,128):
        for z in (-3870,-4000,-4130):
            spring(x,z,1 if z>=-4000 else -1)
    work(o.data,lambda bm:bmesh.ops.dissolve_limit(bm,angle_limit=.001,
         verts=list(bm.verts),edges=list(bm.edges)))
    r.holes(o)
    def copper(p,n):
        x,y,z = p*1000
        return y>364.01 or (n.y>.999 and abs(y-363.8)<.02)
    r.paint(o,'K.Copper',copper)


r.shape(385,board)


def point(axis,w,u,v):
    xyz = [u,v]
    xyz.insert('xyz'.index(axis),w)
    return r.local(o,tuple(x/1000 for x in xyz))


def lathe(axis,u,v,profile,n=24):
    rings = []
    verts = []
    for w,rad in profile:
        sides = n(rad) if callable(n) else n
        rings.append(list(range(len(verts),len(verts)+sides)))
        verts.extend(point(axis,w,x,y) for x,y in circle(u,v,rad,sides))
    faces = []
    for a,b in zip(rings,rings[1:]+rings[:1]):
        i = j = 0
        while i<len(a) or j<len(b):
            ia,jb = (i+1)*len(b),(j+1)*len(a)
            edge = [a[i%len(a)],b[j%len(b)]]
            if jb<=ia:
                j += 1
                edge.append(b[j%len(b)])
            if ia<=jb:
                i += 1
                edge.append(a[i%len(a)])
            faces.append(edge)
    m = bpy.data.meshes.new('turn')
    m.from_pydata(verts,[],faces)
    work(m,lambda bm:bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)))
    return m


def thread(a,b,rad,count,depth=.5):
    pitch = (b-a)/count
    return [(a+pitch*(i//2)+(i%2)*(.46 if rad==8 else 1.5 if rad==12 else .55),rad-(i%2)*depth) for i in range(2*count+1)]


def handle(obj):
    begin(obj,396)
    # A quarter of a sphere closes the two intersecting round bars.
    # At the inside bend the two sets of generators meet on the mitre.
    sections = []
    for s in (-1,1):
        z = -4000+164*s
        end = [[(257,300+y,z+s*x) for x,y in circle(0,0,20)]]
        end.append([(403,300+y,z+s*x) for x,y in circle(0,0,20)])
        for i in range(4):
            a = i*pi/6
            ring = []
            for x,y in circle(0,0,20):
                if x <= .001:
                    dx = dz = x
                else:
                    radius = min(x,18/(sin(a)+cos(a)))
                    dx,dz = radius*sin(a),radius*cos(a)
                ring.append((425+dx,300+y*(1.10 if x>=-.001 else 1),z+s*dz))
            end.append(ring)
        end.append([(425+x,300+y,z-22*s) for x,y in circle(0,0,20)])
        sections += end if s<0 else end[::-1]
    m = bpy.data.meshes.new('bend')
    verts = [point('x',*p) for ring in sections for p in ring]
    faces = [list(range(24)),list(range(len(verts)-24,len(verts)))]
    for j in range(24,len(verts),24):
        for i in range(24):
            a,b = j+i,j+(i+1)%24
            faces.append((a-24,b-24,b,a))
    m.from_pydata(verts,[],faces)
    def clean(bm):
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)==4])
    work(m,clean)
    replace(m)
    for z in (-4164,-3836):
        foot = loft('x',[(x,rounded(rect(255+h,345-h,z-19+h,z+19-h),15-h,2))
                         for x,h in [(240,1.5),(241.5,0),(256.5,0),(258,1.5)]])
        r.join(o,foot)
    for i in range(8):
        a = (i+.5)*pi/4
        def flute(rad,width,length):
            return [(425+rad*cos(a)-d*sin(a),300+rad*sin(a)+d*cos(a),-4000+z)
                    for d,z in [(-width,-length+3),(0,-length),(width,-length+3),
                                (width,length-3),(0,length),(-width,length-3)]]
        m = bpy.data.meshes.new('flute')
        m.from_pydata([point('x',*p) for p in flute(17.5,3.6,107)+flute(22,6.5,113)],[],
                      [list(range(6)),list(range(6,12))]+
                      [(k,(k+1)%6,(k+1)%6+6,k+6) for k in range(6)])
        work(m,lambda bm:bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)))
        r.cut(o,m)
    r.holes(o)


def eye(obj):
    begin(obj,395)
    replace(lathe('x',400,-3814,[(-178,22.8),(-173.8,27),(-164.2,27),(-160,22.8),
                                 (-160,19.2),(-164.2,15),(-173.8,15),(-178,19.2)]))
    def stem(profile,n):
        return loft('y',[(y,circle(-169,-3814,rad,n)) for y,rad in profile])
    r.join(o,stem([(356,15),(380,15)],24))
    profile = [(330,6.5)]
    profile += [(331.5+22.5*i/14,6.5 if i%2 else 8) for i in range(15)]
    r.join(o,stem(profile+[(354,6.5),(357,6.5)],24))
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: p.y<.3558)        # the thread screws into the bed: bare, not painted


r.shape(396,handle)
r.shape(395,eye)

def winding(obj):
    begin(obj,393)
    profile = [(101,32.5),(102.5,34),(105,34),(106.2,32.5)]
    profile += [(110.8+(i//2)*10.4+(i%2)*.65,33.9 if i%2==0 else 33.1) for i in range(7)]
    profile += [(147.8,32.5),(149,34),(151.5,34),(153,32.5),
                (153,18.2),(101,18.2)]
    replace(lathe('x',480,-3870,profile,24))
    arc = [(480-34*cos(a),-3870+34*sin(a)) for a in (-.207,-.104,0,.104,.207)]
    r.join(o,prism('x',118,138,arc+[(449,-3863),(449,-3877)]))
    r.holes(o)
    r.paint(o,'K.Frame',lambda p,n: (p.x<.10501 or p.x>.14899) and
            (abs(n.x)>.001 or (p.y-.480)**2+(p.z+3.87)**2>.03**2))
    r.paint(o,'K.Steel',lambda p,n:.11799<p.x<.13801 and p.y<.449 and n.y<-.9)


def tube(obj):
    begin(obj,390)
    profile = [(82,16.5)]
    for start,end,turns in [(83.5,91,2),(146,159.5,4)]:
        profile += [(start+(end-start)*i/(2*turns),16.2 if i%2 else 18)
                    for i in range(2*turns+1)]
    profile.append((161,16.5))
    replace(loft('x',[(x,circle(480,-3870,rad)) for x,rad in profile]))
    def hexagon(x,rad):
        corners = [Vector(p) for p in circle(480,-3870,rad,6)]
        return x,[p+(corners[(i+d)%6]-p).normalized() for i,p in enumerate(corners) for d in (-1,1)]
    r.join(o,loft('x',[hexagon(x,rad) for x,rad in
                       [(92,23.9),(93,25.4034),(100,25.4034),(101,23.9)]]))
    r.holes(o)


def spool(obj):
    begin(obj,389)
    half = []
    for a,b in [(22,34),(72,88)]:
        half.extend([(a-2,6),(a,12)])
        for i in (1,2,3):
            x = a+(b-a)*i/4
            half.extend([(x-.4,12),(x,11.5),(x+.4,12)])
        half.extend([(b,12),(b+2,6)])
    half.extend([(104,6),(106,11),(125,11),(125,2)])
    replace(lathe('x',480,-3870,[(-x,h) for x,h in reversed(half)]+half,lambda rad: 22 if rad>6 else 16))
    r.holes(o)


def spigot(obj):
    begin(obj,382)
    profile = [(204,9),(206,11),(250,11),(250,17.2),(250.8,18),(253.2,18),(254,17.2)]
    profile += [(254+11.5*i/8,10.5 if i%2 else 12) for i in range(9)]
    profile += [(267,10.5),(267,7),(204,7)]
    replace(lathe('y',-138.6,-3965,profile,24))
    r.holes(o)


r.shape(393,winding)
r.shape(390,tube)
r.shape(389,spool)
r.shape(382,spigot)

r.finish()
