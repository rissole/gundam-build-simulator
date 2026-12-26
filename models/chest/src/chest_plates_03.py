"""Wheel tracks, fitted keys, rail hardware and top lugs. Dimensions in mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import math

r = Run('chest_plates_03')
r.as_drawn(108, 'The foot and side beam enclose all six ground faces of the shear key.')
r.as_drawn(234, 'The pad, cover and rail block register on all six faces of the key.')
r.as_drawn(362, 'The beam and foot bear on both halves along the full key. Only the ends have lead-ins.')


def mitre(o, axis, low, high, u, v, du, dv):
    """Cut off (u,v) through the stock. Signed runs point into the work."""
    # Extend the hypotenuse well past both faces, even at a shallow angle.
    line = [(u-du, v-dv), (u+2*du, v-dv), (u-du, v+2*dv)]
    r.cut(o, r.solid('prism', [(a/1000, b/1000) for a,b in turned(line)],
                     axis, (low-10)/1000, (high+10)/1000, on=o))


def blank(o, edge, *corners, angle=35):
    r.body(o)
    for cut in corners:
        mitre(o, *cut)
    broken(o, edge/1000, angle=angle)
    r.holes(o)


def finish(o, *seats):
    # Split the lip and root of each step, keeping the tangent arcs smooth.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.calc_face_angle(0) > math.radians(17):
            e.smooth = False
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


def section(line, radius, divisions, inset_mm):
    """Parallel tangent arcs, including the inside turns of a stepped profile."""
    def heading(a, b):
        return math.atan2(b[1]-a[1], b[0]-a[0])

    ring = []
    for i, (x,y) in enumerate(line):
        a = heading(line[i-1], line[i])
        b = heading(line[i], line[(i+1) % len(line)])
        sweep = math.atan2(math.sin(b-a), math.cos(b-a))
        sign = 1 if sweep > 0 else -1
        run = radius*math.tan(abs(sweep)/2)
        cx = x - run*math.cos(a) - sign*radius*math.sin(a)
        cy = y - run*math.sin(a) + sign*radius*math.cos(a)
        reach = sign*radius - inset_mm
        assert reach*sign > 0
        count = max(1, math.ceil(abs(sweep)*2/math.pi*divisions - 1e-8))
        for j in range(count+1):
            t = a + sweep*j/count
            ring.append((cx + reach*math.sin(t), cy - reach*math.cos(t)))
    return ring


def mill(o, side, plane, room, depth, radius, draft, divisions=8):
    """One closed die per pocket. Room rectangle or perimeter in the remaining axes."""
    axis = 'XYZ'.index(side[1])
    inward = -1 if side[0] == '+' else 1

    def xyz(u, v, d=0):
        p = [u,v]
        p.insert(axis, plane + inward*d)
        return tuple(a/1000 for a in p)

    if isinstance(room, tuple):
        u,U,v,V = room
        line = [(u,v), (U,v), (U,V), (u,V)]
    else:
        line = turned(room)
        u,U = min(x for x,y in line), max(x for x,y in line)
        v,V = min(y for x,y in line), max(y for x,y in line)
    face = Face(xyz(u,v), xyz(U,v), xyz(U,V), xyz(u,V), inside=xyz(u,v,1))
    verts = []
    for d in (-10, depth):
        ring = section(line, radius, divisions, draft*d/depth)
        verts.extend(r.local(o, face.at((x-u)/1000, (y-v)/1000, d/1000)) for x,y in ring)
    n = len(ring)
    assert len(verts) == 2*n
    faces = [list(reversed(range(n))), list(range(n,2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append([i,j,n+j,n+i])
    # CCW in YZ, XZ, XY points along +X, -Y, +Z respectively.
    if inward != (-1 if axis == 1 else 1):
        faces = [f[::-1] for f in faces]
    die = bpy.data.meshes.new('mill')
    die.from_pydata(verts, [], faces)
    die.update()
    r.cut(o, die)


def inner_rail(o):
    blank(o, 3.4)
    # The gauge bar fills the lower half. Keep the wheel crown continuous
    # and step the web in twice above the bar. 22 mm through the thin web.
    for side,x,floor in [('-X',580,590), ('+X',630,620)]:
        mill(o, side, x, (752,1197,12363,12392), 10, 13, 2, 21)
        mill(o, side, floor, (791,1158,12372,12383), 4, 4.5, .9, 12)
    # The last tapped hole ends 17 mm behind the end face.
    mill(o, '+Y', 1250, (589,621,12340,12390), 8, 14, 2, 15)
    finish(o)


def outer_rear(o):
    blank(o, 3.2)
    # A deep channel below the wheel guide, which rubs from 12370 up. It is
    # parted only where an arm bears on the rail, at -300, 330 and 700.
    for side,x in [('-X',640), ('+X',690)]:
        for y,Y in [(-474,-345), (-262,287), (370,661)]:
            mill(o, side, x, (y,Y,12340,12367), 9, 10, 2, 9)
    mill(o, '-Y', -490, (649,681,12340,12390), 9, 14, 2, 16)
    finish(o)


def outer_front(o):
    blank(o, 2.6)
    # Low under the wheel guide at the ramp, high over the screw at the heel.
    chase = [(1006,12343), (1186,12343), (1186,12373), (1236,12373),
             (1236,12389), (1083,12389), (1083,12360), (1006,12360)]
    for side,x in [('-X',640), ('+X',690)]:
        mill(o, side, x, chase, 11, 7, 1.8, 11)
    mill(o, '+Y', 1250, (649,681,12340,12390), 7, 14, 2, 12)
    finish(o)


def cross_key(o):
    # Entry is upwards. The two sloping ends stop 7 above the beam lip and
    # take 6 of the length: the foot bears on the rest.
    blank(o, 2.2, ('y',-820,-780,-480,14640,6,-13),
          ('y',-820,-780,480,14640,-6,-13))
    finish(o)


def top_lug(o):
    # The narrow crown still gives the foot 25 mm beyond its seat on
    # either side. Carry the eye down to the base on two flared cheeks.
    blank(o, 3.4, ('x',1410,1490,660,15120,45,-62),
          ('x',1410,1490,840,15120,-45,-62))
    web = [(681,14912), (819,14912), (819,15030), (799,15062),
           (782,15062), (766,15046), (734,15046), (718,15062),
           (701,15062), (681,15030)]
    for side,x in [('-X',1410), ('+X',1490)]:
        mill(o, side, x, web, 21, 12, 5, 15)
    # 9 mm remains between each end flute and the cheek recess.
    for side,y in [('-Y',660), ('+Y',840)]:
        mill(o, side, y, (1423,1477,14868,15041), 12, 22, 3, 15)
    # A gusset carries the pull from the web into the foot, between its screws.
    r.join(o, build(('hull', [(x/1000,y/1000,z/1000) for x,z in ((1486,14862),(1513,14862),(1513,14866),(1490,14889),(1486,14889))
                              for y in (744,756)]), r.parts[o.name].at))
    finish(o, ('-Z',14850), ('+Z',15120))


def column_wedge(o):
    blank(o, 1.6, ('x',136,164,-820,14232,-7,-5))
    # Solid through the tongue. A thumb hold behind it and a short
    # extraction groove at the thin end follow the taper.
    grip = [(-1043,14218), (-1008,14218), (-1008,14240), (-1043,14246)]
    for side,x in [('-X',136), ('+X',164)]:
        mill(o, side, x, grip, 6, 8, 2, 12)
        mill(o, side, x, (-871,-829,14218,14227), 4, 3.6, .8, 8)
    finish(o)


def tee_nut(o):
    blank(o, 1.6, ('y',-329,-271,1045,12430,13,-12),
          ('y',-329,-271,1255,12430,-13,-12))
    # Leave a wide root at the M20 thread and full-width feet over the lips.
    left = [(1066,-315), (1131,-322), (1131,-278), (1066,-285)]
    for line in (left, [(2300-x,y) for x,y in left]):
        mill(o, '+Z', 12430, line, 11, 10, 2.5, 7)
    finish(o)


def pad_key(o):
    # Widest break on the edge that enters the rail cover first.
    blank(o, 1.1, ('x',780,980,-1335,12837.5,-2.9,2.9),
          ('x',780,980,-1335,12857.5,-2.9,-2.9), angle=55)
    finish(o)


def rail_block(o):
    blank(o, 2.6)
    # Both screws run only 6 below the ground ways. Leave solid saddles
    # over them, and 14 mm between the milled floor and the cross pin.
    saddle = [(798,12765), (851,12765), (869,12786), (891,12786),
              (909,12765), (962,12765), (962,12880), (909,12880),
              (891,12859), (869,12859), (851,12880), (798,12880)]
    mill(o, '+Y', -1250, saddle, 16, 13, 3.5, 17)
    finish(o, ('-Y',-1335), ('-X',785), ('+X',975),
           ('-Z',12752.5), ('+Z',12892.5))


def leg_wedge(o):
    # Narrow the entry and ease the striking end outside the post.
    # The full taper and bottom of the wedge run through the shoe.
    blank(o, .85, ('z',11490,11525,1005,1000,12,4.2),
          ('z',11490,11525,1005,1020,12,-4.2),
          ('y',1000,1020,1005,11490,12,5),
          ('y',1000,1020,1005,11515,12,-4),
          ('z',11490,11525,1190,1000,-7,3.5),
          ('z',11490,11525,1190,1020,-7,-3.5))
    mill(o, '-X', 1005, (1006,1014,11497,11509), 3.5, 3.5, .9)
    finish(o)


def shear_key(o):
    # Long lead on the beam side, light break on the mallet side.
    blank(o, 1.2, ('y',470,630,985,11325,2.8,2.8),
          ('y',470,630,985,11355,2.8,-2.8), angle=55)
    finish(o)


def front_key(o):
    blank(o, 1.9)
    # Two full bearing lands down the back. The central bridge between
    # counterbores connects the finger channels in one continuous cut.
    grip = [(-30,15430), (-18,15430), (-18,15479), (18,15479),
            (18,15430), (30,15430), (30,15550), (18,15550),
            (18,15501), (-18,15501), (-18,15550), (-30,15550)]
    mill(o, '+Y', 200, grip, 5, 5, 1.2, 7)
    for side,x in [('-X',-40), ('+X',40)]:
        mill(o, side, x, (164,191,15429,15551), 6, 11, 1.6, 8)
    finish(o)


def end_cap(o):
    # The guide cone bears on the whole top edge. Cut the two free corners
    # below, 2.6 clear of the counterbores, and keep the spring seat.
    r.body(o)
    for y,run in [(-358,3.5), (-242,-3.5)]:
        mitre(o, 'x', 888, 898, y, 12460, run, 3.5)
    r.holes(o)
    left = [(-340,12470), (-333,12464), (-316,12464),
            (-316,12484), (-340,12484)]
    for line in (left, [(-600-y,z) for y,z in left]):
        mill(o, '+X', 898, line, 3, 4, .85, 6)
    finish(o)


def spoke_key(o):
    blank(o, .85)
    # Leave a solid striking rim and scallop the two exposed ends.
    mill(o, '+Z', 15400, (-8,8,-225,-205), 2.6, 6, 1, 6)
    for side,y in [('-Y',-235), ('+Y',-195)]:
        mill(o, side, y, (-9,9,15376,15395), 4, 7, 1.6, 6)
    finish(o)


r.shape(121, inner_rail)
r.shape(122, outer_rear)
r.shape(123, outer_front)
r.shape(362, cross_key)
r.together(242, 'the band lies on the stands before its lugs come')
r.shape(242, top_lug)
r.shape(225, column_wedge)
r.shape(117, tee_nut)
r.shape(234, pad_key)
r.shape(232, rail_block)
r.shape(112, leg_wedge)
r.shape(108, shear_key)
r.shape(375, front_key)
r.shape(312, end_cap)
r.shape(357, spoke_key)
r.finish(grow={'CH-242':.013})
