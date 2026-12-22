"""FA-02 ankle core: simple parts and hardware (Opus pass 08a, 2026-12-22).

  blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 \
      -P models/foot-fa02/src/ankle_hardware.py

Adds `ankle` > `ankle-hardware`: 20 parts (FA-202..209 x2, FA-221-A x2, FA-222-A x2)
and 32 fasteners seated on the `holes` records Astra left on FA-200/201/220 (08a).
Runs on the e7a216b blend (Astra 08a) and includes the review r1 fixes
(output/core/review-08a-r1.md). Machining in the same pass (the script refuses a scene that
already has it):
  - FA-103 cheeks: four O26 x 50 cap taps along X at Y +-92, Z 942 (2 mm entry chamfers).
  - FA-103 longeron: the pitch eye-pin port O76 -> O92 inside a lug r72 -> r80 (34 mm of steel
    under the bore, 20 over the FA-100 rail; flush with both longeron faces), so A's keeper set
    (r 44) leaves -X through it.
  - FA-200 roll bosses: O134 x 15 head counterbores, so the FA-203 head seats at Y +-360
    as the 08a spec places it (Astra's bosses end at +-375).
  - FA-220-A/B keeper taps O12 -> O12.4 x 30 (the kit M12 shank, r 6.00, crossed the 24-sided
    O12 bore); B's moves from 41 to 32 above its pin axis (old hole plugged), so one round-hole
    FA-222-A fits both. A 32 tap leaves 0.8 mm of (hidden) wall to the O50 pin bore.
  - FA-401-L upper plate: the outer notch edge X -625 (Y 300..409) is opened to X -632 and
    carried back to Y 170, so the plate lifts clear of clevis B, its eye pin, keeper and screw
    at every pitch (the review asked for Y 220; at -20 deg B's land reaches back to Y 180).
  - The shared kit mesh H-24070 (09La soles and these clevis bolts) gets K.Steel head faces.
  Hole records follow each cut. Saves the blend. Run src/ankle_hardware_check.py and the
  shared checks after it.
World metres in code, mm in comments. Left foot, +X inner, +Y forward, +Z up, C (0,0,1).

Instance ids are the pending FA-01 ids of design/game/fa02-identity-switch-plan.md.
`__001` is the -X / -Y part. In each bolt pair the lower id takes the -X hole on A, B, D
(else -Y), the -Y hole on the pitch caps and the -Z hole on the roll caps. Washers sit on
the land (origin = `seat`, local +Z = `axis`); their bolt shares `seat` and `axis` and
has its origin one washer thickness up the axis.
"""
import ast, bmesh, bpy, math, sys
from math import pi, cos, sin, asin, sqrt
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

for source, names in [('soles_shells', 'activate apply'),
                      ('polish', '_hash _noise scatter planes refinish plane_normals')]:
    lib = ast.parse((HERE / 'src' / (source + '.py')).read_text())
    lib.body = [n for n in lib.body if (isinstance(n, ast.FunctionDef) and n.name in names.split())
                or (source == 'polish' and isinstance(n, ast.Assign) and 'EDGE_MIN' in ast.unparse(n))]
    exec(compile(lib, source, 'exec'))

if 'ankle-hardware' in D.collections and len(D.collections['ankle-hardware'].objects):
    sys.exit('FAIL ankle-hardware already built (refusing to build twice)')


def kmat(name):
    return next(m for m in D.materials if m.name == name and m.library is None)


# ---------------------------------------------------------------- mesh helpers (mm)
def revolve(loop, n, phase=0.0):
    """Closed solid of revolution about local Z. loop: closed (r, z) polygon; r = 0 is a pole."""
    bm = bmesh.new()
    rings = []
    for r, z in loop:
        if r < 1e-9:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * cos(2 * pi * i / n + phase), r * sin(2 * pi * i / n + phase), z))
                          for i in range(n)])
    for k in range(len(rings)):
        a, b = rings[k], rings[(k + 1) % len(rings)]
        if len(a) == 1 and len(b) == 1:
            continue
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    return bm


