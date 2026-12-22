"""FA-02 ankle mounts: eye pins, keepers and hardware (Opus pass 08b, 2026-12-22).

  blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 \
      -P models/foot-fa02/src/ankle_mounts_hardware.py

Adds to `ankle` > `ankle-hardware` 8 parts (FA-221-B x4, FA-222-B x4) and 44 fasteners seated on
the `holes` records Astra left on FA-220__003..006 and FA-230__001..006 (08b-1, 08b-2). Runs on the
e05897c blend, after src/ankle_hardware.py (08a), and refuses a scene that already has FA-221__003.
One machining change, on FA-220-C: its keeper tap moves to the -axis ear (C's pin is reversed, below).
Every other tap, land and keeper drill is Astra's. Also drops the empty material slots Astra's 08b
booleans left on FA-102, FA-103, FA-200 and FA-220-D (the core and frame exports refused them).

Eye pins FA-221-B: O40 with an integral turned head (r 24 x 6) at the withdrawal end, the shank
4 mm proud of the far ear face. Roll pins (C on FA-220__003, D on FA-220__004) run along the
clevis records' axis (0.843, 0, 0.538); D's head is at +axis as the 08b spec has it, C's at -axis
(at +axis the FA-103 wall leaves C's pin 90 of the 101 mm it needs at neutral pitch). Forefoot
pins (E, F) run along X, head at -X.
The shank vertices sit at r 19.88, inside the clevis bore flats (r 19.96) and 0.34 clear of the
FA-526 bearing bore. The head carries a keeper flat 18.5 from the pin axis on the tap side.
Keepers FA-222-B: FA-222-A's lip design sized for O40, 10 thick on the ear face, edge 0.3 off the
head flat, 4 mm lip over the head, round O13 hole on the O12.4 x 30 tap at r 32, end r 12
(u 44). Narrower than FA-222-A (28 wide at the edge, not 44): the roll base eye housing's M12
screws pass 29 from C's pin axis beside the ear.
Keeper screws: kit H-12030 (M12 x 30) + W-12 on the keeper face. 2.5 washer + 10 keeper leaves
17.5 mm of shank in the 25 mm ear, so the tip stops 6.6 (D), 7.2 (C) or 7.5 (E, F) short of the
inner ear face; the 30 mm drill's 5 mm breakout into the eye gap stays empty. No shorter screw
is needed (H-12030 is the shortest M12 in the kit).
Clevis and stop bolts: kit H-24070 (M24 x 70) + W-24 on the 30 lands (in the stops' O46 wells
where they have them): 36 mm of thread in O24/O26 taps 42..48 deep, tips 6..12 short.
World metres in code, mm in comments. Left foot, +X inner, +Y forward, +Z up.
In each bolt pair the lower id takes the -X hole where the holes differ in X, else the -Y hole.
Washers sit on the land (origin = `seat`, local +Z = `axis`); their bolt shares `seat` and `axis`
and has its origin one washer thickness up the axis.
"""
import ast, bmesh, bpy, math, sys
from math import pi, cos, sin
from pathlib import Path
from mathutils import Matrix, Vector as V

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'models/kit/src'))
from finish import finish

D = bpy.data
O = D.objects
sc = bpy.context.scene
bpy.context.preferences.filepaths.save_version = 0

# Mesh helpers shared with the 08a pass (functions only; that script's body machines the e7a216b blend).
lib = ast.parse((HERE / 'src' / 'ankle_hardware.py').read_text())
lib.body = [n for n in lib.body if isinstance(n, ast.FunctionDef)
            and n.name in ('kmat', 'revolve', 'prism', 'turned', 'mesh', 'boolean', 'solid', 'finished')]
exec(compile(lib, 'ankle_hardware', 'exec'))

if 'FA-221__003' in O:
    sys.exit('FAIL FA-221__003 already exists (refusing to build twice)')
col = D.collections['ankle-hardware']
assert len(col.objects) == 52, len(col.objects)


# ---------------------------------------------------------------- part meshes (local mm)
# Pin frame: local +Z = withdrawal (head end), +Y = toward the keeper tap, origin on the eye centre.
EAR, PROUD, R_PIN, R_HEAD, HEAD, FLAT = 48.5, 4.0, 19.88, 24.0, 6.0, 18.5
TAP_U, THICK = 32.0, 10.0


