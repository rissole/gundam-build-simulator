"""Spine corners and horizontal members. Dimensions in robot millimetres."""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
from math import acos, asin, atan2, cos, hypot, pi, radians, sin, sqrt, tan

r = Run('boosters_spine_b')
r.relieve(335, 340, 336, 338)
K = sqrt(.5)


def xyz(x, y, z):
    return x, y, z


def front(u, z, h):
    return 430 + K*(u+h), -1550 - K*(u-h), z


def rear(u, z, h):
    return 463 + K*(u+h), -2322 + K*(u-h), z


def loft(o, sections, place=xyz):
    """Parallel outlines. A profile returning along the axis ends in two caps."""
    verts, faces = [], []
    n = len(sections[0][1])
    for h, line in sections:
        assert len(line) == n
        j = len(verts)
        for x, y in line:
            verts.append(r.local(o, tuple(v*.001 for v in place(x, y, h))))
        if j:
            for i in range(n):
                k = (i+1) % n
                faces.append((j-n+i, j-n+k, j+k, j+i))
    faces.extend([list(reversed(range(n))), list(range(j, j+n))])
    m = bpy.data.meshes.new('die')
    m.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    return m


def rect(x, X, y, Y):
    return [(x, y), (X, y), (X, Y), (x, Y)]


def outline(poly, grow=0, radius=0, steps=2):
    """Parallel offset with concentric corner arcs. Input runs counterclockwise."""
    result = []
    for i, (x, y) in enumerate(poly):
        px, py = poly[i-1]
        nx, ny = poly[(i+1) % len(poly)]
        a, b = atan2(py-y, px-x), atan2(ny-y, nx-x)
        angle = (a-b) % (2*pi)
        side = 1 if angle < pi else -1
        rad = radius[i] if isinstance(radius, tuple) else radius
        bisect = b + angle/2
        dist = (side*rad if rad else -grow)/sin(angle/2)
        cx, cy = x+dist*cos(bisect), y+dist*sin(bisect)
        if not rad:
            result.append((cx, cy))
            continue
        for j in range(steps+1):
            t = a + side*pi/2 + (pi-angle)*j/steps
            result.append((cx+(rad+side*grow)*cos(t), cy+(rad+side*grow)*sin(t)))
    return result


def fields(o, polys, face, floor, place=xyz, steps=2, lip=1.2):
    dies = []
    d = 1 if face > floor else -1
    for poly in polys:
        area = sum(x*poly[i-1][1]-y*poly[i-1][0] for i, (x, y) in enumerate(poly))
        if area > 0:
            poly = poly[::-1]
        # Continue the draft past the working face to avoid a coplanar cut.
        rings = [(floor, 0), (face-d*lip, .35), (face+d, lip+1.35)]
        if not lip:
            rings = [(floor, 0), (face+d, 1.25)]
        dies.append(loft(o, [(z, outline(poly, g, 7, steps)) for z, g in rings], place))
    r.cut(o, *dies)


def foot(height, fillet=5, edge=1.6):
    # The lower segment continues 0.55 mm into the plate. At the plate it
    # meets the tangent of the two-chord quarter circle.
    return [(-.55, fillet+.55*(1+sqrt(2))), (fillet*(1-K), fillet*(1-K)),
            (fillet, 0), (height-edge, -.6), (height, -.6-edge)]


def forge(o, poly, height, place=xyz, radius=0, steps=1, fillet=5):
    return loft(o, [(h, outline(poly, a, radius, steps))
                    for h, a in foot(height, fillet)], place)


def circle(x, y, radius, n):
    return [(x+radius*cos(2*pi*i/n), y+radius*sin(2*pi*i/n)) for i in range(n)]


