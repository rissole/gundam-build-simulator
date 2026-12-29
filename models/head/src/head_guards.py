"""Folded side guards. All dimensions in robot metres."""
import sys
sys.path.insert(0, 'models/head/src')
from head import *


class Guards(Run):
    def solid(self, kind, *args, on, **kw):
        # r.row's tube normally drills a 24-sided cylinder through a
        # decagon. Turn both walls together, with smooth 12-sided rings.
        if kind=='rod' and kw.get('m')==10 and len(args)==5:
            start, axis, length, outer, inner = args
            profile = [(0,outer),(length,outer),(length,inner),(0,inner)]
            return build(('turn',start,axis,profile,12),self.parts[on.name].at)
        return super().solid(kind,*args,on=on,**kw)


r = Guards('head_guards')
UP = np.array([0., 0., 1.])
# Foot and top, with the original inner return measured from the twisted outline.
LEVELS = {
    1: ((16.500, 1.060, -1.110, .600, .851, .490), (16.930, .999, -1.055, .559, .851, .477)),
    2: ((16.100, 1.104, -1.125, .624, .825, .430), (16.580, .975, -1.030, .535, .825, .405)),
    3: ((15.700, 1.200, -1.200, .660, .810, .390), (16.180, 1.036, -1.052, .586, .810, .360))}
# Foot bevel, rim depth, end height, front bevel
DETAIL = {1: (.014, .020, 16.650, .006), 2: (.014, .024, 16.505, .010), 3: (.018, .034, 16.105, .010)}


def unit(v):
    return v / np.linalg.norm(v)


def offset(line, depth):
    normals = [np.cross(UP, unit(b-a)) for a, b in zip(line, line[1:])]
    return [p + depth*(a+b)/(1+a@b) for p, a, b in zip(line, [normals[0]]+normals, normals+[normals[-1]])]


def ring(t, z, depth=0, inside=False):
    a, b = map(np.array, LEVELS[t])
    _, x, rear, corner, end, front = a + (b-a)*((z-a[0])/(b[0]-a[0]))
    drop = .035 if inside else .035*(x-end)/(a[1]-end)
    return offset([np.array([u,v,z]) for u,v in [
        (.003,rear), (corner,rear), (x,rear+1.15*(x-corner)), (x,front-drop), (end,front)]], depth)


def plane(o, p, normal):
    n = unit(normal)
    a = unit(np.cross(n, UP if abs(n[2]) < .9 else (1,0,0)))
    b = np.cross(n,a)
    return r.solid('chunk', [tuple(p+i*a+j*b+k*n) for i in (-2,2) for j in (-2,2) for k in (0,.10)], on=o)


def sweep(o, rows, loop=False):
    """Closed mitred cutter. Each row follows one rail of its profile."""
    bm = bmesh.new()
    rails = [[bm.verts.new(r.local(o,p)) for p in row] for row in rows]
    for a,b in zip(rails,rails[1:]+rails[:1]):
        for i in range(0 if loop else 1,len(a)):
            bm.faces.new([a[i-1],a[i],b[i],b[i-1]])
    if not loop:
        for i in (0,-1):
            bm.faces.new([rail[i] for rail in rails])
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new('sweep')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


