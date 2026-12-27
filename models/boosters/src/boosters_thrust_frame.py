"""Group 01. Dimensions in booster millimetres, engine upright."""
import sys
from math import acos, atan2, cos, hypot, pi, sin, tan
sys.dont_write_bytecode = True
sys.path.insert(0, 'models/boosters/src')
from boosters import *

r = Run('boosters_thrust_frame')
r.relieve(201)


# Section and die helpers adapted from chest_base_mounts.
def begin(number):
    global o, origin
    key = 'BP-' + str(number)
    o = r[key]
    origin = Vector(r.parts[key].at)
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


def steel(test):
    r.paint(o, 'K.Steel', lambda p,n: test(Vector(p)*1000, Vector(n)))


def circle(u, v, radius, n=24):
    return [(u+radius*cos(i*2*pi/n), v+radius*sin(i*2*pi/n)) for i in range(n)]


def turned(axis, u, v, profile, n=24):
    return loft(axis, [(w, circle(u, v, radius, n)) for w, radius in profile])


def offset(line, amount):
    # Parallel cutter paths, including re-entrant corners at bearing pads.
    pts = list(map(Vector, line))
    if sum(a.cross(b) for a,b in zip(pts, pts[1:]+pts[:1])) < 0:
        amount = -amount
    result = []
    for i, c in enumerate(pts):
        a = (c-pts[i-1]).normalized()
        b = (pts[(i+1)%len(pts)]-c).normalized()
        result.append(c + Vector((a.y+b.y, -a.x-b.x))*amount/(1+a.dot(b)))
    return result


def raised(axis, face, height, outline, edge=2):
    d = 1 if height > 0 else -1
    return loft(axis, [(face-2*d, outline), (face+height-d*edge, outline),
                       (face+height, offset(outline,-edge))])


def rib(a, b, width=16, foot=0):
    a,b = Vector(a),Vector(b)
    v = (b-a).normalized()
    t = Vector((-v.y,v.x))*width/2
    return [a-t, b-t*(1+foot), b+t*(1+foot), a+t]


def mirror(line, s):
    return [(s*u,v) for u,v in line]


def merge_planes():
    work(o.data,lambda bm: bmesh.ops.dissolve_limit(
        bm, angle_limit=.0002, verts=list(bm.verts), edges=list(bm.edges)))


def split_corners():
    # Split twisted remnants where boolean intersections meet the bevel.
    def split(bm):
        faces = [f for f in bm.faces if len(f.verts)>3 and
                 any(abs((v.co-f.verts[0].co).dot(f.normal))>1.e-6 for v in f.verts)]
        if faces:
            bmesh.ops.triangulate(bm,faces=faces)
    work(o.data,split)


def draft(axis, w, bottom, line, inset=2):
    return loft(axis,[(w,line),(bottom,offset(line,-inset))])


def flange():
    begin(201)
    # The two faces share the same radial web layout. Stop the lower
    # cutter short of the rail feet, and the upper one at the bolt lands.
    for x in (-1,1):
        for y in (-1,1):
            def quadrant(points):
                return [(x*u,y*v) for u,v in points]
            # Straight spokes: one through each pair of screws to its corner,
            # one block over the two screws of the side plate.
            if y>0:
                fields = [[(65,390),(373,389),(201,224),(118,277),(65,294)],
                          [(235,189),(409,356),(487,278),(487,158),(257,158)],
                          [(301,42),(610,42),(610,138),(268,138)]]
            else:
                fields = [[(65,510),(373,508),(138,277),(65,295)],
                          [(175,247),(409,476),(487,398),(487,158),(257,158)],
                          [(301,42),(530,42),(530,138),(268,138)],
                          [(571,158),(612,158),(612,273),(571,314)]]
            for poly in fields:
                r.cut(o,draft('z',192,185,quadrant(rounded(poly,10,2)),3))
            # Bottom bays terminate at the air seal, either side of the
            # spoke towards the corresponding corner of the octagon.
            C = [(297,10),(543,10),(465,116),(355,200),(247,172),(280,106)]
            D = [(239,189),(354,221),(440,262),(156,262),(203,226)]
            if y<0:
                C = [(298,29),(529,113),(450,230),(334,293),(225,201),(274,125)]
                D = [(209,216),(344,391),(65,391),(65,294),(145,268)]
            for poly in (C,D):
                r.cut(o,draft('z',163,175,quadrant(rounded(poly,tuple(12 if i in (0,2) else 0 for i in range(len(poly))),1)),4))
    r.holes(o)
    split_corners()
    steel(lambda p,n: -.98<n.z<-.95)


flange()


def shell(axis, u, v, profile, n):
    # Closed lathe section. Share vertices across shoulders and the bore.
    mesh = turned(axis,u,v,profile,n)
    def close(bm):
        bm.verts.ensure_lookup_table()
        a,b = list(bm.verts)[:n],list(bm.verts)[-n:]
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if len(f.verts)==n],context='FACES_ONLY')
        for i in range(n):
            bm.faces.new((a[i-1],a[i],b[i],b[i-1]))
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    work(mesh,close)
    return mesh


def axle():
    begin(203)
    # Sweep between the two full-diameter lands on the journal.
    r.cut(o,shell('x',0,0,[(639,152),(645,148),(651,145.5),(739,145.5),
                           (745,147),(752,152)],44))
    bevel(5,lambda p,d: p.x>899)
    r.holes(o)
    # Radiused lip within the shoulder, a wide relief just behind it.
    r.join(o,shell('x',0,0,[(486,70),(484,70),(483,73),(479,73),(478,70),
                           (476,72),(476,77),(478,80),(482,80),(486,84)],32))
    split_corners()


