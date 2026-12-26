"""Hatch drive. Axial stations and transverse outlines in robot millimetres."""
import sys
from math import cos, sin, radians, degrees, acos
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from mathutils.geometry import tessellate_polygon

r = Run('chest_opener')
A = (2177.5, 14533.8)
H = (2120, 14600)
r.relieve('885-B', '886-A', '886-B', '886-C', '886-E', '887-A', '887-C', '887-D')
r.together('885-B', 'Internal teeth surround all three planet trains', teeth=['885-D', '885-E'])
r.together('885-C', 'First sun enters the carrier recess between three planets', teeth=['885-D', '885-E'])
r.together('885-D', 'Planets run between the sun and annulus on carrier pins',
           teeth=['885-B', '885-C', '885-E'])
r.together('885-E', 'Each sun drives the next train or the clutch socket',
           teeth=['885-B', '885-C', '885-D', '885-E', '886-A'])
r.together('886-A', 'Sun socket, plate splines and spring preload thread',
           teeth=['885-E', '886-B', '886-D', '886-E'])
r.together('886-B', 'Internal dogs slide along the hub splines', teeth=['886-A'])
r.together('886-C', 'Outer dogs slide in the cup slots', teeth=['887-A'])
r.together('887-A', 'Slotted drum captures the steel dogs inside the roller',
           teeth=['886-C', '887-D'])
r.together('889-B', 'Output gear rolls around the hinge', teeth=['896'])
r.together('896', 'Fixed sector clears the link pin and meshes with the output gear',
           '888', '883', '887-B', teeth=['889-B'])
r.as_drawn('887-B', 'Ground shaft carries full torque between the pin and key')
r.as_drawn('887-D', 'Drawn 4 mm tube with shallow turned lines at the ends')
r.as_drawn('889-A', 'Parallel key cut from ground bar')
r.coil('886-D', 'A coned disc: the design draws the room it needs')


def point(rad, q, c=(0, 0)):
    return (c[0] + rad*cos(radians(q)), c[1] + rad*sin(radians(q)))


def circle(rad, n=32, phase=0):
    return [point(rad, phase + i*360/n) for i in range(n)]


def polar(q, outline):
    c, s = cos(radians(q)), sin(radians(q))
    return [(u*c-v*s, u*s+v*c) for u, v in outline]


def shell(o, layers, center=A, hollow=False):
    """Continuous lathe or broach profile. Bridge unlike coplanar loops at shoulders."""
    bm = bmesh.new()
    rows = []
    for x, loop in layers:
        row = [bm.verts.new(r.local(o, (x/1000, (center[0]+y)/1000, (center[1]+z)/1000)))
               for y, z in loop]
        rows.append((x, loop, row))
    if not hollow:
        bm.faces.new(rows[0][2])
        bm.faces.new(rows[-1][2])
    for (x, a, u), (xx, b, v) in zip(rows, rows[1:] + rows[:int(hollow)]):
        if len(u) == len(v):
            for i in range(len(u)):
                bm.faces.new((u[i-1], u[i], v[i], v[i-1]))
        else:
            assert x == xx
            flat = u+v
            for tri in tessellate_polygon([[Vector((y, z, 0)) for y, z in loop] for loop in (a, b)]):
                bm.faces.new([flat[i] for i in tri])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new('turned')
    bm.to_mesh(me)
    bm.free()
    return me


def lathe(o, profile, n=32, center=A):
    y, z = center
    return build(('turn', (0, y/1000, z/1000), (1, 0, 0),
                  [(x/1000, rad/1000) for x, rad in profile], n), r.parts[o.name].at)


def solid(o, profile, n=32, center=A):
    return shell(o, [(x, circle(rad, n)) for x, rad in profile], center)


def die(o, x, end, outline, center=A):
    return shell(o, [(x, outline), (end, outline)], center)


def teeth(n, q, low, high, wl, wh, sector=False):
    loop = []
    for i in range(n):
        angle = q + i*360/n
        if sector and 79 <= angle % 360 <= 113:
            loop.append(point(low, angle))
        else:
            loop.extend(point(rad, angle + w*360/n)
                        for rad, w in [(low, -wl), (high, -wh), (high, wh), (low, wl)])
    return loop