def groove(o):
    def rounded(d, depth):
        pts = []
        for i,(sy,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(4):
                angle = (3*i+j)*math.pi/6
                y = -.008 + sy*.285 + (.035-d)*math.cos(angle)
                z = 16.764 + sz*.110 + (.035-d)*math.sin(angle)
                pts.append((1.060-(z-16.5)*.061/.43-depth,y,z))
        return pts
    k = .0035
    r.cut(o, sweep(o, [rounded(-.002,-.002),rounded(k,k),rounded(.020-k,k),rounded(.022,-.002)], True))
    r.paint(o, 'K.Frame', lambda c,n: abs(c.x-1.060+(c.z-16.5)*.061/.43+k)<.0002
            and abs(c.y+.008)<.32 and abs(c.z-16.764)<.15 and n.x>.97)


def guard(t):
    def make(o):
        r.body(o)
        assert is_closed(o.data)
        foot, top = [row[0] for row in LEVELS[t]]
        bevel, depth, end, front = DETAIL[t]
        lo, hi = ring(t,foot), ring(t,top)
        cuts = []
        ledge = [np.array([x,y,16.960]) for x,y in [(.003,-.925),(.390,-.925),(.817,-.541),(.817,.477)]]
        for i in range(4):
            along = unit(lo[i+1]-lo[i])
            n = np.cross(along,UP)
            cuts.append(plane(o,lo[i]-bevel*n,n-UP))
            if t != 1:
                cuts.append(plane(o,hi[i]-.004*UP,n+UP))
            else:
                down = unit(np.cross(along,np.cross(along,hi[i]-lo[i])))
                d = ledge[i]-hi[i]
                back = unit(d-along*(along@d))
                cuts.append(plane(o,hi[i]+.004*down/np.linalg.norm(back-down)*2,-back-down))
        for i in (1,2,3):
            a,b = unit(lo[i]-lo[i-1]), unit(lo[i+1]-lo[i])
            p = lo[i]-.008*a/np.linalg.norm(a+b)
            cuts.append(plane(o,p,np.cross(a+b,hi[i]-lo[i])))

        # Upright edges. Limit each tool to its end of the plate.
        for i,j,width in ((0,1,.003),(4,3,front)):
            d = unit(lo[j]-lo[i])
            n = np.cross(d,UP)*(1 if i==0 else -1)
            def tool(start, stop, profile):
                return r.solid('chunk', [tuple(ring(t,z)[i]+s*d-h*n) for z in (start,stop) for s,h in profile],on=o)
            cuts.append(tool(foot-.02,top+.001,[(-.002,width+.002),(width+.002,-.002),(-.002,-.002)]))
            for at,sign,z0 in ((0,1,foot-.02),(.012,-1,foot+.030)):
                cuts.append(tool(z0,end+.002,[(at+sign*.003,depth+.001),(at-sign*.001,depth-.003),(at-sign*.001,depth+.001)]))
            cuts.append(tool(end-.001,top,[(.003,.009),(-.001,.005),(-.001,.009)]))
        if t==1:
            # Break the exposed ridge between the side ledge and the
            # triangular closure over the front return.
            ridge = unit(ledge[3]-hi[3])
            a = np.cross(ridge,unit(np.cross(hi[2]-hi[3],ridge)))
            b = np.cross(ridge,unit(np.cross(hi[4]-hi[3],ridge)))
            cuts.append(r.solid('chunk',[tuple(p+u*a+v*b)
                        for p in (hi[3]-.003*ridge,ledge[3]+.003*ridge)
                        for u,v in ((-.002,-.002),(.005,-.002),(-.002,.005))],on=o))
        r.cut(o,*cuts)

        def edge(rows):
            return sweep(o, [[q[0]-.05*unit(q[1]-q[0]),*q[1:-1],q[-1]+.05*unit(q[-1]-q[-2])] for q in rows])
        inner = []
        for z,sign in ((foot,1),(foot+.030,-1)):
            inner.append(edge([ring(t,z+sign*h,depth+d) for h,d in [(-.001,-.005),(.005,.001),(-.001,.001)]]))
        if t != 1:
            inner.append(edge([ring(t,top+h,.008+d,True) for h,d in [(-.0025,.001),(.001,-.0025),(.001,.001)]]))
        else:
            for z,sign in ((16.960,-1),(16.952,1)):
                inner.append(edge([[p+(z-16.960+h*sign)*UP for p in offset(ledge,d)]
                                   for h,d in [(-.001,-.003),(.003,.001),(-.001,.001)]]))
        r.cut(o,*inner)
        if t==1:
            groove(o)
        r.holes(o)
        for a,b in ROWS[t]:
            r.row(o,a,b,step=.16 if a[1]<-.8 else .14)
    return make

ROWS = {
    1: [
        ((.055, -1.106, 16.535), (.547, -1.106, 16.535)),
        ((.629, -1.068, 16.535), (1.022, -.616, 16.535)),
        ((1.055, -.528, 16.535), (1.055, .404, 16.535)),
        ((.605, -1.013, 16.905), (.965, -.599, 16.905)),
        ((1.003, -.500, 16.905), (1.003, -.375, 16.905)),
        ((1.003, .385, 16.905), (1.003, .385, 16.905)),
        ((1.036, .405, 16.665), (1.020, .405, 16.785)),
    ],
    2: [
        ((.055, -1.118, 16.135), (.568, -1.118, 16.135)),
        ((.650, -1.080, 16.135), (1.062, -.607, 16.135)),
        ((1.095, -.519, 16.135), (1.095, .343, 16.135)),
        ((1.045, .398, 16.135), (.875, .422, 16.135)),
        ((.860, .418, 16.235), (.859, .406, 16.440)),
        ((1.064, .345, 16.250), (1.018, .340, 16.420)),
    ],
    3: [
        ((.055, -1.187, 15.742), (.604, -1.187, 15.742)),
        ((.686, -1.149, 15.742), (1.153, -.613, 15.742)),
        ((1.186, -.525, 15.742), (1.186, .302, 15.742)),
        ((1.136, .357, 15.742), (.860, .383, 15.742)),
        ((.845, .378, 15.842), (.845, .364, 16.040)),
        ((1.150, .305, 15.850), (1.092, .295, 16.020)),
    ],
}

for tier in (2,3,1):
    r.shape(100+tier, guard(tier))
    r.plain(100+tier, 'calm outer faces', '+X -X +Y -Y +Z -Z')

def stud(o):
    # Flush head on the middle guard's rear slope. Two flats leave a
    # transverse lug at the tip, within the original 10 mm shank.
    h = .445/.480
    centre = np.array([.45*(.624-.089*h), -1.125+.095*h, 16.545])
    axis = unit(np.array([0., .480, -.095]))
    across = np.cross([1,0,0],axis)
    def block(x,y,z):
        return r.solid('chunk',[tuple(centre+axis*k+across*j+[i,0,0])
                                for i in x for j in y for k in z],on=o)
    # Chamfer the head at the exposed end.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    rim = [e for e in bm.edges if all(abs((v.co-r.local(o,centre)).dot(Vector(axis)))<.00001
                                        for v in e.verts) and e.calc_length()<.0035]
    bmesh.ops.bevel(bm,geom=rim,offset=.001,segments=1,affect='EDGES')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

    r.cut(o,block((-.010,.010),(-.0015,.0015),(-.001,.002)),
          *[block((-.006,.006),(s*.002,s*.006),(.0228,.027)) for s in (-1,1)])

r.shape(121,stud)
r.as_drawn(121,'a turned stud')
r.finish()