def window(o, tips, place):
    """A single web around the boss. Each flank turns onto a circular land,
    then back onto the next rib. Carry the same contour round the feet."""
    x, y = 380, -1780
    radius, width, height, crown = 87, 13, 10, 12
    rays = sorted((atan2(b-y, a-x), hypot(a-x, b-y)) for a, b in tips)
    def section(offset):
        R, w = radius+offset, width/2+offset
        spread = asin((w+4)/R)
        line = []
        for i, (a, length) in enumerate(rays):
            dx, dy = cos(a), sin(a)
            root = sqrt(R*R-(w+4)**2)+4
            for u, v in [(root, -w), (length+offset, -w),
                         (length+offset, w), (root, w)]:
                line.append((x+u*dx-v*dy, y+u*dy+v*dx))
            gap = (rays[(i+1) % len(rays)][0]-a) % (2*pi)
            count = max(1, round((gap-.26)/.288))
            for j in range(count+1):
                t = a + spread + (gap-2*spread)*j/count
                line.append((x+R*cos(t), y+R*sin(t)))
        return line
    r.join(o, loft(o, [(h, section(g)) for h, g in foot(height)], place))
    # The shoulder stands a step higher than the six flat lands.
    r.join(o, loft(o, [(h, circle(x, y, rad, 24)) for h, rad in
                       [(height-3, radius-2.7), (crown-1.6, radius-3),
                        (crown, radius-4.6)]], place))


def shelf(o):
    base = [(230,-2300), (456,-2300), (462,-2294), (462,-1970),
            (553,-1970), (553,-1786), (547,-1780), (230,-1780)]
    r.swap(o, loft(o, [(z, base) for z in (13180, 13200)]))
    for tab in [rect(210,234,-2100,-1950), rect(550,568,-1920,-1820)]:
        r.join(o, loft(o, [(z, tab) for z in (13180, 13200)]))
    def below(x, y, h):
        return x, y, 13180-h
    # The return across the short edge is forward of the clip by 3 mm.
    rail = [(246,-2293), (455,-2293), (455,-1942), (543,-1942),
            (543,-1930), (445,-1930), (445,-2284), (246,-2284)]
    r.join(o, forge(o, rail, 18, below, (4,6,9,4,4,6,9,4)),
           forge(o, rect(246,543,-1797,-1787), 18, below, 4))
    # Keep the whole foot of the turned boss inside the original 50 mm
    # envelope. Its outside and the ribs share the two root tangencies.
    boss = [(-.55,51.33), (5*(1-K),45+5*(1-K)), (5,45),
            (16.4,44.6), (18,43)]
    r.join(o, loft(o, [(h,circle(350,-2040,q,24)) for h,q in boss], below))
    for x,y in [(254,-2289), (250,-1985), (251,-1791), (445,-2289), (536,-1870)]:
        length = hypot(x-350,y+2040)
        u, v = (x-350)/length, (y+2040)/length
        def along(s, t, h):
            return below(350+s*u-t*v, -2040+s*v+t*u, h)
        # Bury the square end in the boss. Round off the free end and
        # carry the two-facet root around it, clear of the web.
        r.join(o, forge(o, rect(38,length,-6.3,6.3), 14, along, (0,4,4,0)))
    fields(o, [[(418,-2275), (349.5,-2096), (280,-2275)],
               [(437,-1977), (393,-2097), (437,-2212)],
               [(276,-1805), (345,-1975), (379,-1986), (538,-1841), (538,-1805)],
               [(242,-1958), (310,-1995), (242,-1827)],
               [(242,-2262), (309,-2089), (268,-2018), (242,-2003)]],
           13180, 13185, steps=1, lip=0)
    fields(o, [rect(250,440,-2276,-2120), rect(250,525,-1955,-1800)],
           13200, 13197, steps=2)
    r.holes(o)


