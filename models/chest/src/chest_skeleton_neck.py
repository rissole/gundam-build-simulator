"""Skeleton joints and neck. Dimensions below are in robot millimetres."""
import sys
from math import atan2, cos, sin, tan, pi, tau
sys.path.insert(0, 'models/chest/src')
from chest import *

r = Run('chest_skeleton_neck')
r.relieve(201, 204, 205, 207, 211, 214, 222, 224, 226, 243, 252, 355)


def start(number):
    global o, key
    key = f'CH-{number}'
    o = r[key]
    r.body(o)


def robot(v):
    return Vector(r.parts[key].at) * 1000 + v * 1000


def local(pt):
    return r.local(o, tuple(q / 1000 for q in pt))


def update(mesh, operation):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    operation(bm)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def tidy(bm):
    bmesh.ops.dissolve_limit(bm, angle_limit=0.00015, verts=list(bm.verts),
                             edges=list(bm.edges), use_dissolve_boundaries=False)
    bm.normal_update()


def bevel(width, select=lambda p, d: True, mesh=None, segments=1):
    def shape(bm):
        tidy(bm)
        edges = []
        for e in bm.edges:
            a, b = (v.co for v in e.verts)
            if e.is_convex and e.calc_face_angle(0) > .45 and select(
                    robot((a+b)/2), (b-a).normalized()):
                edges.append(e)
        if edges:
            bmesh.ops.bevel(bm, geom=edges, offset=width/1000, segments=segments,
                            affect='EDGES', clamp_overlap=True)
    update(mesh or o.data, shape)


def shell(rows, loop=False, replace=False):
    n, m = len(rows[0]), len(rows)
    faces = []
    for j in range(m if loop else m-1):
        a, b = j*n, ((j+1) % m)*n
        for i in range(n):
            h = (i+1) % n
            faces.append((a+i, a+h, b+h, b+i))
    if not loop:
        faces.extend([tuple(reversed(range(n))), tuple(range((m-1)*n, m*n))])
    mesh = o.data if replace else bpy.data.meshes.new('profile')
    if replace:
        mesh.clear_geometry()
    mesh.from_pydata([local(pt) for row in rows for pt in row], [], faces)
    update(mesh, lambda bm: bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)))
    return mesh


def xyz(axis, u, v, w):
    return ((w,u,v), (u,w,v), (u,v,w))[axis]


def rect(a,b,c,d):
    return [(a,c), (b,c), (b,d), (a,d)]


def rounded(points, radius=16, steps=4):
    if not radius:
        return points
    path = []
    for i, p in enumerate(points):
        p = Vector(p)
        a = (Vector(points[i-1])-p).normalized()
        b = (Vector(points[(i+1)%len(points)])-p).normalized()
        half = a.angle(b)/2
        center = p + (a+b).normalized()*(radius/sin(half))
        first = p + a*(radius/tan(half)) - center
        last = p + b*(radius/tan(half)) - center
        theta = atan2(first.y,first.x)
        span = (atan2(last.y,last.x)-theta+pi)%tau-pi
        for j in range(steps+1):
            t = theta + span*j/steps
            path.append((center.x+radius*cos(t), center.y+radius*sin(t)))
    return path


def prism(axis, points, lo, hi, slope=0):
    return shell([[xyz(axis,u+slope*(w-lo),v,w) for u,v in points] for w in (lo,hi)])


def cut(tool):
    r.cut(o,tool)


def add(tool):
    r.join(o,tool)


def pocket(axis, points, face, sense, depth=12, radius=16, steps=4):
    cut(prism(axis, rounded(points,radius,steps), *sorted((face-sense*depth,face+sense*4))))


def disc(x,y,profile,n=32,loop=False,replace=False):
    return shell([[(x+rad*cos(tau*i/n), y+rad*sin(tau*i/n), z) for i in range(n)]
                  for rad,z in profile], loop, replace)


