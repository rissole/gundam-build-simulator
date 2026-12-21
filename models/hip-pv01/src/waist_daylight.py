"""Hip look checkpoint fixes 1, 2 and 6 (output/review-hip-checkpoint.md). Blender 5.2, headless.

  B=/opt/homebrew/bin/blender; S=models/hip-pv01/hip-pv01.blend; P=models/hip-pv01/src/waist_daylight.py
  $B --background $S --python-exit-code 1 -P $P -- build          # rebuild stand-ins, move bolts, save
  $B --background $S --python-exit-code 1 -P $P -- check          # sweep clearances + ray test, no save
  $B --background $S --python-exit-code 1 -P $P -- render DIR     # five review views, no save

Build is rerunnable: it deletes and recreates every object tagged `daylight_fix`,
reshapes the cradle plate and yoke cheeks in place, and moves the side-skirt outer
corner bolts only while they still sit at |X| 1.49.

Waist stand-ins (robot metres, +X right, +Y forward, +Z up; context only):
- Yaw frame (parent `yaw`): yoke deck on the bearing upper ring, a low liner plate
  inside the yaw keep-in (every point stays 15 mm inside the fixed band walls over
  +-25 deg yaw, 15 mm under-cut over PV-303's swept handle), a 10.715..10.80 tray,
  front/rear bulkheads whose faces are arcs 0.723 m about the lean axis (15 mm
  inside the moving band's 0.74 inner faces at any lean), cheeks and trunnion caps.
  Every yaw part is within |X| 1.025 (15 mm from the side panels' inner faces).
- Lean frame (parent `lean`): cradle plate cut to Z 11.205..11.245 (below the
  11.25 band rim) and two side webs behind the PV-552 windows with arms to PV-404.
- Fixed: dark floor liner Z 10.36..10.40 beside the baseplate, open over the two
  ko_bolt_tube keep-outs. Chest spreaders hidden from renders, kept for sweeps.
"""
import bpy, bmesh, math, sys, os
from pathlib import Path
import numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root.parent / 'kit/src'))
from finish import finish  # noqa: E402

D = bpy.data
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = argv[0] if argv else 'build'
TAG = 'daylight_fix'
MAT = {n: D.materials['K.' + n] for n in ('Frame', 'Gap', 'Steel', 'Ivory', 'Ochre')}
ctx = D.collections['context_hip']
yaw, lean = D.objects['yaw'], D.objects['lean']
LEAN_Z = 10.90
XW = 1.025          # yaw/lean liner half width: side panels' inner faces at 1.04
RL = 0.723          # lean-axis radius for yaw parts: band inner faces at 0.74
RESERVE = (0.415, 0.315)  # service cassette bay X+-.40/Y+-.30 plus 15 mm
SLOT = (0.545, 0.635, 0.41)  # yaw tray slot for the cradle webs: |x| range, |y| max
XN = 1.010          # yaw parts pull in here where the cradle liners pass
NOTCH_Y = ((0.0, 0.075), (0.225, 0.315))  # |y| bands (plus 0.315..0.465) the liners sweep
BULK_Y = 0.465      # bulkheads at full width outboard of the liner sweep


# ---------------------------------------------------------------- mesh helpers
def finish_mesh(me):
    finish(me)
    me.color_attributes.active_color = me.color_attributes['COLOR_0']
    me.update()


