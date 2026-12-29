import sys
sys.path.insert(0, 'models/arms/src')
from arms import *
import math

r = Run('arms_bone_box')
r.relieve(151, 155, 159)
r.plain(153, 'full thickness behind the rear lifting lug', '+Y')
r.plain(158, 'full thickness behind the front lifting lug', '-Y')
r.plain(159, 'the roll ring bolts here', '-Z')


def field(o, axis, face, depth, outline, draft=2):
    """Draft a polygon from its mouth to its floor. Wall coordinates run down the arm."""
    points = [Vector(p) for p in outline]
    winding = math.copysign(1,sum(points[i-1].cross(p) for i,p in enumerate(points)))
    bm = bmesh.new()
    loops = []
    for level, shrink in ((-1, -draft / abs(depth)), (abs(depth), draft)):
        loop = []
        for i, p in enumerate(points):
            a = (points[i-1] - p).normalized()
            b = (points[(i+1) % len(points)] - p).normalized()
            if 1+a.dot(b) < .00001 or (axis==0 and abs(depth)==3):
                u,v = p + Vector((a.y-b.y,b.x-a.x))*(winding*shrink/(1-a.dot(b)))
            else:
                u, v = p + (a+b) * (shrink / (1+a.dot(b)))
            w = face - math.copysign(1, depth) * level
            xyz = ((w,u,-v), (u,w,-v), (u,v,w))[axis]
            loop.append(bm.verts.new(r.local(o, Vector(xyz)*.001)))
        loops.append(loop)
        bm.faces.new(loop)
    top, base = loops
    for i in range(len(top)):
        bm.faces.new([top[i-1], top[i], base[i], base[i-1]])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new('draft')
    bm.to_mesh(mesh)
    bm.free()
    tool = bpy.data.objects.new('core', mesh)
    bpy.context.collection.objects.link(tool)
    r.cut(o, tool)


def chamfer(o, axis, u, v, lo, hi, width=2.5, lower=False):
    """Cut a 45-degree wedge parallel to axis, in XY, XZ or YZ (mm)."""
    # field uses downward distances on vertical planes and starts 1 mm proud.
    if axis != 2:
        v = -v
    du = math.copysign(1, u)
    dv = 1 if lower or axis == 2 and v > 0 else -1
    field(o, axis, hi-1, hi-1-lo,
          [(u+du, v+dv), (u-du*(width+1), v+dv), (u+du, v-dv*(width+1))], 0)


def rim(o, x, y, top, bottom, gap, width=2.5, rear_only=False):
    for sx in (-x,x):
        for sy in (-y,y):
            chamfer(o,2,sx,sy,bottom-1,top+1,width)
    for axis, extent, span in ((0,y,x),(1,x,y)):
        for side in (-extent,extent):
            stop = gap if not rear_only or (axis == 0 and side < 0) else 0
            runs = [(-span-1,-stop),(stop,span+1)] if stop else [(-span-1,span+1)]
            for lo,hi in runs:
                chamfer(o,axis,side,top,lo,hi,width)
                chamfer(o,axis,side,bottom,lo,hi,lower=True)


def clipped(l, h, t, b, c=12):
    return [(l+c,t),(h-c,t),(h,t+c),(h,b-c),(h-c,b),(l+c,b),(l,b-c),(l,t+c)]


def bay(o, axis, face, depth, l, h, t, b, brace=0):
    if not brace:
        field(o, axis, face, depth, clipped(l,h,t,b,min(16,(h-l)*.22,(b-t)*.22)))
        return
    # Opposed haunches leave a diagonal strut between cross rails.
    for sign in (-1,1):
        mid = (t+b)/2
        s = brace*sign
        def point(x, y):
            return ((l+h)/2+x*s, mid+y*sign)
        x, y = (h-l)/2, (b-t)/2
        field(o, axis, face, depth, [point(-x+32,-y),point(x-16,-y),
              point(x,16-y),point(x,y-32),point(x-12,y-26),point(26-x,12-y)])


def crown(o, side):
    chamfer(o,1,150*side,-450,-135,135)
    chamfer(o,2,150*side,-150,-1551,-449)
    bay(o,0,150*side,6.5*side,-116,94,493,638,1)
    bay(o,0,130*side,-6*side,-116,95,494,636)
    bay(o,0,150*side,6.5*side,-116,94,682,781)
    bay(o,0,130*side,-6*side,-116,94,684,817,-1)


