"""Chest side frames, interlocking shelves, tunnel and nose. Robot mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import math

r = Run('chest_plates_06')

# Both hands use the same stock. Retain the hook and riser footprints even
# where the fittings are wider than the normal limit on an unworked flat.
r.plain('902-D', 'The rail hooks seat on opposite sides of the two shelves.', '-Z +Z')
r.plain(903, 'The front rail and riser clamp the head on opposite copies.', '-Y +Y')
r.plain('919-E', 'The tread beds on the damping sheet across the full span.', '-Z')


def split_folds(o):
    # Retain the large planar faces. Only split a blank if the preceding
    # operation actually left a folded face for the next cut to cross.
    if folded(o.data):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def blank(o, edge):
    r.body(o)
    split_folds(o)
    broken(o, edge / 1000)
    r.holes(o)
    split_folds(o)


def finish(o, *lands, bores=(), rail=False):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.calc_face_angle(0) > math.radians(17):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

    def machined(p, normal):
        for side, plane in lands:
            i = 'XYZ'.index(side[1])
            if (normal[i] * (1 if side[0] == '+' else -1) > .9999
                    and abs(p[i]*1000 - plane) < .05):
                return True
        if rail and abs(normal[0]) > .9999 and 13325 < p[2]*1000 < 14035:
            # The surrounding U-shaped rim can also have its centre in
            # this band. Only grind faces wholly inside the channel.
            at = Vector(r.local(o, p))
            return any((at-centre).length < .0001 for centre in rail)
        for axis, a, b, radius in bores:
            if abs(normal[axis]) > .001:
                continue
            i, j = ((1,2) if axis == 0 else (0,1))
            u, v = 1000*p[i]-a, 1000*p[j]-b
            if (radius*.98 < math.hypot(u,v) < radius+.1
                    and u*normal[i]+v*normal[j] < -.98*radius):
                return True
        return False

    if lands or bores or rail:
        r.paint(o, 'K.Steel', machined)


def profile(line, radius, steps):
    """CCW tangent path with signed radii at the returns of a pocket."""
    def heading(a, b):
        return math.atan2(b[1]-a[1], b[0]-a[0])

    path = []
    for i, (x,y) in enumerate(line):
        a = heading(line[i-1], line[i])
        b = heading(line[i], line[(i+1) % len(line)])
        turn = math.atan2(math.sin(b-a), math.cos(b-a))
        rad = math.copysign(radius, turn)
        run = rad * math.tan(turn/2)
        cx = x-run*math.cos(a)-rad*math.sin(a)
        cy = y-run*math.sin(a)+rad*math.cos(a)
        n = max(1, math.ceil(abs(turn)*steps*2/math.pi - 1e-8))
        for k in range(n+1):
            t = a + turn*k/n
            dx, dy = math.sin(t), -math.cos(t)
            path.append((cx+rad*dx, cy+rad*dy, dx, dy))
    return path


def mill(o, side, plane, room, depth, radius, draft, steps=10, clips=0):
    """One closed die, from 10 mm clear to the floor. Size at the skin."""
    axis = 'XYZ'.index(side[1])
    inward = 1 if side[0] == '-' else -1

    def point(u, v, d=0):
        p = [u,v]
        p.insert(axis, plane + inward*d)
        return tuple(x/1000 for x in p)

    if isinstance(room, tuple):
        u,U,v,V = room
        line = clipped([(u,v),(U,v),(U,V),(u,V)], clips)
    else:
        line = turned(room)
        u,U = min(x for x,y in line), max(x for x,y in line)
        v,V = min(y for x,y in line), max(y for x,y in line)

    face = Face(point(u,v), point(U,v), point(U,V), point(u,V),
                inside=point(u,v,1))
    path = profile(line, radius, steps)
    verts = []
    for d in (-10, depth):
        offset = draft*d/depth
        for x,y,dx,dy in path:
            at = face.at((x-u-offset*dx)/1000, (y-v-offset*dy)/1000, d/1000)
            verts.append(r.local(o, at))

    # Concentric arcs make each connecting quad planar. Both caps are flat.
    n = len(path)
    faces = [list(reversed(range(n))), list(range(n,2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append([i,j,n+j,n+i])
    # YZ, XZ, XY normals are +X, -Y, +Z respectively.
    if inward != (-1 if axis == 1 else 1):
        faces = [f[::-1] for f in faces]
    die = bpy.data.meshes.new('web mill')
    die.from_pydata(verts, [], faces)
    die.update()
    r.cut(o, die)
    split_folds(o)


def inner_web(o):
    blank(o, 1.8)
    # Stop below the shelf's 14760 lower edge. A neck of full plate
    # extends down from the shelf under both ends of the 1450 screw.
    shoulder = [(1158,14380),(1814,14380),(1892,14458),(1892,14624),
                (1782,14734),(1540,14734),(1505,14699),(1395,14699),
                (1360,14734),(1158,14734)]
    # The tunnel bolt and pin line divides the foot. The tall flute tapers
    # past the pair of ports, leaving all eight cam positions at full gauge.
    for side, x in (('-X',705), ('+X',735)):
        mill(o, side, x, shoulder, 9, 28, 4, 8)
        mill(o, side, x, [(1705,13362),(1864,13362),(1920,13434),
                          (1920,14114),(1828,14218),(1705,14218)], 10,45,4,9)
        mill(o, side, x, (1158,2050,13064,13255), 9, 46, 4, 8, (0,112,0,0))
        mill(o, side, x, (1158,1885,12744,12932), 8, 39, 3, 8, (0,91,0,0))
    finish(o, ('-Y',1120), bores=[(0,1500,z,170) for z in (13550,13950)])


def middle_web(o):
    blank(o, 1.8)
    # One continuous T between the two 380 openings. The returns are set
    # back from both collars. The crown stops before the upper cam bracket.
    trunk = [(1694,13360),(1840,13360),(1903,13470),(1903,14713),
             (1694,14713),(1694,14163),(1160,14163),(1160,13888),
             (1694,13888)]
    for side, x in (('-X',1280), ('+X',1310)):
        mill(o, side, x, trunk, 10, 47, 4, 12)
        mill(o, side, x, (1160,1876,12878,13255), 9, 58, 4, 13,
             (0,123,0,72))
        mill(o, side, x, (1160,1465,14821,15100), 8, 42, 3, 12,
             (0,0,95,0))
    finish(o, ('-Y',1120), bores=[(0,1450,z,190) for z in (13650,14400)])


def upper_shelf(o):
    blank(o, 1.5)
    # The outer bay turns the corner behind the inlet. Full stock runs
    # from the outboard cams to the nose and along both sides of the slot.
    outer = [(1356,1598),(1758,1598),(1758,1168),(2084,1168),
             (2084,1660),(1960,1768),(1684,1768),(1684,1880),
             (1605,1952),(1356,1952)]
    for side, z in (('-Z',14760), ('+Z',14780)):
        mill(o, side, z, (782,1244,1598,2032), 6.5, 61, 3, 14,
             (0,0,87,119))
        mill(o, side, z, outer, 6, 41, 3, 12)
        mill(o, side, z, (782,1244,1160,1241), 5, 33, 2.5, 13)
    finish(o, ('-X',735), bores=[(2,x,1420,130) for x in (1000,1580)])


def lower_shelf(o):
    blank(o, 1.5)
    # A handed pair of returns up the two sides of the half-slot. Keep
    # the blind screw at (785,1600) entirely outside the deeper cut.
    inner = [(806,1596),(1159,1596),(1159,1192),(1242,1192),
             (1242,1984),(920,1984),(806,1896)]
    outer = [(1356,1210),(1491,1210),(1491,1596),(1772,1596),
             (1772,1800),(1684,1885),(1356,1885)]
    for side, z in (('-Z',13300), ('+Z',13320)):
        mill(o, side, z, inner, 6, 34, 3, 10)
        mill(o, side, z, outer, 6.5, 42, 3, 11)
    finish(o, ('-X',735), bores=[(2,x,1420,130) for x in (1000,1660)])


def bottom_shelf(o):
    blank(o, 1.5)
    # The return stops at X 1424 below the cam seat. Above it leave the
    # end of the post screw (Y 1220) in a full-thickness crosspiece.
    toe = [(1356,1242),(1605,1242),(1605,1396),
           (1424,1396),(1424,1620),(1356,1620)]
    for side, z in (('-Z',12680), ('+Z',12700)):
        mill(o, side, z, (806,1238,1162,1840), 6.5, 65, 3, 14,
             (0,72,0,148))
        mill(o, side, z, toe, 6, 28, 2.5, 10)
    finish(o, ('-X',735))


def top_shelf(o):
    blank(o, 1.5)
    # Follow the step in the back edge, right out to the hook overhang.
    reach = [(1584,1196),(1732,1196),(1732,1143),(2052,1143),
             (2052,1214),(1928,1306),(1584,1306)]
    for side, z in (('-Z',15180), ('+Z',15200)):
        mill(o, side, z, (969,1250,1145,1346), 6, 34, 3, 6, (0,0,60,0))
        mill(o, side, z, reach, 6, 22, 2.5, 6)
        mill(o, side, z, (1336,1398,1145,1346), 5, 25, 2, 6)
    finish(o, ('-X',735))

def bolt_post(o):
    blank(o, 2.5)
    # Sweep past the tooling sockets at 13673 and washer at 13850,
    # widening again under the upper M24. The head is backed on the left.
    waist = [(1487,13357),(1673,13357),(1673,14248),(1487,14248),
             (1487,13922),(1600,13922),(1600,13606),(1487,13606)]
    for side, y in (('-Y',1120), ('+Y',1170)):
        mill(o, side, y, (1487,1673,12772,13265), 14, 37, 5, 10,
             (0,64,0,0))
        mill(o, side, y, waist, 15, 26, 5, 10)
        mill(o, side, y, (1487,1673,14360,14725), 14, 38, 5, 10,
             (72,0,0,0))
        mill(o, side, y, (1603,1673,14818,15084), 12, 30, 4, 8)
    # Edge grooves end before each shelf. Even at a full-depth crossing
    # they are 17 clear of the broad-face recesses.
    mill(o, '+X', 1700, (1134,1156,13358,14716), 10, 9, 2.5, 7)
    mill(o, '-X', 1460, (1134,1156,12742,13264), 10, 9, 2.5, 7)
    finish(o)


def side_post(o):
    blank(o, 1.6)
    # The blank leans 321.2 in 1560. Follow its centreline instead of
    # projecting an axis-aligned pocket onto a 51.1 wide strip.
    def flute(lo, hi):
        def centre(z):
            return 2013.35 + (z-13160)*321.2/1560
        a,b = centre(lo), centre(hi)
        return [(a-13,lo),(a+13,lo),(b+13,hi),(b-13,hi)]

    for side, y in (('-Y',1120), ('+Y',1200)):
        for lo, hi in ((13365,13828),(13978,14079),(14227,14678)):
            mill(o, side, y, flute(lo,hi), 16, 10, 4, 7)
    finish(o)


def tunnel_wall(o):
    blank(o, 1.5)
    # The rail and latch envelope overrides the broad room in the table.
    # Return around the rail bed at Y 1970, leaving the sloping seat
    # intact. Both open ends run 80 past the opposite edge.
    channel = [(1040,13080),(1760,13080),(1880,13138),(1970,13138),
               (1970,14154),(1910,14154),(1770,14210),(1040,14210),
               (1040,14035),(1850,14035),(1850,13325),(1040,13325)]
    for side, x in (('-X',560), ('+X',600)):
        mill(o, side, x, channel, 12, 38, 4, 18)
    lo, hi = (r.local(o, (0,0,z))[2] for z in (13.324,14.036))
    skins = [r.local(o, (x,0,0))[0] for x in (.560,.600)]
    bed = [f.center.copy() for f in o.data.polygons
           if any(abs(f.center.x-x) < .00005 for x in skins)
           and all(lo < o.data.vertices[i].co.z < hi for i in f.vertices)]
    finish(o, ('-Z',12860), ('+Z',14500), rail=bed)


def tunnel_roof(o):
    blank(o, 2)
    # The top tray narrows between the two hinge lugs. Its second
    # shoulder runs across the rear, well behind the hinge screws.
    crown = [(-530,1165),(530,1165),(530,1795),(380,1795),
             (380,1940),(-380,1940),(-380,1795),(-530,1795)]
    mill(o, '+Z', 14560, crown, 16, 56, 6, 14)
    mill(o, '+Z', 14544, (-436,436,1248,1460), 5, 51, 3, 16,
         (74,74,0,0))
    # At the nose the stock drops to 40. Stop short of both M8 bores
    # and leave the beam under both pairs of blind hinge holes solid.
    mill(o, '-Z', 14500, (-508,508,1165,1580), 19, 68, 6, 21,
         (103,103,0,0))
    nose = [(-508,1670),(508,1670),(508,1812),(362,1812),
            (362,1990),(-362,1990),(-362,1812),(-508,1812)]
    mill(o, '-Z', 14500, nose, 17, 54, 5, 15)
    finish(o)


def tunnel_floor(o):
    blank(o, 1.5)
    # The entire top is the bedding plane for the walls, rubber and sill.
    # Two transverse pockets underneath, with a deeper central step under
    # the entry. Keep the blind striker screws in the front beam.
    mill(o, '-Z', 12820, (-529,529,1165,1520), 13, 72, 5, 26,
         (98,98,0,0))
    apron = [(-529,1614),(529,1614),(529,1868),(394,1868),
             (335,1816),(-335,1816),(-394,1868),(-529,1868)]
    mill(o, '-Z', 12820, apron, 12, 52, 4, 21)
    mill(o, '-Z', 12833, (-424,424,1230,1435), 6, 58, 3, 23,
         (0,0,70,70))
    finish(o, ('+Z',12860))


def sill(o):
    # Leave the lower 5 mm step and the entire underside against the
    # damping sheet. Mill down between the ribs, keeping their crests
    # flush with the original striker and hatch clearance plane.
    blank(o, 1)
    mill(o, '+Z', 12900, (-508,508,1168,1292), 8, 35, 5, 22,
         (60,60,0,0))
    mill(o, '+Z', 12900, (-523,523,1360,1454), 8, 41, 5, 21)
    mill(o, '+Z', 12900, (-523,523,1522,1616), 8, 41, 5, 21)
    mill(o, '+Z', 12900, (-493,493,1684,1786), 8, 32, 5, 21,
         (0,0,60,60))
    mill(o, '+Z', 12900, (-412,412,1848,1884), 5, 16, 3, 19)
    finish(o)


def nose_stiffener(o):
    blank(o, 1.5)
    # The upper flange follows the roof mitre. Both long recesses run
    # nearly to the cheeks, with wider roots at the ends of the beam.
    mill(o, '-Y', 1550, (-528,528,14767,14960), 6.5, 51, 3, 24,
         (0,0,91,91))
    mill(o, '+Y', 1570, (-528,528,14767,14945), 6.5, 51, 3, 24,
         (0,0,91,91))
    finish(o, ('-X',-570), ('+X',570))


def nose_side(o):
    # Keep the welded ledge, its short ends and the inclined drillings
    # as drawn. The inside rib lands directly under the nose stiffener.
    blank(o, .7)
    outside = [(1186,14710),(1784,14710),(1784,14806),
               (1304,15148),(1186,15148)]
    inside = [(1192,14710),(1510,14710),(1510,14966),
              (1318,15130),(1192,15130)]
    mill(o, '+X', 590, outside, 6, 33, 3, 12)
    mill(o, '-X', 570, inside, 6, 37, 3, 10)
    mill(o, '-X', 570, (1610,1770,14710,14818), 5, 27, 2, 7,
         (0,0,52,0))
    finish(o, ('-X',535))


r.shape(905, inner_web)
r.shape(901, middle_web)
r.shape('902-C', upper_shelf)
r.shape('902-B', lower_shelf)
r.shape('902-A', bottom_shelf)
r.shape('902-D', top_shelf)
r.shape(903, bolt_post)
r.shape(904, side_post)
r.shape('919-B', tunnel_wall)
r.shape('919-C', tunnel_roof)
r.shape('919-A', tunnel_floor)
r.shape('919-E', sill)
r.shape('933-C', nose_stiffener)
r.shape(995, nose_side)
r.finish()
