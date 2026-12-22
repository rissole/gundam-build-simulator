"""FA-103-L cuts for the hanging FA-220-A pitch cradle clevis (Opus, 2026-12-22).

  blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 \
      -P models/foot-fa02/src/cradle_cuts.py [-- --check]

Build (default) cuts the cradle, refinishes it, saves the blend, then runs the checks.
It refuses a scene whose cross member is already cut. --check only measures (never saves)
and fails on an uncut scene. World mm, left foot, +X inner, +Y forward, +Z up.

User decision 2026-12-22: FA-220-A hangs under the cradle pad (seat Z610 facing down,
centre (-540, 940), taps X -595/-485, key slot X -555..-525) and bolts upward. As built
(frame_fix.py) the front cross member (X -640..-230, Y 915-990, Z 540-650) filled the
space under the pad and the pitch eye pin (Y850, Z540, along X) could not leave either way.

1 Cross member cut below the seat plane Z610 from the longeron face X -627 to the pad's
  inner edge X -440, through its full depth Y 915-990. The stub haunches at 45 deg back
  to full depth at X -370 (underside Z540), and the cut edges on its front and back faces
  carry 3 mm chamfers. The seat is open below over X -627..-440, Y 890-990, and the two
  Ø26 taps go through the pad (Z610-650) with 2 mm entry chamfers at the seat.
2 Key slot (Z610-624 in the pad) opened from Y909 to the pad's rear edge Y890, with a
  3 mm lead-in at the mouth: A's key slides in along +Y to the closed end at Y971.
3 Ø76 pin-access bore through the longeron (X -682..-627) on the pitch eye pin axis
  (Y850, Z540), 3 mm chamfers both faces. An in-plane lug r72 (not proud of either face,
  so the 20 mm pin-head gap inboard and the shell gaps outboard stay as they were) puts
  34 mm of steel under the bore instead of 22.
Finish: faces smooth, kit finish(), then polish.py's sparse wear (refinish).
"""
import ast, bpy, bmesh, math, sys
from math import pi, cos, sin
from pathlib import Path
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'models/kit/src'))
from finish import finish

D = bpy.data
sc = bpy.context.scene
bpy.context.preferences.filepaths.save_version = 0
CHECK = '--check' in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
cradle = D.objects['FA-103__001']
SEAT, TAPS, EYE = 610, (-595, -485), V((-540, 850, 540))

for source, names in [('soles_shells', 'activate apply'), ('polish', '_hash _noise scatter planes refinish plane_normals')]:
    lib = ast.parse((HERE / 'src' / (source + '.py')).read_text())
    lib.body = [n for n in lib.body if (isinstance(n, ast.FunctionDef) and n.name in names.split())
                or (source == 'polish' and isinstance(n, ast.Assign) and 'EDGE_MIN' in ast.unparse(n))]
    exec(compile(lib, source, 'exec'))