def m_eye_pin():         # FA-221-B: O40 shank from the tip (-52.5) to the ear face (+48.5), head O48 x 6
    z0, z1, z2 = -EAR - PROUD, EAR, EAR + HEAD
    loop = [(0, z0), (R_PIN - 2, z0), (R_PIN, z0 + 2), (R_PIN, z1), (R_HEAD - .6, z1), (R_HEAD, z1 + .6),
            (R_HEAD, z2 - .6), (R_HEAD - .6, z2), (0, z2)]
    me = mesh(revolve(loop, 32), 'pin')
    return boolean(me, mesh(prism([(-30, FLAT), (30, FLAT), (30, 30), (-30, 30)], z1, z2 + 2), 'flat'), 'DIFFERENCE')


def m_keeper():          # FA-222-B: origin on its tap, mid-thickness (ear face + 5)
    """Edge 0.3 off the head flat (u 18.8), 28 wide there, tapering to 24 at the tap, end r 12 (u 44);
    4 mm lip flush with the outer face over the head (u 13..19.3, 20 wide). Round O13 hole."""
    edge = FLAT + .3 - TAP_U                                     # -13.2 (toward the pin)
    out = [(14, edge), (12, 0)] + [(12 * cos(pi * i / 16), 12 * sin(pi * i / 16)) for i in range(1, 16)] + \
          [(-12, 0), (-14, edge)]
    me = mesh(prism(out, -THICK / 2, THICK / 2, bevel=.8), 'keeper')
    lip = prism([(-10, 13 - TAP_U), (10, 13 - TAP_U), (10, edge + .5), (-10, edge + .5)], 1, THICK / 2, bevel=.4)
    me = boolean(me, mesh(lip, 'lip'), 'UNION')
    return boolean(me, mesh(revolve([(0, -7), (6.5, -7), (6.5, 7), (0, 7)], 24), 'hole'), 'DIFFERENCE')


MESHES = {'FA-221-B': finished(m_eye_pin(), 'FA-221-B', 'K.Steel'),
          'FA-222-B': finished(m_keeper(), 'FA-222-B', 'K.Steel')}
NAMES = {'FA-221-B': 'Roll and forefoot eye pin diameter 40', 'FA-222-B': 'Roll and forefoot eye-pin keeper'}


# ---------------------------------------------------------------- records
def records(o):
    h = list(o['holes'])
    return [(V(h[i:i + 3]), V(h[i + 3:i + 6]), h[i + 6], h[i + 7]) for i in range(0, len(h), 8)]


def pick(o, dia):
    return [r for r in records(o) if abs(r[2] - dia) < 1e-4]


def rec(*holes):
    return [float(c) for p, a, d, depth in holes for c in (*p, *a, d, depth)]


def obj(iid, pid, at, rot, merge, motion, withdrawal, mesh_, name, **extra):
    o = O.new(iid, mesh_)
    col.objects.link(o)
    o.matrix_world = Matrix.Translation(at) @ rot
    ex = dict(instance_id=iid, part_id=pid, part_name=name, finish='gunmetal', armor=False,
              provisional=False, merge_group=merge, motion_group=motion,
              withdrawal=[float(c) for c in withdrawal])
    ex.update(extra)
    for k, v in ex.items():
        o[k] = v
    return o


def frame(z, y):
    z, y = V(z).normalized(), V(y).normalized()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_4x4()


def stack(bolt_id, washer_id, kind, use, seat, axis, rot, owner, merge, motion):
    wid, t = {'H-24070': ('W-24', .004), 'H-12030': ('W-12', .0025)}[kind]
    seat, axis = V(seat), V(axis).normalized()
    common = dict(owner=owner, seat=list(seat), axis=list(axis))
    obj(washer_id, wid, seat, rot, merge, motion, axis, D.meshes[wid], 'M%s washer - %s' % (wid[2:], use), **common)
    obj(bolt_id, kind, seat + axis * t, rot, merge, motion, axis, D.meshes[kind],
        'M%s x %d bolt - %s' % (kind[2:4], int(kind[4:]), use), **common)


