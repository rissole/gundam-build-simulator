"""FA-02 junction box and wiring fix pass (Opus, 2026-12-22): 07c review r1 fixes 1-5.

Run after pitch_plug_fix.py, on foot-fa02.blend (saves it):
  blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 \
      -P models/foot-fa02/src/wiring_fix.py
Refuses a scene whose harness part ids are already suffixed. Reads the pitch socket face
from actuators.blend (FA-530__001 socket_face/socket_axis). Forming in mm with the 07c
harness, plug, elbow and clip builders (work/q7c route.py/geometry.py, condensed here).

1 FA-606-A ends on the re-clocked pitch socket (about (-455, 683, 628), axis inboard-down)
  with a right-angle plug whose lead drops into the slot between barrel and outrigger. From
  clip 3 the branch runs on to Y672, drops inboard of the outrigger beam, passes under it
  and rises to the plug: an R110 U round the beam that takes the actuator's turn about its
  base pin (the run over the beam would have had to move with the plug, 26 mm, in 97 mm).
2 part_id FA-605-L, FA-606-A/B/C (were FA-605 / FA-606).
3 FA-607__006 leaves the cradle tie for a bonded threaded shoe on the ring rear face
  (anchor (190, -360, 1020), beside the branch, Y-facing); FA-607__005 moves back onto the rear-tie seat it
  frees (its front-tie seat filled), so the run over the cradle is held where the J pitch
  loop starts: clip 5 -> J loop behind the ring -> clip 6 -> over and behind the roll
  actuator -> its socket.
4 H-12040 box/lid/board screws K.Steel; sockets, plug bands, swages and board contacts lose
  K.Bronze/K.Ochre (K.Steel / K.Grey); the lid label tick K.Grey; one red band on the main
  input plug at the box. Sparse edge wear (polish.py refinish) on box, lid and clips, and
  again on the frame parts (07c's finish() had reset them).
5 The parked main (shin) plug turns to lie along +Y at (343, 15..103, 1410), 50 mm clear of
  the LG-01 shin beam (it sat 6 mm inside it).
"""
import ast, bpy, bmesh, math, os, sys
from math import pi, cos, sin, radians, tan, ceil
from pathlib import Path
from mathutils import Vector as V, Matrix

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'models/kit/src'))
from finish import finish

D = bpy.data
sc = bpy.context.scene
bpy.context.preferences.filepaths.save_version = 0
assert D.objects['FA-606__001']['part_id'] == 'FA-606', 'already fixed'
for source, names in [('soles_shells', 'activate apply'), ('polish', '_hash _noise scatter planes refinish'),
                      ('frame_fix', 'coll mesh prism rect box cyl z boolean union cut edit_object')]:
    lib = ast.parse((HERE / 'src' / (source + '.py')).read_text())
    lib.body = [n for n in lib.body if (isinstance(n, ast.FunctionDef) and n.name in names.split())
                or (source == 'polish' and isinstance(n, ast.Assign) and 'EDGE_MIN' in ast.unparse(n))]
    exec(compile(lib, source, 'exec'))
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


def y_(x, t, r, l, h, n=24, e=0):
    return cyl(1, l, h, x, t, r, n, e)


# ---------------------------------------------------------------- 07c builders (mm)
def join(parts):
    vs, fs, mats, idx = [], [], [], []
    for item in parts:
        m, col = item if isinstance(item, tuple) else (item, 'Frame')
        k = len(vs)
        vs.extend([v.co[:] for v in m.vertices])
        for f in m.polygons:
            fs.append(tuple(k + i for i in f.vertices))
            mat = m.materials[f.material_index] if len(m.materials) and m.materials[f.material_index] else D.materials['K.' + col]
            if mat not in mats:
                mats.append(mat)
            idx.append(mats.index(mat))
        if m.users == 0:
            D.meshes.remove(m)
    m = D.meshes.new('assembly')
    m.from_pydata(vs, [], fs)
    for mat in mats:
        m.materials.append(mat)
    for f, j in zip(m.polygons, idx):
        f.material_index = j
    return m


