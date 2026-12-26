"""Shapes for the chest's small parts, each in a frame of its own: +Z along the design's line, from where that line starts. made.py puts them where the design has them.

Metres. ring(), pin() and so on return closed meshes; what the design draws as a plain rod or sleeve is the room they must stay in.
"""
import math
import bmesh, bpy
from mathutils import Matrix, Vector


def mesh(verts, faces, name='small'):
    bm = bmesh.new(); v = [bm.verts.new(p) for p in verts]
    for f in faces: bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); m.update(); return m


def lathe(line, n, phase=0.):
    """A closed outline of (height, radius) turned round Z: a ring if it never meets the axis, else a solid."""
    verts, rows, faces = [], [], []
    for z, r in line:
        if r < 1e-7: rows.append([len(verts)]*n); verts.append((0, 0, z))
        else: rows.append(list(range(len(verts), len(verts)+n))); verts += [(r*math.cos(math.tau*(i+phase)/n), r*math.sin(math.tau*(i+phase)/n), z) for i in range(n)]
    for a, b in zip(rows, rows[1:]+rows[:1]):
        for i in range(n):
            f = list(dict.fromkeys((a[i-1], a[i], b[i], b[i-1])))
            if len(f) > 2: faces.append(f)
    return mesh(verts, faces)


def sweep(section, path, closed=False, up=None):
    """A section, points (out, side), carried along a path. `up`: the side direction, the same all the way for a flat path; without it the frame is carried along without twist."""
    P = [Vector(p) for p in path]; n = len(P); k = len(section); verts = []; side = None
    for i, p in enumerate(P):
        a, b = (P[i-1], P[(i+1) % n]) if closed else (P[max(0, i-1)], P[min(n-1, i+1)]); one, two = (p-a), (b-p); t = (one.normalized()+two.normalized()).normalized() if one.length > 1e-9 and two.length > 1e-9 else (b-a).normalized()
        if up is not None: side = Vector(up)
        elif side is None: side = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized()
        else: side = (side-t*side.dot(t)).normalized()
        out = (t.cross(side) if up is not None else side.cross(t)).normalized(); bend = 1/max(.5, t.dot((two if two.length > 1e-9 else one).normalized()))           # in a corner the section grows, so the wire keeps its width
        verts += [p+out*u*(bend if up is not None else 1)+side*v for u, v in section]
    faces = [(i*k+j, i*k+(j+1) % k, ((i+1) % n)*k+(j+1) % k, ((i+1) % n)*k+j) for i in range(n if closed else n-1) for j in range(k)]
    if not closed: faces += [list(range(k)), list(range((n-1)*k, n*k))]
    return mesh(verts, faces)


def disc(r, n=8, stretch=1.): return [(r*math.cos(math.tau*(i+.5)/n), stretch*r*math.sin(math.tau*(i+.5)/n)) for i in range(n)]


def split_pin(d, L):
    """Two half-round legs from one eye, one leg a little longer. The eye stands outside 0..L, below 0."""
    g = .05*d; arc = [(math.sqrt(max(0, .25*d*d-v*v))-g, v) for v in (-.35*d, 0, .35*d)]; section = [(0, -.47*d), *arc, (0, .47*d)]; c, e = -1.15*d, .5*d
    loop = [(e*math.cos(a), 0, c+e*math.sin(a)) for a in (math.radians(k) for k in (40, 0, -45, -90, -135, -180, -220))]
    return sweep(section, [(g, 0, L), (g, 0, .1*d), *loop, (-g, 0, .1*d), (-g, 0, L-.8*d)], up=(0, 1, 0))


def spring_ring(rin, rout, t, size, n=28, opening=0):
    """A stamped ring with a gap and two ears with holes for the pliers; the ears look away from what it sits on: outward on a shaft, inward in a bore. `opening`: half its gap's width where the design draws one. (mesh, the holes)"""
    W = rout-rin; outer = size/2-rin < rout-size/2; half = math.asin(opening/rin) if opening else .5*W/(rin+W/2); ear = half+1.15*W/(rin+W/2); verts = []; at = [half, half+.35*(ear-half), half+.8*(ear-half), ear, ear+.12]; at += [at[-1]+(math.tau-2*at[-1])*i/n for i in range(1, n)]+[math.tau-a for a in reversed(at)]
    for a in at:
        k = min(a, math.tau-a); w = W*(1 if k <= ear-1e-6 else .55+.25*(1-math.cos(k))/2)
        r0, r1 = (rin, rin+w) if outer else (rout-w, rout)
        verts += [(r*math.cos(a), r*math.sin(a), z) for r, z in ((r0, 0), (r1, 0), (r1, t), (r0, t))]
    N = len(at); faces = [(4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j) for i in range(N-1) for j in range(4)]+[(0, 1, 2, 3), tuple(4*N-4+j for j in range(4))]
    mid = (half+ear)/2; r = rin+.56*W if outer else rout-.56*W; holes = []
    for a in (mid, -mid): h = lathe([(-t, 0), (-t, .2*W), (2*t, .2*W), (2*t, 0)], 8); h.transform(Matrix.Translation((r*math.cos(a), r*math.sin(a), 0))); holes.append(h)
    return mesh(verts, faces), holes


