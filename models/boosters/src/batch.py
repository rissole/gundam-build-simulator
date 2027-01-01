"""The boosters' round, plain and small parts, a set at a time and without a modeller, by the chest's shapes (models/chest/src/made.py, outlines.py, small.py, cables.py).

  blender --background --factory-startup --python models/boosters/src/batch.py -- SET [--no-sheet] [152 ...]      with numbers: check only those, nothing saved

SETS in batch_sets.py: number -> how it is made. Writes models/boosters/boosters_SET.blend and output/boosters_SET.glb and .jpg.
  ''                   the design's own solids, every outward edge broken as far as the check allows
  '0: s40:3,2 G5:3,1'  the same, then cut on the design's round solid 0: the features of outlines.py (f flats, s slot, h hexagon socket, x cross hole, o holes on a circle, y radial slots) and here
                       G5:3,1[,R]  a groove 3 wide and 1 deep round it at 5, from radius R (else its own) in;   I5:3,1,R  the same in a bore of radius R;   K2..9:16,1  16 grips along it, 1 deep
                       more on another solid after ' ; '
  '= 0/12c1 ...'       a whole outline as outlines.py has it, for a part whose profile is another
  ('coil', wire, turns)     a spring wound inside the design's tube;   ('wave', sheet, waves)     a wavy ring of spring sheet;   ('cable', bend, sides)     a wire with the original plugs and bores
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boosters import *
import chest
full = chest.full
import made as M
chest.full = full
O, S, C = M.O, M.S, M.C
from batch_shapes import prepare, wired, finish_exposed, bell_seats
from batch_sets import SETS, LIMIT, GROWN, GIVES


class Batch(M.Small):
    def __init__(r, name, ids):
        super().__init__(name, ids)
        # Small assumes that anything outside CH- is generic fastener stock.
        # BP parts must meet normal limits for wall thickness and screw seats.
        r.fine.clear()

    def limit(r, pn):
        if pn[3:] in LIMIT:
            return LIMIT[pn[3:]]
        n = len(r.parts[pn].where)
        return max(Run.limit(r, pn), 900 if n < 9 else 600 if n < 31 else 320)

    def copies(r, pn):
        try: super().copies(pn)
        except ValueError: r.parts[pn].where = r.parts[pn].places()


def tools(r, o, spec):
    """What a spec cuts from the design's own solids."""
    rods = r.rods(o); out = []
    for bit in spec.split(' ; '):
        i, _, text = bit.partition(': '); at, way, line = rods[int(i)]; z = [1000*a for a, _ in line]; R = 1000*max(q for _, q in line); toward = D.kit._basis(tuple(way))[1]; mine = []; rest = []
        for w in text.split():
            if w[0] not in 'GIK': rest.append(w); continue
            a, _, b = w[1:].partition(':'); a = [float(x) for x in a.split('..')]; b = [float(x) for x in b.split(',')]
            if w[0] == 'G': q = b[2] if b[2:] else R; mine.append(S.lathe([(v/1000, u/1000) for v, u in ((a[0], q-b[1]), (a[0], q+1.5), (a[0]+b[0], q+1.5), (a[0]+b[0], q-b[1]))], max(16, O.sides(R))))
            elif w[0] == 'I': mine.append(S.lathe([(v/1000, u/1000) for v, u in ((a[0], b[2]-1), (a[0], b[2]+b[1]), (a[0]+b[0], b[2]+b[1]), (a[0]+b[0], b[2]-1))], max(16, O.sides(R))))
            else:
                n, deep = int(b[0]), b[1]; wide = min(2.2*deep, .3*math.tau*R/n)
                for j in range(n): t = O.rod(wide/1000, a[0]/1000, a[1]/1000, 6); t.transform(Matrix.Rotation(math.tau*(j+.5)/n, 4, 'Z')@Matrix.Translation(((R+wide-deep)/1000, 0, 0))); mine.append(t)
        cut, _ = O.features(' '.join(rest), min(z), max(z)); out += [r.put(o, m, at, way, toward) for m in mine+cut]
    return out


def plain(r, o, spec=''):
    """The design's solids with broken edges, its holes, and what the spec cuts. Smaller edges before it gives up; the features go last."""
    p = r.parts[o.name]; thin = min(min(a.hi[i]-a.lo[i] for i in range(3)) for a in p.piece.add); said = []
    for cuts in ([spec, ''] if spec else ['']):
        for w in (M.broken(thin), M.broken(thin)/2, 0):
            r.body(o)
            if w: M.soften(o.data, w)
            r.holes(o)
            if cuts: r.cut(o, *tools(r, o, cuts))
            bad = r.check(o.name, o.data)
            if not bad: break
            said = said or bad
        if not bad: break
    if not w or cuts != spec or bad: print('   ', o.name, p.piece.name+':', 'edges as drawn' if not w else 'no features' if cuts != spec else '', *[b[:230] for b in said[:2]])


