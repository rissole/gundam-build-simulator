"""Thigh round 13: hip-cylinder relief fixes after review r4 (output/knee/review-r4.md, thigh fixes 1-5).

Run on the round-12 scene (work/q2t/base.blend, a copy of leg-3d02.blend at c9e9cae9):
  blender --background models/leg-3d02/work/q2t/base.blend --python-exit-code 1 \
      -P models/leg-3d02/src/thigh_relief_fix.py
Reads the round-11 LG-200, LG-215-L and LG-225-L meshes from work/q2r/base.blend (02c); round 12
is exactly work/q2r/reliefs.py applied to them. Saves leg-3d02.blend (THIGH_DRY=1: don't save).
Left leg-local metres, +X inward, +Y forward, +Z up. LG-210-L and LG-220-L are not touched.

Moves are piecewise-affine fields over triangles in a (station, z) plane, or plane cuts with
planar caps. The plate is cut along every triangle edge first, so each face stays planar.
1 LG-225-L inner rear: one planar chamfer clips the inboard top corner, from the inboard edge
  at z ZA up to the rim at x XB. The rim flanges (the return) are trimmed to RETURN from the
  outer skin and laid down the chamfer at that constant width. No push, so no flare or brim;
  the groove insert stays in its groove (no slit). The decorative well slides SLIDE outboard in
  the wall plane, head with it, to clear the chamfer. The seam lip and groove insert lose only
  their inner top corner (SX, SY, SZ plane), so the LG-215/225 seam keeps its round-11 profile.
2 LG-215-L: round 12's outward push (102 mm) as planar facets: push = d * min(ramp y, ramp z),
  tapering to zero before the rear seam (R1..R0). Rim pieces keep RETURN from the rim's outer
  face and end at YEND. No rear-end bend.
3 LG-200 inner front: round 12's 128 mm push as planar facets, same min() split. The
  outer-front relief and front lip are round 12's, unchanged.
Then kit finish(), face normals on planes and edge wear only on edge strips (as foot polish.py).
"""
import math, os, re, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
from mathutils.geometry import intersect_point_tri_2d

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'kit/src'))
from finish import finish

R11 = ROOT / 'work/q2r/base.blend'
PARTS = ('LG-200', 'LG-215-L', 'LG-225-L')
RETURN = float(os.environ.get('RET', .065))          # constant return width on the rear reliefs, from the outer skin

# ---------------------------------------------------------------- round-11 meshes
objs = {o['part_id']: o for o in bpy.data.collections['thigh_armour'].all_objects
        if o.get('part_id') in PARTS}
assert len(objs) == 3
old = {pid: o.data for pid, o in objs.items()}
with bpy.data.libraries.load(str(R11)) as (src, dst):
    dst.meshes = [m.name for m in old.values()]
for (pid, o), me in zip(objs.items(), dst.meshes):
    assert me.name.startswith(old[pid].name)
    for i, m in enumerate(me.materials):  # the library copies materials as K.*.001
        me.materials[i] = bpy.data.materials[re.sub(r'\.\d{3}$', '', m.name)]
    o.data = me
    bpy.data.meshes.remove(old[pid])
    me.name = re.sub(r'\.\d{3}$', '', me.name)


# ---------------------------------------------------------------- tools
def islands(bm):
    pool = set(bm.verts)
    while pool:
        q = [pool.pop()]
        for v in q:
            for e in v.link_edges:
                u = e.other_vert(v)
                if u in pool:
                    pool.remove(u)
                    q.append(u)
        yield q


def ramp(v, a, b):
    return min(1, max(0, (v - a) / (b - a)))