def rib(o):
    plate = [(230,-1930), (553,-1930), (553,-1745), (536,-1745),
             (536,-1710), (420,-1570), (230,-1570)]
    r.swap(o, loft(o, [(z, plate) for z in (13652.5, 13667.5)]))
    for tab in [rect(210,234,-1900,-1800), rect(550,568,-1900,-1800)]:
        r.join(o, loft(o, [(z, tab) for z in (13652.5, 13667.5)]))
    bays = [[(502,-1920), (454,-1875), (313,-1875), (269,-1920)],
            [(242,-1897), (285,-1852), (285,-1717), (242,-1677)],
            [(318,-1580), (361,-1687), (376,-1685), (392,-1580)],
            [(427,-1594), (412,-1687), (446,-1710), (494,-1675)],
            [(526,-1697), (475,-1734), (475,-1845), (526,-1893)]]
    tips = [(254,-1910), (250,-1660), (300,-1584), (410,-1584),
            (505,-1690), (524,-1916)]
    for side in (1, -1):
        def face(x, y, h):
            return x, y, 13660+side*(7.5+h)
        window(o, tips, face)
        fields(o, bays, 0, -4, face, steps=1, lip=0)
    r.holes(o)


def arc(x, y, radius, a, b, n=3):
    return [(x+radius*cos(radians(a+(b-a)*i/n)),
             y+radius*sin(radians(a+(b-a)*i/n))) for i in range(n+1)]


def panel(o, place, x, X, z, Z, width, braces, crosses=()):
    # Forge the rail as one continuous frame, with the fillet returning
    # round the inside of the corners as well as the outside.
    r.join(o, forge(o, rect(x,X,z,Z), 12, place, 9, 3))
    inner = rect(x+width, X-width, z+width, Z-width)
    levels = [(0, -5), (5*(1-K), -5*(1-K)), (5, 0), (10.4, .6), (14, 4.2)]
    r.cut(o, loft(o, [(h, outline(inner, g, 11, 3)) for h, g in levels], place))
    for y in crosses:
        r.join(o, forge(o, rect(x+10,X-10,y-7,y+7), 10, place, 4, 1))
    for a, b, c, d in braces:
        length = hypot(c-a, d-b)
        u, v = (c-a)/length, (d-b)/length
        def along(s, t, h):
            return place(a+s*u-t*v, b+s*v+t*u, h)
        r.join(o, forge(o, rect(-20,length+20,-7,7), 9.6 if crosses else 10, along, 4, 1))


def collar(o):
    # Sweep a raised C around the projected shaft slot. The free ends on
    # the outer side die back before the shaft collar's insertion path.
    # Points on the elliptical ends are the projection of an X-axis mill.
    path = []
    for z, start, end, steps in [(13600, 40, 180, 14), (13420, 180, 320, 14)]:
        for i in range(steps+1):
            t = radians(start+(end-start)*i/steps)
            path.append(((70+45*cos(t))/K, z+45*sin(t), cos(t)*K, sin(t)))
    # Terminate on the arcs before reaching the outside bend.
    outside, inside = [], []
    for i, (u,z,dx,dy) in enumerate(path):
        l = hypot(dx,dy)
        w = min(10, max(2.8, 166-u))
        outside.append((u+w*dx/l,z+w*dy/l))
        inside.append((u-5*dx/l,z-5*dy/l))
    rings = []
    for h, inset in [(-2,0), (1.6,1.5), (3.5,2.3), (5,3.8)]:
        pts = []
        for i, ((u,z,dx,dy), (a,b)) in enumerate(zip(path, outside)):
            l = hypot(dx,dy)
            pts.append((a-inset*dx/l, b-inset*dy/l))
        rings.append((h, pts+inside[::-1]))
    r.join(o, loft(o, rings, front))


def corner(o):
    radius = 21
    t = radius*tan(pi/8)
    # Two 45 degree bends. The two skins share their bend centres.
    def skin(d):
        return ([(360,-1550-d)] + arc(430-t,-1550-radius,radius-d,90,45)
                + arc(553-radius,-1673-t,radius-d,45,0) + [(553-d,-1740)])
    section = skin(0)+skin(15)[::-1]
    r.swap(o, loft(o, [(z,section) for z in (13015,14005)]))
    for z, Z in [(13000,13017), (14003,14020)]:
        r.join(o, loft(o, [(h,rect(360,430-t,-1565,-1550)) for h in (z,Z)]))
    for sign in (1,-1):
        def face(u, z, h):
            return front(u, 13510+sign*(z-13510), h)
        panel(o, face, 14,160,13022,13353,16, [(36,13052,138,13323)])
        fields(o, [[(41,13122), (117,13324), (41,13324)],
                   [(133,13051), (133,13253), (57,13051)]],
               0, -4.5, face, steps=4)
        fields(o, [rect(26,146,13030,13350)], -15, -10.5, face, steps=4)
    collar(o)
    r.holes(o)