def outer(o):
    r.body(o)
    crown(o,1)
    for face,d in [(150,6.5),(130,-6)]:
        bay(o,0,face,d,-116,94,1342,1442)
        field(o,0,face,d,[(-111,1084),(-97,1068),(38,1068),(53,1083),
                          (53,1198),(38,1214),(-99,1214),(-111,1202)])
    bay(o,0,130,-6,-72,16,868,916)
    bay(o,0,130,-6,-43,43,981,1049)
    # Two arcuate shoulders bound the machined mounting land.
    for direction in (-1,1):
        def arc(radius):
            return [(y,1070+direction*math.sqrt(radius**2-min(y*y,96**2)) - (max(0,-y-96)*1.05 if direction<0 else 0))
                    for y in (-144,-96,-48,0,48,96,144)]
        field(o,0,150,3,arc(267)+arc(274)[::-1],.8)
    r.holes(o)
    split_faces(o)
    r.paint(o,'K.Steel',lambda p,n: n.x>.999 and p.x>.14995
            and .805 < -p.z < 1.335 and math.hypot(p.y,p.z+1.07)<.285)


def split_faces(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>4])
    bm.to_mesh(o.data)
    bm.free()


def inner(o):
    r.body(o)
    crown(o,-1)
    for face,d in [(-150,-6.5),(-130,6)]:
        bay(o,0,face,d,-116,94,846,924)
        bay(o,0,face,d,-116,94,977,1213,1 if d>0 else -1)
        bay(o,0,face,d,-116,94,1266,1442,-1 if d>0 else 1)
    field(o,0,-130,6,[(-46,1466),(-37,1457),(1,1457),(10,1466),
                        (10,1488),(6,1496),(-3,1502),(-33,1502),(-42,1496),(-46,1488)])
    r.holes(o)
    split_faces(o)


def truss(o, face, depth, left, right, top, bottom, lean):
    # Offset each triangular opening 12 mm normal to the diagonal.
    width, height = right-left, bottom-top
    diagonal = math.hypot(width, height)
    dx, dy = 12*diagonal/height, 12*diagonal/width
    for side in (-1, 1):
        corner = Vector(((left+right + side*lean*width)/2,
                         (top+bottom - side*height)/2))
        triangle = [corner + Vector((side*lean*(dx-width), 0)), corner,
                    corner + Vector((0, side*(height-dy)))]
        outline = [v + (triangle[j]-v).normalized()*18
                   for i,v in enumerate(triangle) for j in (i-1,(i+1)%3)]
        field(o, 1, face, depth, outline)


def rear(o):
    r.body(o)
    chamfer(o,0,-150,-450,-151,151)
    for x in (-150,150):
        chamfer(o,1,x,-450,-151,151)
    for face, depth in ((-150,-6.5), (-134,3)):
        head = (-112,112,492,540) if face == -150 else (-83,83,497,632)
        field(o, 1, face, depth, clipped(*head,16))
        field(o, 1, face, depth, clipped(-83,-14,712,925,16))
        truss(o, face, depth, -83,83,978,1210,1)
        truss(o, face, depth, -83,83,1268,1440,-1)
    r.holes(o)
    split_faces(o)


def front(o):
    r.body(o)
    chamfer(o,0,150,-450,-151,151)
    for x in (-150,150):
        chamfer(o,1,x,-450,-151,151)
    for face, depth in ((150,6.5), (134,-3)):
        field(o, 1, face, depth, clipped(-14,108,497,632,16))
        field(o, 1, face, depth, clipped(-84,-14,712,908,16))
        truss(o, face, depth, -108,108,978,1210,-1)
        truss(o, face, depth, -64,108,1268,1440,1)
    r.holes(o)
    split_faces(o)


def rotate(poly, i):
    for _ in range(i):
        poly = [(-y,x) for x,y in poly]
    return poly


def flange(o):
    r.body(o)
    rim(o,250,250,-1550,-1580,60,5,rear_only=True)
    # Broad diagonal cores bridge the two bolt circles, with a solid heel at the rear.
    for i in range(4):
        field(o,2,-1550,14,rotate([(162,106),(205,106),(232,130),(232,188),
              (188,232),(130,232),(106,205),(106,162)],i),5)
        field(o,2,-1550,12,rotate([(166,-51),(205,-51),(227,-29),(227,29),
                                  (205,51),(166,51),(157,42),(157,-42)],i),4)
    r.holes(o)
    split_faces(o)
    r.paint(o,'K.Steel',lambda p,n: n.z < -.999 and p.z < -1.5799)


def sector(o, centre):
    # Sweep a round-ended slot along radius 99. Include both caps in the 28 degrees.
    span = math.radians(14) - math.asin(7/99)
    def radial(angle):
        return Vector((math.cos(angle), math.sin(angle)))
    def profile(radius):
        for side in (1,-1):
            yield (99+side*radius)*radial(centre)
            a = centre + side*span
            for i in range(7):
                yield 99*radial(a) + side*radius*radial(a+i*math.pi/6)

    # Shrink the cutter on both arcs and around the ends, leaving a flat floor.
    verts = [r.local(o, Vector((x,y,z))*.001)
             for z,w in ((-1517,7+1/11), (-1529,6)) for x,y in profile(w)]
    n = len(verts)//2
    faces = [list(range(n)), list(reversed(range(n,2*n)))]
    for i in range(n):
        j = (i+1)%n
        faces.append((j,i,i+n,j+n))
    mesh = bpy.data.meshes.new('sector')
    mesh.from_pydata(verts, [], faces)
    tool = bpy.data.objects.new('sector', mesh)
    bpy.context.collection.objects.link(tool)
    r.cut(o, tool)


