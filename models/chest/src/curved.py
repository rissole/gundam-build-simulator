"""Cutters and solids for parts on the arm's slanted line and on round faces; a run's script may `from curved import *` after chest. Metres and degrees.

A place function turns (t, a, b) into a robot place: t along the round thing's own axis, a and b across it.
    arm(t, a, b)     the shoulder's line: t down the arm from the ball's middle, a outwards, b forwards. Angles: 0 along a, 90 along b
    hung(t, a, b)    the same t, a, b of the ring, for the ring half and its liner, which the design draws hanging on their peg: t runs along +Y there
Face(corners ..., inside=point) is one slanted or folded outer face of a plate: outlines on it, and fields sunk into it or standing on it, see there.
A face function turns (u, v, depth) into (t, a, b):
    ball(q, g, d)    on a ball of radius d: q degrees from the top of the line, g round it
    band(t, g, d)    on a cylinder of radius d: t along, g degrees round
    disc(ra, g, t)   on a flat ring at t: ra the radius, g degrees round
"""
import itertools, math
from chest import Vector, bmesh, boolean, bpy, build, folded, is_closed, pieces

BALL, S, K = (2.45, 0, 14.40), .258819, .965926                 # the ball's middle, and the lean of 15 degrees
PEG, C1, S1 = (2.072004, .272, 13.951584), -.273584, .961848    # where the ring half hangs, and how it is turned there
rad = math.radians


def arm(t, a, b): return BALL[0]+t*S+a*K, BALL[1]+b, BALL[2]-t*K+a*S
def hung(t, a, b): return PEG[0]+a*C1-b*S1, PEG[1]+t, PEG[2]+a*S1+b*C1
def ball(q, g, d): return -d*math.cos(rad(q)), d*math.sin(rad(q))*math.cos(rad(g)), d*math.sin(rad(q))*math.sin(rad(g))
def band(t, g, d): return t, d*math.cos(rad(g)), d*math.sin(rad(g))
def disc(ra, g, t): return t, ra*math.cos(rad(g)), ra*math.sin(rad(g))
def steps(a, b, step): n = max(1, round(abs(b-a)/step)); return [a+(b-a)*i/n for i in range(n+1)]