def cut(bm, verts, s_axis, p, q):
    """Split the faces of `verts` along the plane through 2D line p-q in (s, z) that contains
    the third axis. Returns the grown vertex set."""
    ds, dz = q[0] - p[0], q[1] - p[1]
    no = Vector((0, 0, 0))
    no[s_axis], no[2] = -dz, ds
    co = Vector((0, 0, 0))
    co[s_axis], co[2] = p
    d = [(v.co - co).dot(no) for v in verts]
    if not d or min(d) > -1e-9 or max(d) < 1e-9:
        return verts
    edges = {e for v in verts for e in v.link_edges if e.other_vert(v) in verts}
    faces = {f for e in edges for f in e.link_faces if all(w in verts for w in f.verts)}
    r = bmesh.ops.bisect_plane(bm, geom=list(verts | edges | faces), dist=1e-7,
                               plane_co=co, plane_no=no.normalized())
    return verts | {g for g in r['geom_cut'] if isinstance(g, bmesh.types.BMVert)}


def field(verts, s_axis, tris):
    """Barycentric displacement over 2D triangles ((s, z, Vector), ...). Zero outside."""
    moved = 0
    for v in verts:
        s, z = v.co[s_axis], v.co.z
        for a, b, c in tris:
            pa, pb, pc = (Vector((t[0], t[1])) for t in (a, b, c))
            pt = Vector((s, z))
            if not intersect_point_tri_2d(pt, pa, pb, pc):
                continue
            den = (pb - pa).cross(pc - pa)
            wb = (pt - pa).cross(pc - pa) / den
            wc = (pb - pa).cross(pt - pa) / den
            wa = 1 - wb - wc
            dv = a[2] * wa + b[2] * wb + c[2] * wc
            v.co += dv
            moved += dv.length > 1e-9
            break
    return moved


def tri_edges(tris):
    seen = []
    for t in tris:
        for i in range(3):
            p, q = (t[i][0], t[i][1]), (t[(i + 1) % 3][0], t[(i + 1) % 3][1])
            if (q, p) not in seen and (p, q) not in seen:
                seen.append((p, q))
    return seen


def apply_field(bm, verts, s_axis, tris):
    for p, q in tri_edges(tris):
        verts = cut(bm, verts, s_axis, p, q)
    return field(verts, s_axis, tris)


def heads(isl):
    """Integral decorative heads and their wells: small closed islands near the rim."""
    zs = [v.co.z for v in isl]
    span = max(max(v.co[i] for v in isl) - min(v.co[i] for v in isl) for i in range(3))
    return len(isl) in (8, 24, 36, 48, 80, 192, 296) and span < .1 and max(zs) < 8.35