def to_object(name, bm, mat, parent=None, smooth_angle=None):
    """Replace or create `name` from a world-space bmesh."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = D.objects.get(name)
    if o is None:
        me = D.meshes.new(name)
        o = D.objects.new(name, me)
        ctx.objects.link(o)
        if parent:
            o.parent = parent
            o.matrix_parent_inverse = parent.matrix_world.inverted()
    else:
        me = o.data
    bm.transform(o.matrix_world.inverted())
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    for m in (mat if isinstance(mat, (list, tuple)) else [mat]):
        me.materials.append(m)
    o[TAG] = True
    finish_mesh(me)
    return o


def box(x0, x1, y0, y1, z0, z1, c=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = V((x0 + (v.co.x + .5) * (x1 - x0), y0 + (v.co.y + .5) * (y1 - y0), z0 + (v.co.z + .5) * (z1 - z0)))
    if c:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=c, segments=1, affect='EDGES', clamp_overlap=True)
    return bm


def merge(*bms):
    out = bmesh.new()
    for b in bms:
        me = D.meshes.new('tmp')
        b.to_mesh(me)
        b.free()
        out.from_mesh(me)
        D.meshes.remove(me)
    return out


def prism(outer, z0, z1, holes=()):
    """Polygon (with holes) in XY extruded from z0 to z1."""
    bm = bmesh.new()
    edges = []
    for loop in [outer, *holes]:
        vs = [bm.verts.new((x, y, z0)) for x, y in loop]
        edges += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    faces = [g for g in bmesh.ops.triangle_fill(bm, use_beauty=True, edges=edges)['geom'] if isinstance(g, bmesh.types.BMFace)]
    ext = bmesh.ops.extrude_face_region(bm, geom=faces)
    bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=[g for g in ext['geom'] if isinstance(g, bmesh.types.BMVert)])
    return bm


def prism_x(profile_yz, x0, x1):
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in profile_yz]
    b = [bm.verts.new((x1, y, z)) for y, z in profile_yz]
    n = len(a)
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    return bm


def ring_x(x0, x1, y, z, ri, ro, n=48):
    """Annulus about an X axis through (y, z)."""
    bm = bmesh.new()
    rings = [[bm.verts.new((x, y + r * math.cos(t), z + r * math.sin(t))) for t in [2 * math.pi * i / n for i in range(n)]]
             for x, r in ((x0, ri), (x0, ro), (x1, ro), (x1, ri))]
    for k in range(4):
        A, B = rings[k], rings[(k + 1) % 4]
        for i in range(n):
            bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    return bm


def cyl_x(x0, x1, y, z, r, n=12):
    bm = bmesh.new()
    a = [bm.verts.new((x0, y + r * math.cos(t), z + r * math.sin(t))) for t in [2 * math.pi * i / n for i in range(n)]]
    b = [bm.verts.new((x1, v.co.y, v.co.z)) for v in a]
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    return bm


def mirror_x(bm):
    m = bm.copy()
    for v in m.verts:
        v.co.x = -v.co.x
    bmesh.ops.reverse_faces(m, faces=m.faces[:])
    return m


def mirror_y(bm):
    m = bm.copy()
    for v in m.verts:
        v.co.y = -v.co.y
    bmesh.ops.reverse_faces(m, faces=m.faces[:])
    return m


def rect(x, y):
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


# ------------------------------------------------------------- yaw keep-in
def keep_in(phi):
    """Largest radius at plan angle phi that stays 15 mm inside the fixed band's
    inner faces (|x| 1.04, |y| 0.74) for every yaw in +-25 deg."""
    p = abs(math.degrees(math.atan2(math.sin(phi), math.cos(phi))))
    p = 180 - p if p > 90 else p
    bx = 1.025 / math.cos(math.radians(max(0.0, p - 25)))
    by = 0.725 / math.sin(math.radians(min(90.0, p + 25)))
    return min(bx, by) - 0.002


def keep_in_polygon():
    pts = []
    for i in range(360):
        phi = math.radians(i)
        r = keep_in(phi)
        deg = i % 360
        if 57 <= deg <= 123:  # over PV-303's swept pin/handle (+-25 deg, handle +-0.078 + 15 mm)
            r = min(r, 0.665)
        pts.append((r * math.cos(phi), r * math.sin(phi)))
    return pts


# ------------------------------------------------------------------- build
def build_waist():
    for o in [o for o in D.objects if o.get(TAG) and o.name not in ('ctx_PV-320', 'ctx_PV-310_L', 'ctx_PV-310_R')]:
        me = o.data
        D.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            D.meshes.remove(me)
    hole = [rect(*RESERVE)]
    # Yoke deck bolted to the bearing upper ring (bearing top Z 10.59).
    circle = [(0.655 * math.cos(t), 0.655 * math.sin(t)) for t in [2 * math.pi * i / 64 for i in range(64)]]
    to_object('ctx_PV-310_deck', prism(circle, 10.595, 10.699, hole), MAT['Frame'], yaw)
    # Liner plate: under the fixed band top inside the yaw keep-in.
    to_object('ctx_PV-310_liner', prism(keep_in_polygon(), 10.70, 10.715, hole), MAT['Gap'], yaw)
    # Tray 10.715..10.80 between the bulkheads, slotted for the cradle webs and
    # pulled in to |x| 1.010 where the cradle liners pass (15 mm in X).
    x0, x1, ys = SLOT
    rx, ry = RESERVE
    half = [box(0, x0, ry, ys, 10.715, 10.80), box(x1, XN, ry, ys, 10.715, 10.80), box(rx, x0, 0, ry, 10.715, 10.80)]
    for y0, y1 in NOTCH_Y:
        half.append(box(x1, XN, y0, y1, 10.715, 10.80))
    for y0, y1 in ((NOTCH_Y[0][1], NOTCH_Y[1][0]),):
        half.append(box(x1, XW, y0, y1, 10.715, 10.80))
    quarter = [b for b in half]
    full = []
    for b in quarter:
        mx = mirror_x(b)
        full += [b, mx, mirror_y(b), mirror_y(mx)]
    to_object('ctx_PV-310_tray', merge(*full), MAT['Frame'], yaw)
    # Bulkheads: front/rear faces on a 0.723 m arc about the lean axis.
    prof = [(BULK_Y, 10.715)]
    for k in range(13):
        z = 10.715 + (LEAN_Z - 10.715) * k / 12
        prof.append((math.sqrt(RL ** 2 - (z - LEAN_Z) ** 2), z))
    prof.append((BULK_Y, LEAN_Z))
    front = merge(prism_x(prof, -XW, XW), box(-XN, XN, ys, BULK_Y, 10.715, LEAN_Z))
    to_object('ctx_PV-310_bulkheads', merge(front, mirror_y(front)), MAT['Frame'], yaw)
    # Cheeks (trunnion housings X +-0.72..0.84 inside) and PV-312 caps with steel heads.
    for s, k in ((1, 'R'), (-1, 'L')):
        cheek = box(0.66, 0.86, -0.21, 0.21, 10.715, 11.02, 0.012)
        to_object('ctx_PV-310_' + k, cheek if s > 0 else mirror_x(cheek), MAT['Frame'], yaw)
        cap = ring_x(0.86, 0.885, 0.0, LEAN_Z, 0.09, 0.13)
        to_object('ctx_PV-312_' + k, cap if s > 0 else mirror_x(cap), MAT['Frame'], yaw)
        heads = merge(*[cyl_x(0.885, 0.896, 0.11 * math.cos(t), LEAN_Z + 0.11 * math.sin(t), 0.011)
                        for t in [math.radians(30 + 60 * i) for i in range(6)]])
        to_object('ctx_PV-312_bolts_' + k, heads if s > 0 else mirror_x(heads), MAT['Steel'], yaw)
        # Cradle side web behind the PV-552 window, with an arm out to PV-404.
        web = box(0.56, 0.62, -0.34, 0.34, 10.79, 11.205, 0.008)
        to_object('ctx_PV-320_web_' + k, web if s > 0 else mirror_x(web), MAT['Frame'], lean)
        arm = box(0.62, 0.762, -0.035, 0.035, 11.125, 11.175, 0.004)
        to_object('ctx_PV-404_arm_' + k, arm if s > 0 else mirror_x(arm), MAT['Frame'], lean)
    # Cradle plate (spec Z 11.22..11.30, X+-1.00) cut under the 11.25 band rim for the look
    # demo and widened to 5 mm from the band's inner faces to close the top slot.
    to_object('ctx_PV-320', box(-1.035, 1.035, -0.735, 0.735, 11.205, 11.249, 0.006), MAT['Frame'])
    # Cradle liners 1 mm inside each side panel: low tab under the window sill (clear of
    # PV-313's pull) and two strips beside the window, covering the 15 mm wall strip.
    for s, k in ((1, 'R'), (-1, 'L')):
        a = box(1.026, 1.039, -0.03, 0.03, 10.735, 10.80)
        b = box(1.026, 1.039, 0.30, 0.40, 10.80, 10.92)
        liner = merge(a, b, mirror_y(b))
        to_object('ctx_PV-320_liner_' + k, liner if s > 0 else mirror_x(liner), MAT['Frame'], lean)
        face = cyl_x(0.84, 0.847, 0.0, 11.15, 0.045, 24)
        to_object('ctx_PV-404_face_' + k, face if s > 0 else mirror_x(face), MAT['Steel'], lean)
    # Fixed floor liner beside the baseplate, open over both ko_bolt_tube keep-outs.
    fl = merge(box(0.735, 0.865, -0.735, 0.735, 10.36, 10.40), box(0.865, 1.035, -0.515, 0.735, 10.36, 10.40),
               box(0.865, 1.035, -0.735, -0.685, 10.36, 10.40))
    to_object('ctx_waist_floor', merge(fl, mirror_x(fl)), MAT['Gap'])
    for n in ('ctx_spreader_L', 'ctx_spreader_R'):
        o = D.objects[n]
        o.hide_render = True
        o.display_type = 'WIRE'
    for n, mat in (('ctx_PV-313', 'Steel'), ('ctx_PV-303', 'Steel'), ('ctx_PV-303_handle', 'Steel')):
        D.objects[n].data.materials[0] = MAT[mat]
        finish_mesh(D.objects[n].data)


# ------------------------------------------------- side-skirt bolts (fix 6)
FRONT = -.8999992609024048
X_OUT, Z_OUT = 1.35, (9.10, 10.30)


def solid(name, rows, mat, col=ctx, ring=False):
    n = len(rows[0])
    m = D.meshes.new(name)
    faces = [] if ring else [list(range(n)), list(range(len(rows) * n - n, len(rows) * n))]
    for k in range(len(rows) if ring else len(rows) - 1):
        a, b = k * n, ((k + 1) % len(rows)) * n
        faces.extend((a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n))
    m.from_pydata([v for row in rows for v in row], [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    m.update()
    m.materials.append(mat)
    obj = D.objects.new(name, m)
    col.objects.link(obj)
    return obj


def lathe(name, x, z, profile, mat):
    angles = [math.tau * i / 24 for i in range(24)]
    return solid(name, [[(x + r * math.cos(a), y, z + r * math.sin(a)) for a in angles] for r, y in profile], mat)


def apply(obj, mod):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def combine(obj, tool, op='UNION'):
    mod = obj.modifiers.new('Machine', 'BOOLEAN')
    mod.solver = 'EXACT'
    mod.operation = op
    mod.object = tool
    mod.material_mode = 'TRANSFER'
    apply(obj, mod)
    mesh = tool.data
    D.objects.remove(tool, do_unlink=True)
    D.meshes.remove(mesh)


def close_wells(obj, centres):
    """14Lc recipe: drop the bored walls, cap both skins, paint the caps ochre."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    ochre = obj.data.materials.find('K.Ochre')
    for x, z in centres:
        near = [v for v in bm.verts if (v.co.x - x) ** 2 + (v.co.z - z) ** 2 < .05 ** 2]
        rings = [[v for v in near if abs(v.co.y - plane) < .000004] for plane in (FRONT, FRONT - .1)]
        assert all(len(r) >= 24 for r in rings), (obj.name, x, z, list(map(len, rings)))
        bmesh.ops.delete(bm, geom=[v for v in near if not any(v in r for r in rings)], context='VERTS')
        new = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])['faces']
        for f in new:
            f.material_index = ochre
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def support(num, x, z, foot):
    """14Lc stand-off: cheek aft of the clamp, jogging to the PV-100 foot."""
    d = 1 if z > 9.7 else -1
    end = 9.7 + d * .08
    path = [(foot - .04, end - d * .029), (foot + .04, end - d * .029), (foot + .04, end + d * .024), (x + .04, end + d * .161),
            (x + .04, z), (x - .04, z), (x - .04, end + d * .161), (foot - .04, end + d * .024)]
    arm = solid('ctx_so_' + str(num), [[(u, y, v) for u, v in path] for y in (-.844, -.89)], MAT['Frame'])
    combine(arm, lathe('root', foot, end, [(.046, -.8), (.046, -.888)], MAT['Frame']))
    combine(arm, lathe('pad', x, z, [(.053, -.84), (.053, FRONT)], MAT['Frame']))
    combine(arm, lathe('tap', x, z, [(.014, -.83), (.014, -.91)], MAT['Frame']), 'DIFFERENCE')
    m = arm.modifiers.new('Edge break', 'BEVEL')
    m.width, m.segments, m.limit_method, m.angle_limit, m.harden_normals = .0015, 2, 'ANGLE', math.radians(29), True
    apply(arm, m)
    weighted(arm)
    finish_mesh(arm.data)


