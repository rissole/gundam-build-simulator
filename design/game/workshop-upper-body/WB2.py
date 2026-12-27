"""Turbopump storage, carry, turnover and parking. In-memory layout study only."""
import csv
import json
import math
import sys
from collections import Counter
from itertools import permutations, product

sys.dont_write_bytecode = True
import WB1
from WB1 import PARTS, ROOT, core_storage, zones
import author_workshop_blockout as block
import pump

ASSETS = ROOT / 'game/workshop/assets'
SHARED = {'H-06016', 'H-08025'}


def bp(*numbers):
    return ['BP-%d' % n if n else None for n in numbers]


# West side faces east. Each row here takes one column, nearest the door first.
WEST = [
    ('k', bp(101, 103, 104, 107, 117, 124)),
    ('s', bp(106, 123, 129)),
    ('T', bp(108)),
    ('m', bp(102, 105, 109, 110, 111, 112, 113, 114, 132,
             115, 116, 118, 119, 120, 121, 122, 131) + [None]*6),
    ('k', bp(125, 126, 127, 128, 130, None)),
]
# Keep the first cabinet for pocket hardware. Turning out with a large
# seal at the first bay can clip the pallet at the right foot store.
EAST = [('m', [None]*23),
        ('m', ['D-08020', 'B-30062', 'R-62', 'OR-072', 'H-08100', 'OR-098']
         + [None]*15 + ['OR-218', None])]
AISLE = dict(id='booster_engines', n=8, cx=18.275, x0=16.85, x1=19.70, width=2.85)
STOCK = [pn for kind, places in WEST + EAST for pn in places if pn]


def install(layout, hip):
    """Use the production room and bin generator with a standalone opening."""
    hall = layout['workshop']['parts_hall']
    was = zones.audit(layout, hip, quiet=True)
    columns = [c for c in hall['columns'] if c['section'] == AISLE['id']]
    if not columns:
        # No adjoining shallow half. Start at the next pitch behind the
        # wall. Only the two distances enter deep_half's starting offset.
        start = [dict(x0=x, z0=-9.05, z1=-8.85) for x in (16.25, 19.7)]
        run = dict(id=AISLE['id'], title='Boosters', codes='BP', colour=core_storage.COLOUR,
                   west=WEST, east=EAST)
        room, section, units, columns = block.deep_half(AISLE, run, start, STOCK)
        room['walls'] = ['west', 'east']
        section['z1'] = -9.05
        for unit in units:
            unit.pop('joins', None)
            if unit['spine'] != 'z0':
                unit['z1'] = -9.05
        hall['deep'].append(room)
        hall['sections'].append(section)
        hall['units'].extend(units)
        hall['columns'].extend(columns)
    assert zones.audit(layout, hip, quiet=True) == was
    assert all(-21.65 <= c['z0'] < c['z1'] <= -9.05 for c in columns)
    for side, bays in [('west', WEST), ('east', EAST)]:
        here = sorted((c for c in columns if c['face'] == side), key=lambda c: -c['z1'])
        for i, (kind, names) in enumerate(bays):
            assert here[i]['type'] == kind and here[i]['families'] == names
            assert math.isclose(here[i]['z1'], -9.05-.8*i)
    return hall, columns