def wave(r, o, t, n, seg=12):
    """A wave washer in its sleeve. A flat end turn bears on the ball race.
    The seal spring follows the outer taper of the seal collar."""
    at, way, a, b, h = M.sleeve(r, o)
    t /= 1000
    end = .0016 if o.name == 'BP-112' else 0.
    taper = b-r.rods(o)[0][2][1][1]
    m = n*seg
    V, F = [], []
    for i in range(m):
        q = math.tau*i/m
        lo = (h-t-end)*(.5-.5*math.cos(n*q))
        hi = lo+t
        for u, z in ((a, lo), (b-lo*taper/h, lo), (b-hi*taper/h, hi), (a, hi)):
            V.append((u*math.cos(q), u*math.sin(q), z))
        F += [(4*i+j, 4*((i+1) % m)+j, 4*((i+1) % m)+(j+1) % 4, 4*i+(j+1) % 4) for j in range(4)]
    spring = S.mesh(V, F)
    if end:
        bearing = S.lathe([(h, a), (h, b), (h-end-.0002, b), (h-end-.0002, a)], m)
        boolean(spring, [bearing], 'UNION')
    r.shaped(o, r.put(o, spring, at, way))


def shape(r, o):
    k = o.name[3:]; how = SETS[NAME][k]
    if how and how[0] == 'coil': M.spring(r, o)
    elif how and how[0] == 'cable': wired(r, o, *how[1:], O, C)
    elif how and how[0] == 'wave': wave(r, o, *how[1:])
    elif k in ('303', '304', '568', '587'): finish_exposed(r, o)
    elif how[:2] == '= ': M.formed(r, o)
    else:
        plain(r, o, how)
        if k in ('264', '274', '276'):
            bell_seats(r, o)


if __name__ == '__main__':
    sys.stdout.reconfigure(line_buffering=True)
    NAME, *some = sys.argv[sys.argv.index('--')+1:]
    sheet = '--no-sheet' not in some
    if not sheet: some.remove('--no-sheet')
    mine = SETS[NAME]; prepare(mine); O.ALL.clear(); C.CABLE.clear()
    for k, how in mine.items():
        if how and how[0] == 'coil': M.COIL['BP-'+k] = how[1:]; LIMIT.setdefault(k, 120*math.ceil(how[2])+260)
        elif how and how[0] == 'cable': C.CABLE[k] = how[1:]; LIMIT.setdefault(k, 1900)
        elif how[:2] == '= ': O.ALL[k] = how[2:]
    ids = ['BP-'+k for k in some or mine]
    # Asking the exporter just for the right number silently omits the left.
    # Check both the handed drawings and the copy counts before making solids.
    rows = D.rows()
    for pn in ids:
        if D.both(pn) != pn:
            raise ValueError(f'{pn}: request the drawing without the hand so all its copies are exported')
        wanted = {k: int(v['drawn']) for k, v in rows.items() if D.both(k) == pn}
        counts = {}
        for _, q in D.of(pn):
            key = D.kit.short(q.key)
            counts[key] = counts.get(key, 0)+1
        if not wanted or counts != wanted:
            raise ValueError(f'{pn}: expected {wanted}, found {counts}')
    r = Batch('boosters_'+NAME, ids)
    r.lines = {}
    sys.argv = sys.argv[:sys.argv.index('--')+1]
    for pn, (why, *give) in GIVES.items():
        if 'BP-'+pn in r.parts: r.together('BP-'+pn, why, *('BP-'+q for q in give))
    for pn in r.parts: r.shape(pn, lambda o: shape(r, o))
    if some:
        bad = r.bad[:]
        for pn in r.parts:
            bad += r.check(pn, r[pn].data)
            print(pn, triangles(r[pn].data), 'triangles, at most', r.limit(pn))
        print(*('NO  '+b for b in bad), sep='\n')
        ended(bad)
    else:
        for u in M.apart(r): r.bad.append('cables %.1f mm in each other: %s %s at %s' % u)
        r.finish(small=True, sheet=sheet, grow={'BP-'+k: GROWN.get(k, .025) for k in mine if k in C.CABLE or k in GROWN})
