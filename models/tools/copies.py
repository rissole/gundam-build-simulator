"""For designs drawn with the kit whose copies turn: the boosters' (design/torso/backpack/parts/kit.py) and the leg engine's (design/legs/engine/kit.py).
What chest.py asks of a design, as far as it is the same for both: finding the pieces of a number, how each copy stands against the modelled one, counts, budgets, the parts table.

A project's design.py puts its kit on the path, imports `kit`, then `solids`, then this, calls use(...) once and adds what is its own: RUNS, near, finish. Pure Python.
"""
import csv, functools, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
import kit
import solids
from solids import solid
solids.MEANT = 7                          # this kit draws round holes with 8 or 10 sides; only its hexagons are meant
sys.path.append(os.path.join(ROOT, 'design/torso/backpack/parts'))
import models                             # the boosters' own comparison of shapes; it works on any piece of this kit

kit.Placed.flip = property(lambda q: (1, 1, 1) if q.plain else None)
kit.laid = lambda p: bool(re.search(r'\b(loom|lead|seal|cable|coiled line|wire)$', p.name, re.I))      # soft: laid in by hand, checked where they lie


def both(pn): return re.sub('-[RL]$', '', pn)            # a right and a left that truly differ are one drawing with two numbers


def use(subs, runs, prefix, folder, pairs=()):
    """The project's sub-assemblies and runs. Gives a pair its two numbers: the design's pieces carry the bare one until here.
    pairs: the numbers that truly differ right and left, from the design's own table, since asking the kit for each piece takes most of a minute."""
    kit.handed = lambda p: kit.short(p.pn) in pairs
    global SUBS, RUNS, RUN, PREFIX, FOLDER, PIECES, PLACED, ORDER, WHERE, UNITS
    SUBS, RUNS, PREFIX, FOLDER = subs, runs, prefix, folder
    for s in subs.values():
        for p in s.pieces:
            if len(kit.names(p)) == 2:
                for q in p.placed: n, *at = q.key.split('@'); q.key = '@'.join([n+('-R' if models.det(q.rot) > 0 else '-L'), *at])
    RUN = {name: [prefix+k for k in ids.split()] for name, _, ids in runs}
    PIECES = [(n, p) for n, s in subs.items() for p in s.pieces]
    PLACED = [(n, q) for n, p in PIECES for q in p.placed]
    ORDER = {(n, g.id): i for n, s in subs.items() for i, g in enumerate(s.pages)}
    WHERE = {(n, g.id): g.where for n, s in subs.items() for g in s.pages}


@functools.lru_cache(None)
def of(pn):
    """Every placed piece of a part number in the axes of its sub-assembly, the one standing as drawn first."""
    return sorted([(n, q) for n, q in PLACED if kit.short(q.key) in (pn, pn+'-R', pn+'-L')], key=lambda t: (models.det(t[1].rot) < 0, not t[1].plain))


def first(placed):
    """The one that is modelled: as the design draws it, even where every real copy stands turned."""
    n, q = placed[0]; return (n, q) if q.plain else (n, kit.Placed(q.piece, (0, 0, 0), key=q.key))


def place(a, q):
    """How copy q stands against the modelled piece a: (rows of a turn, shift, mirrored first?, is the turn the design's own?), or None if it is another shape."""
    A, B = models.Body(a), models.Body(q); hand = models.det(q.rot)
    if q.piece is a.piece and hand > 0: return *models.after(B.T, models.inv(A.T)), False, True
    left = q.key.split('@')[0].endswith('-L') and not a.key.split('@')[0].endswith('-L')
    got = models.same(A, B, -1 if left else 1)
    if not got: return None
    R, t = got; return (tuple((-r[0], r[1], r[2]) for r in R), t, True, True) if left else (R, t, False, False)


def soft(p): return bool(re.search('rubber|foam|leather|felt|woven|webbing', p.made))


def count(pn): return len(of(pn))*SUBS[of(pn)[0][0]].units


FORGED = {}                               # number -> the most triangles for one of the structure that shows, which has forged depth to spend them on; a design's design.py fills it


def budget(p, most={'crane': 2400, 'two-hand': 1500, 'hand': 700, 'pocket': 320}):
    """Triangles for one: by its size and how it is carried, a little for every hole, and less the more of them the robot holds: what comes in dozens is small, and nobody looks at one alone."""
    if both(kit.short(p.pn)) in FORGED: return FORGED[both(kit.short(p.pn))]
    n = count(both(kit.short(p.pn))); return 20*round((most[p.carry]+20*min(40, len(p.cut)))*(1 if n <= 4 else .8 if n <= 12 else .6 if n <= 40 else .35)/20)


def rows(finish, group):
    """parts.csv, a row a number. group: number -> what it is made in where that is no run."""
    where = {pn: name for name, ids in RUN.items() for pn in ids}; seen = {}
    for n, p in PIECES:
        names = kit.names(p)
        for pn in names:
            r = seen.setdefault(pn, {'part_id': pn, 'name': getattr(kit, 'called', lambda p, pn: p.name)(p, pn), 'subassembly': n, 'qty': 0, 'drawn': 0, 'finish': finish(p)[0], 'material': finish(p)[1], 'made_of': p.made,
                                     'run': where.get(both(pn)) or (group(both(pn)) if pn.startswith(PREFIX) else 'Plain hardware'), 'carry': p.carry, 'size_mm': 'x'.join('%.0f' % (1000*v) for v in p.size)})
            r['drawn'] += len(p.placed)//len(names); r['qty'] += len(p.placed)//len(names)*SUBS[n].units
    return seen


def main(D):
    """`design.py RUN` prints the run's table for its brief; `design.py` writes parts.csv and adds up the triangles."""
    if len(sys.argv) > 1:
        print(f'| {PREFIX} | Name | Copies | Finish | Size, mm | Holes | Triangles |\n| --- | --- | --- | --- | --- | --- | --- |')
        for pn in RUN[sys.argv[1]]: p = of(pn)[0][1].piece; print(f"| {pn[3:]} | {p.name} | {count(pn)} | {D.finish(p)[1][2:]} | {' × '.join('%.0f' % (1000*v) for v in p.size)} | {len(p.cut)} | {D.budget(p)} |")
        return
    seen = D.rows(); os.makedirs(os.path.join(ROOT, FOLDER), exist_ok=True)
    with open(os.path.join(ROOT, FOLDER, 'parts.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(next(iter(seen.values()))), lineterminator='\n'); w.writeheader(); w.writerows(seen.values())
    print('%s/parts.csv: %d part numbers, %d pieces' % (FOLDER, len(seen), sum(r['qty'] for r in seen.values())))
    for name, ids in RUN.items(): print('%-24s %2d types %3d copies, %6d triangles one of each' % (name, len(ids), sum(map(count, ids)), sum(D.budget(of(i)[0][1].piece) for i in ids)))
    total, done = {}, set()
    for n, p in PIECES:
        k = both(kit.short(p.pn))
        if k in done: continue
        done.add(k); own = k.startswith(PREFIX); c = count(k); kind = 'hardware' if not own else 'up to 4 of a number' if c <= 4 else '5 to 12' if c <= 12 else '13 to 40' if c <= 40 else 'over 40'
        t = total.setdefault(kind, [0, 0, 0]); t[0] += 1; t[1] += c; t[2] += c*(D.budget(p) if own else 80)
    for k, (a, b, c) in total.items(): print('%-22s %4d drawings %5d pieces, %8d triangles if every one used all it may' % (k, a, b, c))
    print('all: %d' % sum(t[2] for t in total.values()))