def done(steel=None):
    r.holes(o)
    # Single-facet breaks at the mouths of the cable windows and large bores.
    if key in ('CH-211','CH-214'):
        bevel(.85,lambda p,d: (abs(p.z-(13094 if key=='CH-211' else 14040))<.05
              and abs(p.x)<61 and abs(p.y+960)<61 and abs(d.z)<.01) or
              (key=='CH-211' and abs(p.x)>252.95 and abs(p.z-12840)<61 and
               abs(p.y+960)<61 and abs(d.x)<.01))
    if key in ('CH-243','CH-224','CH-356'):
        x,y,rad,z = {'CH-243':(1150,650,18,14900), 'CH-224':(0,-900,50,14590),
                     'CH-356':(0,0,60,15580)}[key]
        bevel(.9,lambda p,d: abs(p.z-z)<.05 and abs(d.z)<.01 and
              abs((p.xy-Vector((x,y))).length-rad)<1.2)
    if key != 'CH-283':
        update(o.data, tidy)
        update(o.data, lambda bm: bmesh.ops.triangulate(bm, faces=list(bm.faces)))
    if steel:
        r.paint(o,'K.Steel',lambda at, normal: steel(Vector(at)*1000,Vector(normal)))
    if '--check' in sys.argv:
        faults = r.check(key,o.data)
        print(key, sum(len(f.vertices)-2 for f in o.data.polygons),len(faults),str(faults[:7])[:720])


def build(num):
    return '--check' not in sys.argv or str(num) in sys.argv


lean = 39/115

# Knee. The two cells leave a diagonal strut from the heel to the outer shoulder.
if build(204):
    start(204)
    bevel(3.4, lambda p,d: 13451 < p.z < 13719 and abs(d.z)>.5)
    bevel(2, lambda p,d: p.z < 13451 or p.z > 13719)
    for sign in (-1,1):
        for cell in ([(1400,13482),(1600,13482),(1635,13594),(1635,13657)],
                     [(1420,13530),(1616,13688),(1450,13688)]):
            pocket(1,cell,1000+110*sign,sign)
    # The side cores leave heavy bands directly below and above the spigots.
    for x,s in [(1410,1),(1670,-1)]:
        cut(shell([[(x+offset*s+(z-13600)*lean,y,z)
                    for y,z in rounded(rect(921,1079,13481,13587))] for offset in (-4,12)]))
        pocket(0,rect(921,1079,13613,13689),x,-s)
    bevel(1.8, lambda p,d: abs(p.y-1000)>109.9 and 13465<p.z<13705 and
          1395<p.x<1640 and abs(d.y)<.01)
    done(lambda p,n: p.z<13449.9 or p.z>13720.1)

# Rib foot. Widen the heel and chamfer its two free outer corners.
if build(201):
    start(201)
    add(prism(1,[(1012,12450),(1289,12450),(1306,12519),(1045,12519)],890,1110))
    bevel(5,lambda p,d: 12540<p.z<12979 and abs(d.z)>.5)
    bevel(1.8,lambda p,d: p.z<12540 or p.z>12979)
    for sign in (-1,1):
        y = 1000+110*sign
        cut(shell([[(1289+(z-12450)*17/69+u,y+sign*v,z) for u,v in
                    [(-16,4),(6,4),(6,-18)]] for z in (12446,12512)]))
        # Run each cheek pocket up to the diagonal load path between
        # the spigot and the toe. The screw and pin bosses stay flush.
        for outline,keep in [
            ([(1243,12557),(1289,12557),(1425,12956),(1382,12956)],[]),
            ([(1239,12645),(1348,12948),(1239,12948)],[(1250,12770,21),(1250,12890,21)]),
            (rect(1060,1251,12472,12519),[(1110,12500,32)])]:
            tool = prism(1,rounded(outline,9,3),*sorted((y+sign*3,y-sign*16)))
            for x,z,rad in keep:
                boolean(tool,[prism(1,[(x+rad*cos(tau*j/24),z+rad*sin(tau*j/24))
                             for j in range(24)],y-20,y+20)],'DIFFERENCE')
            cut(tool)
    for lo,hi in [(12540,12759),(12781,12960)]:
        cut(shell([[(1280+lean*(z-12450)+offset,y,z)
                   for y,z in rounded(rect(910,1090,lo,hi),18,5)] for offset in (-23.3,4)]))
    done(lambda p,n:p.z>12980.1)


