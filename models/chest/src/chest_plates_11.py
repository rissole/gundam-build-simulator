"""Core ways and seat carriage. Dimensions in robot mm, including the inclined datums."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import math

r = Run('chest_plates_11')
r.as_drawn(167, 'The 5.5 mm bronze liner bears between the narrow key and the bed. Only the entry end has a lead.')
r.as_drawn(168, 'Full thickness under the wide sliding key, with the two edges registered in the channel.')

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
C, S = math.cos(math.pi/12), math.sin(math.pi/12)
FORE, UP = (0, C, S), (0, -S, C)
K45 = math.sqrt(.5)


def offset(p, axis, d):
    return tuple(x + a*d for x, a in zip(p, axis))


def face(p, u, v, inward):
    def at(x, y, z=0):
        return tuple((a + b*x + c*y + d*z)/1000 for a, b, c, d in zip(p, u, v, inward))
    return Face(at(0, 0), at(100, 0), at(100, 100), at(0, 100), inside=at(0, 0, 10))


def opposite(axis):
    return tuple(-a for a in axis)


def split_folds(o):
    if folded(o.data):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def stock(o):
    r.body(o)
    split_folds(o)


def drill(o):
    r.holes(o)
    split_folds(o)


def edge_break(o, size, select):
    """Only on free edges. A ledge or screw land can be thinner than the bevel."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    origin = Vector(r.parts[o.name].at)
    edges = [e for e in bm.edges if e.calc_face_angle_signed(0) > .60
             and all(select((v.co + origin)*1000) for v in e.verts)]
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=size/1000, segments=1,
                        affect='EDGES', clamp_overlap=True)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    split_folds(o)


