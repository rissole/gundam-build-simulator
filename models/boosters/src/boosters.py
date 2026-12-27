"""The tall boosters' models: the chest's tool (models/chest/src/chest.py, whose first page says how it is used) on the boosters' design (design.py beside this).

    import sys; sys.path.insert(0, 'models/boosters/src')
    from boosters import *
    r = Run('boosters_barrel_b'); o = r['BP-231']; ...; r.finish()
Places are in the axes of the run's sub-assembly: Booster axes (P, Q, A as X, Y, Z) for the thrust frame, robot axes for the spine.

  blender --background --factory-startup --python models/boosters/src/boosters.py -- start RUN      the starting sheet
  blender --background --factory-startup --python models/boosters/src/boosters.py -- blocks RUN     the block-outs through every check but the one for bare flats; writes nothing
  blender --background --factory-startup --python models/boosters/src/boosters.py -- faults         shows that the check catches what it should on this design's turned and mirrored copies
"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../chest/src')]
import design                              # this folder's, before the tool asks for one
from chest import *
import chest



def faults():
    """Each fault must be found for its reason, and the design itself must pass."""
    missed = 0
    def tell(ok, *a): nonlocal missed; missed += not ok; print('ok  ' if ok else 'NO  ', *a)
    r = Run('boosters_barrel_b', ['BP-231', 'BP-214']); r.bare = False; o = r['BP-231']; p = r.parts['BP-231']; a = math.radians(60); u = np.array((math.cos(a), math.sin(a), 0)); v = np.array((-u[1], u[0], 0))
    def lump(to, away, z, big): c = u*away+v*to; return lambda m: boolean(m, [r.solid('box', c[0]-big, c[0]+big, c[1]-big, c[1]+big, z-big, z+big, on=o)], 'UNION')
    hole = min(p.piece.cut, key=lambda c: abs(c.hi[0]-c.lo[0]-.0162)); q = [(l+h)/2 for l, h in zip(hole.lo, hole.hi)]
    for what, change, want in (('nothing changed', None, ''), ('moved 1 mm', lambda m: m.vertices.foreach_set('co', (points(m)+(0, 0, .001)).astype(np.float32).ravel()), 'kept'), ('a lump 25 mm out on the outside', lump(0, .455, -.45, .010), 'stands'),
                               ('an M16 hole plugged', lambda m: boolean(m, [r.solid('box', q[0]-.012, q[0]+.012, q[1]-.012, q[1]+.012, -.925, -.915, on=o)], 'UNION'), 'filled'), ('a lump on the seam, where the other half closes', lump(.431, -.018, -.46, .009), 'runs into BP-231')):
        m = p.solid.copy()
        if change: change(m); m.update()
        got = r.check('BP-231', m); tell(any(want in g for g in got) if want else not got, 'BP-231', what, '->', got or 'no fault')
    w = r.parts['BP-214'].places(); tell(len(w) == 3 and all(R is not None and not m for _, _, R, _, m in w), 'BP-214 finds its three places round the axis, turned, not mirrored')
    for pn, run, what, box, want in (('BP-329', 'boosters_spine_a', 'a pocket 16 mm wide that leaves 1 mm of a 2.1 m web', (.205, .229, -2.108, -2.092, 13.592, 13.608), 'a wall only'), ('BP-212', 'boosters_barrel_a', 'a flat pad 5 mm high over a screw head', None, 'new metal stands in H-')):
        r = Run(run, [pn]); r.bare = False; o = r[pn]; p = r.parts[pn]; m = p.solid.copy()
        if box: boolean(m, [r.solid('box', *box, on=o)], 'DIFFERENCE')
        else:
            b = next(b for _, b in around(p.q) if b.key.startswith('H-12035') and b.lo[2] < p.q.lo[2]); x, y = [(l+h)/2 for l, h in zip(b.lo, b.hi)][:2]; face = max(q[2] for q in (b.lo, ))+.012; boolean(m, [r.solid('box', x-.03, x+.03, y-.03, y+.03, face-.005, face+.002, on=o)], 'UNION')
        got = r.check(pn, m); tell(any(want in g for g in got), pn, what, '->', got or 'no fault')
    r = Run('boosters_cross_b', ['BP-324', 'BP-323']); w = r.parts['BP-324'].places(); tell([m for *_, m in w] == [False, True], 'BP-324 has a right and a mirrored left')
    w = r.parts['BP-323'].places(); tell(len(w) == 6 and all(R is not None and not m for _, _, R, _, m in w), 'BP-323, its own mirror image, is turned at all six places')
    print('PASS faults' if not missed else f'FAIL {missed}')


def chests(script, *args):
    """The chest's start.py (the sheet, and what it measures for facts.txt) or look.py, on the boosters' design; run.py calls them."""
    import runpy; sys.argv[1:] = ['--', *args]; runpy.run_path(os.path.join(HERE, '../../chest/src', script), run_name='__main__')


def some(run, *pns):
    """What start.py measures, for these parts alone and without the sheet: a whole run can take over five minutes."""
    import runpy; it = runpy.run_path(os.path.join(HERE, '../../chest/src/start.py'), run_name='start'); r = Run(run, ['BP-'+k for k in pns])
    for pn, p in r.parts.items():
        try: it['measure'](r, pn, p)
        except Exception as e: print('FACT', pn, f'NO  not measured: {type(e).__name__}: {e}')


if __name__ == '__main__':
    what, *rest = sys.argv[sys.argv.index('--')+1:]
    if what == 'faults': faults()
    elif what == 'measure' and rest[1:]: some(*rest)
    elif what in ('measure', 'look'): chests({'measure': 'start.py', 'look': 'look.py'}[what], *rest)
    else: chest.command()