axle()


def nut():
    begin(206)
    # Scallops are indexed off the push screws, with a crest at the tooth.
    grip = []
    for i in range(40):
        a = 2*pi*i/40
        rad = (148,147,142.5,147)[i%4]
        grip.append((sin(a)*rad,-cos(a)*rad))
    r.swap(o,loft('x',[(495,offset(grip,-2)),(497,grip),(529,grip),
                        (536,circle(0,0,148,40)[30:]+circle(0,0,148,40)[:30])]))
    # The thread in the drawn nut is part of the stock.
    r.cut(o,turned('x',0,0,[(492,100.1),(539,100.1)],44))
    r.cut(o,shell('x',0,0,[(493,106),(502,109),(502,131),(493,132.5)],32))
    for i in range(5):
        a = 2*pi*i/5
        r.join(o,turned('x',124*sin(a),124*cos(a),
                        [(495,11.7),(504,13.5)],12))
    r.holes(o)
    split_corners()


nut()


def duct():
    begin(210)
    profile = [(-351,276)]
    for z in (-309,-91,131):
        profile.extend([(z-11,276),(z,284),(z+11,276)])
    profile.extend([(168,276),(168,270),(-351,270)])
    r.swap(o,shell('z',0,0,profile,48))
    # The overlap tucks under the rolled beads.
    r.join(o,prism('z',-335,157,[(274,-10),(277.8,-10),(277.8,10),(274,10)]))


duct()


def housing():
    begin(223)
    foot = rounded(rect(-70,70,-250,-110),6,1)
    r.swap(o,loft('y',[(-480,foot),(-486.5,foot)]))
    r.join(o,turned('y',0,-180,[(-556,62),(-546,62),(-542,57.5),
                               (-502,57.5),(-486,64)],24))
    for x in (-1,1):
        for z in (-1,1):
            r.join(o,turned('y',56*x,-180+56*z,[(-488,11.4),(-485,14)],10))
            def gusset(d):
                return [(x*(a-b),-180+z*(a+b)) for a,b in
                        [(36,-3),(d,-3),(d,3),(36,3)]]
            r.join(o,loft('y',[(-530,gusset(41.5)),(-486,gusset(49))]))
    r.holes(o)
    split_corners()


def rear_socket():
    begin(224)
    flutes = []
    for i in range(48):
        a = pi*i/24
        radius = 58 if i%2 else 54
        flutes.append((radius*cos(a),-180+radius*sin(a)))
    r.swap(o,loft('y',[(-570,circle(0,-180,58,48)),(-567,flutes),(-556.5,flutes)]))
    r.join(o,turned('y',0,-180,[(-557,50),(-460,50),(-455,47),(-455,33),(-452,32)],28))
    for x in (-1,1):
        r.cut(o,prism('z',-205,-155,mirror([(46,-464),(56,-474),(56,-450),(46,-450)],x)))
    r.holes(o)
    split_corners()


housing()
rear_socket()


def power_plug():
    begin(222)
    flange = rounded(rect(-45,45,-468,-412),10,2)
    r.swap(o,loft('z',[(157,offset(flange,-2)),(159,flange),(165,flange)]))
    r.join(o,turned('z',0,-440,[(115,22),(165,22),(165,30),(187.5,30),(190,27.5)]))
    for x in (-38,38):
        r.join(o,turned('z',x,-440,[(155,7),(160,7.5)],12))
    r.holes(o)
    split_corners()


def fuel_body():
    begin(215)
    # Upper flange and seal grooves are fully fitted. Mill flats into
    # the free barrel below the valve counterbore.
    r.swap(o,turned('z',0,340,[(94,12.5),(95.3,13.8),(118,13.8),
                              (118,19.5),(124,19.5),(127,17.6),
                              (152,17.6),(155,19.5),(168,19.5),
                              (168,39.8),(187,39.8)]))
    for i in range(6):
        a = i*pi/3
        line = [(u*cos(a)-v*sin(a),340+u*sin(a)+v*cos(a))
                for u,v in rect(16.6,24,-10,10)]
        r.cut(o,prism('z',126,153,line))
    r.holes(o)
    split_corners()


def valve():
    begin(216)
    r.swap(o,turned('z',0,340,[(150,6),(154,4.6),(166,4.6),
                              (171.8,6),(171.8,19),(176.5,19),(177.5,18),
                              (177.5,11),(186.5,11),(186.3,7)]))


def pipe():
    begin(219)
    profile = [(-384.8,19),(-332,19),(-330,22),(-310,22),
               (-306,24.5),(-300,19),(46,19),(52,24.5),
               (57,22),(77,22),(79,19),(117.5,19),(117.5,14),(-384.8,14)]
    r.swap(o,shell('z',0,340,profile,24))


def lock():
    begin(207)
    tab = rounded(rect(-18,18,-192,-152),(9,9,3,3),3)
    r.swap(o,loft('x',[(523,offset(tab,-2)),(525,tab),(545,tab)]))
    r.join(o,turned('x',0,-176,[(520,10),(521,11),(525,13)]))
    r.join(o,loft('z',[(-154,rect(523,535,-8,8)),(-152,rect(520,535,-8,8)),
                       (-142,rect(520,535,-8,8)),(-140.5,rect(521.5,533.5,-7,7))]))
    r.holes(o)


power_plug()
fuel_body()
valve()
pipe()
lock()


r.finish()