def gear_rows(x, end, spec, bevel, sector=False):
    n, q, low, high, wl, wh = spec
    full = teeth(*spec, sector=sector)
    tip = teeth(n, q, low, high-bevel, wl, wh, sector)
    return [(x, tip), (x+bevel, full), (end-bevel, full), (end, tip)]


# With straight flanks the nominal .30/.155 teeth foul just off the
# line of centres. Keep the pitch and add running clearance on both gears.
sun = (18, -54, 8.5, 11, .28, .145)


def planet(o):
    r.body(o)
    rim = teeth(24, -64, 11.8, 14.2, .28, .145)
    # Two sunk V sections leave the thrust lands and the full-length pin bore.
    side = [(10.3, 0), (8.85, 1.6), (7.4, 0)]
    rows = [(-175, rim), (-155, rim)]
    rows += [(-155-d, circle(rad, 22)) for rad, d in side]
    rows += [(-155, circle(5.7, 24)), (-175, circle(5.7, 24))]
    rows += [(-175+d, circle(rad, 22)) for rad, d in reversed(side)]
    r.swap(o, shell(o, rows, point(23.1, -64, A), True))
    r.holes(o)


def motor_gear(o):
    r.body(o)
    r.swap(o, shell(o, gear_rows(-180.5, -153, sun, .8)))
    r.cut(o, solid(o, [(-167, 1.8), (-165.5, 1.8), (-165, .8)], 24))
    r.holes(o)


def carrier(o):
    r.body(o)
    # Intersect three circular scallops with the rim analytically so its edge
    # break follows the whole perimeter, including the inside of each scallop.
    def spider(inset):
        rad, cut = 33-inset, 13+inset
        edge = degrees(acos((36**2 + rad**2 - cut**2)/(72*rad)))
        arc = degrees(acos((36**2 + cut**2 - rad**2)/(72*cut)))
        outline = []
        for q in (-4, 116, 236):
            outline.extend(point(cut, q+180+arc-i*2*arc/12, point(36, q)) for i in range(12))
            outline.extend(point(rad, q+edge+i*(120-2*edge)/10) for i in range(10))
        return outline
    r.swap(o, shell(o, [(x, spider(d)) for x, d in
                        [(-154.4, .65), (-153.75, 0), (-150.25, 0), (-149.6, .65)]]))
    r.cut(o, solid(o, [(-156, 12), (-152.8, 12)], 32))
    pins = [solid(o, [(-175, 4.7), (-174.2, 5.5), (-153, 5.5)], 24, point(23.1, q, A))
            for q in (-64, 56, 176)]
    gear = gear_rows(-151, -120, sun, .8)
    r.join(o, *pins, shell(o, gear[1:]))
    r.holes(o)


def ring_gear(o):
    r.body(o)
    od = [(-180.8, 45.7), (-147, 45.7), (-144, 43.4), (-134, 43.4), (-131, 45.7),
          (-119, 45.7), (-116, 43.4), (-106, 43.4), (-103, 45.7), (-71, 45.7), (-70, 44.7)]
    broach = teeth(66, -61.27, 37.7, 35.3, .30, .165)
    rows = [(x, circle(rad, 48)) for x, rad in od]
    rows += [(-70, broach), (-172.2, broach), (-172.2, circle(38.4, 48)), (-180.8, circle(38.4, 48))]
    r.swap(o, shell(o, rows, hollow=True))
    r.holes(o)


def arc_band(inner, outer, start, end, n):
    angles = [start+(end-start)*i/n for i in range(n+1)]
    return [point(outer, q) for q in angles] + [point(inner, q) for q in reversed(angles)]


