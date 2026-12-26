"""Rear cockpit upholstery, stick covers, pedal and harness fittings. mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from math import atan2, ceil, copysign, cos, pi, sin, tan

r = Run('chest_plates_14')
r.plain(578, 'The door skin supports the entire back of the handle strip.', '+Y')
r.plain(572, 'The stepped back wraps the window frame on both hands.', '-Y')
r.plain(576, 'The roof board beds against the transverse roof support.', '+Z')
r.as_drawn(759, 'A fitted parallel key, enclosed on every face by the shaft and yoke.')
r.as_drawn(766, 'Both faces of the lining run full width between the disc and cheek.')


# Tangent profiles and through-cut dies as on the other cockpit panels.
def split_folds(o):
    if folded(o.data):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def finish(o, *seats):
    split_folds(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for edge in bm.edges:
        if edge.calc_face_angle(0) > 17*pi/180:
            edge.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

    def ground(p, n):
        for side, plane in seats:
            i = 'XYZ'.index(side[1])
            if n[i]*(1 if side[0] == '+' else -1) > .9999 and abs(p[i]*1000-plane) < .05:
                return True
        return False

    if seats:
        r.paint(o, 'K.Steel', ground)


def rect(a, b, c, d):
    return [(a,c), (b,c), (b,d), (a,d)]


def path(line, radius, steps):
    """CCW tangent points and outward normals, with fixed arc centres."""
    def bearing(a, b):
        return atan2(b[1]-a[1], b[0]-a[0])

    for i,(x,y) in enumerate(line):
        a = bearing(line[i-1], line[i])
        b = bearing(line[i], line[(i+1) % len(line)])
        sweep = (b-a+pi) % (2*pi)-pi
        if not radius:
            mid = a+sweep/2
            yield x, y, sin(mid)/cos(sweep/2), -cos(mid)/cos(sweep/2)
            continue
        rad = copysign(radius, sweep)
        run = rad*tan(sweep/2)
        cx = x-run*cos(a)-rad*sin(a)
        cy = y-run*sin(a)+rad*cos(a)
        count = max(1, ceil(abs(sweep)*2*steps/pi-1e-8))
        for j in range(count+1):
            t = a+sweep*j/count
            nx, ny = sin(t), -cos(t)
            yield cx+rad*nx, cy+rad*ny, nx, ny


def loft(o, rows, forward):
    """Travel along the cross product of the outline axes for forward = 1."""
    n = len(rows[0])
    assert all(len(row) == n for row in rows)
    verts = [r.local(o, p) for row in rows for p in row]
    faces = [list(reversed(range(n))), list(range(len(verts)-n, len(verts)))]
    for k in range(0, len(verts)-n, n):
        for i in range(n):
            a, b = k+i, k+(i+1)%n
            faces.append([a,b,b+n,a+n])
    if forward < 0:
        faces = [f[::-1] for f in faces]
    die = bpy.data.meshes.new('section')
    die.from_pydata(verts, [], faces)
    die.update()
    return die


def field(o, side, station, room, depth, radius, draft, steps=8,
          clip=0, raised=False, inset_mm=0):
    """Room at the work surface. Continue the die's slope through the skin."""
    axis = 'XYZ'.index(side[1])
    inward = 1 if side[0] == '-' else -1

    def xyz(u,v,d=0):
        p = [u,v]
        p.insert(axis, station+inward*d)
        return tuple(a/1000 for a in p)

    line = clipped(rect(*room), clip) if isinstance(room, tuple) else turned(room)
    u,U = min(x for x,y in line), max(x for x,y in line)
    v,V = min(y for x,y in line), max(y for x,y in line)
    f = Face(xyz(u,v), xyz(U,v), xyz(U,V), xyz(u,V), inside=xyz(u,v,1))
    outline = list(path(line, radius, steps))
    levels = [(-depth,draft), (1,-draft/depth)] if raised else [
        (-10,-10*draft/depth), (depth,draft)]
    rows = [[f.at((x-u-nx*(inset_mm+s))/1000, (y-v-ny*(inset_mm+s))/1000, d/1000)
             for x,y,nx,ny in outline] for d,s in levels]
    # YZ, XZ and XY face +X, -Y and +Z respectively.
    die = loft(o, rows, inward*(-1 if axis == 1 else 1))
    split_folds(o)
    if raised:
        r.join(o, die)
    else:
        r.cut(o, die)
    split_folds(o)


