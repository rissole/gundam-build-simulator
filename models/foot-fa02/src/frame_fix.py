"""FA-02 frame fix pass (Opus, 2026-12-22): 07a review r1 fixes 1-6, 07b fixes 1-6,
the moved pitch base eye (-540, 850, 540) and the upper-plate relief.

Run on foot-fa02.blend (saves it):
  blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 \
      -P models/foot-fa02/src/frame_fix.py
Refuses a scene whose cradle is no longer the 07a mesh. Forming in mm (q7a geometry style).

Cradle FA-103-L (regenerated; feet, A-braces, cheeks and stops unchanged):
- guard receiver posts: 150 x 48 channels (|X| 632-680, web outboard, three stiffeners, top
  cap), sockets 120 deep over the backbone. 48 deep, not 100: outboard of the pitch
  actuator there are 58 mm between its swept envelope + 10 (X -626.5) and the guard skin
  - 25 (X -685), and every post passes a plate slot.
- backbones 120 x 120, chamfer 12, |X| 565-685, Z 522-642; outer side full section to Y480,
  then a 55 x 156 longeron (X -682..-627, Z 480-636) outside the actuator to the pad.
- cheek ties and transverse ties 120 x 120 chamfered; transverse ties at Y +-240 (were
  +-206, 46 wide) keep socket room over the M36 heads at Y +-110.
- outer outrigger: old strut/pad block (inside the actuator's sweep) removed. New inboard
  beam (X -350..-230, Z 450-570, Y 180-990), front cross member (Y 915-990) and the
  FA-220-A pad: horizontal seat face Z610 facing down, centre (-540, 940), two M24 taps at
  X -595/-485, 30 wide key along Y. Pad Z610-650 (the plate underside slopes to Z668 outboard).
Plate FA-401-L: actuator relief strip X -625..-585 over Y 300-560 (plate lifts +Z past the
  actuator over +-20 deg with 8 mm), outer relief edge -620 -> -625 over Y 550-800, post
  slots |X| 616-700 x (post +-91) for the Y -500, 500 and 700 posts; relief inner edge
  -450 -> -436 over Y 550-870 (FA-530 plug and sensor tray).
FA-102: FA-220-E seat raised from Z405 to a keyed boss at Z440 (taps X+-60, key 30).
FA-107-C x4: blank 170 long, Y -90..+80 from the station (holes, keepers unchanged):
  front pair Y 2245-2415, rear pair 1500-1670, both within the FA-104 rails.
FA-301: lowered to Z194 under the toe-cap hem (sides |X| 655-720 from Y2150, nose from
  Y2425), >= 5 mm from FA-400.
Finish: every frame fastener K.Steel; sparse edge wear (polish.py refinish) on all frame
  parts and the cut shells; plate/FA-301 plane normals as polish.py.
"""
import ast, bpy, bmesh, math, sys
from math import pi, cos, sin
from pathlib import Path
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'models/kit/src'))
from finish import finish

b = bpy
D = bpy.data
sc = bpy.context.scene
bpy.context.preferences.filepaths.save_version = 0
assert len(D.objects['FA-103__001'].data.vertices) == 9662, 'cradle is not the 07a mesh'

# polish.py's sparse wear and plane normals (and their soles_shells helpers)
for source, names in [('soles_shells', 'activate apply'), ('polish', '_hash _noise scatter planes refinish plane_normals')]:
    lib = ast.parse((HERE / 'src' / (source + '.py')).read_text())
    lib.body = [n for n in lib.body if (isinstance(n, ast.FunctionDef) and n.name in names.split())
                or (source == 'polish' and isinstance(n, ast.Assign) and 'EDGE_MIN' in ast.unparse(n))]
    exec(compile(lib, source, 'exec'))


# ---------------------------------------------------------------- q7a stock helpers (mm)
def coll(name, c):
    sub = D.collections.new(name)
    c.children.link(sub)
    return sub


def mesh(verts, faces, e=0):
    m = D.meshes.new('stock')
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


