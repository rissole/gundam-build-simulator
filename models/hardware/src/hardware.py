"""Shared hardware for chest, boosters and calf engine: screws with a real socket or hex head, washers, nuts and dowels, one mesh a number, sizes read off each design's own drawing.

  blender --background --factory-startup --python models/hardware/src/hardware.py -- boosters        (or chest, leg-engine, head, arms)
writes models/hardware/PROJECT.blend, output/PROJECT.glb and .jpg, and prints what it left alone: bearings, rings, seals and split pins are other shapes.
For arms only the numbers that neither the chest nor the boosters have (design/arms/model-briefs/groups.csv), and among them its seal and spring rings (OR-, R-), by the chest's shapes: one mesh each, no __home.

    from hardware import measure, make        # with the project's `design` on the path first
    s = measure(piece); m = make(s)           # a mesh standing where the design draws the piece, or None

Family: the core's and the foot's bolts (game/workshop/assets/power-core/hardware.glb, models/foot-fa02/src/ankle_hardware.py). Bare steel, never ochre: a screw is no handle.
Two meshes a number: the whole one for the hand and the drawer with thread rings (LIMITS triangles), and NUMBER__home for a screw that is driven home (at most 76): the same outline and socket,
without shank, underside and small bevels, which nobody can see there. It is open below: only for a piece that sits on its seat.
"""
import csv, math, os, sys
sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
sys.path[:0] = [p for p in (os.path.join(ROOT, 'models/kit/src'), os.path.join(ROOT, 'models/chest/src')) if p not in sys.path]
import bmesh, bpy
from mathutils import Matrix, Vector

KINDS = 'HLNWD'                                                     # screws, low screws, nuts, washers, dowels; the chest's own screws, C-, count as H
STEEL = {'H': 'K.Steel', 'L': 'K.Steel', 'N': 'K.Steel'}            # the rest keeps the design's own finish


def measure(D, piece):
    """What the design draws, in metres: kind, thread d, length L, head radius R, head height h, hex?, bore, and where: the seat under the head and the way the shank points."""
    kind = piece.pn.split('-')[0]; kind = {'C': 'H'}.get(kind, kind); segs, cones = [], []; line = None; hexed = kind == 'N'; add, cut = D.solids(piece)
    if kind not in KINDS: return None
    if any(a[0] == 'moved' for a in add):                                 # drawn in one place, standing in another: measured where it is drawn; where it stands is asked only of the shape
        add = [a[1] if a[0] == 'moved' else a for a in add]; cut = [a[1] if a[0] == 'moved' else a for a in cut]
    tools = [q for a in add if a[0] == 'cut' for q in a[2]]+list(cut); add = [a[1] if a[0] == 'cut' else a for a in add]
    for a in add+tools:                                                   # the line it all stands on
        if a[0] == 'turn': line = Vector(a[1]), Vector(a[2]).normalized(); break
    if not line: return None
    o, way = line; along = lambda p: (Vector(p)-o).dot(way)
    for a in add:
        if a[0] == 'turn':
            if abs(Vector(a[2]).normalized().dot(way)) < .999: return None
            t0, k = along(a[1]), Vector(a[2]).normalized().dot(way); hexed |= 2 < (a[4] or 0) < 8
            segs += [(*sorted((t0+k*u, t0+k*v)), r) for (u, r), (v, q) in zip(a[3], a[3][1:]) if abs(r-q) < 1e-6 < r and abs(u-v) > 1e-4]
            cones += [sorted(((r, t0+k*u), (q, t0+k*v))) for (u, r), (v, q) in zip(a[3], a[3][1:]) if abs(r-q) > 1e-6 and min(r, q) > 1e-6 and abs(u-v) > 1e-4]
        elif a[0] == 'hull': t = [along(q) for q in a[1]]; segs.append((min(t), max(t), max((Vector(q)-o-way*along(q)).length for q in a[1])))
        else: return None
    if not segs: return None
    R = max(r for *_, r in segs); head = [q for q in segs if q[2] > .98*R]; lo, hi = min(q[0] for q in head), max(q[1] for q in head)
    if kind in 'HL':
        rest = [q for q in segs if q[2] < .9*R and q[1]-q[0] > .5*R]
        if not rest: return None
        a, b, r = max(rest, key=lambda q: q[1]-q[0])
        if a+b < lo+hi: way, a, b, lo, hi = -way, -b, -a, -hi, -lo
        return dict(kind=kind, d=2*r, L=b-hi, R=R, h=hi-lo, hex=hexed, at=o+way*hi, way=way)
    if kind == 'D' and min(r for *_, r in segs) < .98*R: return None      # a pin with a shoulder or a head is a shape of its own
    if kind == 'D' and cones:                                             # a drift pin's cone nose: its tip is the lower end, the end one strikes the upper
        (r, tip), _ = cones[0]
        if tip > lo: way, tip, lo, hi = -way, -tip, -hi, -lo
        return dict(kind=kind, d=2*R, L=hi-tip, R=R, h=hi-tip, hex=False, bore=0, at=o+way*tip, way=way, nose=(lo-tip, r))
    inner = [r for r in [r for q in tools if q[0] == 'turn' for _, r in q[3]]+[r for *_, r in segs] if .2*R < r < .9*R]; bore = min(inner) if inner else .00053*int(piece.pn.split('-')[1][:2])
    return dict(kind=kind, d=2*R, L=hi-lo, R=R, h=hi-lo, hex=hexed, bore=bore if kind in 'WN' else 0, at=o+way*lo, way=way)


