"""The chest's design as data for modelling: which pieces a run holds, their solids and holes, places and neighbours.

Read from design/torso/chest/parts (the kit) every time, so a changed size there reaches the models. Pure Python; Blender is not needed.

    python3 models/chest/src/design.py             writes models/chest/parts.csv and prints one line a run
    python3 models/chest/src/design.py RUN         the run's table for its brief
    python3 models/chest/src/design.py facts RUN [665 661]     every solid, hole and touching neighbour in robot millimetres, for whoever can't start Blender
How a solid is written as data: models/tools/solids.py.
"""
import csv, itertools, os, re, sys
sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
PARTS = os.path.join(ROOT, 'design/torso/chest/parts')
sys.path[:0] = [PARTS, os.path.join(ROOT, 'models/tools')]
import kit
from solids import solid, solids          # before whole: it marks the kit's shapes as they are drawn
import model_runs, whole

FOLDER, PREFIX = 'models/chest', 'CH-'           # what chest.py asks its design for, beside the functions below


SUBS = whole.subs()
OWN, HARD, USED, RUNS, FAMILY, _ = model_runs.sort()
def both(pn): return re.sub('-[RL]$', '', pn)            # a mirrored pair is one drawing with two numbers, CH-110-R and CH-110-L: modelled once, as CH-110
RUN = {name: list(dict.fromkeys(k if k[0].isalpha() else 'CH-'+both(k) for k in ids)) for name, _, ids in RUNS}
PIECES = [(n, p) for n, s in SUBS.items() for p in s.pieces]
ON_HOIST = lambda pn: kit.EYES.get(kit.eyed(pn), ('hoist',))[0] == 'hoist'            # only the floor hoist lifts by eyes; the crane has magnets, so its parts get no threads, whatever kit.EYES still lists
for _n, _p in PIECES+[(n, p) for n, s in SUBS.items() for p in s.lefts]:
    if not ON_HOIST(_p.pn): _p.cut = [c for c in _p.cut if not hasattr(c, 'eye')]
PLACED = [(n, q) for n, p in PIECES for q in p.placed]
LEFTS = [(n, q) for n, s in SUBS.items() for p in s.lefts for q in p.placed]      # what only the second, mirrored unit of a sub-assembly has: the design draws one unit, so PLACED holds the right ones alone
TWIN = {kit.short(q.piece.twin) for _, q in LEFTS}
ORDER = {(n, g.id): i for n, s in SUBS.items() for i, g in enumerate(s.pages)}
WHERE = {(n, g.id): g.where for n, s in SUBS.items() for g in s.pages}


def of(pn):
    """Every placed piece of a part number, the one standing as drawn first. CH-110 finds its right and its left."""
    mine = lambda all_: [(n, q) for n, q in all_ if kit.short(q.key) in (pn, pn+'-R', pn+'-L')]
    return sorted(mine(PLACED), key=lambda t: t[1].flip != (1, 1, 1))+mine(LEFTS)


def first(placed): return next((p for p in placed if kit.short(p[1].key).endswith('-R')), placed[0])              # the one that is modelled: of a pair the right one, the left is its mirror image
def near(run, only=None):
    """Whatever may touch a run's parts; the main screen is drawn on its bench. Where the run has lefts of a mirrored unit, that whole unit stands on its side too."""
    units = {n for pn in only or RUN[run] for n, q in LEFTS if both(kit.short(q.key)) == pn}
    return [(n, q) for n, q in PLACED if not (n == 'screens' and q.piece.page.startswith('m-'))]+[(n, q) for n, q in LEFTS if n in units]+[(n, q) for n in units for q in kit.across(SUBS[n]) if kit.short(q.piece.pn) not in TWIN]


