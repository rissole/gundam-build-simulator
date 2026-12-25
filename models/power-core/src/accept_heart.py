"""Acceptance of heart.glb and heart-works.glb, apart and together. Run in Blender from the repository root, as accept_door.py.
The design is heart_checks.py. How each piece goes in is checked by heart.py and heart-works.py themselves."""
import sys

import numpy as np

sys.dont_write_bytecode = True
sys.path[:0] = ['models/power-core/src', 'design/torso/core']
import accept as A
import heart_checks as H

heart, works = (A.load('models/power-core/output/%s.glb' % n) for n in ('heart', 'heart-works'))
parts = heart+works
FIN = {**A.FINISH, 'copper': 'Copper', 'white ceramic': 'Ivory', 'amber glass': 'CoreGlass', 'red': 'Red'}
OWN = {'PC-413': ['K.CoreGlow'], 'PC-435': ['K.Copper', 'K.Frame']}      # the frosted tube; the cartridge and its button
A.table([p for p in parts if p.pid not in OWN], None, FIN)
A.ok({p.pid: sorted(p.material) for p in parts if p.pid in OWN} == OWN, 'the arc tube glows, the starter is dark steel with a copper button')
P = {p['id']: p for p in H.pieces() if p['part'].startswith('PC-') and p['part'][3:].isdigit()}
A.ok(sorted(P) == sorted(p.name for p in parts), 'the two files hold every piece of the heart but the plain screws and washers')
A.ok({(p.x['merge_group'], p.x['motion_group']) for p in parts} == {('PC-140', 'heart')}, 'all of it is PC-140 and slides as heart')
for ps, name in ((heart, 'heart'), (works, 'heart-works')):
    print('--', name); A.solids(ps, 25000, narrow={'PC-405': 'a ring 4 thick, out of sight'})
q = 1000*np.vstack([p.points() for p in parts]); r = np.hypot(q[:, 0], q[:, 2]).max()
A.ok(r < 180.01 and abs(q[:, 1].min()+1055) < .01 and abs(q[:, 1].max()-245) < .01, 'r %.2f, Y %.2f to %.2f' % (r, q[:, 1].min(), q[:, 1].max()))
SIZE = {401: (103, 180, -1055, -775), 402: (30, 135, -775, -690), 403: (None, 60, -710, -600), 404: (None, 13, -645, -597), 405: (34, 46, -676, -66), 406: (72, 88, -710, 40),
        407: (66, 94, -690, -70), 408: (48, 130, -550, -210), 409: (45.5, 100, -390, -370), 410: (48, 100, -70, -50), 411: (66, 94, -50, -20), 412: (None, None, -20, -6),
        413: (36, 45, -672, -70), 414: (None, 46, -140, -10), 415: (137, 149, -955, 25), 416: (140, 150, -790, 20), 417: (12.5, 18, -52, 5), 418: (67, 93, 5, 35),
        419: (52, 180, 3, 78), 420: (155, 180, -815, 42), 421: (172, 180, -552, -208), 422: (20, 90, 3, 195), 423: (54, 64, 55, 59), 424: (None, 41.5, 5, 180),
        425: (22, 36, 92, 96), 426: (37, 45, 180, 183), 427: (None, 149.5, -973, -955), 428: (138, 150, -985, -973), 429: (None, 149, -1048, -1022), 430: (93, 143, 35, 180),
        431: (97, 123, 39, 235), 432: (134, 180, 60, 245), 433: (31.5, 165.5, 221, 245), 434: (90, 130, 235, 245), 435: (None, 36, 108, 245)}      # from the two briefs
A.ok({'PC-%d' % i for i in SIZE} == {p.pid for p in parts}, 'every number has its size below')
A.sizes(parts, SIZE, .5)

print('-- shape against heart_checks, mm deep')
# the test's pieces are plain rings and pins; the briefs shape them further. Limits are how deep that shape goes, not one sample's worst; SIZE holds the sizes
KNOWN = {'PC-404': {'hole': (5.4, 'round ends')}, 'PC-411': {'hole': (3.5, 'a coil')}, 'PC-417': {'hole': (6, 'a coil')}, 'PC-426': {'hole': (4.8, 'its gap')},
         'PC-419': {'hole': (2.9, 'bar pockets have parallel sides')}, 'PC-420': {'extra': (2.9, 'ends have parallel sides; thicker under the notches')}, 'PC-421': {'extra': (3.5, 'countersinks')},
         'PC-428': {'hole': (5.6, 'notches 15 wide, right through')}, 'PC-429': {'extra': (3.5, 'fillets of 10')}, 'PC-430': {'hole': (6.5, 'domed end, two grip flats')}, 'PC-434': {'extra': (4.1, 'countersinks')}}
rnd = np.random.default_rng(9)
for i in sorted({p.pid for p in parts}):
    mine = [p for p in parts if p.pid == i]
    want = [p for p in P.values() if p['part'] == i]
    pts = np.vstack([rnd.uniform(p.points().min(0)-.0015, p.points().max(0)+.0015, (40000 if i == 'PC-421' else 12000//len(mine), 3)) for p in mine])
    A.judge(i, A.shape(mine, lambda x, y, z: any(H.inside(p, (1000*x, 1000*y, 1000*z)) for p in want), pts), KNOWN.get(i))
A.ok(not [b for b in A.bad if b.startswith('shape')], '%d numbers have the design\'s shape, both ways' % len({p.pid for p in parts}))

S, hits = [(p, p.solid()) for p in parts], {}      # as in accept_ring.py, round faces cut into different facets dip into each other by hundredths: only a mean depth over 0.2 mm counts
for a, (p, m) in enumerate(S):
    for q, o in S[a+1:]:
        v = A.overlap(m, o)
        if v and 2*v/(m ^ o).surface_area() > .2:
            hits[p.name, q.name] = round(v, 2)
A.ok(not hits, 'case and works together: no two of %d pieces share metal %s' % (len(parts), hits or ''))
A.done()