# Dies are drafted towards the web. A register can be left on the floor
# by running a short tapered boss back out to the original bearing plane.
def die(axis, face, depth, path, draft=2):
    centre = [(max(c)+min(c))/2 for c in zip(*path)]
    half = [max(abs(p[i]-centre[i]) for p in path) for i in range(2)]
    def row(t):
        return [xyz(axis, *(c+(u-c)*(1-t*draft/h) for c,u,h in zip(centre,p,half)),
                    face+t*depth) for p in path]
    cut(shell([row(-3/abs(depth)),row(1)]))


def bay(axis, face, depth, shape, radius=15, steps=3, draft=2):
    die(axis,face,depth,rounded(shape,radius,steps),draft)


def boss(axis, face, depth, u, v, radius, flare=2):
    add(shell([[xyz(axis,u+a*cos(i*tau/24),v+a*sin(i*tau/24),w) for i in range(24)]
               for w,a in [(face,radius),(face+depth*1.08,radius+flare)]]))


def pad(axis,points,face,sign,height=3,radius=16,steps=4):
    tool = prism(axis,rounded(points,radius,steps), *sorted((face-sign*2,face+sign*height)))
    bevel(1.5,lambda p,d: abs(p[axis]-face-sign*height)<.1,tool)
    add(tool)


# Spine foot. Keep a continuous belt at the change of fit. Each pair of
# diagonal ribs spreads the column load to the outside feet of the casting.
if build(211):
    start(211)
    bevel(2,lambda p,d: abs(d.z)>.99 and abs(p.y+960)>114 and abs(p.x)>240)
    bevel(1.8,lambda p,d: p.z<12731 or p.z>13089)
    for s in (-1,1):
        y = -960+115*s
        # The pin bosses merge with the diagonal struts. The two half
        # rounds on each side avoid islands of metal in the web.
        half = [(166,12755),(172,12765),(127,12819),(90,12819)]
        half += [(90-21*sin(i*pi/12),12840-21*cos(i*pi/12)) for i in range(1,13)]
        half += [(94,12861),(46,12916)]
        die(1,y,-14*s,half+[(-x,z) for x,z in reversed(half)],2)
        wing = [(108,12916),(226,12916),(226,12873),(200,12865)]
        wing += [(200-25*sin(i*pi/12),12840+25*cos(i*pi/12)) for i in range(1,9)]
        wing += [(164,12838),(101,12906)]
        for t in (-1,1):
            die(1,y,-14*s,[(t*x,z) for x,z in wing])
        bay(1,y,-14*s,rect(-183,183,12977,13063),16,2)
        # Keep the full ledge over a sloping throat flanked by two gussets.
        cut(prism(1,[(s*253,12919),(s*233,12939),(s*253,12939)],-1029,-891))
        pad(0,rect(-1034,-886,12766,12914),250*s,s,4,14,1)
        bay(2,12730,14,rect(min(s*94,s*217),max(s*94,s*217),-1037,-883),16,1)
        bay(0,225*s,-14*s,rect(-1010,-910,12982,13058),14,1)
    pad(2,rect(-74,74,-1034,-886),13090,1,4,14,1)
    done(lambda p,n: abs(n.y)>.999 and abs(p.y+960)>114.95 or
         abs(n.x)>.999 and abs(abs(p.x)-225)<.05)

# Inverted crosshead. The outboard posts directly back the slotted tenons.
if build(214):
    start(214)
    bevel(5,lambda p,d: p.z>14319)
    bevel(2,lambda p,d: abs(d.z)>.99 and p.z<14180)
    for s in (-1,1):
        y = -960+s*115
        for t in (-1,1):
            bay(1,y,-14*s,[(t*x,z) for x,z in [(14,14062),(137,14062),
                    (137,14158),(14,14158)]],15,2)
            bay(0,s*150+t*40,-6*t,rect(-983,-897,14196,14305),14,2,1)
        bay(0,225*s,-14*s,rect(-1013,-907,14078,14156),14,1)
        x = 140*s
        # The perimeter bears on the side plates. Cut the free inner
        # corners of the underside back at 45 degrees inside that land.
        bay(2,14040,20,rect(x-56,x+56,-1054,-866),16,2,20)
    done(lambda p,n: p.z>14180.1 and abs(n.x)>.999 and abs(abs(p.x)-150)>39.95
         or abs(p.y+960)>114.95 and abs(n.y)>.999
         or abs(p.x)>224.95 and abs(n.x)>.999)