# Colours of the design to the kit's finishes (design/visual-design/chest-finishes.md). The robot's own yellow is ochre: bright yellow belongs to the workshop's machines.
FINISH = {'frame': ('dark steel', 'K.Frame'), 'dark': ('dark steel', 'K.Frame'), 'steel': ('machined steel', 'K.Steel'), 'yellow': ('ochre', 'K.Ochre'), 'ochre': ('ochre', 'K.Ochre'),
          'ivory': ('off-white', 'K.Ivory'), 'cockpit': ('cockpit grey', 'K.Grey'), 'rubber': ('black rubber', 'K.Rubber'), 'copper': ('copper', 'K.Copper'), 'brass': ('bronze', 'K.Bronze'),
          'glass': ('blue glass', 'K.BlueGlass'), 'leather': ('leather', 'K.Leather'), 'green': ('motor green', 'K.MotorGreen'), 'red': ('red', 'K.Red')}
OTHER = {'CH-543': ('clear glass', 'K.Glass'), 'CH-542': ('off-white', 'K.Ivory'), 'CH-774': ('black rubber', 'K.Rubber'), 'CH-825': ('black rubber', 'K.Rubber'),       # drawn in one colour, worn in another
         'CH-180': ('dark steel', 'K.Frame'), 'CH-894-B': ('dark steel', 'K.Frame'), 'CH-665': ('dark steel', 'K.Frame')}                                      # lamps, whose lens is K.Ivory; tiles, whose face is K.BlueGlass


def finish(p):
    if p.mat == 'steel' and re.search('harden|chrom|polish|spring|nickel', p.made): return ('bright steel', 'K.Chrome')
    if p.pn[:2] == 'R-': return ('bright steel', 'K.Chrome')                                          # spring rings are all alike, none is a handle
    if p.pn[:2] in ('H-', 'C-', 'L-', 'N-'): return FINISH['steel']                                    # screws and nuts are bare steel: ochre is for handles
    return OTHER.get(both(kit.short(p.pn))) or FINISH[p.mat]


def soft(p):
    """What can't lose paint and show metal: no bright chips there."""
    return bool(re.search('rubber|foam|leather|felt|woven|webbing|cable', p.made))


def budget(p):
    """Triangles for one: by how it is carried, a little for every hole, a quarter more over 1 m; small ones that come in dozens get less."""
    if p.carry == 'pocket' and len(of(kit.short(p.pn))) > 11: return 320
    return int((1.25 if max(p.size) > 1 else 1)*({'crane': 2200, 'trolley': 2200, 'hoist': 2200, 'two-hand': 1600, 'hand': 900, 'pocket': 420}[p.carry]+30*len(p.cut)))


def rows():
    where = {pn: name for name, ids in RUN.items() for pn in ids}
    family = {'CH-'+k: name for name, ids in FAMILY.items() for k in ids}
    seen = {}
    for n, p in PIECES+[(n, p) for n, s in SUBS.items() for p in s.lefts]:
        pn = kit.short(p.pn)
        r = seen.setdefault(pn, {'part_id': pn, 'name': p.name, 'subassembly': n, 'qty': 0, 'drawn': 0, 'finish': finish(p)[0], 'material': finish(p)[1], 'made_of': p.made,
                                 'run': where.get(pn) or where.get(both(pn)) or family.get(pn) or family.get(both(pn)) or 'Plain hardware', 'carry': p.carry, 'size_mm': 'x'.join('%.0f' % (1000*v) for v in p.size)})
        page = next(g for g in SUBS[n].pages if g.id == p.page)
        r['qty'] += len(p.placed)*whole.times(n, SUBS[n], page)//(2 if pn in TWIN or p in SUBS[n].lefts else 1)      # of a mirrored pair half are right, half left
        r['drawn'] += len(p.placed)
    return seen


def said(pn):
    """What the parts list says of it: its job, how it is held, by which tool."""
    for f in sorted(os.listdir(PARTS)):
        if f.endswith('.csv'):
            for l in csv.DictReader(open(os.path.join(PARTS, f), encoding='utf-8')):
                if both(kit.short(l.get('part_no') or '')) == pn: return '; '.join(f'{k}: {l[v]}' for k, v in (('job', 'job'), ('held by', 'joint'), ('tool', 'tool')) if l.get(v))
    return ''


