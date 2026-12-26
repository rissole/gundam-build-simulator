"""Top frame, removable panels and cover fittings. Robot millimetres."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from math import atan2, ceil, cos, hypot, pi, sin, tan

r = Run('chest_plates_10')
r.plain('977-C', 'The inclined underside supports the panel skin between the two tongues.', '-Z')


def split_folds(o):
    if folded(o.data):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def prism(o, axis, lo, hi, line):
    return r.solid('prism', [(u/1000,v/1000) for u,v in turned(line)],
                   axis, lo/1000, hi/1000, on=o)


def blank(o, edge, *mitres, select=None, least=0):
    r.body(o)
    split_folds(o)
    for axis,lo,hi,u,v,du,dv in mitres:
        line = [(u-du,v-dv), (u+2*du,v-dv), (u-du,v+2*dv)]
        r.cut(o, prism(o, axis, lo, hi, line))
        split_folds(o)
    if select:
        # Leave a square edge on the fitted side, even at the ends.
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        origin = Vector(r.parts[o.name].at)
        edges = [e for e in bm.edges if e.calc_face_angle_signed(0) > pi/5
                 and e.calc_length() > least/1000
                 and all(select(*((v.co+origin)*1000)) for v in e.verts)]
        if edges:
            bmesh.ops.bevel(bm, geom=edges, offset=edge/1000, segments=1,
                             affect='EDGES', clamp_overlap=True)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
    elif edge:
        broken(o, edge/1000, angle=40, least=least/1000)
    split_folds(o)
    r.holes(o)
    split_folds(o)


def finish(o, *seats):
    split_folds(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.calc_face_angle(0) > 17*pi/180:
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

    def ground(p, n):
        for side, level in seats:
            i = 'XYZ'.index(side[1])
            if n[i]*(1 if side[0] == '+' else -1) > .9999 and abs(1000*p[i]-level) < .05:
                return True
        return False
    if seats:
        r.paint(o, 'K.Steel', ground)


def flat(side, level):
    def at(u, v, d=0):
        p = [u,v]
        p.insert('XYZ'.index(side[1]), level/1000+d)
        return tuple(p)
    return Face(at(0,0), at(1,0), at(1,1), at(0,1),
                inside=at(0,0,.01 if side[0] == '-' else -.01))


def rake(y, z, dy, dz, inward):
    """X across the face, distance up the incline from y,z along it."""
    def at(x, t, d=0):
        return x, (y+t*dy+d)/1000, (z+t*dz)/1000
    return Face(at(0,0), at(1,0), at(1,1), at(0,1), inside=at(0,0,inward))


def path(line, radius, steps):
    # CCW. The tangent centres are common to both ends of the die.
    def angle(a,b):
        return atan2(b[1]-a[1], b[0]-a[0])
    for i,(u,v) in enumerate(line):
        a = angle(line[i-1], line[i])
        b = angle(line[i], line[(i+1) % len(line)])
        turn = (b-a+pi) % (2*pi)-pi
        if not radius:
            t = a+turn/2
            yield u,v,sin(t)/cos(turn/2),-cos(t)/cos(turn/2)
            continue
        run = radius*tan(turn/2)
        x = u-run*cos(a)-radius*sin(a)
        y = v-run*sin(a)+radius*cos(a)
        count = max(1, ceil(turn*steps*2/pi-1e-8))
        for j in range(count+1):
            t = a+turn*j/count
            nx,ny = sin(t),-cos(t)
            yield x+radius*nx,y+radius*ny,nx,ny


def mill(o, face, room, depth, radius, draft, steps=7, clip=0):
    """One closed cutter, specified at the mouth, extended through the skin."""
    if isinstance(room, tuple):
        u,U,v,V = room
        line = clipped([(u,v),(U,v),(U,V),(u,V)], clip)
    else:
        line = turned(room)
    rim = list(path(line, radius, steps))
    points = []
    for d in (-10,depth):
        s = draft*d/depth
        for x,y,nx,ny in rim:
            points.append(r.local(o, face.at((x-s*nx)/1000,(y-s*ny)/1000,d/1000)))
    n = len(rim)
    faces = [list(range(n-1,-1,-1)),list(range(n,2*n))]
    for i in range(n):
        j = (i+1)%n
        faces.append([i,j,j+n,i+n])
    if Vector(face.u).cross(Vector(face.v)).dot(Vector(face.n)) < 0:
        faces = [f[::-1] for f in faces]
    die = bpy.data.meshes.new('web mill')
    die.from_pydata(points, [], faces)
    die.update()
    r.cut(o, die)
    split_folds(o)


def cross_tie(o):
    # Section normal to the skin is 18.73. Leave 8.5 between the webs.
    # The four vertical M8s are close to the top arris on the skin side.
    blank(o, 1.4, select=lambda x,y,z: y < 1320)
    for inside,y,end in [(1,1326.875,615), (-1,1346.875,486)]:
        face = rake(y,12445,3,8,inside)
        # The long field on the tool side passes under both spring feet.
        # On the skin side it stops before the first blind bore at X518.
        mill(o, face, (-end,end,-16,15), 5.1, 14, 2.5, 16)
        for hand in (-1,1):
            a,b = sorted([hand*690,hand*876])
            mill(o, face, (a,b,-15,15), 5.1, 12, 2.5, 12)
    finish(o, ('+Z',12470))


def cover_rib(o):
    # Keep the design's two mitres intact. In particular the cap and
    # the long upper member have slightly different outer X at Z13120.
    blank(o, 1.6, select=lambda x,y,z: z > 13198 or z < 11460 or
          (x < 1202 and 12527 < z < 12557))

    def web(x,z,dx,dz,a,b,w,W):
        u = x+(a-z)*dx/dz
        v = x+(b-z)*dx/dz
        return [(u-w,a),(u+w,a),(v+W,b),(v-W,b)]

    for side,y in [('-Y',485),('+Y',515)]:
        face = flat(side,y)
        # Full-depth nodes at the two skin screws, stud, knee and tongue.
        for a,b,w,W in [(11648,11861,7,9),(11939,12269,9,7.5)]:
            mill(o, face, web(1199.35,11458,257.55,842,a,b,w,W), 7.5, 5, 2, 6)
        for a,b,w,W in [(12338,12493,8,11), (12593,12909,11,9),
                        (12983,13096,8,10)]:
            mill(o, face, web(1451.3,12300,540,820,a,b,w,W), 7.5, 4, 2, 6)
        # The hanger slides over the first 107 mm of tongue.
        mill(o, face, (1332,1554,12535,12549), 7, 6, 1.8, 7)
    finish(o, ('+Z',12556))


def cross_stiffener(o):
    # The underside beds against the panel. Leave the projecting tongues
    # and the entire inclined bearing face at the original section.
    blank(o, 1.8, select=lambda x,y,z: abs(x) < 691 and y < 1603)
    crown = rake(1601,12360,77.4,40,1)
    # At station 30 the lower edge is 13.8 above the flat sole.
    mill(o, crown, (-658,658,30,69), 7.5, 17, 3.5, 16)
    mill(o, flat('+Z',12400), (-630,630,1692,1710), 5, 8, 2, 13)
    # A narrower return in the heel. At Y1639 the first floor is
    # 11.2 above the sole, leaving over 7 after this pass.
    mill(o, flat('-Z',12360), (-604,604,1639,1649), 3.7, 4.5, 1.4, 11)
    finish(o)


def cover_hanger(o):
    # Chamfer the two free ends. The slot and the rectangular tongue
    # window keep their square entries on both sides.
    ends = [('x',1280,1312,y,z,dy,dz) for y,dy in [(470,8),(530,-8)]
            for z,dz in [(11860,13),(12600,-9)]]
    blank(o, 1.8, *ends)
    for side,x in [('-X',1286),('+X',1306)]:
        face = flat(side,x)
        # The inside of the hanger faces the frame. Keep the same radii
        # with seven segments per quadrant here and under the ledge.
        inside = side == '-X'
        mill(o, face, [(481,11942),(519,11942),(521,12329),(479,12329)],
             5.3, 14, 2.5, 7 if inside else 14)
        mill(o, face, (483,517,12397,12506), 5.3, 12, 2.4, 7 if inside else 11)
    # Shallow second pass down the long outer channel. Web 20-10.6-3.
    mill(o, flat('+X',1300.7), (492,508,11978,12295), 3, 7, 1.2, 10)
    for side,z,start in [('+Z',12378,1173),('-Z',12352,1180)]:
        mill(o, flat(side,z), [(start,485),(1271,478),(1271,522),(start,515)],
             7, 10, 3, 7 if side == '+Z' else 10)
    finish(o)


def panel_arm(o):
    # Preserve the entire foot under the hook and the two ring lands.
    blank(o, 2, ('z',12460,12520,720,1165,25,16),
          ('z',12480,12545,720,1835,9,-15),
          ('z',12480,12545,780,1835,-9,-15),
          select=lambda x,y,z: z > 12490 and x < 790)
    # Follow the L of the mounting flange with one continuous pocket.
    mill(o, flat('-Z',12471.5),
         [(738,1178),(875,1178),(875,1287),(793,1287),
          (786,1244),(737,1244),(731,1236),(731,1186)], 11, 0, 4)
    mill(o, flat('+Z',12510),
         [(793,1178),(875,1178),(889,1192),(889,1273),
          (875,1287),(805,1287),(793,1275)], 10, 0, 4)
    # Stop both flutes short of the blind cup. Its roof is only 13.
    mill(o, flat('+Z',12535), (732,768,1251,1747), 12, 15, 4, 8)
    mill(o, flat('-Z',12492), (732,768,1321,1754), 11, 14, 4, 7)
    for side,y in [('-Y',1258),('+Y',1284)]:
        mill(o, flat(side,y), [(741,12334),(759,12334),(768,12347),
             (768,12458),(732,12458),(732,12347)], 7, 0, 3)
    finish(o, ('-Z',12471.5))


def stringer(o):
    # Both narrow cheeks can sit in a fold. Only the back is free.
    # Keep the full bed of the bar ear, including its travel at assembly.
    blank(o, .8, least=300, select=lambda x,y,z: y < 1192+.375*(z-11706.5))
    back = rake(1189.9,11706.5,3,8,1)
    for a,b in [(12,177),(281,444)]:
        mill(o, back, (196,204,a,b), 4.6, 3.7, 1.15, 10)
    finish(o)


def slant_rib(o):
    # X leans 150.6 over the rise of 486. The Y rake is common to
    # the skin and stringer. Leave the entire hanging face untouched.
    blank(o, 1, least=300, select=lambda x,y,z: y < 1193+.375*(z-11707))
    back = rake(1190.1,11707,3,8,1)

    def point(z, offset):
        h = z-11707
        return 847.2+150.6*h/486+offset, h*hypot(3,8)/8

    # Keep lands across the full width at each keyhole and a collar
    # behind the two stud nuts. The last two studs share a solid head.
    for a,b,w,W in [(11718,11762,20,18),(11885,11917,18,20),
                    (11975,12026,20,19)]:
        mill(o, back, [point(a,-w),point(a,w),point(b,W),point(b,-W)],
             6, 9, 2.5, 9)
    finish(o)


def panel_bearer(o):
    # The two pairs of 19 mm counterbores leave only 0.5 to the edges.
    # Break the free ends across X only. The skin and notch beds stay put.
    blank(o, 1.2, select=lambda x,y,z: y < 1405 or 1837 < y < 1840)
    back = rake(1403.1,12250,435.4,225,1)
    # The peg casting ends at station 142. The cross member enters
    # from either side to X720.5 / 779.5, leaving 8.5 to the web cut.
    # The nearest rim of the turn socket is beyond station 405.
    mill(o, back, [(729,163),(771,163),(771,385),(729,385)],
         6, 14, 2.5, 15)
    # Even the outside of the nose cutter stops at Z12283.7, short
    # of the block under the peg, which starts at Z12285.
    mill(o, back, (714,786,32,50), 5, 8, 2, 10)
    finish(o)


def top_arm(o):
    # The short wide forging is solid between the hang studs. Draw
    # both side recesses back from the line of their blind ends.
    blank(o, 1.4, select=lambda x,y,z: 12179 < z < 12181)
    for side,x in [('-X',940),('+X',1010)]:
        mill(o, flat(side,x), [(1212,12043),(1272,12043),
             (1308,12139),(1308,12164),(1261,12164),(1232,12109)],
             14, 10, 4, 8)
    for y,inside in [(1247.45,1),(1272.45,-1)]:
        # At the shoulder the outward face is Y1272.45, the top of
        # the deep block continues forward to 1365.5.
        face = rake(y,12180,3,8,inside)
        mill(o, face, (952,998,31,230), 6.5, 17, 3, 10)
    finish(o)


def t_bolt(o):
    # Forge the head separately. Keep both bearing strips on the ledge.
    head = clipped([(1060,480),(1240,480),(1240,520),(1060,520)], 7)
    r.swap(o, prism(o, 'z',12392,12416,head))
    broken(o, .0012)
    split_folds(o)

    # A single right-hand helical surface. Each column rises by 1/24
    # pitch from its neighbour. The seam advances one complete turn.
    # All the runout is below Z12329. The hanger gets the full 16 shank.
    n = 24
    points, faces = [], []
    for i in range(n):
        theta = 2*pi*i/n
        stations = [(0,6.8),(1.2,8)]
        for j in range(5):
            t = 2.6+4.4*(j+i/n)
            stations.extend([(t,8),(t+2.2,6.9)])
        stations.extend([(24.6+4.4*i/n,8),(94,8)])
        for t,rad in stations:
            points.append(r.local(o, ((1150+rad*cos(theta))/1000,
                                      (500+rad*sin(theta))/1000,(12300+t)/1000)))
    m = len(stations)
    for i in range(n):
        a,b = i*m,(i+1)%n*m
        faces.append([a,b,b+1,a+1])
        faces.append([a+m-2,b+m-2,b+m-1,a+m-1])
        if i < n-1:
            for j in range(1,m-2):
                # Triangles keep each flank planar even at the root.
                faces.extend([[a+j,b+j,b+j+1],[a+j,b+j+1,a+j+1]])
    a = (n-1)*m
    faces.append([a+1,1,a+2])
    for j in range(1,4):
        faces.append([a+2,j,j+1])
    for j in range(2,m-4):
        faces.extend([[a+j,j+2,j+3],[a+j,j+3,a+j+1]])
    for j in range(m-4,m-2):
        faces.append([a+j,m-2,a+j+1])
    faces.extend([list(range((n-1)*m,-1,-m)),list(range(m-1,n*m,m))])
    shank = bpy.data.meshes.new('T bolt')
    shank.from_pydata(points, [], faces)
    shank.update()
    r.join(o, shank)
    split_folds(o)
    r.holes(o)
    mill(o, flat('+Z',12416), (1072,1228,488,512), 6, 0, 2.4, clip=8)
    finish(o)


def floor_jaw(o):
    # Sloping toe and a short lead either side of the screw boss.
    blank(o, 1.4, ('x',880,945,1168,12212,8,-9),
          ('z',12140,12198,890,1284,7,-12),
          ('z',12140,12198,935,1284,-7,-12))
    for side,x in [('-X',890),('+X',935)]:
        mill(o, flat(side,x), [(1176,12158),(1251,12158),(1260,12169),
             (1251,12180),(1199,12180),(1187,12200),(1176,12200)],
             7, 0, 2.2)
    mill(o, flat('-Z',12150), (903,922,1180,1249), 7, 8, 2.5, 10)
    mill(o, flat('+Z',12188), (902,923,1205,1251), 8, 9, 2.5, 9)
    finish(o)


def spring_bracket(o):
    # The bottom face seats over its full length. Keep the bolt feet
    # square and put the lead on the crowns of the two ears only.
    blank(o, .75, select=lambda x,y,z: z > 12536)
    for side,x in [('-X',531),('+X',584)]:
        # The 6 mm cheeks keep 3.9 behind each cut and the entire
        # thickness at the axle. The inner faces guide the drum.
        mill(o, flat(side,x), [(1348,12487),(1358.5,12487),
             (1367.5,12511),(1357,12511)], 2.1, 3.3, .85, 7)
    mill(o, flat('+Z',12477), (542,573,1344,1353), 2.3, 4, 1, 8)
    finish(o, ('-Z',12470))


def bar_ear(o):
    # Full spine along the stringer and a continuous lip around the
    # sliding bar. Only ease the leading edges away from that bed.
    blank(o, .65, select=lambda x,y,z: y < 1173+.375*(z-11890))
    mill(o, flat('-Z',11890), (190,210,1177,1193), 3.2, 5, 1.4, 8)
    mill(o, flat('+Z',11955), (190,210,1201,1217), 3, 6, 1.3, 8)
    finish(o)


r.shape(967, cross_tie)
r.shape('978-C', cover_rib)
r.shape('977-C', cross_stiffener)
r.shape('978-F', cover_hanger)
r.shape(975, panel_arm)
r.shape(953, stringer)
r.shape(952, slant_rib)
r.shape('977-B', panel_bearer)
r.shape(998, top_arm)
r.shape('978-G', t_bolt)
r.shape('974-B', floor_jaw)
r.shape('970-A', spring_bracket)
r.shape(956, bar_ear)
r.finish()
