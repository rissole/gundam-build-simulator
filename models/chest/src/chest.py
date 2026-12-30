"""The chest's models, and through models/boosters/src and models/leg-engine/src the boosters' and the calf engine's: start from the design, shape, check against the design, place every copy, export.

A run's script, from the repository root:  blender --background --factory-startup --python models/chest/src/RUN.py

    import sys; sys.path.insert(0, 'models/chest/src')
    from chest import Run
    r = Run('chest_base_mounts')        # a fresh scene: one object a part number, in its place, exact, in its finish
    o = r['CH-106']                     # vertices are metres from the object's origin; r.local(o, (x, y, z)) turns a place on the robot into that
    r.body(o)                           # its solid again without any hole; shape and bevel that, then
    r.holes(o)                          # cuts the design's holes back in, exact
    r.join(o, tool, ...)                # r.cut(o, tool, ...) likewise: clean solids; the tools are used up
    r.solid('box', x0, x1, y0, y1, z0, z1, on=o)      # a tool in robot metres: box, bar, rod, ball or prism as in the design's kit.py
    r.paint(o, 'K.Steel', test)         # faces where test(middle, normal) is true, in robot axes
    r.finish()                          # finish, save, check, place, export, sheet: prints PASS or what is wrong

From a shell:  blender --background --factory-startup --python models/chest/src/chest.py -- start RUN [RUN ...]
draws models/chest/work/RUN/start.jpg: every part from in front above and from behind below; red must stay as it is. `-- blocks RUN` puts the block-outs through the check.
RUN.py `-- only 106 110` checks and draws just those, in work/RUN/only.png, and saves nothing.
`-- selftest` instead shows that the check catches what it should.
"""
import itertools, math, os, subprocess, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path[:0] = [p for p in (HERE, os.path.join(ROOT, 'models/kit/src'), os.path.join(ROOT, 'models/power-core/src')) if p not in sys.path]
import bmesh, bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import design as D                              # which design: the chest's, or the one another project has imported under this name before (models/boosters/src/boosters.py)
from skin import EXTRA, material, skin

KEEP = .0006        # m: how far a kept face may be off; on parts under 60 mm .0004
GROW = .010         # m: how far a part may stand out past the design's solid where nothing is in the way
def edge(size): return min(.006, max(.0025, .02*size))      # m: beside the design's own edges, where breaking the edge moves the face; 2.2 times that round an outer corner
def land(size): return min(.010, max(.0015, .07*size))      # m: what stays of a relieved seat, in from its edges and round its holes
LIGHT = {'K.Steel': -.35, 'K.Chrome': -.6, 'K.Ivory': -.1, 'K.Red': .1, 'K.Ochre': .1}     # exposure of the sheet: bright metal needs less than dark
FLOOR = 1.7         # how much wider than any other flat the floor of a pocket may be
def scratch(size): return min(.0025, max(.0008, .01*size))  # m: a groove or pad shallower than this is no form: it leaves a flat bare
def wall(size): return min(.006, max(.0015, .02*size))      # m: the thinnest wall; thinner only where the design itself is, and then half of that
FORM = .05          # the share of a part's surface that must differ from the block-out by more than most of a scratch: under it nobody has shaped the part
TOOTH = .001        # m: the least a tooth may be thick on a part given `teeth`, small modules are thinner than any wall
FILM = 3e-5         # m2: how much metal of no thickness may be left, one side of it: slivers in corners
BORE = .5           # the share of every hole's wall that stays, also of small ones, whose walls the even spread over a part misses
UNDER = .0012       # m: how far from an edge the seat of a screw or washer starts to be watched
EYE = {12: .015, 16: .0175, 24: .025}      # m: half the flange a lifting eye stands on (DIN 580)
SEAT = .35          # and the share of it that still touches


# --- solids --------------------------------------------------------------------------------------------------------
def sides(r, hole):
    n = math.pi/math.acos(1-min(.0004/max(r, .001), .5))
    return max(12 if hole else 24, 4*math.ceil(n/4))


def build(spec, at, hole=False, phase=0, frame=None):
    """A closed mesh from the design's data, its points measured from `at`, and turned by `frame` if there is one."""
    kind = spec[0]
    if frame is not None and kind in ('cut', 'moved'): m = build(spec, at, hole, phase); turn(m, frame); return m
    if kind == 'cut':
        m = build(spec[1], at); boolean(m, [build(s, at, True) for s in spec[2]], 'DIFFERENCE'); return m
    if kind == 'moved':
        A, b = np.array(spec[2]), np.array(spec[3]); m = build(spec[1], (0, 0, 0), hole, phase); v = (points(m)-b)@np.linalg.inv(A).T-np.array(at)
        m.vertices.foreach_set('co', v.astype(np.float32).ravel())
        if np.linalg.det(A) < 0: m.flip_normals()
        m.update(); return m
    bm = bmesh.new(); far = lambda p: Vector([p[i]-at[i] for i in range(3)] if frame is None else frame@np.array([p[i]-at[i] for i in range(3)]))
    if kind == 'hull':
        bmesh.ops.convex_hull(bm, input=[bm.verts.new(far(p)) for p in spec[1]])
    elif kind == 'faces':
        known = {}
        def vert(p):
            k = tuple(round(v, 6) for v in p)
            if k not in known: known[k] = bm.verts.new(far(p))
            return known[k]
        for f in spec[1]:
            f = list(dict.fromkeys(vert(p) for p in f))
            if len(f) > 2 and not bm.faces.get(f): bm.faces.new(f)
    else:
        _, o, d, line, n = spec; d, e, f = D.kit._basis(d); line = [p for i, p in enumerate(line) if math.dist(p, line[i-1]) > 1e-7]
        n = n or sides(max(r for _, r in line), hole); rings = []
        for t, r in line:
            c = [o[i]+t*d[i] for i in range(3)]
            rings.append([bm.verts.new(far(c))] if r < 1e-7 else [bm.verts.new(far([c[i]+r*(math.cos(2*math.pi*(j+phase)/n)*e[i]+math.sin(2*math.pi*(j+phase)/n)*f[i]) for i in range(3)])) for j in range(n)])
        for a, b in zip(rings, rings[1:]+rings[:1]):
            for j in range(n):
                q = list(dict.fromkeys((a[j % len(a)], a[(j+1) % len(a)], b[(j+1) % len(b)], b[j % len(b)])))
                if len(q) > 2: bm.faces.new(q)
    if kind != 'turn' or max(r for _, r in line) < .2: bmesh.ops.dissolve_limit(bm, angle_limit=1e-4, verts=bm.verts, edges=bm.edges)       # the end of a wide tube stays in slices: as one face with a slit it breaks the next boolean
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    m = bpy.data.meshes.new('solid'); bm.to_mesh(m); bm.free()
    return m


