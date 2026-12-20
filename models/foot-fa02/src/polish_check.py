"""Checks for polish.py. Headless, read-only:
  blender --background models/foot-fa02/foot-fa02.blend -P models/foot-fa02/src/polish_check.py
Large-face normal bend (review r3 metric: faces > 0.02 m2), edge-wear share, envelope,
closed meshes, the fender skin and its 5 mm to the FA-100 rail heads, and the outer
guard vent against the static LG-01 context.
"""
import math, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.layer_collection.children['context'].exclude = False
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
ARMOUR = ('FA-400', 'FA-401-L', 'FA-402', 'FA-403-L', 'FA-404-L')


def world_bvh(o):
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    m = o.matrix_world
    v = [m @ x.co for x in me.vertices]
    tris = [tuple(t.vertices) for t in me.loop_triangles] if me.loop_triangles else None
    if tris is None:
        me.calc_loop_triangles()
        tris = [tuple(t.vertices) for t in me.loop_triangles]
    bvh = BVHTree.FromPolygons(v, tris, all_triangles=True)
    oe.to_mesh_clear()
    return bvh, v


for pid in ARMOUR:
    o = bpy.data.objects[pid + '__001']
    me = o.data
    tot = bad = mx = mx_any = 0.
    for p in me.polygons:
        d = max(math.degrees(p.normal.angle(me.corner_normals[i].vector, 0)) for i in p.loop_indices)
        if p.area >= .0005:
            mx_any = max(mx_any, d)
        if p.area < .02:
            continue
        tot += p.area
        mx = max(mx, d)
        bad += p.area if d > 3 else 0
    col = me.color_attributes['COLOR_0'].data
    hi = sum(p.area for p in me.polygons if sum(col[i].color[0] for i in p.loop_indices) / p.loop_total > .3)
    allarea = sum(p.area for p in me.polygons)
    bm = bmesh.new()
    bm.from_mesh(me)
    open_edges = sum(not e.is_manifold for e in bm.edges)
    bm.free()
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    lo = [min((o.matrix_world @ Vector(b))[i] for b in o.bound_box) * 1000 for i in range(3)]
    hi_ = [max((o.matrix_world @ Vector(b))[i] for b in o.bound_box) * 1000 for i in range(3)]
    print(f'{pid}: big faces {tot:.2f} m2, bend max {mx:.2f} deg, >3 deg share {bad / max(tot, 1e-9):.2f}; '
          f'faces >= 5 cm2 bend max {mx_any:.2f}; R>.3 area share {hi / allarea:.4f}; open edges {open_edges}; '
          f'tris {tris}; bbox {[round(x) for x in lo]} {[round(x) for x in hi_]}')

# Fender skin: rays from outside must meet the plate at |X| 730 over the old relief.
plate = bpy.data.objects['FA-401-L__001']
pbvh, _ = world_bvh(plate)
miss = []
for s in (-1, 1):
    for y in range(1066, 1136, 6):
        for z in range(270, 660, 15):
            hit = pbvh.ray_cast(Vector((s * .80, y / 1000, z / 1000)), Vector((-s, 0, 0)), .2)
            if hit[0] is None or abs(abs(hit[0].x) - .730) > .0005:
                miss.append((s, y, z, None if hit[0] is None else round(hit[0].x * 1000, 1)))
            # From inside the pocket the floor sits at |X| 720.
            hin = pbvh.ray_cast(Vector((s * .69, y / 1000, z / 1000)), Vector((s, 0, 0)), .1)
            if 1074 <= y <= 1126 and 280 <= z <= 640 and (hin[0] is None or abs(abs(hin[0].x) - .720) > .0005):
                miss.append(('pocket', s, y, z, None if hin[0] is None else round(hin[0].x * 1000, 1)))
print('fender skin rays: %d misses' % len(miss), miss[:6])
for n in ('FA-100-A.001 Rear rail with positive-X ledge', 'FA-100-B.001 Rear rail with negative-X ledge'):
    rail = bpy.data.objects[n]
    oe = rail.evaluated_get(dg)
    me = oe.to_mesh()
    heads = [rail.matrix_world @ v.co for v in me.vertices]
    heads = [p for p in heads if abs(p.x) > .700 and p.z > .256]
    best = min(pbvh.find_nearest(p)[3] for p in heads)
    # Lift the plate 0..450 mm: heads move down relative to it.
    lift = min(pbvh.find_nearest(p - Vector((0, 0, d / 1000)))[3] for p in heads for d in range(0, 451, 10))
    oe.to_mesh_clear()
    print(f'{n.split(" ")[0]} heads to plate: rest {best * 1000:.2f} mm, over +Z lift 0-450 {lift * 1000:.2f} mm')

# Vent pieces of FA-404-L against the static context (cradle-fixed guard, rest pose).
guard = bpy.data.objects['FA-404-L__001']
gb = bmesh.new()
gb.from_mesh(guard.data)
gb.verts.ensure_lookup_table()
vent_v = [guard.matrix_world @ v.co for v in gb.verts if abs(v.co.x) < .7095 and .30 < v.co.y < .70 and .79 < v.co.z < .97]
gb.free()
print('vent back verts', len(vent_v), 'min |X| %.1f' % (min(abs(p.x) for p in vent_v) * 1000))
near = []
for o in bpy.data.collections['context'].all_objects:
    if o.type != 'MESH':
        continue
    bvh, _ = world_bvh(o)
    d = min(bvh.find_nearest(p)[3] if bvh.find_nearest(p)[3] is not None else 9 for p in vent_v)
    near.append((d * 1000, o.name))
near.sort()
print('vent back nearest context:', [(round(d, 1), n) for d, n in near[:4]])
gbvh, _ = world_bvh(guard)
hits = []
for o in bpy.data.collections['context'].all_objects:
    if o.type == 'MESH':
        bvh, _ = world_bvh(o)
        if bvh.overlap(gbvh):
            hits.append(o.name)
print('FA-404-L overlaps context:', hits)