def weighted(obj):
    m = obj.modifiers.new('Face weighted', 'WEIGHTED_NORMAL')
    m.keep_sharp = True
    apply(obj, m)


def move_skirt_bolts():
    moved = []
    for pid, start, s in (('PV-521-L', 6405, -1), ('PV-521-R', 6413, 1)):
        obj = D.objects[pid + '__001']
        nums = (start + 2, start + 3)
        bolts = [D.objects[f'S-24090__{n}'] for n in nums]
        if all(abs(abs(b.location.x) - X_OUT) < 1e-4 for b in bolts):
            continue
        assert all(abs(abs(b.location.x) - 1.49) < 1e-4 for b in bolts), [tuple(b.location) for b in bolts]
        close_wells(obj, [(b.location.x, b.location.z) for b in bolts])
        for num, bolt, z in zip(nums, bolts, Z_OUT):
            x = s * X_OUT
            combine(obj, lathe('seat stock', x, z, [(.061, FRONT + .001), (.061, -.979)], MAT['Ivory']))
            drill = lathe('drill', x, z, [(.024, -.892), (.014, -.902), (.014, -.953), (.015, -.954), (.033, -.954),
                                          (.034, -.955), (.034, -.992), (.052, -1.010)], MAT['Ivory'])
            combine(obj, drill, 'DIFFERENCE')
            gap = obj.data.materials.find('K.Gap')
            for f in obj.data.polygons:
                p = f.center
                if -.99999 < p.y < -.9541 and (p.x - x) ** 2 + (p.z - z) ** 2 < .042 ** 2:
                    f.material_index = gap
            for item in (bolt, D.objects[f'W-24__{num}']):
                item.location = (x, -.954, z)
                item['seat'] = list(item.location)
            old = D.objects['ctx_so_' + str(num)]
            me = old.data
            D.objects.remove(old, do_unlink=True)
            D.meshes.remove(me)
            support(num, x, z, x)
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        for v in bm.verts:
            if abs(v.co.y - FRONT - .001) < .000005:
                v.co.y = FRONT
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.000005)
        # EXACT drops the zero-area slivers 14Lc left at T-junctions on the inner seat
        # bosses; refill them so the casting stays a closed solid.
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=4)
        assert not [e for e in bm.edges if not e.is_manifold], pid + ' not manifold'
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()
        weighted(obj)
        finish_mesh(obj.data)
        moved.append(pid)
    return moved