def boolean(m, tools, what, solvers=('MANIFOLD', 'EXACT')):
    """Union or difference on mesh m in place. Faces keep their finish; the tools are used up."""
    o = bpy.data.objects.new('work', m); bpy.context.scene.collection.objects.link(o); used = []
    for t in tools:
        q = t if isinstance(t, bpy.types.Object) else bpy.data.objects.new('tool', t)
        if q.name not in bpy.context.scene.collection.all_objects: bpy.context.scene.collection.objects.link(q)
        k = o.modifiers.new('b', 'BOOLEAN'); k.operation, k.solver, k.object = what, 'MANIFOLD', q; used.append(q)
    best = None; was = abs(volume(m))                 # a cut can leave a face bent over itself, or nothing at all, and closed: then the plain result, then the slower solver
    good = lambda t: is_closed(t) and not folded(t) and abs(volume(t)) > .001*was
    for solver in solvers:
        for k in o.modifiers: k.solver = solver
        bpy.context.view_layer.update(); new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        for tidy in (True, False):
            bm = bmesh.new(); bm.from_mesh(new)
            if tidy:
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
                if what == 'UNION': bmesh.ops.dissolve_limit(bm, angle_limit=1e-4, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'})
            t = bpy.data.meshes.new('try'); [t.materials.append(x) for x in m.materials]; bm.to_mesh(t); bm.free()
            if best is None or good(t): best, t = t, best
            if t: bpy.data.meshes.remove(t)
            if good(best): break
        bpy.data.meshes.remove(new)
        if good(best): break
    bm = bmesh.new(); bm.from_mesh(best); bm.to_mesh(m); bm.free(); bpy.data.meshes.remove(best)
    for q in [*used, o]:
        d = q.data; bpy.data.objects.remove(q)
        if d is not m and not d.users: bpy.data.meshes.remove(d)
    m.update()


def turn(m, R): m.vertices.foreach_set('co', (points(m)@R.T).astype(np.float32).ravel()); m.update()


def bores(piece):
    """The design's cuts as they are made. A wide and a narrow bore on one axis that only meet end to end leave a lid of no thickness between them: there the narrow one runs on into the wide, 1 mm or half its length. No metal goes that the design keeps."""
    cuts = list(D.solids(piece)[1]); ends = []
    for c in cuts:                                                       # a plain round bore: its radius and its two ends
        (a, r), (b, q), *rest = c[3] if c[0] == 'turn' and len(c[3]) == 4 else ((0, 0), (0, 1)); plain = r == q and rest == [(b, 0), (a, 0)]
        ends.append((r, [np.array(c[1])+t*np.array(c[2]) for t in (a, b)]) if plain else None)
    for i, n in enumerate(ends):
        for w in ends if n else ():
            if not w or w[0] <= n[0]: continue
            for e, g in ((0, 0), (0, 1), (1, 0), (1, 1)):
                on, far = n[1][e]-n[1][1-e], w[1][1-g]-w[1][g]; long = np.linalg.norm(far)
                if np.linalg.norm(n[1][e]-w[1][g]) > 2e-6 or np.linalg.norm(on/np.linalg.norm(on)-far/long) > 1e-6: continue
                kind, o, d, line, k = cuts[i]; t = [line[0][0], line[1][0]]; t[e] += (1 if e else -1)*min(.001, long/2)
                cuts[i] = (kind, o, d, [(t[0], n[0]), (t[1], n[0]), (t[1], 0), (t[0], 0)], k)
    return cuts


def cut_all(m, tools, stray=lambda t, which: False):
    """Cut what tools(phase) makes, all at once; or one after the other where that leaves a flap or, says stray, a face across a hole, with the facets of a round one turned a little if it still does."""
    least = .001*abs(volume(m)); good = lambda t: is_closed(t) and not folded(t) and abs(volume(t)) > least
    was, start = m.copy(), m.copy(); boolean(m, tools(0), 'DIFFERENCE'); new = None
    if not (good(m) and not stray(m, range(len(tools(0))))) and good(was):
        todo = [(i, 0) for i in range(len(tools(0)))]                       # (which, how often it failed): one that fails waits until the others are through
        while todo:
            i, n = todo.pop(0); new = was.copy(); boolean(new, [tools((0, .3, .55, .8)[n % 4])[i]], 'DIFFERENCE', ('MANIFOLD', 'EXACT')[::1 if n < 4 else -1])
            if good(new) and not stray(new, [i]): bpy.data.meshes.remove(was); was = new; continue
            bpy.data.meshes.remove(new); new = None; todo.append((i, n+1))
            if n > 6: break
        if new is None:                                                      # last: the same all at once on a mesh of triangles, which can't bend over themselves
            new = start.copy(); bm = bmesh.new(); bm.from_mesh(new); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(new); bm.free(); boolean(new, tools(0), 'DIFFERENCE')
            if not good(new) or stray(new, range(len(tools(0)))): bpy.data.meshes.remove(new); new = None
        if new: bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(m); bm.free(); m.update()
    for t in {t.name: t for t in (was, start, new) if t}.values(): bpy.data.meshes.remove(t)


def folded(m):
    """Faces whose triangles cover more than the face: they would show as a flap across a hole."""
    m.update(); m.calc_loop_triangles(); a = [0]*len(m.polygons)
    for t in m.loop_triangles: a[t.polygon_index] += t.area
    return sum(abs(v-f.area) > 1e-7+.01*f.area for v, f in zip(a, m.polygons))


def points(m): v = np.empty(3*len(m.vertices), np.float32); m.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
def volume(m): bm = bmesh.new(); bm.from_mesh(m); v = bm.calc_volume(signed=True); bm.free(); return v
def shells(m):
    """How many separate solids a mesh is, and the middle of every hollow shut in inside one."""
    bm = bmesh.new(); bm.from_mesh(m); left = set(bm.faces); n = 0; shut = []
    while left:
        todo = [left.pop()]; part = list(todo)
        while todo:
            for e in todo.pop().edges:
                for f in e.link_faces:
                    if f in left: left.discard(f); todo.append(f); part.append(f)
        if sum(f.normal.dot(f.calc_center_median())*f.calc_area() for f in part) > 0: n += 1
        else: shut.append(sum((f.calc_center_median() for f in part), Vector())/len(part))
    bm.free(); return n, shut


def pieces(m): return shells(m)[0]
def films(m, t):
    """Metal of no thickness, which a cut leaves over a pocket or across a hole when its tool ends exactly in a face: closed, the right volume, and the pocket can't be seen. Its area on one side, and where the most of it is."""
    m.calc_loop_triangles(); v = points(m); step = min(.010, max(.0015, float(np.ptp(v, axis=0).max())/110)); sum_, big = 0., {}
    def metal(p, d): n = t.ray_cast(p, d)[1]; return n is not None and n.dot(d) > 0
    for f in m.loop_triangles:
        a, b, c = v[list(f.vertices)]; k = np.arange(1, 2+min(4000, int(f.area/step**2))); u, w = k*.7548776662 % 1, k*.5698402910 % 1; n = Vector(f.normal)
        if len(k) == 1: u, w = np.array([1/3]), np.array([1/3])
        over = u+w > 1; u[over], w[over] = 1-u[over], 1-w[over]
        for p in map(Vector, a+u[:, None]*(b-a)+w[:, None]*(c-a)):
            if any(q[1].dot(n) < -.9 for q in t.find_nearest_range(p, 2e-5)) and not metal(p+n*4e-5, n) and not metal(p-n*4e-5, -n):
                sum_ += f.area/len(k)/2; g = big.setdefault(f.polygon_index, [0., p]); g[0] += f.area/len(k)
    return sum_, max(big.values(), key=lambda g: g[0])[1] if big else None


def triangles(m): m.calc_loop_triangles(); return len(m.loop_triangles)
def is_closed(m): bm = bmesh.new(); bm.from_mesh(m); ok = bool(bm.faces) and all(e.is_manifold for e in bm.edges); bm.free(); return ok
def tree(m):
    """For the nearest point and for rays. A long slim part is cut into short lengths first: on slivers 4.7 m long the search itself is up to 0.6 mm out."""
    v = points(m); size = np.ptp(v, axis=0); k = int(size.argmax()); step = .25 if size[k] > 1.5 else size[k]/6 if size[k] > max(.2, 5*sorted(size)[1]) else 0
    if step:
        bm = bmesh.new(); bm.from_mesh(m); n = Vector([i == k for i in range(3)])
        for at in np.arange(v[:, k].min()+step, v[:, k].max()-.01*step, step): bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=n*float(at), plane_no=n)
        t = BVHTree.FromBMesh(bm); bm.free(); return t
    m.calc_loop_triangles(); return BVHTree.FromPolygons([tuple(v.co) for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles], all_triangles=True)


def inside(t, p):
    d = Vector((.2061, .4193, .8841)).normalized(); n = t.ray_cast(Vector(p), d)[1]
    return n is not None and n.dot(d) > 0


def centroid(m):
    m.calc_loop_triangles(); v = points(m); f = np.array([t.vertices[:] for t in m.loop_triangles]); a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    w = np.einsum('ij,ij->i', a, np.cross(b, c)); return ((a+b+c)*w[:, None]).sum(0)/w.sum()/4


def from_edge(m, P):
    """How far each point is from an edge of the shape."""
    bm = bmesh.new(); bm.from_mesh(m); edges = [(np.array(e.verts[0].co), np.array(e.verts[1].co)) for e in bm.edges if e.is_manifold and e.calc_face_angle(0) > .35]; bm.free(); near = np.full(len(P), 9.)
    for a, b in edges:
        d = b-a; h = np.clip(((P-a)@d)/(d@d+1e-18), 0, 1); near = np.minimum(near, np.linalg.norm(P-a-h[:, None]*d, axis=1))
    return near


def bare(m, skip=(), fine=0):
    """Flats with nothing on them: for each flat the widest empty circle in it (m), its middle, the way it faces, and whether it is the floor of something.
    Whatever stays within `fine` of the flat, a scratch or a thin pad, is part of it."""
    bm = bmesh.new(); bm.from_mesh(m); bm.faces.ensure_lookup_table(); m.calc_loop_triangles(); tris, seen, out = {}, set(), []
    for t in m.loop_triangles: tris.setdefault(t.polygon_index, []).append([m.vertices[i].co for i in t.vertices])
    for f in sorted(bm.faces, key=lambda f: -f.calc_area()):
        if f.index in seen or f.material_index in skip: continue
        n0, d0 = f.normal.copy(), f.normal.dot(f.verts[0].co); inner, todo = {f}, [f]
        while todo:
            for e in todo.pop().edges:
                for g in e.link_faces:
                    if g not in inner and g.material_index not in skip and all(abs(v.co.dot(n0)-d0) < max(fine, 2e-4) for v in g.verts): inner.add(g); todo.append(g)
        flat = [g for g in inner if g.normal.dot(n0) > .9998]; seen |= {g.index for g in flat}; area = sum(g.calc_area() for g in flat)
        if area < .001: continue
        rim = [e for g in inner for e in g.edges if any(k not in inner for k in e.link_faces)]; around = sum(e.calc_length() for e in rim)
        floor = sum(e.calc_length() for e in rim if e.is_manifold and e.calc_face_angle_signed(0) < 0) > .5*around
        step = math.sqrt(area)/40; P = []
        for g in flat:
            for a, b, c in tris[g.index]:
                n = 1+int(((b-a).cross(c-a)).length/2/step**2); u = np.arange(1, n+1)*.7548776662 % 1; w = np.arange(1, n+1)*.5698402910 % 1; over = u+w > 1; u[over], w[over] = 1-u[over], 1-w[over]
                P += list(np.array(a)+u[:, None]*np.array(b-a)+w[:, None]*np.array(c-a))
        P = np.array(P); far = np.full(len(P), 9.)
        for e in rim:
            a = np.array(e.verts[0].co); d = np.array(e.verts[1].co)-a; h = np.clip(((P-a)@d)/(d@d+1e-18), 0, 1); far = np.minimum(far, np.linalg.norm(P-a-h[:, None]*d, axis=1))
        i = far.argmax(); out.append((2*far[i], P[i], '-+'[max(n0, key=abs) > 0]+'XYZ'[max(range(3), key=lambda i: abs(n0[i]))], floor))
    bm.free(); return sorted(out, key=lambda o: -o[0])


def form(m, solid, size, small):
    """The share of m's surface that lies off the block-out: pockets, pads, tapers, but no broken edges and no paint."""
    t = tree(solid); near = [t.find_nearest(Vector(p)) for p in dots(m, min(.02, max(.002, size/90)))[0]]; off = np.array([n[3] > .75*scratch(size) for n in near])
    if off.any(): rim = from_edge(solid, np.array([n[0][:] for n in near])[off]); deep = np.array([n[3] for n in near])[off]; e = min(edge(size), .15*small); off[np.nonzero(off)[0][(rim < e) & (deep < .55*e)]] = False      # a broken edge: close to an edge of the block-out, and no deeper than a bevel's middle
    return float(np.mean(off))


def beside(d, p):
    """How thick the design is where it comes nearest to a point outside it: metal that stands out of a sheet is sheet."""
    q, n, _, _ = d.find_nearest(p); far = d.ray_cast(q-n*2e-5, -n)[3]; return 9. if far is None else far


def thin(m, solid, least):
    """Where a wall is thinner than `least`, or than half of what the design has there: (thickness, middle of the wall, area it stands for), thinnest first."""
    t, d = tree(m), tree(solid); size = max((points(m).max(0)-points(m).min(0))); step = min(.011, max(.002, size/110)); P, N, near = dots(m, step); out = []
    for p, n, e in zip(P, N, near):
        if e < .3*least: continue                                               # beside an edge everything is thin
        p, n = Vector(p), Vector(n); q, back, _, far = t.ray_cast(p-n*2e-5, -n, least)
        if q is None or back.dot(n) > -.85: continue
        mid = p-n*far/2; a, b = d.ray_cast(mid, n), d.ray_cast(mid, -n); was = a[3]+b[3] if a[0] and b[0] and a[1].dot(n) > 0 else beside(d, mid)
        if far < min(least, .5*was)-1e-4: out.append((far, mid))
    return sorted(((f, p, step*step/2) for f, p in out), key=lambda o: o[0])


