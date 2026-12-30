import sys
sys.path.insert(0, 'models/arms/src')
from arms import *
import math

r = Run('arms_elbow_forged')
r.relieve(252, 254, 255)


def rounded(points, radius, steps=4):
    # Tangent arcs, limiting runout on short sides
    out = []
    for i, p in enumerate(points):
        c = Vector(p)
        a, b = Vector(points[i-1])-c, Vector(points[(i+1)%len(points)])-c
        h = a.angle(b)/2
        t = min(radius/math.tan(h), .47*a.length, .47*b.length)
        mid = c+(a.normalized()+b.normalized()).normalized()*t/math.cos(h)
        u, v = c+t*a.normalized()-mid, c+t*b.normalized()-mid
        angle = math.atan2(u.cross(v), u.dot(v))
        for j in range(steps+1):
            co, si = math.cos(angle*j/steps), math.sin(angle*j/steps)
            out.append(((mid.x+u.x*co-u.y*si)/1000, (mid.y+u.x*si+u.y*co)/1000))
    return out


def field(o, start, end, pts, rad=24, axis='x', steps=4):
    tool = r.solid('box', 0,.1,0,.1,0,.1,on=o)
    bm = bmesh.new()
    loops = []
    for depth in (start/1000,end/1000):
        loop = []
        for u,v in rounded(pts,rad,steps):
            co = (depth,u,v) if axis=='x' else (u,v,depth) if axis=='z' else (u,depth,v)
            loop.append(bm.verts.new(r.local(o,co)))
        loops.append(loop)
        bm.faces.new(loop)
    a,b = loops
    for i in range(len(a)):
        bm.faces.new((a[i-1],a[i],b[i],b[i-1]))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(tool)
    bm.free()
    tool.update()
    r.cut(o, tool)


def chamfer(o, axis, start, end, u, v, a, b, c=4):
    # A 45 degree break of one outer edge along axis, at (u, v); a and b are +1 or -1, the ways that lead out of the metal
    field(o, start, end, [(u+6*a, v-(c+6)*b), (u-(c+6)*a, v+6*b), (u+6*a, v+6*b)], .5, axis, 1)


def turn(o, start, end, inner, outer, z=-2750):
    r.cut(o, r.solid('rod', (min(start,end)/1000, .2, z/1000), (1,0,0),
                     abs(end-start)/1000, outer/1000, r0=inner/1000, on=o))


def forge(o, width):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    origin = r.local(o, (0,0,0))
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm,angle_limit=.001,verts=list(bm.verts),edges=list(bm.edges))
    bm.normal_update()
    edges = []
    for e in bm.edges:
        if e.calc_face_angle_signed(0) < .65:
            continue
        a,b = [(v.co-origin)*1000 for v in e.verts]
        if width((a+b)/2, b-a):
            edges.append(e)
    for size in (5,4,3):
        group = [e for e in edges if e.is_valid and
                 width((sum((v.co for v in e.verts),Vector())/2-origin)*1000,
                       (e.verts[1].co-e.verts[0].co)*1000)==size]
        if group:
            bmesh.ops.bevel(bm,geom=group,offset=size/1000,segments=1,profile=.5,
                            affect='EDGES',clamp_overlap=False)
    bm.normal_update()
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000002)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def link(o):
    r.body(o)
    # Pull in the front of the plate between the two eye tangencies.
    field(o, 170, 240, [(430,-2720),(398,-2720),(330,-2910),(330,-3090),
                        (398,-3280),(430,-3280)],65,steps=4)
    def width(p,d):
        x,y,z = p
        if abs(z+2945)<.1 and abs(d.y)>1:
            return 0
        return 3 if x>234 or (y<-525 and z<-3114) else 4
    forge(o,width)
    # The web's top edges, whole where the two line guides hook over (Y -600 to -570 and -460 to -430), and two on the tail that forge() loses.
    chamfer(o,'y',-700,-119,184,-2945,1,1)
    for start,end in [(-700,-602),(-568,-462),(-428,-78)]:
        chamfer(o,'y',start,end,125,-2945,-1,1)
    chamfer(o,'x',185,400,-530,-3175,1,-1)
    chamfer(o,'y',-529,-392,184,-3175,1,-1)
    for x,s in [(125,1),(184,-1)]:
        for a,b in [(-553,-477),(-408,-146)]:
            field(o,x-2*s,x+19*s,[(a,-2995),(b,-2995),(b,-3138 if b>-400 else -3085),
                                  (a,-3090)],28,steps=4)
        # Keep the complete inner guide pads, and the tapped crown.
        field(o,x-2*s,x+19*s,[(-654,-3058),(-592,-3058),(-592,-3089),(-654,-3089)],14)
    for x,s in [(180,1),(230,-1)]:
        for z in (-2750,-3250):
            turn(o,x-2*s,x+5*s,120,151,z)
        field(o,x-2*s,x+15*s,[(-52,-2880),(42,-2880),(123,-2936),(220,-2954),
                              (294,-2940),(294,-3060),(220,-3046),(123,-3064),
                              (42,-3120),(-52,-3120)],35,steps=4)
    field(o,-3178,-3156,[(165,-654),(355,-654),(355,-566),(165,-566)],28,'z')
    r.holes(o)
    def steel(at,n):
        x,y,z=at*1000
        rad=math.hypot(y-200,abs(z+3000)-250)
        return (rad<120.1 and (abs(n.x)>.99 or rad<96)) or (
            abs(n.x)<.01 and math.hypot(y+680,z+3020)<31 and x>240)
    r.paint(o,'K.Steel',steel)


