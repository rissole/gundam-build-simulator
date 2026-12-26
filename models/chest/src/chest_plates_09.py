"""Cockpit door sections, lock and strikers. Robot dimensions in mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from math import atan2, ceil, copysign, cos, pi, sin, tan

r = Run('chest_plates_09')
r.as_drawn(613, 'Ground journal with two square drives, a thrust flange and a fitted gear key.')
r.as_drawn(614, 'The shaft, gear and spring ring enclose all six faces of the drive key.')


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


def prism(o, axis, lo, hi, line):
    return r.solid('prism', [(x/1000,y/1000) for x,y in turned(line)],
                   axis, lo/1000, hi/1000, on=o)


def blank(o, edge, *mitres, angle=35, least=0):
    r.body(o)
    split_folds(o)
    for axis,lo,hi,x,y,dx,dy in mitres:
        # Only the diagonal meets the stock.
        r.cut(o, prism(o, axis, lo, hi, [(x-dx,y-dy), (x+2*dx,y-dy), (x-dx,y+2*dy)]))
        split_folds(o)
    broken(o, edge/1000, angle=angle, least=least/1000)
    split_folds(o)
    r.holes(o)
    split_folds(o)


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
    die = bpy.data.meshes.new('door profile')
    die.from_pydata(verts, [], faces)
    die.update()
    return die


def field(o, side, plane, room, depth, radius, draft, steps=8, clip=0, raised=False):
    """Two rings only, with the specified room at the skin of the part."""
    axis = 'XYZ'.index(side[1])
    inward = 1 if side[0] == '-' else -1

    def xyz(u,v,d=0):
        p = [u,v]
        p.insert(axis, plane+inward*d)
        return tuple(a/1000 for a in p)

    if isinstance(room, tuple):
        u,U,v,V = room
        line = clipped(rect(u,U,v,V), clip)
    else:
        line = turned(room)
        u,U = min(x for x,y in line),max(x for x,y in line)
        v,V = min(y for x,y in line),max(y for x,y in line)
    f = Face(xyz(u,v), xyz(U,v), xyz(U,V), xyz(u,V), inside=xyz(u,v,1))
    path = list(profile(line, radius, steps))
    rings = [(-depth,draft), (1.5,-1.5*draft/depth)] if raised else [
        (-10,-10*draft/depth), (depth,draft)]
    rows = [[f.at((x-u-nx*s)/1000, (y-v-ny*s)/1000, d/1000)
             for x,y,nx,ny in path] for d,s in rings]
    die = loft(o, rows, inward*(-1 if axis == 1 else 1))
    if raised:
        r.join(o, die)
    else:
        r.cut(o, die)
    split_folds(o)


def channel(o, side, plane, start, end, steps):
    # The skin around the keyway is only 4. Roll the flanges outwards,
    # then mill between them. Even the trough has 4 + 5.6 - 3.2 = 6.4.
    def strip(a,b,half):
        if side[1] == 'X':
            return (1028-half,1028+half,a,b)
        return (a,b,1028-half,1028+half)

    field(o, side, plane, strip(start,end,12), 5.6, 11, 1.7, steps, raised=True)
    crown = plane + (5.6 if side[0] == '+' else -5.6)
    field(o, side, crown, strip(start+16,end-16,4.25), 3.2, 3.6, .8, 14)


def side_post(o):
    blank(o, 1.6, least=100)
    # CH-601-R is the master. The outside rib grows toward +X and
    # the web pockets cut inward from the rail ends at X460.
    channel(o, '+X', 500, 13001, 14398, 20)
    # Interrupt the inner web at all four mortises. On the sheet side
    # the M6 blind ends are at Y1018, seven behind the edge of the mill.
    for a,b in [(13033,13188), (13263,13882), (13955,14365)]:
        field(o, '-X', 460, (1025,1040,a,b), 3.5, 6.5, 1.2, 15)
    finish(o, ('-Y',1008))


def end_rail(o):
    blank(o, 1.6, least=100)
    # Full-width ends over the two cross pins. A shorter stiffening
    # pad backs the case between the inboard pair of bolt guides.
    channel(o, '+Z', 13021, -412, 412, 24)
    field(o, '-Z', 12981, (-135,135,1016,1040), 3.8, 8, 2.4, 20,
          clip=(0,0,8,8), raised=True)
    finish(o, ('-X',-460), ('+X',460), ('-Y',1008))


def cross_rail(o):
    blank(o, 1.6, least=100)
    # The two skins bed on Y. Carry the continuous top rib past the
    # screen bolts and end the lower one at the spring attachments.
    channel(o, '+Z', 13245, -412, 412, 22)
    channel(o, '-Z', 13205, -339, 339, 20)
    finish(o, ('-X',-460), ('+X',460), ('-Y',1008))


def door_bolt(o):
    # The striker rides the original 45 degree face. Leave the tip,
    # both guide lands and the entire drive pin block at full section.
    blank(o, 1.05)
    for side,y in [('-Y',1007), ('+Y',1023)]:
        field(o, side, y, (190,274,12936,12944), 2.8, 3.4, .8, 10)
    finish(o)


def latch_shaft(o):
    # One turned profile including both shoulders of the thrust flange.
    # The square drives enter it by 2. Their flats stay 1.5 off the M8.
    path = [(980,8), (1052,8), (1052,11.6), (1052.4,12),
            (1053.6,12), (1054,11.6), (1054,8), (1078,8)]
    angles = [i*pi/16 for i in range(32)]
    rows = [[(rad*cos(a)/1000,y/1000,(13080+rad*sin(a))/1000)
             for a in angles] for y,rad in path]
    r.swap(o, loft(o, rows, -1))
    square = clipped(rect(-5.5,5.5,13074.5,13085.5), 1.4)
    for lo,hi in [(970,982), (1076,1088)]:
        r.join(o, prism(o, 'y', lo, hi, square))
        split_folds(o)
    r.holes(o)
    finish(o)


def case_lid(o):
    # The two case rails bed right to the corners of the sheet.
    corners = [('y',1060,1072,x,z,dx,dz)
               for x,dx in [(-55,.8),(55,-.8)]
               for z,dz in [(13023.5,.8),(13136.5,-.8)]]
    blank(o, .4, *corners, angle=55)
    # Both racks travel in Y with their tooth tips at Z13080 +/- 22.9.
    # Keep the pressing within +/- 21 and the return 5 inside its rim.
    for hand in (-1,1):
        a,b = sorted((hand*18,hand*47))
        field(o, '+Y', 1067.5, (a,b,13059,13101), 2.7, 10, 3.4, 7, raised=True)
        a,b = sorted((hand*23,hand*42))
        field(o, '-Y', 1064.5, (a,b,13064,13096), 2.1, 5, 2.6, 7)
    finish(o)


def window_striker(o):
    # The screen catch sweeps up over the bottom corners. Keep the
    # middle of the lip straight and leave both counterbores square.
    blank(o, .85, ('x',635,675,-170,14418,5,5),
          ('x',635,675,-130,14418,-5,5), angle=55)
    for side,x in [('-X',648), ('+X',658)]:
        field(o, side, x, (-165,-135,14424,14444), 2.4, 0, 1.1, clip=(6,6,2.8,2.8))
    finish(o)


def bolt_guide(o):
    blank(o, .8, ('x',145,185,1002,12922,4.5,5),
          ('x',145,185,1030,12922,-6,5), angle=55)
    # The spring can sit on either cheek. Keep the full annulus round
    # the slide. Taper the web back towards the two solid screw bosses.
    cheek = [(1010,12959), (1020,12959), (1032,12966),
             (1032,12975), (1010,12975)]
    for side,x in [('-X',150), ('+X',180)]:
        field(o, side, x, cheek, 4, 3.6, 1.2, 9)
    field(o, '-Y', 1002, (156,174,12955,12976), 4.5, 6, 1.5, 8)
    # The square slide ends at 1023. 3.2 remains behind the rear scallop.
    field(o, '+Y', 1030, (155,175,12929,12952), 3.8, 7, 1.3, 9)
    finish(o)


def door_striker(o):
    # Two sloping cheeks around the square eye. The nose still has
    # the full 5 mm bridge across the opening at Y1025.
    blank(o, .65, ('x',325,395,1030,12920,-14,6),
          ('x',325,395,1030,12960,-14,-6),
          ('x',325,395,988.5,12915,-4.8,3),
          ('x',325,395,988.5,12965,-4.8,-3), angle=65)
    # Keep the back face flat against the sill. The two cheek pockets
    # end 4 short of the window and 4.5 from the root of the tongue.
    for side,x in [('-X',356), ('+X',364)]:
        field(o, side, x, (993,1001,12926,12954), 2, 0, .7, clip=2.5)
    finish(o)


def rail_key(o):
    # A short four-sided lead at the post. The end sockets are inside
    # the hollow sections. Keep all four press faces and the pin lands.
    blank(o, .8, ('y',1010,1050,470,12985,-2,2),
          ('y',1010,1050,470,13017,-2,-2),
          ('z',12980,13022,470,1018,-2,2),
          ('z',12980,13022,470,1044,-2,-2), angle=55)
    field(o, '-X', 418, (1023,1039,12990,13012), 4.5, 6, 1.3, 10)
    field(o, '+X', 470, (1023,1039,12990,13012), 16, 6, 1.8, 12)
    finish(o)


def fork_end(o):
    # Stations measured along the rod from the pin. Both ears run
    # from -7 to 16, with the solid neck starting at 14.5.
    def point(u,v):
        return 105+.805*u+.593*v, 13080-.593*u+.805*v

    r.body(o)
    split_folds(o)
    for s in (-1,1):
        tip = [point(-12,s*13), point(-12,-s*1), point(2,s*13)]
        r.cut(o, prism(o, 'y', 1046, 1070, tip))
        split_folds(o)
    # Break just the four end edges where the nut meets the shank.
    # The shallow shoulders at the roots of the ears stay square.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    def station(v):
        x,y,z = v.co + Vector(r.parts[o.name].at)
        return .805*(1000*x-105)-.593*(1000*z-13080)

    rim = [e for e in bm.edges if all(station(v) > 33 for v in e.verts)
           and e.calc_face_angle_signed(0) > pi/4]
    if rim:
        bmesh.ops.bevel(bm, geom=rim, offset=.0009, segments=1, affect='EDGES')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    split_folds(o)
    r.holes(o)
    split_folds(o)
    # 7 from centre to cheek, less the 4 radius thread and 1.2 relief.
    flats = [point(u,v) for u,v in clipped(rect(16.5,30,-4.8,4.8), 2.6)]
    for side,y in [('-Y',1051), ('+Y',1065)]:
        field(o, side, y, flats, 1.2, 0, .6)
    finish(o)


def drive_key(o):
    # A light lead only. The lower 1.2 of each side drives in the
    # shaft and the narrow strip at the back registers on the flange.
    blank(o, .25)
    finish(o)


r.shape(601, side_post)
r.shape(602, end_rail)
r.shape(603, cross_rail)
r.shape(609, door_bolt)
r.shape(613, latch_shaft)
r.shape(617, case_lid)
r.shape(513, window_striker)
r.shape(608, bolt_guide)
r.shape(512, door_striker)
r.shape(604, rail_key)
r.shape(618, fork_end)
r.shape(614, drive_key)
r.finish()