def from_corner(m, P):
    """How far each point is from an outer corner, where three edges of the shape meet."""
    bm = bmesh.new(); bm.from_mesh(m); C = np.array([v.co[:] for v in bm.verts if sum(e.is_manifold and e.calc_face_angle(0) > .35 for e in v.link_edges) > 2]).reshape(-1, 3); bm.free()
    return np.min(np.linalg.norm(P[:, None]-C[None], axis=2), axis=1) if len(C) and len(P) else np.full(len(P), 9.)


def dots(m, step, edges=True):
    """Points spread over a mesh with the way out and how far each is from an edge of the shape."""
    m.calc_loop_triangles(); v = points(m); P, N = [], []
    for t in m.loop_triangles:                       # an even spread by area, one at least in every triangle
        a, b, c = v[list(t.vertices)]; k = np.arange(1, 2+min(4000, int(t.area/step**2))); u, w = k*.7548776662 % 1, k*.5698402910 % 1
        if len(k) == 1: u, w = np.array([1/3]), np.array([1/3])
        over = u+w > 1; u[over], w[over] = 1-u[over], 1-w[over]; P += list(a+u[:, None]*(b-a)+w[:, None]*(c-a)); N += [tuple(t.normal)]*len(k)
    P = np.array(P); return P, np.array(N), from_edge(m, P) if edges else None


# --- turning a copy to its place ---------------------------------------------------------------------------------------
def _turns_cube():
    cube = [np.array(m) for m in ([[a if k == i else 0 for k in range(3)], [b if k == j else 0 for k in range(3)], [c if k == 3-i-j else 0 for k in range(3)]]
            for i in range(3) for j in range(3) if i != j for a in (1, -1) for b in (1, -1) for c in (1, -1)) if np.linalg.det(m) > 0]
    return sorted(cube, key=lambda m: -np.trace(m))


def _turns():
    cube = _turns_cube(); yield from cube
    for a in [k for g in range(5, 360, 5) if g % 90 for k in (g,)]:
        for axis in 'YXZ':
            t = np.array(Matrix.Rotation(math.radians(a), 3, axis))
            for m in cube: yield t@m


def main_axes(m):
    """A solid's axes of inertia as columns, and its three moments: the same solid turned any way has the same moments and its axes turned with it."""
    m.calc_loop_triangles(); v = points(m)-centroid(m); f = np.array([t.vertices[:] for t in m.loop_triangles]); a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; w = np.einsum('ij,ij->i', a, np.cross(b, c)); s = a+b+c
    k, e = np.linalg.eigh(sum(np.einsum('i,ij,ik->jk', w, p, p) for p in (a, b, c, s))/120); return k, e


def by_axes(m, n):
    """Turns, and mirrored turns, that lay solid m's main axes on solid n's: for copies that stand at an angle of their own. None where two moments are alike."""
    (k, e), (l, g) = main_axes(m), main_axes(n)
    if min(abs(k[1]-k[0]), abs(k[2]-k[1])) < .004*k[2] or abs(k-l).max() > .004*k[2]: return [], []
    all_ = [g@np.diag(d)@e.T for d in itertools.product((1., -1.), repeat=3)]; return [r for r in all_ if np.linalg.det(r) > 0], [r@np.diag((-1., 1, 1)) for r in all_ if np.linalg.det(r) < 0]


class Part:
    """One part number: the design's solid, its holes, its kept places, and every place it goes."""
    def __init__(s, pn):
        s.pn, s.placed = pn, D.of(pn); s.sub, s.q = D.first(s.placed); s.piece = s.q.piece
        F, off = np.array(s.q.flip, float), np.array(s.q.off, float)                 # as the design draws it; a piece that is only ever drawn mirrored is modelled in place too
        s.at = np.round((np.array(s.q.lo)+np.array(s.q.hi))/2, 4); s.home = tuple((s.at-off)*F)
        s.about = 'ZYX'; s.F = F; s.solid = s.fill(True); s.g = centroid(s.solid); s.v = volume(s.solid)

    def true(s, m, R):
        """The joined solids' surface lies on theirs. Where two of them cross at a hair's angle the boolean once moved an edge by 9 mm."""
        P = dots(m, min(.03, max(.01, max(s.piece.size)/60)))[0]@(np.eye(3) if R is None else R)+s.home
        def sag(q):                                                                  # a hexagon's flats lie inside the circle its depth is measured from
            while q[0] == 'moved': q = q[1]
            return max(k for _, k in q[3])*(1-math.cos(math.pi/q[4])) if q[0] == 'turn' and len(q) > 4 and 2 < q[4] < 12 else 0
        room = .0015+max(sag(D.solid(a)) for a in s.piece.add); return all(-.0015 < max(a.depth(tuple(p)) for a in s.piece.add) < room for p in P)

    def fill(s, holes):
        add = D.solids(s.piece)[0]; R = s.frame()
        for grow, one in ((0, 0), (1e-4, 0), (5e-5, 1), (2e-4, 1)) if len(add) > 1 else ((0, 0),):       # solids that only just touch may not join: then a hair of overlap; many short lengths of cable one after the other
            m, *more = [build(a, s.home, frame=R) for a in add]
            for t in more if grow else ():
                v = points(t); w = v-v.mean(0); t.vertices.foreach_set('co', (v+grow*(w/np.maximum(np.linalg.norm(w, axis=1), 1e-9)[:, None] if one else w)).astype(np.float32).ravel()); t.update()
            for t in [[t] for t in more] if one else [more] if more else []: boolean(m, t, 'UNION')
            good = is_closed(m) and not folded(m) and pieces(m) == 1 and s.true(m, R)
            if holes and s.piece.cut: good = s.drill(m, R) and good
            if good: break
        if holes: s.sound = good
        if R is not None: turn(m, R.T)
        return s.face(m)

    def frame(s):
        """Slanting parts, the shoulder's and the seat's, are joined and cut standing upright: slanted, their flat faces are flat only to the last digit and leave flaps."""
        for a in D.solids(s.piece)[0]:
            while a[0] == 'cut': a = a[1]
            if a[0] == 'turn' and max(abs(v) for v in a[2]) < 1-1e-9: d, e, f = D.kit._basis(a[2]); return np.array([f, e, d])       # in this order a turn; e, f, d would be a mirror
        for a in D.solids(s.piece)[0]:                                                                       # none turned: the first box that leans
            if a[0] != 'hull' or len(a[1]) != 8: continue
            E = sorted((np.array(p)-a[1][0] for p in a[1][1:]), key=np.linalg.norm); E = [e/np.linalg.norm(e) for e in E]
            for e, f in ((e, f) for i, e in enumerate(E) for f in E[i+1:] if abs(e@f) < 1e-9):
                R = np.array([e, f, np.cross(e, f)]); q = (np.array(a[1])-a[1][0])@R.T
                if all(len({round(v, 7) for v in c}) == 2 for c in q.T):
                    if (abs(R) > 1-1e-9).any(1).all(): break                                                 # it stands straight already
                    return R

    def face(s, m):
        if np.prod(s.F) < 0 or (s.F < 0).any():
            m.vertices.foreach_set('co', (points(m)*s.F).astype(np.float32).ravel())
            if np.prod(s.F) < 0: m.flip_normals()
            m.update()
        return m

    def drill(s, m, R=None):
        cuts = bores(s.piece); tools = lambda f: [build(c, s.home, True, f, R) for c in cuts]
        def stray(t, which):                                                                                # a face left standing across a hole
            faces = tree(t); back = np.eye(3) if R is None else R; a = np.array([getattr(b, w) for b in s.piece.add for w in ('lo', 'hi')]); rng = np.random.default_rng(1)
            for c in (s.piece.cut[k] for k in which):
                lo, hi = np.maximum(c.lo, a.min(0)), np.minimum(c.hi, a.max(0)); P = [p for p in rng.uniform(lo, hi, (60, 3)) if c.depth(tuple(p)) > .0003][:20] if (hi > lo).all() else []
                for p in P:
                    for d in (*np.eye(3), *-np.eye(3)):
                        hit = faces.ray_cast(Vector((p-s.home)@back.T), Vector(d@back.T))[0]
                        if hit is not None and c.depth(tuple(np.array(hit)@back+s.home)) > KEEP: return True      # the facets of a wide round hole lie up to .4 mm inside its circle
            return False
        every = range(len(s.piece.cut)); stray = stray if len(D.solids(s.piece)[1]) == len(every) else lambda t, which: False
        cut_all(m, tools, stray)
        if any(a[0] == 'turn' and max(r for _, r in a[3]) >= .2 for a in map(D.solid, s.piece.add)):       # wide tubes come in slices (see build): now they may go
            t = m.copy(); bm = bmesh.new(); bm.from_mesh(t); bmesh.ops.dissolve_limit(bm, angle_limit=1e-4, verts=bm.verts, edges=bm.edges); bm.to_mesh(t); bm.free()
            if is_closed(t) and not folded(t): bm = bmesh.new(); bm.from_mesh(t); bm.to_mesh(m); bm.free(); m.update()
            bpy.data.meshes.remove(t)
        return not stray(m, every)

    def places(s):
        """(sub-assembly, placed piece, turn, shift, mirrored?) for each copy: a point p of the model stands at turn @ p + shift."""
        out, seen = [], {}; probe = points(s.solid); probe = probe[np.linspace(0, len(probe)-1, min(160, len(probe))).astype(int)]
        for sub, q in s.placed:
            if hasattr(D, 'place'):                                                    # a design that knows how each copy was turned
                got = D.place(s.q, q)
                if got is None: out.append((sub, q, None, None, False)); continue
                R, t, mirror, sure = got; R = np.array(R, float); t = R@(np.diag((-1., 1, 1)) if mirror else np.eye(3))@s.at+np.array(t)
                if out and not sure: R, t = s.faced(q, R, t, mirror)
                out.append((sub, q, R, t, mirror)); continue
            key = (id(q.piece), q.flip)
            if key not in seen:
                own = ([], [])
                if q.piece is s.piece and tuple(q.flip) == tuple(s.F): g, v = s.g, s.v
                else:                                                                 # another drawing of it, or this one mirrored
                    o = Part.__new__(Part); o.piece, o.F, o.home = q.piece, np.array(q.flip, float), tuple((a+b)/2 for a, b in zip(q.piece.add[0].lo, q.piece.add[0].hi)); m = o.fill(True)
                    g, v = centroid(m)+np.array(o.home)*q.flip-np.array(s.home)*q.flip, volume(m); own = by_axes(s.solid, m); bpy.data.meshes.remove(m)
                base = np.array(s.home)*q.flip+np.array(q.off); seen[key] = None
                mine, its = D.kit.short(s.piece.pn), D.kit.short(q.piece.pn)
                if its != mine and D.both(its) == D.both(mine) or hasattr(s, 'hands') and np.prod(q.flip) != np.prod(s.F): seen[key] = s.mirrored(q)          # a left and a right number; CH-162@3 is only CH-162 in another place
                for mirror in (False, True) if seen[key] is None and abs(v/s.v-1) < .004 else ():
                    M = np.diag((-1., 1, 1)) if mirror else np.eye(3)
                    for R in itertools.chain(own[mirror], _turns(), s.about_own()):
                        t = base+g-R@M@s.g
                        if all(abs(q.depth(p)) < .0009 for p in ((R@M@probe[:12].T).T+t)) and all(abs(q.depth(p)) < .0009 for p in (R@M@probe.T).T+t) and s.alike(q, R@M, t): seen[key] = (R, t-np.array(q.off), mirror); break
                    if seen[key]: break
            if seen[key]:
                R, t, mirror = seen[key]; t = t+np.array(q.off)
                if out: R, t = s.faced(q, R, t, mirror)
                out.append((sub, q, R, t, mirror))
            else: out.append((sub, q, None, None, False))
        return out


    def alike(s, q, A, t):
        """Whether the part laid at A @ p + t is the placed piece q, hole for hole. Its corners alone don't say: those of a drilled hole lie in the plate's faces, and a plate turned end for end has faces there too."""
        lo, hi = np.array(s.q.lo), np.array(s.q.hi); box = np.random.default_rng(2).uniform(lo, hi, (300, 3))
        for p in np.concatenate([box, *gaps(s.q)]):                                     # metal and air in the same places
            a, b = s.q.depth(tuple(p)), q.depth(tuple(A@(p-s.at)+t))
            if min(abs(a), abs(b)) > .0005 and (a > 0) != (b > 0): return False
        return all(s.q.depth(tuple((p-t)@A+s.at)) < .0005 for g in gaps(q) for p in g)      # and no hole of q's too many

    def about_own(s):
        """Turns about the line a slanting turned part stands on: the petals of the shoulder go round the arm's line."""
        F = s.frame()
        for a in range(5, 360, 5) if F is not None else (): yield F.T@np.array(Matrix.Rotation(math.radians(a), 3, 'Z'))@F

    def mirrored(s, q):
        """The other one of a pair as the plain mirror image across the robot's middle, if each has its surface where the other has it. Its volume isn't asked: built on its own, it comes out a little different."""
        t = s.at*(-1, 1, 1); P = np.concatenate([points(s.solid), dots(s.solid, max(.002, max(s.piece.size)/40))[0]])
        if any(abs(q.depth(tuple(p))) > .0009 for p in P*(-1, 1, 1)+t) or not s.alike(q, np.diag((-1., 1, 1)), t): return None
        o = Part.__new__(Part); o.piece, o.F, o.home = q.piece, np.array(q.flip, float), tuple((a+b)/2 for a, b in zip(q.piece.add[0].lo, q.piece.add[0].hi)); m = o.fill(True); near = tree(s.solid)
        far = max(near.find_nearest(Vector(p))[3] for p in (points(m)+np.array(o.home)*q.flip+np.array(q.off)-t)*(-1, 1, 1)); bpy.data.meshes.remove(m)
        return (np.eye(3), t-np.array(q.off), True) if far < .0012 else None

    def faced(s, q, R, t, mirror):
        """A block-out that looks the same turned round fits its place in several ways: take the one where each side meets what it meets on the first copy.
        Without this the second half of a coupling stood with its jaws away from the star."""
        M = np.diag((-1., 1, 1)) if mirror else np.eye(3)
        if not hasattr(s, 'faces'):
            P = dots(s.solid, max(.002, max(s.piece.size)/24))[0]; s.probe = P[np.linspace(0, len(P)-1, min(260, len(P))).astype(int)]; s.faces = meets(s.q, s.probe+s.at)
            v = points(s.solid); w = np.linalg.eigh(np.cov((v-v.mean(0)).T))[1].T; half = lambda a: 2*np.outer(a, a)-np.eye(3); axes = np.eye(3); C = [half(axes['XYZ'.index(a)]) for a in s.about]+[np.round(c).astype(float) for c in _turns_cube()]+[half(a) for a in w]
            v = v[np.linspace(0, len(v)-1, min(160, len(v))).astype(int)]
            s.own = [c for c in C if all(abs(s.q.depth(tuple(p))) < .0009 for p in (v-s.g)@c.T+s.g+s.at) and s.alike(s.q, c, s.g-c@s.g+s.at)]
        best = None; T = R@M
        for c in [np.eye(3), *s.own]:
            A = T@c; b = t+T@(s.g-c@s.g); got = meets(q, s.probe@A.T+b); n = sum(x == y for x, y in zip(got, s.faces))
            if best is None or n > best[0]+.03*len(s.probe): best = (n, A@M, b)
        return best[1], best[2]