# Shoulder forging. The four bolt lands and central bores share a raised
# rectangular pad. Sink the field around it rather than raising the seat.
if build(222):
    start(222)
    bevel(5,lambda p,d: abs(p.x-1380)<.01 and abs(d.y)>.99)
    # Broad saddle between the bolt panel and the heel; retain a land
    # around the two little tapped holes as well as the outside rim.
    bay(1,-1060,25,rect(1396,1529,14230,14570),18,3,10)
    for z in (14280,14520):
        boss(1,-1060,25,1420,z,19)
    # The webs fan out from the bolt rows, opening up the end bays.
    for z,s in ((14210,1),(14590,-1)):
        bay(0,1380,20,[(y,z+s*h) for y,h in [(-1029,16),(-698,16),
                 (-698,82),(-1029,50)]],14,2,4)
    bay(0,1380,20,[(-1029,14285),(-698,14316),(-698,14484),(-1029,14515)],16,3,5)
    for y in (-831,-718):
        bay(0,1530,-14,rect(y-17,y+17,14238,14562),14,2,3)
    bay(1,-680,-16,rect(1404,1506,14329,14471),16,3,5)
    for z,s in ((14210,1),(14590,-1)):
        bay(2,z,s*18,rect(1398,1512,-907,-701),16,3,5)
    # Pinch both edges of the exposed end down towards the bolt rows.
    for z,s in ((14180,1),(14620,-1)):
        cut(prism(1,[(1676,z-4*s),(1705,z-4*s),(1705,z+25*s)],-1065,-875))
        bay(2,z,15*s,rect(1549,1667,-1040,-900),16,1,5)
    for y,s in ((-1060,1),(-880,-1)):
        cut(prism(2,[(1690,y-4*s),(1705,y-4*s),(1705,y+11*s)],14175,14625))
    bay(0,1700,-19,[(-1035,14200),(-905,14200),(-929,14279),
         (-929,14521),(-905,14600),(-1035,14600),(-1011,14521),(-1011,14279)],16,3,8)
    done(lambda p,n: p.x>1530 and p.y>-880.1 and n.y>.99 or
         p.y<-1059.95 and n.y<-.999 or abs(p.x-1530)<.05 and n.x>.999)

# Fork. Draw the outside rail into a taper. The machined inside face
# remains straight all the way from the root to the last bolt.
if build(205):
    start(205)
    add(prism(1,[(1412,14072),(1401,14118),(1412,14664)],-648,-602))
    cut(prism(1,[(1675,13908),(1675,14110),(1640,14110)],-825,-595))
    bevel(5,lambda p,d: p.z<14090 and abs(d.z)>.99)
    bevel(2.5,lambda p,d: p.z>14120 or p.z<13721)
    for y,s in [(-600,-1),(-650,1)]:
        land = 5 if s>0 else 0
        bay(1,y,10*s,[(1426+land,14197),(1514-land,14197),
                      (1511-land,14723),(1429+land,14723)],16,3)
        for z in (14300,14500,14680):
            boss(1,y,10*s,1470,z,24,3)
    for y,s in [(-600,-1),(-820,1)]:
        bay(1,y,12*s,rect(1432,1648,13743,13899),16,3)
        boss(1,y,12*s,1540,13790,32,3)
        bay(1,y,10*s,[(1432,13922),(1511,13922),(1511,14160),(1432,14160)],15,2)
        bay(1,y,10*s,[(1531,13922),(1644,13922),(1618,14081),(1531,14081)],15,2)
    bay(0,1410,12,rect(-798,-622,13746,14076))
    bay(0,1670,-12,rect(-798,-622,13746,13914))
    cut(shell([[(1675-(z-13908)*35/202+d,y,z)
                for y,z in rounded(rect(-798,-622,13938,14078),16,2)] for d in (-12,4)]))
    # Both tops stay whole: the crane's magnets stand on them.
    done(lambda p,n: abs(p.y+650)<.05 and n.y<-.999 and p.z>14180
         or p.z<13720.05 and n.z<-.999)

