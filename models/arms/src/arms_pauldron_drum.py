"""Pauldron bearing housing. Profiles in level millimetres, angles from forward."""
import sys, math
sys.path.insert(0, 'models/arms/src')
from arms import *
from curved import *

r = Run('arms_pauldron_drum')
CO, SI = math.cos(math.radians(18.5)), math.sin(math.radians(18.5))


def at(x, y, z):
    x -= 2.45
    z -= 14.4
    return CO*x+SI*z, y, CO*z-SI*x


def polar(x, radius, angle):
    a = math.radians(angle)
    return at(x/1000, radius*math.cos(a)/1000, 14.4+radius*math.sin(a)/1000)


def arc(o, profile, start, stop, steps):
    return rings(r, o, [[(x, rad, start+(stop-start)*i/steps) for x, rad in profile]
                        for i in range(steps+1)], polar)


def replace(o, mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.to_mesh(o.data)
    bm.free()
    bpy.data.meshes.remove(mesh)


def stave(o):
    section = [(1980,897),(1980,963)]
    for x in (2004,2200,2396):
        section += [(x,963),(x,990),(x+6,996),(x+164,996),(x+170,990),(x+170,963)]
    section += [(2590,963),(2590,897),(2588,895),(2547,895),(2545,897),(2545,925)]
    # Sweep the outside and both flanges. Close each bay with a stepped
    # underside so the thin returns share vertices with the pressed skin.
    bm = bmesh.new()
    points = {}
    def vertex(x, rad, angle):
        key = x, rad, angle
        if key not in points:
            points[key] = bm.verts.new(r.local(o,polar(*key)))
        return points[key]

    def strip(path, angles):
        for a, b in zip(angles, angles[1:]):
            for u, v in zip(path, path[1:]):
                bm.faces.new([vertex(*u,a),vertex(*v,a),vertex(*v,b),vertex(*u,b)])

    angles = [75.1,75.22,75.96,78.825,82.55,86.275,90,93.725,97.45,101.175,104.04,104.78,104.9]
    strip(section,angles)
    strip([(2025,925),(2025,897),(2023,895),(1982,895),(1980,897)],angles)
    for x in (2179,2375):
        strip([(x,925),(x,917),(x+2,915),(x+14,915),(x+16,917),(x+16,925)],angles)
    for left, a, b, right in [(2025,2025,2160,2179),(2195,2214,2356,2375),(2391,2410,2545,2545)]:
        core = [(left,925)]
        if left < a:
            core += [(left,940),(a,940)]
        core += [(a,980),(b,980)]
        if b < right:
            core += [(b,940),(right,940)]
        core += [(right,925)]
        strip(core,angles[2:-2])
        for end in (angles[:3],angles[:-4:-1]):
            bm.faces.new([vertex(*u,end[2]) for u in core])
            strip([(left,925),(right,925)],end[1:])
            strip([(left,925),(left,942),(right,942),(right,925)],end[:2])
            bm.faces.new([vertex(x,d,end[1]) for x,d in
                          [(left,925),(right,925),(right,942),(left,942)]])
    # Cap the two stave sides.
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    for x, sign in [(2025,1),(2545,-1)]:
        p, q = x-25*sign, x+5*sign
        r.cut(o,arc(o,[(p,907),(q,907),(q,935),(p,935)],86.5,93.5,2))
    r.holes(o)


r.shape(672, stave)


def hoop(o, outer):
    def profile(pairs):
        return [(2620-d if outer else 1950+d, radius) for d,radius in pairs]

    edge = 2 if outer else 6
    shape = profile([(0,883+edge),(0,1006),(14,1020),(26,1020),(30,1016),
                     (34,1020),(44,1020),(50,1014),(50,1000),(30,1000),
                     (30,889),(24,883),(edge,883)])
    replace(o,arc(o,shape,-15,195,56))
    o.data.update()
    # Clip the exposed end of each plain foot.
    for angle, sign in [(-15,1),(195,-1)]:
        def foot(d, t, h):
            x = 2620-d if outer else 1950+d
            a = math.radians(angle)
            return at(x/1000, (h*math.cos(a)-sign*t*math.sin(a))/1000,
                      14.4+(h*math.sin(a)+sign*t*math.cos(a))/1000)
        r.cut(o,rings(r,o,[[(d,t,h) for d,t in [(-4,-4),(-4,10),(10,-4)]]
                           for h in (860,1040)],foot))
    def recess(start, end, bottom, top, depth):
        tool = profile([(-3,bottom),(-3,top),(depth,top),(depth,bottom)])
        r.cut(o,arc(o,tool,start,end,math.ceil((end-start)/3.75)))

    for a in range(15,166,30):
        if not outer or a < 50 or a > 130:
            recess(a-4,a+4,870,905,18)
    half = math.degrees(8/973)
    start = -8
    for a in range(15,166,30):
        if outer and 50 < a < 130:
            continue
        if outer and a == 135:
            recess(start,50,950,996,9)
            start = 130
        recess(start,a-half,950,996,9)
        start = a+half
    recess(start,188,950,996,9)
    r.holes(o)


r.shape(671, lambda o: hoop(o,False))
r.shape(673, lambda o: hoop(o,True))



def turn(o, profile, sign):
    # Centre on the drawn tube, including the reversed long skirt pillar.
    solid = r.parts[o.name].piece.add[0]
    cx, _, cz = [(a+b)/2 for a,b in zip(solid.lo,solid.hi)]
    y = solid.lo[1] if sign > 0 else solid.hi[1]
    def place(x,d,z):
        return cx+x/1000,y+sign*d/1000,cz+z/1000
    bm = bmesh.new()
    rows = []
    for d,rad in profile:
        rows.append([bm.verts.new(r.local(o,place(rad*math.cos(i*math.pi/12),d,
                                                  rad*math.sin(i*math.pi/12)))) for i in range(24)])
    for a,b in zip(rows,rows[1:]+rows[:1]):
        for i in range(24):
            bm.faces.new([a[i-1],a[i],b[i],b[i-1]])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return place


def pillar(o, length, sign=1):
    seat = length-14
    place = turn(o,[(0,6.6),(0,26),(seat-1.5,26),(seat,24.5),
                    (seat,11),(length,11),(length,6.6)],sign)
    end = seat-30
    for a in (45,135,225,315):
        c,s = math.cos(math.radians(a)),math.sin(math.radians(a))
        path = [(21,29),(21,end-5),(30,end+4),(30,20)]
        r.cut(o,rings(r,o,[[(u*c-v*s,d,u*s+v*c) for u,d in path]
                           for v in (-20,20)],place))


def cushion(o):
    turn(o,[(0,12.5),(0,24.7),(1.3,26),(2.7,26),
            (4,24.7),(4,12.5),(2.7,11.2),(1.3,11.2)],1)


r.shape(682, lambda o: pillar(o,200))
r.shape(689, lambda o: pillar(o,220))
r.shape(692, lambda o: pillar(o,280,-1))
r.shape(687, cushion)
r.as_drawn('AR-687', 'a rubber ring')
r.finish(grow={'AR-672': .036, 'AR-671': .023, 'AR-673': .023})

