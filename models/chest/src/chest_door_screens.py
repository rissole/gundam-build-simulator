"""Door pressings, latch and suspension, and screen hardware. Robot mm."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, 'models/chest/src')
from chest import *
from math import cos, sin, pi, sqrt

r = Run('chest_door_screens')
r.relieve(622, 621, 612, 623, 628, 626, 631, 653, 654, 655, 671)
r.plain(621, 'its inside covers the latch work', '-Y')
r.plain(623, 'the board beds against the inner door sheet', '+Y')


def surface(o, points, faces):
    m = bpy.data.meshes.new('die')
    m.from_pydata([r.local(o, tuple(t / 1000 for t in p)) for p in points], [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    m.update()
    return m


def xyz(axis, w, p):
    i = 'xyz'.index(axis)
    return (*p[:i], w, *p[i:])


def loft(o, axis, rows, closed=False):
    n = len(rows[0][1])
    assert all(len(line) == n for w, line in rows)
    verts = [xyz(axis, w, p) for w, line in rows for p in line]
    faces = []
    for j in range(len(rows) if closed else len(rows)-1):
        a, b = j*n, ((j+1) % len(rows))*n
        for i in range(n):
            h = (i+1) % n
            faces.append((a+i, a+h, b+h, b+i))
    if not closed:
        faces.extend((tuple(range(n)), tuple(range(len(verts)-n, len(verts)))))
    return surface(o, verts, faces)


def prism(o, axis, a, b, line):
    return loft(o, axis, [(a, line), (b, line)])


def arc(u, v, radius, start, end, steps):
    return [(u+radius*cos(a), v+radius*sin(a))
            for i in range(steps+1) for a in [start+(end-start)*i/steps]]


def turn(o, axis, u, v, profile, n=24, closed=False):
    return loft(o, axis, [(w, arc(u, v, rad, 0, 2*pi, n)[:-1])
                          for w, rad in profile], closed)


def rect(a, b, c, d):
    return [(a,c), (b,c), (b,d), (a,d)]


def clipped(box, c, inset=0):
    a, b, z, Z = box
    a, b, z, Z = a+inset, b-inset, z+inset, Z-inset
    c -= (2-sqrt(2))*inset
    return [(a+c,z), (b-c,z), (b,z+c), (b,Z-c),
            (b-c,Z), (a+c,Z), (a,Z-c), (a,z+c)]


def rounded(box, radius, inset=0, steps=6):
    a, b, z, Z = box
    corners = rect(a+radius, b-radius, z+radius, Z-radius)
    return [p for i, (u,v) in enumerate(corners)
            for p in arc(u, v, radius-inset, pi*(1+i/2), pi*(1.5+i/2), steps)]


def plate(o, axis, a, b, box, corner, edge):
    return loft(o, axis, [(w, clipped(box, corner, i))
                          for w,i in [(a,edge), (a+edge,0), (b-edge,0), (b,edge)]])


def pocket(o, axis, face, depth, box, radius, lip=0, steps=6):
    s = 1 if depth > 0 else -1
    # Extend straight out beyond the lip so the mouth is the dimension given.
    rows = [(face-2*s,0)]
    if lip:
        rows.extend([(face,0), (face+lip*s,lip)])
    rows.append((face+depth,lip))
    r.cut(o, loft(o, axis, [(w,rounded(box,radius,i,steps)) for w,i in rows]))


def capsule(u, v, half, radius, vertical=False, steps=12):
    line = (arc(half,0,radius,-pi/2,pi/2,steps) +
            arc(-half,0,radius,pi/2,3*pi/2,steps))
    return [(u-y,v+x) if vertical else (u+x,v+y) for x,y in line]


def fold(o, axis, face, depth, u, v, half, radius, run, vertical, steps=12):
    # Concentric half circles keep the flank as steep at the end as
    # along the run. Carry the tool behind the tangent plane.
    rim = capsule(u,v,half,radius,vertical,steps)
    land = capsule(u,v,half,radius-run,vertical,steps)
    return loft(o,axis,[(face-(2 if depth>0 else -2),rim),
                        (face,rim),(face+depth,land)])


def crease(o, axis):
    # Separate the normals at both tangent breaks, including the
    # concave ones. Keep the mesh welded and the round ends smooth.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for edge in bm.edges:
        if len(edge.link_faces) == 2:
            a,b = sorted(abs(f.normal[axis]) for f in edge.link_faces)
            if b > .9999 and a < .95:
                edge.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def press(o, axis, face, depth, u, v, half, radius, vertical=True, crown=0):
    """Round-ended die. A narrow crown on the door, a V groove in the keys."""
    s = 1 if depth > 0 else -1
    rim = capsule(u,v,half,radius,vertical)
    points = [xyz(axis,face-2*s,p) for p in rim] + [xyz(axis,face,p) for p in rim]
    faces = [tuple(range(26))]
    for i in range(26):
        h = (i+1) % 26
        faces.append((i,h,h+26,i+26))
    if crown:
        top = [capsule(u,v,half,crown,vertical)[i] for i in (0,6,12,13,19,25)]
        ids = [0]*4+[1]*5+[2]*4+[3]*4+[4]*5+[5]*4
        faces.append(tuple(range(52,58)))
    else:
        top = [(u,v+x) if vertical else (u+x,v) for x in (half,-half)]
        ids = [0]*13 + [1]*13
    points.extend(xyz(axis,face+depth,p) for p in top)
    for i in range(26):
        h = (i+1) % 26
        q = (26+i,26+h,52+ids[h],52+ids[i])
        if ids[i] == ids[h]:
            faces.append(q[:3])
        else:
            faces.extend((q[:3], (q[0],q[2],q[3])))
    return surface(o,points,faces)


def drill(o, axis, a, b, u, v, rad):
    # Fixed 24 facets on the high hole-count parts.
    r.cut(o, turn(o,axis,u,v,[(a,rad),(b,rad)]))


def skin(o):
    # Design drills leave room for 52 vertices per bead on each side.
    # Carry the full width right up to the bearing face of each post.
    # Divide the metre-long narrow side and bevel strips into shorter
    # faces so the contact surface interpolates accurately at the edge.
    def border(inset):
        corners = clipped((-497,497,13230,14376),3,inset)
        outline = []
        for i,(x,z) in enumerate(corners):
            outline.append((x,z))
            if i in (2,6):
                end = corners[i+1][1]
                outline.extend((x,z+(end-z)*k/9) for k in range(1,9))
        return outline
    r.swap(o,loft(o,'y',[(1048,border(0)),(1051.65,border(0)),
                         (1052,border(.35))]))
    r.holes(o)
    # 4 mm vertical, 3.09 normal to a 7:8.5 shoulder. Peak 9.9.
    for width,lo,hi,pitch in [(425,13302,13866,155),(294,13974,14304,110)]:
        box = (-width,width,lo,hi)
        for face, op in [(1052,r.join),(1048,r.cut)]:
            edge = clipped(box,34)
            op(o, loft(o,'y',[(face-2,edge),(face,edge),
                               (face+7,clipped(box,34,8.5))]))
            for x in (-pitch,pitch):
                op(o,fold(o,'y',face+7,2.9,x,(lo+hi)/2,(hi-lo)/2-70,12.5,3.55,True))
    crease(o,1)


def cover(o):
    r.swap(o,plate(o,'y',1048,1077,(-497,497,12908,13229),2,.35))
    # The shaft shoulder is a guard around the rotating 48 mm boss.
    r.join(o,turn(o,'y',0,13080,[(1075,40),(1077,40),(1080,37),
                                 (1081,35),(1081,28),(1080,27),(1075,27)],32,True))
    for z, spans in [(12988.25,[(-425,425)]),
                     (13068.5,[(-425,-55),(55,425)]),
                     (13148.75,[(-425,425)])]:
        for a,b in spans:
            r.join(o,fold(o,'y',1077,3.5,(a+b)/2,z,(b-a)/2-13,13,4.25,False))
    # Clear even the design's full rectangular arm (starts at 1080).
    # Drop the top of the guard and the bead in its shadow together.
    r.cut(o,prism(o,'z',13093,13170,[(-23,1084),(-23,1081.5),
                   (-18,1079),(18,1079),(23,1081.5),(23,1084)]))
    r.holes(o)
    crease(o,1)


r.shape(622,skin)
r.shape(621,cover)



def bore(at, normal, y, z, radius):
    # Only inward facing cylindrical walls, never the adjacent cheeks.
    dy, dz = at[1]*1000-y, at[2]*1000-z
    return (abs(normal[0]) < .01 and dy*dy+dz*dz < (radius+.05)**2
            and normal[1]*dy+normal[2]*dz < -.96*radius)


def fork(o, root, pin, z, long):
    # One D section all the way to the root. The inside cheeks stay
    # exactly 20 apart and the pin has the full 8 mm bearing length.
    for x in (362,390):
        def outline(i):
            foot = (17 if long else 12)-i
            return ([(root,z-foot)] + arc(pin,z,12-i,-pi/2,pi/2,12)
                    + [(root,z+foot)])
        if long:
            ear = prism(o,'x',x,x+8,outline(0))
        else:
            ear = loft(o,'x',[(x+w,outline(k)) for w,k in
                               [(0,.65),(.65,0),(7.35,0),(8,.65)]])
        r.join(o,ear)


def hinge_plate(o):
    r.swap(o,plate(o,'y',1000,1010,(300,460,14430,14510),5,1.4))
    # Each eye flows into a triangular haunch on the OUTSIDE of the
    # thrust washer. No projecting ribs behind the moving arms.
    for x in (300,438.5):
        def web(i):
            return ([(1006,14432+i)] +
                    arc(1030,14440,20-i,-2*pi/3,5*pi/12,13) +
                    [(1006,14472.5-i)])
        r.join(o,loft(o,'x',[(x+t,web(i)) for t,i in
                             [(0,.8),(.8,0),(20.7,0),(21.5,.8)]]))
    fork(o,1007,1056,14478,True)
    # CH-511 bears across the back. Core the unloaded front between
    # the screw seats and the top edge, clear of both moving arms.
    for x in (340,420):
        pocket(o,'y',1010,-4,(x-16,x+16,14486,14504),6)
    pocket(o,'y',1010,-4,(373,387,14455,14502),6)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: bore(p,n,1030,14440,8) or bore(p,n,1056,14478,5))


def hinge_arm(o):
    r.swap(o,turn(o,'x',1030,14440,[(324,19.3),(324.7,20),(354.3,20),(355,19.3)]))
    # Flat flange under the screw heads. The central web spreads out
    # under the barrel, above the end rail at 14418.5.
    r.join(o,plate(o,'y',1048,1056,(324,355,14380,14440),2.5,.85))
    r.join(o,loft(o,'z',[(z,clipped((339.5-w,339.5+w,y,1051),1.2))
                          for z,w,y in [(14418.5,4,1041),(14424,5,1036),
                                        (14433,10,1036),(14439,13,1036)]]))
    # Full shoulder across the end rail, then taper into the web.
    r.join(o,loft(o,'z',[(14418.5,rect(324,355,1036,1051)),
                         (14421,rect(324,355,1036,1051)),
                         (14425,rect(333,346,1037,1051))]))
    for x in (327,346):
        pocket(o,'y',1056,-3,(x,x+6,14385,14428),2.8)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: bore(p,n,1030,14440,10))


def spring_foot(o):
    r.swap(o,plate(o,'y',1048,1052,(342,418,13902,13938),3.4,.7))
    fork(o,1050,1067,13920,False)
    # Short tapered external ribs stop before the 10 mm pin's hardware.
    for x,s in [(362,-1),(398,1)]:
        r.join(o,prism(o,'z',13916,13924,
                       [(x-s,1051),(x+4*s,1051),(x+4*s,1052.8),
                        (x+s,1057),(x-s,1058)]))
    # The entire rear face bears on CH-603. Sink the space between
    # the ears from the front, leaving a 2 mm web.
    pocket(o,'y',1052,-2,(372,388,13906,13934),5,.5)
    r.holes(o)


r.shape(628,hinge_plate)
r.shape(626,hinge_arm)
r.shape(631,spring_foot)



def handle(o):
    r.swap(o,turn(o,'y',0,13080,[(1078,24),(1095,24),
                                 (1098,21),(1099,14.5)]))
    # Sweep clear of the guard and of the unbroken top bead.
    stem = []
    for z,w,back,front in [(13096,15,1083,1094),(13104,14,1083,1096),
                            (13117,12,1083,1096),(13140,10,1082.5,1095),
                            (13163,11,1082.5,1095),(13180,15,1081,1096),
                            (13193,20,1080,1096)]:
        stem.append((z,clipped((-w,w,back,front),4)))
    r.join(o,loft(o,'z',stem))
    # Keep the rear pad planar. Roll the palm side over a 10 mm radius.
    grip = (-24,24,13185,13227)
    rows = [(1078,rounded(grip,6,1)),(1079,rounded(grip,6))]
    for i in range(6):
        t = pi*i/11
        rows.append((1088+10*sin(t),rounded(tuple(a+s*(10-10*cos(t)) for a,s in zip(grip,(1,-1,1,-1))),5)))
    r.join(o,loft(o,'y',rows))
    r.holes(o)


def gear_case(o):
    # The rail seats and screw shoulders are 1048..1052 in the design.
    # Carry the fifth mm behind the guides, between the two rail seats.
    section = [(1048,12985),(1051,12985),(1052,12986),(1052,13221),
               (1051,13222),(1048,13222),(1048,13138),(1047,13137),
               (1047,13023),(1048,13022)]
    r.swap(o,prism(o,'x',-55,55,section))
    for z in (13031.5,13128.5):
        r.join(o,prism(o,'z',z-8,z+8,
                       [(-55,1050),(55,1050),(55,1063.5),(54,1064.5),
                        (-54,1064.5),(-55,1063.5)]))
    # Leave a 4 mm web between the two pocket floors and a load
    # path up both sides to the cross-rail screws.
    r.join(o,loft(o,'y',[(w,rounded((-43,43,13140,13198),8,i,2))
                         for w,i in [(1042,1),(1049,0)]]))
    pocket(o,'y',1052,-3,(-37,37,13146,13192),4,steps=2)
    pocket(o,'y',1042,3,(-34,34,13149,13189),5,.8)
    # Lower guide backing rib. The end rail finishes at 13021.
    r.join(o,loft(o,'y',[(y,rounded((-41,41,13026,13039),5,i))
                         for y,i in [(1043.5,1.5),(1044.5,.5),(1048,0)]]))
    # A real counterbore bounds the steel annulus. Leave a shoulder
    # at the original shaft plane rather than crowd the pinion.
    drill(o,'y',1044,1048,0,13080,17)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: n[1] < -.999 and abs(p[1]*1000-1048)<.02
            and abs(p[2]*1000-13080) < 18)


def push_block(o):
    # Back spine and forward jaw share the unbroken square slide.
    r.swap(o,plate(o,'x',304,312,(1003.5,1061,12926,12954),3,.8))
    # Turn down the corners around the spring bearing circle. The
    # bearing itself remains at 285, including the lands around the square.
    cheek = (1003.5,1030,12926,12954)
    r.join(o,loft(o,'x',[(x,rounded(cheek,rad)) for x,rad in
                         [(285,11.8),(286.5,11.8),(289,4),(305.5,4)]]))
    # Cross pin lug. Clip the two outer corners 3 mm in the plane
    # perpendicular to the pin. Leave the fork's bearing face flush.
    r.join(o,plate(o,'y',1055,1061,(287,307,12930,12950),3,.65))
    pocket(o,'x',312,-2,(1032,1056,12930,12950),4)
    r.holes(o)


r.shape(620,handle)
r.shape(612,gear_case)
r.shape(611,push_block)


# The cockpit saddler's seam profile. Scale the run, not the depth,
# to fit the smaller door squares.
PILLOW = [(0,9),(2,8.7),(5,6.9),(10,5.3),(18,4),(30,2.8),(46,1.3),(62,0)]


def pad(o):
    verts, faces, ids = [], [], {}
    def point(x,z,y):
        key = (x,y,z)
        if key not in ids:
            ids[key] = len(verts)
            verts.append(key)
        return ids[key]
    def rim(a,b,c,d,y):
        return [point(x,z,y) for x,z in rect(a,b,c,d)]
    def stitch(one,two):
        for i in range(4):
            faces.append((one[i-1],one[i],two[i],two[i-1]))

    # Flat board and folded hem. All of the back lies at or inside
    # 1004, including the contact ring around each clip.
    hem = [(15,1004),(14,1003.5),(13,1004),(1,1004),(0,1003),
           (0,970)]
    hem.extend((5-5*cos(t),970-5*sin(t)) for t in
               [i*pi/12 for i in range(1,13)])
    rows = [rim(200+i,450-i,13050+i,13320-i,w) for i,w in hem]
    faces.append(rows[0])
    for one,two in zip(rows,rows[1:]):
        stitch(one,two)
    us,vs = (211,325,439),(13061,13185,13309)
    sides = [[(u,vs[0]) for u in us],[(us[-1],v) for v in vs],
             [(u,vs[-1]) for u in reversed(us)],[(us[0],v) for v in reversed(vs)]]
    for i,line in enumerate(sides):
        faces.append([rows[-1][i],rows[-1][(i+1)%4]]+
                     [point(*q,974) for q in reversed(line)])
    for a,b in zip(us,us[1:]):
        for c,d in zip(vs,vs[1:]):
            ring = rim(a,b,c,d,974)
            for dist,h in PILLOW[1:]:
                x,z = dist*56/62, dist*61/62
                two = rim(a+x,b-x,c+z,d-z,965+h)
                stitch(ring,two)
                ring = two
            faces.append(ring)
    r.swap(o,surface(o,verts,faces))
    r.holes(o)


r.shape(623,pad)



def corner_key(o):
    # 24 body vertices, four 36-vertex channels and two stock bores.
    # 8.5 mm edge lands, 9 around the screws, 5 mm flat floors.
    def angle(i):
        return [(-375+i,13733+i),(-350-i,13733+i),(-350-i,13828+i),
                (-275-i,13828+i),(-275-i,13853-i),(-375+i,13853-i)]
    r.swap(o,loft(o,'x',[(664,angle(.55)),(664.55,angle(0)),
                         (669.45,angle(0)),(670,angle(.55))]))
    for face,depth in [(664,1.2),(670,-1.2)]:
        r.cut(o,fold(o,'x',face,depth,-362.5,13801.5,27.5,4,1.5,True,8))
        r.cut(o,fold(o,'x',face,depth,-339.25,13840.5,23.25,4,1.5,False,8))
    r.holes(o)
    crease(o,0)


def tongue(o):
    # Two different widths either side of the rail lip. Only ease the
    # top 2 mm of the full-width land. Draw in the exposed ends below.
    section = ([(646.5,13283),(647.5,13282),(662.5,13282),(663.5,13283),
                (663.5,13303),(665,13303)] +
               arc(663,13321,2,0,pi/2,6) +
               arc(647,13321,2,pi/2,pi,6) + [(645,13303),(646.5,13303)])
    r.swap(o,prism(o,'y',-360,810,section))
    # Leave both side faces continuous all the way down into the sill.
    # Core from the free underside, keeping 6 mm cheeks either side
    # and 8 mm under the head. Draft both ends inside each bay.
    for a,b in [(-331,-266),(-91,209),(241,541),(716,781)]:
        mid = (a+b)/2
        r.cut(o,loft(o,'z',[(z,capsule(655,mid,(b-a)/2-2.5-taper,rad,True))
                             for z,rad,taper in [(13280,2.5,0),(13282,2.5,0),
                                                 (13295,2,5)]]))
    # Preserve both clearance flats all the way through the section.
    for y in (-150,600):
        r.cut(o,prism(o,'z',13273,13333,rect(659,670,y-47,y+47)))
    for y in (-250,225,700):
        drill(o,'x',640,680,y,13313,3)


def latch_knob(o):
    # One turned blank. The seal and the arm both need the full
    # diameter, so confine the neck to the gap between their lands.
    r.swap(o,turn(o,'x',-150,13835,[(600,14),(608,14),(608,5),
                                   (645,5),(645.18,3.5),(653.82,3.5),
                                   (654,5),(675.8,5)]))
    # Leave a bar across the dish. Each half fans to a low point,
    # inside the full seating annulus. 8*24 + 2*10 vertices = 420 tris.
    for side in (0,pi):
        line = arc(-150,13835,7.8,side-pi/3,side+pi/3,8)
        points = [(x,y,z) for x in (598,600) for y,z in line]
        points.append((602.5,-150+5.5*cos(side),13835))
        faces = [tuple(range(9))]
        for j in range(9):
            h = (j+1)%9
            faces.extend([(j,h,h+9,j+9),(j+9,h+9,18)])
        r.cut(o,surface(o,points,faces))


def latch_arm(o):
    # Turn the eye within the swing envelope. Full-width contact band
    # behind the lead-in, with a hook undercut on the rail side.
    r.swap(o,turn(o,'x',-150,13835,[(660,7.4),(660.6,8),(673,8)]))
    rows = []
    for z,a,b,w in [(13838,661,672.5,6.6),(13843,661,672.5,7),
                    (13857,663,672.5,5.5),(13860,663,673,6),
                    (13863,660,674,8),(13869,660,674,8),
                    (13871,663,673,6)]:
        rows.append((z,clipped((a,b,-150-w,-150+w),1)))
    r.join(o,loft(o,'z',rows))
    # Flat backing for the spring ring, right out to the edges of
    # the square stock. The round eye remains on the opposite side.
    r.join(o,prism(o,'x',671.5,674,rect(-158,-142,13827,13848)))
    r.holes(o)


def glass_clip(o):
    # Roll the free edge more on the outside, so the glass side
    # picks up the full thickness after just one millimetre.
    line = ([(600,13833),(600,13814)] +
            arc(602,13814,2,pi,1.5*pi,6)[1:] +
            arc(604,13813,1,1.5*pi,2*pi,6) + [(605,13833)])
    r.swap(o,prism(o,'y',-272,-248,line))
    # CH-669 ends at 13822. Leave the full lower pad on both sides.
    # On the main screen CH-919-B bears against the entire 600 face,
    # so confine the outside recess to a small panel behind the foot.
    r.cut(o,prism(o,'x',598,601,clipped((-267,-253,13822.5,13830.5),1.5)))
    inside = ([(-269.5,13822.2),(-250.5,13822.2),(-250.5,13831),
               (-255.5,13831)] +
              arc(-260,13827.8,4.5,0,-pi,10) +
              [(-264.5,13831),(-269.5,13831)])
    r.cut(o,prism(o,'x',604,607,inside))
    # Domed spigot. An axial fan closes the end with no flat cap.
    rings = [(604,3),(613,3),(615.12,2.12)]
    points = [(x,y,z) for x,rad in rings
              for y,z in arc(-260,13827.8,rad,0,2*pi,24)[:-1]]
    points.append((616,-260,13827.8))
    faces = [tuple(range(24))]
    for j in range(24):
        h = (j+1)%24
        faces.extend([(j,h,h+24,j+24),(j+24,h+24,h+48,j+48),(j+48,h+48,72)])
    r.join(o,surface(o,points,faces))
    crease(o,0)


r.shape(653,corner_key)
r.shape(654,tongue)
r.shape(655,latch_knob)
r.shape(656,latch_arm)
r.shape(671,glass_clip)



def rod_eye(o):
    r.swap(o,turn(o,'x',1056,14478,[(370,11.4),(370.6,12),
                                    (389.4,12),(390,11.4)]))
    # The two pin centres differ by 11 fore/aft in 558 rise. Work
    # along this axis, keeping the nut flats below the fork cheeks.
    length = sqrt(558**2+11**2)
    c,s = 558/length,11/length
    def along(profile,n,phase=0):
        points,faces = [],[tuple(range(n))]
        for t,rad in profile:
            base = len(points)
            for i in range(n):
                a = phase+2*pi*i/n
                x,y = rad*cos(a),rad*sin(a)
                points.append((380+x,1056+(50-t)*s+y*c,14478+(t-50)*c+y*s))
                if base:
                    j,h = base+i,base+(i+1)%n
                    faces.append((j-n,h-n,h,j))
        faces.append(tuple(range(base,base+n)))
        return surface(o,points,faces)

    r.join(o,along([(0,10.5),(.5,11),(3,11),(4,9.6),
                    (16,9.6),(21,8.2),(28,8.2),(43.5,9.5)],24))
    r.join(o,along([(4.5,11.2),(5.5,12.4),(16,12.4),(17,11.2)],6,pi/6))
    r.holes(o)
    def machined(p,n):
        if bore(p,n,1056,14478,5):
            return True
        # Cylindrical wall of the rod socket, excluding its blind end.
        x,y,z = (v*1000 for v in p)
        t = 50 + (z-14478)*c - (y-1056)*s
        u,v = x-380, (y-1056)*c + (z-14478)*s
        return (t < 15.1 and abs(n[2]*c-n[1]*s) < .01
                and u*u+v*v < 8.1**2 and n[0]*u+(n[1]*c+n[2]*s)*v < -7.6)
    r.paint(o,'K.Steel',machined)


r.shape(637,rod_eye)

limits = {622:2020,621:2020,623:960,620:960,612:1170,
          628:1320,626:990,631:1050,637:960,611:990,
          653:480,654:1050,655:420,656:450,671:320}
r.finish(budgets={'CH-%d' % key: count for key,count in limits.items()})

