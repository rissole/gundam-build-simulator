"""Lower hinge beam. All dimensions are robot mm, with web heights above 12700."""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
from math import atan2, cos, sin, pi

r = Run('boosters_cross_a')
r.relieve(326, 322, 327, 321)
r.plain(321, 'its sole lies on the rig and bears the brow', '-Z')


def rect(a, b, c, d):
    return [(a, c), (b, c), (b, d), (a, d)]


def rounded(points, radius, delta=0, steps=2):
    """Parallel curves with fixed arc centres, including the corners of gussets."""
    loop = []
    for i, (x, y) in enumerate(points):
        u, v = points[i - 1]
        a, b = points[(i + 1) % len(points)]
        start = atan2(u - x, y - v)
        end = atan2(x - a, b - y)
        arc = (end - start + pi) % (2*pi) - pi
        mid = start + arc / 2
        rad = radius if arc > 0 else -14
        t = rad / cos(arc / 2)
        for j in range(steps + 1):
            theta = start + arc*j/steps
            loop.append((x - t*cos(mid) + (rad+delta)*cos(theta),
                         y - t*sin(mid) + (rad+delta)*sin(theta)))
    return loop




class Face:
    def __init__(self, obj, plane, out, web=True):
        self.obj, self.plane, self.out, self.web = obj, plane, out, web
        self.hand = 1

    def loft(self, sections):
        verts, faces = [], []
        for height, loop in sections:
            w = self.plane + height*self.out
            k = len(verts)
            n = len(loop)
            for x, v in loop:
                p = (self.hand*x, w, 12700+v) if self.web else (self.hand*x, v, w)
                verts.append(r.local(self.obj, tuple(c/1000 for c in p)))
            if k:
                for i in range(n):
                    j = (i+1) % n
                    faces.append((k-n+i, k-n+j, k+j, k+i))
        faces.extend([list(range(n)), list(range(k, k+n))])
        mesh = bpy.data.meshes.new('Beam die')
        mesh.from_pydata(verts, [], faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        return mesh

    def die(self, path, profile, radius=12, steps=2):
        return self.loft([(h, rounded(path, radius, d, steps)) for h, d in profile])

    def fields(self, depth, *paths, steps=1):
        # The given dimensions bound the mouth, including the draft.
        r.cut(self.obj, *[self.die(path, [(1, .45), (-depth, -.45*depth)], 12, steps)
                          for path in paths])

    def raised(self, path, height, foot, radius, edge, steps=1):
        # Two chords of a quarter circle at the root, a drafted flank, one bevel.
        profile = [(-2, foot+1), (0, foot+1), (.292893*foot, .292893*foot+1),
                   (foot, 1), (height-edge, 0), (height, -edge)]
        r.join(self.obj, self.die(path, profile, radius, steps))

    def frame(self, left, right, bottom, top, h, low, high):
        # Forge a continuous rim. Plane the middle down four mm to rib height.
        f = 8 if self.web else 5
        edge = 2.5 if self.web else 2
        self.raised(rect(left+f+1, right-f-1, bottom+f+1, top-f-1),
                    h+4, f, 7, edge)
        r.cut(self.obj, self.loft([(h+6, rect(left-5, right+5, low-4, high+4)),
                                   (h+1.5, rect(left-5, right+5, low, high)),
                                   (h, rect(left-5, right+5, low, high))]))

    def window(self, path, h, depth, steps=2, tube=False):
        # Contour straight from crest to floor. The root runs around the whole
        # bay so two meeting braces share a knot and never mitre to a point.
        f = 8 if self.web else 5
        edge = 2.5 if self.web else 2
        profile = [(h+1, edge+1), (h-edge, 0), (f, -1),
                   (.292893*f, -1-.292893*f), (0, -1-f)]
        if depth:
            profile.append((-depth, -1-f-depth*.32))
        sections = []
        for z, d in profile:
            # Tight at the crown so the acute corners don't bridge the bay.
            # Open out into a 12 mm tool radius at the end of the fillet.
            rad = 4 if z >= f else 12
            loop = rounded(path, rad-d, d, steps if self.web else 1)
            if tube:
                # Preserve the drafted rail where the design bore meets it.
                lip = 42.65 - .115*z
                loop = [(x, lip + (v - (42-d)) if v < 70 else v) for x, v in loop]
            sections.append((z, loop))
        r.cut(self.obj, self.loft(sections))

    def tube_cheeks(self):
        # Leave the flange, its two top ears and the floor clear.
        for side in (-1, 1):
            sections = []
            for z, inset in [(-2, -1), (4, 1), (6, 3)]:
                arc = []
                for radius, order in [(104+inset, range(6)), (116-inset, reversed(range(6)))]:
                    for i in order:
                        angle = (-32 + i*11) * pi/180
                        arc.append((350 + side*radius*cos(angle), 120 + radius*sin(angle)))
                sections.append((z, arc))
            r.join(self.obj, self.loft(sections))

    def collar(self, x, y, radius):
        # The design bore is cut last, through the forged annulus as well.
        n = 24
        r.join(self.obj, self.loft([
            (h, [(x+rad*cos(2*pi*i/n), y+rad*sin(2*pi*i/n)) for i in range(n)])
            for h, rad in [(-2, radius+3), (5, radius), (7.5, radius-2.5)]]))


def web_blank(face, thickness):
    # Cut the crenellated outline as one plate, preserving all 22 integral tabs.
    bottom = [(-2340, 20), (-2335, 15)]
    for x in (-1950, -1600, -1300, -1000, -500, 0, 500, 1000, 1300, 1600, 1950):
        bottom.extend([(x-40, 15), (x-40, 0), (x+40, 0), (x+40, 15)])
    bottom.extend([(2335, 15), (2340, 20)])
    outline = bottom + [(x, 290-v) for x, v in reversed(bottom)]
    r.swap(face.obj, face.loft([(-thickness, outline), (0, outline)]))


def chevron(a, b, apex):
    # A little more stock at the crown and the two heels of the inverted V.
    return ([(a, 39), (apex-36, 246), (a, 246)],
            [(b, 39), (b, 246), (apex+36, 246)],
            [(a+44, 44), (b-44, 44), (apex, 247)])


def outer(face, rear):
    h, depth = (26, 3) if rear else (20, 8)
    face.frame(578 if rear else 1032, 2334, 16, 274, h, 39, 251)
    left, right, middle = chevron(1114 if rear else 1127, 1637, 1375)
    if rear:
        face.window(left, h, depth, 1)
    else:
        right[0] = (1637, 36)
        face.window([(1058, 44), (1133, 44), (1339, 246), (1058, 246)], h, 0)
        face.fields(8, [(1135, 68), (1310, 238), (1135, 238)], steps=3)
    face.window(right, h, depth)
    face.window(middle, h, depth)
    face.window([(1660, 44), (2066, 44), (1660, 251)], h, depth)
    face.window([(1719, 246), (2112, 42), (2112, 246)], h, depth)
    # Dowel pads stand at opposite corners of the last bay.
    face.window(rect(2138, 2300, 44, 246), h, 0, 1)
    face.fields(depth, rect(2194, 2246, 50, 240))


def inside(face, rear):
    face.fields(3, rect(-250, 250, 45, 245))
    for face.hand in (1, -1):
        face.fields(3, rect(462, 568, 45, 245))
        face.fields(3 if rear else 4, rect(1145, 1605, 45, 245),
                    rect(1695, 2085, 45, 245), rect(2190, 2250, 45, 245))
        if rear:
            face.fields(3, rect(645, 775, 45, 245), rect(800, 1060, 155, 245),
                        rect(995, 1060, 45, 135))
        else:
            face.fields(3, rect(645, 798, 45, 245), rect(920, 1060, 145, 245))


def rear_plate(o):
    face = Face(o, -1700, -1)
    web_blank(face, 12)
    # Short T at the centre stops above the catch slot.
    tee = [(-12, 61), (12, 61), (12, 249), (188, 249), (188, 265),
           (-188, 265), (-188, 249), (-12, 249)]
    face.raised(tee, 22, 8, 7, 2.5, 1)
    r.join(o, face.die(rect(-181, 181, 252, 262), [(19, 0), (24, 0), (26, -2)], 4, 1))
    for face.hand in (1, -1):
        outer(face, True)
        for i, bay in enumerate(chevron(614, 1086, 878)):
            face.window(bay, 26, 0 if i == 2 else 3)
        for x in (820, 940):
            face.collar(x, 100, 44)
        face.tube_cheeks()
        face.fields(3, rect(483, 568, 45, 245), rect(34, 144, 45, 231))
    inside(Face(o, -1688, 1), True)
    r.holes(o)


def front_plate(o):
    face = Face(o, -1510, 1)
    web_blank(face, 20)
    face.frame(-720, 720, 16, 274, 20, 38, 251)
    for face.hand in (1, -1):
        outer(face, False)
        # Stop the centre post either side of the diaphragm tongue.
        face.window(rect(1603, 1697, 97, 193), 20, 0)
        face.window([(14, 45), (151, 246), (14, 246)], 20, 4)
        face.window([(43, 44), (188, 44), (188, 251)], 20, 4)
        face.window(rect(213, 467, 42, 246), 20, 0, tube=True)
        face.window(rect(493, 693, 44, 246), 20, 0)
        face.fields(4, rect(506, 572, 54, 236), rect(628, 680, 54, 236), steps=3)
        # Side relief only. The hooks bear right up to the top of the plate.
        for a, b in [(733, 760), (1000, 1027)]:
            face.fields(4, rect(a, b, 35, 255), steps=2)
    inside(Face(o, -1530, -1), False)
    r.holes(o)
    # Partition just the original front plane for the two ground hook pads.
    # The finish ends at the shoulders and does not follow the tabs.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    plane = Vector(r.local(o, (0, -1.510, 12.845)))
    for axis, limits in [(0, (-1, -.760, .760, 1)), (2, (12.715, 12.975))]:
        normal = Vector((1, 0, 0) if axis == 0 else (0, 0, 1))
        for limit in limits:
            point = r.local(o, (limit, -1.510, 12.845) if axis == 0 else (0, -1.510, limit))
            front = [f for f in bm.faces if all(abs(v.co.y-plane.y) < .000002 for v in f.verts)]
            edges = {e for f in front for e in f.edges}
            bmesh.ops.bisect_plane(bm, geom=front+list(edges)+list({v for f in front for v in f.verts}), plane_co=point,
                                   plane_no=normal, dist=.000002)
    bm.normal_update()
    bm.to_mesh(o.data)
    bm.free()
    r.paint(o, 'K.Steel', lambda p, n: n.y > .999 and .760 <= abs(p.x) <= 1
            and 12.715 <= p.z <= 12.975 and abs(p.y + 1.510) < .00001)


def plate(o, length, z):
    top = Face(o, z, 1, False)
    bottom = Face(o, z-15, -1, False)
    # Full thickness at every tab. Break only the two exposed end faces.
    r.swap(o, top.loft([(h, rounded(rect(-length+d, length-d, -1700, -1510), 6, 0, 1))
                        for h, d in [(-15, 2), (-13, 0), (-2, 0), (0, 2)]]))
    return top, bottom


def bridge(face):
    # Low double-ended stiffener over the uncut tube zone.
    path = rect(248, 442, -1614, -1596)
    r.join(face.obj, face.die(path, [(-1, 3), (0, 3), (1, 1), (4, 0), (6, -2)], 7, 1))


def screw_field(face, depth, outline, x, side):
    # Sweep a circular land into the end of the field. The screw head stands
    # on the original surface, and its socket can come straight down over it.
    loops = []
    for h, d in [(1, .4), (-depth, -.4*depth)]:
        line = rounded(outline, 10, d, 1)
        # The closing edge runs down the left (up the right for a left bay).
        for j in range(9):
            a = (4-j)*pi/12
            line.append((x + side*(24-d)*cos(a), -1609 + side*(24-d)*sin(a)))
        loops.append((h, line))
    r.cut(face.obj, face.loft(loops))


def lid(o):
    top, bottom = plate(o, 2140, 12990)
    top.fields(3, rect(-195, 195, -1675, -1562))
    bottom.fields(3, rect(-250, 250, -1675, -1538))
    for top.hand in (1, -1):
        bottom.hand = top.hand
        bridge(top)
        bridge(bottom)
        bottom.fields(3, rect(462, 568, -1675, -1538), rect(645, 850, -1675, -1575),
                      rect(880, 1060, -1675, -1575))
        bottom.fields(4.5, rect(1135, 1615, -1675, -1538),
                      rect(1685, 2085, -1675, -1538))
        screw_field(top, 3, [(588, -1540), (462, -1540), (462, -1675), (588, -1675)], 600, -1)
        screw_field(top, 3, rect(612, 1040, -1675, -1575), 600, 1)
        top.frame(1045, 2121, -1682, -1536, 16, -1664, -1554)
        top.window([(1070, -1659), (1137, -1659), (1319, -1559), (1070, -1559)], 16, 0)
        screw_field(top, 4.5, [(1112, -1649), (1134, -1649), (1280, -1569),
                               (1112, -1569)], 1100, 1)
        top.window([(1180, -1659), (1366, -1659), (1366, -1559)], 16, 4.5)
        top.window([(1384, -1659), (1570, -1659), (1384, -1559)], 16, 4.5)
        # Both sloping ribs feed the same wide saddle over the last diaphragm.
        top.window([(1613, -1659), (2028, -1659), (1669, -1559), (1431, -1559)], 16, 0)
        screw_field(top, 4.5, [(1638, -1569), (1471, -1569), (1617, -1649),
                               (1638, -1649)], 1650, -1)
        screw_field(top, 4.5, [(1662, -1649), (1950, -1649), (1662, -1569)], 1650, 1)
        top.window([(1738, -1559), (2096, -1659), (2096, -1559)], 16, 4.5)
    r.holes(o)
    # Resolve the long concave polygons between the boss lands and braces
    # here, while the original cut boundaries are still explicit.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(o.data)
    bm.free()


def floor_plate(o):
    top, bottom = plate(o, 2340, 12715)
    for top.hand in (1, -1):
        bottom.hand = top.hand
        bridge(top)
        for face, inner, outer_bays in (
                (bottom, [(645, 835), (925, 1005)],
                 [(1135, 1615), (1685, 2085), (2115, 2310)]),
                # Preserve the roof of the blind hanger hole at 880.
                (top, [(645, 862), (898, 1060)],
                 [(1135, 1362), (1388, 1615), (1685, 1872), (1898, 2085),
                  (2130, 2175), (2225, 2270)])):
            for depth, spans in [(3, [(30, 250), (462, 568)] + inner), (4.5, outer_bays)]:
                face.fields(depth, *(rect(a, b, -1675, -1538) for a, b in spans), steps=2 if depth > 3 else 1)
    r.holes(o)


r.shape(326, rear_plate)
r.shape(322, front_plate)
r.shape(327, lid)
r.shape(321, floor_plate)
r.finish()
