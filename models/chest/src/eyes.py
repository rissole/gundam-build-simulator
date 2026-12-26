"""The chest's two lifting eyes, E-12020 (M12 x 20) and E-16027 (M16 x 27): forged, DIN 580. Workshop gear: they stand in the robot's threads while a part hangs, and come out again.

blender -b --factory-startup --python models/chest/src/eyes.py
Frame: the seat of the shoulder at 0, the ring up +Z, its hole along Y, the thread down. The empty "<number>__hang" is where the hook or shackle bears, at the top of the hole.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
import design as D
from chest import EXTRA, ROOT, Run, boolean, folded, is_closed, pieces, points, save, skin, triangles
import small as S

EYES = {'E-12020': dict(d=12, L=20, shoulder=30, ring=54, hole=30, top=53, seat=8), 'E-16027': dict(d=16, L=27, shoulder=35, ring=63, hole=35, top=62, seat=10)}       # mm: DIN 580


def eye(d, L, shoulder, ring, hole, top, seat):
    """Thread with its relief, shoulder, the neck that flows into the ring, and the ring, whose bar is a little deeper than wide: the forging dies part there."""
    R = (ring+hole)/4; bar = (ring-hole)/4; mid = top-ring/2; b = shoulder/2; n = 24; pitch = .3*d; turns = int((L-.36*d)/pitch); z = -L+.11*d
    stem = [(-L, 0), (-L, .39*d), *[q for i in range(turns) for q in ((z+(i+.12)*pitch, .5*d), (z+(i+.38)*pitch, .5*d), (z+(i+.88)*pitch, .415*d))], (-.1*d, .41*d), (0, .41*d)]
    neck = mid-R          # the middle of the ring's bar at its lowest
    body = [(0, b-1), (1, b), (seat-1.5, b), (seat, b-1.5), (seat+.25*(neck+bar-seat), .66*b), (neck+.93*bar, .32*b), (neck+.93*bar, 0)]
    m = S.lathe([(h/1000, r/1000) for h, r in stem+body], n)
    k, s = 32, 10; V = [((R+bar*math.cos(q))*math.cos(p), .96*bar*math.sin(q), mid+(R+bar*math.cos(q))*math.sin(p)) for p in (math.tau*(i+.5)/k for i in range(k)) for q in (math.tau*j/s for j in range(s))]
    scale = 1/math.cos(math.pi/k)          # flats lie inside the round: let the ring reach its full height and width
    V = [(x*scale/1000, y/1000, (mid+(w-mid)*scale)/1000) for x, y, w in V]
    ring_ = S.mesh(V, [(i*s+j, i*s+(j+1) % s, ((i+1) % k)*s+(j+1) % s, ((i+1) % k)*s+j) for i in range(k) for j in range(s)])
    boolean(m, [ring_], 'UNION'); return m, (mid+hole/2)/1000


def main():
    class Shared(Run):
        def __init__(r): pass
        def __getitem__(r, pn): return r.group.objects[pn]
    r = Shared(); bpy.ops.wm.read_factory_settings(use_empty=True); r.name = 'chest_eyes'; r.scene = bpy.context.scene; r.parts = {}; bad = []
    with bpy.data.libraries.load(os.path.join(ROOT, 'models/kit/kit.blend')) as (src, dst): dst.materials = [m for m in src.materials if m.startswith('K.') and m not in EXTRA]
    r.group = bpy.data.collections.new(r.name); r.scene.collection.children.link(r.group)
    for pn, s in EYES.items():
        drawn = {e[0]: e[1] for e in D.kit.EYE.values()}[pn]
        if abs(drawn*1000-s['L']) > .01: bad.append(f'{pn}: the design drills for {1000*drawn:.0f} mm of thread')
        m, hang = eye(**s); m.name = pn; m.materials.append(r.stuff('K.Steel')); o = bpy.data.objects.new(pn, m); r.group.objects.link(o); r.parts[pn] = s; o['part_id'] = pn; o['part_name'] = f'M{s["d"]} lifting eye'
        P = 1000*points(m); size = np.ptp(P, axis=0); want = (s['ring'], s['shoulder'], s['top']+s['L']); low = P[P[:, 2] < -.01]
        if (abs(size-want) > .6).any(): bad.append(f'{pn}: {size.round(1)}, not {want}')
        if np.hypot(low[:, 0], low[:, 1]).max() > s['d']/2+.01 or not is_closed(m) or folded(m) or pieces(m) != 1: bad.append(f'{pn}: thread too thick, or not one closed piece')
        h = bpy.data.objects.new(pn+'__hang', None); h.empty_display_size = .01; h.parent = o; h.location = (0, 0, hang); r.group.objects.link(h)
        skin(o, fine=True, chips=False); print(f'{"NO" if bad else "ok"}  {pn}: {triangles(m)} triangles, {size.round(1)} mm, hangs at {1000*hang:.0f}')
    path = os.path.join(ROOT, 'models/chest/chest_eyes.blend'); save(path)
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, 'models/chest/output/chest_eyes.glb'), export_format='GLB', export_extras=True, export_image_format='NONE')
    for h in [o for o in r.scene.objects if o.type == 'EMPTY']: bpy.data.objects.remove(h)
    r.sheet(os.path.join(ROOT, 'models/chest/output/chest_eyes.jpg')); [print('NO ', b) for b in bad]; print('FAIL' if bad else 'PASS eyes')


if __name__ == '__main__': main()
