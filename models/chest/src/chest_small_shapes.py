"""Shoulder stops and wipers, and the return spring under the pull bar.
Dimensions below are robot millimetres. Angles on the stops start at +Y.
"""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *


r = Run('chest_small_shapes')
r.relieve('OR-828')
r.hands('957', 'one bent for the right ear, one for the left')
r.together('957', "its hook springs over the ear's lower jaw")


def Q(radius, angle, x):
    q = math.radians(angle)
    return x/1000, radius*math.cos(q)/1000, 14.4 + radius*math.sin(q)/1000


def wedge(o, corners):
    return build(('hull', [Q(*p) for p in corners]), r.parts[o.name].at)


def creases(o, angle=17):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for e in bm.edges:
        e.smooth = e.calc_face_angle(0) < math.radians(angle)
    bm.to_mesh(o.data)
    bm.free()


def stop(o):
    r.body(o)
    for side, sign in ((314, 1), (340, -1)):
        # Continue the draft past the stock, leaving the web foot full width.
        r.cut(o, wedge(o, [(side + sign*d, 213.4 + s*half, x)
                           for d, half, foot in ((-2, 3.31, 1706.33), (6, 1.05, 1711))
                           for s in (-1, 1) for x in (foot, 1745)]))

    # Keep the sides of the valley clear of the flared boss roots.
    r.cut(o, wedge(o, [(radius, 213.4 + s*half, x)
                       for x, half in ((1735.5, .50), (1743, 1.30))
                       for s in (-1, 1) for radius in (308, 346)]))
    broken(o, .0012)
    for screw in r.parts[o.name].piece.cut:
        (_, y, z), *_ = screw.rod
        # Leave a raised annular land at the screw end, but keep the
        # surrounding rim full height where the rubber wraps over it.
        line = [(1743, 7.55), (1741.5, 7.55), (1739.3, 8.1),
                (1739.3, 9.05), (1741.5, 9.8), (1743, 9.8)]
        r.cut(o, build(('turn', (0, y, z), (1, 0, 0),
                        [(a/1000, b/1000) for a, b in line], 24), r.parts[o.name].at))
    r.holes(o)
    creases(o)


def cap(o):
    # Keep the mould's inside, including the two chords on each grip.
    # The pad face is at 219.7 degrees. Extrapolate the die past it.
    for centre in (320.6, 333.4):
        r.cut(o, wedge(o, [(centre + sign*half, angle, x)
                           for angle, half, lo, hi in ((219.2, 1, 1707, 1734),
                                                       (220.2, 4.8, 1702, 1739))
                           for sign in (-1, 1) for x in (lo, hi)]))
    # This also breaks both inside corners at the open end for entry.
    broken(o, .0008)
    for side, outward in ((311.2, -1), (342.8, 1)):
        for q in (217.40, 218.37):
            # Keep the ribs within the swept envelope by sinking the flanks.
            r.cut(o, wedge(o, [(side + outward*d, q + s*half, x)
                                for d, half, lo, hi in ((1.25, .44, 1702, 1739),
                                                        (-.95, .14, 1705.5, 1735.5))
                                for s in (-1, 1) for x in (lo, hi)]))
    creases(o)


def direction(a, b):
    u, v = b[0]-a[0], b[1]-a[1]
    length = math.hypot(u, v)
    return u/length, v/length


def bends(path, radius):
    """Tangent arcs between the straight runs of a strip's neutral line."""
    result = [path[0]]
    for a, p, b in zip(path, path[1:], path[2:]):
        u, v = direction(a, p)
        w, h = direction(p, b)
        turn = math.atan2(u*h-v*w, u*w+v*h)
        reach = radius*math.tan(abs(turn)/2)
        depth = math.copysign(radius, turn)
        x, y = p[0]-reach*u-depth*v, p[1]-reach*v+depth*u
        n = math.ceil(abs(turn)/math.radians(26))
        for j in range(n+1):
            angle = math.atan2(v, u) + turn*j/n
            result.append((x+depth*math.sin(angle), y-depth*math.cos(angle)))
    return result + [path[-1]]


def strip(o, line, width, place):
    # Offset each straight segment by 0.75 on both sides. Their intersections
    # give the mitres, even where the next facet is much shorter.
    rows = []
    tangents = [direction(a, b) for a, b in zip(line, line[1:])]
    for i, p in enumerate(line):
        u, v = tangents[max(0, i-1)]
        w, h = tangents[min(i, len(tangents)-1)]
        k = .75/(1 + u*w + v*h)
        lo, hi = width(*p)
        rows.append([(p[0]-s*k*(v+h), p[1]+s*k*(u+w), across)
                     for s, across in ((1, lo), (1, hi), (-1, hi), (-1, lo))])
    return rings(r, o, rows, place)


def spring(o):
    leaves = bends([(1195, 11889.2), (1181.5, 11889.2), (1200.5, 11897.6),
                    (1181.5, 11905.8), (1186.5, 11913.75), (1199.9, 11913.75)], 2)
    # Roll the free edge back under the flat bearing land.
    for i in range(1, 7):
        a = math.radians(25*i)
        leaves.append((1199.9 + 2.1*math.sin(a), 11911.65 + 2.1*math.cos(a)))
    r.swap(o, strip(o, leaves, lambda y, z: (216, 222),
                    lambda y, z, x: (x/1000, y/1000, z/1000)))

    hook = bends([(219, 11889.2), (184.2, 11889.2),
                  (183.4, 11894.5), (181.6, 11896.5)], 1.6)
    # The heel blends into just the straight portion of the lower leaf.
    hook[1:1] = [(x, 11889.2) for x in (215, 212, 207, 203)]
    def neck(x, z):
        t = min(1, max(0, (x-203)/12))
        t = t*t*(3-2*t)
        return 1186 + 5.3*t, 1194 + .3*t
    r.join(o, strip(o, hook, neck, lambda x, z, y: (x/1000, y/1000, z/1000)))
    creases(o, 32)


def lip(o):
    # A shallow mould seam on the exposed rim repeats right up to both ends.
    # Allow for chord sag at the wiping edges, including between radial slices.
    profile = [(224.5, 287.8), (232, 281.8), (239.8, 275.2), (247.5, 268.3),
               (255, 261.2), (253.9, 259.4), (255, 257.5), (250.5, 255),
               (250.5, 251.5), (253.5, 246), (253.5, 240.5), (249.5, 238.5),
               (243, 247), (241, 247.5), (237, 242.5), (234, 245.3),
               (231.5, 254), (229.5, 254.5), (225.6, 253.0), (224.5, 254)]
    p = r.parts[o.name]

    def replace_turn(s):
        if s[0] == 'turn':
            return (*s[:3], [(a/1000, b/1000) for a, b in profile], 48)
        if s[0] in ('cut', 'moved'):
            return (s[0], replace_turn(s[1]), *s[2:])
        return s

    r.swap(o, p.face(build(replace_turn(D.solid(p.piece.add[0])), p.home)))
    creases(o)


r.shape(828, stop)
r.shape('OR-828', cap)
r.shape(957, spring)
r.shape(843, lip)
r.finish(budgets={'CH-843': 1100}, grow={'CH-957': .036})
