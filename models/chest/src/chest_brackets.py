"""Run 19. Shoulder forgings. Dimensions below are millimetres."""
import sys
import math

sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *

r = Run('chest_brackets')
r.relieve(801, 805, 831, 833, 834, 835, 838)


def xyz(x, y, z):
    return x / 1000, y / 1000, z / 1000


def lean(t, a, b):
    return arm(*xyz(t, a, b))


ta = lean


def tb(t, b, a):
    return lean(t, a, b)


def ab(a, b, t):
    return lean(t, a, b)


def rect(x, X, y, Y):
    return [(x, y), (X, y), (X, Y), (x, Y)]


def round_rect(x, X, y, Y, radius, n, inset):
    # Parallel offsets share corner centres, including at the foot of the draft.
    line = []
    for i, (u, v) in enumerate(rect(x+radius, X-radius, y+radius, Y-radius)):
        for j in range(n+1):
            a = math.pi * .5 * (i-2 + j/n)
            line.append((u + (radius-inset)*math.cos(a), v + (radius-inset)*math.sin(a)))
    return line


def die(o, place, sections):
    return rings(r, o, [[(u, v, d) for u, v in line] for d, line in sections], place)


def pocket(o, place, face, depth, span, radius=14, n=2, draft=4, lip=0):
    """Span is the actual mouth. One drafted wall, optionally with a steeper lip."""
    sign = 1 if depth > 0 else -1
    if lip:
        levels = [(-5, -5), (lip, lip), (abs(depth), draft)]
    else:
        levels = [(-20, -20*draft/abs(depth)), (abs(depth), draft)]
    r.cut(o, die(o, place, [(face + sign*d, round_rect(*span, radius, n, inset))
                             for d, inset in levels]))


def drill(o):
    r.holes(o)
    # Keep the two arrises of each draft and chamfer distinct from the long
    # facets of a turned surface. Don't weld close corners or bore mouths.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for edge in bm.edges:
        if edge.is_manifold and edge.calc_face_angle(0) > rad(17):
            edge.smooth = False
    bm.to_mesh(o.data)
    bm.free()


def bridge(o):
    r.body(o)
    # Clip the two cheeks above the cross pin. The diagonal passes 63.6
    # from the bore centre (640,-460). No build-up inside the 160 gap.
    clip = [(520, -490), (608, -402), (608, -360), (520, -360)]
    r.cut(o, die(o, ta, [(-135, clip), (135, clip)]))
    broken(o, .004)

    for side in (-1, 1):
        lo, hi = sorted((30*side, 108*side))
        for t in (572, 647):
            pocket(o, tb, -575, 12, (t, t+61, lo, hi))
        pocket(o, ta, 120*side, -12*side, (574, 688, -565, -514))
        pocket(o, ta, 496*side, -10*side, (602, 678, -187, -163), 11, draft=3)

    # The two crescents have continuous flanges. Sweep the floor round
    # the M16 bosses as part of the same web. The extra 5 at each crest
    # leaves 21 from the bolt centre to either face, 16 between bosses.
    for side in (-1, 1):
        angles = [119, 126]
        centres = (135.8, 145)
        for g in centres:
            angles.extend(g+d for d in (-2.8, -.9, .9, 2.8))
        angles.append(152)
        if side < 0:
            angles = [360-g for g in reversed(angles)]
        for floor, top, sense in ((.446, .480, 1), (.414, .380, -1)):
            def web(t, g, radius):
                if radius == floor:
                    angle = g if side > 0 else 360-g
                    d = min(abs(angle-c) for c in centres)
                    # Two stations make a broad crown over the bolt.
                    if d < 1:
                        radius += sense * .005
                return band(t, g, radius)
            r.cut(o, field(r, o, web, [.622, .658], angles, floor, top, (.004, 1)))
    drill(o)

    def pad(p, n):
        a = (p[0]-BALL[0])*K + (p[2]-BALL[2])*S
        return n[0]*K + n[2]*S > .9999 and (
            abs(a+.535) < .0002 or abs(a+.155) < .0003)
    r.paint(o, 'K.Steel', pad)