# ------------------------------------------------------------------ checks
def world_mesh(o):
    mw = o.matrix_world
    vs = np.array([tuple(mw @ v.co) for v in o.data.vertices])
    polys = [tuple(p.vertices) for p in o.data.polygons]
    return vs, polys


def samples(vs, polys, step=0.012):
    pts = [vs]
    rng = np.random.default_rng(7)
    for p in polys:
        for i in range(1, len(p) - 1):
            a, b, c = vs[p[0]], vs[p[i]], vs[p[i + 1]]
            area = np.linalg.norm(np.cross(b - a, c - a)) / 2
            n = int(area / step ** 2)
            if n:
                u = rng.random((n, 2))
                f = u.sum(1) > 1
                u[f] = 1 - u[f]
                pts.append(a + u[:, :1] * (b - a) + u[:, 1:] * (c - a))
    return np.vstack(pts)


def frame_of(o):
    q = o
    while q.parent:
        if q.parent == lean:
            return 'lean'
        if q.parent == yaw:
            return 'yaw'
        q = q.parent
    return 'fixed'


def pose(kind, a, l):
    Y = M.Rotation(math.radians(a), 4, 'Z')
    L = M.Translation((0, 0, LEAN_Z)) @ M.Rotation(math.radians(l), 4, 'X') @ M.Translation((0, 0, -LEAN_Z))
    return {'fixed': M.Identity(4), 'yaw': Y, 'lean': Y @ L}[kind]


