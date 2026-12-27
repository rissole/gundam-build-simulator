"""Spine box forgings. All sections are in robot millimetres, YZ or XZ."""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
from math import atan2, cos, sin, pi, hypot, tan, dist

r = Run('boosters_spine_a')
r.relieve(329, 339, 333)


def rect(a, b, c, d):
    return [(a, c), (b, c), (b, d), (a, d)]


def unit(p, q):
    x, y = q[0]-p[0], q[1]-p[1]
    d = hypot(x, y)
    return x/d, y/d


def ccw(line):
    area = sum(a*d-b*c for (a,b),(c,d) in zip(line, line[1:]+line[:1]))
    return line if area > 0 else line[::-1]


def offset(line, out):
    """Parallel edges, meeting on the bisectors."""
    pts = ccw(line)
    result = []
    for i, p in enumerate(pts):
        a, b = unit(pts[i-1], p)
        c, d = unit(p, pts[(i+1) % len(pts)])
        k = out / (1+a*c+b*d)
        result.append((p[0]+k*(b+d), p[1]-k*(a+c)))
    return result


def rounded(line, radius, steps):
    if not radius:
        return line
    result = []
    for i, p in enumerate(line):
        prev, nxt = line[i-1], line[(i+1) % len(line)]
        a, b = unit(prev, p)
        c, d = unit(p, nxt)
        turn = atan2(a*d-b*c, a*c+b*d)
        t = tan(turn/2)
        run = min(radius*abs(t), .47*min(dist(prev,p), dist(p,nxt)))
        rad = run/t
        x, y = p[0]-a*run-b*rad, p[1]-b*run+a*rad
        for j in range(steps+1):
            u = turn*j/steps
            result.append((x+rad*(b*cos(u)+a*sin(u)), y+rad*(b*sin(u)-a*cos(u))))
    return result


def loft(o, sections, loop=False):
    """Join equal sections, closing a turned profile back onto itself."""
    verts, faces = [], []
    n = len(sections[0][1])
    for depth, line in sections:
        assert len(line) == n
        for u, z in line:
            xyz = (u, depth, z) if o == r['333'] else (depth, u, z)
            verts.append(r.local(o, tuple(c*.001 for c in xyz)))
    for j in range(len(sections) if loop else len(sections)-1):
        a, b = j*n, (j+1)*n % len(verts)
        for i in range(n):
            k = (i+1) % n
            faces.append((a+i, a+k, b+k, b+i))
    if not loop:
        faces.extend([list(range(n)), list(range(len(verts)-n, len(verts)))])
    m = bpy.data.meshes.new('spine die')
    m.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    return m


def die(o, line, sections, radius=0, steps=2):
    return loft(o, [(w, rounded(offset(line, d), radius, steps)) for w,d in sections])


def plate(o, outline, back, front, edge):
    r.swap(o, die(o, outline, [(back,-edge), (back+edge,0),
                               (front-edge,0), (front,-edge)]))


def fields(o, face, floor, outlines, steps=2):
    # Draft ends on the lip, leaving the specified thickness at the floor.
    s = 1 if floor < face else -1
    r.cut(o, *[die(o, q, [(floor,-1.4), (face+s*1.5,.42)], 13, steps)
               for q in outlines])


def side_plate(o):
    plate(o, [(-2200,13100), (-1673,13100), (-1673,14020), (-1700,14020),
              (-1700,14240), (-1673,14240), (-1673,14800), (-2200,14800)],
          553, 568, 2.5)
    # Forge the zigzag as a single raised blank. The inset die steps down
    # from the rail land to the rib lands. Its return clears the socket.
    outer = [(-2023,13116), (-1728,13116), (-1728,14784),
             (-2167,14784), (-2167,13688), (-2023,13688)]
    r.join(o, die(o, outer, [(566,1), (569,.7), (589.5,0), (592,-2.5)], 21, 3))
    inner = [(-2006,13134), (-1746,13134), (-1746,14766),
             (-2149,14766), (-2149,13706), (-2006,13706)]
    r.cut(o, die(o, inner, [(588,0), (589.5,0), (592,2.5), (596,2.5)], 9, 2))

    # Cut each bay down to the plate. Three facets of the R8 root
    # continue around the corners, leaving a haunch at each junction.
    bays = [
        [(-2012,13225), (-1740,13700), (-2012,13700)],
        [(-2012,13128), (-2012,13225), (-1740,13700), (-1740,13128)],
        [(-2162,13700), (-1740,14041), (-1740,13700)],
        [(-2155,13706), (-1740,14041), (-2155,14371)],
        [(-2166,14380), (-1740,14380), (-1740,14038)],
        [(-2155,14380), (-1719,14380), (-2155,14767)],
        [(-2155,14772), (-1740,14772), (-1740,14399)]]
    profile = [(568,-17.5), (569.07,-13.5), (572,-10.57), (576,-9.5),
               (585.5,-9.5), (588,-7), (589,-7)]
    r.cut(o, *[die(o, q, profile, 7, 2) for q in bays])
    fields(o, 568, 563, [
        [(-1986,13324), (-1986,13638), (-1807,13638)],
        [(-1986,13214), (-1986,13222), (-1766,13605), (-1766,13214)],
        [(-2090,13726), (-1766,13990), (-1766,13726)],
        [(-2129,13761), (-2129,14317), (-1786,14041)],
        [(-2092,14354), (-1766,14354), (-1766,14092)],
        [(-2129,14442), (-2129,14708), (-1846,14442)],
        [(-2093,14746), (-1766,14746), (-1766,14460)]], 3)
    fields(o, 553, 557, [rect(-2026,-1755,13220,13634)] +
           [rect(-2145,-1755,a,b) for a,b in
            [(13690,14030), (14054,14394), (14448,14785)]], 3)
    r.holes(o)
    # The existing counterbore is the entire machined socket land.
    r.paint(o, 'K.Steel', lambda p,n: p[0] > .5652 and
            hypot(p[1]+2.1,p[2]-13.35) < .075 and p[0] < .56799)


