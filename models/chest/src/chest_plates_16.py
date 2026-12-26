"""Power distribution fittings, spring contacts and battery pan. Dimensions in mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from math import atan2, cos, sin, tan, pi, sqrt

r = Run('chest_plates_16')
r.relieve(181, 185, '193-C')
r.plain(461, 'The 3 mm floor bears on the cross beam below the battery.', '-Z')


def split(o):
    if folded(o.data):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def finish(o):
    split(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.calc_face_angle(0) > 16*pi/180:
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def stock(o, edge=0, corners=()):
    r.body(o)
    split(o)
    for axis, lo, hi, x, y, dx, dy in corners:
        line = turned([(x-dx,y-dy), (x+2*dx,y-dy), (x-dx,y+2*dy)])
        r.cut(o, r.solid('prism', [(u/1000,v/1000) for u,v in line],
                         axis, lo/1000, hi/1000, on=o))
        split(o)
    if edge:
        broken(o, edge/1000)
        split(o)
    r.holes(o)
    split(o)


def rect(u,U,v,V):
    return [(u,v),(U,v),(U,V),(u,V)]


def outline(line, radius, offset):
    """Parallel sections, with shared arc centres on the rounded press tools."""
    ring = []
    for i, (x,y) in enumerate(line):
        p, q = line[i-1], line[(i+1) % len(line)]
        a, b = atan2(y-p[1],x-p[0]), atan2(q[1]-y,q[0]-x)
        angle = (b-a+pi) % (2*pi)-pi
        if not radius:
            t = a+angle/2
            h = offset/cos(angle/2)
            ring.append((x-h*sin(t),y+h*cos(t)))
        else:
            run = radius*tan(angle/2)
            cx, cy = x-run*cos(a)-radius*sin(a), y-run*sin(a)+radius*cos(a)
            n = max(1, round(angle*12/pi))
            for j in range(n+1):
                t = a+angle*j/n
                ring.append((cx+(radius-offset)*sin(t),cy-(radius-offset)*cos(t)))
    return ring


def die(o, face, line, radius, rows, union):
    """Closed tool. Only the drafted walls cross the skin of the blank."""
    verts = []
    for d, offset in rows:
        ring = outline(line, radius, offset)
        verts.extend(r.local(o, face.at(x/1000,y/1000,d/1000)) for x,y in ring)
    n = len(ring)
    sides = [list(reversed(range(n))),list(range(n,2*n))]
    for i in range(n):
        j = (i+1) % n
        sides.append([i,j,j+n,i+n])
    if Vector(face.u).cross(Vector(face.v)).dot(Vector(face.n))*(rows[1][0]-rows[0][0]) < 0:
        sides = [s[::-1] for s in sides]
    tool = bpy.data.meshes.new('press')
    tool.from_pydata(verts, [], sides)
    tool.update()
    (r.join if union else r.cut)(o, tool)
    split(o)


def field_mm(o, side, plane, room, depth, slope, clip=0, radius=0, sheet=0):
    """Positive depth mills in. Negative raises a pad, optionally pressing the back too."""
    axis = 'XYZ'.index(side[1])
    inward = 1 if side[0] == '-' else -1

    def xyz(u,v,d=0):
        p = [u,v]
        p.insert(axis, plane+inward*d)
        return tuple(q/1000 for q in p)

    line = clipped(rect(*room),clip) if isinstance(room,tuple) else turned(room)
    u,v = line[0]
    f = Face(xyz(u,v),xyz(u+1,v),xyz(u+1,v+1),xyz(u,v+1),inside=xyz(u,v,1))
    line = [(x-u,y-v) for x,y in line]
    if depth > 0:
        die(o,f,line,radius,[(-3,-3*slope/depth),(depth,slope)],False)
    else:
        h = -depth
        die(o,f,line,radius,[(1,-slope/h),(-h,slope)],True)
        if sheet:
            # Offset the two sloping walls along their normal by one gauge.
            off = sheet*(sqrt(1+(slope/h)**2)-slope/h)
            die(o,f,line,radius,[(sheet+2,off-2*slope/h),
                                 (sheet-h,off+slope)],False)


def tray(o):
    # Clipped ends of the two high cheeks. The centre fence supports the cells.
    stock(o, 0, [('x',-310,310,y,12655,d,-11)
                 for y,d in [(304,16),(536,-16)]])
    # The long bead runs clear of the battery feet. Press the ends up beside them.
    field_mm(o,'+Z',12557,(-272,272,491,518),-4,5,10,sheet=3)
    for sign in (-1,1):
        field_mm(o,'+Z',12557, (sign*224-54,sign*224+54,406,478),
                 -4,5,[10,10,24,24],sheet=3)
    # Leave the underside of the partition clear of the battery on insertion.
    field_mm(o,'-Y',533,(-276,276,12574,12625),-4.5,6,16,sheet=3)
    for side,x in [('-X',-303),('+X',303)]:
        field_mm(o,side,x,(321,429,12570,12639),-4,6,[12,12,24,12],sheet=3)
    finish(o)


def junction(o):
    # Ears taper to the three screw lands.
    stock(o,0,[('y',620,635,x,z,dx,dz)
               for x,dx in [(-235,10),(235,-10)]
               for z,dz in [(11715,8),(11755,-8)]] +
          [('y',620,635,x,11470,dx,7) for x,dx in [(-18,7),(18,-7)]])
    # The breaker rail lies flat across the web between the two pressings.
    field_mm(o,'-Y',626,(-157,157,11552,11624),-4,5,[20,20,11,11],sheet=4)
    field_mm(o,'-Y',626,(-121,121,11687,11731),-4,5,[0,0,14,14],sheet=4)
    for side,x in [('-X',-185),('+X',185)]:
        field_mm(o,side,x,(644,692,11560,11724),-4,5,[0,14,14,0],sheet=4)
    finish(o)


def lid(o):
    stock(o,.75,[('y',702,716,x,z,dx,dz)
                 for x,dx in [(-185,4),(185,-4)]
                 for z,dz in [(11530,4),(11755,-4)]])
    # Broad lower draw and a shallower brow above the three button apertures.
    field_mm(o,'+Y',712,(-155,155,11551,11636),-7,9,radius=26,sheet=4)
    field_mm(o,'+Y',712,(-132,132,11709,11741),-4,5,radius=14)
    finish(o)


def return_bar(o):
    stock(o,.75,[('y',685,701,-171,11552,10,10),
                 ('y',685,701,-50,11745,-5,-5),
                 ('y',685,701,-50,11720,-4,4),
                 ('y',685,701,171,11552,-5,5),
                 ('y',685,701,171,11566,-5,-5)])
    # Stiffen the free vertical reach, leaving the lower clip rail straight.
    field_mm(o,'+Y',696,(-167,-149,11574,11717),-3.6,3,6,sheet=6)
    field_mm(o,'+Y',696,(-142,-82,11724,11741),-3.2,3,6,sheet=6)
    finish(o)


def breaker_rail(o):
    stock(o,.8,[('y',625,642,x,z,dx,dz)
                for x,dx in [(-155,2.5),(155,-2.5)]
                for z,dz in [(11640,2.5),(11670,-2.5)]])
    # Long bedding relief between the screw pads, uninterrupted snap edges.
    field_mm(o,'-Y',630,(-129,129,11650.2,11659.8),2.7,1,radius=4.5)
    finish(o)


def feed_comb(o):
    stock(o,.6,[('z',11709,11718,x,y,dx,dy)
                for x,dx in [(-130,6),(130,-6)]
                for y,dy in [(655,6),(690,-6)]])
    # The long arm carries a pressed spine. The short end is supported by the lug.
    field_mm(o,'+Z',11715.5,(-39,40,661,683),-3,3,8)
    for side,x in [('-X',50),('+X',72)]:
        field_mm(o,side,x,(660,680,11720,11740),5,2,6)
    field_mm(o,'+Z',11745,(55,67,661,686),3,1.5,4)
    finish(o)


def feed_bar(o):
    stock(o,.65,[('y',691,706,x,z,dx,dz)
                 for x,dx in [(50,1.8),(72,-1.8)]
                 for z,dz in [(11715,1.8),(11918,-1.8)]])
    field_mm(o,'+Y',702,(54,68,11756,11881),-3.2,2.5,radius=6.5,sheet=6)
    finish(o)


def contact_bar(o):
    # Keep the original pierced sector and the spring contact annuli intact.
    for side,y in [('+Y',696),('-Y',690)]:
        field_mm(o,side,y,[(39,11935),(60,11931),(65,11950),
                           (60,11969),(39,11965)],1.36,.65)
    finish(o)


def branch_half(o):
    stock(o,1.6)
    # Pull the cheeks back beside the knob. The webs run to the two cable saddles.
    for x in (1052,1108):
        field_mm(o,'+Y',-759,(x-7,x+7,14094,14156),6,2.5,5)
    for side,z in [('-Z',14083),('+Z',14167)]:
        field_mm(o,side,z,(1051,1109,-779,-764),4,2,5)
    finish(o)


def tooth_plate(o):
    stock(o,.5)
    # Leave broad lands between the tapered gashes. Each row bites one cable.
    for z in (14105,14145):
        for x in (1072,1077.3,1082.7,1088):
            field_mm(o,'-Y',-776.5,(x-1.9,x+1.9,z-5,z+5),1.85,1.35)
    field_mm(o,'+Y',-771.5,(1070,1090,14099.5,14114),1.25,.7,4)
    field_mm(o,'+Y',-771.5,(1070,1090,14136,14150.5),1.25,.7,4)
    finish(o)


def foot(o):
    stock(o,.9,[('x',1390,1414,871.5,14800,5,5),
                ('x',1390,1414,958.5,14800,-5,5)])
    # Tapered recess down the hanging leg. Leave full thickness over both magnets.
    field_mm(o,'-X',1398,[(893,14809),(937,14809),(950,14839),
                          (950,14852),(880,14852),(880,14839)],5,3)
    for y in (880,935):
        field_mm(o,'+Z',14862,(1409,1456,y,y+15),3.2,1.6,5)
    field_mm(o,'+Z',14862,(1450,1461,902,928),3.2,1.6,4)
    finish(o)


def spring(o):
    # Two saw passes divide the socket into four long cantilever fingers.
    for x,X,y,Y in [(1475,1505,914.5,915.5),(1489.5,1490.5,900,930)]:
        r.cut(o,r.solid('box',x/1000,X/1000,y/1000,Y/1000,14.994,15.046,on=o))
        split(o)
    field_mm(o,'+X',1505,(908,922,14900,14929),4,1.5,4)
    finish(o)


def earth(o):
    stock(o,0,[('y',-560,-547,-475.5,11703,6,-6),
               ('y',-560,-547,-449.5,11703,-6,-6),
               ('y',-580,-569,-448.9,11488.5,6,6),
               ('y',-580,-569,-425.1,11491.5,-6,5)])
    # A broad crown in the braid, ending before either crimp. Use the actual
    # sloping face, including the sideways run from one screw to the other.
    a = Vector((-.4744,-.5555,11.6586))
    b = Vector((-.4507,-.5555,11.6624))
    d = Vector((-.4569,-.5775,11.5486))
    f = Face(a,b,b+d-a,d,inside=(-.4743,-.5505,11.6576))
    die(o,f,clipped(rect(3,21,12,99),6),0,[(1,-1.6),(-2.8,4.5)],True)
    field_mm(o,'-Y',-556,(-468,-456,11667,11676),-2.3,1.7,3)
    finish(o)


def link(o):
    stock(o,.38,[('z',12632,12642,x,y,dx,dy)
                 for x,dx in [(-32,2),(32,-2)]
                 for y,dy in [(369,2),(381,-2)]])
    # Coin the bridge below the retaining strap. The underside stays flush.
    field_mm(o,'+Z',12639,(-16,16,370,380),1.35,1,radius=4.5)
    finish(o)


r.shape(461, tray)
r.shape(183, junction)
r.shape(188, lid)
r.shape(187, return_bar)
r.shape(185, breaker_rail)
r.shape(186, feed_comb)
r.shape(182, feed_bar)
r.shape(181, contact_bar)
r.shape('193-B', branch_half)
r.shape('193-C', tooth_plate)
r.shape('198-A', foot)
r.shape('198-D', spring)
r.shape(199, earth)
r.shape(463, link)
r.finish()
