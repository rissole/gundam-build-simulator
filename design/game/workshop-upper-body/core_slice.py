"""The power core's place in the workshop: its furniture, waiting rack, trolley spots and crane trips.

python3 core_slice.py checks it and writes core-homes.csv, one pickup position a part number.
Metres; x east, z toward the gantry; part sizes in millimetres from core-sizes.json (measure_core.py).
"""
import csv
import json
import math
import re
import sys
from itertools import combinations, permutations
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure_core

ROOT = HERE.parents[2]
ASSETS = ROOT/'game/workshop/assets'
LAYOUT = json.loads((ASSETS/'workshop-layout.json').read_text())
HALL, ROBOT = LAYOUT['workshop']['parts_hall'], LAYOUT['workshop']['robot']
failed = []


def check(label, good, detail=''):
    print('ok' if good else 'NO', label, detail)
    if not good:
        failed.append(label)


# ------------------------------------------------------------------ parts
kept = json.loads((HERE/'core-sizes.json').read_text())['measured']
measured = measure_core.measure()
off = [k for k in sorted(set(kept) | set(measured)) if kept.get(k) != measured.get(k)]
check('sizes are the finished models\'', not off, off[:6] or f'{len(measured)} numbers')
SIZE = dict(kept)
# Not in the models: interfaces.md's shared hardware, with its heads, and coil.md's reel.
SIZE.update({'H-12030': [42, 18, 18], 'H-12040': [52, 18, 18], 'H-12050': [62, 18, 18], 'W-12': [24, 24, 3],
             'PC-F12X25': [25, 24, 24], 'PC-H8X20': [28, 13, 13], 'PC-F8X16': [16, 16, 16],
             'PC-H16X30': [39, 24, 24], 'PC-D12X25': [25, 12, 12]})
REEL = [480, 480, 100]      # one a coil, both windings on it
NAME, COUNT = {}, {}
for row in list(csv.reader((ROOT/'design/torso/core/core-components.csv').open()))[1:]:
    NAME[row[0]] = row[1]
    COUNT[row[0]] = next(int(v) for v in row[3:6] if v.isdigit())  # hardware rows are one field short
check('parts list', (len(COUNT), sum(COUNT.values())) == (154, 770), (len(COUNT), sum(COUNT.values())))


def pc(text):
    return [None if n == '-' else 'PC-'+n for n in text.split()]


