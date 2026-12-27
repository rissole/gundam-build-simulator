"""A booster part as numbers, for whoever can't start Blender: python3 models/boosters/src/facts.py RUN [208 209]
Its solids, its holes and who sits in them, what touches each side and how far the side is free, in millimetres and in the run's axes. The chest's facts() (models/chest/src/design.py on swarm/M3), for copies that stand turned.
"""
import csv, itertools, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import RUN, ROOT, both, finish, first, kit, models, near, of, solid
PARTS = os.path.join(ROOT, 'design/torso/backpack/parts')


def said(pn):
    """What the parts list says of it: its job, how it is held, by which tool."""
    for f in sorted(os.listdir(PARTS)):
        if f.endswith('.csv'):
            for l in csv.DictReader(open(os.path.join(PARTS, f), encoding='utf-8')):
                if both(kit.short(l.get('part_no') or '')) == pn: return '; '.join(f'{k}: {l[v]}' for k, v in (('job', 'job'), ('held by', 'joint'), ('tool', 'tool')) if l.get(v))
    return ''


def has(o, p, d=0): return all(l <= x <= h for l, x, h in zip(o.lo, p, o.hi)) and o.depth(tuple(p)) > d          # a gear's own formula only holds inside its box


def facts(pn, near_):
    """A part as numbers, robot millimetres, the copy that is modelled: its solids, its holes and who sits in them, what touches each side and how far the side is free."""
    sub, q = of(pn)[0]; real = q; q = first(of(pn))[1]; p = q.piece          # a part whose every copy stands turned is modelled as the design draws it: tell that one, its neighbours turned back with it
    if q is not real: near_ = [(n, o.moved(models.inv((real.rot, real.off)))) for n, o in near_ if o.key != real.key]
    put = q.put; zero = put((0, 0, 0)); turn_ = lambda d: [a-b for a, b in zip(put(tuple(d)), zero)]; lo = [min(a, b) for a, b in zip(q.lo, q.hi)]; hi = [max(a, b) for a, b in zip(q.lo, q.hi)]; mm = lambda v: ('%.1f' % (1000*v)).rstrip('0').rstrip('.'); XYZ = 'XYZ'
    at = lambda v: list(put(tuple(v))); row = lambda v: ', '.join(mm(x) for x in v); near_ = [(n, o) for n, o in near_ if o.key != q.key and all(min(o.lo[i], o.hi[i]) < hi[i]+.031 and max(o.lo[i], o.hi[i]) > lo[i]-.031 for i in range(3))]
    def say(s, at=at, way=turn_):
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
    out = [f'{pn} {p.name}: X {mm(lo[0])} to {mm(hi[0])}, Y {mm(lo[1])} to {mm(hi[1])}, Z {mm(lo[2])} to {mm(hi[2])}; {len(of(pn))} placed; goes in by {" then ".join("("+row(turn_(w))+")" for w in p.way) or "nothing"}']
    out += [f'  made  {p.made}; finish {finish(p)[1]}; {p.carry}; size '+' x '.join('%.0f' % (1000*v) for v in p.size), '  '+(said(pn) or 'job: not in the list')]
    out += ['  solid '+say(solid(s)) for s in p.add]
    for s in p.cut:
        t = solid(s); who = ''
        if t[0] == 'turn':
            o, d, reach = at(t[1]), turn_(t[2]), max(a for a, _ in t[3]); line = [[o[i]+d[i]*reach*k/40 for i in range(3)] for k in range(41)]; line = [v for v in line if all(lo[i]-.004 < v[i] < hi[i]+.004 for i in range(3))]
            who = ', '.join(dict.fromkeys(kit.short(b.piece.pn)+' '+b.piece.name for _, b in near_ if any(has(b, v, .0005) for v in line)))
        out.append('  hole  '+say(t)+(f' <- {who}' if who else ''))
    for ax in range(3):
        for side in (0, 1):
            hit = {}; N = 0; free = 1; u, v = [i for i in range(3) if i != ax]; step = -1 if not side else 1; face = (lo, hi)[side][ax]
            for a, b in itertools.product(range(20), range(20)):
                P = [0]*3; P[u] = lo[u]+(a+.5)/20*(hi[u]-lo[u]); P[v] = lo[v]+(b+.5)/20*(hi[v]-lo[v]); P[ax] = face-step*.0006
                if q.depth(tuple(P)) <= 0: continue
                N += 1
                for d in (.0004, .002, .005, .01, .02, .03):
                    P[ax] = face+step*d; o = next((o for _, o in near_ if has(o, P)), None)
                    if o:
                        if d == .0004: h = hit.setdefault(kit.short(o.piece.pn)+' '+o.piece.name, [0, 9e9, -9e9, 9e9, -9e9]); h[0] += 1; h[1:] = [min(h[1], P[u]), max(h[2], P[u]), min(h[3], P[v]), max(h[4], P[v])]
                        else: free = min(free, d)
                        break
            if N: out.append(f'  side {"-+"[side]}{XYZ[ax]}: '+('; '.join(f'{k} touches {100*h[0]//N}% in {XYZ[u]} {mm(h[1])} to {mm(h[2])}, {XYZ[v]} {mm(h[3])} to {mm(h[4])}' for k, h in hit.items()) or 'nothing touches')+('; clear for 30' if free == 1 else f'; the next thing stands within {mm(free)}'))
    return out


if __name__ == '__main__':
    run = sys.argv[1]; around = near(run)
    for pn in ['BP-'+k.removeprefix('BP-') for k in sys.argv[2:]] or RUN[run]: print('\n'.join(facts(pn, around)))