def check_sweep():
    """Min distance between every new/reshaped waist part and anything moving relative to it."""
    box_lo, box_hi = np.array((-1.2, -0.9, 10.30)), np.array((1.2, 0.9, 11.40))
    pool = []
    for o in D.objects:
        if o.type != 'MESH' or not o.data.polygons:
            continue
        cols = {c.name for c in o.users_collection}
        if cols & {'Tracing references', 'Tracing references.001'}:
            continue
        vs, polys = world_mesh(o)
        if (vs.max(0) < box_lo).any() or (vs.min(0) > box_hi).any():
            continue
        kind = 'lean' if 'hip_band_moving' in cols else frame_of(o)
        pool.append(dict(o=o, kind=kind, vs=vs, polys=polys, pts=samples(vs, polys),
                         tree=BVHTree.FromPolygons([V(v) for v in vs], polys), keep='keep_clear' in cols))
    mine = [e for e in pool if e['o'].get(TAG)]
    poses = [(a, l) for a in np.arange(-25, 25.01, 2.5) for l in range(-10, 11)]
    worst = {}
    exempt = {('ctx_PV-310_deck', 'ctx_PV-300')}  # yoke deck rides the bearing's own upper ring (5 mm gap)
    for A in mine:
        for B in pool:
            if B is A or B['kind'] == A['kind'] or (B['o'].get(TAG) and id(B) < id(A)):
                continue
            if (A['o'].name, B['o'].name) in exempt or (B['o'].name, A['o'].name) in exempt:
                continue
            best = (9.0, None)
            rel_seen = set()
            for a, l in poses:
                R = pose(B['kind'], a, l).inverted() @ pose(A['kind'], a, l)  # A into B's rest frame
                key = tuple(np.round(np.array(R), 6).ravel())
                if key in rel_seen:
                    continue
                rel_seen.add(key)
                Rn = np.array(R)
                va = A['vs'] @ Rn[:3, :3].T + Rn[:3, 3]
                lo, hi = B['vs'].min(0) - 0.03, B['vs'].max(0) + 0.03
                if (va.max(0) < lo).any() or (va.min(0) > hi).any():
                    continue
                pa = A['pts'] @ Rn[:3, :3].T + Rn[:3, 3]
                sel = pa[((pa >= lo) & (pa <= hi)).all(1)]
                ta = BVHTree.FromPolygons([V(v) for v in va], A['polys'])
                if ta.overlap(B['tree']):
                    best = (0.0, (a, l))
                    break
                for p in sel:
                    hit = B['tree'].find_nearest(V(p), 0.03)
                    if hit[0] is not None and hit[3] < best[0]:
                        best = (hit[3], (a, l))
                Ri = np.array(R.inverted())
                pb = B['pts'] @ Ri[:3, :3].T + Ri[:3, 3]
                lo, hi = A['vs'].min(0) - 0.03, A['vs'].max(0) + 0.03
                for p in pb[((pb >= lo) & (pb <= hi)).all(1)]:
                    hit = A['tree'].find_nearest(V(p), 0.03)
                    if hit[0] is not None and hit[3] < best[0]:
                        best = (hit[3], (a, l))
            if best[1] is not None:
                worst[(A['o'].name, B['o'].name)] = best
    # Static: fixed additions against keep-outs.
    for A in [e for e in mine if e['kind'] == 'fixed']:
        for B in [e for e in pool if e['keep']]:
            hit = min((B['tree'].find_nearest(V(p), 0.03)[3] or 9 for p in A['pts']), default=9)
            if hit < 0.03:
                worst[(A['o'].name, B['o'].name)] = (hit, 'static')
    bad = 0
    for (a, b), (d, at) in sorted(worst.items(), key=lambda kv: kv[1][0]):
        need = 0.001 if b.startswith('ko_') else 0.015
        flag = 'OK' if d >= need - 1e-4 else 'LOW'
        bad += flag != 'OK'
        print(f'sweep {flag} {a} / {b}: {d * 1000:.1f} mm at {at}')
    print('sweep pairs within 30 mm:', len(worst), 'below need:', bad)
    return bad


