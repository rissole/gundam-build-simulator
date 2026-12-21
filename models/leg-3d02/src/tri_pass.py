"""Leg armour triangle pass and calf seam tab (output/calf-armour/review-r1.md, "Re-review (r2)"
fix lines 1 and 3; thigh triangles as noted in output/knee/review-r4.md).

Run on the accepted scene (work/qtri/base.blend, a copy of leg-3d02.blend at f89f172):
  blender --background models/leg-3d02/work/qtri/base.blend --python-exit-code 1 \
      -P models/leg-3d02/src/tri_pass.py
Saves leg-3d02.blend (TRI_DRY=1: don't save). Left leg-local metres, +X inward, +Y forward, +Z up.

Most triangles were in small closed detail islands (wells, bezels, rings, pins, screw heads),
not in coplanar skin: limited dissolve alone saves about 2 %. So:
1 Detail islands (one material each): quadric decimation per island, keeping the smallest
  ratio whose two-way surface deviation stays <= TOL (0.5 mm) with no flipped or degenerate
  faces and the island still closed. Every change stays inside its own island. Islands that
  touch another part (washer and head seats, rail shoes, the bridge; within 0.3 mm) must also
  keep half the neighbour vertices that sat on them on the surface (three quarters for the
  STRICT pairs found by fit_check), and no clearance may close by more than half, so every
  seated contact holds. Zero-length edges left by earlier cuts are collapsed.
2 Multi-material islands (plate skins), hardware seats and islands that would not decimate:
  limited dissolve of coplanar faces (0.5 deg, materials kept apart) and beauty triangulation
  of the n-gons, so long cuts across a plate disappear and the fill stays local.
3 Calf seam tab: the lone 250 x 600 mm ochre slab mid-face on each lower side shell
  (LG-410-L, LG-415-L) becomes an 85 x 250 mm tab on the inset front band against the LG-400
  seam, at the same proud height.
Then kit finish(), edge wear on edge strips and face normals on planes (thigh_relief_fix.py) on
every changed mesh. Hardware, brackets, transforms, extras and seats are untouched.
"""
import ast, math, os, sys
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'kit/src'))
from finish import finish

# Edge wear and plane locking exactly as thigh round 13.
lib = ast.parse((ROOT / 'src/thigh_relief_fix.py').read_text())
keep = {'_hash', '_noise', 'scatter', 'planes', 'refinish'}
lib.body = [n for n in lib.body if (isinstance(n, ast.FunctionDef) and n.name in keep)
            or (isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Tuple)
                and [e.id for e in n.targets[0].elts][:1] == ['EDGE_MIN'])]
exec(compile(lib, 'thigh_relief_fix.py', 'exec'))

TOL = float(os.environ.get('TOL', .0005))
RATIOS = (.05, .075, .1, .14, .19, .26, .36, .5, .7)
CONTACT = .0003
SEAT_SHARE = float(os.environ.get('SEAT_SHARE', .5))
STRICT_SHARE = float(os.environ.get('STRICT_SHARE', .75))
# Pairs whose seated contact fit_check lost at SEAT_SHARE (rail shoes, bridge, one washer).
STRICT = [{'LG-410-L', 'LG-470'}, {'LG-415-L', 'LG-470'}, {'LG-420', 'LG-430'}, {'LG-430', 'W-24'}]
NEIGHBOURS = {'thigh_armour': ('thigh_armour', 'knee', 'context'),
              'calf_armour': ('calf_armour', 'calf_context', 'context', 'knee', 'thigh_armour')}
THIGH = ('LG-200', 'LG-210-L', 'LG-215-L', 'LG-220-L', 'LG-225-L')
CALF = ('LG-400', 'LG-410-L', 'LG-415-L', 'LG-420', 'LG-430', 'LG-460-A', 'LG-460-B', 'LG-470', 'LG-461')


def tris(faces):
    return sum(len(f.verts) - 2 for f in faces)


def islands(bm):
    """Vertex-connected face sets in index order, so deleting one never touches another."""
    bm.faces.ensure_lookup_table()
    seen, out = set(), []
    for f0 in bm.faces:
        if f0 in seen:
            continue
        seen.add(f0)
        q, i = [f0], 0
        while i < len(q):
            for v in q[i].verts:
                for g in v.link_faces:
                    if g not in seen:
                        seen.add(g)
                        q.append(g)
            i += 1
        out.append(q)
    return out


def copy_island(q):
    bo, vm = bmesh.new(), {}
    for f in q:
        for v in f.verts:
            if v not in vm:
                vm[v] = bo.verts.new(v.co)
    for f in q:
        bo.faces.new([vm[v] for v in f.verts]).material_index = f.material_index
    bo.normal_update()
    return bo