def path_line(path, width):
    """Mitred strip with square ends, measured perpendicular to each run."""
    left, right = [], []
    for i,p in enumerate(path):
        a,b = unit(path[i-1],p) if i else unit(p,path[1])
        c,d = unit(p,path[i+1]) if i+1 < len(path) else (a,b)
        k = width / (1+a*c+b*d)
        left.append((p[0]-k*(b+d), p[1]+k*(a+c)))
        right.append((p[0]+k*(b+d), p[1]-k*(a+c)))
    return left + right[::-1]


def rail(o, face, height, path, half=12):
    s = 1 if height > 0 else -1
    top = face+height
    if any(y == -2337 for y,z in path):
        # Seven degrees of draft here is also the rear cover's mating face.
        neck = 13.4 - (abs(height)+.5)*.122
        return die(o, path_line(path,13.4),
                   [(face-3*s,0), (top-2.5*s,neck-13.4), (top,neck-15.9)], 5, 1)
    return die(o, path_line(path, half),
               [(face-2*s,0), (top-2.5*s,0), (top,-2.5)], 6, 1)


def rib(o, face, height, path, rad=9):
    # Tangencies to the plate and the neck, then a 2.5 mm top break.
    s = 1 if height > 0 else -1
    top = face+height
    return die(o, path_line(path, 10),
               [(face-1.5*s,rad+3.62), (face+s*rad*.293,rad*.293),
                (face+s*rad,0), (top-2.5*s,0), (top,-2.5)], 7, 1)


def ring(o, u, z, profile, count=24):
    angles = [2*pi*i/count for i in range(count)]
    return loft(o, [(d, [(u+a*cos(t), z+a*sin(t)) for t in angles])
                    for d,a in profile], True)