# -------------------------------------------------------------- furniture
# type: columns wide, then its places as (across, up) from the column's middle and the floor,
# with each place's clear room (across, up, in), millimetres. s, L, c are the hall's own today.
# New: T and t, a tall bay a whole or half column wide for parts standing on end; m, a cabinet of
# 21 small drawers over two wide ones.
S_ROOM = [(0, y, 790, h, 560) for y, h in ((400, 490), (930, 490), (1460, 590))]
KINDS = {
    's': (1, S_ROOM),
    'L': (2, [(0, 350, 1590, 760, 560), (0, 1150, 1590, 900, 560)]),
    'c': (1, [((i % 2*2-1)*200, 300*(i//2+1), 330, 230, 520) for i in range(12)]),
    'T': (1, [(0, 350, 790, 1700, 560)]),
    't': (.5, [(0, 350, 390, 1700, 560)]),
    'm': (1, [((i % 3-1)*250, 1840-225*(i//3), 235, 205, 520) for i in range(21)]
          + [(x, 262, 365, 205, 520) for x in (-190, 190)]),
}
# Face -> first depth into the hall, then the furniture from there back.
STOCK = {
    '2E': (4.25, [('m', pc('503 504 505 506 507 508 509 510 511 512 513 520 521 522 523 524 525 530 531 532 533 - -')),
                  ('m', pc('534 540 541 542 543 544 545 550 551 552 553 554 555 556 - - - - - - - 502 -')),
                  ('L', pc('514 501'))]),
    '2W': (8.25, [('s', pc('305 301 302')), ('s', pc('307 304 308')), ('s', pc('515 - 303')),
                  ('m', pc('306 310 311 312 313 314 315 316 317 318 319 320 321 322 - - - - - - - - -')),
                  ('m', pc('403 404 405 407 409 410 411 412 414 417 418 423 424 425 426 429 430 431 435 - - 402 408')),
                  ('c', pc('415 422 427 428 434 - - - - - - -')),
                  ('s', pc('401 432 419')), ('s', pc('413 421 433')),
                  ('t', pc('416')), ('t', pc('420')), ('t', pc('406')), ('t', [None])]),
    '3W': (8.25, [('T', pc('203')), ('t', pc('201')), ('t', pc('202')), ('s', pc('204 205 207')), ('s', pc('216 215 251')),
                  ('m', pc('206 208 209 211 212 213 214 217 218 219 220 221 222 223 227 228 233 234 235 - - 210 256')),
                  ('m', pc('242 243 244 252 253 254 255 257 258 271 272 281 282 - - - - - - - - - -')),
                  ('T', pc('225')), ('s', pc('226 232 241')), ('T', pc('231'))]),
}
# The bank at aisle 3's mouth holds the core's screws together: four are there today,
# six join its empty drawers, so no bin moves and one stop fills a step's screws.
BANK = {'H-12030': 'medium', 'H-12040': 'medium', 'H-12050': 'medium', 'W-12': 'small',
        'PC-F12X25': 'medium', 'PC-H8X20': 'medium', 'PC-F8X16': 'medium', 'PC-H16X30': 'medium',
        'PC-D12X25': 'medium', 'PC-H16-CAPTIVE': 'medium'}


def drawer_fits(size, n, room):
    """n copies, 3 mm apart, 15% of the height and of the capacity left free (one piece: the height)."""
    for p in set(permutations(size)):
        rows = [(a+3)//(b+3) for a, b in zip((room[0], int(room[1]*.85), room[2]), p)]
        full = math.prod((a+3)//(b+3) for a, b in zip(room, p))
        if min(math.prod(rows), int(.85*full)) >= n or n == 1 and all(rows):
            return True
    return False


def bay_fits(size, n, room):
    """n copies, 30 mm round the lot and 10 mm between them, any way round: which face shows is not checked."""
    for p in set(permutations(size)):
        for a in range(1, n+1):
            for b in range(1, math.ceil(n/a)+1):
                c = math.ceil(n/a/b)
                if all(m*v+10*(m-1)+gap <= r for m, v, r, gap in zip((a, b, c), p, room, (60, 30, 30))):
                    return True
    return False


aisle = {s['n']: s for s in reversed(HALL['sections'])}
homes, bad, spans = {}, [], {}
for face, (depth, stock) in STOCK.items():
    n, east = int(face[0]), face[1] == 'E'
    # The player stands at the shelf's front: east shelving faces west, west shelving east.
    front = aisle[n]['x1'] if east else aisle[n]['x0']
    at = depth
    for kind, families in stock:
        width, places = KINDS[kind]
        width *= .8
        assert len(families) <= len(places), (face, kind, families)
        for family, (dx, up, *room) in zip(families, places):
            if family is None:
                continue
            assert family not in homes, family
            size = REEL if family == 'PC-307' else SIZE[family]
            if not (drawer_fits if kind in 'mc' else bay_fits)(size, COUNT[family], room):
                bad.append((family, size, COUNT[family], kind))
            z = -(at+width/2)+dx/1000*(1 if east else -1)
            homes[family] = (face, kind, round(at, 2), front, up/1000+(.1 if kind in 'mc' else .25), round(z, 3))
        at += width
    spans[face] = depth, round(at, 2)
homes['PC-309'] = homes['PC-307']
bank = HALL['fasteners']
used = [d['family'] for d in bank['drawers'] if d['size'] == 'medium' and d['family']]
empty = [d for d in bank['drawers'] if d['size'] == 'medium' and not d['family']]
for family, drawer in BANK.items():
    room = [round(1000*v) for v in bank['clear'][drawer]]
    if not drawer_fits(SIZE[family], COUNT[family], room):
        bad.append((family, 'bank'))
    d = next((d for d in bank['drawers'] if d['family'] == family), None) or empty.pop(0)
    homes[family] = ('bank', drawer, .6, round((bank['x0']+bank['x1'])/2+d['x'], 3), d['y'], bank['z1'])
check('one home for every number, each fits', set(homes) == set(COUNT) and not bad,
      bad or f'{len(homes)} numbers; reels hold 307 and 309')
check('columns', all(end <= 21.06 for _, end in spans.values()), spans)
built = [(c['z0'], c['z1'], c['x0'], [f for f in c['families'] if f and f not in homes]) for c in HALL['columns']]
clash = []
for face, (a, b) in spans.items():
    s = aisle[int(face[0])]
    x = s['x1'] if face[1] == 'E' else round(s['x0']-.6, 3)
    clash += [(face, f) for z0, z1, x0, f in built if f and abs(x0-x) < .01 and z0 < -a-1e-6 and z1 > -b+1e-6]
check('no part of today moves', not clash, clash)
check('aisles stay 2.85 m', all(s['width'] >= 2.85 for s in HALL['sections']))

# ------------------------------------------------------- waiting places
# One rack of two 1.8 m bays between the benches and the rig, its face to the east; the first bay
# is nearer the gantry, on the player's left.
# name: copies, size (across, up, in), bay, shelf height, across from the bay's left end.
RACK = dict(at=(8.38, 5.75), size=(.65, 3.6), height=2.05)
WAIT = {
    'heart': (1, (1.32, .37, .36), 0, .15, .06), 'near panel': (1, (1.61, .30, .58), 0, .62, .06),
    'far panel': (1, (1.61, .30, .58), 0, 1.02, .06), 'lid': (1, (1.61, .30, .58), 0, 1.42, .06),
    'door': (1, (.80, .80, .25), 1, .15, .05), 'coil': (4, (.13, .62, .61), 1, .15, .98),
    'ring quarter': (4, (.12, .35, .65), 1, 1.10, .05), 'front contact': (1, (.60, .31, .31), 1, 1.10, .68),
    'nose cover': (1, (.40, .15, .15), 1, 1.10, 1.33),
    'nose': (1, (.61, .25, .61), 1, 1.55, .05), 'lead': (4, (.10, .10, .32), 1, 1.55, .72),
    'earth cap': (1, (.10, .10, .10), 1, 1.55, 1.24), 'pad': (2, (.12, .10, .21), 1, 1.55, 1.40)}
rack_z1 = RACK['at'][1]+RACK['size'][1]/2
places, solid = {}, []
for name, (n, (w, h, d), bay, y, x) in WAIT.items():
    for i in range(n):
        a = x+i*(w+.03)
        solid.append((name, bay, a, a+w, y, y+h, d))
        places[name, i+1] = (RACK['at'][0], y, round(rack_z1-1.8*bay-a-w/2, 3))
meet = [(p[0], q[0]) for p, q in combinations(solid, 2) if p[1] == q[1] and min(p[3], q[3]) > max(p[2], q[2])+1e-6
        and min(p[5], q[5]) > max(p[4], q[4])+1e-6]
spill = [p[0] for p in solid if p[2] < .03 or p[3] > 1.77 or p[5] > RACK['height']-.05 or p[6] > .65]
want = dict(coil=4, lead=4, door=1, heart=1, lid=1)
check('a waiting place for every finished piece', not meet and not spill and len(places) == 23 and
      all(sum(k[0] == name for k in places) == n for name, n in want.items()), (meet, spill) if meet or spill else f'{len(places)} places')

import runpy
import io
from contextlib import redirect_stdout
with redirect_stdout(io.StringIO()):
    F6 = runpy.run_path(str(ROOT/'design/game/handoff/swarm/F6-storage.py'))
Z, UNITS = F6['zones'], F6['UNITS']


def rect(x, z, w, d):
    return (x-w/2, x+w/2, z-d/2, z+d/2)


def gap(q, r):
    return max(r[0]-q[1], q[0]-r[1], r[2]-q[3], q[2]-r[3])


NEW = {'waiting rack': rect(*RACK['at'], *RACK['size']), 'trolley by the rig': rect(6.6, 16.08, 2., 1.),
       'trolley by the benches': rect(20.6, 7.2, 2., 1.)}
STANDS = {'lean': (3.95, 15.60), 'shove': (3.65, 15.25), 'clamps': (4.55, 12.15)}
near = [(k, o, round(gap(q, r), 3)) for k, q in NEW.items() for o, u in UNITS.items() if o != 'leg_rig_parked'
        for r in u.rects if gap(q, r) < .75-1e-6]
near += [(a, b) for a, b in combinations(NEW, 2) if gap(NEW[a], NEW[b]) < .75-1e-6]
near += [(k, o) for k, q in NEW.items() for o, r in {**Z.KEEP_CLEAR, **Z.AISLES}.items() if gap(q, r) < -1e-6]
near += [(k, s) for k, q in NEW.items() for s, (x, z) in STANDS.items() if gap(q, rect(x, z, .7, .7)) < .1]
check('floor pieces keep 0.75 m walkways', not near, near[:5] or {k: [round(v, 2) for v in q] for k, q in NEW.items()})

# ------------------------------------------------------------------ crane
# The dock's place comes from the chest: its seat and the core's seat in it.
content = json.loads((ASSETS/'robot-definitions.json').read_text())['assemblies']['chest']['slots']['core']
robot = json.loads((ASSETS/'robot-content.json').read_text())
guide = robot['equipment']['core_guide']
docked = [round(a+b, 4) for a, b in zip(ROBOT['chest_seat'], content['snap_position'])]
task = LAYOUT['crane']['tasks']['core']
entry = [docked[0], docked[1], round(docked[2]+guide['travel'], 4)]


def tied(axis):
    """Whether the layout's docked axis is the chest's seat plus the dock's own offset."""
    return docked == [round(v, 4) for v in axis]


check('core ends on the chest\'s own seat', tied(ROBOT['core_axis']) and guide['seat'] == content['snap_position']
      and entry == [round(v, 4) for v in task['receiver_pose']['position']] == [round(v, 4) for v in task['route_positions'][-1]],
      f'axis {docked}, guide entry {entry}')
low = [ROBOT['core_axis'][0], ROBOT['core_axis'][1]-.45, ROBOT['core_axis'][2]]
check('a seat 0.45 too low would fail', not tied(low))


def extent(p):
    """A primitive's box in the chest's frame: x0, x1, y0, y1, z0, z1."""
    c = p.get('center', (0, 0, 0))
    axis = p.get('axis', (0, 1, 0))
    axis = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis
    if 'size' in p:
        half = [v/2 for v in p['size']]
    elif 'length' not in p:
        half = [p['outer']]*3
    elif 'start_degrees' in p:      # part of a ring about z
        turn = [math.radians(p['start_degrees']+(p['end_degrees']-p['start_degrees'])*i/40) for i in range(41)]
        ends = [(r*math.cos(t), r*math.sin(t)) for t in turn for r in (p['inner'], p['outer'])]
        return [c[0]+min(e[0] for e in ends), c[0]+max(e[0] for e in ends), c[1]+min(e[1] for e in ends),
                c[1]+max(e[1] for e in ends), c[2]-p['length']/2, c[2]+p['length']/2]
    else:
        half = [p['length']/2*abs(v)+p['outer']*math.sqrt(max(0, 1-v*v)) for v in axis]
    return [v for i in range(3) for v in (c[i]-half[i], c[i]+half[i])]


seat = ROBOT['chest_seat']
chest = []
for key, source in robot['sources'].items():
    if key.startswith('CH-'):
        at = source['position']
        turn = Z.euler_basis(source.get('rotation_degrees', (0, 0, 0)))
        for p in source.get('primitives', []):
            b = extent(p)
            c, h = [(b[2*i]+b[2*i+1])/2 for i in range(3)], [(b[2*i+1]-b[2*i])/2 for i in range(3)]
            c, h = [sum(m*v for m, v in zip(row, c)) for row in turn], [sum(abs(m)*v for m, v in zip(row, h)) for row in turn]
            b = [v for i in range(3) for v in (c[i]-h[i], c[i]+h[i])]
            chest.append((key, p.get('shape'), [b[i]+at[i//2]+seat[i//2] for i in range(6)]))


def yoke(at):
    """The yoke round the core's axis (rig-redesign/core.md): arch and fingers, then its magnet seat and ropes."""
    x, y, z = at
    out = [('seat', (x-.06, x+.06, y+.485, y+.605, z+1.185, z+1.305)), ('ropes', (x-.09, x+.09, y+.605, y+4.5, z+1.155, z+1.335))]
    def arc(name, r0, r1, a0, a1, z0, z1):
        ends = [(r*math.cos(math.radians(t)), r*math.sin(math.radians(t))) for r in (r0, r1) for t in (a0, a1)]
        u, v = zip(*ends)
        out.append((name, (x+min(u), x+max(u), y+min(v), y+max(max(v), r1 if a0 < 90 < a1 else 0), z+z0, z+z1)))
    for t in range(12):             # the arch in twelve pieces, 38.6 to 141.4 degrees
        arc('arch', .50, .59, 38.6+t*102.8/12, 38.6+(t+1)*102.8/12, 1.225, 1.265)
    for a in (38.6, 128.6):
        for t in range(4):
            arc('fingers', .424, .466, a+t*3.2, a+(t+1)*3.2, 1.105, 1.225)
    return out


def swept(path):
    """Smallest gap between the yoke and the mounted chest along a path of axis positions."""
    best = (99, None)
    for a, b in zip(path, path[1:]):
        steps = max(1, math.ceil(math.dist(a, b)/.02))
        for i in range(steps+1):
            at = [u+(v-u)*i/steps for u, v in zip(a, b)]
            for piece, q in yoke(at):
                for key, shape, r in chest:
                    d = math.dist((0, 0, 0), [max(0, r[2*k]-q[2*k+1], q[2*k]-r[2*k+1]) for k in range(3)])
                    if d < best[0]:
                        best = d, (piece, key, [round(v, 2) for v in at])
    return best


park = LAYOUT['crane']['tasks']['core']['park_position']
x, y, z = docked
back = [x, y, round(z+.14, 4)]
print('yoke lets go with its seat at z', round(z+1.245, 3), 'y', round(y+.545, 3), 'and leaves at z', round(back[2]+1.245, 3))
over = [x, round(19.-.545, 3), round(back[2], 3)]      # straight up, then out to the parking spot
home = [park[0], over[1], round(park[2]-1.245, 3)]
slide, off_ring = swept([entry, docked]), swept([docked, back])
away = swept([back, over, [x, over[1], home[2]], home])
check('yoke through the 2.2 m slide', slide[0] >= .05, (round(slide[0], 3), slide[1]))
check('yoke 0.14 back off the ring', off_ring[0] >= .05, (round(off_ring[0], 3), off_ring[1]))
check('yoke up and home', away[0] >= .10, (round(away[0], 3), away[1]))

# ------------------------------------------------------------------ walks
BENCH, RIG = {2: (19.3, 5.2), 3: (19.3, 2.55), 4: (21.9, 2.55)}, (4.2, 13.6)


def walk(home, to):
    """There and back along the aisle, the front aisle and round the benches; straight runs."""
    x, z = home[3], home[5]
    x = {'2': aisle[2]['cx'], '3': aisle[3]['cx']}.get(home[0][0], x)
    points = [(x, z), (x, .3), to] if to == RIG else [(x, z), (x, .3), (17.2, .9), (17.2, to[1]), to]
    return 2*sum(math.dist(a, b) for a, b in zip(points, points[1:]))


WORK = {'2E': 'Bench 4', '2W': 'Bench 2', '3W': 'Bench 3 or rig', 'bank': 'All'}
with (HERE/'core-homes.csv').open('w', newline='') as file:
    out = csv.writer(file, lineterminator='\n')
    out.writerow('part_id,name,qty,place,furniture,depth,x,y,z,used_at,return_m'.split(','))
    for k in COUNT:
        face, kind, depth, x, y, z = homes[k]
        spot = BENCH[{'2E': 4, '2W': 2, '3W': 3}.get(face, 2)]
        out.writerow([k, NAME[k], COUNT[k], face, kind, depth, x, round(y, 3), z, WORK[face], round(walk(homes[k], spot), 1)])
for face in ('2E', '2W', '3W', 'bank'):
    row = [h for h in homes.values() if h[0] == face]
    print(face, len(row), 'numbers, longest return: benches', round(max(walk(h, BENCH[2]) for h in row), 1), 'rig', round(max(walk(h, RIG) for h in row), 1))
print('FAILED '+', '.join(failed) if failed else 'All checks passed')
sys.exit(bool(failed))
