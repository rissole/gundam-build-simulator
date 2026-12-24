"""Pitch connector re-clock (Opus, 2026-12-22): 07c review r1 fix 1, actuator side.

Run on actuators.blend (saves it):
  blender --background models/foot-fa02/actuators.blend --python-exit-code 1 \
      -P models/foot-fa02/src/pitch_plug_fix.py
Refuses a scene already re-clocked (FA-530__001 carries clock_deg).

The pitch socket FA-530, sensor 1 FA-528__001 (with its screw) and their barrel lands turn
CLOCK = -25 deg about the barrel axis (+x inner toward -y, the inner-lower side), so the
socket face moves from (-446, 708, 659) to about (-455, 683, 628) mm at neutral and the
plug stays under the plate edge. Sensor 2 stays; its lead now leaves the socket on a gentle
twist (r 76, -25 -> 0 deg over z 216-300 from the base eye) with its first clamp and tray
clip turned to match. Barrel FA-510: old land/boss protrusions removed, holes refilled,
the groove under the old land restored, new land/boss and holes cut, bore re-cut.
Writes FA-530__001['socket_face'] / ['socket_axis'] (world, metres) for wiring_fix.py.
"""
import ast, bpy, bmesh, math, sys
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
lib = ast.parse((HERE / 'src/actuator_fix.py').read_text())
lib.body = [n for n in lib.body if isinstance(n, ast.FunctionDef) and n.name in
            'members frame move cyl box solid drop boolean combine done is_hw trees inside depth overlaps'.split()]
exec(compile(lib, 'actuator_fix', 'exec'))

CLOCK = math.radians(-25)
plug = D.objects['FA-530__001']
assert 'clock_deg' not in plug, 'already re-clocked'
B, E, T = frame('pitch')
L2W = Matrix.Translation(B) @ T.to_4x4() @ Matrix.Scale(.001, 4)   # actuator-local mm -> world m
W2L = L2W.inverted()
Rz = lambda a: Matrix.Rotation(a, 4, 'Z')


def tool(bm, M=Matrix.Identity(4), name='tool'):
    """bmesh in actuator-local mm, placed by local matrix M."""
    return solid(bm, L2W @ M, name)


