"""Folded helmet plates, roof and lifting eye lids. Robot metres."""
import sys
sys.path.insert(0, 'models/head/src')
from head import *

class Bowl(Run):
    def solid(self, kind, *args, on, **kw):
        # r.row's tube normally drills a 24-sided cylinder through a
        # decagon. Turn both walls together, with smooth 12-sided rings.
        if kind=='rod' and kw.get('m')==10 and len(args)==5:
            start, axis, length, outer, inner = args
            profile = [(0,outer),(length,outer),(length,inner),(0,inner)]
            return build(('turn',start,axis,profile,12),self.parts[on.name].at)
        return super().solid(kind,*args,on=on,**kw)


r = Bowl('head_bowl')
UP = np.array([0.,0.,1.])
B = design.bowl
SECTIONS = [(z,h,v,B.oct_(*profile)) for z,h,v,profile in (
    (B.Z0,.009,0,B.FOOT), (B.Z1,.011,.005,B.KNEE), (B.Z2,.006,.009,B.ROOF))]
LOWER = B.Z1-B.Z0
INNER = LOWER-.005


def unit(v):
    return v/np.linalg.norm(v)


def field(i,inside=False,extra=0):
    levels = []
    for z,h,v,xy in SECTIONS:
        line = [np.array([x,y,z]) for x,y in xy]
        if inside:
            ns = [np.cross(UP,unit(b-a)) for a,b in zip(line,line[1:])]
            line = [p+(h+extra)*(a+b)/(1+a@b)-v*UP for p,a,b in zip(line,[ns[0]]+ns,ns+[ns[-1]])]
        a,b = line[i:i+2]
        d = .003*unit(b-a)
        levels.append([a+d,(a+d)*[-1,1,1] if i==4 else b-d])
    return levels


def bevel(o, width, test):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    edges = [e for e in bm.edges if test(*[np.array(v.co)+r.parts[o.name].at for v in e.verts])]
    assert edges, width
    bmesh.ops.bevel(bm, geom=edges, offset=width, segments=1, affect='EDGES')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def plane(o, p, normal):
    n = unit(normal)
    a = unit(np.cross(n,UP if abs(n[2])<.9 else (1,0,0)))
    b = np.cross(n,a)
    return r.solid('chunk',[tuple(p+i*a+j*b+k*n) for i in (-2,2) for j in (-2,2) for k in (0,.08)],on=o)


def folded_plate(o,i):
    """Sweep across the width. The outer and inner edges follow separate
    paths at the knee, so the two ring seats retain their drawn slopes."""
    outer,inner,deep = field(i),field(i,True),field(i,True,.022)
    along = unit(outer[0][1]-outer[0][0])
    normal = np.cross(along,UP)
    slope = (outer[0][0]-outer[1][0])@normal/LOWER
    bm = bmesh.new()
    def vertex(p):
        return bm.verts.new(r.local(o,p))
    def point(line,j,t):
        k = 0 if t<=1 else 1
        return line[k][j]+(t-k)*(line[k+1][j]-line[k][j])

    # Each loop follows the face down the seam and back across the
    # inside. Matching the loops also closes the ends of each lip.
    down = unit(outer[0][0]-outer[1][0])
    back = unit(outer[2][0]-outer[1][0])
    span = .010/np.linalg.norm(back-down)
    rise = min(.005,.00091/slope)
    # Outside and inside stations, bevel depths, and added lip depth.
    stations = [(0,0,.44,.76,0),(rise/LOWER,.003/INNER,0,1,0)]
    for z,d in [(16.850,0),(16.872,.022),(16.930,min(.022,.078*slope)),
                (16.974,min(.022,.034*slope)),(17.000,0),(17.080,0),(17.102,.022)]:
        t = (z-16.840)/INNER
        stations.append((t,t,0,1,d))
    if i==1:
        # Relieve the rear return through the ledge, then resume above it.
        for z,d in [(17.328,.022),(17.358,0)]:
            t=(z-B.Z0)/INNER
            stations.append((t,t,0,1,d))
    knee_depth = 0 if i==1 else .022
    stations.extend([(1-span/np.linalg.norm(outer[0][0]-outer[1][0]),.990,0,1,knee_depth),
                     (1+span/np.linalg.norm(outer[2][0]-outer[1][0]),1.010,0,1,knee_depth)])
    if i==1:
        stations.append((1.22,1.22,0,1,0))
    for z,d in [(17.463,.022),(17.485,0)]:
        t = 1+(z-17.365)/.166
        stations.append((t,t,0,1,d))
    stations.extend([(2-.002/np.linalg.norm(outer[2][0]-outer[1][0]),
                      2-.002/np.linalg.norm(inner[2][0]-inner[1][0]),0,1,0),
                     (2,2,.20,.80,0)])

    loops = []
    for t,u,outside,inside,d in stations:
        ends = []
        for j,sign in enumerate((1,-1)):
            a,b = point(outer,j,t),point(inner,j,t)
            p,q = point(inner,j,u),point(deep,j,u)
            f = a+outside*(b-a)
            g = p+(1-inside)*(point(outer,j,u)-p)
            side = sign*along
            # The centre seam has no mitre. Keep its 3 mm half gap.
            setback = .00095 if i==0 and j==0 else .0026
            lip = g+(q-p)*(d/.022)
            width = .0145
            if i==1 and j==0:
                # Clear the rear plate as this corner slides down onto the ring.
                width = .016
                lip += (.023 if t<1 else .006)*side*(d/.022)
            edge = [f+(.006 if i==0 else .0026)*side,
                    a+(b-a)*(.38 if not outside else outside+.06)+setback*side,
                    g-(q-p)*(.09 if not outside else .03)+setback*side]
            if d:
                edge.append(lip-(q-p)*.08+setback*side)
            edge.extend([lip+.0045*side,lip+width*side])
            if d:
                edge.append(g+width*side)
            vs = [vertex(v) for v in edge]
            if not d:
                vs.insert(3,vs[2])
                vs.append(vs[-1])
            ends.append(vs)
        loops.append(ends[0]+ends[1][::-1])
    def quad(a,b,c,d):
        if a!=b:
            bm.faces.new([a,b,c])
        if c!=d:
            bm.faces.new([c,d,a])
    for a,b in zip(loops,loops[1:]):
        for j in range(len(a)):
            quad(a[j-1],a[j],b[j],b[j-1])
    for loop in (loops[0],loops[-1]):
        bm.faces.new(list(dict.fromkeys(loop)))
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def plate(i):
    def make(o):
        folded_plate(o,i)
        if i==4:
            collar(o)
        r.holes(o)
        # A single row just below the fold. Leave the upright edges clean.
        a,b = field(i)[0],field(i)[1]
        ends = [x+(y-x)*(1-.030/LOWER) for x,y in zip(a,b)]
        along = unit(ends[1]-ends[0])
        r.row(o,ends[0]+.045*along,ends[1]-.045*along,step=.13)
    return make