def ready(parts, name):
    m = join(parts)
    m.name = name
    m.transform(Matrix.Scale(.001, 4))
    bm = bmesh.new()
    bm.from_mesh(m)
    for e in bm.edges:
        e.smooth = e.calc_face_angle(pi) < .57
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(m)
    bm.free()
    m.update()
    return m


def orient(m, P, A):
    m.transform(Matrix.Translation(V(P)) @ V(A).to_track_quat('Z', 'Y').to_matrix().to_4x4())
    return m


# kit harness profile (wire radius, segments) and the swage from its four-way inlet
with D.libraries.load(str(ROOT / 'models/kit/kit.blend')) as (src, dst):
    dst.collections = ['Harness']
hc = dst.collections[0]
h = D.objects['Harness']
prof = h.modifiers[0].node_group.nodes['Curve Circle']
wireR = prof.inputs['Radius'].default_value * 1000 / 3
segments = prof.inputs['Resolution'].default_value
inlet = D.objects['Harness | inlet'].data
vs, fs, mi, remap = [], [], [], {}
for f in inlet.polygons:
    if f.center.x > -.048:
        continue
    for i in f.vertices:
        if i not in remap:
            remap[i] = len(vs)
            p = inlet.vertices[i].co * 1000
            vs.append(((p.x + 78) * .46, p.y * .46, (p.z + 67.5) * .30))
    fs.append(tuple(remap[i] for i in f.vertices))
    mi.append(f.material_index)
SWAGE = (vs, fs, [D.materials[m.name.split('.0')[0]] for m in inlet.materials], mi)
for o in list(hc.all_objects) + [o for o in D.objects if o.name.startswith('Harness |')]:
    if o.name in D.objects:
        D.objects.remove(o, do_unlink=True)
D.collections.remove(hc)
for ma in list(D.materials):
    if ma.name.startswith('K.') and '.' in ma.name[2:]:
        ma.user_remap(D.materials[ma.name[:ma.name.rfind('.')]])
        D.materials.remove(ma)


def ferr():
    vs, fs, mats, mi = SWAGE
    m = D.meshes.new('Harness · swage')
    m.from_pydata(vs, [], fs)
    for mat in mats:
        m.materials.append(mat)
    for f, i in zip(m.polygons, mi):
        f.material_index = i
    return m


def path(points, R):
    p = list(map(V, points))
    q, marks = [p[0]], []
    for i, (a, v, c) in enumerate(zip(p, p[1:], p[2:])):
        u = (v - a).normalized()
        d = (c - v).normalized()
        theta = u.angle(d)
        r = R[i] if isinstance(R, list) else R
        inset = r * tan(theta / 2)
        start = v - u * inset
        assert (start - q[-1]).dot(u) > -.01, (i, v, (start - q[-1]).dot(u))
        assert inset <= (c - v).length + .01, ('fillet overruns', i, v)
        axis = u.cross(d).normalized()
        center = start + axis.cross(u) * r
        N = ceil(theta / radians(5))
        for j in range(N + 1):
            q.append(center + Matrix.Rotation(theta * j / N, 3, axis) @ (start - center))
            if j == N // 2:
                marks.append((r, q[-1]))
    q.append(p[-1])
    return q, min(marks, key=lambda a: a[0])


def tube(q, r, n=None):
    n = n or segments
    vs, fs = [], []
    u = V((1, 0, 0))
    for j, v in enumerate(q):
        t = ((v - q[j - 1]).normalized() if j else V()) + ((q[j + 1] - v).normalized() if j + 1 < len(q) else V())
        t.normalize()
        if abs(t.dot(u)) > .999:
            u = t.orthogonal().normalized()
        hh = t.cross(u).normalized()
        u = hh.cross(t).normalized()
        for i in range(n):
            a = i * 2 * pi / n
            vs.append(v + r * (u * cos(a) + hh * sin(a)))
            if j:
                k = j * n + i
                l = j * n + (i + 1) % n
                fs.append((k - n, l - n, l, k))
    return mesh(vs, fs + [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))])