# ---------------------------------------------------------------- LG-200 inner front
def lg200(o):
    """Round 12's forming, with the inner-front push as planar facets."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for isl in list(islands(bm)):
        if max(v.co.z for v in isl) < 8.14:
            continue
        vs = set(isl)
        # Round 12 creases (reliefs.py) for the outer-front relief and the front lip.
        for y in (.235, .416, .547, .797):
            vs = cut(bm, vs, 1, (y, 0), (y, 1))
        for z in (8.090, 8.310, 8.375, 8.470):
            vs = cut(bm, vs, 1, (0, z), (1, z))
        inner = {v for v in vs if v.co.x >= 0}
        outer = vs - inner
        for v in outer:
            x, y, z = v.co * 1000
            x -= (79 * ramp(z, 8168, 8380) + 22 * ramp(z, 8380, 8506)) * ramp(y, -420, -215) * ramp(y, 490, 235)
            v.co.x = x / 1000
        # Inner front: x += 128 mm * ramp(z 8090..8310) * ramp(y 235..416) * ramp(y 797..547),
        # as triangles: 128 mm * min(ramps), ramp cells split where the two ramps are equal.
        X = Vector((.128, 0, 0))
        O = Vector((0, 0, 0))
        z0, z1, zt = 8.090, 8.310, 8.60
        tris = [
            ((.235, z0, O), (.416, z0, O), (.416, z1, X)),
            ((.235, z0, O), (.416, z1, X), (.235, z1, O)),
            ((.416, z0, O), (.547, z0, O), (.547, z1, X)),
            ((.416, z0, O), (.547, z1, X), (.416, z1, X)),
            ((.547, z0, O), (.797, z0, O), (.547, z1, X)),
            ((.797, z0, O), (.797, z1, O), (.547, z1, X)),
            ((.235, z1, O), (.416, z1, X), (.416, zt, X)),
            ((.235, z1, O), (.416, zt, X), (.235, zt, O)),
            ((.416, z1, X), (.547, z1, X), (.547, zt, X)),
            ((.416, z1, X), (.547, zt, X), (.416, zt, X)),
            ((.547, z1, X), (.797, z1, O), (.797, zt, O)),
            ((.547, z1, X), (.797, zt, O), (.547, zt, X)),
        ]
        inner = {v for v in inner}
        for p, q in tri_edges(tris):
            inner = cut(bm, inner, 1, p, q)
        inner = {v for v in inner if v.co.x >= -1e-6}
        field(inner, 1, tris)
        for v in set(inner) | outer:
            x, y, z = v.co * 1000
            v.co.y = (y + 40 * ramp(z, 8375, 8470) * ramp(y, 700, 797)) / 1000
    bm.normal_update()
    bm.to_mesh(o.data)
    bm.free()


# ---------------------------------------------------------------- LG-225 inner rear
E = os.environ.get
P225 = dict(za=float(E('ZA', 8.215)), xb=float(E('XB', .545)), slide=float(E('SLIDE', .075)),
            seam=(float(E('SX', .58)), float(E('SZ', 8.42)), float(E('SY', -.78))))


def island_geom(isl):
    vs = set(isl)
    es = {e for v in vs for e in v.link_edges}
    fs = {f for e in es for f in e.link_faces}
    return vs, es, fs


def plane_cut(bm, isl, co, no, keep_below=True):
    """Bisect one closed island by a plane, drop one side and cap the opening planar.
    The cap takes the island's own material."""
    vs, es, fs = island_geom(isl)
    mat = max(set(f.material_index for f in fs), key=[f.material_index for f in fs].count)
    r = bmesh.ops.bisect_plane(bm, geom=list(vs | es | fs), dist=1e-7, plane_co=co, plane_no=no,
                               clear_outer=keep_below, clear_inner=not keep_below)
    loop = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
    if loop:
        f = bmesh.ops.triangle_fill(bm, edges=loop, use_beauty=True, normal=no if keep_below else -no)
        caps = [g for g in f['geom'] if isinstance(g, bmesh.types.BMFace)]
        for g in caps:
            g.material_index = mat
        bmesh.ops.recalc_face_normals(bm, faces=caps)
    return [v for v in vs if v.is_valid] + [g for g in r['geom_cut'] if isinstance(g, bmesh.types.BMVert) and g.is_valid]


def drop_slivers(bm, n=6):
    """Cuts can leave degenerate scraps; real islands here have at least 8 vertices."""
    junk = [v for i in islands(bm) if len(i) < n for v in i]
    bmesh.ops.delete(bm, geom=junk, context='VERTS')
    return len(junk)


def WALL225(z):
    """Round-11 LG-225 outer skin Y against height (ray casts at x 0.30-0.50)."""
    pts = [(8.0, -.943), (8.2, -.922), (8.3, -.910), (8.4, -.897), (8.44, -.891), (8.48, -.874), (8.506, -.861)]
    for (z0, y0), (z1, y1) in zip(pts, pts[1:]):
        if z <= z1:
            return y0 + (y1 - y0) * (z - z0) / (z1 - z0)
    return pts[-1][1]


def chamfer_plane(za, xb):
    """Plane holding +Y through (0.214, za) and (xb, 8.506) in the rear elevation. Normal up/inboard."""
    p, q = Vector((.214, 0, za)), Vector((xb, 0, 8.506))
    d = (q - p).normalized()
    return p, Vector((-d.z, 0, d.x))