def pad(o, axis, front, back, bounds, seams, across=False, lands=(), corner=False):
    """Cockpit pad construction. Pull the leather down between long rolls.
    The backs stop at the board datum, including the return into the window."""
    x,X,y,Y = bounds
    inward = 1 if back > front else -1
    scale = min(1, (abs(back-front)-6.5)/9)
    verts, faces, ids = [], [], {}

    def point(a,b,w):
        key = (a,b,w)
        if key not in ids:
            p = [a,b]
            p.insert(axis,w)
            ids[key] = len(verts)
            verts.append(r.local(o, tuple(c/1000 for c in p)))
        return ids[key]

    def skin(line,h):
        return [point(a,b,front+inward*h*scale) for a,b in line]

    def stitch(one,two):
        for i in range(len(one)):
            faces.append((one[i-1], one[i], two[i], two[i-1]))

    if corner:
        # The short leg goes another 9.5 behind the board. Ease only the free edge.
        edge = [(x,back-6.5), (x+1,back-8.5), (x+3,back-9.5),
                (599.5,back-9.5), (599.5,back), (X,back)]
        lo,hi = [[point(u,v,w) for u,w in edge] for v in (y,Y)]
        for i in range(1,len(edge)):
            faces.append((lo[i-1],lo[i],hi[i],hi[i-1]))
    else:
        base = [point(a,b,back) for a,b in rect(x+1,X-1,y+1,Y-1)]
        faces.append(base)
        sides = [point(a,b,back-inward) for a,b in rect(x,X,y,Y)]
        stitch(base,sides)

    # Rolled edge, cord and ditch. The narrow strips keep the cord inside
    # the outermost 3 mm where the window rubber bears on the side.
    hem = [(0,3), (.6,1.7), (1.8,.65), (3,.15), (4.6,0), (6,.25),
           (7.4,.95), (8.6,2.2), (9.4,4.5), (10,7)]
    if axis == 2:
        # Broad flat ears bed on the window pads. The piping turns
        # inside them, in line with the front half of the roof.
        hem3 = [(0,0,.4),(19,1.5,.4),(20.5,2,.3),(22,3,0),
                (23.5,5,.25),(25,7,.95),(26,8.6,2.2),(27,9.4,4.5),(27.5,10,7)]
    else:
        hem3 = [(i,i,h) for i,h in hem]
    rims = [skin(rect(x+i,X-i,y+j,Y-j),h) for i,j,h in hem3]
    if corner:
        a,b,c,d = rims[0]
        faces.extend([lo+[b,a],hi+[c,d],(lo[0],a,d,hi[0]),(lo[-1],b,c,hi[-1])])
    else:
        stitch(sides,rims[0])
    for one,two in zip(rims,rims[1:]):
        stitch(one,two)

    margin = 28.5 if axis == 2 else 12
    us,vs = [x+margin,X-margin], [y+12,Y-12]
    if across:
        vs[1:1] = seams
    else:
        us[1:1] = seams
    sides = [[(u,vs[0]) for u in us], [(us[-1],v) for v in vs],
             [(u,vs[-1]) for u in us[::-1]], [(us[0],v) for v in vs[::-1]]]
    for i,line in enumerate(sides):
        faces.append([rims[-1][i],rims[-1][(i+1)%4]]+skin(line[::-1],9))

    # The crown turns more slowly across the broad rolls. Clip the corners
    # progressively so the creases soften as they leave the stitching.
    for j,(b,B) in enumerate(zip(vs,vs[1:])):
        for i,(a,A) in enumerate(zip(us,us[1:])):
            ring = skin(rect(a,A,b,B),9)
            run = min(62,(A-a)*.46,(B-b)*.46)
            pillow = [(1,8.9),(2.5,8.4),(5,6.9),(8,5.8),(.23*62,4.5),
                      (22,3.45),(31,2.5),(41,1.55),(53,.44),(62,0)]
            turns = [(d*run/62,h) for d,h in pillow]
            if j in lands:
                turns = [(2,8),(4,4),(6,1),(8,0)]
            for d,h in turns:
                line = rect(a+d,A-d,b+d,B-d)
                two = skin(clipped(line, min(9,1.2+d*.25)),h)
                if len(ring)==4:
                    for k in range(4):
                        faces.append((ring[k],two[2*k],two[2*k+1]))
                        faces.append((ring[k-1],ring[k],two[2*k],two[2*k-1]))
                else:
                    stitch(ring,two)
                ring = two
            faces.append(ring)
    mesh = bpy.data.meshes.new('sewn rolls')
    mesh.from_pydata(verts,[],faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    r.swap(o,mesh)
    split_folds(o)


def roof_pad(o):
    # Continue the nine rolls of the forward roof panel across the joint.
    pad(o,2,14631,14648.5,(-599,599,-449.5,224),
        [-570.5+1141*i/9 for i in range(1,9)])
    finish(o)


def rear_pad(o):
    # The wide centre panel lines up with the air inlet in the pad above.
    pad(o,1,-431,-449.5,(-580,580,12672,13599),[-432,-296,-160,160,296,432])
    field(o,'-Y',-449.5,(-530,530,12938,13520),3.4,60,8,14)
    finish(o)


def vent_pad(o):
    pad(o,1,-431,-449.5,(-580,580,13601,14628),[-432,-296,-160,160,296,432])
    field(o,'-Y',-449.5,(-530,530,13712,14194),3.4,60,8,10)
    # One closed annular die draws in the leather round the bound vent.
    # Leave the last 8 mm of the crown level all the way to the bore.
    bm = bmesh.new()
    rows = []
    for rad_mm, y in [(70,-426),(77,-435),(82,-436),(86,-435),(96,-426)]:
        rows.append([bm.verts.new(r.local(o,(rad_mm*cos(i*pi/16)/1000,
                     y/1000,14.3+rad_mm*sin(i*pi/16)/1000))) for i in range(32)])
    for a,b in zip(rows,rows[1:]+rows[:1]):
        for i in range(len(a)):
            bm.faces.new((a[i-1],a[i],b[i],b[i-1]))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    die = bpy.data.meshes.new('vent binding')
    bm.to_mesh(die)
    bm.free()
    die.update()
    r.cut(o,die)
    split_folds(o)
    r.holes(o)
    finish(o)


def door_pad(o):
    # Long bolsters above and below the grip. Two compressed lands are
    # full thickness for the screws and the feet of the handle.
    pad(o,1,920.5,934.5,(481,579,13000,14400),
        [13502,13610,13790,13898],across=True,lands=(1,3))
    r.holes(o)
    finish(o)


def corner_pad(o):
    pad(o,1,-402,-419.5,(580.5,679,13302,14448),[],corner=True)
    finish(o)


def blank(o,edge,*corners,least=0):
    r.body(o)
    split_folds(o)
    for axis,lo,hi,u,v,du,dv in corners:
        line = [(u-du,v-dv), (u+2*du,v-dv), (u-du,v+2*dv)]
        r.cut(o,r.solid('prism',[(x/1000,y/1000) for x,y in turned(line)],
                        axis,lo/1000,hi/1000,on=o))
        split_folds(o)
    broken(o,edge/1000,least=least/1000)
    split_folds(o)
    r.holes(o)
    split_folds(o)


def headrest(o):
    blank(o,1.8, *[('y',-340,-290,135*k,13925,-14*k,-14) for k in (-1,1)],
          *[('y',-340,-290,135*k,13755,-7*k,7) for k in (-1,1)])
    # Bell out above the ends of the two blind holes, leaving the post
    # sockets full width. The top return of the cushion hooks over the lip.
    back = [(-87,13768),(87,13768),(87,13805),(121,13833),
            (121,13890),(-121,13890),(-121,13833),(-87,13805)]
    field(o,'-Y',-327,back,9,14,3.5,8)
    field(o,'-Z',13755,(-82,82,-322,-308),7,6,1.8,6)
    for side,x in [('-X',-135),('+X',135)]:
        field(o,side,x,(-322,-308,13778,13901),6,6,2,6)
    finish(o,('+Y',-303),('+Z',13925))


def top_cover(o):
    # Keep the boot rim circular and the two rows of screws on the sheet.
    # The pressing flares towards the free edge, away from the boot.
    blank(o,.38,('z',13148,13168,546,62,-12,12),
          ('z',13148,13168,546,238,-12,-12))
    swage = [(459,106),(536,94),(536,206),(459,194)]
    field(o,'+Z',13155,swage,5.8,15,7,9,raised=True)
    field(o,'-Z',13152,swage,4.5,15,5.5,9,inset_mm=5.6)
    finish(o)


def end_cover(o):
    # Leave both folded returns and the cheek tracks completely undrawn.
    # The deep rib narrows towards the lower fold.
    blank(o,.32)
    swage = [(403,12994),(473,12994),(481,13134),(395,13134)]
    field(o,'+Y',237,swage,7,19,10,13,raised=True)
    field(o,'-Y',234.2,swage,5.5,19,8,13,inset_mm=6.5)
    finish(o)


def shaft_bracket(o):
    blank(o,.85,('x',232,254,754,12775,4,-4),('x',232,254,810,12775,-4,-4))
    # The web fans out to the foot. Both cheeks run up the sides of
    # the bearing boss, below the heel plate's narrow register.
    cheek = [(760,12697),(804,12697),(802,12733),(798,12734),
             (789,12728),(775,12728),(766,12734),(762,12733)]
    for side,x in [('-X',238),('+X',248)]:
        field(o,side,x,cheek,3.2,3,1.1,10)
    finish(o)


def lining(o):
    # Only ease the outside diameter on the disc side. Keep the driving
    # dogs square and leave the two full rubbing tracks parallel.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    edges = [e for e in bm.edges if all(
        abs((v.co+o.location).x-.357)<.00001 and
        math.hypot((v.co+o.location).y-.150,(v.co+o.location).z-13.075)>.033
        for v in e.verts)]
    bmesh.ops.bevel(bm,geom=edges,offset=.00045,segments=1,affect='EDGES')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    finish(o)


