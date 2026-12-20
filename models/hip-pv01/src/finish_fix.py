"""PV-200 finish at PV scale (review 2026-12-21) and the rail's coplanar end faces.

Run on pv200.blend (saves it):
  blender --background pv200.blend --python-exit-code 1 -P src/finish_fix.py
lod1.py imports refinish() for the decimated copies, after kit finish(mesh).

Contract kept (models/kit/README.md): UV0 "Detail" is the kit's dominant-axis
projection, COLOR_0 R = edge-wear susceptibility, G = cavity, B = grime, A = 1.
- UV0 repeats 2.3x the kit's 2/m: the Ø140 barrel is 0.43x the kit's Ø328 cylinder.
- Ground and polished faces (rod chrome, eye balls, pelvis pin steel) sample one
  quiet texel of surface.png (pits .11, dust .11, grain .5): UV0 is constant on
  them, so grain, bump and pits are flat. R = 0. The contract has no grain channel.
- R only on narrow transition faces (< 5 mm, the kit's 12 mm at PV scale) at a
  real convex edge (> 0.30 rad, so cylinder facets don't count); 0 on face
  interiors. Ring edges about the rod axis or an eye axis (flanges, collars,
  eye faces) carry 0.55x.
- B is the kit grime with the new R term. G is unchanged.
"""
import bmesh, bpy, math

UV_SCALE = 2.3
QUIET = (0.83545, 0.23975)  # texel (855, 245) of models/kit/textures/surface.png, Blender UV
EDGE_MIN = 0.30
BAND = 0.005
RING = 0.55
EYES = ((0.0, 0.0, 0.0), (0.0, 0.0, -1.323))
RAIL = 'pv200_rail_capped'  # cap_rail moves geometry: run once


def _group_faces(obj, bm, group, materials):
    gi = obj.vertex_groups[group].index
    dl = bm.verts.layers.deform.active
    names = [m.name if m else '' for m in obj.data.materials]
    return {f for f in bm.faces if names[f.material_index] in materials
            and dl and all(gi in v[dl] for v in f.verts)}


def smooth_faces(obj, bm):
    """Ground or polished faces: grain and wear off."""
    part = obj['part_id']
    names = [m.name if m else '' for m in obj.data.materials]
    if part == 'PV-203':
        return {f for f in bm.faces if names[f.material_index] == 'K.Chrome'}
    if part in ('PV-204', 'PV-205'):
        return _group_faces(obj, bm, 'ball', {'K.Steel'})
    if part == 'PV-P60220':
        return _group_faces(obj, bm, 'pin', {'K.Steel'})
    return set()


def _ring(e):
    a, b = (v.co for v in e.verts)
    t = b - a
    if t.length < 1e-7:
        return False
    t.normalize()
    m = (a + b) / 2
    r = m.copy(); r.z = 0
    if r.length > .02 and abs(t.z) < .2 and abs(t.dot(r.normalized())) < .2:
        return True
    for c in EYES:
        rel = m - type(m)(c)
        rel.y = 0
        if .02 < rel.length < .12 and abs(t.y) < .2 and abs(t.dot(rel.normalized())) < .2:
            return True
    return False