def bvh(o):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    W = o.matrix_world
    t = BVHTree.FromPolygons([W @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    return t


def cast(trees, p, d, far=1500):
    """First hit (mm, object name) from mm point p along d, over a {name: BVHTree} dict."""
    best = (far, None)
    for name, t in trees.items():
        h = t.ray_cast(V(p) / 1000, V(d).normalized(), far / 1000)
        if h[0] is not None and h[3] * 1000 < best[0]:
            best = (h[3] * 1000, name)
    return best


def uncut():
    """The cross member is still solid under the seat centre."""
    return cast({'cradle': bvh(cradle)}, (-540, 960, 600), (0, 0, -1), 80)[1] is not None


# ---------------------------------------------------------------- stock (mm, world)
def mesh(verts, faces, e=0):
    m = D.meshes.new('cutter')
    m.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if e:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=e, segments=1, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(m)
    bm.free()
    m.update()
    return m


def loft(rings, e=0):
    """Closed solid through equal-count planar rings (capped ends)."""
    n = len(rings[0])
    vs = [p for r in rings for p in r]
    fs = [list(range(n)), list(range(len(vs) - n, len(vs)))]
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n
        fs += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    return mesh(vs, fs, e)


def ring_x(x, r, n=48):  # circle about the pin axis (Y850, Z540) in the plane X = x
    return [(x, EYE.y + r * cos(2 * pi * i / n), EYE.z + r * sin(2 * pi * i / n)) for i in range(n)]


def ring_z(x, y, z, r, n=24):  # same phase as frame_fix's z() taps
    return [(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z) for i in range(n)]


def edit_object(o, ops):
    """Boolean (operation, mm stock in world coords) onto an object's mesh in place (frame_fix)."""
    inv = o.matrix_world.inverted() @ Matrix.Scale(.001, 4)
    for op, m in ops:
        m.transform(inv)
        tmp = D.objects.new('die', m)
        sc.collection.objects.link(tmp)
        mod = o.modifiers.new('fix', 'BOOLEAN')
        mod.operation, mod.solver, mod.object = op, 'MANIFOLD', tmp
        for other in [x for x in o.modifiers if x != mod]:  # the cradle's WEIGHTED_NORMAL stays live
            other.show_viewport = False
        new = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        for other in o.modifiers:
            other.show_viewport = True
        o.modifiers.remove(mod)
        D.objects.remove(tmp, do_unlink=True)
        D.meshes.remove(m)
        assert len(new.polygons) > 0, op
        bm = bmesh.new()
        bm.from_mesh(new)
        bm.to_mesh(o.data)
        bm.free()
        D.meshes.remove(new)
    o.data.update()


def cuts():
    # 1 cross member: XZ profile, taper x + z = 170 (45 deg from (-440, 610) to (-370, 540));
    #   at the Y915/Y990 faces the taper steps 3 mm into the stub (chamfers on those edges).
    k = 3 * math.sqrt(2)

    def prof(y, d):
        return [(-627, y, 530), (-360 + d, y, 530), (-440 + d, y, SEAT), (-627, y, SEAT)]
    member = loft([prof(905, k), prof(915, k), prof(918, 0), prof(987, 0), prof(990, k), prof(1000, k)])

    # 2 key slot Z600..624 (pad from Z610), mouth at the pad's rear edge Y890, 3 mm lead-in.
    def slot(y, w, h):
        return [(-540 - w, y, 600), (-540 + w, y, 600), (-540 + w, y, 624 + h), (-540 - w, y, 624 + h)]
    key = loft([slot(880, 18, 3), slot(890, 18, 3), slot(893, 15, 0), slot(960, 15, 0)])

    # 3 pin-access bore r38 with 3 mm chamfers (cones meet the bore at X -679 / -630),
    #   after an in-plane lug r72 flush with both longeron faces.
    lug = loft([ring_x(-682, 72), ring_x(-627, 72)], e=3)
    bore = loft([ring_x(-700, 38), ring_x(-610, 38)])
    cham_out = loft([ring_x(-690, 49), ring_x(-676, 35)])
    cham_in = loft([ring_x(-633, 35), ring_x(-620, 48)])
    # taps: 45 deg entry chamfers r = 13 + (612 - z), 2 mm at the seat
    taps = [loft([ring_z(x, 940, 600, 25), ring_z(x, 940, 614, 11)]) for x in TAPS]
    return [('UNION', lug), ('DIFFERENCE', bore), ('DIFFERENCE', cham_out), ('DIFFERENCE', cham_in),
            ('DIFFERENCE', member), ('DIFFERENCE', key)] + [('DIFFERENCE', t) for t in taps]


# ---------------------------------------------------------------- checks
def check():
    fails = []

    def need(label, ok, text):
        print('%-52s %s %s' % (label, text, 'ok' if ok else 'FAIL'))
        if not ok:
            fails.append(label)
    statics = [o for c in ('rear-frame', 'rear-fittings', 'forefoot-frame', 'junction-box', 'harnesses')
               for o in D.collections[c].all_objects if o.type == 'MESH']
    shells = [o for o in D.collections['shells'].all_objects if o.type == 'MESH']
    T = {o.name: bvh(o) for o in statics + shells}
    frame = {n: t for n, t in T.items() if n in {o.name for o in statics}}
    cr = {'FA-103__001': T['FA-103__001']}
    print('cradle verts %d, non-manifold edges %d' % (len(cradle.data.vertices),
          sum(1 for e in bmesh_edges(cradle) if not e)))

    # under the seat: drop from Z609.5 over the open seat, nothing of the cradle below
    drops = []
    for x in list(range(-624, -441, 8)) + [-443]:
        for y in list(range(893, 988, 8)) + [987]:
            d, n = cast(T, (x, y, SEAT - .5), (0, 0, -1), 600)
            drops.append((d + .5, n, x, y))
    hit_cradle = [r for r in drops if r[1] == 'FA-103__001']
    lo = min(drops)
    need('seat X -624..-443 Y 893..987 open below', not hit_cradle and lo[0] > 150,
         'min drop %.1f to %s at (%d, %d); rail top Z440 = 170 over X <= -470' % (lo[0], lo[1], lo[2], lo[3]))
    for z in (600, 570, 545):
        hx = [cast(T, (-540, 940, z), d, 400) for d in ((-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0))]
        print('  clear from (-540, 940, %d): -X %.0f %s | +X %.0f %s | -Y %.0f %s | +Y %.0f %s'
              % (z, *[v for h in hx for v in (h[0], h[1] or 'open')]))
    # taps through the pad, bolt approach from the rail top
    for x in TAPS:
        up = cast(cr, (x, 940, 600), (0, 0, 1), 80)[1]
        down = cast(cr, (x, 940, 660), (0, 0, -1), 80)[1]
        app = cast(T, (x, 940, 440.5), (0, 0, 1), 400)
        need('tap X %d through, open from Z440' % x, up is None and down is None and app[0] > 200,
             'first hit above the rail %.1f mm (%s)' % (app[0], app[1]))
    # key slot open from the mouth Y890 to its end
    for x in (-553, -540, -527):
        d, n = cast(cr, (x, 875, 617), (0, 1, 0), 200)
        need('key slot open +Y at X %d' % x, n is not None and 875 + d > 965, 'closed end at Y %.1f' % (875 + d))
    # pin-access bore: rays -X from inboard of the longeron, on and off the axis
    worst = 1e9
    for r in (0, 25, 35, 37):
        for i in range(16):
            t = 2 * pi * i / 16
            p = (-610, EYE.y + r * cos(t), EYE.z + r * sin(t))
            d, n = cast(cr, p, (-1, 0, 0), 300)
            if n:
                worst = min(worst, r)
    need('pin bore clear to r37 through the longeron', worst > 37, 'Ø76, 3 mm chamfers')
    on = cast(T, (-620, EYE.y, EYE.z), (-1, 0, 0), 1500)
    off = cast(frame, (-620, EYE.y, EYE.z), (-1, 0, 0), 1500)
    inb = cast(T, tuple(EYE), (1, 0, 0), 1500)
    ring = min(cast(T, (-620, EYE.y + 35 * cos(2 * pi * i / 8), EYE.z + 35 * sin(2 * pi * i / 8)), (-1, 0, 0), 1500)[0]
               for i in range(8))
    print('  pin axis -X from X -620: armour on %.0f mm to %s (X %.0f); r35 ring %.0f; armour off %s'
          % (on[0], on[1], -620 - on[0], ring, 'open 1500 mm' if off[1] is None else '%.0f to %s' % off))
    print('  pin axis +X from the eye: %.0f mm to %s (X %.0f)' % (inb[0], inb[1], -540 + inb[0]))
    need('pin axis -X open with armour off', off[1] is None, '')
    # lug: steel under the bore, gap to the rail top
    lug = cast(cr, (-655, EYE.y, 400), (0, 0, 1), 200)[0] + 400
    rail = cast(T, (-629, EYE.y, lug - .5), (0, 0, -1), 200)
    need('steel under the bore', 502 - lug >= 30, 'lug underside Z %.1f, ligament %.1f (was 22)' % (lug, 502 - lug))
    print('  lug to %s: %.1f mm' % (rail[1], rail[0] + .5))
    # A's land and key (0.2 mm undersize proxies) slide out -Y past the fixed frame
    land = loft([[(-620, y, 580), (-460, y, 580), (-460, y, 609.8), (-620, y, 609.8)] for y in (890.2, 989.8)])
    keyp = loft([[(-554.8, y, 609), (-525.2, y, 609), (-525.2, y, 623.8), (-554.8, y, 623.8)] for y in (893, 965)])
    pts, fs = [], []
    for m in (land, keyp):
        n0 = len(pts)
        pts += [v.co / 1000 for v in m.vertices]
        fs += [[n0 + i for i in p.vertices] for p in m.polygons]
        D.meshes.remove(m)
    hit = None
    for t in [0] + list(range(5, 305, 5)):
        g = BVHTree.FromPolygons([p - V((0, t / 1000, 0)) for p in pts], fs)
        hit = next((n for n, b in frame.items() if g.overlap(b)), None)
        if hit:
            hit = (t, hit)
            break
    need('A land + key slide -Y past the frame', hit is None, 'clear 300 mm' if hit is None else 'hits %s at %d mm' % hit[::-1])
    print('FAIL %s' % fails if fails else 'PASS')
    return fails


def bmesh_edges(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    out = [e.is_manifold for e in bm.edges]
    bm.free()
    return out


# ---------------------------------------------------------------- run
if CHECK:
    if uncut():
        sys.exit('FAIL cradle cross member is not cut (run without --check first)')
    sys.exit(1 if check() else 0)

if not uncut():
    sys.exit('FAIL cradle is already cut (refusing to cut twice)')
print('cradle verts before', len(cradle.data.vertices))
edit_object(cradle, cuts())
bm = bmesh.new()
bm.from_mesh(cradle.data)
# The lug and the member cut share the longeron's X -627/-682 planes: drop the zero-area
# slivers the booleans leave there (only around the cuts).
zone = lambda v: -.70 < v.co.x < -.35 and .76 < v.co.y < 1.01 and .44 < v.co.z < .66
tiny = lambda: [f for f in bm.faces if f.calc_area() < 1e-7 and all(zone(v) for v in f.verts)]
print('slivers at the cuts', len(tiny()), end=' -> ')
bmesh.ops.dissolve_degenerate(bm, dist=2e-5, edges=[e for e in bm.edges if all(zone(v) for v in e.verts)])
print(len(tiny()))
for f in bm.faces:
    f.smooth = True
bm.to_mesh(cradle.data)
bm.free()
finish(cradle.data)
print('cradle wear strips', refinish(cradle.data))
print('cradle materials', [m.name for m in cradle.data.materials], 'custom normals', cradle.data.has_custom_normals,
      'modifiers', [m.type for m in cradle.modifiers])
assert not cradle.data.has_custom_normals
D.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'foot-fa02.blend'), compress=True, relative_remap=False)
print('saved')
sys.exit(1 if check() else 0)
