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


# -------------------------------------------------------------- furniture
# The shelves, and what stands where, are the game's own (core_storage.py).
sys.path.insert(0, str(ROOT/'game/workshop/tools'))
import core_storage
from core_storage import KINDS, STOCK, RACK, WAIT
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
stands = core_storage.shelved()
narrow = [(k, v and v['front']) for k, v in stands.items() if not v or min(v['front']) < 80 and not v['whole']]
check('plates show 80 mm of their face, or all of it', not narrow, narrow or f'{len(stands)} on open shelves')
check('columns', all(end <= 21.06 for _, end in spans.values()), spans)
built = [(c['z0'], c['z1'], c['x0'], [f for f in c['families'] if f and f not in homes]) for c in HALL['columns']]
clash = []
for face, (a, b) in spans.items():
    s = aisle[int(face[0])]
    x = s['x1'] if face[1] == 'E' else round(s['x0']-.6, 3)
    clash += [(face, f) for z0, z1, x0, f in built if f and abs(x0-x) < .01 and z0 < -a-1e-6 and z1 > -b+1e-6]
check('no core shelf takes the place of one of today\'s parts', not clash, clash)
check('aisles stay 2.85 m', all(s['width'] >= 2.85 for s in HALL['sections']))

# ------------------------------------------------------- waiting places
# One rack of two bays between the benches and the rig, its face to the east (core_storage.py).
rack_z1 = RACK['at'][1]+RACK['size'][1]/2
places, solid = {}, []
for name, ((w, h, d), bay, y, x, builds) in WAIT.items():
    for i in range(len(builds)):
        a = x+i*(w+.03)
        solid.append((name, bay, a, a+w, y, y+h, d))
        places[name, i+1] = (RACK['at'][0], y, round(rack_z1-RACK['bay']*bay-a-w/2, 3))
meet = [(p[0], q[0]) for p, q in combinations(solid, 2) if p[1] == q[1] and min(p[3], q[3]) > max(p[2], q[2])+1e-6
        and min(p[5], q[5]) > max(p[4], q[4])+1e-6]
spill = [p[0] for p in solid if p[2] < .03 or p[3] > RACK['bay']-.03 or p[5] > RACK['height']-.05 or p[6] > .65]
want = dict(coil=4, lead=4, door=1, heart=1, lid=1)
proud = [(p['build'], p['finished'], p['size']) for p in core_storage.rack_places() if p['over'] > 0]
check('every finished piece, from its models, fits its place', not proud, proud)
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
near = [(k, o, round(gap(q, r), 3)) for k, q in NEW.items() for o, u in UNITS.items() if o != 'leg_rig_parked' and (k, o) != ('waiting rack', 'core_rack')
        for r in u.rects if gap(q, r) < .75-1e-6]
near += [(a, b) for a, b in combinations(NEW, 2) if gap(NEW[a], NEW[b]) < .75-1e-6]
near += [(k, o) for k, q in NEW.items() for o, r in {**Z.KEEP_CLEAR, **Z.AISLES}.items()
         if gap(q, r) < -1e-6 and not (k.startswith('trolley') and o.startswith('trolley'))]
near += [(k, s) for k, q in NEW.items() for s, (x, z) in STANDS.items() if gap(q, rect(x, z, .7, .7)) < .1]
check('floor pieces keep 0.75 m walkways', not near, near[:5] or {k: [round(v, 2) for v in q] for k, q in NEW.items()})

# The hall's plan leaves out what the crane brings: each load standing in its store, and the
# rider's 1.52 m platform where it hangs low, with the 2 m it steps off over.
low_crane = {}
for key, route in LAYOUT['crane']['ride']['routes'].items():
    task = LAYOUT['crane']['tasks'][key]
    points = list(task['magnetic_points'].values())
    lift = [sum(p[i] for p in points)/len(points) for i in range(3)]
    side, across = route['side'], 1.52*sum(abs(v) for v in route['side'])
    x, _, z = task['source_pose']['position']
    low_crane[key, 'load'] = rect(x, z, *[2*Z.LOAD_RADIUS.get(key, Z.LOAD_RADIUS[''])]*2)
    for end in ('source_pose', 'receiver_pose'):
        x, y, z = [a+b for a, b in zip(task[end]['position'], lift)]
        if y+route['deck_y'] < RACK['height']:
            q = rect(x+side[0]*(route['offset']+1), z+side[2]*(route['offset']+1), across+2*abs(side[0]), across+2*abs(side[2]))
            low_crane[key, end.split('_')[0]+' platform'] = q


def crane_meets(q):
    return [(*k, round(gap(q, r), 2)) for k, r in low_crane.items() if gap(q, r) < (.75 if k[1] == 'load' else 0)]


check('the rack stands clear of the crane\'s loads and its platform', not crane_meets(NEW['waiting rack']), crane_meets(NEW['waiting rack']))
check('... and its first place, where the platform steps off after the foot, would fail', crane_meets(rect(8.38, 5.75, .65, 3.6)))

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
