"""FA-500 actuator fix pass (Opus, 2026-12-22): 06a review r1 fixes 1-6 and 06b fixes 1-5.

Run on actuators.blend (saves it):
  blender --background models/foot-fa02/actuators.blend --python-exit-code 1 \
      -P models/foot-fa02/src/actuator_fix.py
Refuses a scene whose pitch base eye has already moved.

1 Pitch re-pose: base eye (-540, 800, 480) -> (-540, 850, 540) mm, rod eye unchanged at
  (-540, 300, 1000). Rigid rotation about X for the base group, plus the neutral-length
  change (721.39 -> 717.01 mm) along the axis for the rod group. World extras follow.
2 Pitch FA-521 bolts (H-12030 __027/028, W-12 __051/052) turn over: heads outside on the
  bracket land, tapped into the barrel land. Their heads used to sit inside the barrel wall,
  which is what the crescent cut-outs were for.
3 Barrels closed: pitch crescents at z 430/490 refilled flush (wall, z490 sensor land);
  roll/forefoot cap-bolt bores past the bolt tips refilled within the wall (bores broke
  through the 6 mm wall, leaving daylight past each tip).
4 Washer and head rims that sat in a neighbouring wall: a 27 mm spot-face is cut in that
  wall, from the seat plane outward (all three actuators).
5 Finish on all three: FA-518 rod K.Chrome -> K.Steel (satin); FA-526 liners/ball
  K.Bronze/K.Chrome -> K.Steel; FA-530 bronze -> K.Steel; ochre on FA-528/FA-530 -> K.Grey,
  FA-510 label tick -> K.Gap. Internal bronze (nut, gearbox, guide, bearing) stays.
"""
import bpy, bmesh, math, sys
from pathlib import Path
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'models/kit/src'))
from finish import finish

D = bpy.data
bpy.context.preferences.filepaths.save_version = 0
FAMS = {'pitch': 1, 'roll': 2, 'forefoot': 3}
BO, BN, EP = V((-.54, .8, .48)), V((-.54, .85, .54)), V((-.54, .3, 1.0))


def members(fam):
    return [o for o in D.collections[fam + '-actuator'].all_objects if o.type == 'MESH']


def frame(fam):
    b = D.objects['FA-510__%03d' % FAMS[fam]]
    B, E = V(b['base_eye']), V(b['rod_eye'])
    Z = (E - B).normalized()
    X = V(b['pin_axis']).normalized()
    return B, E, Matrix([X, Z.cross(X), Z]).transposed()


def move(o, M):
    """Rigid world move of an object and its world-space extras."""
    assert o.parent is None
    R = M.to_3x3()
    o.matrix_world = M @ o.matrix_world
    for k in ('seat', 'base_eye', 'rod_eye'):
        if k in o:
            o[k] = list(M @ V(o[k]))
    for k in ('withdrawal', 'axis', 'pin_axis'):
        if k in o:
            o[k] = list((R @ V(o[k])).normalized())


# ---------------------------------------------------------------- 1 re-pose
bar = D.objects['FA-510__001']
assert (V(bar['base_eye']) - BO).length < 1e-6, 'pitch already re-posed'
r0, r1 = EP - BO, EP - BN
Mb = Matrix.Translation(BN) @ r0.rotation_difference(r1).to_matrix().to_4x4() @ Matrix.Translation(-BO)
Mr = Matrix.Translation(r1.normalized() * (r1.length - r0.length)) @ Mb
for o in D.collections['pitch-actuator'].all_objects:
    move(o, Mr if o['motion_group'].endswith('rod') else Mb)
bar['base_eye'] = list(BN)
bar['rod_eye'] = list(EP)  # the rod eye stays at the ring; move() carried it with the base group
print('pitch neutral %.2f -> %.2f mm' % (r0.length * 1000, r1.length * 1000))