# ---------------------------------------------------------------- C's keeper tap to the -axis ear
# Along +axis C's pin set meets the FA-103 wall (X 632) after 90 mm at neutral pitch (it needs 101 to
# leave the near ear), so it could neither go in at D03 (the prop holds the ring level) nor come out.
# Along -axis 165 mm are free to the roll branch FA-606__002 (fitted later, at E03). C's pin is
# reversed: head, keeper and screw on the -axis ear. Astra's +axis tap is plugged (to 0.3 short of
# the inner ear face) and the same O12.4 x 30 tap is drilled at r 32 (+Y) in the -axis ear.
from mathutils.bvhtree import BVHTree
c_clevis = O['FA-220__003']
h = list(c_clevis['holes'])
k = next(i for i in range(0, len(h), 8) if abs(h[i + 6] - .0124) < 1e-6)
old_tap, a = V(h[k:k + 3]), V(h[k + 3:k + 6]).normalized()
eyes = pick(c_clevis, .040)
centre = (eyes[0][0] + eyes[1][0]) / 2
near_face = next(r[0] for r in eyes if (r[1] - a).length < 1e-3)
far_face = next(r[0] for r in eyes if (r[1] + a).length < 1e-3)
up = (old_tap - near_face).normalized()
assert a.dot(V((0.843, 0, 0.538))) > .999 and abs((old_tap - near_face).length - .032) < 2e-4
me = c_clevis.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
W = c_clevis.matrix_world
t = BVHTree.FromPolygons([W @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
c_clevis.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
side = up.cross(a) * .009
inner = min(t.ray_cast(centre + up * .032 + s * side, a, .1)[3] for s in (-1, 1))   # inner face of the +axis ear
assert .023 < inner < .025, inner
plug_len = EAR - (inner * 1000 + .3)
plug = revolve([(0, 0), (6.8, 0), (6.8, plug_len), (0, plug_len)], 24)
plug.transform(Matrix.Translation((centre + a * (inner + .0003) + up * .032) * 1000) @ frame(a, up))
new_tap = far_face + up * .032
cutter = revolve([(0, 0), (6.2, 0), (6.2, 29.8), (6.6, 30.2), (0, 30.2)], 24)
cutter.transform(Matrix.Translation(new_tap * 1000 - (-a) * 30) @ frame(-a, up))


def rework(o, ops, solver='MANIFOLD'):
    """Booleans of mm world meshes onto a part whose origin is not the world origin (08a's edit_object
    assumed one: the die must carry the part's transform). Clears and re-bakes the weighted normals."""
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    inv = o.matrix_world.inverted() @ Matrix.Scale(.001, 4)
    for op, m in ops:
        m.transform(inv)
        die = D.objects.new('die', m)
        sc.collection.objects.link(die)
        die.matrix_world = o.matrix_world
        mod = o.modifiers.new('fix', 'BOOLEAN')
        mod.operation, mod.solver, mod.object = op, solver, die
        new = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.remove(mod)
        D.objects.remove(die, do_unlink=True)
        D.meshes.remove(m)
        bm = bmesh.new()
        bm.from_mesh(new)
        bm.to_mesh(o.data)
        bm.free()
        D.meshes.remove(new)
    for p in o.data.polygons:
        p.use_smooth = True
    finish(o.data)
    m = o.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    m.keep_sharp = True
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=m.name)
    assert solid(o.data), o.name


n_before = len(c_clevis.data.polygons)
rework(c_clevis, [('UNION', mesh(plug, 'plug')), ('DIFFERENCE', mesh(cutter, 'tap'))], 'MANIFOLD')
me = c_clevis.data
t = BVHTree.FromPolygons([W @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
assert t.ray_cast(new_tap - a * .005, a, .04)[0] is None or t.ray_cast(new_tap - a * .005, a, .04)[3] > .029
assert abs(t.ray_cast(old_tap + a * .005, -a, .04)[3] - .005) < 1e-4
h[k:k + 8] = [*new_tap, *(-a), .0124, .030]
c_clevis['holes'] = h
print('FA-220-C keeper tap moved to the -axis ear at', tuple(round(c * 1000, 1) for c in new_tap),
      '(+axis tap plugged, inner ear face %.1f from the eye)' % (inner * 1000))

# ---------------------------------------------------------------- eye pins, keepers, keeper screws
PIN_USE = 'Actuator attachment pin keepers'
SCREWS = {'003': (39, 87), '004': (40, 88), '005': (49, 121), '006': (50, 122)}
for n, (sid, wid) in SCREWS.items():
    clevis = O['FA-220__' + n]
    merge, motion = clevis['merge_group'], clevis['motion_group']
    (tap, axis, _, depth), = pick(clevis, .0124)
    eyes = pick(clevis, .040)
    assert len(eyes) == 2 and abs(depth - .030) < 1e-6
    face = next(r[0] for r in eyes if (r[1] - axis).length < 1e-3)
    centre = (eyes[0][0] + eyes[1][0]) / 2
    assert abs((face - centre).length - EAR / 1000) < 2e-4 and abs((tap - face).length - TAP_U / 1000) < 2e-4
    rot = frame(axis, tap - face)
    obj('FA-221__' + n, 'FA-221-B', centre, rot, merge, motion, axis, MESHES['FA-221-B'], NAMES['FA-221-B'])
    obj('FA-222__' + n, 'FA-222-B', tap + axis * THICK / 2000, rot, merge, motion, axis, MESHES['FA-222-B'],
        NAMES['FA-222-B'], holes=rec((tap + axis * THICK / 1000, axis, .013, THICK / 1000)))
    stack('H-12030__%03d' % sid, 'W-12__%03d' % wid, 'H-12030', PIN_USE, tap + axis * THICK / 1000, axis, rot,
          'FA-222__' + n, merge, motion)
    print('FA-221__%s eye %s axis %s, keeper toward %s' % (
        n, tuple(round(c * 1000, 1) for c in centre), tuple(round(c, 3) for c in axis),
        tuple(round(c, 3) for c in (tap - face).normalized())))

# ---------------------------------------------------------------- clevis and stop bolts
BOLTS = {'FA-220__003': (17, 27), 'FA-220__005': (21, 31), 'FA-220__006': (23, 33),
         'FA-230__001': (1, 11), 'FA-230__002': (3, 13), 'FA-230__003': (5, 15), 'FA-230__004': (7, 17),
         'FA-230__005': (9, 19), 'FA-230__006': (11, 21)}
UP = {(0, 0, 1): Matrix.Identity(4), (0, 0, -1): Matrix.Rotation(pi, 4, 'X')}
for owner, (b0, w0) in BOLTS.items():
    m = O[owner]
    holes = pick(m, .026)
    assert len(holes) == 2 and all(abs(h[3] - .030) < 1e-6 for h in holes), owner
    by_x = abs(holes[0][0].x - holes[1][0].x) > .001
    holes.sort(key=lambda h: h[0].x if by_x else h[0].y)
    use = 'Actuator clevis mounts' if owner.startswith('FA-220') else 'Mechanical stops'
    for k, (p, a, _, _) in enumerate(holes):
        rot = UP[tuple(int(round(c)) for c in a)]
        stack('H-24070__%03d' % (b0 + k), 'W-24__%03d' % (w0 + k), 'H-24070', use, p, a, rot,
              owner, m['merge_group'], m['motion_group'])

# Astra's 08b booleans left an empty second material slot (no faces on it) on FA-102, FA-103, FA-200
# and FA-220-D, which blender_export refuses as a non-kit material. Drop empty slots past the last used.
for o in [o for c in ('ankle-core', 'ankle-mounts', 'foot_frame') for o in D.collections[c].all_objects
          if o.type == 'MESH']:
    used = max((p.material_index for p in o.data.polygons), default=0)
    while len(o.data.materials) > used + 1 and o.data.materials[-1] is None:
        o.data.materials.pop(index=len(o.data.materials) - 1)
        print('dropped an empty material slot on', o.name)

objs = list(col.objects)
parts = [o for o in objs if 'seat' not in o]
print('ankle-hardware: %d parts, %d fasteners' % (len(parts), len(objs) - len(parts)))
assert len(parts) == 28 and len(objs) == 104
D.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'foot-fa02.blend'), compress=True, relative_remap=False)
print('saved')