def hinge(o):
    r.body(o)
    rows = gear_rows(403.5, 427.5, (45, 314.98, 53.1, 58.75, .31, .13), 1.5, True)
    rows += [(427.5, circle(36.8)), (429.55, circle(36.8)), (430.3, circle(36.05))]
    r.swap(o, shell(o, rows, H))
    # The pin passes through the omitted sector. Keep a bridge across the
    # thickness of the wheel here and mill the rest of the web from both ends.
    web = arc_band(40.5, 49.5, 112, 440, 28)
    r.cut(o, die(o, 401, 407.5, web, H), die(o, 423.5, 429, web, H))
    r.holes(o)


def pinion(o):
    r.body(o)
    rows = gear_rows(403.5, 427.5, (25, 130.98, 28.1, 33.75, .31, .13), 1.5)
    dish = [(25, 0), (25, 4), (15.75, 4), (15, 3.25), (15, 0)]
    rows += [(427.5-d, circle(rad, 24)) for rad, d in dish]
    rows += [(427.5, circle(9.2, 24)), (403.5, circle(9.2, 24))]
    rows += [(403.5+d, circle(rad, 24)) for rad, d in reversed(dish)]
    r.swap(o, shell(o, rows, hollow=True))
    r.holes(o)


def hub(o):
    r.body(o)
    # Recess on the back is entirely outside the toothed socket.
    profile = [(-64, 15), (-62.6, 16.4), (-62.6, 29), (-64, 30.4),
               (-64, 33.25), (-63.25, 34), (-60, 34), (-60, 15)]
    for x in (-25.6, -22.6, -19.6):
        profile.extend([(x-1, 15), (x, 14.1), (x+1, 15)])
    profile.extend([(-17.3, 15), (-16.5, 14.2)])
    r.swap(o, solid(o, profile, 24))
    r.cut(o, die(o, -66, -51, teeth(18, -54, 9, 11.35, .34, .19)))
    groove = [(13, -1.6), (18, -1.6), (18, 1.6), (13, 1.6)]
    r.cut(o, *[die(o, -59.5, -14, polar(q, groove)) for q in range(0, 360, 45)])
    r.holes(o)


def bronze_plate(o):
    r.body(o)
    r.swap(o, lathe(o, [(-59.8, 33.5), (-59.3, 34), (-56.3, 34), (-55.8, 33.5),
                        (-55.8, 15.2), (-59.8, 15.2)], 32))
    dog = [(13.25, -.95), (13.6, -1.3), (16.5, -1.3), (16.5, 1.3),
           (13.6, 1.3), (13.25, .95)]
    r.join(o, *[die(o, -59.5, -56.1, polar(q, dog)) for q in range(0, 360, 45)])
    oil = [(20.5, -1.2), (28.5, -1.2), (28.5, 1.2), (20.5, 1.2)]
    r.cut(o, *[die(o, a, b, polar(q+22.5, oil)) for q in range(0, 360, 45)
               for a, b in [(-61, -58.9), (-56.7, -54)]])
    r.holes(o)


def bores(o, start, end, pitch, radius):
    return [die(o, start, end, circle(radius, 24), point(pitch, q, A)) for q in range(30, 360, 60)]


def steel_plate(o):
    r.body(o)
    r.swap(o, lathe(o, [(-55.6, 40.2), (-51.6, 40.2), (-51.6, 18.5), (-55.6, 18.5)], 24))
    dog = [(38, -4), (44.3, -4), (44.3, 4), (38, 4)]
    r.join(o, *[die(o, -55.3, -51.9, polar(q, dog)) for q in range(0, 360, 60)])
    r.cut(o, *bores(o, -57, -50, 29.5, 4.5))
    r.holes(o)


def cup(o):
    r.body(o)
    profile = [(-11.2, 40.5), (-58.6, 40.5), (-58.6, 44), (-57.8, 44.8),
               (-5, 44.8), (-5, 20), (18, 20)]
    r.swap(o, solid(o, profile, 24))
    slot = [(38, -4.4), (48, -4.4), (48, 4.4), (38, 4.4)]
    r.cut(o, *[die(o, -61, -33.5, polar(q, slot)) for q in range(0, 360, 60)])
    r.cut(o, *bores(o, -13, -3, 31, 6))
    r.holes(o)