# ---------------------------------------------------------------- 2 bolts over
B, E, T = frame('pitch')
for zc, (bolt, washer) in ((430, ('H-12030__027', 'W-12__051')), (490, ('H-12030__028', 'W-12__052'))):
    P = B + T @ (V((0, 60.05, zc)) * .001)
    F = Matrix.Translation(P) @ Matrix.Rotation(math.pi, 4, T @ V((1, 0, 0))) @ Matrix.Translation(-P)
    for n in (bolt, washer):
        move(D.objects[n], F)
    # seat the washer on the highest bracket face under its 24 mm footprint
    key = D.objects['FA-521__001']
    kt = BVHTree.FromPolygons([key.matrix_world @ v.co for v in key.data.vertices], [p.vertices for p in key.data.polygons])
    w = D.objects[washer]
    up = T @ V((0, 1, 0))
    c = w.matrix_world.translation
    zs = [v.co.z for v in w.data.vertices]
    face = c - up * (max(zs) - min(zs)) / 2  # washer face toward the barrel
    top = max((hit[0] - face).dot(up) for k in range(24) for r in (.0068, .0095, .0119)
              for hit in [kt.ray_cast(face + up * .05 + T @ V((r * math.cos(k * math.pi / 12), 0, r * math.sin(k * math.pi / 12))), -up, .1)]
              if hit[0] is not None)
    for n in (bolt, washer):
        move(D.objects[n], Matrix.Translation(up * (top + .00005)))
    print('  %s/%s seat raised %.2f mm' % (bolt, washer, top * 1000))


# ---------------------------------------------------------------- mesh helpers
def cyl(r, a, b, n=48):
    """Closed cylinder on local Z from a to b (mm), as a bmesh."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r, radius2=r, depth=b - a)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, (a + b) / 2))
    return bm


def box(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, verts=bm.verts, vec=(x1 - x0, y1 - y0, z1 - z0))
    bmesh.ops.translate(bm, verts=bm.verts, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return bm


def solid(bm, M, name='tool'):
    """bmesh in mm -> temporary object; M maps those mm coordinates to world metres."""
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.transform(M)
    o = D.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def drop(*objs):
    for o in objs:
        me = o.data
        D.objects.remove(o, do_unlink=True)
        if me.users == 0:
            D.meshes.remove(me)


def boolean(host, tool, op):
    """Apply a MANIFOLD boolean of `tool` (object) onto host's mesh in place."""
    m = host.modifiers.new('fix', 'BOOLEAN')
    m.operation, m.solver, m.object = op, 'MANIFOLD', tool
    dg = bpy.context.evaluated_depsgraph_get()
    new = D.meshes.new_from_object(host.evaluated_get(dg))
    host.modifiers.remove(m)
    assert len(new.polygons), (host.name, op)
    bm = bmesh.new()
    bm.from_mesh(new)
    bm.to_mesh(host.data)
    bm.free()
    D.meshes.remove(new)


def combine(a, b, op):
    """a op b for two tool objects; returns a."""
    boolean(a, b, op)
    drop(b)
    return a


def done(me):
    """06a/06b finishing: smooth, 32 deg sharp, kit masks."""
    me.update()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(32))
    finish(me)


def local_matrix(fam, x=0, y=0, z=0, axis='Z'):
    """Actuator-local mm placement (origin at x,y,z, tool Z along local axis) -> world matrix."""
    B, E, T = frame(fam)
    rot = {'Z': Matrix.Identity(3), 'Y': Matrix.Rotation(-math.pi / 2, 3, 'X'), 'X': Matrix.Rotation(math.pi / 2, 3, 'Y')}[axis]
    M = (T @ rot).to_4x4()
    M.translation = B + T @ (V((x, y, z)) * .001)
    return M @ Matrix.Scale(.001, 4)


def tool(bm, fam, x=0, y=0, z=0, axis='Z', name='tool'):
    return solid(bm, local_matrix(fam, x, y, z, axis), name)