# Turned ring. The boss lands run into the peripheral seat.
if build(355):
    start(355)
    # Turn a 12 mm step in the outside diameter below the upper lip.
    disc(0,0,[(440,15340),(440,15356),(430,15358),(430,15382),(440,15384),(440,15400),
              (403,15400),(400,15384),(263,15384),(260,15400)],38,replace=True)
    for j in range(8):
        a = (j+.5)*pi/4
        def along(u,v):
            return (u*cos(a)-v*sin(a),u*sin(a)+v*cos(a))
        add(prism(2,[along(u,v) for u,v in rect(255,406,-8,8)],15382,15396))
        # Each sector ends before the first bolt circle. Its uncut
        # neighbours leave a land directly beneath each radial rib.
        path = [along(rad*cos(t),rad*sin(t)) for rad,sign in [(326,1),(251,-1)]
                for t in [pi/8+sign*d for d in (-.34,0,.34)]]
        cut(prism(2,path,15338,15348))
    done(lambda p,n: (abs(p.z-15340)<.05 and n.z<-.99) or
         (p.z>15399.95 and n.z>.99) or (p.xy.length<221 and n.xy.dot(p.xy)<-170))


# Use finer divisions at the conical fit than through the hand-turned grooves.
def turned(profile):
    coords, faces = [], []
    last = 0
    for radius, z, n in profile:
        base = len(coords)
        coords.extend([local((radius*cos(i*tau/n),radius*sin(i*tau/n),z)) for i in range(n)])
        if not last:
            faces.append(tuple(reversed(range(n))))
        else:
            i = j = 0
            while i<last or j<n:
                a,b = base-last+i%last,base+j%n
                c,d = base-last+(i+1)%last,base+(j+1)%n
                low, high = (i+1)*n, (j+1)*last
                if low==high:
                    faces.append((a,c,d,b))
                elif low<high:
                    faces.append((a,c,b))
                else:
                    faces.append((a,d,b))
                i += low<=high
                j += high<=low
        last = n
    faces.append(tuple(range(base,base+n)))
    o.data.clear_geometry()
    o.data.from_pydata(coords,[],faces)
    o.data.update()


if build(356):
    start(356)
    turned([(150,14915,44),(150,15000,44),(200,15000,52),(200,15042,52),
            (178,15054,44),(178,15072,44),(174,15076,44),(174,15084,44),
            (178,15088,44),(178,15252,44),(174,15256,44),(174,15264,44),
            (178,15268,44),(178,15286,44),(200,15298,56),(200,15340,56),
            (220,15400,56),(160,15400,48),(160,15575,48),(155,15580,48)])
    done()

# Plug and collar. Two orthogonal webs inside the corner lands.
if build(207):
    start(207)
    for x,a in ((1435,1),(1645,-1)):
        for y,b in ((915,1),(1085,-1)):
            cut(prism(2,[(x-2*a,y-2*b),(x+6*a,y-2*b),(x-2*a,y+6*b)],14739,14812))
    bevel(2,lambda p,d: p.z>14809 or p.z<14601)
    bevel(2,lambda p,d: abs(d.z)>.99 and p.z<14740)
    for y,s in ((920,1),(1080,-1)):
        bay(1,y,14*s,rect(1458,1622,14618,14722),16,2,3)
    for x,s in ((1440,1),(1640,-1)):
        bay(0,x,14*s,rect(938,1062,14618,14722),16,2,3)
    for y in (960,1040):
        boss(0,1440,14,y,14670,20)
    bay(2,14600,14,rect(1463,1617,943,1057),16,2,3)
    # Stop the spotface before the thin side of the socket. The floor clears
    # the cross pin and the as-designed square socket walls remain below.
    cut(shell([[(1510+a*cos(t),1040+a*sin(t),z) for a,z in
                [(59,14812),(61,14804),(67,14804),(69,14812)]]
               for t in (pi*.84+i*pi*1.32/18 for i in range(19))]))
    done(lambda p,n: abs(p.z-14740)<.05 and n.z<-.999 or
         14600<p.z<14740 and (abs(p.x-1540)>99.95 and abs(n.x)>.999 or
                              abs(p.y-1000)>79.95 and abs(n.y)>.999))

