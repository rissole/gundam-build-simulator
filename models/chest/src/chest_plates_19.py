"""Moulded chest rubbers. Dimensions in robot mm until the mesh boundary."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import math

r = Run('chest_plates_19')
r.relieve('891-A', '919-D', '945-A', '945-B', '945-C', '349-H')
for sheet in ('945-A', '945-B', '945-C'):
    r.plain(sheet, 'Opposite hands glue on opposite faces. Stagger the two shallow beds to keep a 6 mm web.', '-Y +Y')


def rect(x, X, y, Y):
    return [(x,y), (X,y), (X,Y), (x,Y)]


def xyz(axis, station, u, v):
    p = [u, v]
    p.insert(axis, station)
    return tuple(a*.001 for a in p)


def moulded(o):
    # Split the shoulder and floor of every draft. Keep tangent arcs smooth.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.calc_face_angle(0) > .29:
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    print('    %s: %d / %d triangles' % (o.name, triangles(o.data), r.limit(o.name)))


def rounded(path, radius, steps, offset):
    """Tangent returns on a convex mould outline."""
    out = []
    for i, (x, y) in enumerate(path):
        a, b = path[i-1], path[(i+1) % len(path)]
        start = math.atan2(y-a[1], x-a[0])
        arc = (math.atan2(b[1]-y, b[0]-x) - start) % (2*math.pi)
        run = radius*math.tan(arc/2)
        cx = x-run*math.cos(start)-radius*math.sin(start)
        cy = y-run*math.sin(start)+radius*math.cos(start)
        count = max(1, math.ceil(arc*steps/(math.pi/2) - 1e-6))
        for j in range(count+1):
            t = start+arc*j/count
            out.append((cx+(radius-offset)*math.sin(t), cy-(radius-offset)*math.cos(t)))
    return out


def recess(o, side, plane, room, depth, radius, draft, steps=9):
    """Room in the two other axes, or a traced outline. One closed die.
    A sloping sheet supplies its own Face with the outline in local mm.
    """
    path = rect(*room) if isinstance(room, tuple) else turned(room)
    if side is None:
        face = plane
        x = y = 0
    else:
        axis = 'XYZ'.index(side[1])
        x, y = map(min, zip(*path))
        inside = plane + (1 if side[0] == '-' else -1)
        face = Face(*(xyz(axis, plane, u, v) for u,v in rect(x,x+100,y,y+100)),
                    inside=xyz(axis, inside, x, y))

    rows = []
    for d in (-10, depth):
        offset = draft*d/depth
        outline = rounded(path, radius, steps, offset)
        rows.append([((u-x)*.001, (v-y)*.001, d*.001) for u,v in outline])
    assert len(rows[0]) == len(rows[1])
    r.cut(o, rings(r, o, rows, face.at))


def armour_mat(o):
    # The long edges lean forward four degrees. Reference both dies to the
    # actual skin planes so the holes and their lands stay normal to the mat.
    r.body(o)
    angle = math.radians(4)
    n = Vector((0, math.cos(angle), -math.sin(angle)))
    up = Vector((0, math.sin(angle), math.cos(angle)))
    points = [v.co + Vector(r.parts[o.name].at) for v in o.data.vertices]
    h = min(p.dot(up) for p in points)
    start, end = min(p.dot(n) for p in points), max(p.dot(n) for p in points)
    broken(o, .0007)
    r.holes(o)
    for sign, t in ((-1,start), (1,end)):
        base = h*up + t*n
        face = Face(base, base+Vector((1,0,0)), base+Vector((1,0,0))+up,
                    base+up, inside=base-sign*.01*n)
        if sign < 0:
            # Full-width lands between this central well and both hand slots.
            recess(o, None, face, [(-173,198),(173,198),(173,1195),
                                    (106,1292),(-106,1292),(-173,1195)],
                   2.65, 51, 2.4, 20)
        else:
            # Two long reliefs between that well and the rows of screw feet.
            for hand in (-1,1):
                line = [(hand*x,y) for x,y in [(210,277),(348,179),
                        (348,1310),(210,1212)]]
                recess(o, None, face, line, 2.65, 37, 2.2, 18)
    moulded(o)


def sill_mat(o):
    # Alternating recesses in the two faces leave a continuous half-gauge
    # diaphragm and two solid strips under the path of a boot.
    r.body(o)
    broken(o, .0006)
    r.holes(o)
    # The floor of each die is the mid-plane of the actual 5 mm blank.
    centre = (min(v.co.z for v in o.data.vertices)+max(v.co.z for v in o.data.vertices))/2
    mid = 1000*(r.parts[o.name].at[2]+centre)
    # Round the half-gauge depth up at float precision (2.5 mm rounds down).
    half = 2.500001
    recess(o, '-Z', mid-2.5, (-502,502,1415,1640), half, 83, 2, 19)
    recess(o, '+Z', mid+2.5, (-473,473,1168,1355), half, 56, 2, 17)
    recess(o, '+Z', mid+2.5, [(-465,1700),(465,1700),(415,1866),(-415,1866)],
           half, 46, 2, 16)
    moulded(o)


def lower_damper(o):
    r.body(o)
    broken(o, .0009)
    # The lower cut follows the steep toe of the armour.
    recess(o, '-Y', -1480, [(1160,12736),(1595,12736),(1685,12842),
                             (1160,12842)], 2, 33, 1.7, 16)
    recess(o, '+Y', -1472, [(1160,12905),(1740,12905),(1832,13013),
                             (1160,13013)], 2, 34, 1.7, 17)
    moulded(o)


def belt_damper(o):
    r.body(o)
    broken(o, .0009)
    recess(o, '-Y', -1480, [(1160,13192),(1962,13192),(1988,13319),
                             (1160,13319)], 2, 49, 1.7, 18)
    recess(o, '+Y', -1472, [(1160,13381),(2001,13381),(2027,13508),
                             (1160,13508)], 2, 49, 1.7, 18)
    moulded(o)


def middle_damper(o):
    r.body(o)
    broken(o, .0009)
    # Continue the rake of the outboard edge down the central load strip.
    recess(o, '-Y', -1480, [(1183,13715),(1530,13715),(1666,14375),
                             (1183,14375)], 2, 85, 1.7, 21)
    recess(o, '+Y', -1472, [(1616,13715),(2052,13715),(2188,14375),
                             (1752,14375)], 2, 85, 1.7, 21)
    moulded(o)


def loop(o, axis, bounds, profile):
    """Sweep one closed section, with a shared mitre at each corner.
    Each pair is distance in from the outside of the loop, then station.
    """
    x, X, y, Y = bounds
    bm = bmesh.new()
    # Avoid metre-long triangles across a fraction of a millimetre of lip.
    # Subdivide the straight runs without adding seams at the mitres.
    def rim(d, t):
        corners = rect(x+d,X-d,y+d,Y-d)
        row = []
        for i, (u,v) in enumerate(corners):
            U,V = corners[(i+1)%4]
            span = (X-x) if i%2 == 0 else (Y-y)
            count = math.ceil(span/145) if max(X-x,Y-y) > 450 else 1
            for j in range(count):
                p = xyz(axis, t, u+(U-u)*j/count, v+(V-v)*j/count)
                row.append(bm.verts.new(r.local(o, p)))
        return row

    rows = [rim(d,t) for d,t in profile]
    for a,b in zip(rows, rows[1:]+rows[:1]):
        for k in range(len(a)):
            bm.faces.new((a[k-1],a[k],b[k],b[k-1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    m = bpy.data.meshes.new('mould')
    bm.to_mesh(m)
    bm.free()
    r.swap(o,m)


def door_seal(o):
    # Full compression faces and inner wall. Put the flex groove only on
    # the exposed part of the outside edge, forward of the jamb at 1008.
    loop(o, 1, (-494.5,494.5,12985.5,14413.5),
         [(0,1001.1),(1.1,1000),(8.2,1000),(9,1000.8),
          (9,1013.55),(8.55,1014),(.45,1014),(0,1013.55),
          (0,1006),(1,1005.1),(1,1003.5),(0,1002.6)])
    moulded(o)


def panel_seal(o):
    # The glazing squeezes this 3.5 mm strip flat. Both faces are seats.
    loop(o, 0, (-339,789,13349,13822),
         [(0,611.45),(.45,611),(7.55,611),(8,611.45),(8,614.2),
          (7.7,614.5),(.3,614.5),(0,614.2),(0,613.6),
          (.4,613.15),(.4,612.35),(0,611.9)])
    moulded(o)


def main_seal(o):
    loop(o, 0, (1026,1774,13396,13954),
         [(0,611.6),(.6,611),(7.4,611),(8,611.6),(8,613.65),
          (7.15,614.5),(5.55,614.5),(4.85,613.75),(3.15,613.75),
          (2.45,614.5),(.85,614.5),(0,613.65)])
    moulded(o)


def hatch_seal(o):
    # Two wiping lips along each long run. Keep the short sides solid
    # up to the latch passages and the 0.9 mm bridge above each one.
    loop(o, 2, (-199,199,316,524),
         [(0,12653.2),(1.2,12652),(9.8,12652),(11,12653.2),
          (11,12658.1),(10.6,12658.5),(.4,12658.5),(0,12658.1)])
    r.holes(o)
    for y in (321.5,518.5):
        recess(o, '-Z', 12652, (-181,181,y-2.35,y+2.35), 2.8, 2, .8, 6)
    moulded(o)


def dust_cap(o):
    # One turned skin around the shoulder axis. Solid gripping tyre,
    # dished front and annular back, with 9 mm left between the dishes.
    profile = [(235,52),(245,45),(364.5,45),(367.5,48),(367.5,67),
               (364.5,70),(310,70),(298,61),(132,61),(120,70)]
    rows = [[disc(ra*.001, 360*i/68, t*.001) for i in range(68)]
            for ra,t in profile]
    r.swap(o, rings(r, o, rows))
    # Flare the pull rib at its foot, pinch the middle for fingers.
    grip = []
    for t, half, width in [(68,100,12),(73,100,12),(84,96,9),
                           (96,96,12),(100,92,8)]:
        grip.append([(t*.001,a*.001,b*.001)
                     for a,b in clipped(rect(-half,half,-width,width),5)])
    r.join(o, rings(r, o, grip))
    moulded(o)


def foot_pad(o):
    r.body(o)
    broken(o, .0007)
    r.holes(o)
    # Clamp side spans the bolt lands. The foot side bears over the two
    # small feet either side of the short lower recess.
    recess(o, '+Y', -1130, (1129,1251,11549,11564), 2, 6, 1.2, 8)
    recess(o, '-Y', -1136, (1170,1210,11536,11546), 2, 4, 1.2, 7)
    moulded(o)


def buffer(o):
    # Solid heel on the post, tapered striking face and a lead on the peg.
    rows = []
    for x, d, k in [(1002,5,9),(1006,1,7),(1036,0,2),(1040,0,.8)]:
        rows.append([(x,u,v) for u,v in clipped(rect(-1476+d,-1410-d,12800+d,12900-d),k)])
    r.swap(o, rings(r, o, rows, lambda t,u,v: xyz(0,t,u,v)))
    pin = [[(x,-1457+ra*math.cos(i*math.pi/12),12850+ra*math.sin(i*math.pi/12))
            for i in range(24)] for x,ra in [(1038,8.3),(1072,8.3),(1076,6)]]
    r.join(o, rings(r, o, pin, lambda t,u,v: xyz(0,t,u,v)))
    recess(o, '-X', 1002, (-1463,-1423,12814,12886), 10, 13, 4, 7)
    # Single clipped facets on the narrow side groove.
    recess(o, '+Y', -1410, (1012,1031,12813,12887), 8, 7, 2.8, 1)
    moulded(o)


def stop(o):
    # Carry the mounting skew up to the shoulder, then draw the crown in.
    r.body(o)
    y = min(v.co.y for v in o.data.vertices)*1000 + r.parts[o.name].at[1]*1000
    rows = []
    for h, d, clip in [(0,0,.4),(2,0,.4),(6,.7,2.2),(8,2,2.8)]:
        a = y + 3*h/8
        rows.append([(11747+h,u,v) for u,v in
                     clipped(rect(604+d,624-d,a+d,a+26-d),clip)])
    r.swap(o, rings(r, o, rows, lambda t,u,v: xyz(2,t,u,v)))
    r.holes(o)
    recess(o, '+Z', 11755, (608.4,619.6,1105,1121), 1.5, 4, 1, 7)
    moulded(o)


r.as_drawn(606, 'Jamb and door capture both lands and the inside wall. Keep full gauge behind the lip.')
r.as_drawn(670, 'Glazing shim only 3.5 mm thick. Preserve the glass seat between eased edges.')
r.as_drawn(687, 'Thin main pane gasket. The two wiping lips must remain at the glass spacing.')
r.shape('891-A', armour_mat)
r.shape(606, door_seal)
r.shape('945-C', middle_damper)
r.shape(670, panel_seal)
r.shape('919-D', sill_mat)
r.shape('945-B', belt_damper)
r.shape('945-A', lower_damper)
r.shape(687, main_seal)
r.shape(825, dust_cap)
r.shape(475, hatch_seal)
r.shape('349-H', foot_pad)
r.shape(948, buffer)
r.shape(962, stop)
r.finish()