def plug(p, d, codes):
    parts = [orient(ferr(), p, d)]
    for r, l, hgt, col in [(16, 1, 5, 'Steel'), (15, 5, 9, 'Frame'), (15.6, 9, 12, codes[0]), (13, 12, 18, 'Frame'),
                           (10.3, 33, 51, 'Rubber'), (10.8, 47, 50, codes[1])]:
        parts.append((orient(z(0, 0, r, l, hgt, 24, .6), p, d), col))
    return parts


def elbow(P, A, L, B, code):
    p = V(P)
    d = V(A)
    e = p + d * L
    bits = [(orient(z(0, 0, 13, 0, 7, 24, .7), p, d), 'Steel'), (orient(z(0, 0, 14, 7, 11, 24, .5), p, d), code),
            orient(z(0, 0, 12, 11, L + 10, 16, 1.5), p, d)]
    for r, l, hgt, col in [(11, 0, 15, 'Frame'), (12, 15, 21, 'Steel'), (10, 21, 35, 'Rubber'), (10.5, 28, 31, code)]:
        bits.append((orient(z(0, 0, r, l, hgt, 20, .5), e, B), col))
    return bits, e + V(B) * 34


def locate(q, P):
    best, L = 1e6, 0
    for a, b1 in zip(q, q[1:]):
        t = (b1 - a).normalized()
        l = (b1 - a).length
        s = max(0, min(l, t.dot(V(P) - a)))
        v = a + s * t
        if (v - V(P)).length < best:
            best = (v - V(P)).length
            out = (v, t, L + s)
        L += l
    return out


