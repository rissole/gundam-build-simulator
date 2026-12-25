"""Run 16. Dies are drawn in robot mm or on a part's developed face."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from math import sin, cos, pi, atan2, acos, tan, sqrt, hypot, radians

r = Run('chest_top_backs')
r.relieve(930, 931, '932-A', '932-B', 992, 993, 994, '933-A', 939, 940, 938, 943)
for pn in ('932-A','932-B',993,994,992):
    r.run_through(pn, 'The 30 mm collar chamfer continues over each joint, and so does the step below it.', .032, step=15.504)

budgets = {'CH-930': 2050, 'CH-931': 2020, 'CH-932-A': 1660, 'CH-932-B': 1660,
           'CH-992': 1690, 'CH-993': 960, 'CH-994': 960, 'CH-929': 1870,
           'CH-933-D': 1720, 'CH-933-A': 1780, 'CH-939': 1750, 'CH-940': 1720,
           'CH-941': 1720, 'CH-938': 1960, 'CH-943': 960}


def edit(mesh, action):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    action(bm)
    bm.normal_update()
    bm.to_mesh(mesh)
    mesh.update()
    bm.free()


def bevel(mm, select=lambda p, d: True):
    def run(bm):
        bmesh.ops.dissolve_limit(bm, angle_limit=.00015, verts=list(bm.verts),
                                 edges=list(bm.edges))
        bm.normal_update()
        edges = []
        for e in bm.edges:
            a, b = [(v.co + origin)*1000 for v in e.verts]
            if e.calc_face_angle(0) > .55 and select((a+b)/2, (b-a).normalized()):
                edges.append(e)
        if edges:
            bmesh.ops.bevel(bm, geom=edges, offset=mm/1000, segments=1,
                            affect='EDGES', clamp_overlap=True, profile=.5)
    edit(o.data, run)


def shape(number, fn):
    key = 'CH-' + str(number)

    def make(obj):
        global o, origin
        o = obj
        origin = Vector(r.parts[key].at)
        r.body(o)
        paint = fn(o)
        r.holes(o)
        if number == 931:
            edit(o.data, clean_rear_fold)

        def crease(bm):
            # Preserve both arrises even where a fold has only a few degrees
            # of dihedral. Let the small facets of bores share their normals.
            for e in bm.edges:
                angle = e.calc_face_angle(0)
                if angle > .30 or (angle > .008 and e.calc_length() > .065):
                    e.smooth = False
        edit(o.data, crease)
        if paint:
            r.paint(o, 'K.Steel', lambda p, n: paint(Vector(p)*1000, Vector(n)))
        count = sum(len(f.vertices)-2 for f in o.data.polygons)
        print(key, 'triangles', count, '/', budgets[key])
    r.shape(number, make)


def loft(axis, sections):
    # A callable maps a section's u, v, depth onto an oblique work plane.
    pts, faces = [], []
    n = len(sections[0][1])
    for w, line in sections:
        assert len(line) == n
        j = len(pts)
        for a, b in line:
            if callable(axis):
                xyz = axis(a, b, w)
            else:
                xyz = [a, b]
                xyz.insert('xyz'.index(axis), w)
            pts.append(r.local(o, tuple(t/1000 for t in xyz)))
        if j:
            for i in range(n):
                k = (i+1) % n
                faces.append((j-n+i, j-n+k, j+k, j+i))
    faces.extend([list(range(n)), list(range(j, j+n))])
    mesh = bpy.data.meshes.new('die')
    mesh.from_pydata(pts, [], faces)
    edit(mesh, lambda bm: bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)))
    return mesh


def prism(axis, a, b, line):
    return loft(axis, [(a, line), (b, line)])


def rect(a, b, c, d):
    return [(a,c), (b,c), (b,d), (a,d)]


def clipped(a, b, c, d, k):
    return [(a+k,c), (b-k,c), (b,c+k), (b,d-k),
            (b-k,d), (a+k,d), (a,d-k), (a,c+k)]


def circle(x, y, radius, n=24):
    return [(x+radius*cos(i*2*pi/n), y+radius*sin(i*2*pi/n)) for i in range(n)]


def rounded(line, radius, steps=6):
    out = []
    for i, p in enumerate(line):
        c = Vector(p)
        a = (Vector(line[i-1])-c).normalized()
        b = (Vector(line[(i+1)%len(line)])-c).normalized()
        half = acos(max(-1, min(1, a.dot(b))))/2
        rad = radius[i] if isinstance(radius, tuple) else radius
        if not rad:
            out.append(p)
            continue
        centre = c + (a+b).normalized()*rad/sin(half)
        start = c + a*rad/tan(half) - centre
        angle = atan2(start.y, start.x)
        turn = (pi-2*half)*(1 if b.cross(a)>0 else -1)
        for t in range(steps+1):
            f = angle + turn*t/steps
            out.append((centre.x+rad*cos(f), centre.y+rad*sin(f)))
    return out


def offset(line, amount):
    # Parallel outward offset of a CCW die, preserving mitres.
    result = []
    for i, p in enumerate(line):
        c = Vector(p)
        a = (c-Vector(line[i-1])).normalized()
        b = (Vector(line[(i+1)%len(line)])-c).normalized()
        result.append(c + Vector((a.y+b.y, -a.x-b.x))*amount/(1+a.dot(b)))
    return result


def recess(axis, face, depth, line, lip=3, draft=1):
    s = 1 if depth > 0 else -1
    mouth = offset(line, lip)
    # The lip's slope starts outside: a ring exactly in the face left a film
    # of no thickness over the relief at 992's end.
    r.cut(o, loft(axis, [(face-s*lip, offset(line, 2*lip)),
                         (face+s*lip, line), (face+depth, offset(line, -draft))]))


def strip(axis, a, b, face, depth, centre, width=10, slope=3):
    # Axis runs along the groove, second coordinate is the sheet normal.
    l, h = centre-width/2, centre+width/2
    beyond = face - (6 if depth > 0 else -6)
    r.cut(o, prism(axis, a, b, [(l,beyond), (h,beyond), (h,face),
                               (h-slope,face+depth), (l+slope,face+depth), (l,face)]))


def plane(a, b, normal):
    # Vertical die along a joint. Depth is positive into the casting.
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = hypot(dx, dy)
    return lambda u,h,v: (a[0]+dx*u/length+normal[0]*v,
                          a[1]+dy*u/length+normal[1]*v, 15440+h)


# Offset the whole octagon by the same amount perpendicular to each
# edge. The 45 degree bends advance tan(22.5 degrees) along the edge.
# At the back, the side joint crosses the diagonal *before* the bend.
turn = sqrt(2)-1
rear_mitre = 300/sqrt(2)
profile = [(0,4),(4,0),(56,0),(60,8),(68,8),(72,0),(150,0),(180,30)]


def collar(a, b, c, d, mitres, ribs, pins, depth, knee=False, bends=()):
    # a,b are outside ends. c,d are the corresponding inside ends.
    L = hypot(b[0]-a[0], b[1]-a[1])
    ex, ey = (b[0]-a[0])/L, (b[1]-a[1])/L
    nx, ny = -ey, ex
    if (c[0]-a[0])*nx+(c[1]-a[1])*ny < 0:
        nx, ny = -nx, -ny
    W = (c[0]-a[0])*nx+(c[1]-a[1])*ny
    def xy(u, v):
        return (a[0]+ex*u+nx*v, a[1]+ey*u+ny*v)
    def section(u, v, h):
        return (*xy(u,v), 15440+h)
    left = ((c[0]-a[0])*ex+(c[1]-a[1])*ey)/W
    right = ((d[0]-b[0])*ex+(d[1]-b[1])*ey)/W
    def outline(h, cut):
        # The two castings use the same fraction of their common end
        # line. Only the inner edge gets a separate 4 mm edge break.
        v,w = [W*cut/m for m in mitres]
        inner = W-4 if h in (0,180) else W
        corners = [(x+dx*cut,y+dy*cut) for (x,y),dx,dy in bends]
        return [xy(left*v,v), *corners, xy(L+right*w,w),
                xy(L+right*inner,inner), xy(left*inner,inner)]

    def split(bm):
        bmesh.ops.triangulate(bm,faces=list(bm.faces))

    def finish_blank(bm):
        # At zero setback each mitre point and the joint coincide.
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if knee:
            split(bm)

    blank = loft('z',[(15440+h,outline(h,cut)) for h,cut in profile])
    edit(blank,finish_blank)
    r.swap(o,blank)

    # Sand cores. A deep web splits the span between each pair of studs.
    # Feet spread over the roof, while the cores bell out above the foot.
    for lo, hi in zip([None]+ribs, ribs+[None]):
        def cell(margin, web):
            def span(v):
                low = left*v+margin*hypot(1,left) if lo is None else lo+web
                high = L+right*v-margin*hypot(1,right) if hi is None else hi-web
                return low, high
            outside = max(margin, 28 if W>=190 else 26)
            i,j = span(outside)
            k,l = span(W-margin)
            return [(i,outside), (j,outside), (l,W-margin), (k,W-margin)]
        foot = cell(38, 15)
        belly = cell(24 if knee else 20, 10)
        # Clip the corners by distance along each incident edge.
        def clip(line, rad):
            out = []
            for i,p in enumerate(line):
                for q in (line[i-1], line[(i+1)%4]):
                    out.append(Vector(p)+(Vector(q)-Vector(p)).normalized()*rad)
            return out
        mouth = clip(foot, 8)
        core = loft(section, [(-3,mouth), (15,mouth), (40,clip(belly,12)),
                              (depth,clip(cell(21 if not knee else 25,11),14))])
        if knee:
            # The bell changes both draft and corner clip. Split before
            # the boss intersects the narrow end of the rear core.
            edit(core,split)
        for u,v in pins:
            if (lo is None or lo<u) and (hi is None or u<hi):
                def boss(rad):
                    half = max(rad,56) if W<110 else rad
                    return clipped(u-rad,u+rad,v-half,v+half,rad*.55)
                pad = loft(section, [(h,boss(rad)) for h,rad in
                                     [(-4,50), (40,33), (depth+4,30)]])
                boolean(core, [pad], 'DIFFERENCE')
                # On 992 this bolt straddles the 3 mm split. Continue
                # its pad to both rails for 14 mm either side of the split.
                if W == 250 and u == 550:
                    boolean(core,[prism(section,-6,depth+6,rect(534,566,8,242))],
                            'DIFFERENCE')
        r.cut(o, core)

    # The ends are relieved in two passes, leaving a bridge at the quirk.
    for at, end, sign, m in [(a,c,1,mitres[0]), (b,d,-1,mitres[1])]:
        length = hypot(at[0]-end[0],at[1]-end[1])
        dx,dy = (end[0]-at[0])/length,(end[1]-at[1])/length
        normal = (-dy,dx) if (-dy*ex+dx*ey)*sign>0 else (dy,-dx)
        tool = plane(at,end,normal)
        reach = 30*length/m
        # At the acute rear scarf allow for the full depth of the cut
        # projected toward the outside, as well as the 12 mm border.
        start = 30 if m == 100 else 18
        land = (rect(start,length-17,15,44) if knee
                else clipped(start,length-17,15,44,7))
        recess(tool, 0, 4, land, 1.5, .5)
        recess(tool, 0, 4, [(start,85),(length-17,85),(length-17,163),
                             (reach+15,163),(start,132)], 1.5, .5)
    inside = plane(c,d,(-nx,-ny))
    span = hypot(c[0]-d[0],c[1]-d[1])
    if knee:
        recess(inside, 0, 9, clipped(45,span-45,49,124,20))
    else:
        for l,h in [(38,span/2-22),(span/2+22,span-38)]:
            recess(inside, 0, 8, clipped(l,h,48,118,16))
    return plane(a,b,(nx,ny))


def front_segment(obj):
    face = collar((-750,900),(750,900),(-550,700),(550,700),
                  (200,200), [750], [(350,100),(1150,100)], 127)
    # Four downward-facing louvres, with roots sunk in the back wall.
    # The full-width step returns at 72. Leave 7 mm to the lower lip.
    recess(face, 0, 15, rounded(rect(543,957,82,150),13), 3, 1)
    for h in (83,100,117,134):
        r.join(o, prism(lambda z,v,u: face(u,z,v), 558,942,
                        [(h,2),(h+8,2),(h+14,17),(h+5,17)]))
    for s in (-1,1):
        def mirrored(line):
            pts = [(s*x,y) for x,y in line]
            return pts if s>0 else pts[::-1]
        recess('z',15620,-16, mirrored([(34,738),(514,738),(616,840),
                                         (600,849),(34,849),(23,838),(23,749)]))
        recess(face,0,12,clipped(750+(253 if s>0 else -620),
                                  750+(620 if s>0 else -253),89,132,15))


def rear_segment(obj):
    face = collar((-750,-800),(750,-800),(-550,-700),(550,-700),
                  (100,100), [750], [(350,50),(1150,50)], 115)
    for l,h in [(97,498),(535,965),(1002,1403)]:
        recess(face,0,10,rounded(rect(l,h,86,136),18))
    # A shallow longitudinal core print breaks the thin top rail.
    recess('z',15620,-11, rounded(rect(-533,533,-751,-720),12))


def side_segment(obj):
    face = collar((1050,-500),(1050,600),(800,-450),(800,450),
                  (rear_mitre,250), [400,700], [(250,140),(550,140),(850,140)], 129,
                  bends=[((1050,-500),-1,turn)])
    for l,h in [(42,527),(573,1058)]:
        recess(face,0,16,rounded(rect(l,h,87,136),18))
    recess('z',15620,-18,rounded([(840,-405),(989,-435),(989,514),(840,424)],26))


def front_knee(obj):
    q = sqrt(2)
    collar((750,900),(1050,600),(550,700),(800,450),(200,250),
           [233], [(230/q,130/q),(450/q,150/q)], 119, True,
           [((750,900),-turn,-1),((1050,600),-1,-turn)])
    recess('z',15620,-22,rounded([(635,699),(803,523),(925,610)],26,7))


def rear_knee(obj):
    q = sqrt(2)
    collar((750,-800),(1050,-500),(550,-700),(800,-450),(100,rear_mitre),
           [223], [(180/q,120/q),(450/q,150/q)], 114, True,
           [((750,-800),-turn,1)])
    recess('z',15620,-22,rounded([(648,-694),(776,-693),(933,-535)],18,7))


shape('932-A', front_segment)
shape('932-B', rear_segment)
shape(992, side_segment)
shape(993, front_knee)
shape(994, rear_knee)


# Roof. z on the *outer* surface falls 80 over 460, starting at x=1120.
def roof_z(x):
    return 15440-max(0,x-1120)*80/460


def port(y):
    # Sweep the weld toe over the fold too. Trim the two planar caps with
    # the actual roof planes so the bore opens onto a level-width rim.
    def follow(x, t, h):
        return (x,t,roof_z(x)+h if abs(h)<30 else 15440+h)
    ring = loft(follow, [(-60,circle(1150,y,134.5,48)),
                         (0,circle(1150,y,134.5,48)),
                         (3.5,circle(1150,y,130.5,48)),
                         (35,circle(1150,y,130.5,48))])
    def skin(h):
        return [(x,roof_z(x)+h) for x in (975,1120,1325)]
    for h,z in [(-8,15360),(6,15500)]:
        boolean(ring, [prism('y', y-170,y+170,skin(h)+[(1325,z),(975,z)])],
                'DIFFERENCE')
    if y > 0:
        # The mitre of 993 runs across the port. End the weld 3 mm
        # short of its x+y=1650 face, including at the tip of 992.
        boolean(ring, [prism('z',15350,15520,[(900,400),(1253,400),(900,753)])],
                'DIFFERENCE')
    r.join(o,ring)

    def machined(p,n):
        d = hypot(p.x-1150,p.y-y)
        return (d<120 and abs(n.z)<.05 and (p.x-1150)*n.x+(p.y-y)*n.y < -110
                or d<132 and n.z>.96 and p.z-roof_z(p.x)>5.8)
    return machined


def roof(front):
    s = 1 if front else -1
    seam = 51.5 if front else 48.5
    eave = 1100 if front else -1000
    knee = eave-s*150
    post = s*650
    bevel(4.8, lambda p,d: p.x>1579 or abs(p.y-eave)<.2 or p.z<15201)
    # The upper fold runs right through the two plates. It dies out at
    # the welded port, leaving the screw and dowel row on a full flat.
    for a,b in [(seam-s*5,post-s*146),(post+s*146,knee)]:
        strip('y',a,b,15440,-5,1106)
    strip(lambda y,z,x: (x,y,z),-5,1106,15440,-5,knee-s*14)

    # A broad recessed outboard field with a turned-down return.
    def slope(x,y,h):
        return (x,y,roof_z(x)+h)
    l,h = sorted((seam+s*32,eave-s*129))
    recess(slope,0,-4,clipped(1330,1548,l,h,38),2.8,.4)
    # Edge rebate at the split, on the free side of the clamp ring.
    def transverse(t,z,x):
        return x,seam+s*t,roof_z(x)+z
    # Use constant-X profiles on each side of the bend.
    for x,X in [(1060,1120),(1120,1586)]:
        lip = [(-4,14),(20,14),(20,0),(17,-3),(5,-3),(-4,-12)]
        r.cut(o,prism(transverse,x,X,lip))
    # Brake line immediately above the skirt hem, interrupted by the
    # plumbing slots in the front and the large rear cut-out.
    strip(lambda z,y,x: (x,y,z),-5,1560,eave,-5*s,15228)
    strip(lambda z,x,y: (x,y,z),seam-s*5,eave-s*25,1580,-5,15228)

    # Inside the beam (1460..1500) and the full 1462..1498 strip.
    # End before either cross member (980 front, -880 rear).
    hat = [(1392,-4),(1397,-9),(1431,-9),(1436,-4),(1446,-4),
           (1446,2),(1382,2),(1382,-4)]
    def under(x,h,y):
        return x,y,15343.2+(1560-x)*80/460+h
    r.join(o,prism(under,seam+s*39,knee,hat))
    for y in (s*560,s*740):
        # Two legs of a pressed gusset. 8 out from the rib, 8.5 down
        # from the slope. Maximum at the diagonal heel is 9.25.
        g = [(1372,-65),(1378,-65),(1383,-60),(1383,-10),
             (1385,-8.5),(1394,-8.5),(1394,3),(1372,3)]
        r.join(o,prism(under,y-7,y+7,g))
    # 921 ends at x=545. Stay 20 past that and 7 short of 922/923.
    def underside(y,h,x):
        return x,y,15420-(y-(knee-5*s))*s*72/135+h
    bar = [(knee+s*t,z) for t,z in
           [(3,2),(3,-4),(7,-8),(19,-8),(23,-4),(23,2)]]
    r.join(o,prism(underside,565,1320,bar))
    # Inside fillet where the two skirts are welded at the outside corner.
    weld = [(1560+u,eave-s*(20-v)) for u,v in
            [(-5,1),(-4,0),(-2.5,-2.5),(0,-4),(1,-5),(1,1)]]
    r.join(o,prism('z',15208,15348,weld))
    return port(post)


def front_roof(obj):
    return roof(True)


def clean_rear_fold(bm):
    # At the junction of the two slopes (1120,-850) the Boolean left
    # an isolated quad and its reverse. They share three positions with
    # the real fold, so remove the valence-two island BEFORE welding.
    loose = {v for f in bm.faces if len(f.verts) == 4
             and all(len(p.link_edges) == 2 for p in f.verts)
             for v in f.verts}
    if loose:
        bmesh.ops.delete(bm,geom=list(loose),context='VERTS')
    # Two tiny edges at the port's weld toe and one on the seam lip.
    # All three are shorter than 0.00013 mm in the round-two mesh.
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1e-6)


def rear_roof(obj):
    return roof(False)


shape(930,front_roof)
shape(931,rear_roof)


# The backs. Work from the inner post (1040) on all three blanks.
# The top and bottom folds have blind M8 holes 9.5 from the edge on the
# rubber side: only the outside lip of these seams is stepped.
def back_seam(z, direction):
    lip = [(-6,-1510),(22,-1510),(22,-1500),(19,-1497),(5,-1497),(-6,-1486)]
    r.cut(o,prism('x',1020,2420,[(y,z+direction*t) for t,y in lip]))


def pad_field(line, lift=None, radius=24):
    # Sink the metal inside a continuous bearing frame. At the hoist
    # position keep the nut pad flush, including its splayed root.
    line = rounded(line,radius,6)
    die = loft('y',[(-1477,line),(-1480,line),(-1485,offset(line,-4))])
    if lift:
        x,z = lift
        boolean(die,[loft('y',[(y,circle(x,z,radius)) for y,radius in
                                [(-1475,44),(-1480,44),(-1487,52)]])],'DIFFERENCE')
    r.cut(o,die)


def rake(z):
    return 1800+(z-13600)*.207


def back_groove(axis, start, end, face, depth, centre, lean=0):
    # True width across the crease: two 8 mm slopes and an 8 mm bed.
    # The 5:8 slope puts both arrises above the sharp-edge threshold.
    scale = hypot(1,lean)
    strip(axis,start,end,face,depth,centre,24*scale,8*scale)


def upright_grooves(start, end):
    back_groove('z',start,end,-1500,5,1360)
    back_groove(lambda u,y,z: (rake(z)+u,y,z),start,end,-1500,5,0,.207)


def pressed_field(axis, face, depth, line):
    # One broad brake facet instead of a narrow lip and a drafted wall.
    # Both long boundaries of each facet are sharp in crease().
    flare = offset(line,12)
    r.cut(o,loft(axis,[(face-depth,flare),(face,flare),(face+depth,line)]))


def back_fields(z0,z1):
    upright_grooves(z0-10,z1+10)
    # The press follows the outer post above the knee. Below it the
    # inner shoulder runs straight down to the toe. The middle flat is
    # 360 across before projection, including at the widest end.
    l,h = z0+55,z1-55
    def edges(z):
        return max(1398,rake(z)-399),rake(z)-39
    a,b = edges(l)
    c,d = edges(h)
    pressed_field('y',-1500,4,rounded([(a,l),(b,l),(d,h),(c,h)],42,7))


def lower_skin(obj):
    bevel(4.8,lambda p,d: p.y < -1499 and p.x>1600 and abs(d.z)>.2)
    back_seam(13598.5,-1)
    back_fields(12600,13598.5)
    # Separate bearing frames for the two damping sheets. The solid
    # band at 13100 is the landing for the knee rib and its M8.
    pad_field(rect(1160,1460,12755,12998))
    pad_field([(1530,12755),(1656,12755),(1865,12998),(1530,12998)])
    pad_field(rect(1160,1520,13202,13495))
    pad_field([(1590,13202),(1942,13202),(2003,13495),(1590,13495)],
              (1655,13345))
    # Folded stop on the outside of the foot, clear of the blind taps.
    recess('y',-1500,4,clipped(1110,1310,12672,12712,12),2.5,.5)


def middle_skin(obj):
    bevel(4.8,lambda p,d: p.y < -1499 and p.x>2100 and abs(d.z)>.8)
    back_seam(13601.5,1)
    back_seam(14498.5,-1)
    back_fields(13601.5,14498.5)
    # Steadying grip. At the top the die runs down and in 19 mm. Leave
    # an uninterrupted 10 mm of metal behind the whole grip.
    r.cut(o,loft('y',[(y,rounded(rect(1870+i,2110-i,13736+i,13826-j),rad))
                       for y,i,j,rad in [(-1504,0,0,24),(-1500,0,0,24),
                                         (-1497,3,6,21),(-1490,5,19,19)]]))
    pad_field(rect(1170,1450,13714,14001))
    pad_field(rect(1536,1800,13714,14001))
    pad_field(rect(1170,1450,14084,14390))
    pad_field(rect(1536,1812,14084,14390),(1674,14157))
    pad_field([(1896,13902),(2106,13902),(2207,14390),(1896,14390)])


def fold_plane(y,z,dy,dz):
    length = hypot(dy,dz)
    a,b = dy/length,dz/length
    return lambda x,t,h: (x, y+a*t-b*h, z+b*t+a*h)


def long_groove(frame, x, start, end, width=10):
    strip(lambda u,h,t: frame(u,t,h), start,end,0,-5,x,width)


def upper_skin(obj):
    # Tangent setback of a 25 mm outside bend, with three round facets.
    bend = atan2(140,213.9)
    def roll(bm):
        edges = [e for e in bm.edges if all(abs((v.co+origin).y*1000+1500)<.2
                 and abs((v.co+origin).z*1000-14586.1)<.3 for v in e.verts)]
        if edges:
            bmesh.ops.bevel(bm,geom=edges,offset=.025*tan(bend/2),
                            segments=3,affect='EDGES',profile=.5,clamp_overlap=True)
    edit(o.data,roll)
    back_seam(14501.5,1)
    face = fold_plane(-1360,14800,140,213.9)
    # At the rolled intersection the two grooves overlap by the bend
    # allowance. The high tab continues the inner field to the crown.
    upright_grooves(14495,14586.2)
    back_groove(lambda u,h,t: face(u,t,h),-257,424,0,-5,1360)
    # Continue the second crease at its true height through the bend.
    # The outside return at t=0 stops in this crease.
    rise = 213.9/hypot(140,213.9)
    back_groove(lambda u,h,t: face(rake(14800+rise*t)+u,t,h),-257,316,0,-5,0,.207*rise)
    back_groove(lambda t,h,x: face(x,t,h),rake(14800),2415,0,-5,0)
    # Narrow the raised margins into the crown. Across the pressed
    # floor the clear width is 272, between two 12 mm brake facets.
    pressed_field(face,0,-4,rounded([(1567,-218),(1839,-218),
                                     (1897,232),(1625,232)],34,7))
    recess(face,0,-4,clipped(1083,1114,-210,364,11),2.8,.4)
    for l,h in [(1392,2061),(2133,2216)]:
        recess(face,0,-3.5,clipped(l,h,263,284,7),2.5,.35)
    # Press the channels into the inside face. Nothing projects behind
    # the blank into the crown's +Y approach, at any point on its travel.
    for x,X,t in [(1124,2265,5),(1124,2140,229)]:
        recess(face,-20,4,clipped(x,X,t-26,t+26,14),3,.4)
    # Seat around the two top screws, between the channels.
    for l,h in [(1170,1390),(1520,1980),(2110,2230)]:
        recess(face,-20,4,rounded(rect(l,h,68,188),23),3,.4)
    recess(face,-20,4,rounded(rect(1430,2200,-190,-58),32),3,.4)


shape(939,lower_skin)
shape(940,middle_skin)
shape(941,upper_skin)


# Nose in two developments, taking the change of pitch as station zero.
def nose(obj):
    angle = atan2(530,720)-atan2(130,200)
    def roll(bm):
        edges = [e for e in bm.edges if all(abs((v.co+origin).y*1000-1900)<.2
                 and abs((v.co+origin).z*1000-14800)<.2 for v in e.verts)]
        if edges:
            bmesh.ops.bevel(bm,geom=edges,offset=.030*tan(angle/2),segments=2,
                            affect='EDGES',profile=.5,clamp_overlap=True)
    edit(o.data,roll)
    main = fold_plane(1900,14800,720,-530)
    toe = fold_plane(1900,14800,200,-130)
    # Each longitudinal break goes right over the change in pitch.
    for x in (-186,186):
        long_groove(main,x,-940,2)
        long_groove(toe,x,-2,250)
    recess(main,0,-4,rounded(rect(-162,162,-850,-34),38),3,.35)
    # Break the outside of the long edges only. The seat for the side
    # triangles and the screw line 18 mm inboard are on the reverse.
    for side in (-1,1):
        for plane0,lo,hi in [(main,-930,2),(toe,-2,251)]:
            r.cut(o,prism(lambda x,h,t: plane0(side*x,t,h),lo,hi,
                          [(556,9),(580,9),(580,-15),(565,0)]))
        # Inner weld bars, tapered toes, outside the nose stiffener.
        x = side*470
        bar = [(x-27,-18),(x-27,-23),(x-23,-27),
               (x+23,-27),(x+27,-23),(x+27,-18)]
        r.join(o,prism(lambda u,h,t: main(u,t,h),-804,-100,bar))
        l,h = sorted((side*62,side*388))
        recess(main,-20,4,rounded(rect(l,h,-806,-494),35),3,.4)
        recess(main,-20,4,rounded(rect(l,h,-406,-64),35),3,.4)
    # Forged pad welded between the two inner channels.
    r.join(o,loft(main,[(h,circle(0,-451,rad,32)) for h,rad in
                        [(-18,53),(-23,53),(-28,47)]]))
    # Turn back the lower lip. The edge line stays parallel to the fold.
    lip = [(211,7),(249,7),(249,-12),(230,-3),(214,-3),(211,0)]
    r.cut(o,prism(lambda t,h,x: toe(x,t,h),-580,580,lip))


def nose_back(obj):
    bevel(4, lambda p,d: p.z<14701)
    # Press toward the nose. A sloping flare carries each flange back
    # into the sheet. Cut the windows through the two together.
    for a,b in [(-501,-68),(68,501)]:
        for z,Z in [(14765,14972),(15104,15195)]:
            outline = clipped(a,b,z,Z,24)
            r.join(o,loft('y',[(1157,offset(outline,23)),(1167,offset(outline,14))]))
            r.cut(o,loft('y',[(1135,offset(outline,3)),(1140,offset(outline,3)),
                              (1143,outline),(1164,outline),(1167,offset(outline,3)),
                              (1171,offset(outline,3))]))
    cross = [(-24,14752),(24,14752),(24,14990),(46,15012),(317,15012),
             (335,15030),(335,15046),(317,15064),(46,15064),(24,15086),
             (24,15294),(-24,15294),(-24,15086),(-46,15064),(-317,15064),
             (-335,15046),(-335,15030),(-317,15012),(-46,15012),(-24,14990)]
    r.join(o,loft('y',[(1158,cross),(1168,offset(cross,-7))]))
    # Negative impression, and machined flats left proud round the four
    # upper spacers and the two buffers. Preserve the whole edge weld.
    recess('y',1140,6,offset(cross,-6),3,1)
    for l,h in [(-540,-496),(-404,-246),(-154,-55),(55,154),(246,404),(496,540)]:
        recess('y',1140,4,clipped(l,h,15227,15294,12),2.5,.4)
    for l,h in [(-535,-451),(451,535)]:
        recess('y',1140,4,clipped(l,h,15004,15073,16),2.5,.4)


shape('933-D',nose)
shape('933-A',nose_back)


def hook(obj):
    bevel(4)
    # Low forged rib following both faces. The diagonal across the root
    # runs from (8,11) to (11,8) off the leg and underside, max 9.5.
    r.join(o,loft('x',[(x,[(-1406,14536+i),(-1395,14536+i),
                           (-1395,14609),(-1392,14612),(-1321-i,14612),
                           (-1321-i,14623),(-1406,14623)])
                       for x,i in [(1209,6),(1214,0),(1236,0),(1241,6)]]))
    # Mill the span below the two top pads. Their ends and the shoulders
    # bounding them are actual mesh edges for the ground finish.
    r.cut(o,prism('x',1080,1370,[(-1296,14706),(-875,14706),(-875,14700),
                                 (-883,14692),(-1288,14692),(-1296,14700)]))
    recess('z',14692,-12,clipped(1142,1308,-1255,-917,29),4,2)
    # Preserve a broad rail each side on the beam, and the complete
    # 250 x 60 bearing face above the catch.
    recess('z',14620,9,clipped(1146,1304,-1283,-897,21),3,1)
    for x,depth in [(1100,25),(1350,-25)]:
        recess('x',x,depth,clipped(-1313,-864,14642,14674,13),4,2)
    # The two cheeks of the drop leg flank a shallow forging flute.
    recess('y',-1436,9,clipped(1195,1255,14461,14619,17),3,1)
    for a,b in [(1125,1190),(1260,1325)]:
        recess('y',-1403,-8,clipped(a,b,14542,14601,14),3,1)

    def lands(p,n):
        if n.z>.999 and abs(p.z-14700)<.05:
            return p.y < -1295 or p.y > -876
        # Ground annular seats at the bottom of each counterbore.
        if abs(p.x-1225)>82:
            return False
        return ((n.z>.999 and abs(p.z-14688)<.05 and abs(p.y+830)<11)
                or (n.z<-.999 and abs(p.z-14632)<.05 and abs(p.y+1345)<11)
                or (n.y>.999 and abs(p.y+1415)<.05 and abs(p.z-14500)<11))
    return lands


def catch(obj):
    # The channel grips the parallel shank from 14592 upwards. Keep a
    # plain band above the oil groove and taper all four faces below it.
    def rim(inset):
        return clipped(1100+inset,1350-inset,-860+inset,-800-inset,3.5)
    profile = [(14540,12),(14580,0),(14582,0),(14583,3),(14586,3),
               (14587,0),(14618,0),(14620,2)]
    r.swap(o,loft('z',[(z,rim(i)) for z,i in profile]))
    recess('z',14620,-5,rounded(rect(1190,1260,-846,-814),13),2,.5)
    recess('z',14540,6,rounded(rect(1197,1253,-840,-820),8),2,.5)


def clamp(obj):
    # Preserve the quarter cut-away of the front pin. The rear bend
    # can carry a full internal fillet. The pin at 780,-650 is clear.
    bevel(4)
    arc = [(778+22*cos(i*pi/12),-698+22*sin(i*pi/12)) for i in range(-6,1)]
    r.join(o,prism('z',15391,15413,[(803,-723), (778,-723)] + arc + [(803,-698)]))
    # Paired milling passes. The narrow ends keep a double shoulder
    # at the centre split. All screw mouths are on the original planes.
    for face,sign in [(15387,1),(15417,-1)]:
        for y,Y in [(-785,-715),(715,885)]:
            r.cut(o,prism('y',y,Y,[(4,face-sign*6),(68,face-sign*6),
                                    (68,face),(62,face+sign*6),(4,face+sign*6)]))
        for y,Y in [(-768,-732),(735,865)]:
            for a,b in [(91,366),(434,766)]:
                r.cut(o,loft('z',[(face-sign*3,clipped(a,b,y,Y,13)),
                                   (face+sign*3,clipped(a+3,b-3,y+3,Y-3,12))]))
        # Leave a transverse land at each hole. The ends of the cuts
        # splay round the pin rows, like the returns on the two arms.
        for y,Y in [(-754,-536),(-464,-286),(-214,14),(86,314),(386,564),(636,852)]:
            l = 839 if y>600 else 818
            line = clipped(l,1002,y,Y,27)
            r.cut(o,loft('z',[(face-sign*3,line),(face+sign*3,offset(line,-4))]))


shape(938,hook)
shape(943,catch)
shape(929,clamp)

r.finish(budgets=budgets)