def gaps(q, known={}):
    """Points of a placed piece that its holes and cuts leave open and that would be metal without them: up to 24 for each one that goes into it."""
    k = q.piece
    if id(k) not in known:
        out, a, rng = [], np.array([getattr(b, w) for b in k.add for w in ('lo', 'hi')]), np.random.default_rng(1)
        for c in k.cut:
            lo, hi = np.maximum(c.lo, a.min(0)), np.minimum(c.hi, a.max(0)); found = []; least = min(.0012, .3*min(c.hi[i]-c.lo[i] for i in range(3)))
            for p in rng.uniform(lo, hi, (3000, 3)) if (hi > lo).all() else ():
                if c.depth(tuple(p)) > least and max(b.depth(tuple(p)) for b in k.add) > .0005: found.append(p)
                if len(found) > 23: break
            if found: out.append(np.array(found))
        known[id(k)] = (k, out)                                                         # k is held, so that its id stays its own
    return [g@np.array([swing(q, e) for e in np.eye(3)])+np.array(q.off) for g in known[id(k)][1]]


def plugged(t, q, R, at, mirror):
    """The holes of a placed piece that the finished part, seen as a tree and laid there, has metal in: (points in metal, points tried, middle of the hole)."""
    out = []
    for g in gaps(q):
        n = sum(inside(t, p) for p in ((g-at)@R)*((-1, 1, 1) if mirror else (1, 1, 1)))
        if n: out.append((n, len(g), [round(float(v), 3) for v in g.mean(0)]))
    return out


def meets(q, W):
    """What lies on each of the points W of a placed piece: a part number, or nothing."""
    out = ['']*len(W)
    for _, b in around(q):
        name = D.both(D.kit.short(b.key))
        for i in np.nonzero(((W > np.array(b.lo)-.0016) & (W < np.array(b.hi)+.0016)).all(1))[0]:
            if name > out[i] and b.depth(tuple(W[i])) > -.0015: out[i] = name
    return out


ALL = []                    # every piece that stands near the run's, in its axes: Run fills it
def full(pn): return str(pn) if str(pn)[0].isalpha() else D.PREFIX+str(pn)        # OR-828 is hardware, with a number of its own
def swing(q, v): return q.turn(v) if hasattr(q, 'turn') else tuple(a*b for a, b in zip(v, q.flip))      # a direction of the piece as this copy stands
def around(q, gap=.004): return [(n, b) for n, b in ALL if b is not q and all(q.lo[i]-gap < b.hi[i] and b.lo[i]-gap < q.hi[i] for i in range(3))]


def save(path):
    """The .blend, small: the kit's one picture stays beside the kit. Packed, it was 2.6 of a file's 3.3 MB, again at every rebuild."""
    for b in [b for k in bpy.data.screens for a in k.areas for b in a.spaces if b.type == 'FILE_BROWSER' and b.params]: b.params.directory = b'.'*1200; b.params.directory = b'//'      # it starts at the user's home folder, and a shorter path leaves the end of the old one in the file
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    for i in bpy.data.images:
        here = os.path.join(ROOT, 'models/kit/textures', os.path.basename(i.filepath) or i.name)
        if i.packed_file and os.path.isfile(here): i.filepath = bpy.path.relpath(here); i.unpack(method='REMOVE'); i.reload()
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)


def ended(bad):
    """After the last line is printed: a run that failed also ends Blender with code 1, so a shell can tell. Nothing after it in the script runs then."""
    if bad: sys.stdout.flush(); raise SystemExit(1)
    return True


