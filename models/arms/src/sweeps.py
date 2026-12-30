"""The pauldron's motion sweeps on the finished meshes instead of the design's plain solids: bends, leans, the way down, drivers, lifting stems and every part's way in.

    blender -b --python models/arms/src/sweeps.py -- models/arms/arms_pauldron_skins.blend [more .blend files]

A finished mesh takes the place of its part's solids; every part without one stays as drawn. The sweeps are pauldron.py's own.
"""
import bpy, math, os, re, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path[:0] = [os.environ.get('DESIGN') or os.path.join(ROOT, 'design/arms/parts')]          # DESIGN: another copy of the parts, to try a change
files = sys.argv[sys.argv.index('--')+1:]; sys.argv = sys.argv[:1]
import kit, pauldron
RAYS = [Vector(v).normalized() for v in ((.2873, .6151, .7341), (-.7717, .3339, .5413), (.5119, -.8037, .3033))]


def shape(o):
    """A closed mesh as a solid of the kit: how deep a point lies in it."""
    M = o.matrix_world; V = [M@v.co for v in o.data.vertices]; F = [tuple(p.vertices) for p in o.data.polygons]; tree = BVHTree.FromPolygons(V, F)
    lo = [min(v[i] for v in V) for i in range(3)]; hi = [max(v[i] for v in V) for i in range(3)]
    def depth(p):
        p = Vector(p); d = tree.find_nearest(p)[3]; votes = 0
        for ray in RAYS:                                         # one ray in a few hundred grazes an edge and miscounts: two of three decide
            n, q, last = 0, p, None
            while (hit := tree.ray_cast(q, ray))[0] is not None: n += hit[2] != last; last = hit[2]; q = hit[0]+ray*1e-5
            votes += n % 2
        return d if votes > 1 else -d
    return kit.Shape(lo, hi, depth, [[tuple((lo, hi)[k >> i & 1][i] for i in range(3)) for k in range(8)]])


def volume(o):
    M = o.matrix_world; V = [M@v.co for v in o.data.vertices]; o.data.calc_loop_triangles()
    return abs(sum(V[a].dot(V[b].cross(V[c])) for a, b, c in (t.vertices for t in o.data.loop_triangles)))/6


found = {}
for f in files:
    with bpy.data.libraries.load(os.path.join(ROOT, f)) as (src, dst): dst.objects = list(src.objects)
    for o in dst.objects:
        if o and o.type == 'MESH' and (m := re.fullmatch(r'(AR-\d+)(-[RL])?(\.\d+)?', o.name)):
            if o.name not in bpy.context.scene.collection.all_objects: bpy.context.scene.collection.objects.link(o)
            found.setdefault(m[1], []).append(o)
bpy.context.view_layer.update(); swapped = {}
for p in pauldron.P:
    pn = kit.short(p.pn)
    if pn not in found: continue
    q = p.placed[0]; assert q.plain and not any(q.off), (pn, 'is not drawn where it stands')
    def off(o): s = [o.matrix_world@Vector(b) for b in o.bound_box]; return sum(abs((min(c[i] for c in s)+max(c[i] for c in s))/2-(q.lo[i]+q.hi[i])/2) for i in range(3))
    o = min(found[pn], key=off); s = shape(o)
    old = kit.weight(p, 20000); new = volume(o); p.add[:] = [s]; p.cut[:] = []
    p.placed[:] = [kit.Placed(p, x.off, x.rot, x.key) for x in p.placed]; swapped[pn] = o
    print(f'MESH {pn} {o.name}: {len(o.data.polygons)} faces, {new*1e6:.0f} cm3, {new*next((d for k, d in kit.DENSITY if k in p.made), 7800):.1f} kg, drawn {old:.1f}, box X {s.lo[0]:.3f} {s.hi[0]:.3f} Y {s.lo[1]:.3f} {s.hi[1]:.3f} Z {s.lo[2]:.3f} {s.hi[2]:.3f}', flush=True)
assert swapped, 'no part of the pauldron in these files'
for name, f in (('drivers and seats', pauldron.hardware), ('bends', pauldron.elbow_sweep), ('leans', pauldron.lean), ('way down', pauldron.approach), ('lifting stems', pauldron.lift)):
    bad = f(); print('SWEEP', name, 'PASS' if not bad else f'FAIL {len(bad)}: {str(bad)[:1500]}', flush=True)
kit.ONLY.clear() if isinstance(kit.ONLY, set) else None; kit.ONLY = set(swapped); down = []; clash = {}
for page in pauldron.SUB.pages:
    for q in [q for p in pauldron.SUB.on(page) for q in p.placed]:
        for o in [*kit._steps([q.turn(w) for w in q.piece.way]), (0, 0, 0)]:
            for b in down:
                if (q.key, b.key) not in clash and (v := kit.meet(q, b, o, 250 if any(o) else 700)): clash[q.key, b.key] = f'{v*1000:.1f} mm', 'on its way in' if any(o) else 'in place', [round(x, 3) for x in o]
        down.append(q)
print('SWEEP ways in', 'PASS' if not clash else f'FAIL {len(clash)}: {str(clash)[:2500]}')
