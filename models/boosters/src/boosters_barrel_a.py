"""Lower closure and barrel hardware. Dimensions in booster millimetres."""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
from math import sin, cos, tan, radians, pi, acos

r = Run('boosters_barrel_a')
r.relieve(212, 214, 237)


def loft(o, sections, loop=False):
    """Connect equal rings, including non-parallel sections on a swept bend."""
    verts, faces = [], []
    n = len(sections[0])
    for section in sections:
        assert len(section) == n
        verts.extend(r.local(o, tuple(d / 1000 for d in p)) for p in section)
    for j in range(len(sections) if loop else len(sections)-1):
        a, b = j*n, ((j+1) % len(sections))*n
        for i in range(n):
            k = (i+1) % n
            faces.append((a+i, a+k, b+k, b+i))
    if not loop:
        faces.extend((list(range(n)), list(range(len(verts)-n, len(verts)))))
    m = bpy.data.meshes.new('die')
    m.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    return m


def layers(o, axis, sections):
    i = 'xyz'.index(axis)
    return loft(o, [[(*p[:i], w, *p[i:]) for p in line] for w, line in sections])


def extrude(o, axis, a, b, line):
    return layers(o, axis, [(a, line), (b, line)])


def rect(a, b, c, d):
    return [(a,c), (b,c), (b,d), (a,d)]


def rounded(line, radius, steps=2):
    out = []
    for i, p in enumerate(line):
        rad = radius[i] if isinstance(radius, tuple) else radius
        if not rad:
            out.append(p)
            continue
        v = Vector(p)
        a = (Vector(line[i-1])-v).normalized()
        b = (Vector(line[(i+1) % len(line)])-v).normalized()
        half = acos(max(-1, min(1, a.dot(b))))/2
        center = v + (a+b).normalized()*rad/sin(half)
        start = v + a*rad/tan(half) - center
        end = v + b*rad/tan(half) - center
        for k in range(steps+1):
            out.append(tuple(center + (start*(steps-k)+end*k).normalized()*rad))
    return out


def rib(o, p, q, top):
    # The die rounds the toe as well as the two long roots. On the
    # underside the far end disappears into the deeper perimeter rail.
    u = (Vector(q)-Vector(p)).normalized()
    v = Vector((-u.y,u.x))
    z, sign = (-340, 1) if top else (-360, -1)
    def section(w, extension):
        left, right = Vector(p)-u*extension, Vector(q)+u*extension
        points = [left-v*(w*.52), left+v*(w*.52), left+u*(w*.48)+v*w]
        if top:
            points += [right-u*(w*.48)+v*w, right+v*(w*.52),
                       right-v*(w*.52), right-u*(w*.48)-v*w]
        else:
            points += [right+v*w, right-v*w]
        points.append(left+u*(w*.48)-v*w)
        return [tuple(t) for t in points]
    return layers(o, 'z', [(z+sign*h, section(w,e)) for h,w,e in
                           [(-1,20,12), (3,13.6,5.6), (10,10,2),
                            (23.5,8.6,.6), (26,6.1,-1.9)]])


def runner(o, path):
    # Offset the two sides of one rail around its bends. A short facet
    # across each outer knuckle broadens the land over the spoke ends.
    def outline(w):
        side = []
        for line in (path, path[::-1]):
            dirs = [(Vector(b)-Vector(a)).normalized() for a,b in zip(line,line[1:])]
            normals = [Vector((-d.y,d.x)) for d in dirs]
            side.append(Vector(line[0])+normals[0]*w+dirs[0]*3)
            for i, point in enumerate(line[1:-1]):
                a,b = normals[i:i+2]
                knot = Vector(point)+(a+b)*w/(1+a.dot(b))
                reach = 7 if dirs[i].dot(b)>0 else 5
                side.extend([knot-dirs[i]*reach, knot+dirs[i+1]*reach])
            side.append(Vector(line[-1])+normals[-1]*w-dirs[-1]*3)
        return [tuple(t) for t in side]
    return layers(o, 'z', [(z,outline(w)) for z,w in
                           [(-359,16),(-387.5,13),(-390,10.5)]])