# Rib cap. Retain the counterbore shoulders at full depth, thinning the
# projecting flange around them. Two triangular webs tie it to the box.
if build(226):
    start(226)
    bevel(2,lambda p,d: p.z<14621 or p.z>14809)
    cut(prism(2,rect(1530,1674,-825,-555),14716,14725))
    # Leave the counterbores tied into one longitudinal reinforcing strip.
    # Its circular ends wrap the two bolt seats.
    add(prism(2,rounded(rect(1567,1613,-708,-592),22,4),14720,14726))
    for y in (-792,-674):
        add(prism(1,[(1529,14728),(1551,14728),(1529,14706)],y-7,y+7))
    bay(2,14620,38,rect(1430,1510,-799,-671),14,2,3)
    bay(1,-820,12,rect(1428,1512,14640,14721),15,2)
    bay(0,1410,12,[(y,z) for y,z in [(-801,14722),(-790,14640),
             (-680,14640),(-669,14722)]],14,3)
    for x,s in [(1410,1),(1530,-1)]:
        cut(prism(1,[(x-2*s,14659),(x+4*s,14618),(x-2*s,14618)],-825,-644))
    # Core the crown alongside the upper cross drilling between the end bosses.
    bay(2,14810,-12,rect(1468,1612,-753,-722),12,2,3)
    bay(1,-650,-10,rect(1433,1507,14643,14717),14,2)
    boss(1,-650,-10,1470,14680,23)
    done(lambda p,n: p.z<14620.05 and n.z<-.999 or
         abs(p.y+650)<.05 and n.y>.999 or abs(p.z-14770)<.05 and n.z>.999)


def clip(xmax,ymin,ymax,bottom,top,size):
    for x,s in [(-xmax,1),(xmax,-1)]:
        for y,t in [(ymin,1),(ymax,-1)]:
            cut(prism(2,[(x-s*3,y-t*3),(x+s*(size+3),y-t*3),
                         (x-s*3,y+t*(size+3))],bottom-2,top+2))


if build(224):
    start(224)
    # Sweep the ends upwards outside the two outer shoulders.
    for s in (-1,1):
        cut(prism(1,[(s*x,z) for x,z in [(405,14510),(451,14544.8),
                                            (451,14506),(405,14506)]],-1025,-735))
        for y,d in [(-1020,1),(-740,-1)]:
            for lo,hi in [(42,137),(183,354)]:
                cut(shell([[(s*x,y+d*t,z) for x,t in [(lo,-3),(lo+20,h),
                             (hi-20,h),(hi,-3)]] for z,h in
                           [(14506,14),(14560,14),(14580,-1)]]))
    # Longitudinal web with a transverse pair of arms at each shoulder.
    # Small dowel holes share a pad with the spine or the outer rail.
    for s in (-1,1):
        for lo,hi in [(14,149),(171,369)]:
            for y,Y in [(-989,-911),(-889,-771)]:
                a,b = sorted((s*lo,s*hi))
                tool = prism(2,rounded(rect(a,b,y,Y),0,1),14508,14542)
                seats = [(0,-900,70),(160,-900,36)] if lo==14 else [
                     (160,-900,36),(380,-900,36),(270,-970 if y==-989 else -860,18)]
                for x,cy,rad in seats:
                    boolean(tool,[disc(s*x,cy,[(rad,14506),(rad+3,14544)],24)],'DIFFERENCE')
                cut(tool)
        # Keep 30 mm around the cable, screws and locating pins.
        path = [(34,-819),(78,-856),(225,-856),(246,-821),(294,-821),
                (315,-856),(423,-856),(423,-774),(411,-762),(46,-762),(34,-774)]
        cut(prism(2,[(s*x,y) for x,y in path],14587,14592))
    done(lambda p,n: p.z>14589.95 and n.z>.999)