def prism(outline, z0, z1, bevel=0.0):
    """Closed solid extruding a simple (u, v) outline along local Z from z0 to z1."""
    bm = bmesh.new()
    lo = [bm.verts.new((u, v, z0)) for u, v in outline]
    hi = [bm.verts.new((u, v, z1)) for u, v in outline]
    n = len(outline)
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bevel:
        caps = [e for e in bm.edges if all(abs(v.co.z - z0) < 1e-6 for v in e.verts)
                or all(abs(v.co.z - z1) < 1e-6 for v in e.verts)]
        bmesh.ops.bevel(bm, geom=caps, offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
    return bm


def box(x0, x1, y0, y1, z0, z1):
    return prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def turned(bm, M):
    bm.transform(M)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def mesh(bm, name):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def boolean(me, cutter, op):
    """Exact boolean of two mm meshes; returns the new mesh (inputs removed)."""
    a, b = D.objects.new('tmp_a', me), D.objects.new('tmp_b', cutter)
    sc.collection.objects.link(a)
    sc.collection.objects.link(b)
    mod = a.modifiers.new('b', 'BOOLEAN')
    mod.operation, mod.solver, mod.object = op, 'EXACT', b
    new = D.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    D.objects.remove(a)
    D.objects.remove(b)
    D.meshes.remove(me)
    D.meshes.remove(cutter)
    return new


def polar(shapes, n=192):
    """Outline of a star-shaped union (about the origin) of discs (cx, cy, r) and boxes ('box', hx, hy)."""
    out = []
    for i in range(n):
        t = 2 * pi * i / n
        ux, uy = cos(t), sin(t)
        best = 0.0
        for s in shapes:
            if s[0] == 'box':
                _, hx, hy = s
                best = max(best, min(hx / abs(ux) if abs(ux) > 1e-12 else 1e9,
                                     hy / abs(uy) if abs(uy) > 1e-12 else 1e9))
            else:
                cx, cy, r = s
                b = ux * cx + uy * cy
                disc = b * b - (cx * cx + cy * cy - r * r)
                if disc >= 0:
                    best = max(best, b + sqrt(disc))
        out.append((best * ux, best * uy))
    return out


def stadium(y, z0, z1, r, n=16):
    """Outline (y, z) of a slot between centres (y, z0) and (y, z1), z0 > z1."""
    pts = [(y + r * cos(pi * i / n), z0 + r * sin(pi * i / n)) for i in range(n + 1)]
    pts += [(y - r * cos(pi * i / n), z1 - r * sin(pi * i / n)) for i in range(n + 1)]
    return pts


# Rotations taking a local Z-authored solid onto local X / Y.
ZtoX = Matrix.Rotation(pi / 2, 4, 'Y')      # +Z -> +X
ZtoNX = Matrix.Rotation(-pi / 2, 4, 'Y')    # +Z -> -X
ZtoY = Matrix.Rotation(-pi / 2, 4, 'X')     # +Z -> +Y
ZtoNY = Matrix.Rotation(pi / 2, 4, 'X')     # +Z -> -Y
# prism() extrudes along Z with the outline in (x, y); these map it to the plates' frames.
YZ_ALONG_X = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # (u, v, w) -> (w, u, v)
XZ_ALONG_Y = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # (u, v, w) -> (u, -w, v)


def solid(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    ok = all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True) > 0
    bm.free()
    return ok


# ---------------------------------------------------------------- part meshes (local, mm)
def m_pitch_bushing():   # FA-204: 120/150 x 140, along X, centre at the bushing middle
    c = 1.0                                     # 24 sides: ID corners r 60.4 put its flats 0.085 off the pin
    ri, ro, h = 60.4, 74.85, 70
    loop = [(ri + c, -h), (ro - c, -h), (ro, -h + c), (ro, h - c), (ro - c, h), (ri + c, h), (ri, h - c), (ri, -h + c)]
    return turned(revolve(loop, 24), ZtoX)


def m_pitch_washer():    # FA-206: 122/170 x 8
    ri, ro, h, c = 61.0, 85.0, 4.0, .5
    loop = [(ri + c, -h), (ro - c, -h), (ro, -h + c), (ro, h - c), (ro - c, h), (ri + c, h), (ri, h - c), (ri, -h + c)]
    return turned(revolve(loop, 24), ZtoX)


def m_pitch_pin():       # FA-202 (-X copy): journal O120 X -300..-525, head O156 x 25 to -550, flat at Z -66
    loop = [(0, 0), (57.8, 0), (59.8, 2), (59.8, 225), (77, 225), (78, 226), (78, 249), (77, 250), (0, 250)]
    bm = revolve(loop, 48)
    bm.transform(Matrix.Translation((0, 0, -125)))
    me = mesh(turned(bm, ZtoNX), 'pin')             # head toward -X, middle at the origin
    return boolean(me, mesh(box(-130, -95, -100, 100, -100, -66), 'cut'), 'DIFFERENCE')


def m_pitch_cap():       # FA-208 (-X copy): plate X -570..-550 on the cheek face, tongue keys the head flat
    """20 thick over the head; 30 mm lands (X -580..-550) at the two bolts with O46 x 20 spot faces,
    so the washers seat at X -560 and the M24 x 60 heads end at -579.3 (recessed, as the spec says)."""
    out = polar([(0, 0, 100), (92, -58, 30), (-92, -58, 30)], 96)
    me = mesh(turned(prism(out, -10, 10, bevel=1.5), YZ_ALONG_X), 'cap')
    zf, r = -66.4, 79.4
    a = asin(-zf / r)
    seg = [(r * cos(-a - (pi - 2 * a) * i / 12), r * sin(-a - (pi - 2 * a) * i / 12)) for i in range(13)]
    me = boolean(me, mesh(turned(prism(seg, 9.9, 25, bevel=.6), YZ_ALONG_X), 'tongue'), 'UNION')
    for y in (-92, 92):
        boss = turned(revolve([(0, 9.9), (30, 9.9), (30, 18.5), (28.5, 20), (0, 20)], 32), ZtoNX)   # x -9.9..-20
        boss.transform(Matrix.Translation((0, y, -58)))
        me = boolean(me, mesh(boss, 'land'), 'UNION')
        face = turned(revolve([(0, 0), (23, 0), (23, 21), (0, 21)], 24), ZtoNX)      # x 0..-21: floor X -560
        thru = turned(revolve([(0, -11), (13, -11), (13, 1), (0, 1)], 24), ZtoNX)    # x +11..-1
        for part in (face, thru):
            part.transform(Matrix.Translation((0, y, -58)))
            me = boolean(me, mesh(part, 'hole'), 'DIFFERENCE')
    return me


def m_roll_bushing():    # FA-205: 100/130 x 100, along Y
    ri, ro, h, c = 50.35, 64.8, 50, 1.0         # 24 sides: ID flats 0.07 off the pin
    loop = [(ri + c, -h), (ro - c, -h), (ro, -h + c), (ro, h - c), (ro - c, h), (ri + c, h), (ri, h - c), (ri, -h + c)]
    return turned(revolve(loop, 24), ZtoY)


def m_roll_washer():     # FA-207: 102/150 x 8
    ri, ro, h, c = 51.0, 75.0, 4.0, .5
    loop = [(ri + c, -h), (ro - c, -h), (ro, -h + c), (ro, h - c), (ro - c, h), (ri + c, h), (ri, h - c), (ri, -h + c)]
    return turned(revolve(loop, 24), ZtoY)


def m_roll_pin():        # FA-203 (-Y copy): journal O100 Y -110..-360, head O130 x 25 to -385, flat at X +55
    loop = [(0, 0), (47.85, 0), (49.85, 2), (49.85, 250), (64, 250), (65, 251), (65, 274), (64, 275), (0, 275)]
    bm = revolve(loop, 48)
    bm.transform(Matrix.Translation((0, 0, -137.5)))
    me = mesh(turned(bm, ZtoNY), 'pin')
    return boolean(me, mesh(box(55, 100, -150, -110, -100, 100), 'cut'), 'DIFFERENCE')


def m_roll_cap():        # FA-209 (-Y copy): Y -405..-375, head pocket O134 x 10 keyed at X +55.4, M24 counterbores
    out = polar([(0, 0, 78), ('box', 34, 110), (0, 110, 34), (0, -110, 34)], 96)
    me = mesh(turned(prism(out, -15, 15, bevel=1.5), XZ_ALONG_Y), 'cap')   # prism +w -> -Y: outer face at -15
    r, xf = 67.0, 55.4
    a = math.acos(xf / r)
    d = [(r * cos(a + (2 * pi - 2 * a) * i / 32), r * sin(a + (2 * pi - 2 * a) * i / 32)) for i in range(33)]
    pocket = turned(prism(d, -5, -16), XZ_ALONG_Y)            # y +5..+16 toward the ring
    me = boolean(me, mesh(pocket, 'pocket'), 'DIFFERENCE')
    for z in (-110, 110):
        cb = turned(revolve([(0, -5), (23, -5), (23, 16), (0, 16)], 24), ZtoNY)   # y +5..-16: floor at Y -385
        th = turned(revolve([(0, -16), (13, -16), (13, -4), (0, -4)], 24), ZtoNY)  # y +4..+16 into the land
        for part in (cb, th):
            part.transform(Matrix.Translation((0, 0, z)))
            me = boolean(me, mesh(part, 'hole'), 'DIFFERENCE')
    return me


def m_eye_pin():         # FA-221-A (A copy): O50 from the tip X -470 to the ear face -606, head O64 x 6 to -612
    loop = [(0, 0), (22.9, 0), (24.9, 2), (24.9, 136), (31.4, 136), (32, 136.6), (32, 141.4), (31.4, 142), (0, 142)]
    bm = revolve(loop, 32)
    bm.transform(Matrix.Translation((0, 0, -70)))
    me = mesh(turned(bm, ZtoNX), 'pin')               # origin on the eye centre (X -540)
    return boolean(me, mesh(box(-74, -66, -40, 40, -40, -19), 'flat'), 'DIFFERENCE')   # keeper flat, r 19


def m_keeper():          # FA-222-A (A copy): origin on its tap (u 32 from the pin axis), mid-thickness X -611
    """10 thick on the ear face (X -606..-616). Its edge sits 0.3 mm off the head flat (no turning) and a
    4 mm lip flush with its outer face covers the head (X -612..-616, u 13..19.8), so the pin can't
    back out -X while the keeper leaves straight -X. Round O13 hole at u 32 (A's and B's taps); the
    keeper ends at u 44, so with its screw and washer it passes the O92 longeron port (r 46)."""
    edge = 12.7                                             # u 19.3
    out = [(22, edge), (-22, edge), (-12, 0)] + [(-12 * cos(pi * i / 16), -12 * sin(pi * i / 16))
                                                 for i in range(1, 16)] + [(12, 0)]
    me = mesh(turned(prism(out, -5, 5, bevel=.8), YZ_ALONG_X), 'keeper')
    lip = turned(prism([(-16, edge - .5), (16, edge - .5), (16, 19), (-16, 19)], -5, -1, bevel=.4), YZ_ALONG_X)
    me = boolean(me, mesh(lip, 'lip'), 'UNION')
    hole = turned(revolve([(0, -7), (6.5, -7), (6.5, 7), (0, 7)], 24), ZtoX)
    return boolean(me, mesh(hole, 'hole'), 'DIFFERENCE')


def finished(me, name, material):
    """mm -> m, weld, kit finish and weighted normals (as 08a's done()); one mesh per part id."""
    me.transform(Matrix.Scale(.001, 4))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(kmat(material))
    finish(me)
    o = O.new('tmp_wn', me)
    sc.collection.objects.link(o)
    m = o.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    m.keep_sharp = True
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=m.name)
    D.objects.remove(o)
    me.name = name
    assert solid(me), name + ' is not a closed solid'
    return me


