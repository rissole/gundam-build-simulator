"""Left hand armour. All profiles and stations in robot millimetres."""
import sys
from math import pi, sin, cos
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_hand_armour')


def edit(mesh, operation):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    operation(bm)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def prepare(o, width, select=lambda p, d: True, blank=True):
    if blank:
        r.body(o)
    def edges(bm):
        bmesh.ops.dissolve_limit(bm, angle_limit=.0002, verts=list(bm.verts), edges=list(bm.edges))
        chosen = []
        for e in bm.edges:
            a, b = [v.co.copy() for v in e.verts]
            p = ((a+b)/2 - Vector(r.local(o, (0,0,0))))*1000
            if e.is_convex and e.calc_face_angle(0) > .55 and select(p, (a-b).normalized()):
                chosen.append(e)
        bmesh.ops.bevel(bm, geom=chosen, offset=width/1000, segments=1, affect='EDGES')
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
    edit(o.data, edges)


def loft(o, axis, sections):
    verts, faces = [], []
    n = len(sections[0][1])
    for w, ring in sections:
        j = len(verts)
        for u,v in ring:
            p = [u,v]
            p.insert('xyz'.index(axis), w)
            verts.append(r.local(o, tuple(x/1000 for x in p)))
        if j:
            for i in range(n):
                h = (i+1)%n
                faces.append((j-n+i,j-n+h,j+h,j+i))
    faces.extend([list(range(n)),list(range(j,j+n))])
    mesh = bpy.data.meshes.new('profile')
    mesh.from_pydata(verts, [], faces)
    edit(mesh, lambda bm: bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)))
    return bpy.data.objects.new('cutter',mesh)


def circle(u,v,radius,n):
    return [(u+radius*cos(2*pi*i/n),v+radius*sin(2*pi*i/n)) for i in range(n)]


def rounded(bounds, inset, radius, steps):
    a,b,c,d = bounds
    rad = radius-inset
    corners = [(b-radius,d-radius),(a+radius,d-radius),
               (a+radius,c+radius),(b-radius,c+radius)]
    return [(u+rad*cos(t),v+rad*sin(t)) for k,(u,v) in enumerate(corners)
            for i in range(steps+1) for t in [(k+i/steps)*pi/2]]


def field(o, axis, face, depth, bounds, keep=(), steps=2, radius=12, lead=.25):
    die = loft(o,axis,[(face+depth*t,rounded(bounds,2*t,radius,steps))
                       for t in (-lead,1)])
    if keep:
        r.cut(die,*keep)
    r.cut(o,die)


def rim(o, axis, face, edge, sign, stations):
    # A straight bevel with linear run-outs on either side of each shoe.
    r.cut(o,loft(o,axis,[(w,[(face+4,edge+sign*4),(face+4,edge-sign*(b+4)),
                            (face-b-4,edge+sign*4)]) for w,b in stations]))


def outline(d):
    # Parallel offsets of the two clipped corners.
    a, b = 60/220, 80/220
    l, h = (1+a*a)**.5, (1+b*b)**.5
    return [(-620+d,-6440+d),(620-d,-6440+d),
            (620-d,-6020-d*(h-1)/b),(540-d*(h-b),-5800-d),
            (-560+d*(l-a),-5800-d),(-620+d,-6020-d*(l-1)/a)]


def drill(o):
    edit(o.data, lambda bm: bmesh.ops.dissolve_limit(
        bm, angle_limit=.0005, verts=list(bm.verts), edges=list(bm.edges)))
    r.holes(o)


def fasteners(o, guard=False):
    # Wide dished mouths on the plate's existing M12 counterbores.
    # The guard's six working screws enter its legs behind the plate.
    # Its painted end circles are blind, with the centre left ochre.
    face = 600 if guard else 590
    seats = [(y,-6530) for y in (-535,535)] if guard else [
        (y,z) for y in (-515,465) for z in (-5910,-6300)]
    radius = 37 if guard else 46
    for y,z in seats:
        r.cut(o,loft(o,'x',[(face+d,circle(y,z,radius+b,16 if guard else 12))
                            for d,b in ((2,5),(-4,-12))]))
    drill(o)

    def dish(p,n):
        return face-4.1 < p.x*1000 < face-.01 and any(
            (1000*p.y-y)**2+(1000*p.z-z)**2 < (radius+1)**2 for y,z in seats)
    if not guard:
        r.paint(o,'K.Steel',dish)
    r.paint(o,'K.Frame',lambda p,n: dish(p,n) and n.x < .995)