def base_plate(o):
    # Keep the stepped bore, both annular seats and the seal rebate
    # directly from the drawing. Replace the block-out ribs as a set.
    r.body(o)
    r.cut(o, extrude(o,'z',-340,-300,rect(-660,660,-500,440)))
    # Keep the cutter outside the 425 mm lip, even at the rail returns.
    for s in (-1,1):
        boundary = [(443,140),(650,140),(650,-470),(270,-470),
                    (270,-350),(368,-256),(443,-133)]
        r.cut(o, extrude(o,'z',-400,-360,[(s*x,s*y) for x,y in boundary]))
    for s in (-1,1):
        for x,y,X,Y in [(303,20,567,20), (268,150,557,235),
                        (218,215,417,294), (171,-258,224,-402),
                        (273,-150,557,-235)]:
            r.join(o, rib(o, (s*x,y), (s*X,Y), True))
    for path in [[(590,82),(590,-257),(442,-430),(313,-430)],
                 [(-590,-82),(-590,224),(-464,310),(-378,310)]]:
        r.join(o, runner(o,path))
    for p,q in [((464,-118),(582,10)), ((414,-225),(582,-110)),
                ((410,-238),(514,-344)), ((340,-342),(440,-425)),
                ((-464,118),(-582,-10)), ((-414,225),(-582,110)),
                ((-403,246),(-531,261)), ((-368,285),(-452,302))]:
        r.join(o, rib(o,p,q,False))

    # These two lands close over the barrel seams. All relief goes up.
    # Scallops between the fasteners leave full bosses at the seats.
    for s,tail in [(1,[(585,212),(468,296),(400,296),(375,275)]),
                   (-1,[(585,262),(440,430),(400,430),(330,330)])]:
        outline = [(478,20),(585,20),(602,52),(602,77),(610,87),
                   (628,91),(628,149),(610,153),(602,163),(602,185)] + tail
        line = rounded(outline,(15,10,0,0,0,0,0,0,0,0,12,15,12,14))
        r.cut(o, extrude(o,'z',-362,-354,[(s*x,s*y) for x,y in line]))
    for x,y,Y in [(590,-235,65),(-590,-65,205)]:
        r.cut(o, extrude(o,'z',-391,-385,rounded(rect(x-5,x+5,y,Y),4)))
    for s in (-1,1):
        for outline in [[(330,50),(560,50),(560,205),(330,120)],
                        [(330,-10),(540,-10),(560,-200),(330,-140)],
                        [(318,-192),(514,-251),(421,-374),(270,-374)],
                        [(328,193),(509,245),(463,280),(427,269)]]:
            r.cut(o, extrude(o,'z',-343,-338,
                             rounded([(s*x,y) for x,y in outline],10,1)))
    r.holes(o)
    r.paint(o, 'K.Steel', lambda at,n: at[2] < -.3601 and at[0]**2+at[1]**2 < .426**2)


def pump_bracket(o):
    # Folded strip with a thick sole. Keep the square inner faces at
    # the top for the flat on the elbow and clear the two screw heads.
    line = [(-105,-385),(-45,-385),(-45,-565),(45,-565),
            (45,-385),(105,-385),(105,-397),(62.5,-397),
            (62.5,-600),(-62.5,-600),(-62.5,-397),(-105,-397)]
    bends = (0,4,0,0,4,0,0,7,17,17,7,0)
    r.swap(o, extrude(o,'x',300,370,rounded(line,bends,2)))
    # The outside waist returns to full width for the cross-drilled lug.
    for outline in [[(299,-404),(306,-429),(306,-534),(299,-556)],
                    [(371,-404),(364,-429),(364,-468),(371,-485)],
                    [(371,-514),(364,-530),(364,-541),(371,-558)]]:
        r.cut(o,extrude(o,'y',-68,68,outline))
    window = rounded(rect(317,345,-545,-415),11,2)
    r.cut(o, extrude(o,'y',-68,68,window),
          extrude(o,'x',298,305,rounded(rect(-40,40,-592,-573),6,1)))
    # Draw in the free ends of both feet and leave a machined pad.
    for s in (-1,1):
        for x,d in [(300,1),(370,-1)]:
            r.cut(o,extrude(o,'z',-400,-384,
                            [(x-d,s*95),(x-d,s*107),(x+10*d,s*107)]))
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: p[2] < -.5999 or p[2] > -.3851)


def radial(bearing, radius, z):
    a = radians(bearing)
    return (radius*cos(a), radius*sin(a), z)


def sector(o, a, b, count, profile):
    return loft(o, [[radial(a+(b-a)*i/count, radius, z) for radius,z in profile]
                    for i in range(count+1)])