def refinish(obj, mesh=None, edge_min=EDGE_MIN):
    """Rewrite UV0 and COLOR_0 R/B of obj's mesh (or `mesh`, using obj's groups).
    Decimated copies pass a higher edge_min so their coarser cylinder facets stay clean."""
    mesh = mesh or obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    uv = bm.loops.layers.uv['Detail']
    col = bm.loops.layers.float_color['COLOR_0']
    keep = smooth_faces(obj, bm)
    convex = {e: max(0.0, e.calc_face_angle_signed(0)) if e.is_manifold else 0.0 for e in bm.edges}
    wear = {}
    for e, a in convex.items():
        if a >= edge_min:
            wear[e] = min(1.0, a * 2.3 + .25) * (RING if _ring(e) else 1.0)
    s = 2 * UV_SCALE
    for f in bm.faces:
        n = f.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        a, c = (axis + 1) % 3, (axis + 2) % 3
        strip = 2 * f.calc_area() / max(1e-6, f.calc_perimeter()) < BAND
        for l in f.loops:
            v = l.vert
            if f in keep:
                r = 0.0
                l[uv].uv = QUIET
            else:
                r = max((wear.get(e, 0.0) for e in v.link_edges), default=0.0) if strip else 0.0
                l[uv].uv = (v.co[a] * s + .19 * axis, v.co[c] * s + .39 * axis)
            old = l[col]
            grime = min(1.0, max(0.0, old[2] + .21 * (r - old[0])))
            l[col] = (r, old[1], grime, 1.0)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh.color_attributes.active_color = mesh.color_attributes['COLOR_0']
    mesh.uv_layers.active = mesh.uv_layers['Detail']
    return len(keep)


def _islands(bm):
    lab, k = {}, 0
    for f in bm.faces:
        if f in lab:
            continue
        st = [f]
        while st:
            x = st.pop()
            if x in lab:
                continue
            lab[x] = k
            st.extend(y for e in x.edges for y in e.link_faces if y not in lab)
        k += 1
    return lab


def _overlap(p, q):
    """Some sample point of face p lies inside coplanar face q."""
    from mathutils.geometry import intersect_point_tri
    tris = [(q.verts[0].co, q.verts[j].co, q.verts[j + 1].co) for j in range(1, len(q.verts) - 1)]
    c = p.calc_center_median()
    return any(intersect_point_tri(x, *t) for x in [c] + [c.lerp(v.co, .8) for v in p.verts] for t in tris)


def cap_rail(obj, offset=.0003, band=.0015):
    """PV-207's outward box faces that lie flush on another box's face of the same
    rail (end block on the slide, tongue on the rod strip) render as black voids
    and z-fight in game. Stand the smaller box's side proud by `offset`."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    lab = _islands(bm)
    area = {}
    for f in bm.faces:
        area[lab[f]] = area.get(lab[f], 0) + f.calc_area()
    planes = {}
    for f in bm.faces:
        n = f.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        if abs(n[axis]) < .999 or f.calc_area() < 1e-4:  # 100 mm2
            continue
        planes.setdefault((axis, n[axis] > 0, round(f.verts[0].co[axis] * 1e5)), []).append(f)
    moves = set()
    for (axis, pos, d), fs in planes.items():
        for i, p in enumerate(fs):
            for q in fs[i + 1:]:
                if lab[p] == lab[q]:
                    continue
                if not (_overlap(p, q) or _overlap(q, p)):
                    continue
                cover = p if area[lab[p]] < area[lab[q]] else q
                # Only faces looking away from the rail's centre plane (Y = 0) are seen.
                c = cover.calc_center_median()
                if axis == 1 and (c.y > 0) != pos:
                    continue
                moves.add((lab[cover], axis, 1 if pos else -1, cover.verts[0].co[axis]))
    done = []
    for isl, axis, sign, plane in moves:
        for v in {v for f in bm.faces if lab[f] == isl for v in f.verts}:
            if sign * (v.co[axis] - plane) > -band:
                v.co[axis] += sign * offset
        done.append((isl, 'XYZ'[axis], sign, round(plane * 1000, 2)))
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    return done


if __name__ == '__main__':
    coll = bpy.data.collections['pv200']
    seen = set()
    for o in sorted(coll.objects, key=lambda o: o.name):
        if o.type != 'MESH' or o.data in seen:
            continue
        seen.add(o.data)
        if o['part_id'] == 'PV-207' and not o.data.get(RAIL):
            print('rail', cap_rail(o))
            o.data[RAIL] = 1
        print(o.name, 'smooth faces', refinish(o))  # idempotent
    bpy.ops.wm.save_mainfile()
    print('saved')