def palm(o):
    r.body(o)
    # A continuous U around the top and sides. The open lower end
    # passes the guard legs. Thicken the return behind the front arris.
    blank = loft(o,'x',[(444,outline(3)),(447,outline(0)),(590,outline(0))])
    r.swap(o,blank.data)
    bpy.data.objects.remove(blank)
    prepare(o,3,lambda p,d: abs(d.x)>.99,blank=False)

    rim(o,'z',590,-620,-1,[(-6450,2),(-6440,2),(-6435,4),(-6409,2),(-6351,2),
                             (-6319,23),(-6121,23),(-6089,2),(-6031,2),
                             (-6021,2),(-6000,23)])
    rim(o,'z',590,620,1,[(-6450,2),(-6440,2),(-6418,23),(-6296,23),(-6264,2),(-6196,2),(-6164,23),(-5980,23)])
    rim(o,'y',590,-5800,1,[(-630,23),(630,23)])
    rim(o,'y',590,-6440,-1,[(-630,2),(630,2)])
    for sign,slope in [(-1,60/220),(1,80/220)]:
        def corner(z,b):
            y = sign*(620-slope*(z+6020))
            f = sign*(1+slope*slope)**.5
            return [(594,y+4*f),(594,y-(b+4)*f),(586-b,y+4*f)]
        r.cut(o,loft(o,'z',[(z,corner(z,23)) for z in (-6021,-5790)]))
    cavity = [(-602,-6445),(-602,-6023),(-546,-5818),(527,-5818),(602,-6023),(602,-6445)]
    lip = [(-605,-6445),(-605,-6023),(-548,-5815),(529,-5815),(605,-6023),(605,-6445)]
    r.cut(o,loft(o,'x',[(440,lip),(444,lip),(447,cavity),(570,cavity)]))
    for sign in (-1,1):
        notch = [(sign*600,-6442),(sign*607,-6442),(sign*600,-6435)]
        r.cut(o,loft(o,'x',[(x,notch) for x in (440,569)]))
    # Keep the spacer seats and three guard legs on full stock.
    for a,b in [(-405,-20),(20,365)]:
        field(o,'x',570,8,(a,b,-6320,-5860),steps=1,radius=14)
    fasteners(o)


r.plain(638, 'unbroken painted face and the inside of its folded rim', '+X -X +Y -Y +Z -Z')
r.shape(638,palm)


def guard(o):
    # Keep the front sharp until the clamp flats are cut. Stop the rear
    # chamfer short of the leg roots instead of mitring through them.
    # Machine the three legs and bar before joining the thin returns.
    bar = r.solid('prism', [(-.62,-6.44),(.62,-6.44),(.60,-6.62),(-.60,-6.62)],
                  'x', .563, .60, on=o)
    r.swap(o,bar)
    for y in (-.38,0,.38):
        r.join(o,r.solid('box', .44,.563,y-.032,y+.032,-6.51,-6.35,on=o))
    prepare(o,3,lambda p,d: p.x < 599 and not (
        abs(p.x-563)<.1 and (abs(p.z+6440)<.1 or (p.z>-6440 and abs(d.z)>.9))), blank=False)
    for edge,sign,b in [(-6620,-1,12),(-6440,1,8)]:
        half = [(0,b),(222-b,b),(222,0),(278,0),(278+b,b),(630,b)]
        rim(o,'y',600,edge,sign,[(-w,d) for w,d in reversed(half[1:])]+half)
    for sign in (-1,1):
        # Along the rear arris between the uprights.
        for span in [(36,344),(416,625)]:
            r.cut(o,loft(o,'y',[(sign*y,[(561,-6438),(561,-6445),(568,-6438)])
                                for y in span]))
        # End faces follow the taper from 620 to 600.
        def end(z):
            y = sign*(620+(z+6440)/9)
            f = sign*(82**.5)/9
            return [(604,y+4*f),(604,y-16*f),(584,y+4*f)]
        r.cut(o,loft(o,'z',[(z,end(z)) for z in (-6630,-6430)]))
        for face,depth,z,a,mid,b,web in [
                (563,14,-6595,60,190,320,8),(563,14,-6595,440,505,570,8)]:
            for u,v in [(a,mid-web),(mid+web,b)]:
                lo,hi = sorted([sign*u,sign*v])
                field(o,'x',face,depth,(lo,hi,z,-6470),radius=10,lead=.1)
        for y in (-380,0,380):
            field(o,'y',y+32*sign,-12*sign,(455,550,-6495,-6420),steps=1,radius=9)
    for bounds in [
        (.326,.566,-.565,.565,-6.616,-6.606),
        (.3265,.336,-.564,.564,-6.611,-6.504),
        (.444,.56,-.5645,-.555,-6.61,-6.444),
        (.444,.56,.555,.5645,-6.61,-6.444),
    ]:
        # Mitre both ends of a long, straight octagonal section.
        x,X,y,Y,z,Z = [v*1000 for v in bounds]
        upright = Z-z > Y-y
        if upright:
            y,Y,z,Z = z,Z,y,Y
        def ring(d):
            a,b,c,e = x+d,X-d,z+d,Z-d
            k = 3-(2-2**.5)*d
            return [(a+k,c),(b-k,c),(b,c+k),(b,e-k),
                    (b-k,e),(a+k,e),(a,e-k),(a,c+k)]
        strip = loft(o,'z' if upright else 'y',
                     [(y,ring(2)),(y+2,ring(0)),(Y-2,ring(0)),(Y,ring(2))])
        r.join(o,strip)
    fasteners(o, True)
    r.paint(o, 'K.Frame', lambda p,n: p.x < .5631 and (
        p.z < -6.602 or p.x < .34))