# Lifting eye. Broad cheeks run into the post boss tangentially.
if build(243):
    start(243)
    outline = [(1350,585),(1388,560),(1410,560),(1410,740),(1388,740),(1350,715)] + [
        (1150+94*cos(i*tau/32),650+94*sin(i*tau/32)) for i in range(8,25)]
    shell([[(x,y,z) for x,y in outline] for z in (14760,14900)],replace=True)
    cut(prism(1,[(1190,14902),(1350,14845),(1390,14902)],545,755))
    add(disc(1150,650,[(88,14760),(88,14896),(84,14900)]))
    bevel(4,lambda p,d:p.z<14899 and 1225<p.x<1385)
    bevel(3,lambda p,d: p.x<1225 and (p.z<14761 or p.z>14899))
    add(prism(2,rect(1400,1640,590,710),14770,14808))
    bevel(1.8,lambda p,d:p.x>=1410)
    for s in (-1,1):
        cheek = rounded([(1202,14778),(1334,14778),(1334,14833),(1202,14876)],15,4)
        cut(shell([[(x,650+s*(94-(x-1150)*29/200+d),z)
                    for x,z in cheek] for d in (-12,4)]))
    # Sweep the underside up between the circular foot and the collar.
    cut(prism(1,[(1232,14756),(1264,14770),(1322,14770),(1364,14756)],541,759))
    crown = rounded(rect(1244,1330,604,696),16,4)
    cut(shell([[(x,y,14902-(x-1190)*57/160+d) for x,y in crown]
               for d in (-12,4)]))
    bay(0,1410,-12,rect(585,715,14826,14882),16,4)
    bay(2,14760,12,rect(1189,1241,599,701),16,4)
    done(lambda p,n:p.x>1410.1)


if build(252):
    start(252)
    # The free band above the counterbores draws in on all four sides.
    # Carry the head on a sloping shoulder, full width at the top flange.
    for axis,a,b,u,v in [(0,1410,1580,952,1106),(1,960,1120,1402,1588)]:
        for w,s in [(a,1),(b,-1)]:
            spans = [(1424,1494),(1526,1566)] if w==1120 else [(u,v)]
            for lo,hi in spans:
                cut(prism(1-axis,[(w-4*s,14868),(w+12*s,14898),
                        (w+12*s,14924),(w-4*s,14948)],lo,hi))
    bevel(2,lambda p,d: p.z>14979 or p.z<14758)
    bevel(2,lambda p,d: abs(d.z)>.99 and p.z<14850)
    for y,s in ((1000,1),(1080,-1)):
        bay(1,y,10*s,rect(1484,1536,14771,14836),14,3)
    for x,s in ((1470,1),(1550,-1)):
        bay(0,x,10*s,rect(1014,1066,14771,14836),14,2)
        boss(0,x,10*s,1040,14785,22)
    # The clasp: relief in the floor and roof of its mouth, a field in the back.
    bay(2,14980,-10,rect(1462,1541,978,1076),16,2)
    bay(2,15120,-4,rect(1468,1560,980,1074),14,3)
    bay(0,1580,-9,rect(984,1096,14996,15084),18,3)
    done(lambda p,n: abs(p.z-14850)<.05 and n.z<-.999 or
         abs(p.z-14980)<.05 and n.z>.999 or abs(p.z-15100)<.05 and n.z<-.999 or
         p.z<14849 and (abs(p.x-1510)>39.95 and abs(n.x)>.999 or
                        abs(p.y-1040)>39.95 and abs(n.y)>.999))


# Turnbuckle. Work along the pin axis so that the slot stays square to the flats.
if build(283):
    start(283)
    vs = o.data.vertices
    a,b = [(vs[i].co+vs[i+12].co)/2 for i in (0,24)]
    center = robot((a+b)/2)
    axis = (b-a).normalized()
    ydir = Vector((0,1,0))
    xdir = ydir.cross(axis)

    def along(x,y,z):
        return center+x*xdir+y*ydir+z*axis

    bevel(1.5,lambda p,d:(p-center).cross(axis).length>30)
    for s in (-1,1):
        cut(shell([[along(x,s*y,z) for y,z in [(27,-65),(27,65),(42,77),(42,-77)]]
                   for x in (-42,42)]))
        for end in (-1,1):
            cut(shell([[along(s*x,y,end*z) for z,x in [(61,36),(65,30),(73,30),(77,36)]]
                       for y in (-21,21)]))
        for edge in (-1,1):
            cut(shell([[along(s*x,edge*y,z) for x,y in [(28,16),(40,16),(40,27),(19,27)]]
                       for z in (-62,62)]))
    done()


if '--check' not in sys.argv:
    r.finish()