# ---------------------------------------------------------------- 1 detail islands
tool = bpy.data.collections.new('tri pass tooling')
bpy.context.scene.collection.children.link(tool)
tmpme = bpy.data.meshes.new('tri pass island')
tmp = bpy.data.objects.new('tri pass island', tmpme)
tool.objects.link(tmp)
dec = tmp.modifiers.new('Decimate', 'DECIMATE')
dec.decimate_type = 'COLLAPSE'
dec.use_collapse_triangulate = True


def decimated(r):
    dec.ratio = r
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = tmp.evaluated_get(dg)
    m = ev.to_mesh()
    bd = bmesh.new()
    bd.from_mesh(m)
    ev.to_mesh_clear()
    bd.normal_update()
    return bd


def acceptable(bo, tree_o, bd, open_edges):
    if any(f.calc_area() < 1e-12 for f in bd.faces):
        return False
    if sum(not e.is_manifold for e in bd.edges) > open_edges:
        return False
    tree_d = BVHTree.FromBMesh(bd)
    for f in bd.faces:
        c = f.calc_center_median()
        loc, no, _, d = tree_o.find_nearest(c)
        if d > TOL or (f.calc_area() > 2e-7 and f.normal.dot(no) < .5):
            return False
    for e in bd.edges:
        if tree_o.find_nearest((e.verts[0].co + e.verts[1].co) / 2)[3] > TOL:
            return False
    for v in bd.verts:
        if tree_o.find_nearest(v.co)[3] > TOL:
            return False
    for v in bo.verts:
        if tree_d.find_nearest(v.co)[3] > TOL:
            return False
    for f in bo.faces:
        if tree_d.find_nearest(f.calc_center_median())[3] > TOL:
            return False
    return True


def reduce_island(q, pts=(), pid=None):
    """Smallest decimation of one single-material island within TOL, or None."""
    bo = copy_island(q)
    tree_o = BVHTree.FromBMesh(bo)
    open_edges = sum(not e.is_manifold for e in bo.edges)
    bo.to_mesh(tmpme)
    n0 = tris(bo.faces)
    fail, best = None, None
    for r in RATIOS:
        if r * n0 < 4:
            fail = r
            continue
        bd = decimated(r)
        if len(bd.faces) < n0 and acceptable(bo, tree_o, bd, open_edges) and (not pts or seats_hold(bd, pts, pid)):
            best = bd
            break
        bd.free()
        fail = r
    if best and fail:  # bisect (geometrically) between the last failing and first passing ratio
        lo, hi = fail, r
        for _ in range(3):
            mid = (lo * hi) ** .5
            bd = decimated(mid)
            if len(bd.faces) < len(best.faces) and acceptable(bo, tree_o, bd, open_edges) \
                    and (not pts or seats_hold(bd, pts, pid)):
                best.free()
                best, hi = bd, mid
            else:
                bd.free()
                lo = mid
    bo.free()
    return best


def splice(bm, q, bd):
    """Replace island q in bm by the decimated copy bd (same material)."""
    mat = q[0].material_index
    verts = {v for f in q for v in f.verts}
    bmesh.ops.delete(bm, geom=list(verts), context='VERTS')
    vm = {v: bm.verts.new(v.co) for v in bd.verts}
    for f in bd.faces:
        bm.faces.new([vm[v] for v in f.verts]).material_index = mat


def skin(bm, q):
    """Limited dissolve of coplanar faces in one island, then beauty-fill its n-gons."""
    faces = [f for f in q if f.is_valid]
    edges = list(dict.fromkeys(e for f in faces for e in f.edges))
    verts = list(dict.fromkeys(v for f in faces for v in f.verts))
    r = bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.5), use_dissolve_boundaries=False,
                                 verts=verts, edges=edges, delimit={'MATERIAL'})
    ngons = [f for f in r['region'] if f.is_valid and len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons, quad_method='BEAUTY', ngon_method='BEAUTY')


def neighbours(me, cols):
    """For each object using `me`: every other mesh near it (hardware, plates, context), in
    the mesh's local space, as (BVH, vertex array)."""
    dg = bpy.context.evaluated_depsgraph_get()
    users = [o for o in bpy.data.objects if o.data == me]
    out = []
    for u in users:
        inv = u.matrix_world.inverted()
        box = [u.matrix_world @ Vector(c) for c in u.bound_box]
        lo = np.min(box, 0) - .01
        hi = np.max(box, 0) + .01
        verts, faces, ids = [], [], []
        seen = set()
        for cn in cols:
            for o in bpy.data.collections[cn].all_objects:
                if o.type != 'MESH' or o in users or o in seen:
                    continue
                seen.add(o)
                ob = np.array([o.matrix_world @ Vector(c) for c in o.bound_box])
                if (ob.max(0) < lo).any() or (ob.min(0) > hi).any():
                    continue
                ev = o.evaluated_get(dg)
                m = ev.to_mesh()
                mat = inv @ o.matrix_world
                base = len(verts)
                verts += [mat @ v.co for v in m.vertices]
                ids += [o.get('part_id', o.name)] * len(m.vertices)
                faces += [tuple(base + i for i in p.vertices) for p in m.polygons]
                ev.to_mesh_clear()
        if faces:
            out.append((BVHTree.FromPolygons(verts, faces), np.array(verts), ids))
    return out


