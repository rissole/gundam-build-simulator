"""Telescopic shutter, seam fittings and lead retainers. Dimensions in robot mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from math import atan2, ceil, copysign, cos, hypot, pi, sin, sqrt, tan

r = Run('chest_plates_12')
r.relieve('907-S', 996)
r.plain(997, 'The mounting end beds on both channels and passes under the moving plate.', '-Y +Y')
r.plain('906-F', 'The spring must lie flat below the shelf and against the cable and hook.', '-Z +Z')
r.plain('918-B', 'Both armour plates register on the same face across the seam.', '+Y')

X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
S, C = 3/sqrt(73), 8/sqrt(73)
UP = (0,S,C)
FRONT = (0,C,-S)


def mm(p):
    return tuple(t/1000 for t in p)


def plane(p, u, v, into):
    """An orthogonal shop datum. The two directions need not be unit vectors."""
    def along(direction):
        return mm([a+100*b/hypot(*direction) for a,b in zip(p,direction)])
    return Face(mm(p), along(u), along(v), inside=along(into))


def split_folds(o):
    if folded(o.data):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>3])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def stock(o):
    r.body(o)
    split_folds(o)


def drill(o, edge=0, least=0):
    if edge:
        broken(o, edge/1000, least=least/1000)
        split_folds(o)
    r.holes(o)
    split_folds(o)


def finish(o, limit):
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
    triangles = sum(p.loop_total-2 for p in o.data.polygons)
    print(f'    {o.name}: {triangles} triangles, target <= {limit*95//100} of {limit}')


def prism(o, axis, a, b, line, add=False):
    die = r.solid('prism', [mm(p) for p in turned(line)], axis, a/1000, b/1000, on=o)
    (r.join if add else r.cut)(o, die)
    split_folds(o)


def profile(line, radius, steps):
    """CCW tangent paths and their outward normals. Both rings share arc centres."""
    for i,(x,y) in enumerate(line):
        px,py = line[i-1]
        qx,qy = line[(i+1) % len(line)]
        a,b = atan2(y-py,x-px), atan2(qy-y,qx-x)
        sweep = (b-a+pi) % (2*pi)-pi
        if not radius:
            t = a+sweep/2
            k = 1/cos(sweep/2)
            yield x,y,k*sin(t),-k*cos(t)
            continue
        rad = copysign(radius, sweep)
        run = rad*tan(sweep/2)
        cx = x-run*cos(a)-rad*sin(a)
        cy = y-run*sin(a)+rad*cos(a)
        n = max(1,ceil(abs(sweep)*2*steps/pi-1e-8))
        for j in range(n+1):
            t = a+sweep*j/n
            nx,ny = sin(t),-cos(t)
            yield cx+rad*nx,cy+rad*ny,nx,ny


def mill(o, face, room, depth, radius, draft, steps=9, clip=0, raised=False):
    """Dimensions at the skin, with no ring on it. Opposite caps wind oppositely."""
    if isinstance(room, tuple):
        a,b,c,d = room
        line = clipped([(a,c),(b,c),(b,d),(a,d)], clip)
    else:
        line = turned(room)
    path = list(profile(line,radius,steps))
    rings = [(-depth,draft),(1.2,-1.2*draft/depth)] if raised else [
        (-10,-10*draft/depth),(depth,draft)]
    verts = [r.local(o, face.at((u-k*nx)/1000, (v-k*ny)/1000, w/1000))
             for w,k in rings for u,v,nx,ny in path]
    n = len(path)
    faces = [list(reversed(range(n))), list(range(n,2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append([i,j,j+n,i+n])
    if Vector(face.u).cross(Vector(face.v)).dot(Vector(face.n)) < 0:
        faces = [f[::-1] for f in faces]
    die = bpy.data.meshes.new('shutter die')
    die.from_pydata(verts, [], faces)
    die.update()
    (r.join if raised else r.cut)(o, die)
    split_folds(o)


def channel(o, x, backs):
    # Both channels run on the same 3:8 line. Use the two gaps outside
    # the strap beds, keeping the whole section at the stop and cross pin.
    stock(o)
    gaps = [(11764,11812), (12200,12412)]
    for lo,hi in gaps:
        prism(o, 'y', 1050,1440, [(x-5,lo-9),(x+4.5,lo+9),
                                   (x+4.5,hi-9),(x-5,hi+9)])
    drill(o, .85)

    # Neither mill enters the 6 mm web. The front and rear lips retain
    # 10*C - 2.95 = 6.41 and 8*C - 1.2 = 6.29 behind their troughs.
    front = plane((x,1117.5,11700), X, UP, (0,-1,0))
    rear = plane((x,1069.5,11700), X, UP, FRONT)
    for lo,hi in gaps:
        mill(o, front, (11,22,(lo-11700)/C,(hi-11700)/C), 2.95,5,1.15,12)
    for lo,hi in backs:
        mill(o, rear, (11,22,(lo-11700)/C,(hi-11700)/C), 1.2,5,.55,12)

    # Grind just the opposed roller ways, not the parallel bolt lands.
    def ways(p,n):
        w = p[1]*1000-1069.5-.375*(p[2]*1000-11700)
        dot = C*n[1]-S*n[2]
        return (abs(w-8)<.08 and dot>.9999) or (abs(w-38)<.08 and dot<-.9999)
    r.paint(o, 'K.Steel', ways)
    finish(o, 1870)


def fixed_channel(o):
    # The two pairs of rear tie screws interrupt the shallow return.
    channel(o, 635, [(11921,11996),(12057,12412)])


def middle_slide(o):
    # Both roller pins pierce the web, leaving the back return continuous.
    channel(o, 603, [(11764,12412)])


def inner_slide(o):
    stock(o)
    drill(o, .85)
    # 37.45 wide normal to the run. Keep the notched heel, the two
    # screw stations, the hook, the tape peg and the top pin at full gauge.
    # Opposing flutes leave a 6.4 web and 7.7 shoulders.
    for x,dx in [(588,1),(600,-1)]:
        cheek = plane((x,1142.5,11820), FRONT, UP, (dx,0,0))
        for lo,hi in [(11974,12132),(12243,12314),(12452,12600)]:
            mill(o, cheek, (-11,11,(lo-11820)/C,(hi-11820)/C), 2.8,10,1.1,11)
    finish(o, 1870)


def knee_strip(o):
    stock(o)
    # A single spine bridges the change of rake on the free (-X) side.
    # The last edge of the section is buried in both leaves. The actual
    # offset at the knee and the two armour seats are left as drawn.
    section = [(1465.7,-8),(1462,-8),(1456.7,-5),(1461.98,6),
               (1469.3,10),(1473,10)]
    prism(o, 'y', -187,467, [(x,12300+z) for x,z in section], add=True)
    drill(o)
    # Keep the narrow crown solid across the knee.
    finish(o, 1020)


def seam_strap(o):
    stock(o)
    drill(o, .75)
    # 456 by 100 on the back, with the bolt pairs at 54.5 and 401.5.
    # The long diagonal shoulders leave extra metal at opposite bolts.
    back = plane((780.1,2144.9,13951.5), (5,-1,0), (1,5,104), (1,5,-.25))
    mill(o, back, [(75,28),(97,13),(374,13),(381,24),
                   (381,72),(359,87),(82,87),(75,76)], 3.35,10,1.4,16)
    finish(o, 1020)


def middle_strap(o):
    stock(o)
    # Full width across 603..665 and at both stand-offs. Run the two
    # edge mills right through the stock to form the swept neck between.
    prism(o, 'y', 1220,1346, [(660,12025),(700,12076),(775,12076),(820,12025)])
    prism(o, 'y', 1220,1346, [(660,12185),(709,12134),(799,12134),(846,12185)])
    prism(o, 'y', 1220,1346, [(850,12026),(895,12026),(895,12081)])
    drill(o, .65, least=50)
    # The front passes under the moving plate. Stiffen the free back
    # between the end of the channels and the lower stud.
    back = plane((0,1243.125,12035), X, UP, FRONT)
    mill(o, back, [(678,52),(776,52),(815,72),(815,96),
                   (710,96),(678,81)], 4.2,10,2.6,12, raised=True)
    finish(o, 1080)


def bottom_strap(o):
    stock(o)
    # The outboard edge runs back to the offset upper hang stud. Stop
    # the two mitres beyond the complete channel bed at X664.
    prism(o, 'y', 1150,1245, [(666,11829),(725,11829),(725,11893)])
    prism(o, 'y', 1150,1245, [(691,11982),(725,11982),(725,11948)])
    drill(o, .65)
    front = plane((0,1176.125,11835), X, UP, (0,-1,0))
    # Stud centres on this face are (646.6,31.2) and (674.5,127.3).
    mill(o, front, [(609,56),(655,52),(690,78),(690,105),
                    (630,105),(609,86)], 2.2,10,1,14)
    # Relieve only the centre of the 603..632 running land. On the
    # other side of the fixed channel, hollow the unsupported tip.
    # Opposite the front pocket the web is 7.49 - 2.2 - 1.9 = 3.39.
    back = plane((0,1168.125,11835), X, UP, FRONT)
    mill(o, back, (613.25,621.75,17,132), 1.9,3.8,.75,8)
    mill(o, back, (675,702,59,104), 1.9,11,.95,8)
    finish(o, 1080)


def lead_cover(o):
    stock(o)
    # The hook and cable need all 1.8 of the flat spring. Limit the bead
    # and thumb pad together to less than 30% of the 27,029 mm3 blank.
    # Start ahead of the sleeve sweep at Y933.6 and stop before the shelf.
    top = plane((0,0,15180), X, Y, (0,0,-1))
    mill(o, top, (1483.5,1496.5,944,1154), 2.8,6,2.8,10, raised=True)
    # Short transverse purchase on the outside of the snap, clear of the bend.
    tab = plane((0,886.6,0), X, Z, Y)
    mill(o, tab, (1476,1504,15155,15172), 2.7,6,2.3,7, raised=True)
    drill(o)
    finish(o, 420)


def wear_shoe(o):
    stock(o)
    drill(o)
    # Relieve the hook bed between the press studs. The skew oil well on
    # the running surface keeps long unbroken lands down both rail edges.
    bed = plane((0,0,15130), X, Y, (0,0,-1))
    sole = plane((0,0,15120), X, Y, Z)
    mill(o, bed, (848,892,978,1102), 2.15,19,1.25,7)
    mill(o, sole, [(832,1004),(864,976),(906,976),(906,1076),
                    (874,1104),(832,1104)], 2.35,0,1.6)
    finish(o, 420)


def web_clip(o):
    stock(o)
    drill(o)
    # The tube and the inside spring gap stay continuous. Recess the two
    # outer cheeks in their own 45-degree frame, stopping below the throat.
    for x,dx in [(-1314,1),(-1276,-1)]:
        cheek = plane((x,1309.5,13492.5), (0,1,1), (0,-1,1), (dx,0,0))
        mill(o, cheek, (3.2,18.6,3.4,20.6), 1.65,0,.85,
             clip=(2,4.8,4.8,2))
    finish(o, 420)


def stop_block(o):
    stock(o)
    # Break only the entry end. Neither cutter reaches the rubber seat
    # or the cheek recesses, which begin 1.4 above the chamfers.
    prism(o, 'y', 1084,1128, [(600,11730.6),(600,11721),(609.6,11721)])
    prism(o, 'y', 1084,1128, [(628,11730.6),(618.4,11721),(628,11721)])
    drill(o)
    # Thumb scallops in the offered cheek rooms. The central 13.2
    # contains the 6.8 blind tapping with 3.2 of steel either side.
    for x,dx in [(604,1),(624,-1)]:
        cheek = plane((x,0,0), Y, Z, (dx,0,0))
        mill(o, cheek, (1099,1112,11728,11742), 3.4,5.8,1.2,7)
    finish(o, 480)


def snap_leaf(o):
    stock(o)
    # Keep the front nose square under the stud. Two short side lands
    # stiffen the tip beside the deeper central run-out of the spring.
    prism(o, 'x', 946,967, [(1316,12038.1),(1330,12046),(1316,12046)])
    prism(o, 'x', 952.3,960.9, [(1316,12036.7),(1332.25,12046),(1316,12046)])
    drill(o)
    finish(o, 420)


r.shape(959, fixed_channel)
r.shape(960, middle_slide)
r.shape(963, inner_slide)
r.shape('978-D', knee_strip)
r.shape('918-B', seam_strap)
r.shape(997, middle_strap)
r.shape(996, bottom_strap)
r.shape('906-F', lead_cover)
r.shape('907-S', wear_shoe)
r.shape('906-J', web_clip)
r.shape(961, stop_block)
r.shape('979-B', snap_leaf)
r.finish()