def rear_corner(o):
    radius = 18
    def skin(d):
        return ([(463,-2322+d/K)] + arc(553-radius,-2232+radius*tan(pi/8),
                                        radius-d,-45,0) + [(553-d,-2166)])
    section = skin(0)+skin(12)[::-1]
    r.swap(o, loft(o, [(z,section) for z in (13100,14800)]))
    panel(o, rear, 10,117,13109,14791,14,
          [(30,13134,98,13680), (98,13720,30,14360), (30,14400,98,14768)],
          [13700,14380])
    fields(o, [[(32,13288), (81,13680), (32,13680)],
               [(94,13132), (94,13510), (47,13132)],
               [(81,13720), (32,14180), (32,13720)],
               [(47,14360), (94,13919), (94,14360)],
               [(32,14504), (81,14768), (32,14768)],
               [(94,14400), (94,14653), (47,14400)]],
           0, -3, rear, steps=4)
    fields(o, [rect(34,100,z,Z) for z,Z in [(13125,13682), (13718,14362),
                                           (14398,14775)]],
           -12, -9, rear, steps=4)
    r.holes(o)


def wheel_seat(o):
    def axis(x, z, y):
        return x, y, 13620+z
    # One continuous section from the floor of the blind bore, around
    # the spigot and flange, to the uncut six mm skin over the shaft.
    profile = [(35,-1528), (35,-1549.2), (35.8,-1550), (53.8,-1550),
               (55,-1548.8), (55,-1535), (78,-1535), (78,-1523.5), (76.5,-1522),
               (26,-1522), (22,-1519.5)]
    r.swap(o, loft(o, [(y,circle(0,0,q,24)) for q,y in profile], axis))
    for k in (0,120,240):
        a = radians(k)
        x, z = 66*sin(a), 66*cos(a)
        # A single stepped drill avoids a disc between the two diameters.
        r.cut(o, loft(o, [(y,circle(x,z,q,16)) for q,y in
                          [(4,-1538), (4,-1529), (7,-1529), (7,-1519)]], axis))
        for delta in (40,80):
            t = radians(k+delta)
            line = circle(89.5*sin(t),89.5*cos(t),14,24)
            r.cut(o, loft(o, [(y,line) for y in (-1538,-1520)], axis))
        # Leave the full section at each screw. The inside of the recess
        # is five mm clear of the bore even at its deepest station.
        sector = arc(0,0,55,90-k-108,90-k-12,7)+arc(0,0,40,90-k-12,90-k-108,7)
        r.cut(o, loft(o, [(y,sector) for y in (-1526,-1519)], axis))


def cup(o):
    # Turn the underside hollow, skirt, thread lead, flange and blind cup
    # as one closed section. The guide rod bears on the floor at 13150.
    profile = [(24,145), (24,141), (25,140), (33,140), (34,141),
               (34,161), (33.55,162), (34,163), (34,192), (45,192),
               (45,199.3), (44.3,200), (20.7,200), (20,199.3), (20,150)]
    r.swap(o, loft(o, [(13000+z,circle(350,-2040,q,24)) for q,z in profile]))
    for i in range(12):
        a = i*pi/6
        line = circle(350+36.5*cos(a),-2040+36.5*sin(a),5,12)
        r.cut(o, loft(o, [(z,line) for z in (13138,13160)]))


r.shape(336, shelf)
r.shape(338, rib)
r.shape(335, corner)
r.shape(340, rear_corner)
r.shape(334, wheel_seat)
r.shape(337, cup)
r.finish()
