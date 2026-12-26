"""Neck frame, lifting ports and backpack frames. Robot millimetres."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import math

r = Run('chest_plates_07')
r.plain(925, 'The side edge beds along either cheek up to the seal rail.', '-X +X')
r.plain(921, 'Both hands need the complete end lands against the rear bar and neck socket.', '-X +X')


def split_folds(o):
    if folded(o.data):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def blank(o, edge, trims=(), angle=35):
    r.body(o)
    split_folds(o)
    for line in trims:
        r.cut(o, r.solid('prism', [(y/1000,z/1000) for y,z in turned(line)],
                         'x', 1.48, 1.58, on=o))
        split_folds(o)
    broken(o, edge/1000, angle=angle)
    split_folds(o)
    r.holes(o)
    split_folds(o)


def finish(o, *seats, port=False):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.calc_face_angle(0) > math.radians(17):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

    def machined(p, n):
        for side, plane in seats:
            i = 'XYZ'.index(side[1])
            if n[i]*(1 if side[0] == '+' else -1) > .9999 and abs(p[i]*1000-plane) < .05:
                return True
        if port and abs(n[2]) < .001:
            x, y = p[0]*1000-1150, p[1]*1000-650
            return 116 < math.hypot(x,y) < 118.2 and x*n[0]+y*n[1] < -116
        return False

    if seats or port:
        r.paint(o, 'K.Steel', machined)


def fillets(line, radius, steps):
    """Tangent arcs on a CCW outline. Retain the centres through the draft."""
    def angle(a,b):
        return math.atan2(b[1]-a[1], b[0]-a[0])

    for i, (x,y) in enumerate(line):
        a = angle(line[i-1], line[i])
        b = angle(line[i], line[(i+1) % len(line)])
        turn = math.atan2(math.sin(b-a), math.cos(b-a))
        rad = math.copysign(radius, turn)
        run = rad*math.tan(turn/2)
        cx = x-run*math.cos(a)-rad*math.sin(a)
        cy = y-run*math.sin(a)+rad*math.cos(a)
        count = max(1, math.ceil(abs(turn)*steps*2/math.pi-1e-8))
        for j in range(count+1):
            t = a+turn*j/count
            nx, ny = math.sin(t), -math.cos(t)
            yield cx+rad*nx, cy+rad*ny, nx, ny


def mill(o, side, plane, room, depth, radius, draft, steps=10, clips=0):
    """Room in the two remaining axes, or local mm on an inclined Face."""
    if isinstance(room, tuple):
        u,U,v,V = room
        line = clipped([(u,v),(U,v),(U,V),(u,V)], clips)
    else:
        line = turned(room)
        u,U = min(x for x,y in line), max(x for x,y in line)
        v,V = min(y for x,y in line), max(y for x,y in line)

    if isinstance(side, Face):
        face = side
        u = v = 0
    else:
        axis = 'XYZ'.index(side[1])
        inward = 1 if side[0] == '-' else -1

        def xyz(x,y,d=0):
            p = [x,y]
            p.insert(axis, plane+inward*d)
            return tuple(c/1000 for c in p)

        face = Face(xyz(u,v), xyz(U,v), xyz(U,V), xyz(u,V), inside=xyz(u,v,1))

    path = list(fillets(line, radius, steps))
    verts = []
    for d in (-10, depth):
        shift = draft*d/depth
        for x,y,nx,ny in path:
            p = face.at((x-u-shift*nx)/1000, (y-v-shift*ny)/1000, d/1000)
            verts.append(r.local(o, p))

    # The two rings have matching stations and planar connecting faces.
    # Cross the local axes to orient the caps even on the inclined bars.
    n = len(path)
    faces = [list(reversed(range(n))), list(range(n,2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append([i,j,n+j,n+i])
    if Vector(face.u).cross(Vector(face.v)).dot(Vector(face.n)) < 0:
        faces = [f[::-1] for f in faces]
    die = bpy.data.meshes.new('frame mill')
    die.from_pydata(verts, [], faces)
    die.update()
    r.cut(o, die)
    split_folds(o)


def front_beam(o):
    blank(o, 2.5)
    # The sockets run through the entire height. Leave the uprights
    # alongside them and carry the outer webs up the rake of the roof.
    for hand in (-1,1):
        wing = [(566,15221),(1397,15221),(1428,15252),(1428,15338),
                (1290,15360),(566,15360)]
        mill(o, '-Y', 980, [(hand*x,z) for x,z in wing], 22, 23, 5, 14)
        a,b = sorted((hand*561, hand*1426))
        mill(o, '+Y', 1060, (a,b,15222,15335), 21, 26, 5, 14,
             (0,38,0,0) if hand > 0 else (38,0,0,0))
        mill(o, '-Z', 15200, (a+10,b-10,1001,1039), 8, 16, 3, 9)

    # The M12 blind ends come to Y990. Run above them on the inside.
    # The outer channel climbs over each spacer and both socket screws.
    mill(o, '-Y', 980, (-482,482,15279,15361), 22, 30, 5, 14)
    half = [(127,15221),(166,15294),(234,15294),(273,15221),
            (382,15221),(422,15290),(490,15290),(490,15335)]
    nose = half + [(-x,z) for x,z in reversed(half)]
    mill(o, '+Y', 1060, nose, 19, 16, 4, 8)
    mill(o, '-Z', 15200, (-469,469,998,1042), 10, 18, 3, 10)
    finish(o, ('-X',-1460), ('+X',1460))


def side_edge(o):
    # The lower corners taper back from the two foot fasteners.
    blank(o, 3, [[(-970,14940),(-970,15030),(-880,14940)],
                 [(880,14940),(880,15026),(794,14940)]])
    # Carry both foot seats up to the roof rail. Stop each pocket
    # 5 mm inside the clear room at the sides of the feet.
    heel = [(-916,15032),(-870,14986),(-819,14986),
            (-786,15186),(-916,15186)]
    skirt = [(-716,15186),(-675,14986),(670,14986),
             (722,15038),(722,15186)]
    for side,x in (('-X',1500),('+X',1560)):
        mill(o, side, x, heel, 18, 21, 5, 10)
        mill(o, side, x, skirt, 18, 21, 5, 10)
    mill(o, '-Z', 14960, (1514,1546,-668,668), 10, 14, 3, 11)
    mill(o, '+Z', 15320, (1516,1544,-910,821), 9, 12, 3, 10)
    finish(o)


def neck_beam(o):
    blank(o, 3)
    # The two low port plates support the ends. Drop the web between
    # them, leaving a 16 mm spine between the opposite pocket floors.
    web = [(-866,15268),(-508,15268),(-444,15222),(444,15222),
           (508,15268),(962,15268),(962,15363),(-866,15363)]
    for side,x in (('-X',505),('+X',545)):
        mill(o, side, x, web, 12, 30, 4, 15)
    mill(o, '-Z', 15200, (516,534,-855,950), 7, 8, 2, 10)
    mill(o, '+Z', 15385, (515,535,-882,967), 8, 9, 2, 10)
    finish(o, ('+Y',1020))


def rear_bar(o):
    blank(o, 2.5)
    # Blind screw ends are at 578 and 1427. Inside, the deeper step
    # follows the high part of the rail between the two roof mitres.
    mill(o, '+Y', -880, [(599,15223),(1406,15223),(1406,15337),
                         (1290,15360),(715,15360),(599,15337)], 22, 31, 5, 16)
    mill(o, '+Y', -902, (729,1276,15255,15334), 10, 27, 4, 13, (32,32,0,0))
    mill(o, '-Y', -960, (589,1416,15222,15334), 21, 33, 5, 17, (42,42,0,0))
    mill(o, '-Z', 15200, (606,1399,-941,-899), 9, 18, 3, 13)
    finish(o, ('-X',545), ('+X',1460))


def port_plate(o):
    blank(o, 3)
    # The flat at each end carries a horizontal screw. Stay inside
    # their blind tips. Keep the full ring bed and the two roof bosses.
    for side,z in (('+Z',15250),('-Z',15200)):
        mill(o, side, z, [(602,551),(952,551),(1000,599),(1000,701),
                          (952,749),(602,749)], 15, 32, 5, 12)
        mill(o, side, z, (1296,1406,605,695), 13, 26, 4, 10)
    # The side rails are only 21.9 thick opposite the lifting post.
    for side,y in (('-Y',510),('+Y',790)):
        mill(o, side, y, (611,1390,15214,15236), 7, 9, 2, 9)
    finish(o, ('-X',545), ('+X',1460), port=True)


def side_beam(o):
    blank(o, 1.8)
    # Skim only the lip between the side edge at 15320 and the seal
    # above 15350. The bottom channel ends before the two foot pins.
    for side,x in (('-X',1460),('+X',1500)):
        mill(o, side, x, (-859,958,15328,15341), 7, 5.5, 1.5, 8)
    mill(o, '-Z', 15200, (1473,1487,-710,710), 8, 6, 1.5, 9)
    mill(o, '-Z', 15200, (1473,1487,798,1048), 8, 6, 1.5, 9)
    finish(o)


def crown_plate(o):
    # Skip the 57 degree break where the vertical holes emerge just
    # across the lower arris (Y -1349.5, hole centres at -1345).
    blank(o, 3, angle=65)
    # Local U is robot X. V measures up the incline from the bottom
    # edge of each skin. The two bolt mouths are at V259 and V233.
    # Leave the bottom 108 solid over the vertical hook-arm drillings.
    for bottom,top,land in ((-1397.3,-1172.2,215),(-1349.5,-1124.3,189)):
        f = Face((0,bottom/1000,14.701), (2.246,bottom/1000,14.701),
                 (2.246,top/1000,15.045), (0,top/1000,15.045),
                 inside=(1.8,-1.3734,14.701))
        web = [(1095,108),(2340,108),(2220,348),
               (2106,348),(2089,land),(2011,land),(1994,348),
               (1506,348),(1489,land),(1411,land),(1394,348),(1095,348)]
        mill(o, f, None, web, 12, 24, 4, 12)
    mill(o, '+Z', 15045, (1095,2195,-1158,-1138), 7, 9, 2, 9)
    mill(o, '-Z', 14701, (1380,2310,-1382,-1363), 6, 8, 2, 9)
    finish(o, ('-Z',14701))


def post_web(o, x, z, run, rise, spans):
    """Follow the 45 mm stock along its centre and both long edges."""
    length = math.hypot(run,rise)
    a,b = run/length, rise/length

    def point(u, v, y):
        return ((x+a*u+b*v)/1000, y/1000, (z+b*u-a*v)/1000)

    inside = point(length/2,0,-1457)
    for y in (-1477,-1437):
        face = Face(point(0,0,y), point(length,0,y),
                    point(length,20,y), point(0,20,y), inside=inside)
        for lo,hi in spans:
            mill(o, face, None, (lo,hi,-11,11), 8, 9, 2, 11)
    # Each stile has a shallower return down the narrow faces.
    # Stop above and below each rib to preserve the complete mitre.
    for v in (-22.5,22.5):
        face = Face(point(0,v,-1477), point(length,v,-1477),
                    point(length,v,-1437), point(0,v,-1437), inside=inside)
        for lo,hi in spans:
            mill(o, face, None, (lo+16,hi-16,11,29), 5, 8, 2, 9)


def upper_outer(o):
    # The slight change of rake is in the top screw boss at Z14500.
    blank(o, 2)
    post_web(o, 2032.2,13125,284.8,1375, [(40,440),(532,1355)])
    finish(o)


def lower_outer(o):
    blank(o, 2)
    post_web(o, 1590.35,12600,408.5,475, [(112,580)])
    finish(o)


def inner_post(o):
    blank(o, 1.6)
    # The seal changes sides with the hand. Both Y faces stay flat.
    # The buffer covers the low outside bay as far as Z12892.
    for side,x in (('-X',1040),('+X',1080)):
        for a,b in ((12920,13060),(13140,13558),(13642,14454)):
            mill(o, side, x, (-1467,-1447,a,b), 9, 9, 2, 11)
    mill(o, '+X', 1080, (-1467,-1447,12682,12810), 8, 9, 2, 10)
    finish(o)


def cheeks(o, z, a, b, depth=7):
    for side,y in (('-Y',-1477),('+Y',-1437)):
        mill(o, side, y, (a,b,z-10,z+10), depth, 9, 2, 9)


def rib_edge(o, side, z, a, b):
    # Leave 12 on either side of the groove. Even at a crossing of
    # two mills the floor corners are over 7 apart before draft.
    mill(o, side, z, (a,b,-1465,-1449), 4.5, 7, 1.5, 8)


def top_rib(o):
    blank(o, 1.4)
    # Leave both hook faces solid to X1356. The high pair of armour
    # screws interrupt the top rail, the low pair bound the bottom cut.
    rib_edge(o, '+Z', 14520, 1129,1566)
    rib_edge(o, '-Z', 14480, 1535,2016)
    cheeks(o, 14500, 1632,1918)
    cheeks(o, 14500, 2086,2256, 6)
    finish(o)


def middle_rib(o):
    blank(o, 1.4)
    # Stagger the edge cuts to follow the two different bolt heights.
    rib_edge(o, '+Z', 13620, 1129,1417)
    rib_edge(o, '-Z', 13580, 1334,1966)
    rib_edge(o, '+Z', 13620, 1883,2066)
    cheeks(o, 13600, 1483,1817)
    finish(o)


def knee_rib(o):
    blank(o, 2)
    # The rail runs right through the knee. One screw interrupts
    # the cheeks, with a full square end between the two post mitres.
    cheeks(o, 13100, 1129,1667)
    cheeks(o, 13100, 1733,1982)
    rib_edge(o, '-Z', 13080, 1129,1960)
    finish(o)


def foot_rib(o):
    blank(o, 1.8)
    # The arm socket stops only 0.5 short of the back. Leave that
    # entire end at stock thickness, including the socket roof.
    cheeks(o, 12640, 1274,1426)
    rib_edge(o, '+Z', 12660, 1234,1549)
    rib_edge(o, '-Z', 12620, 1234,1528)
    finish(o)


r.shape(922, front_beam)
r.shape(927, side_edge)
r.shape(921, neck_beam)
r.shape(923, rear_bar)
r.shape(924, port_plate)
r.shape(925, side_beam)
r.shape(942, crown_plate)
r.shape('936-B', upper_outer)
r.shape('936-A', lower_outer)
r.shape(935, inner_post)
r.shape('937-D', top_rib)
r.shape('937-C', middle_rib)
r.shape('937-B', knee_rib)
r.shape('937-A', foot_rib)
r.finish()
