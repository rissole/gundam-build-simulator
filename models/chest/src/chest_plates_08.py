"""Shoulder gearcase and filter duct. Dimensions in robot millimetres."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import math

r = Run('chest_plates_08')
r.plain(806, 'The back of the reversible end plate beds the spine between the two uprights.', '-Y')
r.plain(866, 'The long outer cheek registers against the duct wall along the whole slide.', '+X')


def split_folds(o):
    if folded(o.data):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def blank(o, width, free):
    # Only break the exposed edges. In particular, leave the edges of the
    # thin plate seats and the complete drilling stock on the end faces.
    r.body(o)
    split_folds(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    origin = Vector(r.parts[o.name].at)
    edges = []
    for e in bm.edges:
        if e.calc_face_angle_signed(0) > math.radians(35):
            a, b = [(origin+v.co)*1000 for v in e.verts]
            if free(a, b):
                edges.append(e)
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=width/1000, segments=1,
                        affect='EDGES', clamp_overlap=True)
        bm.to_mesh(o.data)
        o.data.update()
    bm.free()
    split_folds(o)
    r.holes(o)
    split_folds(o)


def finish(o, *seats, bore=0):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.calc_face_angle(0) > math.radians(17):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

    def ground(p, n):
        for hand, station in seats:
            k = 'XYZ'.index(hand[1])
            if n[k]*(1 if hand[0] == '+' else -1) > .9999 and abs(1000*p[k]-station) < .06:
                return True
        if bore and abs(n[0]) < .001:
            y, z = 1000*p[1], 1000*p[2]-14400
            return abs(math.hypot(y,z)-bore) < 1.7 and y*n[1]+z*n[2] < 1.7-bore
        return False

    if seats or bore:
        r.paint(o, 'K.Steel', ground)


def metres(p):
    return tuple(a/1000 for a in p)


def plane(side, station):
    def point(u, v, d=0):
        p = [u,v]
        p.insert('XYZ'.index(side[1]), station/1000+d)
        return tuple(p)
    return Face(point(0,0), point(1,0), point(1,1), point(0,1),
                inside=point(0,0,.01 if side[0] == '-' else -.01))


def slope(a, b, c, inside):
    return Face(metres(a), metres(b), metres(c), inside=metres(inside))


def profile(room, radius, steps):
    # Tangent tool path. Each arc keeps its centre on both sections,
    # including the reverse bends around the cross-drilled bosses.
    if isinstance(room, tuple):
        u,U,v,V = room
        line = [(u,v),(U,v),(U,V),(u,V)]
    else:
        line = turned(room)

    def angle(a,b):
        return math.atan2(b[1]-a[1],b[0]-a[0])

    for i,(x,y) in enumerate(line):
        a = angle(line[i-1], line[i])
        b = angle(line[i], line[(i+1)%len(line)])
        turn = math.atan2(math.sin(b-a),math.cos(b-a))
        rad = math.copysign(radius,turn)
        run = rad*math.tan(turn/2)
        cx = x-run*math.cos(a)-rad*math.sin(a)
        cy = y-run*math.sin(a)+rad*math.cos(a)
        count = max(1, math.ceil(abs(turn)*steps*2/math.pi-1e-7))
        for j in range(count+1):
            t = a+turn*j/count
            nx,ny = math.sin(t),-math.cos(t)
            yield cx+rad*nx, cy+rad*ny, nx, ny


def die(o, face, path, rows, raised=False):
    # Two parallel, matched rings. The tool crosses the skin between
    # them. Inward depth can have either handedness relative to (u,v).
    split_folds(o)
    verts = []
    for d, shift in rows:
        for x,y,nx,ny in path:
            p = face.at((x-nx*shift)/1000,(y-ny*shift)/1000,d/1000)
            verts.append(r.local(o,p))
    n = len(path)
    faces = [list(reversed(range(n))),list(range(n,2*n))]
    for i in range(n):
        j = (i+1)%n
        faces.append([i,j,n+j,n+i])
    if Vector(face.u).cross(Vector(face.v)).dot(Vector(face.n)) < 0:
        faces = [f[::-1] for f in faces]
    mesh = bpy.data.meshes.new('gearcase die')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if raised:
        r.join(o,mesh)
    else:
        r.cut(o,mesh)
    split_folds(o)


def mill(o, face, room, depth, radius, draft=2, steps=10):
    path = list(profile(room,radius,steps))
    die(o,face,path,[(-10,-10*draft/depth),(depth,draft)])


def web(o):
    # Both tongue walls spread towards the flange. Leave the three pin
    # lands full height. The extra step is on the open side of the web.
    blank(o, 3.5, lambda a,b: min(a.z,b.z) > 14742)
    mill(o,plane('-X',1675),[(-714,14254),(-397,14214),(-318,14293),
                              (-318,14507),(-397,14586),(-714,14546)], 8,42,4,16)
    mill(o,plane('+X',1700),[(-724,14254),(-340,14213),(-340,14587),
                              (-724,14546)], 6,47,3,16)
    mill(o,plane('+X',1694),[(-675,14293),(-388,14263),(-388,14537),
                              (-675,14507)], 3.5,34,2,13)
    finish(o,('-Y',-850),bore=160)


def long_plate(o):
    blank(o, 4, lambda a,b: min(a.y,b.y) > 299 or
          max(a.z,b.z) < 14101 or min(a.z,b.z) > 14719)
    # The rear rib crosses only the inboard face. Carry the outer cheek
    # back to the tongue head, leaving 9 mm between the opposing floors.
    mill(o,plane('+X',1555),[(-714,14254),(-392,14213),(-312,14293),
                              (-312,14507),(-392,14587),(-714,14546)], 8,42,4,17)
    inner = plane('-X',1530)
    mill(o,inner,[(-576,14242),(-201,14220),(-83,14279),
                  (-83,14521),(-201,14578),(-576,14558)],8,38,4,18)
    # On this side the root flares above and below the hand opening.
    mill(o,inner,[(80,14230),(169,14230),(212,14297),(212,14503),
                  (169,14570),(80,14570)],7,29,3,15)
    mill(o,inner,[(-264,14656),(268,14656),(235,14696),(-231,14696)],
         6,14,3,12)
    finish(o,('-Y',-850),bore=55)


def fan_plate(o):
    # Make the tongue and both rebates as one section. Four separate
    # rebate tools meeting at each mitre leave a film at the corner.
    tongue = [(1463.4,13623.9),(1897.4,13722.5),(2056.2,14575.8),(1552.8,14437.6)]
    cheek = [(1468.3,13629.3),(1893.8,13726),(2050.8,14570),(1556.6,14434.4)]
    rows = [(1711,cheek),(1714.7,cheek),(1714.7,tongue),
            (1721.3,tongue),(1721.3,cheek),(1725,cheek)]
    verts = [r.local(o,metres((x,y,z))) for y,line in rows for x,z in line]
    # CCW in XZ gives a -Y normal. Keep each cheek whole for drilling.
    faces = [(0,1,2,3),(23,22,21,20)]
    for k in range(0,20,4):
        for i in range(4):
            a,b = k+i,k+(i+1)%4
            faces.append((a,a+4,b+4,b))
    plate = bpy.data.meshes.new('rebated fan plate')
    plate.from_pydata(verts, [], faces)
    plate.update()
    r.swap(o,plate)

    # Every through tool is a Y drill. The six short screw cuts are
    # wholly inside the matching through drills, so drill each axis once.
    for tool in r.parts[o.name].piece.cut:
        if tool.lo[1] < 1.711 and tool.hi[1] > 1.725:
            x,_,z = [(a+b)/2 for a,b in zip(tool.lo,tool.hi)]
            radius = (tool.hi[0]-tool.lo[0])/2
            r.cut(o,r.solid('rod',(x,1.701,z),(0,1,0),.034,radius,on=o))
            split_folds(o)

    # The drawer's lower rail climbs from (1510,13722.6) to
    # (1876.8,13806). Follow its inside edge on the front only.
    rear = plane('-Y',1711)
    front = plane('+Y',1725)
    mill(o,rear,[(1535,13739),(1812,13739),(1881,13808),
                 (1881,13992),(1563,13992)], 3.7,32,2.4,7)
    mill(o,front,[(1556,13753),(1857,13822),(1878,14005),
                  (1584,14005)], 3.7,32,2.4,7)
    # Short return beyond the duct bolt ring, under the rising corner.
    mill(o,rear,[(1880,14440),(1998,14440),(1998,14489),
                 (1909,14472)], 3.5,12,1.7,6)
    mill(o,front,[(1869,14440),(1985,14440),(1985,14487),
                  (1897,14472)], 3.5,12,1.7,6)
    finish(o)


def turning_plate(o):
    # The lock ear is the only exposed end. The two races and the
    # carrier retain the whole back register. All three cuts are outboard.
    blank(o, 3, lambda a,b: min(a.z,b.z) > 14784)
    f = plane('+X',1765)
    mill(o,f,[(-176,14179),(223,14179),(223,14663),(175,14663),
              (175,14227),(-176,14227)],6.5,18,3,7)
    mill(o,f,(-223,-175,14251,14524),6.5,18,3,7)
    mill(o,f,(-128,144,14576,14624),6.5,18,3,7)
    finish(o,('-Y',-275),('+Y',275),bore=56)


def box_lid(o):
    blank(o, 2.8, lambda a,b: min(a.x,b.x)>1999 and max(a.z,b.z)<14101)
    # The cross drills end at X1809, Y +/-200. Neck the recess down
    # at 178, then carry its outboard rib past each 20 mm service hole.
    # The saddle has a continuous bed from 1962 outwards.
    for side,z,x,end in [('+Z',14125,1938,257),('-Z',14100,1951,272)]:
        line = [(1787,-178),(1850,-178),(1884,-212),(1884,-end),
                (x,-end),(x,end),(1884,end),(1884,212),
                (1850,178),(1787,178)]
        mill(o,plane(side,z),line,7.5,20,3,13)
    finish(o,('-X',1765))


def end_plate(o):
    # On the back the spine extends across the lower half. Above it
    # two unequal flutes frame the plug screws and the cable boss.
    back = plane('-Y',275)
    mill(o,back,[(1896,14455),(1940,14455),(1940,14669),(1893,14669),
                 (1893,14613),(1887,14575)],7,14,2.8,11)
    mill(o,back,(1786,1810,14439,14669),6,10,2,10)
    f = plane('+Y',300)
    # Blind lid screws end at 14166 and 14654. The lower pocket
    # bridges over the first screw and turns around the 16 mm drilling.
    mill(o,f,[(1783,14215),(1852,14215),(1874,14193),(1874,14145),
              (1939,14145),(1939,14356),(1903,14356),(1903,14249),
              (1783,14249)],7,13,2.5,9)
    mill(o,f,[(1816,14356),(1867,14356),(1895,14384),
              (1895,14473),(1816,14473)],7,18,3,11)
    mill(o,f,(1920,1944,14428,14669),6,10,2,10)
    finish(o,('-Z',14125),('+Z',14695))


def plug_bracket(o):
    blank(o, 2, lambda a,b: min(a.x,b.x)>1904 and
          min(a.z,b.z)>14559 and min(a.y,b.y)>424)
    # A folded arm. Follow the load out from the lower tine, dropping
    # to the foot of the plug eye. The 12 mm sheet keeps a 6.4 mm web.
    arm = [(1924,14518),(2050,14518),(2089,14479),(2089,14443),
           (2193,14443),(2193,14501),(2210,14518),
           (2275,14518),(2275,14543),(1924,14543)]
    for side,y in [('+Y',437),('-Y',425)]:
        mill(o,plane(side,y),arm,2.8,10,1.3,6)
    mill(o,plane('+X',1905),(325,421,14615,14644),3.5,11,1.5,6)
    finish(o)


def filter_run(o):
    # The cheeks face the drawer and box wall. Carry the stepped spine
    # on the free front edge instead. V runs from -10.5 on the lip to
    # +15 at the wall, so the entire 5.5 mm return stays under the rib.
    face = slope((1902,1797,13859.4),(2011.8,1797,14449.2),
                 (1916.8,1797,13856.6),(1902,1725,13859.4))
    spine = [(17,-2),(55,-2),(77,-6.5),(523,-6.5),(545,-2),
             (583,-2),(583,11.5),(17,11.5)]
    die(o,face,list(profile(spine,6,14)),[(-6,1.8),(1.5,-.45)],raised=True)
    die(o,face,list(profile((89,511,-2.5,7.5),4,12)),
        [(-9,1),(-4.5,-.5)],raised=True)
    finish(o)


def pivot_web(o, face, centres, width):
    # The back of each rail carries two milled bays. Full-depth bridges
    # run across all three pivot cups, including the short blind one.
    for a,b in zip(centres,centres[1:]):
        mill(o,face,(a+24,b-24,7,width-7),4.5,9,2,8)
    finish(o)


def lower_rail(o):
    back = slope((1515.9,1978.3,13644.6),(1833.5,1918.4,13716.8),
                 (1523.1,2014.6,13642.8),(1518.9,1978.8,13665.3))
    pivot_web(o,back,(39,167,295),37)


def upper_rail(o):
    back = slope((1635.3,1994.9,14453.8),(1955.3,1935.3,14541.7),
                 (1643.2,2031.2,14456.5),(1632.9,1994.6,14437.2))
    pivot_web(o,back,(36,164,292),37)


def pressing(o, face, line, radius, steps, height=5):
    # U runs up the mitre, V is forward from the grooved end. Both
    # dies reference the same outside plane. The crown bites 1.5 into
    # the blank. The return starts 10 behind the 4 mm sheet and ends
    # directly under the crown. The 3 mm setback keeps even the sloping
    # shoulder over 4 thick, measured perpendicular to the slope.
    path = list(profile(line,radius,steps))
    run = 1.6*height
    die(o,face,path,[(-height,run),(1.5,-2.4)],raised=True)
    die(o,face,path,[(4-height,run+3),(14,-13)])


def bottom_wall(o):
    face = slope((1463.4,1721.5,13623.9),(1897.4,1721.5,13722.5),
                 (1463.4,2030.8,13623.9),(1468,1721.5,13629))
    # The leading edge falls towards the short tie rod.
    pressing(o,face,[(38,75),(375,44),(406,71),(406,168),
                     (38,214)],37,28)
    finish(o,('-Y',1721.5))


def outer_wall(o):
    face = slope((1897.4,1721.5,13722.5),(2056.2,1721.5,14575.8),
                 (1897.4,1948.9,13722.5),(1894,1721.5,13725.8))
    # The filter run ends at Y1797 (V75.5). Leave its full seat and
    # the band carrying the catches at V198 and V205 untouched.
    pressing(o,face,[(48,89),(770,89),(823,103),(823,166),(48,159)],
             22,23,4.5)
    finish(o,('-Y',1721.5))


def top_wall(o):
    face = slope((1552.8,1721.5,14437.6),(2056.2,1721.5,14575.8),
                 (1552.8,2053.6,14437.6),(1556.4,1721.5,14434.5))
    # Keep the full drawer slot (V4.3 to 69.3) and a flat return
    # across the mouth. The narrow end clears the outer catch rail.
    pressing(o,face,[(44,115),(478,115),(478,195),
                     (111,265),(44,239)],32,29)
    finish(o,('-Y',1721.5))


def inner_wall(o):
    face = slope((1463.4,1721.5,13623.9),(1552.8,1721.5,14437.6),
                 (1463.4,2030.8,13623.9),(1468,1721.5,13629))
    # CH-862 bears from about U100 to U191 around the two angled
    # screws. Stop the heel short of the bracket's lower corner.
    pressing(o,face,(34,84,82,225),20,12,4.5)
    pressing(o,face,[(210,82),(733,95),(779,136),(779,240),(210,225)],
             32,18,4.5)
    finish(o,('-Y',1721.5))


r.shape(803, web)
r.shape(802, long_plate)
r.shape(865, fan_plate)
r.shape(827, turning_plate)
r.shape(804, box_lid)
r.shape(806, end_plate)
r.shape(848, plug_bracket)
r.shape(866, filter_run)
r.shape(985, lower_rail)
r.shape(986, upper_rail)
r.shape(987, bottom_wall)
r.shape(988, outer_wall)
r.shape(989, top_wall)
r.shape(990, inner_wall)
r.finish()