def web(o):
    plate(o, [(-2084,12732), (-1950,12732), (-1950,12720), (-1850,12720),
              (-1850,12732), (-1700,12732), (-1700,13000), (-1550,13000),
              (-1550,14020), (-1700,14020), (-1700,14240), (-1550,14240),
              (-1550,14800), (-1560,14860), (-2200,14860), (-2350,14800),
              (-2350,13100), (-2326,13100)], 210, 230, 2)
    # Return under the lower beam, then climb to the shaft and upper notch.
    r.join(o, rail(o,230,20,[(-2337,14115), (-2337,13155), (-2074,12752),
                             (-1718,12752), (-1718,13018), (-1568,13018),
                             (-1568,13343)]),
           rail(o,230,20,[(-1568,13497), (-1568,14004), (-1718,14004),
                          (-1718,14256), (-1568,14256), (-1568,14798)]),
           rail(o,230,20,[(-2337,14499), (-2337,14795)]),
           rail(o,230,20,[(-2190,14843), (-1575,14843)]))
    # The rear rail drops under the slide, with a low return under the window.
    r.join(o, rail(o,230,11,[(-2337,14106),(-2337,14508)]),
           rail(o,230,11,[(-2335,14304),(-1985,14304)]))
    for path in [
        [(-2030,12790),(-1600,13150)],
        [(-2315,13625),(-1965,13228)],
        [(-1935,13228),(-1600,13622)],
        [(-2325,13660),(-1945,13660)],
        [(-2310,13692),(-1885,14380)],
        [(-1600,13692),(-1722,13990)],
        [(-1735,14270),(-1850,14380)],
        [(-1870,14448),(-1870,14835)]]:
        r.join(o, rib(o,230,16,path))

    # Gear side. Below the sill only sunk fields are possible.
    r.join(o, rail(o,210,-16,[(-1568,13958),(-2337,13958),(-2337,14795)]),
           rail(o,210,-16,[(-2190,14843),(-1690,14843)]),
           rail(o,210,-16,[(-1568,14256),(-1568,14798)]))
    r.join(o, rib(o,210,-12,[(-2315,13980),(-2020,14290)],8),
           rib(o,210,-12,[(-1870,14250),(-1870,14834)],8))

    # Sills on the outside only. Leave the bracket's full footprint open.
    r.join(o, rail(o,230,7,[(-2280,14304),(-2280,14750),(-1970,14750),
                            (-1970,14531)],6),
           die(o, rect(-1776,-1604,14484,14756), [(228,1),(235,0),(237,-2)],10))
    r.cut(o, die(o, rect(-1764,-1616,14496,14744), [(230,0),(235,0),(239,4)],4))
    # Face the shaft seat on the web itself. BP-332 lies directly on it.
    r.cut(o, r.solid('rod', (.22975,-1.620,13.420), (1,0,0), .004, .066, m=32, on=o))
    for y in (-2270,-1780):
        for z in (13280,13740):
            r.join(o, ring(o,y,z,[(228,10), (235,10), (235,16), (228,22)]))

    fields(o, 230, 224, [
        [(-2004,12778),(-1778,12967),(-1778,12778)],
        [(-2068,12792),(-2311,13159),(-2311,13166),(-1621,13166)],
        [(-2311,13310),(-2311,13581),(-2072,13310)],
        [(-1950,13250),(-2288,13634),(-1624,13634)]])
    fields(o, 230, 224, [
        [(-2311,13775),(-2311,14278),(-1979,14278),(-2289,13775)],
        [(-2228,13775),(-1888,14326),(-1778,14058),(-1778,13775)],
        [(-1594,13746),(-1689,13978),(-1594,13978)],
        [(-1735,14306),(-1735,14398),(-1594,14398),(-1594,14282),(-1710,14282)],
        rect(-1755,-1594,13190,13328), rect(-1960,-1896,14540,14815),
        rect(-1844,-1780,14445,14815)],1)
    fields(o, 210, 217, [
        [(-2050,12778),(-2306,13165),(-1808,13165),(-1808,12778)],
        rect(-2235,-1815,13225,13640), rect(-2235,-1815,13690,13930),
        rect(-1745,-1582,13035,13330), rect(-1745,-1582,13510,13930),
        [(-2275,13984),(-2036,14235),(-1810,14235),(-1810,13984)],
        [(-2311,14022),(-2311,14300),(-2046,14300)],
        rect(-1964,-1896,14262,14815), rect(-1844,-1774,14230,14815),
        rect(-1744,-1594,14282,14486)],1)
    r.holes(o)

    def machined(p, n):
        x,y,z = (v*1000 for v in p)
        seat = abs(x-229.75)<.04 and hypot(y+1620,z-13420) < 67
        notch = (abs(y+1700)<.1 and z<13000) or (abs(z-13000)<.1 and y>-1700)
        return seat or notch
    r.paint(o, 'K.Steel', machined)


def front(o):
    plate(o, [(-430,13000),(-340,13000),(-340,12975),(-260,12975),
              (-260,13000),(260,13000),(260,12975),(340,12975),
              (340,13000),(430,13000),(430,14020),(-430,14020)],
          -1550, -1535, 2)
    # The outer arris stays 18 mm inboard of the corner plate screw axes.
    rail_line = rect(-365,365,13020,14000)
    r.join(o, loft(o, [(d,rounded(offset(rail_line,w), rad, 2)) for d,w,rad in [
        (-1537,12,22), (-1513.5,11,21), (-1511,8.5,18.5),
        (-1511,-8.5,11.5), (-1513.5,-11,9), (-1537,-12,8)]], True))
    # Seven spokes terminate inside the same closed, turned shoulder.
    # Keep the outside of the hub, including its root, within R102.
    # The flange of 334 sweeps past the lower arc as the feet drop in.
    r.join(o, ring(o,0,13620,[(-1537,83.5),(-1521.5,83.5),(-1519,86),
                              (-1519,95),(-1521.5,97.5),(-1529,97.5),
                              (-1533,98.8),(-1537,102)],32))
    for sign in (-1,1):
        for a,b in [((95,13620),(359,13620)), ((51,13540),(356,13030)),
                    ((51,13700),(158,13994))]:
            r.join(o, rib(o,-1535,20,[(sign*a[0],a[1]), (sign*b[0],b[1])]))
    r.join(o, rib(o,-1535,20,[(0,13028),(0,13525)]))

    front_fields = [
        [(26,13046),(26,13495),(48,13495),(192,13254),(192,13046)],
        [(125,13468),(125,13594),(339,13594),(339,13109)],
        rect(248,339,13646,13974),
        [(122,13646),(122,13819),(179,13974),(192,13974),(192,13646)]]
    back_fields = [rect(256,346,a,b) for a,b in
                   [(13022,13330),(13356,13664),(13690,13998)]]
    back_fields += [rect(26,192,a,b) for a,b in
                    [(13022,13318),(13342,13498),(13812,13998)]]
    def pairs(lines):
        return lines + [[(-x,z) for x,z in line] for line in lines]
    fields(o,-1535,-1539.5,pairs(front_fields) + [
        [(-39,13742),(-123,13974),(123,13974),(39,13742)]])
    fields(o,-1550,-1545.5,pairs(back_fields),1)
    r.holes(o)


r.shape(339, side_plate)
r.shape(329, web)
r.shape(333, front)
r.finish()