# ---------------------------------------------------------------- 3 barrels
touched = set()
# Pitch: the head clearance cut yc(12.35, -100..45) at x58 went through both walls at z430/490.
for zc in (430, 490):
    top = 499.5 if zc == 490 else zc + 13
    wall = tool(cyl(69.98, zc - 13, top, 72), 'pitch')
    if zc == 490:  # the same cut grooved the sensor land box(64,-16,503; 12,50,42) and the groove floor
        wall = combine(wall, tool(box(58, 70, -41, 9, 482, 499.5), 'pitch'), 'UNION')
        wall = combine(wall, tool(cyl(67.95, 499.4, 503, 72), 'pitch'), 'UNION')
    wall = combine(wall, tool(cyl(63.05, zc - 20, top + 8, 72), 'pitch'), 'DIFFERENCE')  # never into the bore
    plug = combine(tool(cyl(12.6, -45, 45, 32), 'pitch', 58, 0, zc, 'Y'), wall, 'INTERSECT')
    if zc == 490:  # keep the sensor screw hole xc(6.25, 51..73) at y -28
        plug = combine(plug, tool(cyl(6.3, 40, 80, 24), 'pitch', 0, -28, 490, 'X'), 'DIFFERENCE')
    boolean(bar, plug, 'UNION')
    drop(plug)
touched.add(bar.data)


def axial_bolts(fam, owners):
    """Cap bolts along the actuator axis: (local xy, tip z, insertion sign)."""
    B, E, T = frame(fam)
    out = []
    for o in members(fam):
        if o['part_id'].startswith('H-') and o.get('owner', '')[:6] in owners:
            ax = T.transposed() @ V(o['axis'])
            if abs(ax.z) < .99:
                continue
            zs = [(T.transposed() @ (o.matrix_world @ v.co - B)).z * 1000 for v in o.data.vertices]
            c = T.transposed() @ (o.matrix_world.translation - B) * 1000
            # the shank runs away from the head: tip is the end nearer the barrel middle
            tip = max(zs) if c.z < 200 else min(zs)
            out.append((c.x, c.y, tip, 1 if c.z < 200 else -1))
    return out


for fam in ('roll', 'forefoot'):
    b = D.objects['FA-510__%03d' % FAMS[fam]]
    for x, y, tip, s in axial_bolts(fam, ('FA-511', 'FA-512')):
        a, c = (tip + .3, tip + 14) if s > 0 else (tip - 14, tip - .3)
        wall = combine(tool(cyl(53.5, a - 1, c + 1, 72), fam), tool(cyl(49.05, a - 5, c + 5, 72), fam), 'DIFFERENCE')
        plug = combine(tool(cyl(6.7, a, c, 24), fam, x, y, 0), wall, 'INTERSECT')
        boolean(b, plug, 'UNION')
        drop(plug)
    touched.add(b.data)


# ---------------------------------------------------------------- 4 spot-faces
def is_hw(o):
    return o['part_id'][:2] in ('H-', 'W-', 'S-')


def trees(objs):
    """BVH plus surface samples (vertices, face centres, edge midpoints) per object."""
    out = {}
    for o in objs:
        M = o.matrix_world
        pts = [M @ v.co for v in o.data.vertices]
        smp = pts + [M @ f.center for f in o.data.polygons] + \
            [(pts[e.vertices[0]] + pts[e.vertices[1]]) / 2 for e in o.data.edges]
        out[o] = (BVHTree.FromPolygons(pts, [p.vertices for p in o.data.polygons]), smp)
    return out


def inside(p, t):
    """Ray parity in two skew directions (both must agree)."""
    votes = 0
    for d in (V((.5773, .5774, .5775)), V((-.6, .3, .7416)).normalized()):
        n, o = 0, p
        for _ in range(64):
            hit = t.ray_cast(o, d)
            if hit[0] is None:
                break
            n += 1
            o = hit[0] + d * 1e-6
        votes += n % 2
    return votes == 2


def depth(p, t):
    if not inside(p, t):
        return 0.
    hit = t.find_nearest(p, .05)
    return hit[3] if hit[0] is not None else .05