def prism(a, l, h, p, e=0):
    n = len(p)
    vs = []
    for t in (l, h):
        for u, v in p:
            vs.append(((t, u, v), (u, t, v), (u, v, t))[a])
    return mesh(vs, [list(range(n)), list(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], e)


def rect(x, X, y, Y, c=0):
    if not c:
        return [(x, y), (X, y), (X, Y), (x, Y)]
    return [(x, y + c), (x + c, y), (X - c, y), (X, y + c), (X, Y - c), (X - c, Y), (x + c, Y), (x, Y - c)]


def box(x, X, y, Y, z, Z, e=0, c=0):
    return prism(2, z, Z, rect(x, X, y, Y, c), e)


def cyl(a, l, h, u, v, r, n=24, e=0, rot=0):
    return prism(a, l, h, [(u + r * cos(i * 2 * pi / n + rot), v + r * sin(i * 2 * pi / n + rot)) for i in range(n)], e)


def z(x, y, r, l, h, n=24, e=0):
    return cyl(2, l, h, x, y, r, n, e)


def x(s, t, r, l, h, n=24, e=0):
    return cyl(0, l, h, s, t, r, n, e)


def flip(m, s):
    if s < 0:
        m.transform(Matrix.Diagonal((-1, 1, 1, 1)))
        m.flip_normals()
    return m


def brace(p, q, w, h, e=3):
    d = Vector(q) - Vector(p)
    r = d.length / 2
    m = box(-w / 2, w / 2, -h / 2, h / 2, -r, r, e)
    m.transform(Matrix.Translation((Vector(p) + Vector(q)) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    return m


def boolean(m, operation, tools):
    if not tools:
        return m
    tmp = coll('cutters', sc.collection)
    ob = D.objects.new('base', m)
    sc.collection.objects.link(ob)
    for t in tools:
        tmp.objects.link(D.objects.new('die', t))
    mod = ob.modifiers.new('mill', 'BOOLEAN')
    mod.operand_type, mod.collection, mod.operation, mod.solver = 'COLLECTION', tmp, operation, 'MANIFOLD'
    out = D.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    assert len(out.polygons) > 0, operation
    for o in [ob] + list(tmp.objects):
        me = o.data
        D.objects.remove(o, do_unlink=True)
        D.meshes.remove(me)
    D.collections.remove(tmp)
    return out


def union(*items):
    return boolean(items[0], 'UNION', items[1:])


def cut(m, *items):
    return boolean(m, 'DIFFERENCE', items)


def ready(m, name):
    m.name = name
    m.transform(Matrix.Scale(.001, 4))
    m.materials.clear()
    m.materials.append(D.materials['K.Frame'])
    bm = bmesh.new()
    bm.from_mesh(m)
    print(name, len(bm.faces), 'bad edges', sum(not e.is_manifold for e in bm.edges), flush=True)
    for e in bm.edges:
        e.smooth = e.calc_face_angle(pi) < .55
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(m)
    bm.free()
    m.update()
    finish(m)
    return m


def stop(X, Y, Z):
    return cut(box(X - 40, X + 40, Y - 70, Y + 70, Z - 50, Z, 3, 7), *[z(X, Y + a * 40, 13, Z - 43, Z + 4) for a in sides])


def swap_mesh(objs, new):
    old = objs[0].data
    name = old.name
    for o in objs:
        o.data = new
    if old.users == 0:
        D.meshes.remove(old)
    new.name = name


def edit_object(o, ops):
    """Boolean a list of (operation, mm stock in world coords) onto an object's mesh in place."""
    inv = o.matrix_world.inverted() @ Matrix.Scale(.001, 4)
    for op, m in ops:
        m.transform(inv)
        tmp = D.objects.new('die', m)
        sc.collection.objects.link(tmp)
        mod = o.modifiers.new('fix', 'BOOLEAN')
        mod.operation, mod.solver, mod.object = op, 'MANIFOLD', tmp
        for other in [x for x in o.modifiers if x != mod]:
            other.show_viewport = False
        new = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        for other in o.modifiers:
            other.show_viewport = True
        o.modifiers.remove(mod)
        D.objects.remove(tmp, do_unlink=True)
        D.meshes.remove(m)
        bm = bmesh.new()
        bm.from_mesh(new)
        bm.to_mesh(o.data)
        bm.free()
        D.meshes.remove(new)
    o.data.update()


sides = (-1, 1)
BB = (565, 685, 522, 642)  # backbone |X| and Z
POSTS = [(-600, 720, 760), (700, 720, 760), (-500, 1450, 1476), (500, 1450, 1476)]  # Y, tap Z, top
# Post outer face |X|: 680, except between the FA-402 heel flanges (Y < -500: 668) and behind
# the FA-404-L vent plenum (outer Y500, back at X -674.5: 664).
HEEL_Z = 552  # FA-402 side hem reaches |X| 662 up to Z544 for Y < -500


def post_face(Y, outer):
    return 664 if (outer and Y == 500) else 668 if Y < 0 else 680


# ---------------------------------------------------------------- cradle
def post(Y, Z, top, f=680):
    """Guard receiver channel at |X| 632-f: web outboard, flanges at Y +-75, socket over the backbone."""
    lo = HEEL_Z if Y - 75 < -500 else BB[2]
    items = [box(f - 16, f, Y - 75, Y + 75, lo, top, 2, 6),                  # web
             box(632, f, Y - 75, Y - 59, lo, top, 2, 4), box(632, f, Y + 59, Y + 75, lo, top, 2, 4),
             box(632, f, Y - 75, Y + 75, top - 16, top, 2, 6)]          # cap
    for zz in ([BB[3] + (top - BB[3]) * k / 4 for k in (1, 2, 3)] if top > 1000 else []):
        items.append(box(632, f - 16, Y - 59, Y + 59, zz - 6, zz + 6, 1))     # stiffeners
    items += [x(Y, Z, 30, 636, f - 16, 32, 2), x(Y, Z, 24, f - 16, 684, 32, 1)]  # tap boss, guard land face X684
    tools = [x(Y, Z, 7, 646, 693, 16), x(Y, Z, 10, 681, 692, 20)]
    return items, tools


def cradle_side(s):
    items, tools = [], []
    outer = s < 0
    for a in sides:
        t = 110 * a
        outside = outer and a < 0
        node = -114 if outside else t * 1.88
        items += [box(335, 455, t - 40, t + 40, 390, 430, 2, 5),
                  box(432, 456, t - 34, t + 34, 411, 495, 3),
                  box(433, 548, t - 34, t + 34, 449, 510, 4, 9),
                  brace((481, t, 480), (500, node, 620), 60, 67, 4),
                  brace((500, node, 600), (500, t * .8, 849), 70, 76, 5),
                  brace((500, node, 582), (610, -109 if outside else t * 2.55, 582), 120, 120, 12)]
        tools.extend([z(395, t, 20, 385, 438), box(346, 363, t - 16, t + 16, 385, 397)])
    # Splayed forged cheeks, counterbored from the outside (07a, unchanged).
    items.extend([prism(0, 450, 550, [(-140, 800), (140, 800), (140, 915), (101, 1106), (73, 1150), (-73, 1150), (-101, 1106), (-140, 915)], 6),
                  box(450, 580, -75, 75, 1120, 1150, 4, 9),
                  x(0, 1000, 106, 451, 550, 48, 2), box(454, 546, -155 if outer else -240, 240, 562, 621, 4, 12)])
    tools.extend([x(0, 1000, 60, 436, 597, 48), x(0, 1000, 80, 525, 599, 48), x(0, 1000, 93, 546, 598, 48),
                  x(0, 1000, 71, 440, 454, 48), prism(0, 537, 558, rect(-49, 49, 814, 879, 12), 2)])
    for a in sides:
        tools.extend([x(a * 96, 886, 11, 439, 560, 20), x(a * 96, 886, 17, 543, 564)])
    # Backbone 120 x 120; outboard of the pitch actuator a narrow longeron runs on to the pad.
    items.append(box(BB[0], BB[1], -475, 480 if outer else 790, BB[2], BB[3], 4, 12))
    # Between the FA-402 heel flanges (|X| 589-619 at Z580-600, 680+ below Z566) a 41 wide tail.
    items.append(box(629, 670, -680, -440, HEEL_Z, BB[3], 3, 8))
    if outer:
        items.append(box(627, 682, 440, 990, 480, 636, 3, 10))  # plate underside slopes to ~656 at |X| 682
    # Plate receiver boss (FA-401-L tab land Z658).
    items.append(z(650, -300, 28, BB[3] - 10, 658, 28, 1))
    tools.extend([z(650, -300, 7, 616, 668, 16), z(650, -300, 10, 654, 677, 20)])
    for Y, Z, top in POSTS:
        i, t = post(Y, Z, top, post_face(Y, outer))
        items += i
        tools += t
    for a in sides:  # cheek-to-tie diagonals
        items.append(brace((513, 0, 848), (530, 240 * a, 600), 60, 60, 4))
    if not outer:
        for a in sides:
            items.extend([stop(440, a * 176, 730), brace((466, 164 * a, 700), (496, 85 * a, 835), 34, 39, 3)])
    else:
        # Outrigger outside the pitch actuator's swept envelope + 10: inboard beam, front cross
        # member and the hanging FA-220-A pad (seat face Z610, centre Y940, taps X 485/595).
        items += [box(230, 350, 180, 990, 450, 570, 4, 12),
                  box(230, 640, 915, 990, 540, 650, 4, 12),
                  box(440, 640, 890, 990, 610, 650, 3, 10)]
        tools += [z(540 + a * 55, 940, 13, 600, 660) for a in sides] + [box(525, 555, 909, 971, 600, 624, 0, 3)]
    if s > 0:
        tools.extend([z(395, a * 110, 35, 608, 751, 48) for a in sides])
    return flip(cut(union(*items), *tools), s)


m = union(*[cradle_side(s) for s in sides],
          box(-460, -432, -212, -100, 563, 617, 3, 7), box(-505, -438, -151, -99, 563, 617, 3, 7),
          *[box(-515, 515, t - 60, t + 60, BB[2], BB[3], 5, 12) for t in (-240, 240)])
cradle = D.objects['FA-103__001']
swap_mesh([cradle], ready(m, 'FA-103-L'))

# ---------------------------------------------------------------- FA-102 boss for FA-220-E
f102 = D.objects['FA-102__001']
edit_object(f102, [('UNION', box(-15, 15, 759, 821, 396, 402)),
                   ('UNION', box(-90, 90, 745, 835, 400, 440, 3, 10)),
                   ('DIFFERENCE', z(-60, 790, 13, 395, 446)), ('DIFFERENCE', z(60, 790, 13, 395, 446)),
                   ('DIFFERENCE', box(-15, 15, 759, 821, 426, 446, 0, 3))])
finish(f102.data)


# ---------------------------------------------------------------- FA-107-C blank
def nut_c(p=45):
    m = union(box(-40, 40, -90, 80, 296, 350, 2, 9), box(-70, 70, -16, 16, 324, 350, 2, 5))
    tools = []
    for s in sides:
        tools.extend([z(0, s * p, 19, 290, 355), z(0, s * p, 24, 293, 300, 24, 1), z(55 * s, 0, 7, 319, 355, 16), z(55 * s, 0, 9, 320, 327, 16)])
    return cut(m, *tools, box(-24, 24, -p + 33, p - 33, 290, 303, 2, 8))


plates = [D.objects['FA-107__%03d' % i] for i in (7, 8, 9, 10)]
swap_mesh(plates, ready(nut_c(), 'FA-107-C'))

# ---------------------------------------------------------------- shells: plate and FA-301
plate = D.objects['FA-401-L__001']
cuts = [box(-625, -585, 300, 560, 600, 760), box(-625, -615, 545, 800, 600, 760), box(-462, -436, 545, 875, 600, 760)]
for s in sides:
    for Y in (-500, 500, 700):
        cuts.append(box(616, 700, Y - 91, Y + 91, 600, 760) if s > 0 else box(-700, -616, Y - 91, Y + 91, 600, 760))
edit_object(plate, [('DIFFERENCE', c) for c in cuts])
f301 = D.objects['FA-301__001']
edit_object(f301, [('DIFFERENCE', box(-720, -655, 2150, 2480, 194, 240)), ('DIFFERENCE', box(655, 720, 2150, 2480, 194, 240)),
                   ('DIFFERENCE', box(-700, 700, 2425, 2480, 194, 240))])
for o in (plate, f301):
    finish(o.data)
    print(o.name, 'wear strips', refinish(o.data))
    print(o.name, 'locked planes / faces', *plane_normals(o))

# ---------------------------------------------------------------- finish
frame_objs = [o for c in ('rear-frame', 'rear-fittings', 'forefoot-frame') for o in D.collections[c].objects if o.type == 'MESH']
seen = set()
steel = D.materials['K.Steel']
for o in frame_objs:
    if o.data in seen:
        continue
    seen.add(o.data)
    if o.get('part_id', '')[:2] in ('H-', 'W-'):
        o.data.materials.clear()
        o.data.materials.append(steel)
    else:
        if o not in (cradle, f102) and o.data.name not in ('FA-107-C',):
            finish(o.data)
        print(o.data.name, 'wear strips', refinish(o.data))
print('frame fastener materials', sorted({m.name for o in frame_objs if o.get('part_id', '')[:2] in ('H-', 'W-') for m in o.data.materials}))
bpy.data.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'foot-fa02.blend'), compress=True, relative_remap=False)
print('saved')
