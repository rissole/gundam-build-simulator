"""Spine, shoulder bands, ties and pack mountings. Dimensions here are mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from neck_index import index_mark
from curved import *
from math import atan2, ceil, cos, hypot, pi, sin, tan

r = Run('chest_plates_02')


def rect(a, b, c, d):
    return [(a, c), (b, c), (b, d), (a, d)]


def plane(side, station):
    # u,v are the two remaining robot coordinates in their usual order.
    def pt(u, v, d=0):
        a = [u, v]
        a.insert('XYZ'.index(side[1]), station/1000 + d)
        return tuple(a)
    return Face(pt(0, 0), pt(1, 0), pt(1, 1), pt(0, 1),
                inside=pt(0, 0, -.01 if side[0] == '+' else .01))


def solid_mesh(o, points, faces):
    bm = bmesh.new()
    verts = [bm.verts.new(r.local(o, p)) for p in points]
    for face in faces:
        bm.faces.new([verts[i] for i in face])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new('die')
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def loft(o, a, b):
    # Two caps, identical station order. No rim loop coincident with the work.
    n = len(a)
    assert n == len(b)
    return solid_mesh(o, a+b, [range(n-1, -1, -1), range(n, 2*n)] +
                      [(i, j, j+n, i+n) for i in range(n) for j in [(i+1) % n]])


def mill_path(outline, radius, quality):
    # Each station is a tangent point and an outward unit normal. Offsetting
    # these pairs preserves the correspondence even at a re-entrant corner.
    path = []
    line = turned(outline)
    for i, (x, y) in enumerate(line):
        def heading(p, q):
            return atan2(q[1]-p[1], q[0]-p[0])
        a = heading(line[i-1], line[i])
        b = heading(line[i], line[(i+1) % len(line)])
        sweep = (b-a+pi) % (2*pi)-pi
        rad = radius if sweep > 0 else -radius
        run = rad*tan(sweep/2)
        cx = x-run*cos(a)-rad*sin(a)
        cy = y-run*sin(a)+rad*cos(a)
        count = max(1, ceil(abs(sweep)*2*quality/pi-1e-7))
        for j in range(count+1):
            f = a+sweep*j/count
            nx, ny = sin(f), -cos(f)
            path.append((cx+rad*nx, cy+rad*ny, nx, ny))
    return path


def recess(o, face, outline, deep, radius, draft=3, quality=7, ledge=0):
    path = mill_path(outline, radius, quality)

    def ring(d, shrink):
        return [face.at((x-nx*shrink)/1000, (y-ny*shrink)/1000, d/1000)
                for x, y, nx, ny in path]

    # A ledge takes a separate pass through the first floor. Extend the
    # slope to air so the mouth has exactly the dimensions given above.
    if ledge:
        r.cut(o, loft(o, ring(-10, -4), ring(3.5, 1.4)))
    r.cut(o, loft(o, ring(-10, ledge-10*draft/deep), ring(deep, ledge+draft)))


def room(o, side, station, extent, deep, radius, clip=0, **kw):
    outline = rect(*extent)
    if clip:
        outline = clipped(outline, clip)
    recess(o, plane(side, station), outline, deep, radius, **kw)


def blank(o, bevel):
    r.body(o)
    broken(o, bevel/1000)
    r.holes(o)


def seats(o, *lands):
    # Only whole planes, with any edge breaks and tool walls left dark.
    def match(p, n):
        for side, station in lands:
            k = 'XYZ'.index(side[1])
            if abs(1000*p[k]-station) < .08 and n[k]*(1 if side[0] == '+' else -1) > .9999:
                return True
        return False
    r.paint(o, 'K.Steel', match)


def sharp(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for e in bm.edges:
        if e.is_manifold and e.calc_face_angle(0) > .34:
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()


# The cover is clamped hard at the two ends. The lands reach all the way
# across there. A wide saddle in the middle carries the single free screw.
def rail_cover(o):
    blank(o, 3)
    outside = plane('-Y', -1360)
    recess(o, outside, [(790,12944), (970,12944), (970,13457),
                        (930,13524), (830,13524), (790,13457)],
           8.5, 29, 4, 14, ledge=12)
    recess(o, outside, [(830,13604), (930,13604), (970,13671),
                        (970,14114), (790,14114), (790,13671)],
           8.5, 29, 4, 14)
    # The block behind the screw extends further up than down.
    room(o, '+Y', -1335, (800,960,12920,13522), 8, 24, [0,0,39,39], quality=11)
    room(o, '+Y', -1335, (800,960,13712,14248), 8, 24, 41, quality=11)
    room(o, '+Y', -1335, (800,960,14444,14626), 7, 25, [36,36,0,0], quality=10)
    # The lip over the rail's open top, 10 thick: two shallow trays with
    # a rib between them, in line with the web's middle.
    for x0, x1, clip in ((782,872,[0,0,24,0]), (888,978,[0,0,0,24])):
        room(o, '+Z', 14660, (x0,x1,-1312,-1118), 3.5, 15, draft=2)
    # Under the lip, inside the rail's channel, one stiffening rib.
    r.join(o, r.solid('box', .876, .884, -1.336, -1.150, 14.643, 14.6515, on=o))
    seats(o, ('+Y', -1335))
    sharp(o)


# The outboard wall is uninterrupted between the pins. On the other wall
# the groove ends before the bracket slots and picks up below the riser.
def top_band(o):
    blank(o, 3.5)
    room(o, '+Z', 14850, (1443,1637,-571,575), 8.5, 32,
         [52,0,52,0], draft=4, quality=10, ledge=13)
    room(o, '+Z', 14850, (1614,1654,625,1084), 7, 16)
    # Its front end carries on inboard of the bracket's screws.
    recess(o, plane('-Z',14825), [(1496,-564), (1584,-564), (1627,-521),
           (1627,508), (1562,573), (1562,668), (1478,668), (1453,643),
           (1453,-521)], 7.5, 26, 3, 9)
    room(o, '-Z', 14825, (1485,1622,826,966), 7, 22, [0,0,43,0])
    room(o, '-Z', 14825, (1452,1512,-769,-626), 7, 18)
    room(o, '+X', 1670, (-731,1000,14756,14834), 8, 21, [0,25,0,25], quality=9)
    room(o, '-X', 1410, (-539,533,14756,14834), 8, 21, [25,0,25,0], quality=9)
    room(o, '-X', 1410, (768,1002,14755,14785), 7, 12)
    for side, x, end in [('-X',1645,885), ('+X',1435,555)]:
        room(o, side, x, (-560,end,14779,14811), 7, 13)
    for side, y in [('-Y',-820), ('+Y',1110)]:
        room(o, side, y, (1431,1649,14758,14832), 8, 19, [23,23,0,0])
    seats(o, ('-Z',14740))
    sharp(o)


def beam_back(o):
    blank(o, 4)
    # A diagonal run-out into the first web, then a narrow bay between
    # webs and a shorter, opposite-handed run-out at the shoulder.
    for side, y, lo, hi, web, shoulder in [
            ('-Y',-1100,14234,14566,742,1380),
            ('+Y',-1060,14239,14561,780,1360)]:
        room(o, side, y, (31,555,lo,hi), 13, 46, [0,94,94,0],
             draft=6, quality=11, ledge=17 if side == '-Y' else 0)
        room(o, side, y, (633,web,lo,hi), 11, 37, draft=5, quality=10)
        room(o, side, y, (1016 if side == '-Y' else 984,shoulder,lo,hi),
             12, 42, [82,0,0,82], draft=5, quality=11)
    # Leave the row of pins and the two pairs of washers on one full land.
    room(o, '-Y', -1100, (1456,1530,14211,14589), 10, 30, draft=5, quality=9)
    room(o, '+X', 1700, (-1091,-1072,14302,14498), 7, 8, draft=2)
    seats(o, ('+Y',-1060), ('-X',0))
    sharp(o)


def band_floor(o):
    blank(o, 3)
    # The two faces exchange places on the other side. The left edge of
    # the long cut jogs round the tongue support. Keep the cross strap at
    # the break in that support and a much deeper land under both bolts.
    for side, z in [('-Z',14740), ('+Z',14765)]:
        f = plane(side, z)
        recess(o, f, [(1502,-538), (1626,-538), (1626,107), (1456,107),
                      (1456,-197), (1502,-265)], 8, 33, 5, 12,
               ledge=13 if side == '-Z' else 0)
        # Carry only the middle past the fasteners. The shoulder clears the
        # first hole by 50 along Y and the stem by 32 across X; the slant
        # leaves the cable clamp at X1470, Y600 on full metal.
        recess(o, f, [(1460,189), (1573,189), (1620,236), (1620,565),
                      (1558,565), (1558,661), (1505,661), (1505,590),
                      (1460,545)], 8, 24, 5, 12)
        room(o, side, z, (1452,1628,723,870), 7, 27, [43,0,43,0],
             draft=4, quality=11)
    seats(o, ('-X',1435), ('+X',1645), ('-Y',-600))
    sharp(o)


# Same pitches on the column and both closing plates. The twin flutes on
# the outside draw in at the end bolts, leaving a spine down the screw line.
def upright(o, side, station, centre, span, paired):
    f = plane(side, station)
    for hand in (-1, 1):
        line = rect(30,span,12981,14149)
        if paired:
            # At Z 13020 the opening ends inboard of the washer.
            line = [(30,13013), (span,13117), (span,14013), (30,14117)]
        recess(o, f, [(centre+hand*u, v) for u,v in line],
               8, 20 if paired else 31, 4, 10 if paired else 14,
               ledge=0 if paired else 12)


def bays(o, side, station, centre, half):
    for lo, hi, corners in [(13102,13397,[0,0,43,43]),
                             (13472,13778,48), (13852,14024,[43,43,0,0])]:
        room(o, side, station, (centre-half,centre+half,lo,hi), 8, 26, corners,
             draft=4, quality=10)


def column_side(o):
    blank(o, 3)
    upright(o, '+X', 250, -960, 116, True)
    bays(o, '-X', 225, -960, 99)
    # The return flanges are rolled channels. Only the outside flutes
    # continue past the rungs. The toes at X130 bear on the covers.
    # Inside they stay calm: only the web is parted, where the rungs bear.
    for side, y in [('-Y',-1100), ('+Y',-820)]:
        # One flute the whole way up, drawn in round the two cable clamps
        # that stand at X200, Z 13250 and 13950.
        line = [(153,12984), (227,12984)]
        for z in (13250, 13950):
            line += [(227,z-55), (180,z-22), (180,z+22), (227,z+55)]
        recess(o, plane(side, y), line+[(227,14146), (153,14146)],
               8, 26, 4, 8)
    seats(o, ('-X',130), ('-X',225), ('+Z',14180))
    sharp(o)


def column_plate(o):
    blank(o, 3)
    upright(o, '-Y', -1100, 0, 111, False)
    bays(o, '+Y', -1075, 0, 99)
    seats(o, ('+Y',-1075), ('-X',-130), ('+X',130))
    sharp(o)


def header_lid(o):
    blank(o, 2)
    # A single dished lid with a long shear rib beneath, set diagonally
    # between the two screws, leaving the cable run completely clear.
    recess(o, plane('+Z',12950),
           [(291,-1059),(1200,-1059),(1290,-983),(1290,-861),
            (384,-861),(291,-937)], 6.5, 36, 4, 16, ledge=15)
    bottom = plane('-Z',12930)
    recess(o, bottom, [(285,-1046),(796,-1046),(652,-874),(285,-874)],
           6, 31, 4, 15)
    recess(o, bottom, [(889,-1046),(1258,-1046),(1258,-874),(745,-874)],
           6, 31, 4, 15)
    seats(o, ('-X',250), ('-Z',12930))
    sharp(o)


def tie_stud(o, base, direction):
    # A single closed skin. The two ties use the same angular datum, but
    # advance in opposite axial directions, reversing the hand of the helix.
    # The narrow root stays within the tolerance of the nominal turned seat.
    n, turns = 24, 10
    points, faces = [], []
    dx, dz = direction
    for i in range(n):
        theta = 2*pi*i/n
        stations = [(-4,18), (4,18)]
        for k in range(turns):
            t = 9+10*(k+i/n)
            stations.extend([(t,18), (t+1.1,17.64), (t+2.2,18)])
        stations.extend([(117,18), (120,15)])
        for t, rad in stations:
            a = rad*cos(theta) * (1 if dz > 0 else -1)
            b = rad*sin(theta)
            points.append(((base[0]+dx*t+dz*a)/1000, (1085+b)/1000,
                           (base[1]+dz*t-dx*a)/1000))
    m = len(stations)
    for i in range(n):
        a, b = i*m, (i+1)%n*m
        for j in (0, m-2):
            faces.append((a+j,b+j,b+j+1,a+j+1))
        if i < n-1:
            for j in range(1, m-2):
                faces.append((a+j,b+j,b+j+1,a+j+1))
    # Close the seam one pitch on. Triangle fans run out the first and
    # last partial turn into the two cylindrical lands.
    a = (n-1)*m
    for j in range(2, m-6):
        faces.append((a+j,j+3,j+4,a+j+1))
    faces.append((a+2,a+1,1))
    for j in range(1,5):
        faces.append((a+2,j,j+1))
    for j in range(m-6,m-2):
        faces.append((m-3,a+j+1,a+j))
    faces.append((m-3,m-2,a+m-2))
    faces.extend([range(0,n*m,m), range(m-1,n*m,m)])
    return solid_mesh(o, points, faces)


def tie(o, outline, base, hand, free_spans):
    # Work from the stud shoulder towards the eye. Keep the shelves'
    # transverse bearing lands, including the wide one on the reversed copy.
    def section(y):
        return [(x/1000,y/1000,z/1000) for x,z in outline]
    r.swap(o, loft(o, section(1050), section(1120)))
    broken(o, .004)
    length = hypot(510,2440)
    dx, dz = -hand*510/length, hand*2440/length
    r.join(o, tie_stud(o, base, (dx,dz)))
    r.holes(o)
    for side, start, end in free_spans:
        line = [(base[0]-dx*t+dz*u, base[1]-dz*t-dx*u)
                for u,t in [(-23,start),(23,start),(40,start+60),
                            (40,end-60),(24,end),(-24,end),(-40,end-60),(-40,start+60)]]
        recess(o, plane(side, 1050 if side == '-Y' else 1120), line, 19, 19, 6, 7)
    if hand < 0:
        # Left-hand witness groove across the shoulder.
        groove = [(base[0]-dx*t+dz*u, base[1]-dz*t-dx*u)
                  for u,t in rect(-45,45,16,31)]
        recess(o, plane('+Y',1120), groove, 5, 6, 2, 6)
    seats(o, ('-Y',1050))
    sharp(o)


def lower_tie(o):
    tie(o, [(1101.5,12538.8),(1219,12563.3),(983.7,13689),(866.2,13664.5)],
        (924.9,13676.7), 1, [('-Y',50,825), ('+Y',50,340), ('+Y',404,953)])


def upper_tie(o):
    tie(o, [(806.9,13948.3),(924.3,13972.9),(688.5,15101.2),(571,15076.7)],
        (865.6,13960.6), -1, [('-Y',50,965), ('+Y',55,328)])


def rib_cover(o):
    blank(o, 1.8)
    # 20 horizontally is only 18.94 on the normal. The holes are horizontal,
    # so the narrowest screw margins are set in Y, independent of the slope.
    for x, sign in [(1439.7,1), (1459.7,-1)]:
        def point(y, z):
            return ((x+(z-12980)*159.4/470)/1000, y/1000, z/1000)
        f = Face(*(point(y,z) for y,z in rect(890,1110,12980,13450)),
                 inside=((x+10*sign)/1000,1,12.98))
        if sign == 1:
            line = rect(927,1073,13007,13423)
        else:
            line = [(974,13004),(1081,13004),(1081,13353),
                    (1026,13426),(919,13426),(919,13077)]
        recess(o, f, [(u*1000,v*1000) for u,v in
                      (f.uv(point(y,z)) for y,z in line)], 5.5, 23, 3, 10,
               ledge=10 if sign == -1 else 0)
    seats(o, ('-Z',12980), ('+Z',13450))
    sharp(o)


def beam_web(o):
    blank(o, 2.5)
    # One continuous C around the cable opening. The rear pillar remains
    # solid for the two long blind holes which finish at Y -1019.
    line = [(-1037,14228),(-697,14228),(-697,14572),(-1037,14572),
            (-1037,14552),(-980,14507),(-733,14507),(-733,14293),
            (-980,14293),(-1037,14248)]
    for side, x in [('-X',585), ('+X',615)]:
        recess(o, plane(side,x), line, 8, 12, 3, 7)
    seats(o, ('-Y',-1060), ('+Y',-680), ('-Z',14210), ('+Z',14590))
    sharp(o)


def column_rung(o):
    blank(o, 2.5)
    # Scalloped webs between the cable ring and the two tapped ears.
    # At the ear the blind drill ends at +/-164. It has just 7 of cover.
    flank = [(82,-1058),(188,-1058),(208,-1038),(208,-996),
             (194,-982),(160,-982),(148,-970),(148,-950),
             (160,-938),(194,-938),(208,-924),(208,-882),
             (188,-862),(82,-862),(62,-882),(62,-903),
             (83,-928),(83,-992),(62,-1017),(62,-1038)]
    for side, z in [('+Z',13450), ('-Z',13420)]:
        for hand in (-1,1):
            mitred(o, plane(side,z), [(x*hand,y) for x,y in flank], 8, 4)
    seats(o, ('+X',225), ('-X',-225), ('+Y',-845), ('-Y',-1075))
    sharp(o)


def mitred(o, face, outline, depth, slope):
    path = turned(outline)
    def edge(d):
        ring = []
        for i, p in enumerate(path):
            a = (Vector(p)-Vector(path[i-1])).normalized()
            b = (Vector(path[(i+1)%len(path)])-Vector(p)).normalized()
            v = Vector((-a.y-b.y,a.x+b.x)) * (slope*d/depth/(1+a.dot(b)))
            ring.append(face.at((p[0]+v.x)/1000, (p[1]+v.y)/1000, d/1000))
        return ring
    r.cut(o, loft(o, edge(-10), edge(depth)))


def underside_cover(o):
    # One turned recess. Retain the complete original bayonet profile and
    # don't project below the part as the catches sweep through a quarter turn.
    r.body(o)
    r.holes(o)
    # 28 sides outside, 14 inside, where the ring is less than half as wide.
    def circle(rad, z, n):
        return [(rad*cos(i*2*pi/n)/1000, rad*sin(i*2*pi/n)/1000, z/1000)
                for i in range(n)]
    points = circle(180,14840,28)+circle(171.5,14857,28)+circle(80.5,14857,14)+circle(72,14840,14)
    faces = [(i,(i+1)%28,28+(i+1)%28,28+i) for i in range(28)]
    for i in range(14):
        k = (i+1)%14
        faces.append((56+i,56+k,70+k,70+i))
        for wide, tight in ((0,70), (28,56)):
            a, b, c = wide+2*i, wide+2*i+1, wide+(2*i+2)%28
            faces += [(a,b,tight+i), (b,tight+k,tight+i), (b,c,tight+k)]
    r.cut(o, solid_mesh(o, points, faces))
    index_mark(r, o, .151)
    sharp(o)


def window_cover(o):
    blank(o, 1.5)
    # Two wide pressings. The rear die follows each crown up, so even the
    # sloping return has the full backing of the front pressing. The flat
    # border stays on the seal all the way round.
    outside, inside = plane('-Y',-963), plane('+Y',-952.5)
    for hand in (-1,1):
        line = [(hand*x,z) for x,z in [(10,14967),(133,14967),
                                        (133,15190),(98,15233),(10,15233)]]
        path = mill_path(line, 22, 8)
        def crown(h):
            return [outside.at((x-nx*h)/1000,(y-ny*h)/1000,-h/1000)
                    for x,y,nx,ny in path]
        r.join(o, loft(o, crown(-2), crown(6.5)))
        recess(o, inside, [(hand*x,z) for x,z in [(20,14981),(123,14981),
                (123,15186),(94,15219),(20,15219)]], 6.5, 19, 6.5, 8)
    sharp(o)


def pad_cheeks(o, bottom, shelf):
    # The blind transverse slot stops 20 from either cheek. Leave an
    # unbroken ledge under the hook and a wide bearing at the rail cover.
    for side, x in [('-X',760), ('+X',1000)]:
        room(o, side, x, (-1444,-1376,bottom+21,shelf-17),
             12, 16, [22,0,22,0], draft=5, quality=9)
    room(o, '-Z', bottom, (792,968,-1442,-1378), 12, 20, draft=5, quality=8)
    seats(o, ('+Y',-1360), ('+Y',-1420), ('+Z',shelf))
    sharp(o)


def lower_pad(o):
    blank(o, 4)
    # A deep fork under the lip. Its central tongue carries the upper
    # fixing. Two low haunches leave a full boss round the pack threads.
    f = plane('-Y',-1460)
    recess(o, f, [(782,12829),(851,12829),(851,12904),(909,12904),
                  (909,12829),(978,12829),(978,12962),(782,12962)],
           14, 16, 6, 9)
    for hand in (-1,1):
        recess(o, f, [(880+hand*x,z) for x,z in
               [(26,12735),(98,12735),(98,12775),(51,12775),(26,12759)]],
               11, 10, 4, 8)
    pad_cheeks(o, 12720, 12920)


def upper_pad(o):
    blank(o, 4)
    # Extend the shoulders down either side of the upper screw. Both
    # pockets stop at the thick crossbar carrying the pair of M24 threads.
    f = plane('-Y',-1460)
    recess(o, f, [(782,14381),(835,14381),(861,14428),(899,14428),
                  (925,14381),(978,14381),(978,14580),(782,14580)],
           15, 21, 5, 11, ledge=9)
    recess(o, f, [(782,14170),(978,14170),(978,14317),(924,14317),
                  (899,14254),(861,14254),(836,14317),(782,14317)],
           16, 19, 6, 11)
    pad_cheeks(o, 14150, 14540)


r.plain(233, 'The two hook pads clamp against the entire width of the cover.', '-Y')
r.plain(241, 'The top lugs, cable clamp and rail riser need the end lands.', '+Z')
r.shape(233, rail_cover)
r.shape(241, top_band)
r.shape(227, beam_back)
r.shape(244, band_floor)
r.shape(282, upper_tie)
r.shape(281, lower_tie)
r.shape(212, column_side)
r.shape(272, column_plate)
r.shape(273, header_lid)
r.shape(271, rib_cover)
r.shape(236, upper_pad)
r.shape(235, lower_pad)
r.shape(213, column_rung)
r.shape(371, underside_cover)
r.shape(223, beam_web)
r.shape(373, window_cover)
r.finish(budgets={'CH-371':1400})
