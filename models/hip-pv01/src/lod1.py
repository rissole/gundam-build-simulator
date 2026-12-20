"""PV-200 LOD1: a decimated copy of every cartridge mesh, kept in pv200.blend as
'<mesh>.lod1' (fake user). The full meshes stay the source of record.

Build (saves the blend; rerun after any change to the full meshes):
  blender --background pv200.blend --python-exit-code 1 -P src/lod1.py -- build
Export (without 'build' this only swaps each object's mesh for its .lod1 copy in
memory; blender_export.py never saves):
  blender --background pv200.blend --python-exit-code 1 -P src/lod1.py \
    -P ../tools/blender_export.py -- --collection pv200 \
    --out output/hip-pv01-cylinder-lod1.glb --csv output/pv200/triangles-lod1.csv \
    --split PV-207 PV-P60220 --piece-motion rod=pv200_rod ...

Faces no ray can reach from outside the assembled cartridge, at the closed,
neutral and open strokes, are collapsed first and hardest (to 10%); the rest is
quadric-collapsed to the per-part budget. Detail UV0 and COLOR_0 are rebuilt with
kit finish(mesh) and finish_fix.refinish(), so the copies keep the finish contract.
"""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'kit' / 'src')]

NEUTRAL = 1.323
STROKES = (1.323, 1.020, 1.680)
HIDDEN_KEEP = .10
# Triangles per part: 27,900 for the cartridge, 1,200 per pelvis pin.
TARGET = {'PV-201': 4000, 'PV-202': 1600, 'PV-203': 1400, 'PV-204': 5000, 'PV-205': 5000,
          'PV-206': 2000, 'PV-207': 3000, 'PV-208': 900, 'PV-209': 2600, 'PV-402': 2400,
          'PV-P60220': 1200}


def _moves(o):
    """Vertex mask of what travels with the rod (None: nothing, True: everything)."""
    if o['part_id'] in ('PV-203', 'PV-204'):
        return True
    if o['part_id'] == 'PV-207':
        gi = o.vertex_groups['rod'].index
        return [any(g.group == gi for g in v.groups) for v in o.data.vertices]
    if o['part_id'] == 'PV-P60220' and o.matrix_world.translation.z < -NEUTRAL / 2:
        return True
    return None


def _directions(n=32):
    out = []
    for i in range(n):
        z = 1 - (i + .5) / n
        r = math.sqrt(max(0, 1 - z * z))
        a = i * 2.399963
        out.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    return out


