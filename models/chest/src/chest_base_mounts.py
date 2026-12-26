"""Base castings, leg fittings and cockpit mount. Dimensions in millimetres."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from math import sin, cos, pi, atan2, tan, acos

r = Run('chest_base_mounts')
r.as_drawn(308, 'a hardened slide: its flats are its work')
r.as_drawn(310, 'a red sleeve that shows whether the latch is shut')


r.relieve(110,113,115,118,131,132,309, 304, 314)
for n in (106,107): r.plain(n,'its sole stands on the lift','-Z')
r.plain(301,'its sole is ground, it beds on the deck','-Z')


def begin(number):
    global o, origin
    key = 'CH-' + str(number)
    o = r[key]
    origin = Vector(r.parts[key].at)
    r.body(o)


def position(v):
    return (v.co + origin) * 1000


def work(mesh, action):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    action(bm)
    bm.normal_update()
    bm.to_mesh(mesh)
    mesh.update()
    bm.free()


def bevel(size, select=lambda p, d: True, segments=1, mesh=None, limit=True):
    def edges(bm):
        bmesh.ops.dissolve_limit(bm, angle_limit=.0002, verts=list(bm.verts),
                                 edges=list(bm.edges))
        chosen = []
        for edge in bm.edges:
            a, b = map(position, edge.verts)
            if edge.calc_face_angle(0) > .55 and select((a+b)/2, (a-b).normalized()):
                chosen.append(edge)
        if chosen:
            bmesh.ops.bevel(bm, geom=chosen, offset=size/1000, segments=segments,
                            affect='EDGES', clamp_overlap=limit, profile=.5)
    work(o.data if mesh is None else mesh, edges)


def loft(axis, sections):
    # Closed parallel sections, including drafted walls and the lip of a pocket.
    verts, faces = [], []
    n = len(sections[0][1])
    for w, ring in sections:
        assert len(ring) == n
        j = len(verts)
        for a, b in ring:
            xyz = [a,b]
            xyz.insert('xyz'.index(axis), w)
            verts.append(r.local(o, tuple(x/1000 for x in xyz)))
        if j:
            for i in range(n):
                h = (i+1) % n
                faces.append((j-n+i, j-n+h, j+h, j+i))
    faces.extend([list(range(n)), list(range(j,j+n))])
    m = bpy.data.meshes.new('die')
    m.from_pydata(verts, [], faces)
    work(m, lambda bm: bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)))
    return m


def prism(axis, a, b, line):
    return loft(axis, [(a,line), (b,line)])


def rect(x, X, y, Y):
    return [(x,y), (X,y), (X,Y), (x,Y)]


def rounded(line, radius, steps=3):
    result = []
    for i, p in enumerate(line):
        c = Vector(p)
        a = (Vector(line[i-1])-c).normalized()
        b = (Vector(line[(i+1)%len(line)])-c).normalized()
        half = acos(max(-1,min(1,a.dot(b)))) / 2
        rad = radius[i] if isinstance(radius, tuple) else radius
        if not rad:
            result.append(p)
            continue
        centre = c + (a+b).normalized()*rad/sin(half)
        start = c + a*rad/tan(half) - centre
        angle = atan2(start.y, start.x)
        turn = (pi-2*half)*(1 if b.cross(a)>0 else -1)
        for t in range(steps+1):
            f = angle + turn*t/steps
            result.append((centre.x+rad*cos(f), centre.y+rad*sin(f)))
    return result


def recess(axis, face, depth, outline, radius=12, lip=3, steps=3):
    # The cutter flares at the mouth, leaving a single light-catching facet.
    sign = 1 if depth > 0 else -1
    line = rounded(outline, radius, steps)
    def expand(amount):
        result = []
        for i,p in enumerate(line):
            c = Vector(p)
            a = (c-Vector(line[i-1])).normalized()
            b = (Vector(line[(i+1)%len(line)])-c).normalized()
            result.append(c + Vector((a.y+b.y, -a.x-b.x))*amount/(1+a.dot(b)))
        return result
    flare = expand(lip)
    r.cut(o, loft(axis, [(face-sign*5,flare), (face,flare),
                         (face+sign*lip,line), (face+depth,expand(-lip*.38))]))


def ring(x,X,y,Y,clip,inset=0,ends=None):
    # A rectangle with cut corners, drawn in by the inset, and by another one at its two ends in y.
    c = clip-inset*.586
    ends = inset if ends is None else ends
    x,X,y,Y = x+inset,X-inset,y+ends,Y-ends
    return [(x+c,y),(X-c,y),(X,y+c),(X,Y-c),(X-c,Y),(x+c,Y),(x,Y-c),(x,y+c)]


def pocket(axis, face, depth, outline, keep=(), radius=12, steps=3):
    # A framed pocket with a slanted lip. Bosses named in keep are left standing in it.
    sign = 1 if depth > 0 else -1
    line = rounded(outline, radius, steps)
    def inset(a):
        middle = [sum(c)/len(line) for c in zip(*line)]
        half = [max(abs(p[i]-middle[i]) for p in line) for i in (0,1)]
        return [tuple(m+(v-m)*(1-a/h) for v,m,h in zip(p,middle,half)) for p in line]
    die = loft(axis,[(face-sign*2,inset(-2.5)),(face,inset(-2.5)),(face+sign*3,line),(face+depth,inset(1.5))])
    for boss in keep:
        grown = lambda a: [(x+a*(x>cx or -1),y+a*(y>cy or -1)) for x,y in boss
                           for cx,cy in [(sum(p[0] for p in boss)/len(boss),sum(p[1] for p in boss)/len(boss))]]
        boolean(die,[loft(axis,[(face-sign*4,boss),(face,boss),(face+depth+sign,grown(2.5))])],'DIFFERENCE')
    r.cut(o,die)


def steel(test):
    r.paint(o, 'K.Steel', lambda p,n: test(Vector(p)*1000, Vector(n)))


def arm():
    begin(118)
    bevel(3, lambda p,d: abs(d.y)<.99 or p.x<685 or p.x>1190)
    # Two 18 mm recesses leave a 14 mm web. Full-height lands carry the
    # vertical counterbores. The rear face also beds against the leg.
    for face, depth in [(-325,18),(-275,-18)]:
        recess('y',face,depth,rect(709,858,12209,12341),16)
        recess('y',face,depth,rect(900,930,12209,12341),9,steps=2)
        if depth > 0:
            recess('y',face,depth,rect(971,1004,12209,12341),9,steps=2)
            recess('y',face,depth,[(1175,12265),(1261,12295),(1261,12360),(1175,12360)],12,steps=2)
            recess('y',face,10,rect(1028,1080,12256,12330),12,steps=2)
        else:
            # Scallop the web into the two bosses at the root.
            border = [(972,12209),(1017,12209),(1071,12228),
                      (1071,12254),(1081,12272),(1122,12283),
                      (1122,12302),(1081,12312),(1071,12330),
                      (1071,12359),(1038,12359),(1038,12341),(972,12341)]
            recess('y',face,depth,border,(13,12,9,12,12,7,7,12,12,8,7,7,12),steps=2)
            recess('y',face,depth,[(1175,12265),(1261,12295),
                                    (1261,12360),(1175,12360)],12)
    r.holes(o)
    steel(lambda p,n: n.z>.999 and any(abs(p.z-h)<.1 for h in (12220,12360,12380,12390)))


arm()

def foot(rear):
    begin(107 if rear else 106)
    s = -1 if rear else 1
    # Run the heel bevel along the rails, stopping at the T on the rear foot.
    # The inboard edge beds against the deck. Break it only to contact tolerance.
    r.cut(o, prism('y',-590 if rear else 59,61 if rear else 881,
                   [(1166,11298),(1183,11298),(1183,11315)]))
    r.cut(o, prism('y',-752 if rear else 59,61 if rear else 1112,
                   [(998,11299),(1004,11299),(998,11305)]))
    bevel(3,lambda p,d: p.z>11379 and abs(d.z)<.01)
    # Shallow shoulders separate the machined lands from the cast rail.
    end = 587 if rear else 877
    r.cut(o,prism('x',1009,1190,[(s*y,z) for y,z in
            [(78,11385),(78,11380),(83,11375),(end-5,11375),(end,11380),(end,11385)]]))
    if rear:
        # Continue the rails into the broad foot of the column.
        r.cut(o,prism('y',-1110,-754,[(750,11376),(995,11376),(999,11380),
                                     (999,11385),(750,11385)]))
        recess('z',11376,-12,rect(785,975,-1075,-779),19)
        recess('x',1320,-12,rect(-1078,-822,11320,11360),13)
        for x,X in [(784,1038),(1062,1296)]:
            recess('y',-1100,12,rect(x,X,11320,11360),13)
    for a,b in [(105,329),(351,end-23)]:
        recess('z',11375,-12,rect(1022,1154,min(s*a,s*b),max(s*a,s*b)),17)
    # A waist on the exposed side only. Leave full-width lands at both
    # transverse bolts and a narrow frame above the heel bevel.
    bays = [(90,358),(422,573)] if rear else [(90,358),(422,668),(732,870)]
    for a,b in bays:
        r.cut(o,prism('z',11295,11388,[(x,s*y) for x,y in
              [(1184,a),(1180,a),(1173,a+22),(1173,b-22),(1180,b),(1184,b)]]))
        recess('x',1173,-12,rect(min(s*a,s*b)+33,max(s*a,s*b)-33,11325,11358),11)
    r.holes(o)
    steel(lambda p,n: n.z>.999 and abs(p.z-11380)<.1 and
          ((p.y < -580 and p.x>996) if rear else p.y>875))


foot(True)
foot(False)

def spine(head):
    begin(132 if head else 131)
    base, top = (12100,12700) if head else (11380,11740)
    if not head:
        # The shoulders taper into the web over the last 13 mm of each
        # flange. The dowel sits on the upper land, outside the tie bore.
        r.swap(o,loft('z',[(z,rounded(rect(1080+d,1320-d,-1100+d,-820-d),rad,6))
              for z,d,rad in [(base,3,4),(base+3,0,7),(base+29,0,7),
                    (base+32,3,10),(base+45,38,18),
                    # A full band at mid height: the core frame's clamp bar presses on its front, the hook rod grips behind its outer edge.
                    (base+92,38,18),(base+108,0,7),(base+232,0,7),(base+248,38,18),(top-45,38,18),
                    (top-32,3,10),(top-29,0,7),(top-3,0,7),(top,3,4)]]))
        r.join(o,loft('z',[(z,[(1280+rad*cos(a*pi/14),-960+rad*sin(a*pi/14)) for a in range(28)]) for z,rad in
                           [(top-4,10),(top+28,10),(top+30,8)]]))
        # Full-height barrel with drafted roots. The flattened back
        # between the shoulders carries the two vertical stiffeners.
        def barrel(d):
            return [(1200+(109+d)*cos(i*pi/24),-960+(84+d)*sin(i*pi/24))
                    for i in range(48)]
        r.join(o,loft('z',[(base+h,barrel(d)) for h,d in
                 [(28,5),(54,0),(306,0),(332,5)]]))
        for x in (1196,1255):
            r.join(o,loft('z',[(base+h,rounded(rect(x-11-d,x+11+d,-1096-d,-1040),5,3))
                   for h,d in [(28,4),(56,0),(304,0),(332,4)]]))
        # The leg bears on a separate broad land to one side of the barrel; on the turned copies the core frame's plate CH-323 does, out to x 1200.
        r.join(o,loft('z',[(base+h,rounded(rect(1080,1204,-893-d,-820),7,4))
                  for h,d in [(26,8),(60,0),(300,0),(334,8)]]))
        # The turned copies also bed against CH-111 on the rear.
        r.join(o,loft('z',[(base+h,rounded(rect(1080,1185,-1100,-1027+d),7,4))
                  for h,d in [(26,8),(60,0),(300,0),(334,8)]]))
        recess('y',-1100,6,rect(1150,1250,base+135,base+205),16,3,4)
        recess('y',-820,-14,rect(1099,1166,base+57,top-57),16,3,4)
        r.holes(o)
        steel(lambda p,n: abs(n.z)>.999 and min(abs(p.z-base),abs(p.z-top))<.1)
        return
    # The machined ends have a short register and a chamfer into each post.
    bevel(3,lambda p,d: p.z<top+1 and (p.x<1250 or p.x>1319 or abs(p.y+960)>135))
    for face,depth in [(-1100,12),(-820,-12)]:
        recess('y',face,depth,rect(1221 if face<-1000 else 1215,1288 if face<-1000 else 1294,base+27,base+333 if not head else 12364),18)
        if head:
            recess('y',face,depth,rect(1120,1176,12603,12673),12)
        # The middle of the seat on the leg is sunk too: the posts bear on the lands.
        pocket('y',face,depth,rect(1124 if face<-1000 else 1118,1176 if face<-1000 else 1182,base+42,12349 if head else top-42),(),18)       # in front the core frame's clamp bar bears on what is left
        if head:
            pocket('y',face,depth,rect(1160,1290,12432,12576),(),18)
    if not head:
        for face,depth in [(1080,12),(1320,-12)]:
            for y in (-1074,-950):
                recess('x',face,depth,rect(y,y+104,base+27,top-27),17)
    else:
        recess('x',1320,-12,rect(-1074,-846,12127,12257),17)
        for y in (-1074,-950):
            recess('x',1320,-12,rect(y,y+104,12423,12673),17)
        for y in (-1074,-892):
            recess('x',1320,-12,rect(y,y+46,12278,12402),12)
        for y in (-1074,-950):
            recess('x',1080,12,rect(y,y+104,12127,12369),17)
        pocket('x',1080,10,rect(-1062,-884,12578,12672),(),17)
    # A three-millimetre register at each free end of the casting.
    for x,s in [(1080,1),(1320,-1)]:
        for z,d in [(base,1),(top,-1)]:
            if head and s>0 and d<0:
                continue
            r.cut(o,prism('y',-1102,-818,[(x+s*a,z+d*b) for a,b in
                  [(-2,-1),(4,-1),(3,0),(3,8),(0,11),(-2,11)]]))
    r.holes(o)
    steel(lambda p,n: (n.z>.999 and abs(p.z-top)<.1) or
                      (n.z<-.999 and abs(p.z-base)<.1))


spine(False)
spine(True)

def lead_in(y, z, direction):
    # Keep the 10 mm axial lead shallow on the faces sliding in the leg post.
    for axis, low, high, a, b in [('x',y,1090,1030,1170),('y',1040,1160,900,1100)]:
        for side,s in [(low,1),(high,-1)]:
            r.cut(o,prism(axis,a,b,[(side-2*s,z-10*direction),(side,z-10*direction),
                                     (side+.45*s,z-2.5*direction),
                                     (side+3.95*s,z+direction),(side-2*s,z+direction)]))


def shoe():
    begin(110)
    # A forged pad: its long sides fall away from a ridge at half height; the ends are flat, the spine stands against them.
    pad = loft('z',[(z,ring(1020,1180,890,1110,5.2,i,k)) for z,i,k in
                    [(11380,4.6,4.4),(11384.4,3,0),(11393,0,0),(11407,0,0),(11415.6,3,0),(11420,4.6,4.4)]])
    blade = loft('z',[(z,ring(1040,1160,945,1090,5,i)) for z,i in
                      [(11418,0),(11595,0),(11600,4.8)]])
    spigot = r.solid('rod',(1.1,1,11.350),(0,0,1),.040,.030,on=o)
    r.swap(o,pad)
    r.join(o,blade,spigot)
    r.cut(o,prism('z',11340,11356,rect(1060,1140,960,1040)))
    bevel(1.5,lambda p,d: p.z<11357)
    # The blade is an I both ways, like a connecting rod: rim, web, and a boss round the wedge slot.
    for face,depth in [(1040,11),(1160,-11)]:
        pocket('x',face,depth,rect(962,1073,11437,11583),
               [ring(987,1033,11477,11538,10)],14)
    pocket('y',1090,-12,rect(1057,1143,11437,11583),(),14)
    pocket('y',945,26,rect(1057,1143,11437,11583),(),14)
    pocket('z',11600,-30,rect(1067,1133,986,1061),(),12)
    r.holes(o)


def leg_head():
    begin(113)
    seat = loft('z',[(z,ring(1020,1280,890,1110,5.6,i,k)) for z,i,k in
                     [(12370,4.6,4.4),(12374.4,3,0),(12383,0,0),(12445.6,0,0),(12450,4.4,4.4)]])
    plug = loft('z',[(z,ring(1040,1160,910,1090,5,i)) for z,i in
                     [(12200,4.8),(12205,0),(12372,0)]])
    r.swap(o,seat)
    r.join(o,plug)
    # The nose is a haunch: a web that runs out between two cheeks and a rib, all three down to the plug.
    haunch = loft('y',[(y,[(1186,12362),(1290,12362),(1290,12412),(1278,12409),(1186,12377)]) for y in (916,1084)])
    boolean(haunch,[loft('x',[(1180,rect(988,1012,12350,12430)),(1290,rect(992,1008,12350,12430))])],'DIFFERENCE')
    r.cut(o,haunch)
    pocket('z',12450,-10,rect(1186,1262,910,1090),(),14)
    # Flutes between the lands: corner posts, and a spine down each side for the cross holes.
    z,Z = 12217,12353
    for face,depth in [(910,11),(1090,-11)]:
        for x,X in [(1053,1078.5),(1121.5,1147)]:
            pocket('y',face,depth,rect(x,X,z,Z),(),10)
    for y,Y in [(923,948),(1052,1077)]:
        pocket('x',1160,-9,rect(y,Y,z,Z),(),10)
        pocket('x',1040,9,rect(y,Y,z,Z),(),10)
    r.holes(o)


def bracket():
    begin(115)
    bevel(4)
    # An I-section lug. Its crown dips between the two rails; its foot keeps the counterbore covered.
    r.cut(o,prism('y',820,880,[(1124,12492),(1127,12487),(1137,12478),(1163,12478),(1173,12487),(1176,12492)]))
    recess('y',830,13,[(1054,12404),(1094,12404),(1094,12417),
            (1107,12436),(1133,12436),(1146,12417),(1146,12404),
            (1246,12404),(1246,12476),(1181,12476),(1168,12466),(1132,12466),(1119,12476),(1054,12476)],
           (8,7,10,11,11,10,7,9,9,5,5,5,5,9),2)
    for x,X in [(1057,1101),(1139,1243)]:
        pocket('y',890,-11,rect(x,X,12406,12474),(),11,2)
    r.holes(o)


shoe()
leg_head()
bracket()

def split_returns():
    # Triangulate the small return faces where a rounded cutter runs out.
    def split(bm):
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3
                                       and f.calc_area()<.00018])
    work(o.data,split)


def mount_base():
    begin(301)
    def circle(x,y,radius,n=32):
        return [(x+radius*cos(i*2*pi/n),y+radius*sin(i*2*pi/n)) for i in range(n)]
    # Draw each edge in between two 16 mm lobes.
    def at(a,u,v):
        return (820+u*cos(a)-v*sin(a),-300+u*sin(a)+v*cos(a))
    def outline(depth,rad):
        edge = []
        for j in range(4):
            a = j*pi/2
            draw = min(depth,10) if j%2 else depth
            edge.extend(at(a,u,v) for u,v in [(80,-80+rad),(80-draw,-42),
                                               (80-draw,42)])
            edge.extend(at(a,80-rad+rad*cos(i*pi/10),80-rad+rad*sin(i*pi/10))
                        for i in range(5))
        return edge
    # Taper to a full-width sole. Two diagonal dams separate the
    # counterbored lands from the low fields out at the lobes.
    r.swap(o,loft('z',[(12400,outline(2.8,9)),(12407,outline(12,16))]))
    work(o.data,lambda bm: bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)==4]))
    r.join(o,prism('z',12406,12430,circle(820,-300,20,24)))
    # The collar blends into the two washer pads and the blind drill pads.
    line = []
    for j in range(4):
        a = j*pi/2
        t,w = (67,9) if j%2==0 else (69.8,13)
        line.extend(at(a,u,v) for u,v in [(42,-w),(t-4,-w),(t,-w+4),
                                           (t,w-4),(t-4,w),(42,w)])
        line.extend(at(a,45.4*cos(i*pi/16),45.4*sin(i*pi/16)) for i in range(2,7))
    r.join(o,prism('z',12406,12410,line))
    for j in range(4):
        a = (j+.5)*pi/2
        def section(u,v,h):
            return [at(a,x,y) for x,y in rect(u,v,-h,h)]
        # From nine high at the collar down to a blunt end, three high, on the lobe.
        r.join(o,loft('z',[(12406,section(44.8,98,3.6)),(12410,section(45,96.8,3.2)),(12416,section(45.5,49,2.9))]))
    for a in (0,pi):
        r.join(o,prism('z',12406,12415,[at(a,rad*cos(i*pi/12),rad*sin(i*pi/12))
                for rad,sign in [(53,1),(47,-1)] for i in range(-4*sign,5*sign,sign)]))
    r.holes(o)


def blank(x0,x1,z0,z1,radii,edge,steps):
    # Profile the blank before drilling so chamfers run around the corners.
    def profile(t):
        return rounded(rect(x0+t,x1-t,-362+t,-238-t),tuple(a-t for a in radii),steps)
    die = loft('z',[(z0,profile(edge)),(z0+edge,profile(0)),
                    (z1-edge,profile(0)),(z1,profile(edge))])
    bm = bmesh.new()
    bm.from_mesh(die)
    bm.to_mesh(o.data)
    bm.free()
    bpy.data.meshes.remove(die)


def round_at(x,y,radius,n=24):
    return [(x+radius*cos(i*2*pi/n),y+radius*sin(i*2*pi/n)) for i in range(n)]


def housing():
    begin(304)
    blank(742,888,12438,12490,(8,4,4,8),.6,4)
    for side,depth in [(-362,3.5),(-238,-3.5)]:
        for x,X in [(754,802),(838,876)]:
            r.cut(o,prism('y',side-depth,side+depth,rounded(rect(x,X,12445,12483),4,2)))
    r.cut(o,prism('x',740,746,rounded(rect(-349,-251,12446,12482),5,3)))
    r.cut(o,prism('x',887,890,rounded(rect(-340,-260,12444,12453),3,2)))
    # Below: the rubber's round seat stays, and a cross to the pins and the bolt notches; the corners are cored.
    for x,X in [(751,799),(841,879)]:
        for y,Y in [(-354,-312),(-288,-246)]:
            line = lambda d: rounded(rect(x+d,X-d,y+d,Y-d),6-d,2)
            die = loft('z',[(12437,line(-.3)),(12445,line(1.5))])
            boolean(die,[loft('z',[(12436,round_at(820,-300,43.2)),(12446,round_at(820,-300,45))])],'DIFFERENCE')
            r.cut(o,die)
    r.holes(o)


mount_base()
split_returns()
housing()
split_returns()

def slide():
    begin(308)
    bevel(2.5,lambda p,d: abs(d.z)>.99 and p.x>937,5)
    bevel(.6,lambda p,d: p.x<873 or p.x>875,limit=False)
    # A shallow radiused transverse wipe at the exposed end of the stem.
    r.cut(o,prism('y',-310,-290,[(906,12478),(906,12477),
             (907,12476.5),(910,12476.5),(911,12477),(911,12478)]))
    r.holes(o)
    bevel(.6,lambda p,d: abs(d.z)<.01 and (
          (785<p.x<842 and -339<p.y<-261 and (p.z>12478 or p.z<12470)) or
          (926<p.x<934 and abs(p.y+300)<3.1)),limit=False)


def jaw():
    begin(309)
    # Grind the hollow across the front, stopping short of the two ears.
    r.cut(o,prism('z',12481.6,12491,[(820+14*sin(i*pi/36),-301.5+14*cos(i*pi/36))
                                    for i in range(-8,9)]))
    r.cut(o,prism('x',804,836,[(-291,12482.42),(-283,12487.04),(-281,12491),(-291,12491)]))
    for x,d in [(805,1),(835,-1)]:
        r.cut(o,prism('z',12481,12487,[(x+u*d,v) for u,v in
              [(-1,-285),(0,-285),(1.2,-283),(1.2,-270),(0,-268),(-1,-268)]]))
    bevel(.45,lambda p,d: p.y>-267 and abs(d.z)>.9)
    # The stud and slide bear along the centre of the lower face.
    for x in (807.5,829):
        r.cut(o,prism('z',12478,12480.6,rect(x,x+3.5,-280,-267.8)))
    die = prism('z',12487.5,12491,rounded(rect(810,830,-280.5,-267.8),1.5,2))
    eye = [(820+5.7*cos(a*pi/12),-274+5.7*sin(a*pi/12)) for a in range(24)]
    boolean(die,[prism('z',12477,12492,eye)],'DIFFERENCE')
    r.cut(o,die)
    r.holes(o)


def sleeve():
    begin(310)
    bevel(1.8,lambda p,d: abs(d.x)>.99 and abs(p.y+300)>10,6)
    bevel(.65,lambda p,d: abs(d.x)>.99 and abs(abs(p.y+300)-7)<.01,4)


def handle():
    begin(313)
    # Forge the rim around the pin block. The two radii keep the knuckle
    # opening full size while the outer rail swells under the fingertips.
    r.cut(o,prism('z',12460,12490,rect(939,990,-350,-250)))
    bevel(1.6,lambda p,d: p.x<938,2)
    def rim(inner):
        levels = []
        for h,t in [(-6,3.5),(-5.53,1.75),(-4.25,.47),(-2.5,0),
                    (2.5,0),(4.25,.47),(5.53,1.75),(6,3.5)]:
            if inner:
                line = rounded(rect(946-t,972+t,-329-t,-271+t),7+t,4)
            else:
                line = rounded(rect(936+t,984-t,-339+t,-261-t),(16-t,19-t,19-t,16-t),4)
            levels.append((12474+h,line))
        if inner:
            levels = [(12466,levels[0][1])] + levels + [(12482,levels[-1][1])]
        return loft('z',levels)
    die = rim(False)
    r.join(o,die)
    r.cut(o,rim(True))
    r.holes(o)


def circle(x,y,radius,n=32):
    return [(x+radius*cos(i*2*pi/n),y+radius*sin(i*2*pi/n)) for i in range(n)]


def funnel():
    begin(314)
    blank(742,898,12490,12500,(8,8,8,8),.7,6)
    # Recess the shoulder to clear the ear sitting flush on the plate.
    r.cut(o,prism('z',12499.5,12502,circle(820,-300,34)))
    r.join(o,prism('z',12498,12500,circle(820,-300,31)))
    # Below it lies on lands only: rim, cone ring, corners, notches and four ribs; between them the plate is milled out.
    line = lambda d: rounded(rect(752.4+d,884-d,-351.6+d,-248.4-d),5-d,1)
    die = loft('z',[(12489,line(-.4)),(12493,line(1.2))])
    keep = [prism('z',12488,12494,circle(820,-300,36.6,28))]
    for x,y in [(758,-350),(758,-250),(882,-350),(882,-250)]:
        keep.append(prism('z',12488,12494,circle(x,y,13.6,16)))
        d = Vector((x-820,y+300)).normalized(); n = Vector((-d.y,d.x))*3.5
        keep.append(prism('z',12488,12494,[(820+d.x*u+n.x*v,-300+d.y*u+n.y*v) for u,v in rect(30,78,-1,1)]))
    for y in (-355,-245):
        keep.append(prism('z',12488,12494,circle(820,y,23.2,24)))
    boolean(die,keep,'DIFFERENCE')
    r.cut(o,die)
    r.holes(o)


for operation in (slide,jaw,sleeve,handle,funnel):
    operation()
    split_returns()


bpy.context.preferences.filepaths.save_version = 0
r.finish(budgets={'CH-118':2300,'CH-304':1720,'CH-314':1500})