def check_rays(step=0.005, a=0.0, l=0.0, label='neutral'):
    """Parallel rays at Z 10.6..11.3 through the waist outline (|X| 1.10, |Y| 0.80, Z 10.40..11.25).
    A ray passes through if nothing inside the outline stops it. Rays that stay inside the
    band walls' own thickness (|X| >= 1.04 or |Y| >= 0.74 along the whole crossing) run
    down the band-to-band gap itself and are counted separately."""
    obs = [o for o in D.objects if o.type == 'MESH' and not o.hide_render and o.data.polygons
           and not ({c.name for c in o.users_collection} & {'keep_clear', 'Tracing references', 'Tracing references.001'})]
    verts, polys = [], []
    for o in obs:
        moving = any(c.name == 'hip_band_moving' for c in o.users_collection)
        P = pose('lean' if moving else frame_of(o), a, l)
        mw = P @ o.matrix_world
        base = len(verts)
        verts += [mw @ v.co for v in o.data.vertices]
        polys += [[base + i for i in p.vertices] for p in o.data.polygons]
    tree = BVHTree.FromPolygons(verts, polys)
    lo, hi = np.array((-1.10, -0.80, 10.40)), np.array((1.10, 0.80, 11.249))  # rim plane itself is a graze
    c30, s30 = math.cos(math.radians(30)), math.sin(math.radians(30))
    dirs = {'front': (0, -1, 0), 'back': (0, 1, 0), 'right': (-1, 0, 0), 'left': (1, 0, 0),
            'above-behind 30': (0, c30, -s30)}
    total = 0
    for name, d in dirs.items():
        d = np.array(d, float)
        u = np.cross(d, (0, 0, 1)) if abs(d[2]) < 0.99 else np.array((1, 0, 0))
        u /= np.linalg.norm(u)
        w = np.cross(u, d)
        centre = np.array((0, 0, 10.85))
        through, gap, cast = [], 0, 0
        for su in np.arange(-1.3, 1.3001, step):
            for sw in np.arange(-0.9, 0.9001, step):
                o = centre + su * u + sw * w - 4 * d
                with np.errstate(divide='ignore', invalid='ignore'):
                    t0s, t1s = (lo - o) / d, (hi - o) / d
                tmin = np.nanmax(np.where(np.isfinite(t0s), np.minimum(t0s, t1s), -np.inf))
                tmax = np.nanmin(np.where(np.isfinite(t1s), np.maximum(t0s, t1s), np.inf))
                for k in range(3):
                    if d[k] == 0 and not (lo[k] <= o[k] <= hi[k]):
                        tmin, tmax = 1, 0
                if tmin >= tmax:
                    continue
                entry = o + tmin * d
                if not (10.6 <= entry[2] <= 11.3):
                    continue
                cast += 1
                hit = tree.ray_cast(V(o), V(d))
                if hit[0] is not None and hit[3] <= tmax + 0.002:
                    continue
                mid = [o + t * d for t in np.linspace(tmin, tmax, 24)]
                if all(abs(p[0]) >= 1.0395 or abs(p[1]) >= 0.7395 for p in mid):
                    gap += 1
                    continue
                through.append((entry, hit[0] is None))
        total += len(through)
        print(f'rays {label} {name}: {cast} cast, {len(through)} through the interior '
              f'({sum(s for _, s in through)} to sky), {gap} down the band gap itself')
        if through:
            E = np.array([e for e, _ in through])
            k = 0 if abs(d[0]) < 0.5 else 1  # across-view coordinate
            for c in np.unique(np.round(E[:, k], 3)):
                z = np.sort(E[np.isclose(np.round(E[:, k], 3), c), 2])
                runs = np.split(z, np.where(np.diff(z) > step * 1.5)[0] + 1)
                print(f'   {"XY"[k]} {c:+.3f}: {len(z)} rays, entry Z ' + ', '.join(f'{r[0]:.3f}..{r[-1]:.3f}' for r in runs))
    return total