def seat_points(q, near):
    """Neighbour vertices within 2 mm of island q, with their distance to it (empty if the
    island doesn't come within CONTACT of any neighbour)."""
    vs = list(dict.fromkeys(v for f in q for v in f.verts))
    co = np.array([v.co for v in vs])
    lo, hi = co.min(0) - .002, co.max(0) + .002
    index = {v: i for i, v in enumerate(vs)}
    own = BVHTree.FromPolygons([v.co for v in vs], [[index[v] for v in f.verts] for f in q])
    pts = []
    for tree, nv, ids in near:
        for i in np.nonzero(np.all((nv >= lo) & (nv <= hi), 1))[0]:
            r = own.find_nearest(Vector(nv[i]), .002)
            if r[0] is not None:
                pts.append((Vector(nv[i]), r[3], ids[i]))
        if any(tree.find_nearest(v.co, CONTACT)[0] is not None for v in vs):
            pts.append((None, 0., None))
    return pts if any(d <= CONTACT for _, d, _ in pts) else []


def seats_hold(bd, pts, pid):
    """Seated neighbours still sit on the island (SEAT_SHARE of their touching vertices,
    STRICT_SHARE for STRICT pairs) and no clearance closes by more than half."""
    tree_d = BVHTree.FromBMesh(bd)
    on = {}
    for p, d, other in pts:
        if p is not None and d <= 1e-5:
            on.setdefault(other, []).append(p)
    for other, ps in on.items():
        kept = sum(tree_d.find_nearest(p)[3] <= 1e-5 for p in ps)
        share = STRICT_SHARE if {pid, other} in STRICT else SEAT_SHARE
        if kept < share * len(ps):
            return False
    for p, d, _ in pts:
        if p is not None and d > 1e-5:
            r = tree_d.find_nearest(p, .004)
            if r[0] is not None and r[3] < .5 * d:
                return False
    return True


def lighten(me, cols, pid):
    near = neighbours(me, cols)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges[:])
    before = tris(bm.faces)
    plans, multi, kept = [], [], 0
    for q in islands(bm):
        if len({f.material_index for f in q}) > 1:
            multi.append(q)
        elif tris(q) >= 24:
            pts = seat_points(q, near)
            kept += bool(pts)
            bd = reduce_island(q, pts, pid)
            if bd:
                plans.append((q, bd))
            else:
                multi.append(q)
    if os.environ.get('TRI_DEBUG'):
        rows = [(tris(q), len(bd.faces), 'dec', me.materials[q[0].material_index].name) for q, bd in plans]
        rows += [(tris(q), None, 'multi' if len({f.material_index for f in q}) > 1 else 'kept',
                  me.materials[q[0].material_index].name) for q in multi]
        print('   ', me.name, sorted(rows, key=lambda r: -(r[1] or r[0]))[:14])
    for q, bd in plans:
        splice(bm, q, bd)
        bd.free()
    for q in multi:
        skin(bm, q)
    after = tris(bm.faces)
    bm.normal_update()
    bad = sum(not e.is_manifold for e in bm.edges) + sum(e.calc_length() < 1e-7 for e in bm.edges)
    assert not bad, (me.name, bad, 'open or zero-length edges')
    bm.to_mesh(me)
    bm.free()
    me.update()
    return before, after, len(plans), len(multi), kept


# ---------------------------------------------------------------- 3 calf seam tab
TAB_Y, TAB_Z = (.262, .347), (2.37, 2.62)