def facts(pn):
    """A part as numbers, robot millimetres, the copy that is modelled: its solids, its holes and who sits in them, what touches each side and how far the side is free."""
    sub, q = of(pn)[0]; p = q.piece; F, off = q.flip, q.off; lo = [min(a, b) for a, b in zip(q.lo, q.hi)]; hi = [max(a, b) for a, b in zip(q.lo, q.hi)]; mm = lambda v: ('%.1f' % (1000*v)).rstrip('0').rstrip('.'); XYZ = 'XYZ'
    at = lambda v: [v[i]*F[i]+off[i] for i in range(3)]; row = lambda v: ', '.join(mm(x) for x in v); near_ = [(n, o) for n, o in PLACED if o is not q and all(min(o.lo[i], o.hi[i]) < hi[i]+.031 and max(o.lo[i], o.hi[i]) > lo[i]-.031 for i in range(3))]
    def say(s, at=at, way=lambda d: [a*b for a, b in zip(d, F)]):
        if s[0] == 'moved':                              # drawn in one place, standing in another: told where it stands
            back = lambda v: [sum(s[2][k][i]*v[k] for k in range(3)) for i in range(3)]; return say(s[1], lambda v: at(back([a-b for a, b in zip(v, s[3])])), lambda d: way(back(d)))
        if s[0] == 'cut': return say(s[1], at, way)+' less '+'; '.join(dict.fromkeys(say(t, at, way) for t in s[2]))
        if s[0] == 'join': return ' + '.join(say(t, at, way) for t in s[1])
        if s[0] == 'turn':
            o, d, line = at(s[1]), way(s[2]), s[3]; way = max(range(3), key=lambda i: abs(d[i])); inner = [r for _, r in line if r]; straight = abs(d[way]) > .9999
            rim = f'radius {mm(inner[0])}' if len(set(inner)) == 1 else 'profile (along, radius) '+' '.join(f'({mm(a)}, {mm(r)})' for a, r in line)
            if not straight: return f'round, from ({row(o)}) along ({", ".join("%.3f" % c for c in d)}) for {mm(max(a for a, _ in line))}, {rim}'
            e = [o[way]+d[way]*a for a in (min(a for a, _ in line), max(a for a, _ in line))]; c = ', '.join(f'{XYZ[i]} {mm(o[i])}' for i in range(3) if i != way); return f'round along {XYZ[way]} {mm(e[0])} to {mm(e[1])} at {c}, {rim}'+(f', {s[4]} sides' if len(s) > 4 and 2 < s[4] < 12 else '')
        pts = [at(v) for v in (s[1] if s[0] == 'hull' else [v for f in s[1] for v in f])]; a, b = [min(v[i] for v in pts) for i in range(3)], [max(v[i] for v in pts) for i in range(3)]; box = ', '.join(f'{XYZ[i]} {mm(a[i])} to {mm(b[i])}' for i in range(3))
        n = {tuple(round(x, 5) for x in v) for v in pts}
        if len(n) == 8 and all(any(abs(v[i]-e) < 1e-5 for e in (a[i], b[i])) for v in n for i in range(3)): return 'box '+box
        flat = next((i for i in range(3) if all(min(abs(v[i]-a[i]), abs(v[i]-b[i])) < 1e-5 for v in n) and {tuple(x for j, x in enumerate(v) if j != i) for v in n if abs(v[i]-a[i]) < 1e-5} == {tuple(x for j, x in enumerate(v) if j != i) for v in n if abs(v[i]-b[i]) < 1e-5}), None)
        if flat is None or len(n) > 40: return f'solid of {len(n)} corners in {box}' + ('' if len(n) > 16 else ': '+' '.join(f'({row(v)})' for v in sorted(n)))
        u, w = [i for i in range(3) if i != flat]; ring = {(v[u], v[w]) for v in n}; m = [sum(c[k] for c in ring)/len(ring) for k in (0, 1)]; import math
        return f'plate {XYZ[flat]} {mm(a[flat])} to {mm(b[flat])}, outline {XYZ[u]}{XYZ[w]} '+' '.join(f'({mm(x)}, {mm(y)})' for x, y in sorted(ring, key=lambda c: math.atan2(c[1]-m[1], c[0]-m[0])))
    out = [f'{pn} {p.name}: X {mm(lo[0])} to {mm(hi[0])}, Y {mm(lo[1])} to {mm(hi[1])}, Z {mm(lo[2])} to {mm(hi[2])}; {len(of(pn))} placed; goes in by {" then ".join("("+row([a*b for a, b in zip(w, F)])+")" for w in p.way) or "nothing"}']
    out += [f'  made  {p.made}; finish {finish(p)[1]}; {p.carry}; size '+' x '.join('%.0f' % (1000*v) for v in p.size), '  '+(said(pn) or 'job: not in the list')]
    out += ['  solid '+say(solid(s)) for s in p.add]
    for s in p.cut:
        t = solid(s); who = ''
        if t[0] == 'turn':
            o, d, reach = at(t[1]), [a*b for a, b in zip(t[2], F)], max(a for a, _ in t[3]); line = [[o[i]+d[i]*reach*k/40 for i in range(3)] for k in range(41)]; line = [v for v in line if all(lo[i]-.004 < v[i] < hi[i]+.004 for i in range(3))]
            who = ', '.join(dict.fromkeys(kit.short(b.piece.pn)+' '+b.piece.name for _, b in near_ if any(b.depth(tuple(v)) > .0005 for v in line)))
        out.append('  hole  '+say(t)+(f' <- {who}' if who else ''))
    for ax in range(3):
        for side in (0, 1):
            hit = {}; N = 0; free = 1; u, v = [i for i in range(3) if i != ax]; step = -1 if not side else 1; face = (lo, hi)[side][ax]
            for a, b in itertools.product(range(20), range(20)):
                P = [0]*3; P[u] = lo[u]+(a+.5)/20*(hi[u]-lo[u]); P[v] = lo[v]+(b+.5)/20*(hi[v]-lo[v]); P[ax] = face-step*.0006
                if q.depth(tuple(P)) <= 0: continue
                N += 1
                for d in (.0004, .002, .005, .01, .02, .03):
                    P[ax] = face+step*d; o = next((o for _, o in near_ if o.depth(tuple(P)) > 0), None)
                    if o:
                        if d == .0004: h = hit.setdefault(kit.short(o.piece.pn)+' '+o.piece.name, [0, 9e9, -9e9, 9e9, -9e9]); h[0] += 1; h[1:] = [min(h[1], P[u]), max(h[2], P[u]), min(h[3], P[v]), max(h[4], P[v])]
                        else: free = min(free, d)
                        break
            if N: out.append(f'  side {"-+"[side]}{XYZ[ax]}: '+('; '.join(f'{k} touches {100*h[0]//N}% in {XYZ[u]} {mm(h[1])} to {mm(h[2])}, {XYZ[v]} {mm(h[3])} to {mm(h[4])}' for k, h in hit.items()) or 'nothing touches')+('; clear for 30' if free == 1 else f'; the next thing stands within {mm(free)}'))
    return out