def finish(o, seat=None):
    split_folds(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.calc_face_angle(0) > math.radians(17):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    if seat:
        r.paint(o, 'K.Steel', lambda p, n: seat(tuple(a*1000 for a in p), n))


def path(room, radius, divisions):
    """Tangent arcs with one centre for both sections of the die."""
    if isinstance(room, tuple):
        a, b, c, d = room
        room = [(a,c), (b,c), (b,d), (a,d)]
    line = turned(room)

    def heading(a, b):
        return math.atan2(b[1]-a[1], b[0]-a[0])

    result = []
    for i, (x, y) in enumerate(line):
        a = heading(line[i-1], line[i])
        b = heading(line[i], line[(i+1) % len(line)])
        sweep = math.atan2(math.sin(b-a), math.cos(b-a))
        rad = math.copysign(radius, sweep)
        run = rad*math.tan(sweep/2)
        cx = x - run*math.cos(a) - rad*math.sin(a)
        cy = y - run*math.sin(a) + rad*math.cos(a)
        count = max(1, math.ceil(abs(sweep)*2*divisions/math.pi-1e-8))
        for j in range(count+1):
            t = a + sweep*j/count
            nx, ny = math.sin(t), -math.cos(t)
            result.append((cx + rad*nx, cy + rad*ny, nx, ny))
    return result


def die(o, f, outline, rings):
    """Offsets are positive inwards. CCW seen from the far end of a right-handed die."""
    verts = [r.local(o, f.at((x-s*nx)/1000, (y-s*ny)/1000, d/1000))
             for d, s in rings for x, y, nx, ny in outline]
    n = len(outline)
    faces = [list(reversed(range(n))), list(range(n, 2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append([i, j, n+j, n+i])
    if Vector(f.u).cross(Vector(f.v)).dot(Vector(f.n)) < 0:
        faces = [loop[::-1] for loop in faces]
    mesh = bpy.data.meshes.new('way cutter')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    return mesh


def mill(o, f, room, depth, radius, draft, divisions=8, raised=False):
    # With two sections the cut passes straight through the skin. A rib
    # runs 1.5 into stock, so even the rounded returns have a positive join.
    rings = [(-depth, draft), (1.5, -1.5*draft/depth)] if raised else [
        (-10, -10*draft/depth), (depth, draft)]
    tool = die(o, f, path(room, radius, divisions), rings)
    if raised:
        r.join(o, tool)
    else:
        r.cut(o, tool)
    split_folds(o)


def waist(o, f, left, right, edge, drop, ramp, thickness):
    """Open-ended side cut with tangent runouts at both changes of section."""
    # Extend both ramps through the outer face, including the tool radii.
    outside = edge - 24*math.copysign(1, drop)
    runout = edge - 14*drop/ramp
    line = [(left-18, outside), (right+18, outside), (right+14, runout),
            (right-ramp, edge+drop), (left+ramp, edge+drop), (left-14, runout)]
    r.cut(o, die(o, f, path(line, 6, 7), [(-10, 0), (thickness+10, 0)]))
    split_folds(o)


def way_axes(hand):
    return (K45, 0, hand*K45), (-hand*K45, 0, K45)


def core_way(o, hand, half):
    # Coordinates across the bed and up towards the key. The back is
    # 19.5 below the bed. The M6 rows are 6 in from either outside face.
    across, up = way_axes(hand)
    back = (hand*335.85, 0, 11614.15)
    f = face(back, across, Y, up)
    stock(o)
    drill(o)
    w = half - 18
    # The short return clears the end drill at -1082. Retain the full
    # section over the chairs at -990, -520 and 480. At the M6 heads
    # the strip of metal to the 5.3 counterbore is 18 - 6 - 5.3 = 6.7.
    mill(o, f, (-w, w, -1073, -1040), 4.6, 13, 1.8, 14)
    mill(o, f, (-w, w, -918, -592), 6, w-3, 2.2, 19)
    mill(o, f, (-w, w, -448, 408), 6, w-3, 2.2, 22)

    def seats(p, n):
        h = sum((x-a)*b for x, a, b in zip(p, back, up))
        return (sum(x*y for x, y in zip(n, up)) > .9999
                and (abs(h-19.5) < .15 or abs(h-43) < .15))

    finish(o, seats)


def wide_rail(o):
    core_way(o, 1, 46)


def narrow_rail(o):
    core_way(o, -1, 36)


def retaining_lip(o, hand, corner, width):
    # Origin at the outside top edge, u towards the key. The first
    # 12 below are the seat. Leave the whole underside and hook intact.
    across, up = way_axes(hand)
    outer = face(corner, opposite(across), Y, opposite(up))
    stock(o)
    edge_break(o, .8, lambda p: abs(p.y-550) < .05)
    # The exposed spine stiffens the overhang. Its foot starts 6.5 from
    # the screw axis, and its end ramps stop short of both entries.
    mill(o, outer, (12.5, width-1.5, -1076, 526), 4.6, 3.6 if width == 22 else 8,
         1.5, 14, raised=True)
    drill(o)
    finish(o)


def narrow_lip(o):
    retaining_lip(o, -1, (-274.4, 0, 11624.7), 22)


def wide_lip(o):
    retaining_lip(o, 1, (332.3, 0, 11682.7), 32)


def narrow_strip(o):
    stock(o)
    edge_break(o, 1, lambda p: abs(p.y-550) < .05)
    finish(o)


def wide_strip(o):
    stock(o)
    edge_break(o, 1.3, lambda p: abs(p.y-550) < .05)
    finish(o)


def strip_stop(o):
    stock(o)
    # Keep the back flat against both the rail and the bronze strip.
    edge_break(o, 1.9, lambda p: abs(p.y+1104) < .05)
    f = face((-329.2, -1104, 11620.8), X, Z, Y)
    tool = die(o, f, path((-30, 30, -30, 30), 6, 7), [(-3, 0), (1.25, 0)])
    circle = []
    for i in range(36):
        a = math.tau*i/36
        x, y = math.cos(a), math.sin(a)
        circle.append((7.2*x, 7.2*y, x, y))
    # Leave a single turned island under the screw head, flaring to 7.7.
    core = die(o, f, circle, [(-5, 2), (4, -1.6)])
    boolean(tool, [core], 'DIFFERENCE')
    r.cut(o, tool)
    split_folds(o)
    drill(o)
    finish(o)


def floor_rail(o):
    stock(o)
    drill(o)
    # Leave the full section at the tie screws and under the five detents.
    # Elsewhere there is 17 from the outside to the T slot, 10.8 after milling.
    for x, inward in [(162, X), (238, opposite(X))]:
        cheek = face((x, 0, 0), Y, Z, inward)
        mill(o, cheek, (-256, 34, 12677, 12695), 6.2, 8, 2.3, 14)
        mill(o, cheek, (166, 252, 12677, 12695), 6.2, 8, 2.3, 10)

    def ways(p, n):
        return n[2] < -.9999 and (abs(p[2]-12670) < .05 or abs(p[2]-12697) < .05)

    finish(o, ways)


def slide_beam(o):
    stock(o)
    # Clip only the four ends of the deck. The T foot and both bars
    # that stand on the deck retain their whole seating width.
    for x, dx in [(155, 6), (245, -6)]:
        for y, dy in [(-200, 5), (200, -5)]:
            tri = turned([(x-dx, y-dy), (x+2*dx, y-dy), (x-dx, y+2*dy)])
            r.cut(o, r.solid('prism', [(a/1000, b/1000) for a, b in tri],
                             'z', 12.700, 12.730, on=o))
            split_folds(o)
    edge_break(o, 1.5, lambda p: 183.9 < p.x < 200.1 and 9.9 < p.y < 30.1 and p.z > 12776)
    drill(o)
    top = face((0, 0, 12724), X, Y, opposite(Z))
    bottom = face((0, 0, 12704), X, Y, Z)
    # One branched pocket around the upright and the locking plunger.
    # The 8 radius inside corners still have 5 mm radius at the tool's outer end.
    fork = [(163,-32), (238,-32), (238,125), (208,125), (208,83),
            (163,83), (163,37), (208,37), (208,3), (163,3)]
    mill(o, top, fork, 6, 8, 1.8, 7)
    mill(o, top, (163, 238, -149, -93), 6, 16, 2, 8)
    # 20 - 6 - 5.5 = 8.5 in the overlapping webs. The four tapped
    # holes have just 1 below them and stay outside both lower pockets.
    mill(o, bottom, (216, 238, -151, 130), 5.5, 10, 1.8, 7)
    mill(o, bottom, (163, 184, -151, 80), 5.5, 9, 1.8, 7)
    finish(o)


def tie_bar(o):
    front = face((0, -308, 0), X, Z, Y)
    rear = face((0, -296, 0), X, Z, opposite(Y))
    stock(o)
    # The bottom is a floor datum on one pair. Drop the crown only
    # between the two slide seats, bringing it back up at the end pads.
    waist(o, front, -143, 143, 12702, -5, 29, 12)
    drill(o)
    mill(o, front, (-145, 145, 12679, 12692), 2.8, 5.6, 1.2, 12)
    mill(o, rear, (-130, 130, 12679, 12692), 2.8, 5.6, 1.2, 10)
    finish(o)


def guide_head(o):
    stock(o)
    drill(o)
    # Rib lies between the two 36 diameter sockets, inclined with them.
    # The opposed cuts leave 6.4 through the 12 web.
    back = face((0, -230.8, 13307.6), X, UP, FORE)
    front = face((0, -219.2, 13310.8), X, UP, opposite(FORE))
    mill(o, back, (-172, 172, 5, 23), 2.8, 8, 1.2, 7)
    mill(o, front, (-164, 164, 6, 22), 2.8, 7, 1.2, 7)

    def sockets(p, n):
        x = abs(p[0])-200
        q = (p[1]+218.8)*C + (p[2]-13305.7)*S
        return (14 < math.hypot(x, q) < 15.2
                and x*math.copysign(1, p[0])*n[0] + q*(n[1]*C+n[2]*S) < -14)

    finish(o, sockets)


def cross_bar(o):
    stock(o)
    # 8 stock won't take a 2.5 deep face cut. Narrow the outline to
    # an 18 web instead, staying full height at the hoop and reel.
    f = face((0, -147.6, 13107.3), X, UP, FORE)
    for left, right in [(-194, -64), (64, 194)]:
        waist(o, f, left, right, 0, 6, 22, 8)
        waist(o, f, left, right, 30, -6, 22, 8)
    drill(o)
    finish(o)


def carriage(o, y, z, ear):
    # q measures forward from the back of the casting. t is travel
    # up the guide tube. The two bore centres in (x,q) are (200,21)
    # and (225,59), with just 1.5 of the original shell on the inside.
    base = (0, y, z)
    low = face(base, X, FORE, UP)
    high = face(offset(base, UP, 40), X, FORE, opposite(UP))
    stock(o)
    for q, run in [(0, 6), (75, -6)]:
        # The ear starts at q=9. Keep the shoulder at x=243 intact.
        # The rear mitre used to continue to x=250, q=12, leaving just
        # 1 mm of the ear. End the same slope 1.5 past the main cheek
        # at q=7.29, clear of the full 8 mm support from q=9 onwards.
        end = 244.5 if ear and q == 0 else 250
        triangle = turned([(end, q-run), (229, q-run), (end, q+(end-236)*run/7)])
        r.cut(o, die(o, low, [(x, v, 0, 0) for x, v in triangle], [(-10, 0), (50, 0)]))
        split_folds(o)
    drill(o)

    # Keep out of the thin left cheek around the guide. The short
    # return ends at q=60, before the cross member at the front edge.
    inside = face((180, y, z), FORE, UP, X)
    mill(o, inside, (44, 60, 6, 34), 8, 6.5, 1.8, 7)
    # Draw the field in along the tangent to the large bore. The end
    # nearest the smaller bore stops 19 from its centre.
    outline = [(223, 7), (237, 7), (237, 40), (218, 40), (223, 25)]
    mill(o, high, outline, 5, 4, 1.4, 7)
    mill(o, low, (224, 237, 8, 38), 5, 5, 1.4, 7)
    if ear:
        # The shelf underside bears on the strut. Mill from the back
        # instead, outside the tube and short of the M10 cross drilling.
        back = face(base, X, UP, FORE)
        mill(o, back, (223, 237, 9, 31), 7, 5, 1.8, 7)
        finish(o)
    else:
        cheek = face((243, y, z), FORE, UP, opposite(X))
        mill(o, cheek, (8, 40, 9, 31), 9, 7, 2, 7)

        def bearing(p, n):
            dx = p[0]-200
            dq = (p[1]-y)*C + (p[2]-z)*S - 21
            return (17.5 < math.hypot(dx, dq) < 18.7
                    and dx*n[0] + dq*(C*n[1]+S*n[2]) < -17.5)

        finish(o, bearing)


def guide_block(o):
    carriage(o, -149.8, 12967, False)


def eared_block(o):
    carriage(o, -218.4, 13223, True)


r.shape(164, wide_rail)
r.shape(163, narrow_rail)
r.shape(166, wide_lip)
r.shape(165, narrow_lip)
r.shape(168, wide_strip)
r.shape(167, narrow_strip)
r.shape(169, strip_stop)
r.shape(701, floor_rail)
r.shape(702, slide_beam)
r.shape(703, tie_bar)
r.shape(709, guide_head)
r.shape('718-A', guide_block)
r.shape(720, cross_bar)
r.shape(700, eared_block)
r.finish()