def cone(o):
    r.body(o)
    r.swap(o, lathe(o, [(-34.4, 30), (-32.6, 30), (-28.6, 19.5), (-26.8, 17.5),
                        (-26.8, 15.2), (-28.6, 15.2), (-32.6, 26), (-34.4, 27.5)], 44))
    r.holes(o)


def nut(o):
    r.body(o)
    r.swap(o, lathe(o, [(-26.6, 20.5), (-26.1, 21), (-18.5, 21), (-17.6, 20.1),
                        (-17.6, 16), (-18.4, 15.2), (-26.6, 15.2)], 40))
    slot = [(18.4, -2.6), (24, -2.6), (24, 2.6), (18.4, 2.6)]
    mouth = [(18.4, -3.5), (24, -3.5), (24, 3.5), (18.4, 3.5)]
    r.cut(o, *[shell(o, [(x, polar(q, outline)) for x, outline in
                         [(-24.4, slot), (-18.6, slot), (-17.4, mouth), (-16, mouth)]])
               for q in range(45, 360, 90)])
    r.holes(o)


def tube_disc(o):
    r.body(o)
    profile = [(-400, 44.7), (-399, 45.7), (-357.5, 45.7), (-356.5, 44.7)]
    r.swap(o, solid(o, profile, 40))

    def kidney(inset):
        # Semicircular ends tangent to both concentric edges.
        radius = 9.5-inset
        a, b = 121, 233
        return ([point(29.5+radius, a+(b-a)*i/10) for i in range(10)] +
                [point(radius, b+i*15, point(29.5, b)) for i in range(12)] +
                [point(29.5-radius, b-(b-a)*i/10) for i in range(10)] +
                [point(radius, a+180+i*15, point(29.5, a)) for i in range(12)])

    for x, s in [(-400, 1), (-356.5, -1)]:
        r.cut(o, shell(o, [(x+s*d, kidney(inset)) for d, inset in
                           [(-2, -3), (1, 0), (11, 0)]]))
    r.holes(o)


def roller(o):
    r.body(o)
    profile = [(-427.5, 49.2), (-426.7, 50)]
    for x in (-415, -411, 384, 388):
        profile.extend([(x-1, 50), (x, 49.2), (x+1, 50)])
    profile.extend([(399.7, 50), (400.5, 49.2), (400.5, 46), (-427.5, 46)])
    r.swap(o, lathe(o, profile, 40))
    r.holes(o)
    def seat(at, normal):
        y, z = at[1]*1000-A[0], at[2]*1000-A[1]
        return abs(normal[0]) > .99 or y*normal[1]+z*normal[2] < -45
    r.paint(o, 'K.Steel', seat)


def shaft(o):
    r.body(o)
    # The ring groove runs to 429.9. Break the nose inside the final tenth.
    r.swap(o, solid(o, [(-4.5, 8.2), (-3.7, 9), (429.92, 9), (430, 8.92)], 32))
    r.holes(o)


def key(o):
    r.body(o)
    broken(o, .0005)
    r.holes(o)


for number, make in [('885-D', planet), ('885-C', motor_gear), ('885-E', carrier),
                     ('885-B', ring_gear), ('896', hinge), ('889-B', pinion),
                     ('886-A', hub), ('886-B', bronze_plate), ('886-C', steel_plate),
                     ('887-A', cup), ('886-D', cone), ('886-E', nut),
                     ('887-C', tube_disc), ('887-D', roller), ('887-B', shaft), ('889-A', key)]:
    r.shape(number, make)

r.finish(budgets={'CH-885-B': 3000, 'CH-885-C': 1000, 'CH-885-D': 800, 'CH-885-E': 1600,
                  'CH-886-A': 2100, 'CH-886-B': 1100, 'CH-886-C': 1000, 'CH-886-D': 800,
                  'CH-886-E': 900, 'CH-887-A': 1300, 'CH-887-C': 1500, 'CH-887-D': 2400,
                  'CH-889-B': 1500, 'CH-896': 3300})