def rings(bm, line, n, phase=0.):
    """Rings of n points at (radius, height)."""
    return [[bm.verts.new((r*math.cos(2*math.pi*(i+phase)/n), r*math.sin(2*math.pi*(i+phase)/n), z)) for i in range(n)] for r, z in line]


def band(bm, a, b):
    for i in range(len(a)): bm.faces.new((a[i-1], a[i], b[i], b[i-1]))


def thread(d, L):
    """Rings for a thread, from the point up: coarser than the real one, or it would cost thousands of triangles and shimmer. A long screw keeps a plain shank below its head, as real ones do."""
    pitch = .3*d; n = max(2, min(7, int((L-.35*d)/pitch))); z = -L+.1*d
    return [q for i in range(n) for q in ((.5*d-.09*d, z+(i+.5)*pitch), (.5*d, z+(i+1)*pitch))]


def star(bm, outer, six):
    """A flat or cone between a round ring and a hexagon, whose corners stand at every sixth of the ring."""
    k = len(outer)//6
    for i in range(6): bm.faces.new([outer[(k*i+j) % len(outer)] for j in range(k+1)]+[six[(i+1) % 6], six[i]])


def make(s, name='hardware', home=False):
    """The mesh: seat at the origin, head up +Z, shank down; then put where the design has it."""
    bm = bmesh.new(); d, L, R, h = s['d'], s['L'], s['R'], s['h']; n = 12 if R < .0119 else 18; k = s['kind']
    if home:
        r = s.get('bore', 0); q = [(R, 0), (R, h)] if k != 'D' else [(R, L-min(.18*R, .1*L)), (R-min(.18*R, .1*L), L)]; six = k == 'N' or s['hex']; a, b = rings(bm, q, 6 if six else n); band(bm, a, b)
        if k in 'WN': n = 6 if six else n; t, = rings(bm, [(r, h)], n); band(bm, b, t)
        elif k == 'D' or six: bm.faces.new(b)
        else: deep = h-min(.55*h, .5*d); key = min(.8*d, 1.35*R)/2/math.cos(math.pi/6); sock = rings(bm, [(key, h), (key, deep)], 6); star(bm, b, sock[0]); band(bm, *sock); bm.faces.new(sock[1])
    elif k in 'HL':
        c = .1*d; line = [(.41*d, -L), (.5*d, -L+c), *thread(d, L), (.5*d, 0)]; body = rings(bm, line, n); bm.faces.new(body[0][::-1])
        if s['hex']:
            flat = R*math.cos(math.pi/6); foot = rings(bm, [(R, 0), (R, h-.12*h)], 6); top, = rings(bm, [(.93*flat, h)], n); [band(bm, a, b) for a, b in zip(body, body[1:])]; star(bm, body[-1], foot[0]); band(bm, *foot); star(bm, top, foot[1]); bm.faces.new(top)
        else:
            head = rings(bm, [(R, 0), (R, h-c), (R-c, h)], n); deep = h-min(.55*h, .5*d); key = min(.8*d, 1.35*R)/2/math.cos(math.pi/6); sock = rings(bm, [(key, h), (key, deep)], 6)
            for a, b in zip(body+head, (body+head)[1:]): band(bm, a, b)
            star(bm, head[-1], sock[0]); band(bm, *sock); bm.faces.new(sock[1])
    elif k == 'W':
        n = 18; c = .22*h; r = s['bore']; q = rings(bm, [(r, 0), (R, 0), (R, h-c), (R-c, h), (r, h)], n)
        for a, b in zip(q, q[1:]+q[:1]): band(bm, a, b)
    elif k == 'N':
        n = 12; c = .12*h; flat = R*math.cos(math.pi/6); six = rings(bm, [(R, c), (R, h-c)], 6); lo, hi = rings(bm, [(.95*flat, 0), (.95*flat, h)], n); r = s['bore']; a, b = rings(bm, [(r, 0), (r, h)], n)
        band(bm, *six); star(bm, lo, six[0]); star(bm, hi, six[1]); band(bm, a, lo); band(bm, b, hi); band(bm, a, b)
    else:
        n = 12 if R < .012 else 18; c = min(.18*R, .1*L); q = rings(bm, [*([(s['nose'][1], 0), (R, s['nose'][0])] if 'nose' in s else [(R-c, 0), (R, c)]), (R, L-c), (R-c, L)], n)
        for a, b in zip(q, q[1:]): band(bm, a, b)
        bm.faces.new(q[0]); bm.faces.new(q[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if (sum(f.normal.z*f.calc_area() for f in bm.faces) if home else bm.calc_volume(signed=True)) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    up = -s['way'] if k in 'HL' else s['way']; m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); m.transform(Matrix.Translation(s['at'])@up.to_track_quat('Z', 'Y').to_matrix().to_4x4()); m.update()
    return m


def ring(D, p, pn):
    """A round seal or a spring ring by the chest's shapes (models/chest/src/small.py), axis up, its seat at the origin."""
    import small as S
    from chest import boolean
    line = D.solids(p)[0][0][3]; z = [a for a, _ in line]; q = [b for _, b in line]; a, b, h = min(q), max(q), max(z)-min(z)
    if pn.startswith('OR-'): return S.seal(a, b, h)
    m, holes = S.spring_ring(a, b, h, int(pn.split('-')[1])/1000); boolean(m, holes, 'DIFFERENCE'); return m


def main(project):
    sys.path.insert(0, os.path.join(ROOT, 'models', project, 'src'))
    import design as D
    from chest import EXTRA, Run, is_closed, save, skin, triangles
    class Shared(Run):
        def __init__(r): pass
        def __getitem__(r, pn): return r.group.objects[pn]
    r = Shared(); bpy.ops.wm.read_factory_settings(use_empty=True); r.name = 'hardware_'+project; r.scene = bpy.context.scene
    with bpy.data.libraries.load(os.path.join(ROOT, 'models/kit/kit.blend')) as (src, dst): dst.materials = [m for m in src.materials if m.startswith('K.') and m not in EXTRA]
    r.group = bpy.data.collections.new(r.name); r.scene.collection.children.link(r.group); r.parts = {}; other = []; bad = full = least = 0; homes = bpy.data.collections.new('home'); r.scene.collection.children.link(homes)
    if project == "head":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from head_set import generate
        return generate(D, r, homes, measure, make)
    pieces = D.PIECES if hasattr(D, 'PIECES') else [(None, p) for p in D.kit_pieces()]; wanted = None
    if project == 'arms':                                                 # its table says which hardware the chest or the boosters have made already
        with open(os.path.join(ROOT, 'design/arms/model-briefs/groups.csv'), encoding='utf-8') as f: wanted = {q['part_no'] for q in csv.DictReader(f) if q['maker'] == 'hardware' and not q['made_already']}
    for _, p in pieces:
        pn = D.kit.short(p.pn)
        if pn.startswith(D.PREFIX) or pn in r.parts or pn in other or wanted is not None and pn not in wanted: continue
        if wanted is not None and pn.split('-')[0] in ('OR', 'R'):
            m = ring(D, p, pn); m.name = pn; m.materials.append(r.stuff(D.finish(p)[1])); o = bpy.data.objects.new(pn, m); r.group.objects.link(o); r.parts[pn] = m
            ok = is_closed(m); bad += not ok; skin(o, fine=True, chips=False); o['part_id'] = pn; n = triangles(m)*D.count(pn); full += n; least += n
            print('ok  ' if ok else 'NO  ', pn, p.name, triangles(m), 'triangles'); continue
        s = measure(D, p)
        if not s: other.append(pn); continue
        s |= dict(at=Vector((0, 0, 0)), way=Vector((0, 0, -1 if s['kind'] in 'HL' else 1))); m = make(s, pn); m.materials.append(r.stuff(STEEL.get(s['kind']) or D.finish(p)[1])); o = bpy.data.objects.new(pn, m); r.group.objects.link(o); r.parts[pn] = s
        ok = is_closed(m); bad += not ok; skin(o, fine=True, chips=False); o['part_id'] = pn
        g = make(s, pn+'__home', True); g.materials.append(m.materials[0]); w = bpy.data.objects.new(g.name, g); homes.objects.link(w); skin(w, fine=True, chips=False); w['part_id'] = pn; full += triangles(m)*D.count(pn) if hasattr(D, 'count') else 0; least += triangles(g)*D.count(pn) if hasattr(D, 'count') else 0
        print('ok  ' if ok else 'NO  ', pn, p.name, 'hex' if s['hex'] else '', triangles(m), 'triangles', ' '.join('%s %.1f' % (k, 1000*s[k]) for k in ('d', 'L', 'R', 'h')))
    if wanted is not None and wanted-set(r.parts): bad += len(wanted-set(r.parts)); print('NO   not made:', *sorted(wanted-set(r.parts)))
    out = os.path.join(ROOT, 'models/hardware'); os.makedirs(out+'/output', exist_ok=True); path = os.path.join(out, project+'.blend'); save(path)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'output', project+'.glb'), export_format='GLB', export_extras=True, export_image_format='NONE')
    D.FOLDER = 'models/hardware'; r.gallery(os.path.join(out, 'output', project+'.jpg')); print('all copies: %d triangles whole, %d driven home' % (full, least)); print('left alone:', ' '.join(other)); print('FAIL %d' % bad if bad else 'PASS hardware '+project)


if __name__ == '__main__': main(sys.argv[sys.argv.index('--')+1])
