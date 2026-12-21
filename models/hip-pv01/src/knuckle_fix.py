"""Hip structure review r1 fixes 1-3 (output/review-structure-r1.md). Blender 5.2, headless.

  B=/opt/homebrew/bin/blender; S=models/hip-pv01/hip-pv01.blend; P=models/hip-pv01/src/knuckle_fix.py
  $B --background $S --python-exit-code 1 -P $P -- build          # keeper off, knuckle skirts, save
  $B --background $S --python-exit-code 1 -P $P -- check          # skirt sweeps (eyes, pins, thigh), no save
  $B --background $S --python-exit-code 1 -P $P -- pull [ARGS]    # structure stand pull via fit_check, no save
  $B --background $S --python-exit-code 1 -P $P -- render DIR     # knuckle side / outer plate views, no save

Robot metres, +X right, +Y forward, +Z up; s = -1 left, +1 right; H = (s 1.10, 0, 9.20).

build (rerunnable):
- Deletes the PV-511 latch keeper from PV-110-L/-R: the cross bar at |X| 1.951-1.979,
  Y +-0.137, Z 9.231-9.287 and its two arms from |X| 1.602. It only capped the latch
  top; it carried no load (PV-511 seats on the PV-110 lug face at |X| 1.825, Z 9.63-9.81,
  with its M24 pair, and PV-510's catch bears on the latch top at Z 9.231). It trapped
  PV-511's outboard pull and PV-510's lift.
- Rebuilds the housing-owned knuckle skirt (vertex group `knuckle_web` on PV-110): a
  dark K.Frame wall with a cast bead under each housing's flat ring (Z 8.85),
  r 0.56-0.60 about H, bottom edge Z 8.65 all round. BOTTOM can raise arcs if a later
  cylinder or thigh change needs it; `check` sweeps the +-30 deg eye swing about each
  base pin, the pin pulled 0-450 mm, static neighbours and the 231-pose thigh sweep.

pull: joins each socket in memory as its stand-built unit (PV-110 with PV-111, the
three PV-115 and the 16 liner screws; the PV-401 block and the housing bolts stay
separate), then runs models/tools/fit_check.py on hip_frame + both sockets with the
keel as context (it leaves on its slide) in STAND_ORDER: baseplate, service blocks and
outriggers first, then the housings, then the braces before the pedestal. Extra ARGS
go to fit_check (e.g. --json PATH).
"""
import bpy, bmesh, math, os, sys, runpy
from pathlib import Path
import numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
repo = root.parents[1]
sys.path.insert(0, str(root.parent / 'kit/src'))
sys.path.insert(0, str(root / 'src'))
sys.dont_write_bytecode = True
from finish import finish  # noqa: E402

D = bpy.data
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = argv[0] if argv else 'build'
GROUP = 'knuckle_web'
HX, HZ = 1.10, 9.20
R_IN, R_OUT = 0.565, 0.595
Z_TOP = 8.862        # 12 mm up into the flat ring (underside Z 8.85, r 0.49-0.654)
Z_LOW = 8.65
# Skirt bottom by azimuth about H (degrees from +X toward +Y on the right side; the
# left side mirrors X). Each row (az0, az1, z) sets the bottom over that arc; z may be a
# (start, end) pair for a ramp. At r <= 0.60, Z 8.65 clears everything all round.
BOTTOM = [(0, 360, Z_LOW)]
STAND_ORDER = ['PV-103', 'PV-401', 'PV-104',
               'PV-110-L', 'PV-110-R', 'PV-102-L', 'PV-102-R', 'PV-101', 'PV-100']


def sides():
    return (('L', -1), ('R', 1))


# ---------------------------------------------------------------- fix 1: keeper
def keeper_islands(o, s):
    """Vertex index sets of the latch keeper islands on PV-110 (world bounds test)."""
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    mw = o.matrix_world
    seen, out = set(), []
    for v0 in bm.verts:
        if v0.index in seen:
            continue
        stack, comp = [v0], []
        seen.add(v0.index)
        while stack:
            a = stack.pop()
            comp.append(a.index)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen:
                    seen.add(b.index)
                    stack.append(b)
        w = np.array([tuple(mw @ bm.verts[i].co) for i in comp])
        lo, hi = w.min(0), w.max(0)
        sx = np.sort(s * w[:, 0])
        if (9.225 < lo[2] and hi[2] < 9.31 and abs(w[:, 1]).max() < 0.15
                and sx[0] > 1.59 and sx[-1] < 1.99):
            out.append(comp)
    bm.free()
    return out


def remove_keeper():
    done = []
    for h, s in sides():
        o = D.objects[f'PV-110-{h}__001']
        isl = keeper_islands(o, s)
        if not isl:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        kill = [bm.verts[i] for comp in isl for i in comp]
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
        done.append(f'{h}:{len(isl)} islands/{len(kill)} verts')
    return done


