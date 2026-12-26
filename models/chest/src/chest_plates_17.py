"""Arm drive, planetary gearing and fittings. Dimensions in robot mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from math import atan2, cos, sin, pi, sqrt, hypot

r = Run('chest_plates_17')
r.as_drawn('486-A', 'Cable bore and two sets of drive splines on a thin ground journal.')
r.as_drawn(487, 'Nickel plated magnet fitted on six faces between the slot and its cover.')
r.as_drawn(414, 'Press fit on the axle and wheel, including both ends of the key.')


def metres(p):
    return tuple(v*.001 for v in p)


def edit(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    return bm


def save(o, bm):
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def split(o):
    if folded(o.data):
        bm = edit(o)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        save(o, bm)


def finish(o):
    split(o)
    bm = edit(o)
    for e in bm.edges:
        if e.calc_face_angle(0) > pi/11:
            e.smooth = False
    save(o, bm)
    print('   ', o.name, sum(len(f.vertices)-2 for f in o.data.polygons), 'triangles')


def bevel(o, size, where):
    bm = edit(o)
    edges = [e for e in bm.edges if e.calc_face_angle_signed(0) > .55 and where(e)]
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=size*.001, segments=1,
                        affect='EDGES', clamp_overlap=True)
    save(o, bm)
    split(o)


def sunk(o, place, room, depth, slope, clip):
    """Two sections through a flat face. place(u,v,d) uses positive inward d."""
    a,b,c,d = room
    corners = [(a,c),(b,c),(b,d),(a,d)]
    f = Face(*(metres(place(u,v,0)) for u,v in corners),
             inside=metres(place(a,c,depth)))
    rows = []
    for h in (-2,depth):
        k = slope*h/depth*.001
        w,l = (b-a)*.001,(d-c)*.001
        contour = clipped([(k,k),(w-k,k),(w-k,l-k),(k,l-k)],clip*.001-(2-sqrt(2))*k)
        rows.append([f.at(u,v,h*.001) for u,v in contour])
    r.cut(o, rings(r,o,rows,lambda *p:p))
    split(o)


def mill(o, section, n=36, place=lambda t,u,v:(t,u,14400+v)):
    """Closed tool of revolution, section in axial distance and radius."""
    bm = bmesh.new()
    rows = []
    for t,radial in section:
        rows.append([bm.verts.new(r.local(o, metres(place(t,radial*cos(2*pi*i/n),
                                                          radial*sin(2*pi*i/n)))))
                     for i in range(n)])
    for a,b in zip(rows,rows[1:]+rows[:1]):
        for i in range(n):
            bm.faces.new((a[i-1],a[i],b[i],b[i-1]))
    return mesh(bm)


def mesh(bm):
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    m = bpy.data.meshes.new('Machining profile')
    bm.to_mesh(m)
    bm.free()
    m.update()
    return m


def gear(o, teeth, x0, x1, z, internal, section):
    """Keep the designed tooth flanks. Join one sector at a time to the turned web."""
    r.body(o)
    origin = Vector(r.local(o,metres((x0,0,z))))
    flank, bore = [], []
    for v in o.data.vertices:
        p = (v.co-origin)*1000
        if abs(p.x) > .01:
            continue
        rad = hypot(p.y,p.z)
        if (rad < 205 if internal else rad > 45):
            flank.append((atan2(p.z,p.y) % (2*pi), v.co.copy()))
        else:
            bore.append(rad)
    flank.sort(key=lambda a:a[0])
    assert len(flank) == teeth*4, (len(flank),len(bore))
    # Split the end faces between roots, with a radial edge to the web.
    phase = flank[0][0]
    bm = bmesh.new()
    def end(x):
        return [bm.verts.new(p+Vector(((x-x0)*.001,0,0))) for angle,p in flank]

    rims = [end(x0),end(x1)]
    bands = []
    for x,rad in section:
        rad = rad or max(bore)
        bands.append([bm.verts.new(r.local(o,metres((x,rad*cos(a),z+rad*sin(a)))))
                      for a in (phase+2*pi*i/teeth for i in range(teeth))])
    for a,b in [rims]+list(zip(bands,bands[1:])):
        for i in range(len(a)):
            bm.faces.new((a[i-1],a[i],b[i],b[i-1]))
    caps = []
    for rim,band in zip(rims,(bands[0],bands[-1])):
        for i in range(teeth):
            arc = [rim[(4*i+j)%len(rim)] for j in range(5)]
            caps.append(bm.faces.new(arc+[band[(i+1)%teeth],band[i]]))
    bmesh.ops.triangulate(bm,faces=caps)
    r.swap(o,mesh(bm))
    split(o)
    r.holes(o)
    finish(o)


def annulus(o):
    # Deep counterbores on the entry side. Leave two full diameter registers.
    gear(o,66,1615,1675,14400,True,[
        (1615,207),(1618,210),(1629,210),(1631,207),
        (1659,207),(1661,210),(1673,210),(1675,208)])


def planet(o):
    # Dished either side, hub wider than the thrust washer, full width at the teeth.
    gear(o,24,1615,1665,14505,False,[
        (1615,50),(1622,47),(1622,40),(1615,37),(1615,None),
        (1665,None),(1665,37),(1658,40),(1658,47),(1665,50)])


def peg(o):
    r.body(o)
    split(o)
    # Taper the upper cheeks of the forging down to the bolt pads.
    for side in (-1,1):
        for up in (-1,1):
            triangle = [(1820+side*x,14300+up*z) for x,z in
                        [(28,43),(74,43),(74,12)]]
            r.cut(o,r.solid('prism',[metres(p) for p in turned(triangle)],
                            'y',.296,.321,on=o))
    split(o)
    base = Vector(r.local(o,(1.820,.300,14.3)))
    bevel(o,2.4,lambda e: all(abs((v.co-base).y-.015)<.0001 and
                                (v.co-base).length>.033 for v in e.verts))
    bevel(o,3,lambda e: all((v.co-base).y>.441 for v in e.verts))
    r.holes(o)
    split(o)
    # Waist between the foot and the first supported length of the pin.
    r.cut(o,mill(o,[(391,22),(409,16.5),(471,16.5),(489,22)],24,
                 lambda t,u,v:(1820+u,t,14300+v)))
    split(o)
    sunk(o,lambda u,v,d:(u,742-d,v),(1814,1826,14295,14305),3,1.6,3.5)
    finish(o)


def shaft(o):
    # Leave the entire thin tube at drawing thickness between splines.
    start = Vector(r.local(o,(1.612,0,14.4)))
    bevel(o,.65,lambda e: all(min(abs((v.co-start).x-t) for t in (0,.307)) < .0001 and hypot(v.co.y-start.y,v.co.z-start.z)>.022
                               for v in e.verts))
    finish(o)


def housing(o):
    # Cast hoop behind the connector and clear of the radial release drilling.
    r.body(o)
    split(o)
    r.join(o,mill(o,[(1867.2,122),(1870,130),(1882,130),(1885,122)],40))
    split(o)
    r.holes(o)
    finish(o)


def cap(o):
    # The shallow conical pressing runs between the cable boss and the seal land.
    split(o)
    r.cut(o,mill(o,[(1934,26),(1924,39),(1924,97),(1934,111)],24))
    finish(o)


def core(o):
    # Recess the exposed lamination stack, preserving the pilot and key.
    split(o)
    r.cut(o,mill(o,[(1833,96.3),(1822,97.3),(1822,99.5),(1833,100.9)],48))
    split(o)
    # Lead on the twelve pole ends, below the inner edge of each winding.
    r.cut(o,mill(o,[(1815,63),(1834,75),(1834,57),(1815,57)],48))
    finish(o)
    r.paint(o,'K.Steel',lambda p,n: n[0] < -.9999 and abs(p[0]-1.797)<.00002
            and hypot(p[1],p[2]-14.4)>.092)


def rotor(o):
    # Turn the two existing shoulders of the web in one profile. The outside
    # of the rim and the two journal diameters stay on their original circles.
    r.body(o)
    centre = Vector(r.local(o,(1.812,0,14.4)))
    bm = edit(o)
    for v in bm.verts:
        p = (v.co-centre)*1000
        radius = hypot(p.y,p.z)
        if abs(radius-38)<.1:
            new = 34.5 if abs(p.x)>12 else 36
        elif abs(radius-45)<.1:
            new = 48.6 if abs(p.x)>12 else 47.5
        else:
            continue
        v.co = centre+Vector((p.x,p.y*new/radius,p.z*new/radius))*.001
    save(o,bm)
    split(o)
    r.holes(o)
    finish(o)


def fork(o):
    r.body(o)
    split(o)
    # Keep the full-width cam tracks, both arms and the underside flat.
    def draw(n,t,x):
        return metres((x,n*sqrt(3)/2+t/2,14400-n/2+t*sqrt(3)/2))

    # The two spring tapers run out before the elbows and the button boss.
    for side in (-1,1):
        section = [(10,1866),(18,1860.9),(59,1860.9),(68,1866)]
        rows = [[(n,t*side,x) for t,x in section] for n in (79,98)]
        r.cut(o,rings(r,o,rows,draw))
        split(o)
    broken(o,.00055,least=.004)
    split(o)
    r.holes(o)
    finish(o)


def receptacle(o):
    split(o)
    # Local axis along the outward normal of the brake drum.
    def plug(t,u,v):
        return (1898.5+u,-sqrt(3)*t/2+v/2,14400+t/2+sqrt(3)*v/2)

    # Leave the sealed contact face intact, relieve behind its retaining lip.
    r.cut(o,mill(o,[(132.8,13),(136,8.4),(140,8.4),(144,13)],28,plug))
    finish(o)


def coil(o):
    r.body(o)
    # Turn the copper pack over a clipped former. The end contacts stay flat.
    bevel(o,2.2,lambda e: abs(e.calc_length()-.019)<.0001)
    broken(o,.00055,angle=60)
    split(o)
    r.holes(o)
    split(o)
    for s in (-1,1):
        sunk(o,lambda x,y,d:(x,y,14400+s*(15.5-d)),(1792,1834,75,87),1.65,.95,3)
    finish(o)


def joint_key(o):
    r.body(o)
    # Long lead on the projecting half, shallow break at the captive end.
    centre = Vector(r.local(o,(1.95435,.442,14.36515)))
    axis = Vector((.962,0,.274))
    bevel(o,2.35,lambda e: all((v.co-centre).dot(axis)>.014 for v in e.verts))
    broken(o,.0007)
    split(o)
    r.holes(o)
    split(o)
    # Opposed finger purchases on the projecting side of the shoulder.
    c,s = .962,.274
    for sign in (-1,1):
        def cheek(t,v,d):
            return (1954.35+c*t-s*v,442+sign*(15-d),14365.15+s*t+c*v)
        sunk(o,cheek,(2,10.5,-11,11),1.8,.65,2.5)
    finish(o)


def magnet(o):
    # Round off the long square edges before plating, with short end leads.
    bevel(o,1.15,lambda e:e.calc_length()>.033)
    broken(o,.00045,angle=55)
    finish(o)


def axle_key(o):
    bevel(o,.65,lambda e:e.calc_length()>.021)
    broken(o,.00045,angle=55)
    finish(o)


r.shape(845,peg)
r.shape(817,annulus)
r.shape('486-A',shaft)
r.shape(489,housing)
r.shape('489-A',cap)
r.shape(483,core)
r.shape(490,fork)
r.shape(486,rotor)
r.shape(819,planet)
r.shape(499,receptacle)
r.shape(484,coil)
r.shape(844,joint_key)
r.shape(487,magnet)
r.shape(414,axle_key)
r.finish()