def collar(o):
    axis = unit(np.array([0.,.9629,.2696]))
    centre = np.array([0.,.878,16.986])
    # Clip the boss to the back of the sloped lower field and below the ring.
    n = unit(np.array([0.,.380,.130]))
    front = np.array([0.,.785,16.840])
    boss = r.solid('rod',tuple(centre-.18*axis),tuple(axis),.085,.074,on=o,m=32)
    boolean(boss,[plane(o,front-.008*n,n),plane(o,front-.024*n,-n),
                  plane(o,np.array([0.,.719,17.000]),np.array([0.,-1.,.29])),
                  r.solid('box',-.2,.2,.5,1,17,17.2,on=o)],'DIFFERENCE')
    r.join(o,boss)
    # The stud is a little off the normal of the front field.
    t = ((centre-front)@n)/(axis@n)
    r.cut(o,r.solid('rod',tuple(centre-(t-.010)*axis),tuple(-axis),.018,.077,r2=.059,on=o))


def roof(o):
    r.body(o)
    bevel(o,.004,lambda a,b: min(a[2],b[2])>17.5499)
    bevel(o,.001,lambda a,b: max(a[2],b[2])<17.5406)
    for y in (-.130,-.270):
        r.join(o,r.solid('chunk',[(x*width,y+d,z) for x in (-1,1) for d in (-.007,.007)
                                 for width,z in ((.270,17.5415),(.257,17.5285))],on=o))
    r.holes(o)
    for y in (.020,-.420):
        r.cut(o,r.solid('chunk',[(sx*(.105+d),y+sy*(.075+d),17.548+d)
                                 for sx in (-1,1) for sy in (-1,1)
                                 for d in (-.002,.004)],on=o))


def lid(o):
    r.body(o)
    bevel(o,.002,lambda a,b: min(a[2],b[2])>17.5499)
    bevel(o,.002,lambda a,b: max(a[2],b[2])<17.5406)
    y = r.parts[o.name].at[1]
    r.cut(o,r.solid('box',-.015,.015,y+.063,y+.078,17.5465,17.555,on=o))
    r.holes(o)

for i in (2,3,1,0,4):
    r.shape(201+i,plate(i))
    r.plain(201+i,'calm outer faces','+X -X +Y -Y +Z -Z')
r.shape(206,roof)
r.as_drawn(206,'flat roof with only the two underside stiffeners and window breaks')
r.plain(206,'calm roof','+Z -Z')
r.shape(207,lid)
r.as_drawn(207,'flat flush lid with finger notch')
r.plain(207,'a flat lid','+Z -Z')
r.finish(grow={**{f'HD-20{i}': .023 for i in range(1,6)}, 'HD-206': .013})