def lg225(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    za, xb = P225['za'], P225['xb']
    co, no = chamfer_plane(za, xb)
    theta = math.atan2(8.506 - za, xb - .214)
    isl = [i for i in islands(bm) if max(v.co.z for v in i) > 8.0]
    head = [i for i in isl if heads(i) and min(v.co.x for v in i) > .28 and max(v.co.x for v in i) < .39]
    flange = [i for i in isl if min(v.co.z for v in i) > 8.43]
    shell = [i for i in isl if len(i) > 400]
    seam = [i for i in isl if len(i) in (65, 72, 96) and min(v.co.z for v in i) < 6.1]
    # Decorative well: its opening slides outboard along the flat wall (+X, in plane: the wall
    # facets here all have normal X = 0), head with it, so the chamfer passes above it. Constant
    # inside the inner box, zero on the outer frame (inboard of the end facets, above the panel line).
    D = Vector((P225['slide'], 0, 0))
    O = Vector((0, 0, 0))
    (a, b, c_, d), (e, f, g, h) = [((x0, z0), (x1, z0), (x1, z1), (x0, z1)) for x0, x1, z0, z1 in
                                   ((.278, .515, 8.200, 8.400), (.290, .390, 8.255, 8.355))]
    out_, in_ = [p + (O,) for p in (a, b, c_, d)], [p + (D,) for p in (e, f, g, h)]
    tris = []
    for k in range(4):
        tris += [(out_[k], out_[(k + 1) % 4], in_[(k + 1) % 4]), (out_[k], in_[(k + 1) % 4], in_[k])]
    tris += [(in_[0], in_[1], in_[2]), (in_[0], in_[2], in_[3])]
    for i in shell if P225['slide'] else []:
        apply_field(bm, set(i), 0, tris)
    for i in head:
        for v in i:
            v.co += D
    shell = [i for i in islands(bm) if len(i) > 400]
    # Main shell: one planar chamfer at the inboard top corner.
    for i in shell:  # 6 mm under the flange tops, as on the round-11 rim
        plane_cut(bm, i, co - no * .006, no)
    # Return: the rim flanges keep RETURN from the outer skin, and the inboard part is carried
    # down the chamfer. Each flange splits at x = xb; the inboard piece turns by theta about its
    # top edge and stretches to reach the inboard edge: two rigid-plus-stretch planar pieces.
    c, s_ = math.cos(theta), math.sin(theta)
    lean = (WALL225(8.506) - WALL225(za)) / (8.506 - za)  # outer skin between the chamfer ends
    length = (xb - .214) / c
    for i in flange:
        for v in i:
            v.co.y = min(v.co.y, -.864 + RETURN)
        x0, x1 = min(v.co.x for v in i), max(v.co.x for v in i)
        if x0 >= xb:
            continue
        if x1 > xb + .005:
            vs, es, fs = island_geom(i)
            dup = bmesh.ops.duplicate(bm, geom=list(vs | es | fs))
            inner = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMVert)]
            X = Vector((1, 0, 0))
            plane_cut(bm, i, Vector((xb, 0, 0)), -X)             # keep x >= xb
            inner = plane_cut(bm, inner, Vector((xb, 0, 0)), X)  # keep x <= xb
            x1 = xb
        else:
            inner = list(i)
        stretch = length / (x1 - x0)
        for v in inner:
            u = (v.co.x - x1) * stretch     # along the flange, 0 at the chamfer top
            w = v.co.z - 8.506              # below the rim top
            v.co.x = xb + u * c - w * s_
            v.co.z = 8.506 + u * s_ + w * c
            v.co.y += lean * u * s_          # follow the wall back as the rim drops
    # Seam lip and groove insert: clip the inner top corner with one plane (keeps the seam faces).
    sx, sz, sy = P225['seam']
    sco = Vector((sx, sy, sz))
    sno = Vector((-.5, .5, .7071)).normalized()
    for i in seam:
        if any((v.co - sco).dot(sno) > 0 for v in i):
            plane_cut(bm, i, sco, sno)
    drop_slivers(bm)
    bm.normal_update()
    bm.to_mesh(o.data)
    bm.free()
    print('LG-225 head', len(head), 'flanges', len(flange), 'shell', len(shell), 'seam', len(seam))