# ---------------------------------------------------------------- fix 2: skirt
def bottom_z(az):
    az %= 360
    for a0, a1, z in BOTTOM:
        if a0 <= az <= a1:
            return z if not isinstance(z, tuple) else z[0] + (z[1] - z[0]) * (az - a0) / (a1 - a0)
    return Z_LOW


# Closed lathe profile: (r, z) with z = ('b', dz) above the bottom edge or ('t', 0) at Z_TOP.
# A wall R_IN..R_OUT with a cast bead at the foot.
PROFILE = [(R_IN - 0.005, ('b', 0.0)), (R_OUT + 0.007, ('b', 0.0)), (R_OUT + 0.007, ('b', 0.016)),
           (R_OUT, ('b', 0.024)), (R_OUT, ('t', 0)), (R_IN, ('t', 0)), (R_IN, ('b', 0.022)),
           (R_IN - 0.005, ('b', 0.016))]


def skirt_bmesh(s, n=180):
    """Closed skirt lathe about H, bottom edge bottom_z(az), world space."""
    bm = bmesh.new()
    rings = []
    for i in range(n):
        a = 360 * i / n
        t = math.radians(a)
        c, sn = math.cos(t), math.sin(t)
        zb = bottom_z(a)
        ring = []
        for r, (kind, dz) in PROFILE:
            z = zb + dz if kind == 'b' else Z_TOP
            ring.append(bm.verts.new((s * (HX + r * c), r * sn, z)))
        rings.append(ring)
    k = len(PROFILE)
    for i in range(n):
        a, b = rings[i], rings[(i + 1) % n]
        for j in range(k):
            bm.faces.new((a[j], b[j], b[(j + 1) % k], a[(j + 1) % k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def remove_group(o):
    vg = o.vertex_groups.get(GROUP)
    if vg is None:
        return 0
    bm = bmesh.new()
    bm.from_mesh(o.data)
    dl = bm.verts.layers.deform.verify()
    kill = [v for v in bm.verts if vg.index in v[dl]]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return len(kill)


def add_skirt(o, s):
    """Finish the skirt as its own mesh, then join it into the casting."""
    bm = skirt_bmesh(s)
    me = D.meshes.new('knuckle_web_tmp')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(D.materials['K.Frame'])
    for p in me.polygons:
        p.use_smooth = False
    finish(me)
    me.color_attributes.active_color = me.color_attributes['COLOR_0']
    tmp = D.objects.new('knuckle_web_tmp', me)
    for c in o.users_collection:
        c.objects.link(tmp)
        break
    vg = tmp.vertex_groups.new(name=GROUP)
    vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    if o.vertex_groups.get(GROUP) is None:
        o.vertex_groups.new(name=GROUP)
    with bpy.context.temp_override(active_object=o, selected_editable_objects=[o, tmp],
                                   selected_objects=[o, tmp]):
        bpy.ops.object.join()
    o.data.update()


def build():
    print('keeper removed:', remove_keeper() or 'none (already gone)')
    for h, s in sides():
        o = D.objects[f'PV-110-{h}__001']
        old = remove_group(o)
        add_skirt(o, s)
        print(f'PV-110-{h}: skirt rebuilt (removed {old} old verts), {len(o.data.polygons)} faces')
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)


# ---------------------------------------------------------------- fix 3: stand pull
def join_sockets():
    for c in ('hip_socket_l', 'hip_socket_r'):
        objs = list(D.collections[c].objects)
        casting = next(o for o in objs if o.name.startswith('PV-110'))
        group = [o for o in objs if o['part_id'] not in ('PV-401', 'W-36', 'PV-H36160')]
        with bpy.context.temp_override(active_object=casting, selected_editable_objects=group,
                                       selected_objects=group):
            bpy.ops.object.join()
        print(f'pull: {casting.name} carries {len(group) - 1} stand-built parts')


def pull(extra):
    join_sockets()
    sys.argv = [sys.argv[0], '--', '--parts', 'hip_frame', 'hip_socket_l', 'hip_socket_r', '--context', 'hip_keel',
                '--sequence', *STAND_ORDER, '--clearance', 'chk_tubes', 'hip_structure', '0', *extra]
    runpy.run_path(str(repo / 'models/tools/fit_check.py'), run_name='__main__')


# ---------------------------------------------------------------- check
NEAR_PARTS = ('PV-201', 'PV-202', 'PV-205', 'PV-206', 'PV-207', 'PV-208', 'PV-209', 'PV-402')
EYE_MIN, PIN_MIN, THIGH_MIN = 10.0, 10.0, 15.0


def tri_mesh(o, mat=None):
    me = o.data
    me.calc_loop_triangles()
    m = np.array(mat if mat is not None else o.matrix_world)
    v = np.empty(len(me.vertices) * 3, 'f')
    me.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3).astype(float) @ m[:3, :3].T + m[:3, 3]
    f = np.empty(len(me.loop_triangles) * 3, 'i')
    me.loop_triangles.foreach_get('vertices', f)
    return v, f.reshape(-1, 3)


def group_mesh(o):
    v, f = tri_mesh(o)
    vg = o.vertex_groups[GROUP].index
    mask = np.array([any(g.group == vg for g in x.groups) for x in o.data.vertices])
    f = f[mask[f].all(1)]
    idx, inv = np.unique(f.ravel(), return_inverse=True)
    return v[idx], inv.reshape(-1, 3)


def surface_points(v, f, n=4):
    """Barycentric grid samples on every triangle (spacing <= edge / n)."""
    pts = [v]
    for i in range(n + 1):
        for j in range(n + 1 - i):
            a, b = i / n, j / n
            pts.append(v[f[:, 0]] * (1 - a - b) + v[f[:, 1]] * a + v[f[:, 2]] * b)
    return np.concatenate(pts)


def tree(v, f):
    return BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)