def bone(o):
    r.body(o)
    def width(p,d):
        x,y,z=p
        if z < -2500 and y>0:
            return 4
        if y < -211 and abs(x)>235 or abs(x)>362:
            return 3
        return 5
    forge(o,width)
    for s in (-1,1):
        def pocket(depth,points,rad=26):
            field(o,113*s,(110-depth)*s,points,rad)
        # Upper deck divided by two braces across the elbow of the conduit.
        pocket(9,[(-317,-2105),(-82,-2105),(99,-2398),(-317,-2398)],34)
        pocket(9,[(-32,-2105),(72,-2105),(72,-2268)],20)
        pocket(26,[(115,-2105),(255,-2105),(255,-2430),(170,-2430),(115,-2340)])
        pocket(26,[(-317,-2440),(40,-2440),(-317,-2679)],31)
        pocket(26,[(-250,-2696),(132,-2441),(255,-2474),(255,-2527),
                   (112,-2543),(30,-2605),(-12,-2696)],28)
        turn(o,s*112,s*104,155,168)
    field(o,303,277,[(-69,-2110),(69,-2110),(69,-2498),(-69,-2498)],36,'y')
    field(o,-363,-337,[(-69,-2429),(69,-2429),(69,-2694),(-69,-2694)],36,'y')
    field(o,-2743,-2718,[(-68,-310),(68,-310),(68,-54),(-68,-54)],30,'z')
    r.holes(o)
    def steel(at,n):
        x,y,z=at*1000
        rad=math.hypot(y-200,z+2750)
        return (rad<155.1 and (abs(n.x)>.99 or rad<81)) or (
            abs(n.x)<.01 and math.hypot(y+440,z+1860)<31)
    r.paint(o,'K.Steel',steel)



def lathe(o, path, count):
    bm = bmesh.new()
    def shell(path):
        rings = []
        for x, radius in path:
            ring = []
            for i in range(count if radius else 1):
                a = 2*math.pi*i/count
                ring.append(bm.verts.new(r.local(o, (x/1000, .2+radius*.001*math.cos(a),
                                                    -2.75+radius*.001*math.sin(a)))))
            rings.append(ring)
        for a,b in zip(rings, rings[1:]+rings[:1]):
            if len(a)==len(b)==1:
                continue
            for i in range(count):
                bm.faces.new(list(dict.fromkeys([a[(i-1)%len(a)],a[i%len(a)],
                                                 b[i%len(b)],b[(i-1)%len(b)]])))
    shell(path)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def sector(o, a, half, ri, ro, x0, x1, segments):
    points = []
    for radius, sign in [(ro,1),(ri,-1)]:
        for i in range(segments+1):
            theta = a + sign*(half if radius==ro else half*.65)*(2*i/segments-1)
            points.append((200+radius*math.cos(theta),-2750+radius*math.sin(theta)))
    field(o,x0,x1,points,9,steps=2)


def drum(o):
    # Solid where the drawing shuts in a hollow round the bore (radius 107 to 130) and behind the rim: nobody can see or cast it.
    lathe(o, [(235,80),(235,158),(475,158),(520,248),(522,250),
              (526,250),(526,245),(532,245),(532,250),(608,250),(610,248),
              (610,232),(605,227),(596,220),(596,198),(610,184),
              (610,125),(560,125),(560,80)], 80)

    for i in range(8):
        sector(o,math.pi*i/4,.29,166,208,465,505,5)
    def steel(at,n):
        x,y,z=at*1000
        radius=math.hypot(y-200,z+2750)
        return x<235.1 or (x>559.9 and 123<radius<184.1 and
                          (x>609.9 or radius<126))
    r.paint(o,'K.Steel',steel)


def cap(o):
    thread = [(586.5 + 23.5*i/8, 121.5 if i%2 else 125) for i in range(9)]
    lathe(o, [(636,0),(636,86),(610,92),(610,114),(585,114),(585,123.5),
              *thread,(610,180),(623.5,180),(625,178.5),(625,166),
              (619,160),(619,108),(622,105),(647,105),(660,92),
              (660,70),(652,66),(652,54),(646,50),(646,0)], 40)


def gear(o):
    # Eight webs widen into the screw bosses at the hub.
    for i in range(8):
        sector(o,math.pi*i/4,.29,115,216,158,173,5)


r.shape(255,link)
r.shape(252,bone)
r.shape(259,drum)
r.shape(261,cap)
r.shape(254,gear)
r.finish()