def clip(q, near, foot, A, shoe):
    """07c P-strap clip; returns (mesh parts, screw point U, arc station)."""
    A = V(A)
    P, T, arc = locate(q, near)
    Q = V(foot)
    anchor = Q.copy()
    if shoe:
        Q += 17 * A
    U = Q + 12 * A

    def band(r, R, hh):
        return orient(cut(z(0, 0, R, -hh, hh, 24, .5), z(0, 0, r, -hh - 1, hh + 1)), P, T)
    items = [(band(9.05, 11, 11), 'Rubber'), (band(11, 14, 9), 'Steel')]
    for side in [-1, 1]:
        items.append((orient(cut(z(0, 0, 14.4, side * 7 - 1, side * 7 + 1, 24, .3), z(0, 0, 13.8, -12, 12)), P, T), 'Frame'))
    F = P - Q
    B = (F - A * F.dot(A))
    B = B.normalized() if B.length > .1 else T.cross(A).normalized()
    root = Q + B * 23 + A * 7
    radial = (root - P - T * T.dot(root - P)).normalized()
    pad = box(9, 29, -10, 10, 1, 11, 1.4, 2)
    pad.transform(Matrix.Translation(Q) @ Matrix((B, A.cross(B), A)).transposed().to_4x4())
    end = P + radial * 12
    across = (end - root).cross(T)
    if across.length < 1:
        across = (end - root).orthogonal()
    across.normalize()
    start_axis = across.cross((end - root).normalized())
    vs = [qq + v * across + hh * ax for qq, ax in [(root, start_axis), (end, T)] for v, hh in [(-5, -6), (5, -6), (5, 6), (-5, 6)]]
    neck = mesh(vs, [(0, 1, 2, 3), (4, 5, 6, 7), *[(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]], .65)
    if shoe:  # bonded threaded shoe on the unmachined ring / adapter
        items.extend([(orient(cut(box(-17, 17, -17, 17, 0, 17, 1.4, 5), z(0, 0, 6.6, 1, 19, 16)), anchor, A), 'Frame'),
                      (orient(cut(z(0, 0, 15, 14, 17), z(0, 0, 6.6, 13, 18, 16)), anchor, A), 'Steel')])
    items.extend([orient(cut(z(0, 0, 16, 0, 12, 24, 1), z(0, 0, 6.8, -1, 13, 16)), Q, A), pad, neck])
    return items, U, arc


# ---------------------------------------------------------------- routes
PORTS = [(225, 565), (275, 585), (325, 561), (375, 574)]
with D.libraries.load(str(HERE / 'actuators.blend')) as (src, dst):
    dst.objects = ['FA-530__001']
sock = dst.objects[0]
F = V(sock['socket_face']) * 1000
N = V(sock['socket_axis']).normalized()
D.objects.remove(sock, do_unlink=True)
GREY = ('Grey', 'Grey')
ROUTES = {  # harness: port, points, radii, end, clips (near, foot, A, shoe), box codes, stock
    'FA-606-A': (1, [(275, 345, 585), (-144, 345, 585), (-144, 672, 605), (-144, 672, 380), (-420, 672, 380)], [119, 112, 100, 110, 110],
                 elbow(F, N, 39, -Z, 'Grey'),
                 [((118, 345, 585), (118, 300, 551), Y, 0), ((-18, 345, 585), (-18, 300, 551), Y, 0), ((-144, 491, 598), (-230, 491, 536), X, 0)],
                 GREY, 1800),
    'FA-606-B': (3, [(375, 543, 574), (330, 305, 695), (330, -480, 695), (150, -525, 875), (150, -405, 950), (150, -405, 1135),
                     (150, -610, 1135), (459.423, -610, 1104.078)], [120, 131, 110, 100, 100, 100, 100, 100],
                 elbow((426.549, -450, 1083.095), (.842922, 0, .538035), 39, -Y, 'Grey'),
                 [((344, 371, 662), (352, 300, 596), Y, 0), ((330, -238, 695), (295, -238, 642), Z, 0), ((150, -405, 1020), (190, -360, 1020), -Y, 1)],
                 GREY, 2200),
    'FA-605-L': (0, [(225, 540, 565), (225, 300, 700), (235, -160, 700), (235, -160, 1066), (343, -160, 1224), (343, 103, 1224)],
                 [115, 128, 117, 130, 108, 109],
                 elbow((343, 15, 1410), Y, 88, -Z, 'Grey'),
                 [((225, 377, 657), (211, 300, 593), Y, 0), ((228, 247, 700), (194, 247, 642), Z, 0), ((235, -82, 706), (225, -212, 642), Z, 0),
                  ((235, -160, 1018), (300, -161, 982), -X, 1), ((343, 72, 1253), (180, 82, 1264), X, 1)],
                 ('Red', 'Grey'), 2200),
    'FA-606-C': (2, [(325, 469, 561), (105, 469, 539.28)], 105,
                 elbow((63.5, 1025.211, 539.28), X, 41.5, -Y, 'Steel'),
                 [((105, 787, 539), (158, 787, 491), -X, 0)],
                 ('Steel', 'Steel'), 900),
}
HARNESS_OBJ = {'FA-605-L': 'FA-605__001', 'FA-606-A': 'FA-606__001', 'FA-606-B': 'FA-606__002', 'FA-606-C': 'FA-606__003'}
ORDER = ['FA-606-A', 'FA-606-B', 'FA-605-L', 'FA-606-C']   # 07c clip numbering 1-3, 4-6, 7-11, 12
clipno = 0
report = {}
routes = {}  # centrelines for wiring_check.py, kept in the blend as a text block (not exported)
rebuilt = []
for k in ORDER:
    port, points, radii, (extra, last), clips, codes, stock = ROUTES[k]
    u, hgt = PORTS[port]
    P = V((u, 628, hgt))
    q, mark = path([P - 49 * Y, *points, last], radii)
    o = D.objects[HARNESS_OBJ[k]]
    stations = []
    for near, foot, A, shoe in clips:
        clipno += 1
        items, U, arc = clip(q, near, foot, A, shoe)
        stations.append(arc)
        c = D.objects['FA-607__%03d' % clipno]
        old = c.data
        c.data = ready(items, 'FA-607 · %d' % clipno)
        D.meshes.remove(old)
        rebuilt.append(c)
        if clipno in (5, 6):  # clip 5 takes clip 6's tie seat; clip 6 moves to the ring shoe
            for name, at in (('W-12__%d' % (3032 + clipno), U), ('H-12030__%d' % (3020 + clipno), U + V(A) * 2.5)):
                s = D.objects[name]
                s.location = at * .001
                if clipno == 6:
                    s.rotation_euler = V(A).to_track_quat('Z', 'Y').to_euler()
                    c['withdrawal'] = list(map(float, A))
                s['axis'] = s['withdrawal'] = list(map(float, A))
                s['seat'] = list(s.location)
    old = o.data
    o.data = ready(plug(P, -Y, codes) + [(tube(q, wireR), 'Rubber')] + extra, k)
    D.meshes.remove(old)
    o['part_id'] = k
    rebuilt.append(o)
    length = sum((a - b).length for a, b in zip(q, q[1:]))
    radii_q = [(a - v).length * (c - v).length * (c - a).length / (2 * (a - v).cross(c - v).length)
               for a, v, c in zip(q, q[1:], q[2:]) if 2 * (a - v).cross(c - v).length > .01]
    free = [round(b - a) for a, b in zip([0] + stations, stations + [length])]
    report[k] = (round(length, 1), stock, round(min(radii_q), 1), free)
    routes[k] = dict(points=[list(v) for v in q], stations=stations, length=length, radius=wireR)
    print(k, 'route %.1f / stock %d mm, min R %.1f, free spans %s' % report[k])
    assert length < stock, k

# clip 5's old seat on the front tie (tapped Z624-642 at (295, 210)): filled; clip 5 reuses the rear-tie seat
edit_object(D.objects['FA-103__001'], [('UNION', z(295, 210, 6.75, 623.5, 642, 16))])

# ---------------------------------------------------------------- finish
SWAP = {'K.Bronze': 'K.Steel', 'K.Ochre': 'K.Grey'}


def remap(me, swap):
    names = [m.name for m in me.materials]
    target = [swap.get(n, n) for n in names]
    keep = list(dict.fromkeys(target))
    idx = [keep.index(t) for t in target]
    mi = [0] * len(me.polygons)
    me.polygons.foreach_get('material_index', mi)
    me.materials.clear()  # Blender 5 resets face material indices here, so set them after
    for n in keep:
        me.materials.append(D.materials[n])
    me.polygons.foreach_set('material_index', [idx[i] for i in mi])


jb = list(D.collections['junction-box'].objects)
ha = list(D.collections['harnesses'].objects)
for me in {o.data for o in jb + ha if o.type == 'MESH'}:
    remap(me, SWAP)
D.meshes['Forged M12 40'].materials.clear()
D.meshes['Forged M12 40'].materials.append(D.materials['K.Steel'])
for o in rebuilt:
    finish(o.data)
wear = {o.data for o in jb if o['part_id'] in ('FA-600', 'FA-601')} | {o.data for o in ha if o['part_id'] == 'FA-607'}
frame = {o.data for c in ('rear-frame', 'rear-fittings', 'forefoot-frame') for o in D.collections[c].objects
         if o.type == 'MESH' and o.get('part_id', '')[:2] not in ('H-', 'W-')}
finish(D.objects['FA-103__001'].data)
for me in wear | frame:
    refinish(me)
for o in jb + ha:
    if o.type == 'MESH' and not o.modifiers:
        m = o.modifiers.new('Weighted shoulders', 'WEIGHTED_NORMAL')
        m.keep_sharp = True
print('jb/harness materials', sorted({m.name for o in jb + ha for m in o.data.materials}))
print('box screws', sorted({m.name for o in jb + list(D.collections['rear-fittings'].objects) if o['part_id'] == 'H-12040' for m in o.data.materials}))
import json
txt = D.texts.get('wiring_routes.json') or D.texts.new('wiring_routes.json')
txt.from_string(json.dumps(routes))
txt.use_fake_user = True
bpy.data.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'foot-fa02.blend'), compress=True, relative_remap=False)
print('saved')