def armour_arc(o):
    r.body(o)
    # A mill entering from the barrel side leaves a radiused root on
    # either side of each stiffener. Stop before the central post.
    for a,b in [(7.5,16),(19,27),(30,38.5),(51.5,60),(63,71),(74,82.5)]:
        profile = [(480,-556.8),(488.5,-556.8),(491,-554.3),
                   (491,-545.7),(488.5,-543.2),(480,-543.2)]
        r.cut(o, sector(o,a,b,1,profile))
    for sign in (-1,1):
        def edge(rho,h):
            return (rho,-550+sign*h)
        r.cut(o,sector(o,-3,89,23,[edge(494,17), edge(502,9), edge(502,17)]))
    r.holes(o)


def window_cover(o):
    r.body(o)
    # Cast the entire grid as one piece, including the broad grip.
    # The die bites into the door from outside. No cuts in the skin.
    angles = [39.5,41.5,51,53,67,69,78.5,80.5]
    heights = [-836,-822,-756,-734,-668,-654]
    cells = {(i,j) for i in range(7) for j in range(5)
             if i in (0,2,4,6) or j in (0,4) or (j == 2 and i == 3)}
    verts, faces, index = [], [], {}

    def point(i,j,outside):
        key = (i,j,outside)
        if key not in index:
            index[key] = len(verts)
            h = 8 if 2 <= i <= 5 and j in (2,3) else 7
            p = radial(angles[i],439.5+h if outside else 436,heights[j])
            verts.append(r.local(o,tuple(d/1000 for d in p)))
        return index[key]

    for i,j in sorted(cells):
        a = [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
        front = [point(x,y,True) for x,y in a]
        back = [point(x,y,False) for x,y in a]
        faces.extend([front,back[::-1]])
        for k,neighbor in enumerate([(i,j-1),(i+1,j),(i,j+1),(i-1,j)]):
            if neighbor not in cells:
                l = (k+1)%4
                faces.append((front[l],front[k],back[k],back[l]))
    frame = bpy.data.meshes.new('frame')
    frame.from_pydata(verts,[],faces)
    r.join(o,frame)
    for b in (54.5,65.5):
        section = [radial(b-.85,434,0)[:2], radial(b,428,0)[:2], radial(b+.85,434,0)[:2]]
        r.join(o,extrude(o,'z',-825,-665,section))
    r.holes(o)


def circle(radius, sides=24):
    return [(radius*cos(i*2*pi/sides), radius*sin(i*2*pi/sides)) for i in range(sides)]


def fuel_elbow(o):
    # Retain the drawing's elbow through the stirrup and bury the
    # transition into the first band. This keeps the full insertion
    # envelope, including the inside of the bend, within the drawing.
    r.body(o)
    r.cut(o,extrude(o,'y',140,285,rect(-50,50,-480,-380)))
    tube = [(295,17.5),(292,22),(279,22),(276,19),
            (246,19),(243,22),(231,22),(228,19),(196,19),(180,17)]
    r.join(o,layers(o,'y',[(y,[(x,z-411.5) for x,z in circle(rad)]) for y,rad in tube]))
    # Turn the bell as one section, then cut both seal grooves and bores.
    bell = [(-470,32.5),(-438,32.5),(-434,34),(-400,34),(-393.5,27.5)]
    r.join(o,layers(o,'z',[(z,[(x,180+y) for x,y in circle(rad)]) for z,rad in bell]))
    for s in (-1,1):
        for t in (-1,1):
            r.cut(o,extrude(o,'z',-393,-384,
                            [(s*46,340+t*10),(s*46,340+t*24),(s*25,340+t*24)]))
    r.holes(o)


def socket_block(o):
    r.body(o)
    for s in (-1,1):
        # A short chamfer around the head, a longer lead on the tongue.
        r.cut(o,extrude(o,'z',-932,-880,
                        [(s*35,438.2),(s*35,433.2),(s*30,438.2)]),
              extrude(o,'z',-905,-883,
                      [(s*26,372),(s*26,380),(s*18,372)]))
    panel = [(-21,-905),(-16,-912),(16,-912),(21,-905),(21,-887),(-21,-887)]
    r.cut(o,extrude(o,'y',435.7,439,panel))
    # Open-bottomed collars hug the leads without covering their seats.
    for x in (-11,11):
        line = [(x+dx,z) for dx,z in
                [(-8.6,-930),(-8.6,-919),(-5,-915),(5,-915),(8.6,-919),(8.6,-930),
                 (5.6,-930),(5.6,-918.5),(-5.6,-918.5),(-5.6,-930)]]
        r.join(o,extrude(o,'y',436,439.5,line))
    r.holes(o)


r.shape(212, base_plate)
r.shape(214, pump_bracket)
r.shape(237, armour_arc)
r.shape(238, window_cover)
r.shape(220, fuel_elbow)
r.shape(233, socket_block)
r.finish()