def overlaps(fam, limit=.0001):
    objs = members(fam)
    tr = trees(objs)
    parts = [o for o in objs if not is_hw(o)]
    res = []
    for h in objs:
        if not is_hw(h):
            continue
        th, ph = tr[h]
        for p in parts:
            tp, pp = tr[p]
            if not th.overlap(tp):
                continue
            c = sum(ph, V()) / len(ph)
            d = max(max(depth(q, tp) for q in ph),
                    max((depth(q, th) for q in pp if (q - c).length < .03), default=0.))
            if d > limit:
                res.append((h, p, d * 1000))
    return res, tr


def spot_face(fam):
    res, tr = overlaps(fam)
    done_keys = set()
    for h, p, d in res:
        w = h if h['part_id'].startswith('W-') else next(
            (o for o in members(fam) if o['part_id'].startswith('W-') and o.get('seat') and h.get('seat')
             and (V(o['seat']) - V(h['seat'])).length < 1e-4), None)
        if w is None:
            print('  no washer for', h.name, p.name, round(d, 2))
            continue
        M = w.matrix_world
        zs = [v.co.z for v in w.data.vertices]
        z0, z1 = min(zs), max(zs)
        ax = M.to_3x3() @ V((0, 0, 1))
        ax.normalize()
        # the seat side is the washer face nearer its owner (the clamped part)
        owner = tr[D.objects[w['owner']]][0]
        gap = [owner.find_nearest(M @ V((.009, 0, z)), .05)[3] or 1. for z in (z0, z1)]
        seat, out = (z0, 1) if gap[0] <= gap[1] else (z1, -1)
        a, b = sorted((seat, seat + out * .0145))
        key = (p.data.name, tuple(round(c, 5) for c in (p.matrix_world.inverted() @ (M @ V((0, 0, seat))))))
        if key in done_keys:
            continue
        done_keys.add(key)
        cutter = solid(cyl(13.5, a * 1000, b * 1000, 40), M.normalized() @ Matrix.Scale(.001, 4), 'spot')
        boolean(p, cutter, 'DIFFERENCE')
        drop(cutter)
        touched.add(p.data)
        print('  spot-face %s in %s (%s %.2f mm)' % (w.name, p.name, h.name, d))
    return res


for fam in FAMS:
    print(fam, 'overlaps before:', [(h.name, p.name, round(d, 2)) for h, p, d in spot_face(fam)])

# ---------------------------------------------------------------- 5 finish
SWAP = {'FA-518': {'K.Chrome': 'K.Steel'}, 'FA-526': {'K.Bronze': 'K.Steel', 'K.Chrome': 'K.Steel'},
        'FA-530': {'K.Bronze': 'K.Steel', 'K.Ochre': 'K.Grey'}, 'FA-528': {'K.Ochre': 'K.Grey'},
        'FA-510': {'K.Ochre': 'K.Gap'}}


def remap(me, swap):
    names = [m.name for m in me.materials]
    if not any(n in swap for n in names):
        return
    target = [swap.get(n, n) for n in names]
    keep = list(dict.fromkeys(target))
    idx = [keep.index(t) for t in target]
    mi = [0] * len(me.polygons)
    me.polygons.foreach_get('material_index', mi)
    me.materials.clear()  # Blender 5 resets face material indices here, so set them after
    for n in keep:
        me.materials.append(D.materials[n])
    me.polygons.foreach_set('material_index', [idx[i] for i in mi])


seen = set()
for fam in FAMS:
    for o in members(fam):
        swap = SWAP.get(o['part_id'][:6])
        if swap and o.data not in seen:
            seen.add(o.data)
            remap(o.data, swap)
for me in touched:
    done(me)
for fam in FAMS:
    left, _ = overlaps(fam)
    print(fam, 'overlaps after:', [(h.name, p.name, round(d, 2)) for h, p, d in left])
mats = {m.name for fam in FAMS for o in members(fam) for m in o.data.materials
        if o['part_id'][:6] in ('FA-518', 'FA-526', 'FA-528', 'FA-530', 'FA-510')}
print('visible-part materials now', sorted(mats))
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'actuators.blend'), compress=True, relative_remap=False)
print('saved')