def gap_mm(pa, ta, pb, tb, limit=0.2):
    """Least distance (mm) between two meshes: sample points of each against the other's tree."""
    best = limit
    for pts, t in ((pa, tb), (pb, ta)):
        for p in pts:
            h = t.find_nearest(V(p), best)
            if h[0] is not None and h[3] < best:
                best = h[3]
    return best * 1000


def cartridge(name):
    """Near-eye geometry (cartridge local z > -0.7) and base pin, in cartridge local metres."""
    e = D.objects[name]
    V_, F_, off = [], [], 0
    pin = None
    for o in e.instance_collection.all_objects:
        if o.type != 'MESH':
            continue
        if o.name == 'PV-P60220__001':
            pin = tri_mesh(o)
        if o.get('part_id') not in NEAR_PARTS:
            continue
        v, f = tri_mesh(o)
        f = f[v[f][:, :, 2].max(1) > -0.7]
        V_.append(v)
        F_.append(f + off)
        off += len(v)
    return np.array(e.matrix_world), np.concatenate(V_), np.concatenate(F_), pin


def xf(m, v):
    return v @ m[:3, :3].T + m[:3, 3]


def check():
    import thigh_sweep
    fails = 0
    tmp = D.collections.new('knuckle_web_check')
    bpy.context.scene.collection.children.link(tmp)
    others = [o for o in D.objects if o.type == 'MESH' and o.visible_get()
              and not o.name.startswith('PV-110-') and o.users_collection
              and not any(c.name in ('keep_clear', 'checks', 'chk_tubes') for c in o.users_collection)]
    for h, s in sides():
        o = D.objects[f'PV-110-{h}__001']
        v, f = group_mesh(o)
        sp = surface_points(v, f)
        st = tree(v, f)
        print(f'{h}: skirt {len(f)} tris, Z {v[:, 2].min():.3f}-{v[:, 2].max():.3f}, '
              f'r {np.hypot(v[:, 0] - s * HX, v[:, 1]).min():.3f}-{np.hypot(v[:, 0] - s * HX, v[:, 1]).max():.3f}')
        # Cylinder eyes: +-30 deg about each base pin (local Y), 2 deg steps; pin pulled 0-450 mm along local +Y.
        for st_name in ('outer', 'inner', 'rear'):
            E, cv, cf, pin = cartridge(f'Cartridge {h}-{st_name}')
            worst = (1e9, None)
            for ang in range(-30, 31, 2):
                W = E @ np.array(M.Rotation(math.radians(ang), 4, 'Y'))
                w = xf(W, cv)
                d = gap_mm(sp, st, w[cv[:, 2] > -0.7], tree(w, cf), 0.1)
                worst = min(worst, (d, ang))
            pv, pf = pin
            pworst = (1e9, None)
            for mm in range(0, 451, 10):
                W = E @ np.array(M.Translation((0, mm / 1000, 0)))
                w = xf(W, pv)
                d = gap_mm(sp, st, w, tree(w, pf), 0.1)
                pworst = min(pworst, (d, mm))
            ok = worst[0] >= EYE_MIN and pworst[0] >= PIN_MIN
            fails += not ok
            fmt = lambda d: '>=100' if d > 99.9 else f'{d:.1f}'
            print(f'  {st_name}: eye swing min {fmt(worst[0])} mm at {worst[1]} deg; '
                  f'pin lane min {fmt(pworst[0])} mm at {pworst[1]} mm {"PASS" if ok else "FAIL"}')
        # Static neighbours: nothing may touch the skirt except its own casting.
        lo, hi = v.min(0) - .1, v.max(0) + .1
        near = []
        for q in others:
            bb = np.array([q.matrix_world @ V(c) for c in q.bound_box])
            if (bb.max(0) < lo).any() or (bb.min(0) > hi).any():
                continue
            qv, qf = tri_mesh(q)
            if not len(qf):
                continue
            qt = tree(qv, qf)
            hit = bool(st.overlap(qt))
            d = 0.0 if hit else gap_mm(sp, st, qv, qt, 0.1)
            near.append((d, q.name))
        near.sort()
        bad = [n for d, n in near if d < 5.0]
        fails += bool(bad)
        print('  nearest neighbours mm:', ', '.join(f'{n} {d:.1f}' for d, n in near[:5]) or 'none within 100',
              'FAIL ' + ' '.join(bad) if bad else 'PASS')
        # Thigh: the shared 231-pose sweep on a stand-in copy of the skirt.
        me = D.meshes.new(f'web_{h}')
        H = np.array((s * HX, 0, HZ))
        me.from_pydata((v - H).tolist(), [], f.tolist())
        if hasattr(me, 'calc_loop_triangles'):
            me.calc_loop_triangles()
        t = D.objects.new(f'web_{h}', me)
        t.location = H
        tmp.objects.link(t)
    bpy.context.view_layer.update()
    try:
        thigh_sweep.sweep(type('A', (), {'parts': ['knuckle_web_check'], 'min_mm': THIGH_MIN, 'hinge': None})())
    except RuntimeError as e:
        fails += 1
        print('thigh', e)
    print('CHECK', 'PASS' if not fails else f'FAIL ({fails})')
    if fails:
        sys.exit(1)