def hidden_faces(objs):
    """{mesh: set(polygon index)} of faces hidden at every stroke (all users)."""
    dirs = _directions()
    world = {}
    for o in objs:
        mv = _moves(o)
        base = [o.matrix_world @ v.co for v in o.data.vertices]
        world[o] = (base, mv)
    polys = [(o, p) for o in objs for p in o.data.polygons]
    hidden = {(o, p.index) for o, p in polys}
    for stroke in STROKES:
        dz = -(stroke - NEUTRAL)
        verts, faces, offset, pose = [], [], 0, {}
        for o in objs:
            base, mv = world[o]
            vs = [v + Vector((0, 0, dz)) if (mv is True or (mv and mv[i])) else v for i, v in enumerate(base)]
            pose[o] = vs
            verts += vs
            faces += [[offset + i for i in p.vertices] for p in o.data.polygons]
            offset += len(vs)
        tree = BVHTree.FromPolygons(verts, faces)
        for o, p in polys:
            if (o, p.index) not in hidden:
                continue
            vs = [pose[o][i] for i in p.vertices]
            n = (o.matrix_world.to_3x3() @ p.normal).normalized()
            t = n.orthogonal().normalized()
            u = n.cross(t)
            centre = sum(vs, Vector()) / len(vs)
            pts = [centre] + [centre.lerp(v, .8) for v in vs[:: max(1, len(vs) // 6)]]
            seen = False
            for q in pts:
                q = q + n * 1e-5
                for d in dirs:
                    w = t * d.x + u * d.y + n * d.z
                    if tree.ray_cast(q, w)[0] is None:
                        seen = True
                        break
                if seen:
                    break
            if seen:
                hidden.discard((o, p.index))
    out = {}
    for o, p in polys:
        out.setdefault(o.data, {}).setdefault(p.index, True)
        if (o, p.index) not in hidden:
            out[o.data][p.index] = False
    return {m: {i for i, h in d.items() if h} for m, d in out.items()}


def _tris(mesh):
    return sum(len(p.vertices) - 2 for p in mesh.polygons)


def _collapse(obj, ratio, group=''):
    dg = bpy.context.evaluated_depsgraph_get()
    m = obj.modifiers.new('lod', 'DECIMATE')
    m.decimate_type = 'COLLAPSE'
    m.use_collapse_triangulate = True
    m.ratio = min(1.0, ratio)
    if group:
        m.vertex_group = group
        m.vertex_group_factor = 1.0  # weight 1 collapses first
    dg.update()
    out = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    obj.modifiers.remove(m)
    return out


def transfer_wear(full, lod):
    """Edge wear (COLOR_0 R) from the full mesh: decimated faces are slivers, so
    the narrow-face rule can't find edges on them. A LOD face that lies on a worn
    full-mesh face takes R from the nearest full faces; every other face gets 0."""
    import bmesh
    col = full.color_attributes['COLOR_0'].data
    face_r = [sum(col[i].color[0] for i in p.loop_indices) / p.loop_total for p in full.polygons]
    tree = BVHTree.FromPolygons([v.co for v in full.vertices], [p.vertices for p in full.polygons])
    bm = bmesh.new()
    bm.from_mesh(lod)
    layer = bm.loops.layers.float_color['COLOR_0']
    for f in bm.faces:
        worn = face_r[tree.find_nearest(f.calc_center_median())[2]] > .05
        for l in f.loops:
            r = face_r[tree.find_nearest(l.vert.co)[2]] if worn else 0.0
            old = l[layer]
            l[layer] = (r, old[1], min(1.0, max(0.0, old[2] + .21 * (r - old[0]))), 1.0)
    bm.to_mesh(lod)
    bm.free()


def build_lod(src, hidden, target):
    from finish import finish
    from finish_fix import refinish
    mesh = src.data
    tmp = bpy.data.objects.new('lod_tmp', mesh.copy())
    bpy.context.scene.collection.objects.link(tmp)
    total = _tris(mesh)
    hid = sum(len(mesh.polygons[i].vertices) - 2 for i in hidden)
    if hidden:
        vg = tmp.vertex_groups.new(name='lod_hidden')
        live = {v for p in mesh.polygons if p.index not in hidden for v in p.vertices}
        vg.add([v for p in hidden for v in mesh.polygons[p].vertices if v not in live], 1.0, 'REPLACE')
        keep = total - hid + HIDDEN_KEEP * hid
        first = _collapse(tmp, keep / total, 'lod_hidden')
        old = tmp.data
        tmp.data = first
        bpy.data.meshes.remove(old)
    for _ in range(3):
        now = _tris(tmp.data)
        if now <= target * 1.03:
            break
        nxt = _collapse(tmp, target / now)
        old = tmp.data
        tmp.data = nxt
        bpy.data.meshes.remove(old)
    if 'lod_hidden' in tmp.vertex_groups:
        tmp.vertex_groups.remove(tmp.vertex_groups['lod_hidden'])
    lod = tmp.data
    bpy.data.objects.remove(tmp)
    # Collapse can leave zero-area or doubled faces; the glTF exporter drops them.
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(lod)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(lod)
    bm.free()
    if lod.validate(clean_customdata=False):
        print('LOD cleaned', mesh.name)
    finish(lod)
    refinish(src, lod, edge_min=.5)
    transfer_wear(src.data, lod)
    name = mesh.name + '.lod1'
    if name in bpy.data.meshes:
        bpy.data.meshes.remove(bpy.data.meshes[name])
    lod.name = name
    lod.use_fake_user = True
    return total, hid, _tris(lod)


def build():
    objs = [o for o in bpy.data.collections['pv200'].objects if o.type == 'MESH']
    hidden = hidden_faces(objs)
    done = set()
    rows = []
    for o in sorted(objs, key=lambda o: o.name):
        if o.data in done:
            continue
        done.add(o.data)
        total, hid, tris = build_lod(o, hidden[o.data], TARGET[o['part_id']])
        rows.append((o.name, total, hid, tris))
        print(f'LOD {o.name:16} full {total:6} hidden {hid:6} lod1 {tris:6}')
    print('LOD total full', sum(r[1] for r in rows), 'lod1 mesh triangles', sum(r[3] for r in rows))
    bpy.ops.wm.save_mainfile()


def swap():
    for o in bpy.data.collections['pv200'].objects:
        if o.type == 'MESH':
            o.data = bpy.data.meshes[o.data.name + '.lod1']


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if args[:1] == ['build']:
    build()
else:
    swap()