# ---------------------------------------------------------------- machining of FA-103 and FA-200
def edit_object(o, ops, solver='MANIFOLD'):
    """Boolean (operation, mm mesh in world coords) onto an object's mesh in place (cradle_cuts)."""
    inv = o.matrix_world.inverted() @ Matrix.Scale(.001, 4)
    for op, m in ops:
        m.transform(inv)
        tmp = D.objects.new('die', m)
        sc.collection.objects.link(tmp)
        mod = o.modifiers.new('fix', 'BOOLEAN')
        mod.operation, mod.solver, mod.object = op, solver, tmp
        for other in [x for x in o.modifiers if x != mod]:   # FA-103's WEIGHTED_NORMAL off during the cut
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


def tap_cutter(p, axis, r, depth, cham):
    """Tap from point p on a face, into the part against `axis` (outward), with a 45 deg entry chamfer."""
    loop = [(0, 0), (r, 0), (r, depth - cham), (r + 2 * cham, depth + cham), (0, depth + cham)]
    bm = revolve(loop, 24)
    rot = {(1, 0, 0): ZtoX, (-1, 0, 0): ZtoNX, (0, 1, 0): ZtoY, (0, -1, 0): ZtoNY}[tuple(int(round(c)) for c in axis)]
    bm.transform(Matrix.Translation(V(p) * 1000 - V(axis) * depth) @ rot)
    return mesh(bm, 'tap')