r.plain(639, 'the calm bar and its folded underside', '+X +Z -Z')
r.shape(639,guard)


def thumb(o):
    # Form the three walls from one section to keep the bevel continuous.
    profile = [(-193,594),(-172,585),(69,585),(88,596),(-172,596),
               (-172,867),(88,867),(88,876),(60,877),(-166,877),(-193,870)]
    shell = loft(o,'z',[(z,profile) for z in (-6599,-6331)])
    r.swap(o,shell.data)
    bpy.data.objects.remove(shell)
    part = r.parts[o.name]
    for shape in D.solids(part.piece)[0][3:]:
        r.join(o,build(shape,part.at))
    prepare(o,1.65,blank=False)
    field(o,'y',867,7,(-139,46,-6577,-6355))
    drill(o)
    r.paint(o,'K.Frame',lambda p,n:p.y < .888)


def tip(o):
    prepare(o,1.8)
    # Roll both shoulders into the tip. Stay clear of the screw wells.
    for y,sign in [(602,-1),(858,1)]:
        wedge = [(-205,y+sign*3),(-205,y-sign*26),(-194,y+sign*3)]
        r.cut(o,loft(o,'z',[(z,wedge) for z in (-6982,-6725)]))
    end = [(-163,-6982),(-163,-6970),(-152,-6982)]
    r.cut(o,loft(o,'y',[(y,end) for y in (595,864)]))
    field(o,"y",867.5,8,(-126,19,-6892,-6788))
    field(o,"x",-181, -8,(665,795,-6889,-6796))
    drill(o)
    r.paint(o,'K.Frame',lambda p,n:p.y < .887)


def cap(o):
    # Continuous roof, two skirts and a hood over the fold joint.
    prepare(o,2.1)
    for x,sign in [(-188,-1),(108,1)]:
        for z,side in [(-6326,-1),(-5882,1)]:
            size = 10 if side < 0 else 17
            bevel = [(x+sign*2,z+side*2),(x-sign*size,z+side*2),
                     (x+sign*2,z-side*size)]
            r.cut(o,loft(o,'y',[(y,bevel) for y in (530,895)]))
    field(o,"z",-5897,6,(-154,74,558,793),steps=2)
    drill(o)


r.plain(599, 'calm outside, and the thumb cheeks bear inside', '+X -X +Y -Y')
r.shape(599,thumb)
r.plain(600, 'unbroken hood and skirts over the pivot', '+Y -Y +X -X +Z -Z')
r.shape(600,cap)
r.plain(602, 'smooth outer return over the tip', '+X -X +Y -Y')
r.shape(602,tip)
r.finish()