def main():
    if sys.argv[1:2] == ['facts']:
        for pn in ['CH-'+k.removeprefix('CH-') for k in sys.argv[3:]] or RUN[sys.argv[2]]: print('\n'.join(facts(pn)))
        return
    seen = rows()
    if len(sys.argv) > 1:
        print('| CH- | Name | Drawn | Material | Size, mm | Holes | Triangles |\n| --- | --- | --- | --- | --- | --- | --- |')
        for pn in RUN[sys.argv[1]]:
            p = of(pn)[0][1].piece; r = dict(seen[kit.short(p.pn)], drawn=len(of(pn)))
            print(f"| {pn[3:]} | {p.name} | {r['drawn']} | {r['material'][2:]} | {r['size_mm'].replace('x', ' × ')} | {len(p.cut)} | {budget(p)} |")
        return
    with open(os.path.join(ROOT, 'models/chest/parts.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(next(iter(seen.values()))), lineterminator='\n'); w.writeheader(); w.writerows(seen.values())
    print('models/chest/parts.csv: %d part numbers, %d pieces in the chest, %d drawn' % (len(seen), sum(r['qty'] for r in seen.values()), sum(r['drawn'] for r in seen.values())))
    for name, ids in RUN.items():
        print('%-22s %2d types %3d drawn, %6d triangles one of each' % (name, len(ids), sum(len(of(i)) for i in ids), sum(budget(of(i)[0][1].piece) for i in ids)))


if __name__ == '__main__': main()