def capacity(size, room):
    # Leave 10 mm total for the drawer and 2 mm between pieces.
    return max(math.prod((r-10)//(n+2) for r, n in zip(room, axes))
               for axes in permutations(size))


def stock(hall, columns):
    with (PARTS/'pump.csv').open() as file:
        rows = [r for r in csv.DictReader(file) if r['part_no']]
    counts, sizes = Counter(), {}
    for r in rows:
        number = r['part_no']
        counts[number] += 2*int(r['count'])
        sizes.setdefault(number, tuple(map(int, r['size_mm'].split('x'))))
    assert counts == Counter(p.pn.split('@')[0] for p in pump.pieces for _ in p.placed for _ in range(2))
    assert sum(counts.values()) == 216 and len(counts) == 41
    assert set(STOCK) == counts.keys() - SHARED and len(STOCK) == 39
    bank = hall['fasteners']
    bins = Counter(f for c in hall['columns']+hall['end_bays'] for f in c['families'])
    bins.update(d['family'] for d in bank['drawers'])
    assert all(bins[pn] == 1 for pn in counts)
    assert {d['family'] for d in bank['drawers']} & counts.keys() == SHARED
    # Count each loose identity once. Chest stock also includes the items
    # outside the build overlay. The supplied calf engine keeps its screws.
    chest = json.loads((ASSETS/'chest/chest-parts.json').read_text())
    stock = {i['instance_id']: i['part_id'] for i in chest['items']}
    for filename in ['leg-engine/engine-build.json', 'boosters/band.json']:
        doc = json.loads((ASSETS/filename).read_text())
        prepared = {uid for build in doc['builds'] for uid in build.get('prepared', {}).values()}
        stock.update((i['instance_id'], i['part_id']) for i in doc['items']
                     if i.get('location') == 'bin' and i['instance_id'] not in prepared)
    existing = Counter(stock.values())
    for d in bank['drawers']:
        pn = d['family']
        if pn in SHARED:
            total = counts[pn] + existing[pn]
            room = [round(1000*v) for v in bank['clear'][d['size']]]
            assert capacity(sizes[pn], room) >= total
            assert math.dist((4.1, 1.63, .5), (4.1+d['x'], d['y'], bank['z1'])) < 2.35
            print(pn, existing[pn], '+', counts[pn], '=', total)
    # Once registered, check the exported boxes as well as the design.
    reg = json.loads((ASSETS/'boosters/rest/booster-rest.json').read_text())
    identities = reg['sources'] | reg['missing']
    assert len(identities) == len(reg['sources']) + len(reg['missing'])
    for unit in (1, 2):
        pages = [page for page in reg['order'] if page['sub'] == 'pump' and page['unit'] == unit]
        seats = [uid for page in pages for uid in page['slots']]
        assert len(pages) == 14 and len(set(seats)) == len(seats) == 108
        assert Counter(identities[uid]['family'] for uid in seats) == {pn: n//2 for pn, n in counts.items()}
    missing = Counter(s['family'] for s in reg['missing'].values() if s['sub'] == 'pump')
    print('Unregistered pieces', sum(missing.values()), 'including hardware',
          {pn: n for pn, n in missing.items() if not pn.startswith('BP-')})
    fitted = 0
    carries, starts = [], set()
    for c in columns:
        names = c['families']
        if not any(n in STOCK for n in names):
            continue
        kind = c['type']
        places = core_storage.KINDS[kind][1]
        assert len(places) == len(names)
        side = 1 if c['face'] == 'west' else -1
        z = (c['z0']+c['z1'])/2
        starts.add((z, -90*side))
        for i, (pn, (x, y, *room)) in enumerate(zip(names, places)):
            if pn not in STOCK:
                continue
            size = sizes[pn]
            if pn.lower() in reg['parts']:
                box = reg['parts'][pn.lower()]['collision_shapes'][0]
                size = tuple(math.ceil(1000*v) for v in box['size'])
                fitted += 1
            n = counts[pn]
            if kind == 'm':
                assert capacity(size, room) >= n, (pn, n, size, room)
                dx, level = hall['furniture']['drawers'][kind][i]
            else:
                setup = core_storage.standing(size, n, room)
                assert setup and setup['whole'], (pn, size, room)
                dx = x/1000
                decks = hall['furniture']['shelves'][kind]
                level = decks[i//(len(names)//len(decks))]+setup['front'][1]/2000
                print(pn, 'lean', setup['lean'])
            target = (c['x1'] if side == 1 else c['x0'], level, z-side*dx)
            assert math.dist((AISLE['cx'], 1.63, z), target) < 2.35, pn
            carries.append(sorted(size, reverse=True))
    assert len(carries) == 39
    limits = tuple(map(max, zip(*carries)))
    assert all(d <= b for d, b in zip(limits, [700, 610, 180])), limits
    print('216 parts, 39 hall + 2 bank. Registered hall boxes', fitted, 'largest carry mm', limits)
    return starts


# Place the shaft on the working axis and move the centre 71 mm towards
# the long foot in Q. Rotating the entire station preserves this radius.
CENTRE = (0, .071, -.670)


def envelope():
    radius = 0.
    for piece in pump.pieces:
        for q in piece.placed:
            for x, y, z in product(*zip(q.lo, q.hi)):
                r = math.dist((x, y, z), CENTRE)
                # A whole turn about the shaft, including the inlet's
                # quarter turn while lifted 60 mm above the seated position.
                if piece.pn in pump.ROTOR or piece.pn == 'BP-126':
                    r = math.hypot(math.hypot(x, y)+CENTRE[1],
                                   abs(z-CENTRE[2])+(.060 if piece.pn == 'BP-126' else .005))
                radius = max(radius, r)
    return radius


def supports(hall):
    radius = envelope()
    bench = hall['benches'][2]
    first, second = bench['stations']
    assert [first['id'], second['id']] == ['prep7', 'prep8']
    assert second['x']-first['x'] > radius*2
    for s in [first, second]:
        assert radius < s['radius']
        assert min(s['x']-bench['x0'], bench['x1']-s['x']) > radius
        assert s['y']-radius > s['pod']['top']+.04
        eye = (s['x'], 1.63, 3.05)
        centre = (s['x'], s['y'], s['z'])
        assert math.dist(eye, centre)+radius < 2.35
        # The sight line from the worker to either pod stays outside the
        # whole rotating load, including a half-turn to close the hot side.
        for control in ('turn', 'tilt'):
            pod = s['pod']
            target = (pod[control], pod['top']+(.012 if control == 'turn' else .024),
                      (pod['z0']+pod['z1'])/2)
            ray = [b-a for a, b in zip(eye, target)]
            t = sum((c-a)*d for a, c, d in zip(eye, centre, ray))/math.dist(eye, target)**2
            gap = math.dist([a+t*d for a, d in zip(eye, ray)], centre)-radius
            assert gap > .04 and math.dist(eye, target) < 2.35
    print('Turnover radius %.3f m. Stand reserve %.3f m. Between pumps %.3f m' %
          (radius, first['radius']-radius, second['x']-first['x']-2*radius))
    return first, second


def obstacles(layout, hip, hall):
    obstacles = [(u.id, r) for u in zones.units(layout, hip).values() for r in u.rects]
    obstacles.append(('trolley_home', zones.KEEP_CLEAR['trolley_home']))
    # Include the staging loads as well as their supports. The parked
    # cassette's two rails bound the complete rectangle between them.
    work = layout['workshop']
    rails = [r for key, r in obstacles if key == 'arm_cassette']
    obstacles.append(('cassette', (min(r[0] for r in rails), max(r[1] for r in rails),
                                   min(r[2] for r in rails), max(r[3] for r in rails))))
    pallet = work['rail']['pallet']
    for key in ('right_foot', 'pallet_rest'):
        x, _, z = (work['foot_storage'][key] if key == 'right_foot' else work[key])['position']
        obstacles.append((key, zones.rect(x, z+pallet['centre'], 2*pallet['lugs']['x'][1], pallet['length'])))
    # Even with both bands attached through a full range of motion.
    length, radius = WB1.sweep(hall)
    for bench in hall['benches'][:2]:
        s = bench['span']
        obstacles.append((s['id'], zones.rect(s['x'], s['z'], 2*length, 2*radius)))
    return [(k, r) for k, r in obstacles if r[1] > 2 and r[0] < 23 and r[2] < 6]


def swept(a, b, pad=0):
    return tuple(fn(p, q)+sign*pad for fn, sign, p, q in zip(
        (min, max, min, max), (-1, 1, -1, 1), a, b))


def held(x, z, angle):
    # Camera level, 1.10 m out. Longest axis across, thinnest into the view.
    # Yaw zero looks south. Positive angles turn towards the east.
    sn, cs = math.sin(math.radians(angle)), math.cos(math.radians(angle))
    w, d = .35*abs(cs)+.09*abs(sn), .35*abs(sn)+.09*abs(cs)
    return zones.rect(x+1.1*sn, z+1.1*cs, 2*w, 2*d)


def route(stops, blocks, other=None):
    best = (math.inf, '')
    distance = 0.
    for a, b in zip(stops, stops[1:]):
        distance += math.dist(a[:2], b[:2])
        player = swept(zones.rect(*a[:2], .52, .52), zones.rect(*b[:2], .52, .52))
        best = min(best, min((zones.gap(player, r), k) for k, r in blocks))
        if other is None:
            continue  # pocket screws
        if a[2] == b[2]:
            boxes = [swept(held(*a), held(*b))]
        else:
            assert a[:2] == b[:2]
            # Every pose lies within one degree of a sample. A corner is
            # at most 1.241 m from the body. Pad also for rounding.
            boxes = []
            for t in range(min(a[2], b[2]), max(a[2], b[2])+1, 2):
                q = held(*a[:2], t)
                boxes.append(swept(q, q, 1.242*math.pi/180))
        for k, r in blocks:
            if k == 'bench_3':
                continue  # bottom at 1.325, over the controls and table
            clearance = min(zones.gap(q, r) for q in boxes)
            if a[2] != b[2]:
                # At the table corner the box of a tilted rectangle is
                # loose. The full disc also encloses every intermediate pose.
                clearance = max(clearance, zones.gap(zones.rect(*a[:2], 0, 0), r)-1.242)
            best = min(best, (clearance, k))
        # Neighbour may already be parked. During a turn use the full
        # swept disc rather than the corners of an axis-aligned box.
        point = zones.rect(other['x'], other['z'], 0, 0)
        gap = (math.dist(a[:2], (other['x'], other['z']))-1.242 if a[2] != b[2]
               else zones.gap(boxes[0], point))
        best = min(best, (gap-other['radius'], other['id']))
    assert best[0] > .04, (stops, best)
    return distance, best


def walks(starts, stations, blocks):
    for dest, other in (stations, stations[::-1]):
        path = [(17.4, .5, 0), (17.2, .5, 0), (17.2, 2.93, 0),
                (17.2, 2.93, 90), (17.2, 3.20, 90),
                (dest['x']-.12, 3.20, 90), (dest['x']-.12, 3.20, 180),
                (dest['x'], 3.05, 180)]
        journeys = []
        for z, yaw in sorted(starts):
            start = [(18.275, z, yaw), (18.275, z, 0), (17.4, z, 0)]
            journeys.append(route(start+path, blocks, other))
        bank, bank_gap = route([(4.1, .50)] + path[1:], blocks)
        lengths = [length for length, _ in journeys]
        closest = min(gap for _, gap in journeys)
        print('%s walks %.2f..%.2f m, gap %.3f at %s. Bank %.2f m, gap %.3f at %s' %
              (dest['letter'], min(lengths), max(lengths), *closest, bank, *bank_gap))


if __name__ == '__main__':
    layout, hip = zones.load()
    hall, columns = install(layout, hip)
    walks(stock(hall, columns), supports(hall), obstacles(layout, hip, hall))