def foot_rib(o):
    r.body(o)
    rim(o,130,134,-1515,-1550,32)
    web = r.solid('box', -.120,.120,-.124,.124,-1.518,-1.514, on=o)
    hub = r.solid('rod', (0,0,-1.520), (0,0,1), .008, .090, on=o)
    web = bpy.data.objects.new('web', web)
    bpy.context.collection.objects.link(web)
    r.cut(web, hub)
    r.cut(o, web)
    for i in range(8):
        sector(o, math.radians(22.5 + 45*i))
    r.holes(o)
    split_faces(o)


def rib(o):
    r.body(o)
    rim(o,130,134,-652,-668,32)
    for i in range(4):
        # Flared web follows the rim and leaves a spoke to each tab.
        poly = [(17,111),(111,17),
                (118,24),(118,96),(96,118),(24,118)]
        for z,d in [(-652,4.8),(-668,-4.8)]:
            field(o,2,z,d,rotate(poly,i),3)
            field(o,2,z,d,rotate(clipped(-13,13,93,117,6),i),2)
    r.holes(o)
    split_faces(o)


def neck_plate(o):
    r.body(o)
    rim(o,130,134,-450,-475,40)
    for axis in (0,1):
        for side in (-150,150):
            chamfer(o,axis,side,-450,-31,31)
    for i in range(4):
        field(o,2,-450,13,rotate(clipped(-38,38,117,124 if i%2 else 128,2.5),i),1)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: abs(n.z)<.01 and math.hypot(p.x,p.y)<.111)


def fillets(poly, width):
    points = [Vector(p) for p in poly]
    for i,p in enumerate(points):
        a = p + (points[i-1]-p).normalized()*width
        b = p + (points[(i+1)%len(points)]-p).normalized()*width
        for k in range(6):
            t = k/5
            yield a*(1-t)**2 + p*(2*t*(1-t)) + b*t*t


def neck(o):
    r.body(o)
    # Turn the plain washer seat and thread together, then drill the bore and lock hole.
    r.cut(o,r.solid('box',-.08,.08,-.08,.08,.236,.29,on=o))
    profile = [(235,59),(236,59),(236,60)]
    profile += [(244+38.4*i/12,55.5 if i%2 else 60) for i in range(13)]
    profile.append((284,58.4))
    bm = bmesh.new()
    prev = None
    for z,rad in profile:
        ring = []
        for i in range(48):
            a = 2*math.pi*i/48
            ring.append(bm.verts.new(r.local(o,Vector((rad*math.cos(a),rad*math.sin(a),z))*.001)))
        if prev is None:
            bm.faces.new(ring[::-1])
        else:
            for i in range(48):
                bm.faces.new([prev[i-1],prev[i],ring[i],ring[i-1]])
        prev = ring
    bm.faces.new(ring)
    mesh = bpy.data.meshes.new('thread')
    bm.to_mesh(mesh)
    bm.free()
    tip = bpy.data.objects.new('neck tip',mesh)
    bpy.context.collection.objects.link(tip)
    r.join(o,tip)
    for side in (-127,127):
        pin = -50 if side > 0 else 50
        for z in (-475,-495):
            chamfer(o,0,side,z,-128,128,lower=z==-495)
            for lo,hi in ((-128,pin-8),(pin+8,128)):
                chamfer(o,1,side,z,lo,hi,lower=z==-495)
    for i in (0,2):
        for profile in ( [(-77,83),(-46,51),(46,51),(77,83),
                           (77,105),(65,114),(-65,114),(-77,105)],
                         [(51,-31),(61,-39),(102,-39),(114,-27),
                          (114,43),(96,62),(51,28)] ):
            field(o,2,-495,-12,rotate(list(fillets(profile,5)),i),0)
        field(o,1,127 if i==0 else -127,5 if i==0 else -5,
              clipped(-66,66,481,489,3),1.5)
    for i in range(4):
        field(o,2,-474,24,rotate([(110,131),(131,110),(135,135)],i),0)
    split_faces(o)
    r.holes(o)
    split_faces(o)


r.shape(157, outer)
r.shape(156, inner)
r.shape(153, rear)
r.shape(158, front)
r.shape(159, flange)
r.shape(155, foot_rib)
r.shape(154, rib)
r.shape(151, neck_plate)
r.shape(152, neck)
r.finish(budgets={155: 2200})