def shaft_key(o):
    # The longer lead is on the side dropped into the shaft first.
    blank(o,.26,('x',425,465,147,13082,.72,.72),
          ('x',425,465,153,13082,-.72,.72))
    finish(o)


def strap_lock(o):
    # Take the actual inclined back out of the blank. The draw follows
    # that plane, without shifting either side of the snap bar.
    r.body(o)
    split_folds(o)
    back = max((f for f in o.data.polygons if f.normal.y<-.95), key=lambda f:f.area)
    pts = [o.data.vertices[i].co+o.location for i in back.vertices]
    p = min(pts,key=lambda q:q.x+q.z)
    along = Vector((1,0,0))
    up = back.normal.cross(along).normalized()
    face = Face(p,p+.030*along,p+.030*along+.016*up,p+.016*up,
                inside=p-.001*back.normal)
    broken(o,.00032)
    split_folds(o)
    outline = list(path(rect(3,27,3,13),4,8))
    rows = [[face.at((x-k*nx)/1000,(y-k*ny)/1000,d/1000)
             for x,y,nx,ny in outline] for d,k in [(-2,-2),(.9,.9)]]
    r.cut(o,loft(o,rows,-1))
    finish(o)


def latch(o):
    # Clip the leading corners. Leave solid metal beneath the four ramps
    # and keep the circular spring seat intact between the rear shoulders.
    blank(o,.29,*[('y',197,214,k*38,13030,-k*6,6) for k in (-1,1)],
          *[('y',197,214,k*38,13097,-k*9,-9) for k in (-1,1)],least=7)
    for k in (-1,1):
        side = [(k*x,z) for x,z in [(16,13054),(31,13054),(31,13076),(21,13076)]]
        field(o,'+Y',204,clipped(turned(side),3),1.08,0,1.2)
    field(o,'-Y',201,(-22,22,13080,13091),1.05,0,1.1,clip=4)
    finish(o)


r.shape(576,roof_pad)
r.shape(573,rear_pad)
r.shape(574,vent_pad)
r.shape(578,door_pad)
r.shape(572,corner_pad)
r.shape(732,headrest)
r.shape('779-C',top_cover)
r.shape('779-D',end_cover)
r.shape(784,shaft_bracket)
r.shape(766,lining)
r.shape(759,shaft_key)
r.shape(743,strap_lock)
r.shape(745,latch)
r.finish()