def rim(o, place, face, side):
    # One closed annular section per ear. Both flanks taper towards
    # the crown, the inner edge stays well outside the spring ring.
    bm = bmesh.new()
    loops = []
    count = 28
    for radius, h in ((32.5, -1), (42.5, -1), (40.5, 3), (34.5, 3)):
        loop = []
        for i in range(count):
            w = math.tau*i/count
            point = place(radius*math.cos(w), radius*math.sin(w), face + side*h)
            loop.append(bm.verts.new(r.local(o, point)))
        loops.append(loop)
    for group, other in zip(loops, loops[1:]+loops[:1]):
        for j in range(count):
            bm.faces.new((group[j-1], group[j], other[j], other[j-1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new('pin rim')
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def clevis(o):
    r.body(o)

    def ear(u, v, y):
        return xyz(2538.5+u*K-v*S, y, 13761.1+u*S+v*K)

    def foot(y, v, u):
        return ear(u, v, y)

    # Outline of the union of the two sole plates. The five millimetre
    # extensions carry the seats either side of the fixing screws.
    # Two plates, joined: one outline with inner corners is filled across
    # them, which left flaps of no thickness there.
    long = [(381, -35), (507, -35), (507, 35), (381, 35)]
    wide = [(408, -40), (498, -40), (498, 40), (408, 40)]
    r.swap(o, pushed(r, o, long, -75, -55, 2, foot))
    r.join(o, pushed(r, o, wide, -75, -55, 2, foot))
    limit = math.pi - math.acos(math.sqrt(45**2-35**2)/45)
    line = [(-65.5, 35), (-65.5, -35)]
    for i in range(21):
        w = limit*(i/10-1)
        line.append((45*math.cos(w), 45*math.sin(w)))
    for y in (381, 491):
        r.join(o, pushed(r, o, line, y, y+16, 2, ear))

    # Root radii turn out of the inside faces, dying into the foot
    # within 7 mm of each ear. Leave the centre open for the swinging eye.
    for y, side in ((397, 1), (491, -1)):
        fillet = [(-59, y-4*side), (-47.5, y-4*side)]
        for i in range(7):
            w = i*math.pi/12
            fillet.append((-47.5-8*math.sin(w), y+side*(7.5-8*math.cos(w))))
        fillet.append((-59, y+7.5*side))
        if side < 0:
            fillet.reverse()
        r.join(o, pushed(r, o, fillet, -30, 30, 1.5, lambda u, b, v: ear(u, v, b)))

    r.join(o, rim(o, ear, 381, -1), rim(o, ear, 507, 1))
    drill(o)
    r.paint(o, 'K.Steel', lambda p, n: n[0]*K+n[2]*S < -.9999 and
            abs((p[0]-2.5385)*K+(p[2]-13.7611)*S+.075) < .0001)


def plug_arm(o):
    r.body(o)
    c, s = math.cos(rad(140.4)), math.sin(rad(140.4))

    def pad(ra, x):
        return ra*c-x*s, ra*s+x*c

    # Retain the oblique bolt pad, with cropped corners. Intersect the
    # 70-wide shank with its edges rather than welding two almost
    # coincident flats. The plug counterbore needs more metal on its
    # short side than the square blank leaves, so forge a full R40 end.
    outline = [pad(405, 39), pad(416, 50), pad(464, 50), pad(475, 39),
               pad(475, 21.6664), (-389.25, 412)]
    for i in range(21):
        w = rad(210-12*i)
        outline.append((-360+40*math.cos(w), 455+40*math.sin(w)))
    outline += [(-319.3, 412), pad(446.8098, -50),
                pad(416, -50), pad(405, -39)]
    r.swap(o, pushed(r, o, outline[::-1], 572, 610, 2, ab))
    for face, depth in ((572, 10), (610, -10)):
        # Draw the outer rail in slightly to follow the slant of the shank.
        pocket(o, ab, face, depth, (-367, -326, 345, 415), 16, 4, 3.5, 2)
    pocket(o, lambda ra, x, t: lean(t, *pad(ra, x)), 572, 7,
           (417, 461, -12, 12), 10, 2, 2.5)
    drill(o)


def shoe(o):
    r.body(o)
    # Cut back just the corners outside the plate's four bolt lands.
    for end, dt in ((-165, 1), (75, -1)):
        for edge, da in ((-675, 1), (-485, -1)):
            nib = [(end+dt*u, edge+da*v) for u, v in ((-5, -5), (21, -5), (-5, 21))]
            r.cut(o, die(o, ta, [(-335, nib), (-290, nib)]))
    broken(o, .003)
    pocket(o, ta, -300, -5, (-110, 20, -660, -500), 22, 4, 2.5)
    pocket(o, ta, -520, 10, (-135, -15, -612, -548), 16, 3, 4, 2)
    for wall, depth in ((-625, 12), (-535, -12)):
        for t, end in ((-132, -81.5), (-68.5, -18)):
            pocket(o, tb, wall, depth, (t, end, -505, -340), 16, 3, 4, 2)

    # Each rib enters the plate by 5 and the neck by 6. Truncate the
    # tips so that the pre-broken edges run right into solid stock.
    for wall, side in ((-625, -1), (-535, 1)):
        line = [(wall+side*u, b) for u, b in
                ((-6, -450), (4, -450), (43, -332), (43, -320), (-6, -320))]
        if side < 0:
            line.reverse()
        r.join(o, pushed(r, o, line, -81, -69, 2, ab))
    keel = [(-6, -420), (5, -420), (66, -332), (66, -320), (-6, -320)]
    r.join(o, pushed(r, o, keel, -586, -574, 2, tb))
    drill(o)


def spine_foot(o):
    r.body(o)
    c, s = math.cos(rad(219.6)), math.sin(rad(219.6))

    def along(ra, x, t):
        return lean(t, ra*c-x*s, ra*s+x*c)

    # Leave the pin stub and the whole bridge seat inside ra 460 alone.
    # The blank is 78 wide. Let the cutters start .5 clear on either side.
    for side in (-1, 1):
        edge = [(ra, side*x) for ra, x in
                ((545, 39.5), (580, 27), (670, 27), (705, 39.5), (705, 55), (545, 55))]
        r.cut(o, die(o, along, [(550, edge), (630, edge)]))
    broken(o, .003)
    pocket(o, along, 572, 10, (535, 711, -16, 16), 14, 5, 4, 2.5)
    pocket(o, along, 610, -8, (466, 503, -35, 35), 15, 3, 3, 2)
    # Broaden the foot of the rib below the surface so it has a
    # 20-wide root at t=610, tapering to a twelve-wide crown.
    rib = [(t, round_rect(530, 735, -10, 10, 9, 3, inset))
           for t, inset in ((605, -2.5), (618, 4))]
    r.join(o, die(o, along, rib))
    drill(o)


def saddle(o):
    r.body(o)
    broken(o, .004)

    def yz(y, z, x):
        return xyz(x, y, z)

    def xz(x, z, y):
        return xyz(x, y, z)

    for side in (-1, 1):
        # Around the belt of the cup the stock thins to 25. Keep
        # the 16-wide cross and both columns for the blind M20s.
        y, Y = sorted((8*side, 92*side))
        for z in (14180, 14418):
            pocket(o, yz, 1960, 16, (y, Y, z, z+222), 24, 3, 6, 3)
        y, Y = sorted((178*side, 262*side))
        pocket(o, yz, 1960, 35, (y, Y, 14200, 14620), 26, 3, 8, 3)

        # The end plates and lid bear on the first 40 of the block.
        # The cheeks widen again above the slanting cylindrical seat.
        pocket(o, xz, 275*side, -14*side, (2010, 2042, 14244, 14432), 14, 2)
        pocket(o, xz, 275*side, -14*side, (2010, 2080, 14448, 14655), 20, 3)
        y, Y = sorted((8*side, 251*side))
        pocket(o, xyz, 14695, -18, (2012, 2080, y, Y), 21, 3)
    drill(o)

    def hollow(p, n):
        x, y, z = p[0]-BALL[0], p[1], p[2]-BALL[2]
        a, t = x*K+z*S, x*S-z*K
        na, nt = n[0]*K+n[2]*S, n[0]*S-n[2]*K
        # Inward normals on the sphere and the cylindrical register.
        # Test the shoulders separately to avoid painting a tapped bore.
        sphere = .425 < math.sqrt(x*x+y*y+z*z) < .431 and -(x*n[0]+y*n[1]+z*n[2]) > .423
        belt = -.057 < t < .091 and .459 < math.hypot(a, y) < .467 and -(a*na+y*n[1]) > .457
        shoulder = (abs(t+.0565) < .0002 and nt > .999) or (abs(t-.09) < .0002 and nt < -.999)
        return sphere or belt or shoulder
    r.paint(o, 'K.Steel', hollow)


def tongue_head(o):
    r.body(o)
    broken(o, .003)

    def yz(y, z, x):
        return xyz(x, y, z)

    def xz(x, z, y):
        return xyz(x, y, z)

    for face, depth in ((1555, 18), (1675, -18)):
        # Between cross pins. Stop 10 clear of the M24 threads.
        for z in (14292, 14422):
            pocket(o, yz, face, depth, (-838, -762, z, z+86), 17)
        for z in (14202, 14553):
            pocket(o, yz, face, depth, (-836, -793, z, z+45), 13)

    # The front web is full thickness at all three cross pins.
    for z, Z in ((14194, 14230), (14270, 14380), (14420, 14530), (14570, 14606)):
        pocket(o, xz, -740, -10, (1569, 1661, z, Z), 15)
    for face, depth in ((14180, 12), (14620, -12)):
        pocket(o, xyz, face, depth, (1570, 1660, -835, -756), 17)

    # Rear bearing lands run the full width at both pairs of screws
    # and at the two forty-millimetre dowels.
    for z, Z in ((14196, 14240), (14372, 14428), (14560, 14604)):
        pocket(o, xz, -880, 4, (1546, 1684, z, Z), 17, draft=2)
    drill(o)


r.shape(834, bridge)
r.shape(835, clevis)
r.shape(838, plug_arm)
r.shape(831, shoe)
r.shape(833, spine_foot)
r.shape(805, saddle)
r.shape(801, tongue_head)
r.finish(budgets={'CH-834': 3000, 'CH-835': 1800, 'CH-838': 1500}, grow={'CH-831': .05})
