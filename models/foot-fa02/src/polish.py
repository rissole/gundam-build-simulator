"""FA-02 armour polish after independent review r3 (2026-12-21), items 1-6.

Run on the 09Lc scene (git 9b4983d; a copy is kept in work/polish/09Lc.blend):
  blender --background models/foot-fa02/work/polish/09Lc.blend --python-exit-code 1 \
      -P models/foot-fa02/src/polish.py
Saves models/foot-fa02/foot-fa02.blend. Forming in mm, as in shell_fixes.py.

1 Plate fender: the 72 mm relief for the FA-100 rail heads (|X| 706.5-715, Y 1083-1117,
  Z 634-644) becomes an inside pocket. Outer skin |X| 720-730 restored; 5 mm to the heads.
2/6 Edge wear (COLOR_0 R, B follows): wear only on narrow strips that run along a real
  convex edge, at most R .62 and broken up by a fixed 3D noise, so chips are sparse
  clusters. Slivers lying in a flat face (the heel's diagonal streak) get the base .08
  and their face's median cavity and grime, so nothing streaks along them.
3 Normals: weighted normals with sharp edges at 26 deg, then every face >= 8 mm wide (and
  anything coplanar with one) gets its own face normal. Set last, after finish().
4 Guard front apex clipped to the tabled Y950 on both guards. The toe ridge is left.
5 FA-404-L outer guard: one kit Vent (270 x 135, 18 clip) at Y500 Z880 in a 1.5 mm
  broken opening; bezel, plenum and three deflectors join the guard mesh.
"""
import ast, sys, math, bpy, bmesh
from mathutils import Vector, Matrix
from pathlib import Path
dest = Path(__file__).resolve().parents[1]
root = dest.parents[1]
sys.path.insert(0, str(root / 'models/kit/src'))
from finish import finish
bpy.context.preferences.filepaths.save_version = 0
shells = bpy.data.collections['shells']
assert bpy.data.objects['FA-403-L__001'].dimensions.y > 1.70, 'not the 09Lc baseline: guard apex already clipped'
temp = bpy.data.collections.new('09Ld tooling')
bpy.context.scene.collection.children.link(temp)
bmats = ('Ivory', 'Frame', 'Rubber', 'Gap', 'Ochre', 'Red', 'Steel', 'Grey')
mats = {s: bpy.data.materials['K.' + s] for s in bmats}
for source, names in [('soles_shells', 'activate apply cleanup raw loft cham plane prism block boolean add join'),
                      ('shell_fixes', 'edit close span')]:
    path = dest / 'src' / (source + '.py')
    lib = ast.parse(path.read_text())
    lib.body = [n for n in lib.body if isinstance(n, ast.FunctionDef) and n.name in names.split()]
    exec(compile(lib, str(path), 'exec'))

ARMOUR = ('FA-400', 'FA-401-L', 'FA-402', 'FA-403-L', 'FA-404-L')

# 1. Plate fender: restore the outer 10 mm of skin over the full-thickness relief,
# following the skirt hem (section() in shell_fixes: 730 face, 724/256 hem chamfer).
o = edit('FA-401-L')
for s in (-1, 1):
    skin = [(720, 256), (724, 256), (730, 262), (730, 664), (720, 664)]
    add(o, loft([[(s * x, y, z) for x, z in skin] for y in (1063, 1137)], 'Ivory'))
close(o)

# 4 and 5. Guards: clip the apex at Y950; vent on the outer guard only.
known = {k: {d.name for d in getattr(bpy.data, k)} for k in ('materials', 'images', 'meshes')}
with bpy.data.libraries.load(str(root / 'models/kit/kit.blend')) as (src, to):
    to.collections = ['Vent']
vent = to.collections[0]
for s, pid in [(1, 'FA-403-L'), (-1, 'FA-404-L')]:
    o = edit(pid)
    boolean(o, block(*span(s, 600, 800), 950, 1200, 400, 1800, 'Ivory'))
    if s < 0:
        cy, cz = 500, 880

        def outline(depth, grow):
            return [(s * depth, cy + s * u, cz + v)
                    for u, v in cham(-135 - grow, 135 + grow, -67.5 - grow, 67.5 + grow, 18 + .586 * grow)]
        # 0.3 mm running clearance round the bezel, 1.5 mm break on the mouth.
        boolean(o, loft([outline(733, 4.8), outline(728.5, .3), outline(700, .3)], 'Ivory'))
        for piece in list(vent.all_objects):  # join() removes objects: iterate a copy
            m = piece.matrix_basis  # unlinked: matrix_world is not evaluated
            pts = []
            for v in piece.data.vertices:
                x, y, z = (m @ v.co) * 1000
                pts.append((s * (730 + z), cy + s * x, cz + y))
            t = raw(pts, [tuple(p.vertices) for p in piece.data.polygons], piece.data.materials[0].name[2:].split('.')[0])
            join(o, t)
    close(o)
for piece in list(vent.all_objects):
    bpy.data.objects.remove(piece, do_unlink=True)
bpy.data.collections.remove(vent)
bpy.data.collections.remove(temp)
# The kit's asset-marked copies (K.*.001, its packed surface image) survive a purge.
for k, names in known.items():
    for d in [d for d in getattr(bpy.data, k) if d.name not in names]:
        getattr(bpy.data, k).remove(d)

# 2 and 6. Lighter, broken-up edge wear.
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
    """0..1, about half the edge length 0: knocks come in clusters, not stitched rows."""
    n = .65 * _noise(p, .16) + .35 * _noise(p, .045)
    return min(1., max(0., (n - .46) / .2))


def planes(bm, lock_width=.008):
    """Faces >= 8 mm wide (or axis-aligned) are planes; narrower faces lying in one
    (boolean slivers, < 0.5 deg off) join it. Returns (planes, slivers) as face indices."""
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
            # A sliver spanning a flat face would carry corner cavity along its length.
            g = sorted(l[col][1] for l in f.loops)[len(f.loops) // 2]
            b = sorted(l[col][2] for l in f.loops)[len(f.loops) // 2]
            for l in f.loops:
                l[col] = (BASE, g, b, 1.)
    bm.to_mesh(me)
    bm.free()
    me.update()
    return strips


# 3. Face normals on every plane of the touched shells.
def plane_normals(o, sharp=26, lock_width=.008):
    me = o.data
    activate(o)
    bpy.ops.mesh.customdata_custom_splitnormals_clear()
    o.select_set(False)
    me.set_sharp_from_angle(angle=math.radians(sharp))
    for p in me.polygons:
        p.use_smooth = True
    m = o.modifiers.new('Plane normals', 'WEIGHTED_NORMAL')
    m.mode = 'FACE_AREA'
    m.keep_sharp = True
    m.weight = 100
    apply(o, m)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    lock, _ = planes(bm, lock_width)
    bm.free()
    normals = [v.vector.copy() for v in me.corner_normals]
    for p in me.polygons:
        if p.index in lock:
            for i in p.loop_indices:
                normals[i] = p.normal.copy()
    me.normals_split_custom_set(normals)
    return len(lock), len(me.polygons)


for pid in ARMOUR:
    o = bpy.data.objects[pid + '__001']
    finish(o.data)
    print(pid, 'wear strips', refinish(o.data))
    print(pid, 'locked planes / faces', *plane_normals(o))
bpy.data.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest / 'foot-fa02.blend'), compress=True, relative_remap=False)
print('saved')