# ------------------------------------------------------------------ render
def render(out):
    S = bpy.context.scene
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    S.world = D.worlds.new('Soft grey')
    S.world.use_nodes = True
    bg = S.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (.68, .70, .77, 1)
    bg.inputs[1].default_value = .29
    S.render.engine = 'CYCLES'
    S.cycles.samples = int(os.getenv('SPP', 24))
    S.cycles.use_denoising = True
    S.cycles.max_bounces = 4
    S.render.pixel_aspect_x = S.render.pixel_aspect_y = 1
    S.render.resolution_percentage = 100
    S.render.film_transparent = True
    S.render.image_settings.color_mode = 'RGBA'
    S.render.image_settings.file_format = 'PNG'
    S.view_settings.view_transform = 'Khronos PBR Neutral'
    S.view_settings.exposure = -.78
    for o in D.collections['keep_clear'].objects:
        o.hide_render = True
    rig = []
    for n, vec, w, h, p, col in [('Key', (2, -2.4, 1), 2, 1.2, 370, (1, .85, .69)), ('Fill', (-1.8, 2, 1), 1.5, 3, 280, (.64, .81, 1)),
                                 ('Strip', (-2, -1, -.6), .46, 4, 190, (.87, .95, 1)), ('Rim', (1, 1, -2), .7, 3, 300, (1, .96, .91)),
                                 ('Top', (3, 0, -1), .42, 3, 155, (1, .96, .87))]:
        lt = D.lights.new(n, 'AREA')
        lt.shape, lt.color = 'RECTANGLE', col
        o = D.objects.new(n, lt)
        S.collection.objects.link(o)
        rig.append((o, V(vec), w, h, p))
    cam = D.objects.new('cam', D.cameras.new('cam'))
    S.collection.objects.link(cam)
    S.camera = cam
    cam.data.type = 'ORTHO'
    size = min(1600, int(os.getenv('SIZE', 1600)))
    views = {'front': ((0, 0, 10.05), (0, 1, 0), 4.6, 1.30), 'side': ((0, 0, 10.05), (1, 0, 0), 3.4, 1.0),
             'rear34': ((0, 0, 10.10), (.63, -1, .40), 4.9, 1.25), 'low34': ((0, 0, 10.00), (.63, 1, -.39), 4.9, 1.25),
             'window552R': ((1.0, 0, 11.0), (1, .18, .06), 1.4, 1.45)}
    for name in os.getenv('SHOTS', ','.join(views)).split(','):
        centre, direction, scale, aspect = views[name]
        c, d = V(centre), V(direction).normalized()
        cam.location = c + d * 12
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_end = 40
        S.render.resolution_x = round(size * min(1, aspect))
        S.render.resolution_y = round(size * min(1, 1 / aspect))
        for lt, v, w, h, p in rig:
            k = max(.47, scale / 3.45)
            delta = M.Rotation(math.atan2(d.y, d.x) + math.pi / 2, 3, 'Z') @ v
            lt.location = c + k * delta
            lt.rotation_euler = delta.to_track_quat('Z', 'Y').to_euler()
            lt.data.size, lt.data.size_y, lt.data.energy = w * k, h * k, p * k * k * .82
        S.render.filepath = str(out / (name + '.png'))
        bpy.ops.render.render(write_still=True)
        # Flatten on the review paper so any daylight through the waist shows white.
        import subprocess, shutil
        magick = shutil.which('magick') or '/opt/homebrew/bin/magick'
        subprocess.run([magick, S.render.filepath, '-background', '#f6f5f2', '-alpha', 'remove', '-alpha', 'off',
                        S.render.filepath], check=True)
        print('render', S.render.filepath, S.render.resolution_x, S.render.resolution_y)


if MODE == 'build':
    moved = move_skirt_bolts()
    build_waist()
    bpy.context.view_layer.objects.active = None
    bpy.context.view_layer.update()
    print('moved bolts on', moved or 'none (already at |X| %.2f)' % X_OUT)
    bpy.ops.wm.save_as_mainfile(filepath=str(root / 'hip-pv01.blend'))
elif MODE == 'check':
    bpy.context.view_layer.update()
    bad = check_sweep()
    through = check_rays()
    print('CHECK', 'sweep below need: %d' % bad, 'interior through-rays: %d' % through)
elif MODE == 'render':
    render(argv[1])