def seam_tab(o):
    """Drop the mid-face ochre slab and put an equally proud tab on the inset front band."""
    me = o.data
    assert o.matrix_world.is_identity, o.name
    och = [i for i, m in enumerate(me.materials) if m.name == 'K.Ochre'][0]
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    slab = [q for q in islands(bm) if all(f.material_index == och for f in q) and len(q) == 66]
    assert len(slab) == 1, (o.name, len(slab))
    slab = slab[0]
    s = 1 if sum(v.co.x for f in slab for v in f.verts) > 0 else -1   # outward X sign
    # Proud height and embed of the old slab, measured from the lower facet it sat on.
    big = max(slab, key=lambda f: f.calc_area() if f.normal.x * s > 0 else 0)
    n_old = big.normal.copy()
    offs = sorted({round(n_old.dot(v.co), 5) for f in slab for v in f.verts
                   if abs(abs(f.normal.dot(n_old)) - 1) < 1e-4})
    bmesh.ops.delete(bm, geom=list({v for f in slab for v in f.verts}), context='VERTS')
    bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)

    def hit(y, z):
        loc, no, i, d = tree.ray_cast(Vector((s * 1.5, y, z)), Vector((-s, 0, 0)))
        assert loc is not None and no.x * s > .9 and abs(no.y) < 1e-3, (o.name, y, z, loc, no)
        return loc, no
    p_skin, _ = hit(-.15, 2.40)                       # the facet beside the old slab
    d_skin = n_old.dot(p_skin)
    proud, embed = offs[-1] - d_skin, d_skin - offs[0]
    p, n = hit(sum(TAB_Y) / 2, sum(TAB_Z) / 2)  # the inset band (normal has no Y part)
    for y in TAB_Y:
        for z in TAB_Z:
            q_, m_ = hit(y, z)
            assert abs(n.dot(q_ - p)) < 2e-4 and m_.angle(n) < .002, (o.name, 'band not planar')
    d = n.dot(p)

    def corner(y, z, off):
        x = (d + off - n.y * y - n.z * z) / n.x
        return Vector((x, y, z))
    vs = {}
    for a, y in enumerate(TAB_Y):
        for b, z in enumerate(TAB_Z):
            for c, off in enumerate((-embed, proud)):
                vs[a, b, c] = bm.verts.new(corner(y, z, off))
    quads = [((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)),
             ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
             ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))]
    new = [bm.faces.new([vs[k] for k in qd]) for qd in quads]
    for f in new:
        f.material_index = och
    bmesh.ops.recalc_face_normals(bm, faces=new)
    bm.normal_update()
    top = max(new, key=lambda f: f.normal.dot(n))
    assert top.normal.dot(n) > .99
    bm.to_mesh(me)
    bm.free()
    me.update()
    print(o.name, 'seam tab: proud %.1f mm, embed %.1f mm' % (proud * 1000, embed * 1000))


# ---------------------------------------------------------------- finish, normals, wear
def plane_normals(o, sharp=26):
    """Weighted normals with sharp edges at 26 deg, then every plane gets its face normal.
    Evaluated through the depsgraph, so it also works on meshes shared by two objects."""
    me = o.data
    if 'custom_normal' in me.attributes:
        me.attributes.remove(me.attributes['custom_normal'])
    for m in [m for m in o.modifiers if m.type == 'WEIGHTED_NORMAL']:
        o.modifiers.remove(m)
    assert not o.modifiers, (o.name, [m.type for m in o.modifiers])
    me.set_sharp_from_angle(angle=math.radians(sharp))
    for p in me.polygons:
        p.use_smooth = True
    m = o.modifiers.new('Plane normals', 'WEIGHTED_NORMAL')
    m.mode = 'FACE_AREA'
    m.keep_sharp = True
    m.weight = 100
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = o.evaluated_get(dg)
    em = ev.to_mesh()
    assert len(em.loops) == len(me.loops)
    normals = [c.vector.copy() for c in em.corner_normals]
    ev.to_mesh_clear()
    o.modifiers.remove(m)
    bm = bmesh.new()
    bm.from_mesh(me)
    lock, _ = planes(bm)
    bm.free()
    for p in me.polygons:
        if p.index in lock:
            for i in p.loop_indices:
                normals[i] = p.normal.copy()
    me.normals_split_custom_set(normals)
    return len(lock), len(me.polygons)


objs, cols = {}, {}
for cn, pids in (('thigh_armour', THIGH), ('calf_armour', CALF)):
    for o in bpy.data.collections[cn].all_objects:
        if o.get('part_id') in pids and o.data.name not in {x.data.name for x in objs.values()}:
            objs[o.name] = o
            cols[o.name] = NEIGHBOURS[cn]
assert len(objs) == len(THIGH) + len(CALF), sorted(objs)

for name in ('LG-410-L__001', 'LG-415-L__001'):
    seam_tab(objs[name])

total = [0, 0]
for name, o in sorted(objs.items()):
    b, a, n_dec, n_skin, n_kept = lighten(o.data, cols[name], o['part_id'])
    total[0] += b
    total[1] += a
    finish(o.data)
    strips = refinish(o.data)
    lock = plane_normals(o)
    print('%-16s %6d -> %6d triangles (%d islands decimated, %d touch parts, %d dissolved);'
          ' wear strips %d; planes %d/%d' % (name, b, a, n_dec, n_kept, n_skin, strips, *lock))
print('changed meshes %d -> %d triangles' % tuple(total))

bpy.data.objects.remove(tmp)
bpy.data.meshes.remove(tmpme)
bpy.data.collections.remove(tool)
bpy.data.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
if not os.environ.get('TRI_DRY'):
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'leg-3d02.blend'), compress=True)
    print('saved')
