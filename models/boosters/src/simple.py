"""The boosters' parts that need no modeller: a run ending in _simple from the design's own solids, edges broken by size, checked and exported like any other run.

  blender --background --factory-startup --python models/boosters/src/simple.py -- boosters_thrust_simple

Turned and flat things as in the chest's made.py; leads and looms are the design's own line, 16 sides round; a spring is wound inside the tube the design draws.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boosters import *
from made import broken, soften

SPRING = {'BP-217': (2.2, 5)}                                                          # wire in mm, turns that carry


def coil(r, o, wire, turns):
    """A pressure spring that fills the design's tube: a closed turn at each end, ground flat, and the open ones between."""
    p = r.parts[o.name]; a = p.piece.add[0]; lo, hi = np.array(a.lo), np.array(a.hi)      # it stands upright
    R = (hi-lo)[0]/2; w = wire/2000; mid = (lo+hi)/2-p.at; L = hi[2]-lo[2]; n = 12; m = 6; total = turns+2; steps = int(total*n)
    def height(t): return w*.55+(2*w*t if t < 1 else 2*w+(L-5.1*w)*(t-1)/turns if t < 1+turns else L-3.1*w+2*w*(t-1-turns))
    bm = bmesh.new(); rings = []
    for i in range(steps+1):
        t = i/n; c, s = math.cos(2*math.pi*t), math.sin(2*math.pi*t); ring = []
        for j in range(m):
            u, v = w*math.cos(2*math.pi*j/m), w*math.sin(2*math.pi*j/m); z = min(L, max(0, height(t)+v)); q = R-w+u; ring.append(bm.verts.new((mid[0]+q*c, mid[1]+q*s, lo[2]-p.at[2]+z)))
        rings.append(ring)
    for a_, b_ in zip(rings, rings[1:]):
        for j in range(m): bm.faces.new((a_[j], a_[(j+1) % m], b_[(j+1) % m], b_[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(o.name); bm.to_mesh(mesh); bm.free(); r.swap(o, mesh)


class Simple(Run):
    def check(r, pn, m, budget=None, grow=GROW):
        if pn not in SPRING: return super().check(pn, m, budget, grow)
        p = r.parts[pn]; p.where = p.places(); v = points(m)+p.at; n = triangles(m); most = 1100      # a coil has no face in common with the tube that stands for it: its outline and its ends are what counts
        out = max((np.array(p.piece.add[0].lo)-v).max(), (v-np.array(p.piece.add[0].hi)).max())
        return [f'{pn}: {1000*out:.1f} mm outside the tube the design draws']*bool(out > 5e-4)+[f'{pn}: not closed']*(not is_closed(m))+[f'{pn}: {n} triangles, at most {most}']*(n > most)


def shape(r, o):
    """Edges broken as far as the check allows; how far, in metres."""
    p = r.parts[o.name]; thin = min(min(a.hi[i]-a.lo[i] for i in range(3)) for a in p.piece.add)
    if D.kit.laid(p.piece) or p.piece.name.endswith('eal'): return 0
    for w in (broken(thin), broken(thin)/2, 0):
        r.body(o)
        if w: soften(o.data, w)
        r.holes(o)
        if not r.check(o.name, o.data): return w


if __name__ == '__main__':
    r = Simple(sys.argv[sys.argv.index('--')+1]); r.bare = False
    for pn in r.parts:
        if pn in SPRING: coil(r, r[pn], *SPRING[pn])
        elif not shape(r, r[pn]): print('edges as drawn:', pn, r.parts[pn].piece.name)
    r.finish(small=True)