class Run:
    def __init__(r, name, only=None):
        r.name = name; ALL[:] = D.near(name, only); bpy.ops.wm.read_factory_settings(use_empty=True); r.scene = bpy.context.scene
        with bpy.data.libraries.load(os.path.join(ROOT, 'models/kit/kit.blend')) as (src, dst): dst.materials = [m for m in src.materials if m.startswith('K.') and m not in EXTRA]
        r.group = bpy.data.collections.new(name); r.scene.collection.children.link(r.group); r.parts = {}; r.bad = []; r.relieved = set(); r.through = {}; r.why = {}; r.drawn = {}; r.coils = {}; r.bare = True
        for pn in only or D.RUN[name]:
            p = r.parts[pn] = Part(pn); m = p.solid.copy(); m.name = pn; o = bpy.data.objects.new(pn, m); r.group.objects.link(o); o.location = p.at; m.materials.append(r.stuff(D.finish(p.piece)[1]))
            off = max(abs(q) for q in (p.q.depth(tuple(v)) for v in points(p.solid)+p.at))
            if off > .0009 or not is_closed(m) or folded(m): r.bad.append(f'{pn}: the block-out is not the design\'s solid ({1000*off:.1f} mm off, closed: {is_closed(m)}, folded faces: {folded(m)})')
        for b in r.bad: print('NO ', b)

    def __getitem__(r, pn): return r.group.objects[full(pn)]
    def stuff(r, name): return material(name) if name in EXTRA else bpy.data.materials[name]
    def shape(r, number, make):
        """make(o) for one part. If it breaks, the part goes back to its block-out, the line is named and the run goes on: a slip costs one part, not the round."""
        o = r[number]; pn = o.name
        try: make(o)
        except Exception as e:
            t = e.__traceback__; at = 0
            while t: at = t.tb_lineno if os.path.basename(t.tb_frame.f_code.co_filename) == r.name+'.py' else at; t = t.tb_next
            r.swap(o, r.parts[pn].solid.copy()); r.bad.append(f'{pn}: its function broke at line {at}: {type(e).__name__}: {e}')
    def local(r, o, p): return Vector([p[i]-r.parts[o.name].at[i] for i in range(3)])
    def body(r, o):
        m = r.parts[o.name].fill(False); r.swap(o, m)
    def swap(r, o, m):
        """Give the object another mesh, in the finishes it had."""
        for k in o.data.materials: m.materials.append(k)
        old = o.data; o.data = m; m.name = o.name; bpy.data.meshes.remove(old)
    def eyes(r, o):
        """Drills the threads for the floor hoist's lifting eyes into a finished part, and says what is wrong with them on any copy as it stands in the robot: an eye needs steel under 85% of its flange, round the whole thread, and nothing in its way.
        finish() does it for every part that has some, just before its check. Scripts shape the part as if there were no such threads; a pocket in the way is refused, not filled."""
        p = r.parts[o.name]; which = [i for i, c in enumerate(p.piece.cut) if hasattr(c, 'eye')]; bad = []
        if not which: return bad
        cuts = bores(p.piece); assert len(cuts) == len(p.piece.cut)
        if not hasattr(p, 'where'): p.where = p.places()
        cut_all(o.data, lambda g: [p.face(build(cuts[i], p.home, True, g)) for i in which]); t = tree(o.data); turns = np.linspace(0, 2*math.pi, 25)[:-1]
        for n, (_, q, R, at, mirror) in enumerate(p.where, 1):
            if R is None: continue
            for c in (c for c in q.piece.cut if hasattr(c, 'eye')):
                a, d, long, rad = c.rod; F = np.array(q.flip, float); a, d = np.array(a)*F+q.off, np.array(d)*F; a = a+.001*d; e, f = (np.array(v) for v in D.kit._basis(tuple(d))[1:]); wide = EYE[round(2000*rad)]
                metal = lambda deep, rings: np.mean([inside(t, ((a+d*u+w*(math.cos(g)*e+math.sin(g)*f)-np.array(at))@R)*((-1, 1, 1) if mirror else (1, 1, 1))) for u in deep for w in rings for g in turns])
                foot, wall, way = metal((.001,), (rad+.0015, (rad+wide)/2, wide-.0007)), metal(np.linspace(.0015, long-.004, 7), (rad+.002,)), metal((-.0015, -.012, -.03), (.0005, wide)); name = f'the eye at {[round(1000*float(v)) for v in a]}'
                print(f'    {o.name}: copy {n}, {name}: steel under {100*foot:.0f}% of its flange, round {100*wall:.0f}% of its thread')
                if foot < .85: bad.append(f'{o.name}: copy {n}: {name} has steel under only {100*foot:.0f}% of its flange')
                if wall < .999: bad.append(f'{o.name}: copy {n}: {name} has steel round only {100*wall:.0f}% of its thread')
                if way > 0: bad.append(f'{o.name}: copy {n}: {name} has metal in its way')
        return bad
    def holes(r, o):
        p = r.parts[o.name]
        R = p.frame() if (p.F > 0).all() else None
        if R is not None: turn(o.data, R)
        cuts = [c for i, c in enumerate(bores(p.piece)) if i >= len(p.piece.cut) or not hasattr(p.piece.cut[i], 'eye')]
        if cuts: cut_all(o.data, lambda f: [p.face(build(c, p.home, True, f, R)) for c in cuts])
        if R is not None: turn(o.data, R.T)
    def join(r, o, *tools): boolean(o.data, tools, 'UNION')
    def cut(r, o, *tools):
        """All at once; one after the other where that leaves nothing of the part."""
        least = .001*abs(volume(o.data)); was = o.data.copy(); spare = []
        for t in tools:
            spare.append((t.data if isinstance(t, bpy.types.Object) else t).copy())
            if isinstance(t, bpy.types.Object): spare[-1].transform(t.matrix_world)
        boolean(o.data, tools, 'DIFFERENCE')
        if abs(volume(o.data)) <= least:
            bm = bmesh.new(); bm.from_mesh(was); bm.to_mesh(o.data); bm.free(); o.data.update()
            for t in spare: boolean(o.data, [t.copy()], 'DIFFERENCE')
            if abs(volume(o.data)) <= least: raise ValueError('the cut leaves nothing of the part')
        for t in (was, *spare): bpy.data.meshes.remove(t)
    def solid(r, kind, *a, on, **k): return build(D.solid(getattr(D.kit, kind)(*a, **k)), r.parts[on.name].at)
    def paint(r, o, name, test):
        m = o.data; k = m.materials.find(name)
        if k < 0: m.materials.append(r.stuff(name)); k = len(m.materials)-1
        for f in m.polygons:
            if test(f.center+o.location, f.normal): f.material_index = k

    def relieve(r, *pns):
        """Parts whose brief says "relieve": the middle of a face that lies on another part may be sunk."""
        r.relieved |= {full(pn) for pn in pns}

    def run_through(r, pn, why, deep, step=None):
        """A cut-back edge that carries on over a joint into the next part, cut the same there: the seat's points in the top `deep` metres (at most .035) of the part may go, and those within 12 mm of the height `step` where a groove carries on too. Printed with the result."""
        assert 0 < deep <= .035, f'run_through {pn}: at most 35 mm'
        r.through[full(pn)] = (why, deep, step)

    def plain(r, pn, why, facing):
        """Say why a part may keep a large bare flat, and the way it faces ('-Z'): only that one is let through. Printed with the result."""
        assert facing and all(k in ('+X', '-X', '+Y', '-Y', '+Z', '-Z') for k in facing.split()), f'plain {pn}: say which way the flat faces, like -Z'
        r.why[full(pn)] = (why, facing)

    def as_drawn(r, pn, why):
        """Say why a part is right as the design draws it, with broken edges only: a turned pin, a plain sleeve. Three a run at most. Printed with the result."""
        r.drawn[full(pn)] = why; assert len(r.drawn) < 4, 'three parts a run may stay as drawn'

    def coil(r, pn, why):
        """A spring the design draws as a plain sleeve: wound wire can't keep the sleeve's faces. It must fill the sleeve's box to .4 mm on every side and stay inside the sleeve. Springs only. Printed with the result."""
        assert 'spring' in r.parts[full(pn)].piece.name.lower(), f'coil {pn}: only for a spring'
        r.coils[full(pn)] = why

    def turn(r, pn, axis):
        """A part whose copies face each other and look the same every way in the design: the half turn, about X, Y or Z, that makes the second from the first."""
        r.parts[full(pn)].about = axis

    def hands(r, pn, why):
        """Copies the design draws mirrored are mirror images under the one number, not the same part turned round: for a part with a front and a back whose holes no turn brings to their places. The design ought to give such a part a second number or a second hole."""
        r.parts[full(pn)].hands = why

    def together(r, pn, why, *gives, teeth=()):
        """A part whose teeth reach into pieces of its own page: those are only checked where they sit, not against its way in. `gives`: numbers shaped in the same
        script to leave the room its teeth take, not checked at all. `teeth`: the gears it meshes with; also given, and what lies against their plain discs may move. Printed with the result."""
        r.parts[full(pn)].mates = (why, {full(k) for k in (*gives, *teeth)}); r.parts[full(pn)].teeth = {full(k) for k in teeth}

    def under(r, p):
        """Points of the design's solid that a screw, washer, nut or pin bears on, on any copy: taken from the screw, because its seat is a ring a few mm wide that an even spread over a big part misses."""
        t = tree(p.solid); out = {}; r.tacks = getattr(r, 'tacks', {})
        for _, q, R, s, mirror in p.where:
            for _, b in around(q) if R is not None else ():
                if b.key.startswith(D.PREFIX): continue
                if id(b.piece) not in r.tacks:
                    got = []
                    for a in b.piece.add: m = build(D.solid(a), (0, 0, 0)); got.append(dots(m, .0015, False)[0]); bpy.data.meshes.remove(m)
                    r.tacks[id(b.piece)] = np.concatenate(got)
                W = r.tacks[id(b.piece)]@np.array([swing(b, e) for e in np.eye(3)])+np.array(b.off)
                for v in ((W-s)@R)*((-1, 1, 1) if mirror else (1, 1, 1)):
                    c = t.find_nearest(Vector(v), .0004)[0]
                    if c: out[tuple(round(x, 4) for x in c)] = c[:]
        P = np.array(list(out.values())).reshape(-1, 3); return P[from_edge(p.solid, P) > min(UNDER, .1*min(p.piece.size))] if len(P) else P

    def walls(r, p):
        """Points on the walls of each of its holes, away from the mouths: a list for every hole."""
        t = tree(p.solid); out = []
        for c in D.solids(p.piece)[1]:
            m = p.face(build(c, p.home, True)); P = dots(m, min(.012, max(.001, np.ptp(points(m), axis=0).max()/40)), False)[0]; bpy.data.meshes.remove(m)
            P = np.array([q for q in P if t.find_nearest(Vector(q), .0003)[0]]).reshape(-1, 3)
            if len(P) > 12: out.append(P)
        return out

    def limit(r, pn):
        """The most triangles for one: the design's rule, or a third more than its plain solid (ROOM in the design says otherwise) where that alone is a lot."""
        return max(D.budget(r.parts[pn].piece), 20*math.ceil(getattr(D, 'ROOM', 1.3)*triangles(r.parts[pn].solid)/20))

    # --- the check -------------------------------------------------------------------------------------------------
    def kept(r, p, P):
        """Which of the points P on the design's solid must stay: the walls of its holes, and wherever another piece touches it, on any copy.
        And which part, not a screw or washer, touches it there: its place in r.seats, or -1."""
        keep = np.zeros(len(P), bool); hard = keep.copy(); seat = np.full(len(P), -1); F, home = p.F, np.array(p.home); r.seats = getattr(r, 'seats', [])
        for c in p.piece.cut:
            W = P*F+home; ok = ((W > np.array(c.lo)-1e-4) & (W < np.array(c.hi)+1e-4)).all(1)
            for i in np.nonzero(ok & ~keep)[0]: keep[i] = hard[i] = abs(c.depth(tuple(W[i]))) < 5e-4
        for _, q, R, t, mirror in p.where:
            if R is None: continue
            W = (P*((-1, 1, 1) if mirror else (1, 1, 1)))@R.T+t
            for _, b in around(q):
                if D.kit.short(b.key) in getattr(p, 'teeth', ()): continue                      # drawn as a plain disc where its teeth will be: what lies against that needn't stay
                part = b.key.startswith(D.PREFIX); ok = ((W > np.array(b.lo)-.0016) & (W < np.array(b.hi)+.0016)).all(1) & ~(keep if part else hard); name = b.key.split('__')[0]
                if part and name not in r.seats: r.seats.append(name)
                for i in np.nonzero(ok)[0]:
                    if b.depth(tuple(W[i])) > -.0015:
                        keep[i] = True
                        if part: seat[i] = r.seats.index(name)
                        else: hard[i] = True
        seat[hard] = -1; return keep, seat

    def check(r, pn, m, budget=None, grow=GROW):
        """What is wrong with mesh m as part pn, as a list of lines."""
        p, bad = r.parts[pn], []; small = min(p.piece.size); size = max(p.piece.size)
        if not hasattr(p, 'where'): p.where = p.places()
        if not is_closed(m) or volume(m) <= 0: return [f'{pn}: not a closed solid, or inside out']
        if folded(m): bad.append(f'{pn}: {folded(m)} faces are folded over themselves; split them into triangles before cutting')
        (n, shut), (most, was) = shells(m), shells(p.solid); most = max(1, most)
        if n > most: bad.append(f'{pn}: in {n} separate pieces, the design has {most}')
        if len(shut) > len(was): bad.append(f'{pn}: {len(shut)} pocket{"s" if len(shut) > 1 else ""} shut in on all sides, nobody can see {"them" if len(shut) > 1 else "it"}, the design has {len(was)}: at {[[round(float(v), 3) for v in q+Vector(p.at)] for q in shut[:3]]}')
        n, most = triangles(m), (budget or r.limit(pn))+120*sum(hasattr(c, 'eye') for c in p.piece.cut)      # the threads for eyes come on top
        if n > most: bad.append(f'{pn}: {n} triangles, at most {most}')
        if r.bare and pn not in r.drawn and pn not in r.coils:
            n = form(m, p.solid, size, small)
            if n < FORM: bad.append(f'{pn}: still the block-out, only {100*n:.0f}% of its surface has any form (at least {100*FORM:.0f})')
        if not (.08 if pn in r.coils else .35) < volume(m)/p.v < 1.3: bad.append(f'{pn}: {100*volume(m)/p.v:.0f}% of the design\'s volume')
        if r.bare:
            most = max(.070, .45*sorted(p.piece.size)[1]); why = r.why.get(pn, ('', ''))[1]
            wide = [b for b in bare(m, [i for i, k in enumerate(m.materials) if i and k and k.name == 'K.Steel'], scratch(size)) if b[0] > most*(FLOOR if b[3] else 1)+.003 and b[2] not in why.split()]
            for d, q, facing, floor in wide[:4]: bad.append(f'{pn}: a bare {"pocket floor" if floor else "flat"}, {1000*d:.0f} mm with nothing on it (at most {1000*most*(FLOOR if floor else 1):.0f}), at {[round(float(v), 3) for v in q+p.at]} facing {facing}')
        t = tree(m); film, q = films(m, t)
        if film > FILM: bad.append(f'{pn}: metal of no thickness, {1e6*film:.0f} mm2, lies over a pocket or across a hole at {[round(float(v), 3) for v in q+Vector(p.at)]}: a cut ends exactly in a face there; start its tool at least 1 mm outside and taper in one go')
        if not hasattr(p, 'dots'):
            P, _, near = dots(p.solid, min(.014, max(.0015, size/90))); e = min(edge(size), .15*small); raw = p.fill(False); w = (near > e) & (from_corner(raw, P) > 2.2*e); bpy.data.meshes.remove(raw); P, near = P[w], near[w]; was = tree(p.solid); w = np.array([was.find_nearest(Vector(q))[3] < 1e-4 for q in P], bool) if len(P) else []; p.lost = len(P)-int(np.sum(w)); P, near = P[w], near[w]      # a point the search can't even find on the design itself says nothing
            w, seat = r.kept(p, P); p.dots, p.seat, p.near = P[w], seat[w], near[w]; p.under = r.under(p); p.walls = r.walls(p)
        off = np.array([t.find_nearest(Vector(q))[3] for q in p.dots]); slack = KEEP if size > .06 else .0004; far = off > slack
        if pn in r.coils:
            a, b = points(m), points(p.solid); gap = 1000*max(abs(a.min(0)-b.min(0)).max(), abs(a.max(0)-b.max(0)).max()); s = tree(p.solid); out = 0.
            for q in a:
                at, n, _, d = s.find_nearest(Vector(q))
                if (Vector(q)-at).dot(n) > 0: out = max(out, 1000*d)
            if gap > .4 or out > .4: bad.append(f'{pn}: the coil misses the sleeve\'s box by {gap:.1f} mm and leaves the sleeve by {out:.1f} mm, at most .4 each')
            print(f'    {pn}: wound wire in the design\'s sleeve, box to {gap:.2f} mm, out of it by {out:.2f} mm: {r.coils[pn]}'); far &= False
        if pn in r.relieved:
            for k in set(p.seat)-{-1}:
                left = 1-far[p.seat == k].mean()
                if left < SEAT: bad.append(f'{pn}: only {100*left:.0f}% of its seat on {r.seats[k]} is left, at least {100*SEAT:.0f}')
            far &= (p.seat < 0) | (p.near < land(size))
        if pn in r.through:
            why, deep, step = r.through[pn]; z = p.dots[:, 2]+p.at[2]; let = far & (p.seat >= 0) & ((z > z.max()-deep-.002) | (step is not None and abs(z-(step or 0)) < .012))
            print(f'    {pn}: {let.sum()} seat points let go along its edge and step: {why}'); far &= ~let
        if far.sum() > .001*len(far) or (off*far).max(initial=0) > .001: i = (off*far).argmax(); bad.append(f'{pn}: {far.sum()} of {len(off)} kept points moved, worst {1000*off[i]:.1f} mm at {[round(float(v), 3) for v in p.dots[i]+p.at]}')
        cut = np.array([t.find_nearest(Vector(q))[3] for q in p.under]); gone = cut > .0004
        if gone.any(): i = cut.argmax(); bad.append(f'{pn}: {gone.sum()} of {len(cut)} points under screws and washers moved, worst {1000*cut[i]:.1f} mm at {[round(float(v), 3) for v in p.under[i]+p.at]}; break the mouth of such a hole by 1 mm at most')
        for W in p.walls:
            left = np.mean([t.find_nearest(Vector(q))[3] < KEEP for q in W])
            if left < BORE: bad.append(f'{pn}: only {100*left:.0f}% of the wall of its hole at {[round(float(v), 3) for v in W.mean(0)+p.at]} is left, at least {100*BORE:.0f}: leave a boss round it')
        least = min(wall(size), TOOTH) if getattr(p, 'teeth', None) else wall(size)      # a tooth of module 1.1 is 1.1 mm wide at its tip
        slim = thin(m, p.solid, least); area = sum(a for *_, a in slim); foil = sum(a for f, _, a in slim if f < least/3)       # a third of the least and under: no allowance that grows with the part
        if area > max(4*least**2, min(6e-4, .0004*size**2)) or foil > max(4*least**2, 1.2e-4): bad.append(f'{pn}: a wall only {1000*slim[0][0]:.1f} mm thick at {[round(float(v), 3) for v in np.array(slim[0][1])+p.at]}, {1e6*area:.0f} mm2 under {1000*least:.1f}')
        shut = 0; rng = np.random.default_rng(1)                                         # nothing may stand in a hole
        for c in p.piece.cut:
            lo, hi = np.array(c.lo), np.array(c.hi); a = np.array([getattr(s, w) for s in p.piece.add for w in ('lo', 'hi')]); lo, hi = np.maximum(lo, a.min(0)), np.minimum(hi, a.max(0)); found = 0
            for W in rng.uniform(lo, hi, (400, 3)) if (hi > lo).all() else ():
                if c.depth(tuple(W)) > min(.0012, .3*min(c.hi[i]-c.lo[i] for i in range(3))):
                    found += 1; shut += inside(t, (W-p.home)*p.F)
                    if found > 24: break
        if shut: bad.append(f'{pn}: {shut} points inside its holes are filled')
        for i, (_, q, R, at, mirror) in enumerate(p.where, 1):                               # the same on every copy, where that one has its holes
            filled = plugged(t, q, R, np.array(at), mirror) if R is not None else []
            if filled and not (i == 1 and shut): bad.append(f'{pn}: copy {i} ({q.key}) has metal in {len(filled)} of its holes, the first at {filled[0][2]}, {filled[0][0]} of {filled[0][1]} points')
        P, _, _ = dots(m, min(.018, max(.002, size/70)), False); deep = np.array([p.q.depth(tuple(q)) for q in P+p.at]); out = P[deep < -KEEP]       # what stands out past the design
        if (deep < -grow).any(): i = deep.argmin(); bad.append(f'{pn}: stands {-1000*deep[i]:.0f} mm out past the design at {[round(float(v), 3) for v in P[i]+p.at]}, at most {1000*grow:.0f}')
        hit = {}
        for sub, q, R, s, mirror in p.where if len(out) else ():
            W = (out*((-1, 1, 1) if mirror else (1, 1, 1)))@R.T+s if R is not None else out+p.at; mine = D.ORDER[sub, q.piece.page]
            way = [swing(q, o) for o in q.piece.way]; path = [*D.kit._steps(way), (0, 0, 0)] if not D.kit.laid(q.piece) else [(0, 0, 0)]
            grown = type('Box', (), {'lo': tuple(W.min(0)), 'hi': tuple(W.max(0))}); span = np.array(path)
            for n2, b in ALL:
                if b is q or b.key in hit or D.kit.short(b.key) in getattr(p, 'mates', ('', ()))[1]: continue
                early = n2 == sub and D.ORDER[n2, b.piece.page] <= mine; late = n2 == sub and D.ORDER[n2, b.piece.page] >= mine
                bw = [swing(b, o) for o in b.piece.way] if late and not D.kit.laid(b.piece) else [(0, 0, 0)]; steps = {(0, 0, 0)}
                if early: steps |= {tuple(o) for o in path}
                if late: steps |= {tuple(-v for v in o) for o in D.kit._steps(bw)}
                if hasattr(p, 'mates') and early and late: steps = {(0, 0, 0)}
                elif early and late and hasattr(D, 'LISTED'):                            # on one page the pieces go on in the design's own order, as kit.check takes them: the later one moves, the earlier one stands
                    steps = {(0, 0, 0)} | ({tuple(o) for o in path} if D.LISTED[id(b)] < D.LISTED[id(q)] else {tuple(-v for v in o) for o in D.kit._steps(bw)})
                if early or late:                                                        # as kit.check: what is built off the lift goes together clear of what stands elsewhere, the saddle on its stand clear of the cup on the bench
                    here, there = D.WHERE[sub, q.piece.page], D.WHERE[n2, b.piece.page]; last = there if D.ORDER[n2, b.piece.page] > mine else here
                    if here != there and not last.startswith('lift'): steps = {(0, 0, 0)}
                S = np.array(sorted(steps)); lo, hi = np.array(b.lo), np.array(b.hi); S = S[((np.array(grown.hi)+S > lo) & (np.array(grown.lo)+S < hi)).all(1)]
                for o in S:
                    X = W+o; X = X[((X > lo) & (X < hi)).all(1)]
                    if any(b.depth(tuple(x)) > .0008 for x in X): hit[b.key] = f'{pn}: runs into {b.key} {b.piece.name} {"where it sits" if not o.any() else "on a way in, %s mm from home" % [round(1000*v) for v in o]}'; break
        if len(out): hit = r.over(p, t)|hit
        return bad+list(hit.values())[:4]

    def over(r, p, t):
        """New metal where a screw, washer or pin sits, on any copy: asked from the screw, whose head is smaller than the steps between points on a big part."""
        hit = {}
        for _, q, R, s, mirror in p.where:
            for _, b in around(q) if R is not None else ():
                if b.key.startswith(D.PREFIX) or b.key in hit or id(b.piece) not in r.tacks: continue
                W = r.tacks[id(b.piece)][::3]@np.array([swing(b, e) for e in np.eye(3)])+np.array(b.off); X = ((W-s)@R)*((-1, 1, 1) if mirror else (1, 1, 1))
                n = sum(1 for x in X if inside(t, x) and t.find_nearest(Vector(x))[3] > .0008 and p.q.depth(tuple(x+p.at)) < -.0008)
                if n > 2: hit[b.key] = f'{p.pn}: new metal stands in {b.key} {b.piece.name} where it sits, at {[round(float(v), 3) for v in X.mean(0)+p.at]}'
        return hit

    def tried(r, pn, m, budget, grow):
        try: return r.check(pn, m, budget, grow)
        except Exception as e: return [f'{pn}: can\'t be checked, its mesh is empty or broken ({type(e).__name__}: {e}); {triangles(m)} triangles']

    # --- done --------------------------------------------------------------------------------------------------------
    def finish(r, budgets=None, grow=None, sheet=True, small=False):
        """budgets: {part number: triangles}; grow: {part number: metres it may stand out past the design}, as the brief says."""
        out = os.path.join(ROOT, D.FOLDER, 'output'); os.makedirs(out, exist_ok=True); bad = list(r.bad); total = 0; csv = D.rows()
        a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; only = [full(k) for k in a[1:]] if a[:1] == ['only'] else []; lost = [k for k in only if k not in r.parts]
        if lost or a == ['only']: raise SystemExit(f'only: {r.name} has no part {" ".join(lost)}; its parts are {" ".join(r.parts)}')
        for pn, p in r.parts.items():
            if only and pn not in only: continue
            o = r[pn]
            if tuple(o.location) != tuple(Vector(p.at)) or o.rotation_euler[:] != (0, 0, 0) or o.scale[:] != (1, 1, 1): bad.append(f'{pn}: the object was moved; move its mesh instead')
            got = r.eyes(o); got += r.tried(pn, o.data, (budgets or {}).get(pn), (grow or {}).get(pn, GROW)); bad += got; n = triangles(o.data); total += n; print(('NO  ' if got else 'ok  ')+f'{pn} {p.piece.name}: {n} triangles, {len(getattr(p, 'dots', ()))} kept points, {len(getattr(p, 'under', ()))} under screws{f', {p.lost} points left out' if getattr(p, 'lost', 0) else ''}{", relieved" if pn in r.relieved else ""}, {len(p.where)} places')
            skin(o, fine=True, chips=not D.soft(p.piece))
        if only:                                                                        # a quick look while shaping: nothing is saved
            os.makedirs(os.path.join(ROOT, D.FOLDER, 'work', r.name), exist_ok=True); r.sheet(os.path.join(ROOT, D.FOLDER, 'work', r.name, 'only.png'), pick=only)
            for b in bad: print('NO ', b)
            print(('FAIL %d' % len(bad) if bad else 'ok') + ', only ' + ' '.join(only)); return ended(bad)
        r.group.name = 'types'; whole = bpy.data.collections.new(r.name); r.scene.collection.children.link(whole)
        for pn, p in r.parts.items():
            turned = None; count = {}; total_of = {}
            for _, q, *_ in p.where: k = D.kit.short(q.key); total_of[k] = total_of.get(k, 0)+1
            for i, (sub, q, R, t, mirror) in enumerate(p.where, 1):
                if R is None: bad.append(f'{pn}: copy {i} ({q.key}) has another shape in the design and is missing from the file'); continue
                m = r[pn].data
                if mirror:
                    if turned is None:
                        turned = m.copy(); turned.name = pn+'-L' if q.key.startswith(pn+'-L') else pn+'-mirrored'; turned.vertices.foreach_set('co', (points(m)*(-1, 1, 1)).astype(np.float32).ravel()); turned.flip_normals(); w = bpy.data.objects.new('w', turned); skin(w, fine=True, chips=not D.soft(p.piece)); bpy.data.objects.remove(w)
                        if turned.name[-2:] != '-L': print(f'    {pn}: some copies are mirror images, not turned ones, under one number')
                    m = turned
                no = D.kit.short(q.key); count[no] = i = count.get(no, 0)+1             # a left has a number of its own
                if no[-2:] in ('-R', '-L') and no[:-1]+'RL'[no[-1] == 'R'] in csv and mirror != (no[-2:] == '-L'): bad.append(f'{no}: {q.key} stands {"mirrored" if mirror else "as modelled"}, against its number')
                c = bpy.data.objects.new(f'{no}__{i:03d}', m); whole.objects.link(c); c.matrix_world = Matrix.Translation(t)@Matrix(R.tolist()).to_4x4()
                for k, v in dict(instance_id=c.name, part_id=no, part_name=csv[no]['name'], finish=csv[no]['finish'], merge_group=no if total_of[no] == 1 else f'{no}_{i}', page=f'{sub}.{q.piece.page}', armor=False, provisional=False).items(): c[k] = v
        r.group.hide_render = True; path = os.path.join(ROOT, D.FOLDER, r.name+'.blend'); bpy.context.preferences.filepaths.save_version = 0
        save(path); print(f'    {total} triangles, one of each; {sum(len(p.where) for p in r.parts.values())} pieces')
        for call in (['blend_clean.py', '--', path], ['blender_export.py', '--', '--collection', r.name, '--out', os.path.join(out, r.name+'.glb'), '--parts', os.path.join(ROOT, D.FOLDER, 'parts.csv'), '--subset']):
            script = os.path.join(ROOT, 'models/tools', call[0]); first = [path] if 'export' in call[0] else ['--factory-startup']
            got = subprocess.run([bpy.app.binary_path, '--background', *first, '--python-exit-code', '1', '--python', script, *call[1:]], cwd=ROOT, capture_output=True, text=True); text = got.stdout.splitlines()
            if got.returncode: bad.append(f'{call[0]}: '+' / '.join([l for l in text if 'FAIL' in l][-4:] or (got.stdout+got.stderr).splitlines()[-4:]))
        if sheet: (r.gallery if small else r.sheet)(os.path.join(out, r.name+'.jpg'))
        for pn, why in r.drawn.items(): print(f'    {pn}: as the design draws it: {why}')
        for pn, (why, facing) in r.why.items(): print(f'    {pn}: bare on purpose, {facing}: {why}')
        for pn, p in r.parts.items():
            if hasattr(p, 'mates'): print(f'    {pn}: goes in between the pieces of its own page: {p.mates[0]}')
        for b in bad: print('NO ', b)
        print('FAIL %d' % len(bad) if bad else 'PASS '+r.name); return ended(bad)

    def sheet(r, path, keep=False, pick=()):
        """Every part from in front above and from behind below, 1600 wide."""
        from studio import Studio
        s = Studio(r.scene, os.path.join(ROOT, D.FOLDER, 'work', r.name), samples=8 if keep else 16); r.scene.view_settings.exposure = .55
        k = [pn for pn in r.parts if not pick or pn in pick]; across = 3; w, h = 264, 200 if len(k) > 15 else 230; tiles = []; [setattr(o, 'hide_render', True) for o in r.scene.objects if o.type == 'MESH']; r.group.hide_render = False
        for i, pn in enumerate(k):
            o = r[pn]; o.hide_render = False
            r.scene.view_settings.exposure = .55 if keep else LIGHT.get(o.data.materials[0].name, .55)
            for j, eye in enumerate(((.75, 1, .7), (-.75, -1, -.55))):
                q = r.piece_of(o, j); s.view(f'{pn}-{j}', (w, h), eye, [q or o], padding=1.12)
                if q: d = q.data; bpy.data.objects.remove(q); bpy.data.meshes.remove(d); o.hide_render = False
                tiles.append((f'{pn}-{j}', (i % across)*534+j*w, (i//across)*(h+6)))
            o.hide_render = True
        s.board(path, tiles, (1600, math.ceil(len(k)/across)*(h+6)))

    def piece_of(r, o, j):
        """Of a part over 2 m and eight times as long as wide, which would be a line in its picture: one end (j 0) or the middle, a quarter of its length."""
        v = points(o.data); lo, hi = v.min(0), v.max(0); size = sorted(hi-lo); k = int((hi-lo).argmax())
        if size[2] < 2 or size[2] < 8*size[1]: return None
        q = o.copy(); q.data = o.data.copy(); r.group.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); n = Vector([i == k for i in range(3)]); a = hi[k]-size[2]/4 if not j else (lo[k]+hi[k]-size[2]/4)/2
        for at, way in ((a, -1), (a+size[2]/4+1e-4, 1)): bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=n*at, plane_no=n*way, clear_outer=True)
        bm.to_mesh(q.data); bm.free(); o.hide_render = True; return q

    def gallery(r, path):
        """One small picture a part, ten a row, for families of simple parts."""
        from studio import Studio
        s = Studio(r.scene, os.path.join(ROOT, D.FOLDER, 'work', r.name), samples=16); r.scene.view_settings.exposure = .55; tiles = []; r.group.hide_render = False
        for o in r.scene.objects: o.hide_render = o.type == 'MESH'
        for i, pn in enumerate(r.parts):
            o = r[pn]; o.hide_render = False; r.scene.view_settings.exposure = LIGHT.get(o.data.materials[0].name, .55); s.view(pn, (156, 130), (.75, 1, .7), [o], padding=1.15); o.hide_render = True; tiles.append((pn, i % 10*160, i//10*134))
        s.board(path, tiles, (1600, math.ceil(len(r.parts)/10)*134))


def start(name):
    """The block-outs with what must stay in red."""
    r = Run(name)
    for pn, p in r.parts.items():
        o = r[pn]; p.where = p.places(); lost = [q.key for _, q, R, _, _ in p.where if R is None]; mirrored = sum(w[4] for w in p.where); step = min(.03, max(p.piece.size)/50)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces)
        for _ in range(9):
            long = [e for e in bm.edges if e.calc_length() > step]
            if not long: break
            bmesh.ops.subdivide_edges(bm, edges=long, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        n = triangles(o.data); bm.to_mesh(o.data); bm.free(); P = np.array([f.center[:] for f in o.data.polygons]); keep, seat = r.kept(p, P); loose = keep & (seat >= 0) & (from_edge(p.solid, P) > land(max(p.piece.size))); o.data.materials.append(r.stuff('K.Red')); o.data.materials.append(r.stuff('K.Ochre'))
        for f, k, l in zip(o.data.polygons, keep, loose): f.material_index = int(k)+int(l)
        print(f'{pn} {p.piece.name}: block-out {n} triangles of {r.limit(pn)}, {100*keep.mean():.0f}% must stay, {len(p.where)} places'+(f', {mirrored} mirrored' if mirrored else '')+(f', another shape: {lost}' if lost else ''))
        if o.data.materials[0].name != 'K.Ivory': o.data.materials[0] = r.stuff('K.Ivory')
    os.makedirs(os.path.join(ROOT, D.FOLDER, 'work', name), exist_ok=True); r.sheet(os.path.join(ROOT, D.FOLDER, 'work', name, 'start.jpg'), keep=True); print('start sheet', name, 'NO' if r.bad else 'ok')


def selftest():
    """The check has to fail when it should, for that reason and no other, and pass the design itself and a seat sunk by the rules."""
    r = Run('chest_base_mounts', ['CH-106', 'CH-309', 'CH-313', 'CH-110']); r.relieve(110); missed = 0
    def shift(d): return lambda o, m: m.vertices.foreach_set('co', (points(m)+d).astype(np.float32).ravel())
    def slab(x, y, z0, z1, top): return lambda o, m: boolean(m, [r.solid('box', q.lo[0]+x, q.hi[0]-x, q.lo[1]+y, q.hi[1]-y, (q.hi if top else q.lo)[2]+z0, (q.hi if top else q.lo)[2]+z1, on=o)], 'UNION')
    def sink(*boxes): return lambda o, m: boolean(m, [r.solid('box', *b, on=o) for b in boxes], 'DIFFERENCE')
    q = r.parts['CH-106'].piece.add[0]; c = min(r.parts['CH-106'].piece.cut, key=lambda c: c.hi[0]-c.lo[0])
    plug = lambda o, m: boolean(m, [r.solid('box', c.lo[0]-.001, c.hi[0]+.001, c.lo[1]-.001, c.hi[1]+.001, c.hi[2]-.02, c.hi[2]-.012, on=o)], 'UNION')
    x, X, y, Y, z, Z = 1.030, 1.170, .957, 1.078, 11.432, 11.588                        # CH-110's blade: 1.04 to 1.16, 0.945 to 1.09, 11.42 to 11.6; the slot through it 1.0 to 1.02, 11.49 to 11.525
    for what, pn, change, want in [('nothing changed', 'CH-106', None, ''), ('nothing changed, flats counted', 'CH-106', None, 'bare'), ('nothing changed', 'CH-313', None, ''), ('moved 1 mm', 'CH-106', shift((0, .001, 0)), 'moved'), ('3 % larger', 'CH-309', lambda o, m: m.vertices.foreach_set('co', (points(m)*1.03).astype(np.float32).ravel()), 'kept'),
                                   ('a hole plugged', 'CH-106', plug, 'filled'), ('8 mm thicker on top', 'CH-106', slab(.02, .02, -.01, .008, 1), 'runs into'), ('a rib 20 mm out below', 'CH-106', slab(.3, .06, -.02, .01, 0), 'stands'),
                                   ('sawn through', 'CH-106', lambda o, m: boolean(m, [r.solid('box', (q.lo[0]+q.hi[0])/2, (q.lo[0]+q.hi[0])/2+.001, -3, 3, 10, 13, on=o)], 'DIFFERENCE'), 'separate pieces'),
                                   ('a seat sunk in its middle', 'CH-110', sink((1.150, X, y, Y, 11.536, Z)), ''), ('sunk out over its edge', 'CH-110', sink((1.150, X, y, 1.1, 11.536, Z)), 'kept'),
                                   ('a screw hole with a 5 mm chamfer', 'CH-110', lambda o, m: boolean(m, [r.solid('rod', (1.1, .918, 11.3951), (0, 0, 1), .005, .010, r2=.015, on=o)], 'DIFFERENCE'), 'under screws')]:
        o = r[pn]; m = o.data.copy(); r.bare = want == 'bare'
        if change: change(o, m); m.update()
        got = r.check(pn, m); ok = any(want in g for g in got) if want else not got; missed += not ok; print('ok  ' if ok else 'NO  ', what, pn, '->', got or 'no fault')
    m = r['CH-110'].data.copy(); SEATS = globals()['SEAT']; globals()['SEAT'] = .99; sink((1.150, X, y, Y, 11.536, Z))(r['CH-110'], m); got = r.check('CH-110', m); globals()['SEAT'] = SEATS
    ok = any('of its seat on' in g for g in got); missed += not ok; print('ok  ' if ok else 'NO  ', 'the share of a seat is counted (limit set to 99%) ->', got or 'no fault')
    p = r.parts['CH-106']; q = p.piece.add[0]; o = r['CH-106']; size = max(p.piece.size); Y0, Y1, Z1 = q.lo[1]-.01, q.hi[1]+.01, q.hi[2]; X = np.linspace(q.lo[0]+.05, q.hi[0]-.05, 9); wide = lambda m: max(b[0] for b in bare(m, (), scratch(size)) if b[2] == '+Z')
    was = wide(p.solid)
    for deep, better in ((.0003, False), (.012, True)):                  # nine grooves across the top: scratches change nothing, real ones do
        m = p.solid.copy(); boolean(m, [r.solid('box', x-.004, x+.004, Y0, Y1, Z1-deep, Z1+.01, on=o) for x in X], 'DIFFERENCE'); now = wide(m)
        ok = (now < .7*was) == better; missed += not ok; print('ok  ' if ok else 'NO  ', f'grooves {1000*deep:.1f} mm deep across CH-106: its widest bare flat {1000*was:.0f} mm, then {1000*now:.0f}')
    r.bare = False; h = min((c for c in p.piece.cut if c.hi[2] >= Z1-1e-4 and c.hi[2]-c.lo[2] > .03), key=lambda c: c.hi[0]-c.lo[0]); x, y = (h.lo[0]+h.hi[0])/2, (h.lo[1]+h.hi[1])/2; w = h.hi[0]-h.lo[0]
    for what, box, want in (('a pocket that leaves a 3 mm floor', (x+.06, x+.16, Y0+.025, Y1-.025, q.lo[2]+.003, Z1+.01), 'a wall only'), (f'a pocket through a {1000*w:.0f} mm hole', (x-w, x+w, y-w, y+w, q.lo[2]+.3*(Z1-q.lo[2]), Z1+.01), 'of the wall of its hole')):
        m = p.solid.copy(); boolean(m, [r.solid('box', *box, on=o)], 'DIFFERENCE'); got = r.check('CH-106', m); ok = any(want in g for g in got); missed += not ok; print('ok  ' if ok else 'NO  ', what, '->', got or 'no fault')
    w = r.parts['CH-110'].places(); ok = all(R is not None for _, _, R, _, _ in w) and {m for *_, m in w} == {False, True}; missed += not ok; print('ok  ' if ok else 'NO  ', 'CH-110 finds a place for every right and left')
    for pn in ('CH-162', 'CH-170'): w = Part(pn).places(); ok = len(w) > 3 and all(R is not None and not m for _, _, R, _, m in w); missed += not ok; print('ok  ' if ok else 'NO  ', f'{pn} at its {len(w)} places, some at an angle of their own: turned, never mirrored')
    r = Run('chest_base_mounts', ['CH-106', 'CH-313'])                    # broken edges are no form, on a small part either; as_drawn and plain let through what they name and nothing else
    def told(what, pn, m, want, never=()):
        nonlocal missed
        got = r.check(pn, m); ok = all(any(w in g for g in got) for w in want) and not any(w in g for g in got for w in never); missed += not ok; print('ok  ' if ok else 'NO  ', what, pn, '->', got or 'no fault')
    for pn in r.parts:
        p = r.parts[pn]; e = min(edge(max(p.piece.size)), .15*min(p.piece.size)); m = p.solid.copy(); bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.bevel(bm, geom=[x for x in bm.edges if x.is_manifold and x.calc_face_angle_signed(0) > .5], offset=e, offset_type='OFFSET', segments=1, affect='EDGES', clamp_overlap=True); bm.to_mesh(m); bm.free(); m.update()
        told('every edge broken as far as it may be, nothing else', pn, m, ['still the block-out'])
    m = r.parts['CH-106'].solid.copy(); told('nothing changed', 'CH-106', m, ['still the block-out', 'facing -Z']); r.plain(106, 'a sole', '-Z'); told('its sole bare on purpose', 'CH-106', m, ['still the block-out', 'facing +Z'], ['facing -Z']); r.as_drawn(106, 'a test'); told('right as drawn', 'CH-106', m, ['facing +Z'], ['still the block-out'])
    print('PASS selftest' if not missed else f'FAIL {missed}'); return ended(missed)


def blocks(name):
    """The block-outs themselves through every check but the one for bare flats, which is the modeller's work: a fault here is the design's or the tool's."""
    r = Run(name); r.bare = False; bad = list(r.bad); n = 0
    for pn, p in r.parts.items():
        got = r.check(pn, r[pn].data); lost = [q.key for _, q, R, _, _ in p.where if R is None]; bad += got+[f'{pn}: no place for {k}' for k in lost]; n += len(p.where)
        for b in got: print('NO ', b)
        for k in lost: print('NO ', f'{pn}: no place for {k}')
    odd = [pn for pn, p in r.parts.items() if not p.sound]; print('    not joined or drilled quite as drawn:', ' '.join(odd) or 'none')      # the best the joining could do; look at them in the starting sheet
    print('    points left out, of those that must stay:', ', '.join(f'{pn} {p.lost} of {len(p.dots)+p.lost}' for pn, p in r.parts.items() if getattr(p, 'lost', 0)) or 'none'); print(f'{"PASS" if not bad else "FAIL %d" % len(bad)} block-outs {name}: {len(r.parts)} parts, {n} places'); return not bad


def command():
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if a[:1] == ['start']: [start(n) for n in a[1:]]
    if a[:1] == ['blocks']: ended([n for n in a[1:] if not blocks(n)])
    if a[:1] == ['selftest']: selftest()


if __name__ == '__main__': command()