def _done(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    m = bpy.data.meshes.new('curved'); bm.to_mesh(m); bm.free(); return m


def rings(r, o, rows, place=arm):
    """A closed solid through rings of (t, a, b), all of one length; the first and the last are filled."""
    bm = bmesh.new(); V = [[bm.verts.new(r.local(o, place(*p))) for p in w] for w in rows]; n = len(rows[0])
    for a, b in zip(V, V[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    for w in (V[0], V[-1]): bmesh.ops.triangulate(bm, faces=[bm.faces.new(w)])
    return _done(bm)


def field(r, o, face, U, V, floor, top, slope, place=arm):
    """A cutter that sinks a field into a round face: U and V are the steps of its outline at `top`, just outside the part, and its floor lies at depth `floor`, smaller by `slope` (u, v) on every side."""
    bm = bmesh.new(); nu, nv = len(U)-1, len(V)-1; L = []
    for d, k in ((floor, 1), (top, 0)):
        L.append([[bm.verts.new(r.local(o, place(*face(u+k*slope[0]*((i == 0)-(i == nu)), v+k*slope[1]*((j == 0)-(j == nv)), d)))) for j, v in enumerate(V)] for i, u in enumerate(U)])
        for i in range(nu):
            for j in range(nv): P = L[-1]; bm.faces.new((P[i][j], P[i+1][j], P[i+1][j+1], P[i][j+1]))
    A, B = L; edge = [(i, 0) for i in range(nu)]+[(nu, j) for j in range(nv)]+[(i, nv) for i in range(nu, 0, -1)]+[(0, j) for j in range(nv, 0, -1)]
    for (i, j), (k, l) in zip(edge, edge[1:]+edge[:1]): bm.faces.new((A[i][j], A[k][l], B[k][l], B[i][j]))
    bmesh.ops.triangulate(bm, faces=bm.faces); return _done(bm)


def pushed(r, o, line, lo, hi, c, place):
    """A flat outline of (u, v), counter-clockwise, pushed from lo to hi with its edges already broken by c: place(u, v, along)."""
    n = len(line); small = []
    for i in range(n):
        (ax, ay), (x, y), (bx, by) = line[i-1], line[i], line[(i+1) % n]; e, f = math.hypot(x-ax, y-ay), math.hypot(bx-x, by-y)
        p, q = (-(y-ay)/e, (x-ax)/e), (-(by-y)/f, (bx-x)/f); k = c/(1+p[0]*q[0]+p[1]*q[1]); small.append((x+(p[0]+q[0])*k, y+(p[1]+q[1])*k))
    return rings(r, o, [[(*q, h) for q in w] for w, h in ((small, lo), (line, lo+c), (line, hi-c), (small, hi))], place)


def broken(o, c, angle=35, least=0):
    """Break every outward edge sharper than `angle` by c, before r.holes; least leaves out edges shorter than that. Edges that would tear the mesh stay as they are, are counted in the log, and the answer is False."""
    bm = bmesh.new(); bm.from_mesh(o.data); E = [e.index for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0) > rad(angle) and e.calc_length() >= least]; size = {e.index: e.calc_length() for e in bm.edges}; bm.free()
    def cut(S):
        bm = bmesh.new(); bm.from_mesh(o.data); bm.edges.ensure_lookup_table()
        bmesh.ops.bevel(bm, geom=[bm.edges[i] for i in S], offset=c, offset_type='OFFSET', segments=1, affect='EDGES', clamp_overlap=True); m = o.data.copy(); bm.to_mesh(m); bm.free()
        if is_closed(m) and not folded(m): return m
        bpy.data.meshes.remove(m)
    def most(S):                                                # the edges of S that can be broken together: halves of it, longest first
        if not S or cut(S): return S
        if len(S) == 1: return []
        a, b = most(S[:len(S)//2]), most(S[len(S)//2:]); return a+b if a and b and cut(a+b) else max(a, b, key=lambda s: sum(size[i] for i in s))
    E.sort(key=lambda i: -size[i]); S = most(E)
    if S: o.data = cut(S)
    if len(S) < len(E): print(f'    {o.name}: {len(E)-len(S)} of {len(E)} edges stay sharp, breaking them by {1000*c:g} would tear it; together {sum(size[i] for i in E if i not in S):.2f} m of {sum(size[i] for i in E):.2f}'); return False
    return True


def _v(a, b): return tuple(q-p for p, q in zip(a, b))
def _dot(a, b): return sum(p*q for p, q in zip(a, b))
def _x(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def _one(a): n = math.sqrt(_dot(a, a)); return tuple(p/n for p in a)
def turned(line): return line if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(line, line[1:]+line[:1])) > 0 else line[::-1]     # counter-clockwise


def inset(line, by):
    """A convex outline of (u, v) made smaller: by is one number, or one for each side, the first for the side from the first corner to the second. Sides too short for it disappear."""
    line = turned(line); n = len(line); by = by if isinstance(by, (list, tuple)) else [by]*n; out = line
    for i in range(n):
        a, b = line[i], line[(i+1) % n]; e = math.hypot(b[0]-a[0], b[1]-a[1])
        if e < 1e-6: continue
        q = (-(b[1]-a[1])*by[i]/e, (b[0]-a[0])*by[i]/e); out = parted(out, (a[0]+q[0], a[1]+q[1]), (b[0]+q[0], b[1]+q[1]), 0)[0]
        if len(out) < 3: raise ValueError(f'nothing is left of an outline made smaller by {by}')
    return out


def clipped(line, k):
    """Its corners cut off, k along both sides, never more than 0.4 of a side; k may be a list, one a corner, 0 leaves it."""
    n = len(line); k = k if isinstance(k, (list, tuple)) else [k]*n; out = []
    for i in range(n):
        p = line[i]
        if not k[i]: out.append(p); continue
        for q in (line[i-1], line[(i+1) % n]): e = math.hypot(q[0]-p[0], q[1]-p[1]); f = min(k[i]/e, .4) if e > 1e-6 else 0; out.append((p[0]+(q[0]-p[0])*f, p[1]+(q[1]-p[1])*f))
    return out


def parted(line, a, b, gap):
    """A convex outline cut in two along the line through a and b, with a band of width gap left between them: left of a to b, right of it."""
    e = math.hypot(b[0]-a[0], b[1]-a[1]); q = (-(b[1]-a[1])/e, (b[0]-a[0])/e); out = []
    for s in (1, -1):
        h = [s*(q[0]*(p[0]-a[0])+q[1]*(p[1]-a[1]))-gap/2 for p in line]; new = []
        for i in range(len(line)):
            p, z, m = line[i], line[(i+1) % len(line)], h[(i+1) % len(line)]
            if h[i] >= 0: new.append(p)
            if (h[i] > 0) != (m > 0) and abs(h[i]-m) > 1e-9: f = h[i]/(h[i]-m); new.append((p[0]+(z[0]-p[0])*f, p[1]+(z[1]-p[1])*f))
        out.append(new)
    return out


def _safe(o, what, tools):
    """Union or difference that leaves the mesh closed, unfolded and in one piece: as it is, or on a mesh of triangles, all tools at once or one by one, or with tools a hair smaller. Says so where nothing helps."""
    was = o.data.copy(); n = pieces(was); good = lambda m: is_closed(m) and not folded(m) and pieces(m) <= n
    for tri, single, small in itertools.product((0, 1), (0, 1), (1, .9993, .998)):
        m = was.copy()
        if tri: bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(m); bm.free()
        T = tools()
        for t in T if small < 1 else (): c = sum((v.co for v in t.vertices), Vector())/len(t.vertices); [setattr(v, 'co', c+(v.co-c)*small) for v in t.vertices]
        for part in ([[t] for t in T] if single else [T]): boolean(m, part, what)
        if good(m):
            if tri: bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.dissolve_limit(bm, angle_limit=1e-4, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'}); k = m.copy(); bm.to_mesh(k); bm.free(); m = k if good(k) else m
            o.data = m; return True
    boolean(o.data, tools(), what); print(f'    {o.name}: a field tears the mesh, {what.lower()}'); return False


class Face:
    """One outer face of a plate, from its corners in robot metres in order round it, flat or folded once along a diagonal; inside is any point behind it.
    f.line                      its own outline as (u, v): u from the first corner to the second, v across, metres
    f.seen('y', [(x, z), ..])   an outline given in robot axes, looking along x, y or z, put on the face
    f.at(u, v, d)               the robot place, d deep in the part, negative outside it
    f.sunk(r, o, line, deep, slope, back=0)     cut a field with a flat floor into it, its floor smaller by slope all round. back=.020: the same from behind into a plate 20 thick
    f.proud(r, o, line, high, slope)            let a field stand on it, its top smaller by slope all round
    Outlines are convex; inset, clipped and parted make them."""

    def __init__(s, *P, inside):
        n = (0, 0, 0); s.o = P[0]
        for a, b in zip(P, P[1:]+P[:1]): n = tuple(p+q for p, q in zip(n, _x(_v(s.o, a), _v(s.o, b))))
        n = _one(n); s.n = n if _dot(_v(s.o, inside), n) > 0 else tuple(-p for p in n)
        e = _v(P[0], P[1]); k = _dot(e, s.n); s.u = _one(tuple(p-k*q for p, q in zip(e, s.n))); s.v = _x(s.n, s.u); m = tuple(sum(p[i] for p in P)/len(P) for i in range(3))
        if _dot(_v(s.o, m), s.v) < 0: s.v = tuple(-p for p in s.v)
        flat = [(*s.uv(p), _dot(_v(s.o, p), s.n)) for p in P]; s.line = turned([p[:2] for p in flat]); s.fold = None; s.planes = [s._plane(*flat[:3])]
        if len(P) == 4 and abs(s._deep(flat[3], s.planes[0])-flat[3][2]) > 1e-5:
            i = 0 if flat[3][2] > s._deep(flat[3], s.planes[0]) else 1; a, b, c, d = flat[i:]+flat[:i]; s.fold = a[:2], c[:2]; s.planes = [s._plane(a, b, c), s._plane(a, c, d)]

    @staticmethod
    def _plane(a, b, c): n = _x(_v(a, b), _v(a, c)); return -n[0]/n[2], -n[1]/n[2], a[2]+(n[0]*a[0]+n[1]*a[1])/n[2]
    @staticmethod
    def _deep(p, w): return w[0]*p[0]+w[1]*p[1]+w[2]
    def uv(s, p): return _dot(_v(s.o, p), s.u), _dot(_v(s.o, p), s.v)
    def at(s, u, v, d): h = d+max(s._deep((u, v), w) for w in s.planes); return tuple(p+u*a+v*b+h*c for p, a, b, c in zip(s.o, s.u, s.v, s.n))

    def seen(s, axis, line):
        i = 'xyz'.index(axis); out = []
        for p in line:
            q = list(p); q.insert(i, 0.); hit = []
            for w in s.planes: m = tuple(c-w[0]*a-w[1]*b for a, b, c in zip(s.u, s.v, s.n)); hit.append((w[2]+_dot(m, s.o)-_dot(m, q))/m[i])
            t = min(hit) if s.n[i] < 0 else max(hit)                # the part is what lies behind all its planes
            q[i] = t; out.append(s.uv(q))
        return turned(out)

    def _tools(s, r, o, rows, over=0):
        """Closed convex solids through outlines at their depths: one, or one each side of the fold, which reach over it by `over`."""
        out = []
        for side in (0, 1) if s.fold else (None,):
            P = []; mid = None
            for line, d in rows:
                h = line if side is None else parted(line, *s.fold, -2*over)[side]
                if len(h) < 3: continue
                if mid is None: c = [sum(p[i] for p in h)/len(h) for i in (0, 1)]; mid = max(s.planes, key=lambda w: s._deep(c, w)); k = math.sqrt(1+mid[0]**2+mid[1]**2)
                P += [tuple(p+u*a+v*b+(d*k+s._deep((u, v), mid))*n for p, a, b, n in zip(s.o, s.u, s.v, s.n)) for u, v in h]
            if P: out.append(build(('hull', P), r.parts[o.name].at))
        return out

    def sunk(s, r, o, line, deep, slope=.004, back=0, out=.02):
        line = turned(line); small = inset(line, slope); _safe(o, 'DIFFERENCE', lambda: s._tools(r, o, [(line, back+.001), (line, back), (small, back-deep)] if back else [(line, -out), (line, 0), (small, deep)], .0001))

    def proud(s, r, o, line, high, slope=.004, bite=.003):
        line = turned(line); _safe(o, 'UNION', lambda: s._tools(r, o, [(line, bite), (line, 0), (inset(line, slope), -high)]))
