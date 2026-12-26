"""Sill, edge angles and the leaning side-skin frame. Dimensions in mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from math import atan2, ceil, copysign, cos, pi, sin, tan

r = Run('chest_plates_15')
r.plain(331, 'The sill rubber needs an uninterrupted bed between the square peg heads.', '-Y')


def split_folds(o):
    if folded(o.data):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def finish(o, *seats):
    split_folds(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for edge in bm.edges:
        if edge.calc_face_angle(0) > 17*pi/180:
            edge.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

    def ground(p, n):
        for side, plane in seats:
            i = 'XYZ'.index(side[1])
            if n[i]*(1 if side[0] == '+' else -1) > .9999 and abs(p[i]*1000-plane) < .05:
                return True
        return False

    if seats:
        r.paint(o, 'K.Steel', ground)


def rect(u,U,v,V):
    return [(u,v), (U,v), (U,V), (u,V)]


def profile(line, radius, steps):
    """Tangent arcs with fixed centres through the draught. Return outward offsets."""
    def bearing(a,b):
        return atan2(b[1]-a[1], b[0]-a[0])

    for i,(x,y) in enumerate(line):
        a = bearing(line[i-1], line[i])
        b = bearing(line[i], line[(i+1) % len(line)])
        sweep = (b-a+pi) % (2*pi)-pi
        if not radius:
            t = a+sweep/2
            k = 1/cos(sweep/2)
            yield x,y,k*sin(t),-k*cos(t)
            continue
        rad = copysign(radius, sweep)
        run = rad*tan(sweep/2)
        cx = x-run*cos(a)-rad*sin(a)
        cy = y-run*sin(a)+rad*cos(a)
        count = max(1, ceil(abs(sweep)*2*steps/pi-1e-8))
        for j in range(count+1):
            t = a+sweep*j/count
            nx,ny = sin(t),-cos(t)
            yield cx+rad*nx,cy+rad*ny,nx,ny


def loft(o, rows, forward):
    """Closed rings in the same order. forward is the sign of (u cross v) dot travel."""
    n = len(rows[0])
    assert all(len(row) == n for row in rows)
    verts = [r.local(o, p) for row in rows for p in row]
    faces = [list(reversed(range(n))), list(range(len(verts)-n, len(verts)))]
    for k in range(0,len(verts)-n,n):
        for i in range(n):
            a,b = k+i,k+(i+1)%n
            faces.append([a,b,b+n,a+n])
    if forward < 0:
        faces = [f[::-1] for f in faces]
    die = bpy.data.meshes.new('sill profile')
    die.from_pydata(verts, [], faces)
    die.update()
    return die


X, Y, Z = Vector((1,0,0)), Vector((0,1,0)), Vector((0,0,1))


def plane(origin, u, v, inward):
    """A flat Face with an explicit mill datum and positive depth into the stock."""
    a = Vector(origin)/1000
    return Face(a, a+u, a+u+v, a+v, inside=a+inward)


def die(o, f, line, levels, radius=0, steps=7):
    path = list(profile(turned(line), radius, steps))
    rows = [[f.at((x-nx*s)/1000, (y-ny*s)/1000, d/1000)
             for x,y,nx,ny in path] for d,s in levels]
    sign = Vector(f.u).cross(Vector(f.v)).dot(Vector(f.n))
    return loft(o, rows, sign)


def mill(o, f, room, depth, radius, draft, steps=7):
    # Room is the outline at the skin. Continue the draft through that
    # plane without a seam. Negative depth builds a pad with a 1.5 mm root.
    line = rect(*room) if isinstance(room, tuple) else room
    levels = [(-10, -10*draft/depth), (depth, draft)] if depth > 0 else [
        (depth, draft), (1.5, 1.5*draft/depth)]
    tool = die(o, f, line, levels, radius, steps)
    (r.cut if depth > 0 else r.join)(o, tool)
    split_folds(o)


def drill(o, bevel):
    split_folds(o)
    broken(o, bevel/1000)
    split_folds(o)
    r.holes(o)
    split_folds(o)


def sill(o):
    r.body(o)
    face = plane((0,-1110,0), X, Z, -Y)
    # End doublers wrap the last countersink. Open the throats toward
    # the ends of the bar so a driver can approach along the sill.
    for side in (-1,1):
        cheek = [(486,11294),(621,11294),(643,11306),(643,11318),
                 (577,11318),(560,11328),(560,11342),(577,11352),
                 (643,11352),(643,11364),(621,11376),(486,11376)]
        mill(o, face, [(side*x,z) for x,z in cheek], -5.8, 5.5, 2.6)
    # Return along the free edge over the joint of the two frame halves.
    mill(o, face, (-243,243,11360,11377), -4.8, 8, 3.2, 10)
    drill(o, 1.1)
    crown = plane((0,-1104.2,0), X, Z, -Y)
    for side in (-1,1):
        mill(o, crown, (side*499,side*544,11306,11364), 3.8, 11, 1.5, 10)
    finish(o, ('+Y',-1110))


def front_axes(o):
    # Use the stock itself for the common skin inclination. In particular,
    # the outside post leans in X as well as following the skin in Y.
    r.body(o)
    face = max(o.data.polygons, key=lambda p: p.normal.y)
    n = face.normal.copy().normalized()
    # A triangulated rectangle has two different polygon centres.
    # Take the centre of the complete section and its short edge instead.
    corners = [p.co.copy() for p in o.data.vertices]
    u = X
    if o.name.startswith('CH-337'):
        edge = min((b-a for a in corners for b in corners),
                   key=lambda e: abs(e.length-.036))
        u = edge.normalized()
        if u.x < 0:
            u = -u
    v = u.cross(n).normalized()
    centre = sum(corners,Vector())/len(corners)
    centre += n*max((p-centre).dot(n) for p in corners)
    centre = (centre + Vector(r.parts[o.name].at))*1000
    return centre, u, v, n


def tie(o, stations):
    c,u,v,n = front_axes(o)
    f = plane(c, u, v, -n)
    # Set out both waists from the four actual screw axes. Carry the
    # whole 36 mm section through the feet of the ribs and narrow to 30.
    bolts = [(Vector(point)-c).dot(v) for point in stations]
    bays = [(a+33,b-33) for a,b in zip(bolts,bolts[1:])]
    for a,b in bays:
        for side in (-1,1):
            cut = [(side*x,y) for x,y in [(15,a+16),(15,b-16),(22,b+12),(22,a-12)]]
            r.cut(o, die(o, f, cut, [(-5,0),(15,0)]))
            split_folds(o)
    drill(o, 1.1)
    # Mill only the forward side of the 10 stock. The web stays 6.4 thick.
    for a,b in bays:
        mill(o, f, (-8.5,8.5,a,b), 3.6, 8, 1.5, 11)
    finish(o)


def outer_post(o):
    tie(o, [(1310,-1227,11540.9),(1390,-1293.1,11940.9),
            (1460,-1350.9,12290.9),(1510,-1392.2,12540.9)])


def inner_post(o):
    tie(o, [(1056,-1227,11540.9),(1056,-1293.1,11940.9),
            (1056,-1350.9,12290.9),(1056,-1392.2,12540.9)])


def rib(o, start, end, front, depth=6.8):
    c,u,v,n = front_axes(o)
    c.x = 0
    # A 25 x 40 section with a full rubber bed behind it. Keep the long
    # grooves centred on the thickness, leaving two 6.5 mm flanges.
    mid = c - 12.5*n
    top = plane(mid+20*v, X, n, -v)
    bottom = plane(mid-20*v, X, n, v)
    cheek = plane(c, X, v, -n)
    drill(o, 1.8)
    for f in (top,bottom):
        mill(o, f, (start,end,-6,6), depth, 5.6, 1.35, 7)
    for a,b in front:
        mill(o, cheek, (a,b,-8.5,8.5), 4.4, 8, 1.8, 7)
    finish(o)


def nose_rib(o):
    # The larger buffer hole takes the full section at the inboard end.
    rib(o, 869,1399, [(1089,1199),(1241,1350)])


def hanger_rib(o):
    rib(o, 919,1469, [(970,1027),(1313,1361)])


def top_rib(o):
    rib(o, 1026,1519, [(1086,1279),(1321,1478)])


def foot_rib(o):
    # Stop the flutes inside the M16 pair. The whole front carries the
    # wedge block or the ends of the two posts.
    rib(o, 1131,1249, [], 8.6)


def angle(o, along, across, length):
    r.body(o)
    points = [(p.co+Vector(r.parts[o.name].at))*1000 for p in o.data.vertices]
    root = min(p.dot(across) for p in points)*across + min(p.dot(along) for p in points)*along
    outer = plane(root, along, Y, across)
    inner = plane(root+5*across, along, Y, -across)
    for end,s in ((0,1),(length,-1)):
        notch = [(end+s*x,y) for x,y in [(-5,-1019),(22,-995),(-5,-995)]]
        r.cut(o, die(o, outer, notch, [(-6,0),(12,0)]))
    drill(o, .85)
    # Press one broad bead parallel to the bend. The reverse die uses
    # concentric returns set in 2 mm to keep metal through the slopes.
    outline = [(17,-1076),(length-17,-1076),(length-17,-1034),
               (length-39,-1013),(39,-1013),(17,-1034)]
    # Press towards the opening, away from the frame and the screw path.
    mill(o, outer, outline, -4.6, 14, 7.5, 12)
    r.cut(o, die(o, inner, outline, [(-10,2-10*7.5/4.6),(4.6,9.5)], 14, 12))
    finish(o, ('-Y',-1100))


def long_angle(o):
    angle(o, Z, X, 464)


def short_angle(o):
    angle(o, (Z-X).normalized(), (X+Z).normalized(), 280)


def foot_block(o):
    r.body(o)
    drill(o, 1.15)
    # The square pad and the inclined bearing stay full. Follow the wedge
    # on its free edges, leaving the large through-bolts in solid towers.
    top = plane((0,0,11575), X, Y, -Z)
    bottom = plane((0,0,11525), X, Y, Z)
    mill(o, top, (1129,1251,-1158,-1141), 7, 8, 1.8, 10)
    mill(o, bottom, (1125,1255,-1151,-1141), 10.5, 4.6, 1.2, 9)
    for x,normal in [(1094.5,X),(1285.5,-X)]:
        end = plane((x,0,0), Y, Z, normal)
        mill(o, end, (-1151,-1142,11532,11568), 2.6, 4.2, .9, 8)
    finish(o, ('+Y',-1136))


def peg(o):
    # Keep the square captive head, a full 20 diameter through the
    # frame and wedge, then turn the projecting end down for entry.
    spindle = plane((420,0,11345), X, Z, Y)
    head = clipped(rect(-14,14,-14,14), 1.5)
    r.swap(o, die(o, spindle, head, [(-1124,.55),(-1123.45,0),
                                    (-1118.55,0),(-1118,.55)]))
    rows = []
    for y,radius in [(-1119.5,10),(-1081,10),(-1078.5,8.4),(-1070,8.4),(-1068,6.4)]:
        rows.append([spindle.at(radius*cos(i*pi/12)/1000, radius*sin(i*pi/12)/1000, y/1000)
                     for i in range(24)])
    r.join(o, loft(o, rows, -1))
    split_folds(o)
    r.holes(o)
    finish(o)


def turn_plate(o):
    # Keep the full width across the key slot and a parallel seat at
    # each screw. The four shoulders fall away towards the short ends.
    face = plane((435,-1100,11455), (X+Z).normalized(), (Z-X).normalized(), Y)

    def rim(a,b,c,d):
        return [(-a,-d),(-c,-b),(c,-b),(a,-d),(a,d),(c,b),(-c,b),(-a,d)]

    # The mitres stay parallel through the draw, including the two
    # edge breaks, so every shoulder is a plane.
    levels = [(0,rim(25.7,12.7,24.5,12.3)), (.3,rim(26,13,24.5,12.5)),
              (1.6,rim(26,13,24.5,12.5)), (3.2,rim(26,13,7.1,6.7)),
              (4.4,rim(26,13,7.1,6.7)), (5,rim(25.4,12.4,6.8,6.2))]
    rows = [[face.at(x/1000,y/1000,d/1000) for x,y in outline] for d,outline in levels]
    r.swap(o, loft(o, rows, -1))
    split_folds(o)
    # The key bears right up to the mouth during its quarter turn.
    r.holes(o)
    finish(o)


r.shape(331, sill)
r.shape('337-B', outer_post)
r.shape('337-A', inner_post)
r.shape('336-C', nose_rib)
r.shape('336-B', hanger_rib)
r.shape('336-A', top_rib)
r.shape('324-A', long_angle)
r.shape('336-D', foot_rib)
r.shape('324-B', short_angle)
r.shape(339, foot_block)
r.shape(332, peg)
r.shape(328, turn_plate)
r.finish()