def xcyl(r, a, b, y0, z0, n=24):
    """Cylinder along local x from a to b through (y0, z0)."""
    return cyl(r, a, b, n), Matrix.Translation((0, y0, z0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')


def ztool(r, a, b, n=72):
    return tool(cyl(r, a, b, n))


# ---------------------------------------------------------------- objects turn
spin = L2W @ Rz(CLOCK) @ W2L
turned = [plug, D.objects['FA-528__001']] + [o for o in members('pitch') if o.get('owner') == 'FA-528__001']
for o in turned:
    move(o, spin)
print('turned', [o.name for o in turned])

# ---------------------------------------------------------------- sensor 2 lead
s2 = D.objects['FA-528__002']
me = s2.data
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
M = W2L @ s2.matrix_world          # mesh -> local mm
Mi = M.inverted()
seen, comps = set(), []
for f in bm.faces:
    if f.index in seen:
        continue
    stack, faces = [f], []
    seen.add(f.index)
    while stack:
        g = stack.pop()
        faces.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen:
                    seen.add(h.index)
                    stack.append(h)
    verts = {v for g in faces for v in g.verts}
    zs = [(M @ v.co).z for v in verts]
    comps.append((faces, verts, min(zs), max(zs)))


def twist(z):
    """Lead clock angle at station z: CLOCK at the socket, 0 from z 300."""
    t = min(1., max(0., (z - 216) / 84))
    return CLOCK * (1 - t * t * (3 - 2 * t))


wire = next(c for c in comps if c[2] < 209 and c[3] > 480)
rubber = wire[0][0].material_index
for faces, verts, z0, z1 in comps:
    if z1 < 260:  # first clamp (208-216) and tray clip (243-249)
        a = twist((z0 + z1) / 2) if z0 > 230 else CLOCK
        R = Mi @ Rz(a) @ M
        for v in verts:
            v.co = R @ v.co
bmesh.ops.delete(bm, geom=list(wire[0]), context='FACES')
# new lead: r 76, radius 3.7, 14 sides, twisting from the socket to the tray
pts = []
z = 208.2
while z < 485.3:
    a = twist(z)
    pts.append(V((76 * math.cos(a), 76 * math.sin(a), z)))
    z += 4 if z < 304 else 40
pts.append(V((76, 0, 485.3)))
ring = []
u = V((1, 0, 0))
for j, p in enumerate(pts):
    t = ((p - pts[j - 1]).normalized() if j else V()) + ((pts[j + 1] - p).normalized() if j + 1 < len(pts) else V())
    t.normalize()
    h = t.cross(u).normalized()
    u = h.cross(t).normalized()
    ring.append([bm.verts.new(Mi @ (p + 3.7 * (u * math.cos(k * math.pi / 7) + h * math.sin(k * math.pi / 7)))) for k in range(14)])
new = [bm.faces.new((ring[0][::-1])), bm.faces.new(ring[-1])]
for a_, b_ in zip(ring, ring[1:]):
    for k in range(14):
        new.append(bm.faces.new((a_[k], a_[(k + 1) % 14], b_[(k + 1) % 14], b_[k])))
for f in new:
    f.material_index = rubber
bmesh.ops.recalc_face_normals(bm, faces=new)
bm.to_mesh(me)
bm.free()
done(me)

# ---------------------------------------------------------------- barrel FA-510
bar = D.objects['FA-510__001']
OLD = {'land': (57.5, 80, -41.5, 9.5, 89.5, 132.5), 'boss': (59.5, 80, -20.5, 20.5, 162.5, 207.5)}
for key, (x0, x1, y0, y1, z0, z1) in OLD.items():
    # 1 strip the old protrusion outside the barrel skin
    cut = combine(tool(box(x0, x1, y0, y1, z0, z1)), ztool(69.98, z0 - 5, z1 + 5), 'DIFFERENCE')
    if key == 'land':  # restore the 127-130 groove (down to the gap ring top) under the old land
        groove = combine(ztool(75, 127, 130), ztool(67.96, 120, 137), 'DIFFERENCE')
        cut = combine(cut, combine(groove, tool(box(x0, x1, y0, y1, 120, 137)), 'INTERSECT'), 'UNION')
    boolean(bar, cut, 'DIFFERENCE')
    drop(cut)
# 2 refill the old holes inside the skin
h1 = combine(tool(*xcyl(6.35, 48, 76, -28, 98)), ztool(69.98, 85, 112), 'INTERSECT')
h2 = combine(tool(*xcyl(13.3, 50, 76, 0, 185)), combine(ztool(69.98, 160, 210), ztool(63.05, 150, 220), 'DIFFERENCE'), 'INTERSECT')
for h in (h1, h2):
    boolean(bar, h, 'UNION')
    drop(h)
# 3 new land and boss at the new clock, holes, bore re-cut
R = Rz(CLOCK)
for b_ in (tool(box(58, 70, -41, 9, 90, 132), R), tool(box(60, 72, -20, 20, 163, 207), R)):
    boolean(bar, b_, 'UNION')
    drop(b_)
for bm_, Mx in (xcyl(6.25, 51, 73, -28, 98), xcyl(13.2, 52, 74, 0, 185)):
    c = tool(bm_, R @ Mx)
    boolean(bar, c, 'DIFFERENCE')
    drop(c)
for a, b_ in ((110, 135), (158, 212)):
    c = ztool(63, a, b_)
    boolean(bar, c, 'DIFFERENCE')
    drop(c)
bm = bmesh.new()  # the boolean leaves a back-to-back duplicate face pair (a zero-volume pillow): drop both
bm.from_mesh(bar.data)
groups = {}
for f in bm.faces:
    groups.setdefault(frozenset(v.index for v in f.verts), []).append(f)
pillow = [f for g in groups.values() if len(g) > 1 for f in g]
bmesh.ops.delete(bm, geom=pillow, context='FACES')
bm.to_mesh(bar.data)
bm.free()
print('barrel duplicate faces removed:', len(pillow), 'validate still fixing:', bar.data.validate())
done(bar.data)

# ---------------------------------------------------------------- face materials
# actuator_fix.remap (fix pass) cleared the material slots after setting the face indices; Blender 5
# resets them on clear, so 15 actuator meshes came out all on slot 0. Restore each face's material
# from the 06b scene (git 4b77564, only in the pre-2026-12-24 backup bundle) by nearest face in mesh space (normal-matched within 1 mm), with
# the fix pass's swaps; faces the fix pass or this script added take their nearest original face.
import subprocess, tempfile
from mathutils.bvhtree import BVHTree as _BVH
SWAP = {'FA-518': {'K.Chrome': 'K.Steel'}, 'FA-526': {'K.Bronze': 'K.Steel', 'K.Chrome': 'K.Steel'},
        'FA-530': {'K.Bronze': 'K.Steel', 'K.Ochre': 'K.Grey'}, 'FA-528': {'K.Ochre': 'K.Grey'},
        'FA-510': {'K.Ochre': 'K.Gap'}}
tmp = Path(tempfile.mkdtemp()) / 'act-06b.blend'
tmp.write_bytes(subprocess.run(['git', '-C', str(ROOT), 'show', '4b77564:models/foot-fa02/actuators.blend'],
                               check=True, capture_output=True).stdout)
owners = {}
for o in D.objects:
    if o.type == 'MESH' and o.get('part_id', '')[:6] in SWAP and len(o.data.materials) > 1:
        owners.setdefault(o.data, o)
want = sorted({o.name for o in owners.values()})
with D.libraries.load(str(tmp)) as (src, dst):
    dst.objects = list(want)
orig = dict(zip(want, dst.objects))   # appended copies come in renamed (.001), as do their materials
base = lambda n: n if n.count('.') == 1 else n[:n.rfind('.')]
restored = 0
for me, o in owners.items():
    om = orig[o.name].data
    tree = _BVH.FromPolygons([v.co for v in om.vertices], [p.vertices for p in om.polygons])
    swap = SWAP[o['part_id'][:6]]
    names = [m.name for m in me.materials]
    idx = []
    for p in me.polygons:
        c, n = p.center, p.normal
        near = tree.find_nearest_range(c, .001) or [tree.find_nearest(c)]
        best = max(near, key=lambda h: h[1].dot(n) - h[3] * 100)
        name = base(om.materials[om.polygons[best[2]].material_index].name)
        name = swap.get(name, name)
        if name not in names:
            me.materials.append(D.materials[name])
            names.append(name)
        idx.append(names.index(name))
    me.polygons.foreach_set('material_index', idx)
    restored += 1
for ob in dst.objects:
    m_ = ob.data
    D.objects.remove(ob, do_unlink=True)
    D.meshes.remove(m_)
for ma in [m for m in D.materials if m.name.count('.') > 1 and m.users - m.use_fake_user == 0]:
    D.materials.remove(ma)   # the 06b copies of the kit materials (fake users)
print('face materials restored on', restored, 'meshes')

face = L2W @ (R @ V((94, 0, 185)))
axis = (T @ (R.to_3x3() @ V((1, 0, 0)))).normalized()
plug['clock_deg'] = -25.0
plug['socket_face'] = list(face)
plug['socket_axis'] = list(axis)
print('socket face (mm)', tuple(round(c * 1000, 1) for c in face), 'axis', tuple(round(c, 3) for c in axis))
left, _ = overlaps('pitch')
print('pitch overlaps after:', [(h.name, p.name, round(d, 2)) for h, p, d in left])
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'actuators.blend'), compress=True, relative_remap=False)
print('saved')