# ---------------------------------------------------------------- render
VIEWS = {  # centre, view direction (towards camera), ortho scale, aspect, hidden prefixes
    'knuckle_side': ((1.10, 0.0, 9.05), (1, 0, 0), 2.3, 4 / 3, ()),
    'knuckle_low34': ((1.15, 0.0, 8.95), (.75, 1, -.22), 2.4, 4 / 3, ()),
    'outer_plate': ((1.95, 0.0, 9.55), (1, .55, -.12), 1.7, 4 / 3, ()),
    'latch': ((1.93, 0.0, 9.25), (1, .65, .22), 0.75, 4 / 3, ('PV-510-R',)),
}


def render(out):
    import subprocess, shutil
    S = bpy.context.scene
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    S.world = D.worlds.new('Soft grey')
    S.world.use_nodes = True
    bg = S.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (.68, .70, .77, 1)
    bg.inputs[1].default_value = .29
    S.render.engine = 'CYCLES'
    S.cycles.samples = int(os.getenv('SPP', 32))
    S.cycles.use_denoising = True
    S.cycles.max_bounces = 4
    S.render.pixel_aspect_x = S.render.pixel_aspect_y = 1
    S.render.resolution_percentage = 100
    S.render.film_transparent = True
    S.render.image_settings.color_mode = 'RGBA'
    S.render.image_settings.file_format = 'PNG'
    S.view_settings.view_transform = 'Khronos PBR Neutral'
    S.view_settings.exposure = -.78
    for c in ('keep_clear', 'chk_tubes', 'checks'):
        for o in D.collections[c].all_objects:
            o.hide_render = True
    rig = []
    for n, vec, w, h, p, col in [('Key', (2, -2.4, 1), 2, 1.2, 370, (1, .85, .69)),
                                 ('Fill', (-1.8, 2, 1), 1.5, 3, 280, (.64, .81, 1)),
                                 ('Strip', (-2, -1, -.6), .46, 4, 190, (.87, .95, 1)),
                                 ('Rim', (1, 1, -2), .7, 3, 300, (1, .96, .91)),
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
    magick = shutil.which('magick') or '/opt/homebrew/bin/magick'
    for name in os.getenv('SHOTS', ','.join(VIEWS)).split(','):
        centre, direction, scale, aspect, hide = VIEWS[name]
        hidden = [o for o in D.objects if o.name.startswith(hide) and not o.hide_render] if hide else []
        for o in hidden:
            o.hide_render = True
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
        # Flatten on white paper so daylight through the knuckle zone shows.
        subprocess.run([magick, S.render.filepath, '-background', '#f6f5f2', '-alpha', 'remove',
                        '-alpha', 'off', S.render.filepath], check=True)
        for o in hidden:
            o.hide_render = False
        print('render', S.render.filepath, S.render.resolution_x, S.render.resolution_y)


if MODE == 'build':
    build()
elif MODE == 'check':
    check()
elif MODE == 'pull':
    pull(argv[1:])
elif MODE == 'render':
    render(argv[1])