# ---------------------------------------------------------------- LG-215
def RIM215(y):
    """Round-11 LG-215 rim outer face X against Y at z 8.50 (ray casts)."""
    pts = [(-.75, .640), (-.70, .656), (-.65, .674), (-.60, .688), (-.55, .690), (-.50, .692),
           (-.40, .696), (-.30, .700), (-.15, .700)]
    for (y0, x0), (y1, x1) in zip(pts, pts[1:]):
        if y <= y1:
            return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    return pts[-1][1]


P215 = dict(f0=-.159, f1=-.345, r1=float(E('R1', -.65)), r0=float(E('R0', -.705)),
            z0=8.312, zz=8.450, d=float(E('D215', .102)))


def lg215(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    p = P215
    X = Vector((p['d'], 0, 0))
    O = Vector((0, 0, 0))
    z0, z1, zt = p['z0'], p['zz'], 8.60
    f0, f1, r1, r0 = p['f0'], p['f1'], p['r1'], p['r0']
    # Push = d * min(ramp(y), ramp(z)): ramp cells split on the diagonal where the two ramps
    # are equal, so the band's lower slope runs on and the end is one facet.
    tris = [  # (y, z): front ramp f0..f1, plateau f1..r1, rear ramp r1..r0
        ((f0, z0, O), (f1, z0, O), (f1, z1, X)), ((f0, z0, O), (f1, z1, X), (f0, z1, O)),
        ((f1, z0, O), (r1, z0, O), (r1, z1, X)), ((f1, z0, O), (r1, z1, X), (f1, z1, X)),
        ((r1, z0, O), (r0, z0, O), (r1, z1, X)), ((r0, z0, O), (r0, z1, O), (r1, z1, X)),
        ((f0, z1, O), (f1, z1, X), (f1, zt, X)), ((f0, z1, O), (f1, zt, X), (f0, zt, O)),
        ((f1, z1, X), (r1, z1, X), (r1, zt, X)), ((f1, z1, X), (r1, zt, X), (f1, zt, X)),
        ((r1, z1, X), (r0, z1, O), (r0, zt, O)), ((r1, z1, X), (r0, zt, O), (r1, zt, X)),
    ]
    def moving():
        return {v for i in islands(bm) if max(v.co.z for v in i) >= 8.14 and not heads(i) for v in i}
    # Return: in the relief (y < f1) the rim pieces (top flange, folded ear, internal ledge)
    # keep RETURN from the rim's outer face, tapering back to round 11 over f1..f0.
    sel = moving()
    for p0, q0 in [((f0, 0), (f0, 1)), ((f1, 0), (f1, 1))]:
        sel = cut(bm, sel, 1, p0, q0)
    rimset = set()
    for isl in islands(bm):
        if len(isl) >= 24 and min(v.co.z for v in isl) > 8.3 and max(v.co.z for v in isl) < 8.52 \
                and min(v.co.x for v in isl) < .6 and not heads(isl):
            rimset |= set(isl)
    for v in rimset:
        y = v.co.y
        xmin = RIM215(y) - RETURN
        k = 1 - ramp(y, f1, f0)
        if v.co.x < xmin:
            v.co.x += (xmin - v.co.x) * k
    # The return ends at y = YEND, short of the rear seam where the push runs out.
    yend = float(E('YEND', -.665))
    for isl in [i for i in islands(bm) if set(i) & rimset]:
        if min(v.co.y for v in isl) < yend:
            plane_cut(bm, isl, Vector((0, yend, 0)), Vector((0, -1, 0)))
    n = apply_field(bm, moving(), 1, tris)
    drop_slivers(bm)
    bm.normal_update()
    bm.to_mesh(o.data)
    bm.free()
    print('LG-215 moved', n)


lg200(objs['LG-200'])
lg225(objs['LG-225-L'])
lg215(objs['LG-215-L'])


# ---------------------------------------------------------------- finish, normals, wear
EDGE_MIN, BAND, BASE, PEAK = .35, .012, .08, .85


def _hash(i, j, k):
    n = (i * 73856093 ^ j * 19349663 ^ k * 83492791) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535


def _noise(p, cell):
    x, y, z = p.x / cell + 17.3, p.y / cell + 5.1, p.z / cell + 11.7
    i, j, k = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = [t * t * (3 - 2 * t) for t in (x - i, y - j, z - k)]
    v = 0.
    for di in (0, 1):
        for dj in (0, 1):
            for dk in (0, 1):
                w = (fx if di else 1 - fx) * (fy if dj else 1 - fy) * (fz if dk else 1 - fz)
                v += w * _hash(i + di, j + dj, k + dk)
    return v


def scatter(p):
    n = .65 * _noise(p, .16) + .35 * _noise(p, .045)
    return min(1., max(0., (n - .46) / .2))


def planes(bm, lock_width=.008):
    """Faces >= 8 mm wide (or axis-aligned) are planes; narrower coplanar neighbours join them."""
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    lock = {f.index for f in bm.faces
            if 2 * f.calc_area() / max(1e-9, f.calc_perimeter()) >= lock_width
            or max(abs(k) for k in f.normal) > .99999}
    slivers, front = set(), list(lock)
    while front:
        nxt = []
        for i in front:
            f = bm.faces[i]
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in lock and g.normal.angle(f.normal, 1) < math.radians(.5):
                        lock.add(g.index)
                        slivers.add(g.index)
                        nxt.append(g.index)
        front = nxt
    return lock, slivers


def refinish(me):
    """Edge wear (COLOR_0 R) only on narrow strips along real convex edges, broken up."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    col = bm.loops.layers.float_color['COLOR_0']
    wear = {}
    for e in bm.edges:
        if e.is_manifold:
            a = e.calc_face_angle_signed(0)
            if a >= EDGE_MIN:
                wear[e] = min(1., (a - .2) / .5)
    _, slivers = planes(bm)
    strips = 0
    for f in bm.faces:
        per = f.calc_perimeter()
        width = 2 * f.calc_area() / max(1e-9, per)
        along = sum(e.calc_length() for e in f.edges if e in wear)
        strip = width < BAND and along >= .25 * per and f.index not in slivers
        strips += strip
        for l in f.loops:
            r = BASE
            if strip:
                k = max(wear.get(l.edge, 0.), wear.get(l.link_loop_prev.edge, 0.))
                if k:
                    r = BASE + (PEAK - BASE) * k * scatter(l.vert.co)
            old = l[col]
            l[col] = (r, old[1], min(1., max(0., old[2] + .21 * (r - old[0]))), 1.)
        if f.index in slivers:
            g = sorted(l[col][1] for l in f.loops)[len(f.loops) // 2]
            b = sorted(l[col][2] for l in f.loops)[len(f.loops) // 2]
            for l in f.loops:
                l[col] = (BASE, g, b, 1.)
    bm.to_mesh(me)
    bm.free()
    me.update()
    return strips


def plane_normals(o, sharp=26):
    """Weighted normals with sharp edges at 26 deg, then every plane gets its face normal."""
    me = o.data
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    if me.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    me.set_sharp_from_angle(angle=math.radians(sharp))
    for p in me.polygons:
        p.use_smooth = True
    for m in [m for m in o.modifiers if m.type == 'WEIGHTED_NORMAL']:
        o.modifiers.remove(m)
    m = o.modifiers.new('Plane normals', 'WEIGHTED_NORMAL')
    m.mode = 'FACE_AREA'
    m.keep_sharp = True
    m.weight = 100
    bpy.ops.object.modifier_apply(modifier=m.name)
    o.select_set(False)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    lock, _ = planes(bm)
    bm.free()
    normals = [v.vector.copy() for v in me.corner_normals]
    for p in me.polygons:
        if p.index in lock:
            for i in p.loop_indices:
                normals[i] = p.normal.copy()
    me.normals_split_custom_set(normals)
    return len(lock), len(me.polygons)


for pid in PARTS:
    o = objs[pid]
    finish(o.data)
    print(pid, 'wear strips', refinish(o.data), 'planes / faces', *plane_normals(o))

bpy.data.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
if not os.environ.get('THIGH_DRY'):
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'leg-3d02.blend'), compress=True)
    print('saved')