def seal(rin, rout, h):
    """A rubber ring: round in section, or, much wider than high, a flat ring with a bead along either edge."""
    w = rout-rin; n = 20 if rout < .02 else 32 if rout < .1 else 40 if w < 2.5*h else 48
    if w < 2.5*h: return lathe([(h/2+h/2*math.sin(a), (rin+rout)/2+w/2*math.cos(a)) for a in (math.tau*i/8 for i in range(8))], n)
    b, d = 1.1*h, .22*h; return lathe([(.3*h, rin), (.7*h, rin), (h, rin+.4*b), (h-d, rin+b), (h-d, rout-b), (h, rout-.4*b), (.7*h, rout), (.3*h, rout), (0, rout-.4*b), (d, rout-b), (d, rin+b), (0, rin+.4*b)], n)


def bearing(rin, rout, T, sealed=False):
    """Two races with a deep groove between them, in it the cage with its balls, or, sealed, the rubber shield. (races, balls, where: groove's two edges, cage's half thickness, ball radius, ball centres)"""
    S = rout-rin; c = .045*S; a, b = rin+.29*S, rout-.29*S; w = .4*T if sealed else .09*T; n = 24 if rout < .03 else 32; mid = T/2; rb = 0 if sealed else min(.3*S, .4*T); rm = (rin+rout)/2; k = 0 if sealed else min(13, max(7, int(math.tau*rm/(2.45*rb))))
    races = lathe([(c, rin), (T-c, rin), (T, rin+c), (T, a), (mid+w, a), (mid+w, b), (T, b), (T, rout-c), (T-c, rout), (c, rout), (0, rout-c), (0, b), (mid-w, b), (mid-w, a), (0, a), (0, rin+c)], n)
    at = [Vector((rm*math.cos(math.tau*i/k), rm*math.sin(math.tau*i/k), mid)) for i in range(k)]; balls = []
    for q in at:
        m = lathe([(rb*math.sin(u), rb*math.cos(u) if abs(u) < 1.5 else 0) for u in (math.radians(x) for x in (-90, -50, 0, 50, 90))], 8, .5); m.transform(Matrix.Translation(q)); balls.append(m)
    return races, balls, dict(a=a, b=b, w=w, mid=mid, rb=rb, at=at)


def nipple(line):
    """A grease nipple in the room of the design's two rods: thread, hexagon, neck, ball head with its mouth."""
    r, top, R, end = line; h = end-top; u = top+.45*h
    return [lathe([(0, 0), (0, .85*r), (.12*top, r), (u, r), (u, 0)], 12), lathe([(top, 0), (top, R), (u, R), (u, 0)], 6), lathe([(u-.05*h, 0), (u-.05*h, .82*R), (u+.05*h, .8*R), (u+.18*h, .42*R), (u+.26*h, .42*R), (u+.36*h, .62*R), (u+.45*h, .62*R), (end, .36*R), (end, .16*R), (end-.12*h, .1*R), (end-.12*h, 0)], 12)]


def coil(R, L, w, turns, top=None, seg=12, tails=0.):
    """Wound wire w thick, outside radius R, 0..L long, its end turns closed and ground flat. `top`: outside radius at the far end, for a cone. `tails`: how far each end runs on along the middle line, past 0 and L."""
    n = round(seg*turns); flat = .8; k = 5; closed = 1.06*w; verts = []; a, b = .5*w-.18*w*(not tails), L-.5*w+.18*w*(not tails); loops = turns-2*flat
    def height(u): return a+closed*u if u < flat else b-closed*(turns-u) if u > turns-flat else a+closed*flat+(b-a-2*closed*flat)*(u-flat)/loops
    path = [(height(turns*i/n), math.tau*turns*i/n, (R+((top or R)-R)*i/n)-w/2) for i in range(n+1)]
    for z, g, r in path:
        for j in range(k):
            f = math.tau*j/k; q = r+w/2*math.cos(f); verts.append((q*math.cos(g), q*math.sin(g), min(L, max(0, z+w/2*math.sin(f))) if not tails else z+w/2*math.sin(f)))
    m = mesh(verts, [(i*k+j, i*k+(j+1) % k, i*k+k+(j+1) % k, i*k+k+j) for i in range(n) for j in range(k)]+[tuple(range(k)), tuple(range(n*k, n*k+k))])
    if not tails: return m, []
    ends = []
    for (z, g, r), away in ((path[0], -1), (path[-1], 1)): d = Vector((math.cos(g), math.sin(g), 0)); q = d*r+Vector((0, 0, z)); end = (0 if away < 0 else L)+away*tails; ends.append(sweep(disc(.49*w, 6), [q+d*.1*w, d*.2*w+Vector((0, 0, z)), Vector((0, 0, z+away*.5*w)), Vector((0, 0, end))]))
    return m, ends


def spiral(rin, rout, h, t, turns, seg=16):
    """A flat strip t thick and h high wound like a clock's spring, from rin out to rout."""
    n = round(seg*turns); verts = []
    for i in range(n+1):
        g = math.tau*turns*(i-n)/n; r = rin+(rout-rin-t)*min(1, i/(n-seg*.75)); verts += [(q*math.cos(g), q*math.sin(g), z) for q, z in ((r, 0), (r+t, 0), (r+t, h), (r, h))]
    return mesh(verts, [(4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j) for i in range(n) for j in range(4)]+[(0, 1, 2, 3), tuple(range(4*n, 4*n+4))])


def disc_spring(R, r, h, t):
    """A dished ring of sheet: its rim stands at 0, its bore at h."""
    return lathe([(0, R), (0, R-.7*t), (h-t, r), (h, r), (h, r+.6*t), (.3*t, R-.6*t)], 28)
