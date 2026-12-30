"""Are a part's outer edges broken? The chest's tool sees pockets, seats and holes, not an edge left square, and beside the finished chest a square edge looks like cut sheet.

Measured along the edges the drawing has with its holes left out, so a hole's mouth and a pocket's rim never count. Not counted either: edges under 60 degrees, edges a hole takes away, edges another part covers, and what design.SQUARE names.
A place is broken when the model's surface runs at least BROKEN under the drawn edge, a 45 degree facet 1.3 mm wide a side, or when the model is smooth there: a step of a few hundredths where the drawing lets one solid end in another is no edge.

    blender --background --factory-startup --python models/arms/src/edges.py -- chest RUN [NUMBER ...]     reads the saved .blend of a finished run (chest, boosters or arms) and prints each part's share, or the drawing's own edges when nothing is saved; writes nothing
"""
import os, sys
sys.dont_write_bytecode = True
_HERE = os.path.dirname(os.path.abspath(__file__))
if __name__ == '__main__':
    WHOSE, NAME, *PICK = sys.argv[sys.argv.index('--')+1:]; sys.path[:0] = [os.path.join(_HERE, '../..', WHOSE, 'src'), os.path.join(_HERE, '../../chest/src')]
    if WHOSE != 'chest': __import__(WHOSE)
from chest import *

BROKEN = .0009      # m
STEP = .005         # m between the places looked at
BEND, NEAR = .17, .0025      # radians, m: the model has an edge at a place when it bends outwards by more than BEND this near to it; low enough to find both sides of a facet too small to count
SHOWN = .004        # m: a place is covered when another part has metal this far out from the edge


def drawn(p, square=(), hide=True):
    """Along the outer edges as drawn: places, the metres each stands for, and which edge it is on. square: boxes in the run's axes, (lo, hi), whose edges stay as drawn."""
    raw = p.fill(False); bm = bmesh.new(); bm.from_mesh(raw); bpy.data.meshes.remove(raw); P, W, L, G = [], [], [], []
    sharp = [e for e in bm.edges if e.is_manifold and e.calc_length() > 1e-5 and e.calc_face_angle_signed(0) > 1]; group = {e: i for i, e in enumerate(sharp)}
    def head(i):
        while i != up[i]: i = up[i]
        return i
    up = list(range(len(sharp)))
    for e in sharp:                                                             # a round edge is many short ones: one name for what turns under 30 degrees
        for v in e.verts:
            for k in v.link_edges:
                if k in group and k is not e and (e.other_vert(v).co-v.co).angle(v.co-k.other_vert(v).co) < .52: up[head(group[e])] = head(group[k])
    for e in sharp:
        a, b = (np.array(v.co) for v in e.verts); far = np.linalg.norm(b-a); n = int(far/STEP)+1; out = sum((f.normal for f in e.link_faces), Vector()).normalized()
        for i in range(n): P.append(a+(b-a)*(i+.5)/n); W.append(out[:]); L.append(far/n); G.append(head(group[e]))
    bm.free(); P, W, L, G = np.array(P).reshape(-1, 3), np.array(W).reshape(-1, 3), np.array(L), np.array(G, int); t = tree(p.solid); at = P+p.at
    keep = np.array([t.find_nearest(Vector(q))[3] < 1e-4 for q in P], bool); near = [b for _, b in around(p.q, .01)]
    for i in np.nonzero(keep)[0]:
        x = at[i]+SHOWN*W[i]
        keep[i] = not (hide and any(all(l < v < h for l, v, h in zip(b.lo, x, b.hi)) and b.depth(tuple(x)) > 0 for b in near)) and not any(all(l <= v <= h for l, v, h in zip(lo, at[i], hi)) for lo, hi in square)
    return P[keep], L[keep], G[keep]


def left_square(m, P):
    """Which of the places P of the drawn edges the model m leaves square."""
    t = tree(m); on = np.array([t.find_nearest(Vector(q))[3] < BROKEN for q in P], bool)
    if on.any():
        bm = bmesh.new(); bm.from_mesh(m); Q = P[on]; near = np.full(len(Q), 9.)
        for e in bm.edges:
            if not e.is_manifold or e.calc_face_angle_signed(0) < BEND: continue
            a, b = (np.array(v.co) for v in e.verts); w = np.nonzero(((Q > np.minimum(a, b)-NEAR) & (Q < np.maximum(a, b)+NEAR)).all(1))[0]
            if len(w): d = b-a; h = np.clip(((Q[w]-a)@d)/(d@d+1e-18), 0, 1); near[w] = np.minimum(near[w], np.linalg.norm(Q[w]-a-h[:, None]*d, axis=1))
        bm.free(); on[on] = near < NEAR
    return on


def square(p, m, boxes=(), hide=True, but=()):
    """but: numbers of edges that aren't asked. (share of the outer edge that is broken, its metres, the longest square edges: metres, one end, the other end)."""
    if not hasattr(p, 'rim'): p.rim = drawn(p, boxes, hide)
    P, L, G = p.rim
    if len(but): on = ~np.isin(G, list(but)); P, L, G = P[on], L[on], G[on]
    if not len(P) or L.sum() < .05: return 1., 0., []
    left = left_square(m, P); out = []
    for g in set(G[left]): w = left & (G == g); Q = P[w]+p.at; out.append((L[w].sum(), [round(float(v), 3) for v in Q.min(0)], [round(float(v), 3) for v in Q.max(0)]))
    return 1-L[left].sum()/L.sum(), L.sum(), sorted(out, key=lambda o: -o[0])


if __name__ == '__main__':
    r = Run(NAME, [full(k) for k in PICK] or None); path = os.path.join(ROOT, D.FOLDER, NAME+'.blend'); kept = {}
    if os.path.exists(path):
        with bpy.data.libraries.load(path) as (src, dst): names = list(src.meshes); dst.meshes = list(names)
        kept = dict(zip(names, dst.meshes))
    for pn, p in r.parts.items():
        m = kept.get(pn) or next((m for k, m in kept.items() if k.startswith(pn)), p.solid)
        share, long, left = square(p, m, getattr(D, 'SQUARE', {}).get(pn, ()), pn not in getattr(D, 'LOOSE', ())); print(f'EDGE {pn} {p.piece.name[:30]}{" as drawn" if m is p.solid else ""}: {100*share:.0f}% of {long:.2f} m broken, {len(left)} square', *(f'| {1000*a:.0f} mm {b} {c}' for a, b, c in left[:12]))