cheek = O['FA-103__001']
ring = O['FA-200__001']
CHEEK_TAPS = [(s * .550, y, .942) for s in (-1, 1) for y in (-.092, .092)]


def cheek_tapped():
    from mathutils.bvhtree import BVHTree
    me = cheek.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    W = cheek.matrix_world
    t = BVHTree.FromPolygons([W @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    cheek.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    return t.ray_cast(V((.600, .092, .942)), V((-1, 0, 0)), .2)[3] > .07   # past the 50 mm face


if cheek_tapped():
    sys.exit('FAIL FA-103 cheeks are already tapped (refusing to cut twice)')
print('FA-103 verts before', len(cheek.data.vertices))
EYE_A = V((-540, 850, 540))


def ring_x(x, r, n=48):  # circle about A's pin axis in the plane X = x (cradle_cuts phase)
    return [(x, EYE_A.y + r * cos(2 * pi * i / n), EYE_A.z + r * sin(2 * pi * i / n)) for i in range(n)]


def loft(rings, e=0):
    """Closed solid through equal-count planar rings (capped ends), optional bevel (cradle_cuts)."""
    n = len(rings[0])
    bm = bmesh.new()
    vs = [bm.verts.new(p) for r in rings for p in r]
    bm.faces.new(vs[:n][::-1])
    bm.faces.new(vs[-n:])
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n
        for i in range(n):
            bm.faces.new((vs[a + i], vs[a + (i + 1) % n], vs[b + (i + 1) % n], vs[b + i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if e:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=e, segments=1, affect='EDGES', clamp_overlap=True)
    return mesh(bm, 'loft')


# Taps 50 deep: the recessed M24 x 60 (washer at X +-560) ends at +-504, 4 short of the bottom.
ops = [('DIFFERENCE', tap_cutter(p, (1 if p[0] > 0 else -1, 0, 0), 13, 50, 2)) for p in CHEEK_TAPS]
# Port: lug r80 flush with the longeron faces (X -682..-627), O92 bore with 3 mm chamfers both faces.
ops += [('UNION', loft([ring_x(-682, 80), ring_x(-627, 80)], e=3)),
        ('DIFFERENCE', loft([ring_x(-700, 46), ring_x(-610, 46)])),
        ('DIFFERENCE', loft([ring_x(-690, 57), ring_x(-676, 43)])),
        ('DIFFERENCE', loft([ring_x(-633, 43), ring_x(-620, 56)]))]
edit_object(cheek, ops)
bm = bmesh.new()
bm.from_mesh(cheek.data)
zone = lambda v: ((abs(abs(v.co.x) - .53) < .03 and abs(abs(v.co.y) - .092) < .03 and abs(v.co.z - .942) < .03)
                  or (-.70 < v.co.x < -.61 and abs(v.co.y - .850) < .09 and abs(v.co.z - .540) < .09))
bmesh.ops.dissolve_degenerate(bm, dist=2e-5, edges=[e for e in bm.edges if all(zone(v) for v in e.verts)])
for f in bm.faces:
    f.smooth = True
bm.to_mesh(cheek.data)
bm.free()
finish(cheek.data)
print('FA-103 verts after', len(cheek.data.vertices), 'wear strips', refinish(cheek.data),
      'modifiers', [m.type for m in cheek.modifiers])
assert not cheek.data.has_custom_normals

def rework(o, cuts, solver='MANIFOLD'):
    """Boolean cuts on an 08a part whose weighted normals are baked: clear, cut, finish, re-bake."""
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    edit_object(o, cuts, solver)
    for p in o.data.polygons:
        p.use_smooth = True
    finish(o.data)
    m = o.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    m.keep_sharp = True
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=m.name)
    assert solid(o.data), o.name


# FA-200: counterbores for the FA-203 heads, Y +-360..375 (mouth chamfer 1 mm)
cuts = []
for s in (-1, 1):
    bm = revolve([(0, 360), (67, 360), (67, 374), (68.5, 375.5), (68.5, 390), (0, 390)], 64)
    bm = turned(bm, ZtoY if s > 0 else ZtoNY)
    bm.transform(Matrix.Translation((0, 0, 1000)))
    cuts.append(('DIFFERENCE', mesh(bm, 'cbore')))
rework(ring, cuts)
holes = list(ring['holes'])
for i in range(0, len(holes), 8):
    if abs(holes[i + 6] - .100) < 1e-6 and abs(abs(holes[i + 1]) - .375) < 1e-6:   # outer O100 roll bores
        s = 1 if holes[i + 1] > 0 else -1
        holes[i + 1], holes[i + 7] = s * .360, .140
        holes += [0, s * .375, 1.0, 0, s, 0, .134, .015]
ring['holes'] = holes
print('FA-200 polys', len(ring.data.polygons), 'holes', len(holes) // 8)

# FA-220-A/B keeper taps O12 -> O12.4 x 30: the kit M12 shank (r 6.00) crossed the O12 24-gon bore
# (flats r 5.94); O12.4 clears it by 0.15. B's tap moves 41 -> 32 above its axis (the old hole is
# plugged), so one round-hole FA-222-A fits both. A 32 tap leaves 0.8 mm to the O50 pin bore.
for o, dz in ((O['FA-220__001'], 0.0), (O['FA-220__002'], -.009)):
    h = list(o['holes'])
    k = next(i for i in range(0, len(h), 8) if abs(h[i + 6] - .012) < 1e-6)
    old_p, axis = h[k:k + 3], h[k + 3:k + 6]
    new_p = [old_p[0], old_p[1], old_p[2] + dz]
    ops = []
    if dz:
        plug = turned(revolve([(0, 0), (6.6, 0), (6.6, 30.5), (0, 30.5)], 24), ZtoX)   # X -606..-575.5
        plug.transform(Matrix.Translation(V(old_p) * 1000))
        ops.append(('UNION', mesh(plug, 'plug')))
    ops.append(('DIFFERENCE', tap_cutter(new_p, axis, 6.2, 30, .2)))
    rework(o, ops, 'EXACT')
    h[k:k + 3], h[k + 6] = new_p, .0124
    o['holes'] = h
    print(o.name, 'keeper tap O12.4 at', [round(c * 1000, 1) for c in new_p])

# FA-401-L: open the outer notch edge to X -632 from Y 170 to the relief at Y 409 (was -625 from Y 300;
# at Y 170..300 the plate reached X -590). At pitch -20 B's land reaches back to Y 180 under the lift.
# Plain vertical edge like the rest of the notch.
plate = O['FA-401-L__001']
with bpy.context.temp_override(object=plate, active_object=plate, selected_objects=[plate]):
    bpy.ops.mesh.customdata_custom_splitnormals_clear()
edit_object(plate, [('DIFFERENCE', mesh(box(-632, -585, 170, 415, 670, 710), 'notch'))])
for p in plate.data.polygons:
    p.use_smooth = True
finish(plate.data)
print('FA-401-L wear strips', refinish(plate.data), 'locked planes / faces', *plane_normals(plate))
assert solid(plate.data)

# Kit H-24070: head faces K.Frame (09La) -> K.Steel, one slot.
hm = D.meshes['H-24070']
steel = hm.materials.find('K.Steel')
for p in hm.polygons:
    p.material_index = steel
while len(hm.materials) > 1:
    hm.materials.pop(index=0 if hm.materials[0].name != 'K.Steel' else 1)
for p in hm.polygons:
    p.material_index = 0
print('H-24070 materials', [m.name for m in hm.materials], 'users', hm.users)


# ---------------------------------------------------------------- hole records
def records(o):
    h = list(o['holes'])
    return [(V(h[i:i + 3]), V(h[i + 3:i + 6]), h[i + 6], h[i + 7]) for i in range(0, len(h), 8)]


def pick(o, dia, axis, n):
    r = [x for x in records(o) if abs(x[2] - dia) < 1e-4 and (x[1] - V(axis)).length < 1e-3]
    assert len(r) == n, (o.name, dia, axis, len(r))
    return r


A, B, Dc = O['FA-220__001'], O['FA-220__002'], O['FA-220__004']
a_bolts = sorted(pick(A, .026, (0, 0, -1), 2), key=lambda x: x[0].x)
b_bolts = sorted(pick(B, .026, (0, 0, 1), 2), key=lambda x: x[0].y)
d_bolts = sorted(pick(Dc, .026, (0, -1, 0), 2), key=lambda x: x[0].x)
a_eye, = [x for x in pick(A, .050, (-1, 0, 0), 1)]
b_eye, = [x for x in pick(B, .050, (-1, 0, 0), 1)]
a_tap, = pick(A, .0124, (-1, 0, 0), 1)
b_tap, = pick(B, .0124, (-1, 0, 0), 1)
roll_taps = {s: sorted([x for x in pick(ring, .024, (0, s, 0), 2)], key=lambda x: x[0].z) for s in (-1, 1)}
for name, got, want in [('A eye', a_eye[0], (-.606, .850, .540)), ('B eye', b_eye[0], (-.606, .300, 1.000)),
                        ('A keeper tap', a_tap[0], (-.606, .850, .508)), ('B keeper tap', b_tap[0], (-.606, .300, 1.032))]:
    assert (got - V(want)).length < 5e-4, (name, got)

# ---------------------------------------------------------------- objects
anc = D.collections['ankle']
col = D.collections.get('ankle-hardware') or D.collections.new('ankle-hardware')
if col.name not in anc.children:
    anc.children.link(col)

MESHES = {
    'FA-202': finished(m_pitch_pin(), 'FA-202', 'K.Steel'),
    'FA-203': finished(m_roll_pin(), 'FA-203', 'K.Steel'),
    'FA-204': finished(mesh(m_pitch_bushing(), 'b'), 'FA-204', 'K.Steel'),
    'FA-205': finished(mesh(m_roll_bushing(), 'b'), 'FA-205', 'K.Steel'),
    'FA-206': finished(mesh(m_pitch_washer(), 'w'), 'FA-206', 'K.Steel'),
    'FA-207': finished(mesh(m_roll_washer(), 'w'), 'FA-207', 'K.Steel'),
    'FA-208': finished(m_pitch_cap(), 'FA-208', 'K.Frame'),
    'FA-209': finished(m_roll_cap(), 'FA-209', 'K.Frame'),
    'FA-221-A': finished(m_eye_pin(), 'FA-221-A', 'K.Steel'),
    'FA-222-A': finished(m_keeper(), 'FA-222-A', 'K.Steel'),
}
NAMES = {'FA-202': 'Short pitch pin', 'FA-203': 'Short roll pin', 'FA-204': 'Pitch sleeve bushing',
         'FA-205': 'Roll sleeve bushing', 'FA-206': 'Pitch thrust washer', 'FA-207': 'Roll thrust washer',
         'FA-208': 'Pitch pin retaining cap', 'FA-209': 'Roll pin retaining cap',
         'FA-221-A': 'Pitch eye pin diameter 50', 'FA-222-A': 'Pitch eye-pin keeper'}
RZ = Matrix.Rotation(pi, 4, 'Z')
RX = Matrix.Rotation(pi, 4, 'X')
I4 = Matrix.Identity(4)


def obj(iid, pid, at, rot, merge, motion, withdrawal, mesh_=None, name=None, **extra):
    o = O.new(iid, mesh_ or MESHES[pid])
    col.objects.link(o)
    o.matrix_world = Matrix.Translation(at) @ rot
    ex = dict(instance_id=iid, part_id=pid, part_name=name or NAMES[pid], finish='gunmetal', armor=False,
              provisional=False, merge_group=merge, motion_group=motion,
              withdrawal=[float(c) for c in withdrawal])
    ex.update(extra)
    for k, v in ex.items():
        o[k] = v
    return o


X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


def rec(*holes):
    """`holes` extra, 08a format: per hole the point on its face, unit axis out of it, O, depth (m)."""
    return [float(c) for p, a, d, depth in holes for c in (*p, *a, d, depth)]


for s, n in ((-1, '001'), (1, '002')):
    r = I4 if s < 0 else RZ
    obj('FA-202__' + n, 'FA-202', V((s * .425, 0, 1)), r, 'rear-fittings', 'rear', s * X)
    obj('FA-204__' + n, 'FA-204', V((s * .370, 0, 1)), r, 'ring', 'ring', Z,
        holes=rec(((s * .440, 0, 1), s * X, .120, .140)))
    obj('FA-206__' + n, 'FA-206', V((s * .445, 0, 1)), r, 'rear-fittings', 'rear', Z,
        holes=rec(((s * .449, 0, 1), s * X, .122, .008)))
    obj('FA-208__' + n, 'FA-208', V((s * .560, 0, 1)), r, 'rear-fittings', 'rear', s * X,
        holes=rec(*[h for y in (-.092, .092) for h in (((s * .580, y, .942), s * X, .046, .020),
                                                        ((s * .560, y, .942), s * X, .026, .010))]))
    obj('FA-203__' + n, 'FA-203', V((0, s * .2475, 1)), r, 'ring', 'ring', s * Y)
    obj('FA-205__' + n, 'FA-205', V((0, s * .160, 1)), r, 'adapter', 'adapter', Z, bench_step='BA01',
        holes=rec(((0, s * .210, 1), s * Y, .100, .100)))
    obj('FA-207__' + n, 'FA-207', V((0, s * .215, 1)), r, 'ring', 'ring', Z,
        holes=rec(((0, s * .219, 1), s * Y, .102, .008)))
    obj('FA-209__' + n, 'FA-209', V((0, s * .390, 1)), r, 'ring', 'ring', s * Y,
        holes=rec(*[h for z in (.890, 1.110) for h in (((0, s * .405, z), s * Y, .046, .020),
                                                        ((0, s * .385, z), s * Y, .026, .010))],
                  ((0, s * .375, 1), -s * Y, .134, .010)))
eye_a = a_eye[0] + V((.066, 0, 0))   # eye centre X -540
eye_b = b_eye[0] + V((.066, 0, 0))
obj('FA-221__001', 'FA-221-A', eye_a, I4, 'rear-fittings', 'rear', -X)
obj('FA-221__002', 'FA-221-A', eye_b, RX, 'ring', 'ring', -X)
obj('FA-222__001', 'FA-222-A', a_tap[0] + V((-.005, 0, 0)), I4, 'rear-fittings', 'rear', -X,
    holes=rec((a_tap[0] + V((-.010, 0, 0)), -X, .013, .010)))
obj('FA-222__002', 'FA-222-A', b_tap[0] + V((-.005, 0, 0)), RX, 'ring', 'ring', -X,
    holes=rec((b_tap[0] + V((-.010, 0, 0)), -X, .013, .010)))

KIT = {'H-24060': ('H-24060 cap', 'M24 x 60 bolt - Ankle pin caps'), 'H-24070': ('H-24070', 'M24 x 70 bolt - Actuator clevis mounts'),
       'H-12030': ('H-12030', 'M12 x 30 bolt - Actuator attachment pin keepers')}
WASH = {'H-24060': ('W-24', 'M24 washer - Ankle pin caps', .004), 'H-24070': ('W-24', 'M24 washer - Actuator clevis mounts', .004),
        'H-12030': ('W-12', 'M12 washer - Actuator attachment pin keepers', .0025)}


def axis_rot(a):
    a = tuple(int(round(c)) for c in a)
    return {(0, 0, 1): I4, (0, 0, -1): RX, (1, 0, 0): Matrix.Rotation(pi / 2, 4, 'Y'),
            (-1, 0, 0): Matrix.Rotation(-pi / 2, 4, 'Y'), (0, 1, 0): Matrix.Rotation(-pi / 2, 4, 'X'),
            (0, -1, 0): Matrix.Rotation(pi / 2, 4, 'X')}[a]


def stack(bolt_id, washer_id, kind, seat, axis, owner, merge, motion, **extra):
    wmesh, wname, t = WASH[kind]
    bmesh_name, bname = KIT[kind]
    seat, axis = V(seat), V(axis).normalized()
    common = dict(owner=owner, seat=list(seat), axis=list(axis))
    common.update(extra)
    obj(washer_id, 'W-' + kind[2:4], seat, axis_rot(axis), merge, motion, axis, D.meshes[wmesh], wname, **common)
    obj(bolt_id, kind, seat + axis * t, axis_rot(axis), merge, motion, axis, D.meshes[bmesh_name], bname, **common)


# Pitch caps: washers on the spot-face floors X +-560 over the new cheek taps (lower id at -Y)
for s, cap, ids in ((-1, 'FA-208__001', ('001', '002')), (1, 'FA-208__002', ('005', '006'))):
    for y, n in zip((-.092, .092), ids):
        stack('H-24060__' + n, 'W-24__' + n, 'H-24060', (s * .560, y, .942), (s, 0, 0), cap, 'rear-fittings', 'rear')
# Roll caps: washers on the counterbore floors Y +-385 over the ring's cap-land taps (lower id at -Z)
for s, cap, ids in ((-1, 'FA-209__001', ('003', '004')), (1, 'FA-209__002', ('007', '008'))):
    for rec, n in zip(roll_taps[s], ids):
        stack('H-24060__' + n, 'W-24__' + n, 'H-24060', rec[0] + rec[1] * .010, rec[1], cap, 'ring', 'ring')
# Clevis mounts: A up from below into the pad, B down into the ring land, D +Y into the adapter land
for recs, owner, ids, merge, motion in ((a_bolts, 'FA-220__001', (13, 23), 'rear-fittings', 'rear'),
                                        (b_bolts, 'FA-220__002', (15, 25), 'ring', 'ring'),
                                        (d_bolts, 'FA-220__004', (19, 29), 'adapter', 'adapter')):
    for k, rec in enumerate(recs):
        stack('H-24070__%03d' % (ids[0] + k), 'W-24__%03d' % (ids[1] + k), 'H-24070', rec[0], rec[1], owner, merge, motion)
# Keeper screws on the keeper face X -616 over the clevis keeper taps
stack('H-12030__029', 'W-12__053', 'H-12030', a_tap[0] + V((-.010, 0, 0)), (-1, 0, 0), 'FA-222__001', 'rear-fittings', 'rear')
stack('H-12030__030', 'W-12__054', 'H-12030', b_tap[0] + V((-.010, 0, 0)), (-1, 0, 0), 'FA-222__002', 'ring', 'ring')

objs = list(col.objects)
parts = [o for o in objs if 'seat' not in o]
print('ankle-hardware: %d parts, %d fasteners, %d triangles' % (
    len(parts), len(objs) - len(parts),
    sum(len(o.data.loop_triangles) for o in objs if not o.data.calc_loop_triangles())))
assert len(parts) == 20 and len(objs) == 52
D.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'foot-fa02.blend'), compress=True, relative_remap=False)
print('saved')
