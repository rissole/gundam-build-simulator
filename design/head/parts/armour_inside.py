#!/usr/bin/env python3
"""The metal inside the armour that only its models have (the modelling briefs for guards, bowl, brow and mask): stand-ins for inside_fit.py, a little generous. When the models are in, check against them and drop this file."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bowl, face, guards, kit
from kit import Piece, box, chunk, rod
from shell import inset
flip = lambda S: S+[chunk([(-x, y, z) for x, y, z in P]) for P in _pts(S)]
def _pts(S): return [[v for f in s.faces for v in (f[1] if f[0] == "soft" else f)] for s in S]
def strip(o, z, deep, up, a=0, b=9):
    """A flat lip along an open outline, its corners' heights z: `deep` inwards from the outside, `up` thick; sides a to b."""
    i = inset(o, deep); return [chunk([(*p, w+u) for k in (n, n+1) for p, w in ((o[k], z[k]), (i[k], z[k])) for u in (0, up)]) for n in range(max(a, 0), min(b, len(o)-1))]
def brow_foot():
    o, z = bowl.band(16.485, .026); x = o[0][0]; mid = [(x, .601), *o[1:]]; end = [(x, .501), (x, .601)]
    top = bowl.band(16.62, 0)[0][0][0]
    return flip(strip(mid, z, .045, .014)+strip(end, z, .030, .014)+[chunk([(a-d, y, w) for a, w in ((x, 16.485), (top, 16.62)) for d in (0, .030) for y in (.501, .515)])])
def slot_frame():
    face = lambda x, z: 1-.08*abs(x)-.30*(z-16.5)-.0146
    bar = lambda x0, x1, z0, z1: chunk([(x, face(x, z)+d, z) for x in (x0, x1) for z in (z0, z1) for d in (-.008, .002)])
    return [bar(-.102, .102, 16.710, 16.722), bar(-.102, .102, 16.758, 16.770), bar(-.102, -.090, 16.722, 16.758), bar(.090, .102, 16.722, 16.758)]
def lips():
    out = []
    for z0, z1, at in ((16.850, 17.000, lambda z: bowl.at(z)), (17.080, bowl.Z1, lambda z: bowl.at(z)), (bowl.Z1, bowl.HIGH[0]-.010, lambda z: bowl.up(z, 0))):
        for i in range(5):
            rings = []
            for z in (z0, z1):
                o = at(z); q = inset(o, .031); p, r = o[i], q[i]; n = ((r[0]-p[0])**2+(r[1]-p[1])**2)**.5; e = ((r[1]-p[1])/n, -(r[0]-p[0])/n)
                rings += [(a[0]+s*.013*e[0], a[1]+s*.013*e[1], z) for a in (p, r) for s in ((1, -1) if i else (-1,))]+([] if i else [(0, a[1], z) for a in (p, r)])
            out.append(chunk(rings))
    return flip(out)
def collar():
    c, d, _ = bowl.STUD; plate = [p for p in bowl.pieces if p.pn == "HD-205"][0].placed[0]; side = kit._unit((.15, *kit._cross(d, (1, 0, 0))[1:]))
    hits = [t for t in [i*.0005 for i in range(1000)] if plate.depth(tuple(a+b*t+.068*e for a, b, e in zip(c, d, side))) > 0]; t = min(hits)
    return [rod(tuple(a+b*(t-.014) for a, b in zip(c, d)), d, .014, .074, .062)]
def mask_collars():
    """A collar round each breathing slot of the mask, 42 in from its outer face, within |X| 0.105. They swing with the mask."""
    y = lambda z: .930+(z-15.731)*(.998-.930)/(16.188-15.731); out = []; t = .010
    for s in face.SLOTS:
        a, b, lo, hi = s.lo[0], s.hi[0], s.lo[2], s.hi[2]
        for x0, x1, z0, z1 in ((a-t, a, lo-t, hi+t), (b, b+t, lo-t, hi+t), (a, b, lo-t, lo), (a, b, hi, hi+t)):
            out.append(chunk([(x, y(z)-d, z) for x in (x0, x1) for z in (z0, z1) for d in (0, .042)]))
    return out
def roof_ribs(): return [box(-.27, .27, y-.007, y+.007, bowl.Z2+.0005-.012, bowl.Z2+.0005) for y in (-.130, -.270)]
def guard_ends():
    out = []
    hoop = {1: 16.660, 2: 16.515, 3: 16.115}
    for t in (1, 2, 3):
        lo, hi = guards.TIERS[t][1][4], hoop[t]-.010; cols = {4: [], 0: []}
        for z in (lo, hi):
            o = guards.ring(t, z)[0]; i = inset(o, guards.RIM[t]+.002)                 # as deep as the foot's rim and 12 thick, both 2 to spare
            f = lambda k, m: [(p[k][0]+(p[m][0]-p[k][0])*u, p[k][1]+(p[m][1]-p[k][1])*u, z) for p in (o, i) for u in (0, .014/(((p[m][0]-p[k][0])**2+(p[m][1]-p[k][1])**2)**.5))]
            cols[4] += f(4, 3); cols[0] += f(0, 1)
        out += [chunk(cols[4]), chunk(cols[0])]
    return flip(out)
def _piece(n, s, cut=()): return Piece(n, "armour's inner metal", "x", s, "", "", "", cut=cut)
def placed():
    """What stands still with the shell. The crest stud's collar ends flat at Z 17.000."""
    P = [_piece(n, s) for n, s in (("HD-221 foot", brow_foot()), ("HD-221 slot", slot_frame()), ("HD-201 lips", lips()), ("HD-206 ribs", roof_ribs()), ("HD-101 ends", guard_ends()))]
    P.append(_piece("HD-205 collar", collar(), [box(-.2, .2, .4, 1.1, 17.000, 17.100)]))
    return [q for p in P for q in p.placed]
def swinging(): return _piece("HD-311 collars", mask_collars()).placed
if __name__ == "__main__":
    for q in placed()+swinging(): print(f"  {q.key:14} {len(q.piece.add):3} solids  X{q.lo[0]:+.3f}..{q.hi[0]:+.3f}  Y{q.lo[1]:+.3f}..{q.hi[1]:+.3f}  Z{q.lo[2]:.3f}..{q.hi[2]:.3f}")
