"""Clamp band storage and routes. Read only. Run with Python 3 from any directory."""
import csv
import math
import sys
from collections import Counter
from itertools import permutations, product
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
PARTS = ROOT / 'design/torso/backpack/parts'
sys.path[:0] = [str(PARTS), str(ROOT / 'game/workshop/tools')]
import band
import core_storage
import workshop_zones as zones

# Drawer numbers run across each row from the top. The two wide bottom drawers
# are 22 and 23. Distinct numbers occupy distinct fronts, including all copies.
BAYS = [('L', ['BP-301', 'BP-309']),
        ('m', [None]*3 + ['BP-302', 'D-08060', 'BP-306', 'BP-307', 'BP-308',
                          'N-24', 'BP-303', 'BP-304', 'BP-305', 'P-03025',
                          'D-20055', 'BP-310', 'BP-311', 'BP-312', 'BP-313',
                          'BP-314', 'BP-315'] + [None]*3)]
SHARED = {'W-24', 'H-08025'}


def storage(hall):
    rows = list(csv.DictReader((PARTS / 'band.csv').open()))
    quantities, stages = Counter(), Counter()
    sizes = {}
    for row in rows:
        if row['part_no']:
            pn = row['part_no']
            quantities[pn] += 2*int(row['count'])
            stages[row['where']] += int(row['count'])
            sizes[pn] = tuple(map(int, row['size_mm'].split('x')))
    assert stages == {'bench': 53, 'engine': 16}
    assert quantities == Counter(p.pn.split('@')[0] for p in band.pieces for q in p.placed for _ in range(2))
    assigned = [f for _, fams in BAYS for f in fams if f] + sorted(SHARED)
    assert len(set(assigned)) == len(assigned) == 21 and set(assigned) == set(quantities)
    old = [c for c in hall['columns'] if c['section'] == 'core_works' and c['face'] == 'back']
    assert [(c['x0'], c['x1'], c['z1']) for c in old] == [(4.925, 6.525, -21.05), (6.525, 7.325, -21.05)]
    assert all(not any(c['families']) for c in old) or [c['families'] for c in old] == [v for _, v in BAYS]
    existing = {f for c in hall['columns']+hall['end_bays'] if c not in old for f in c['families']}
    assert not existing.intersection(assigned)
    bank = hall['fasteners']
    assert {d['family'] for d in bank['drawers']}.intersection(assigned) == SHARED
    print('2 × (53 bench + 16 engine). Bank additions', {k: quantities[k] for k in sorted(SHARED)})
    for kind, fams in BAYS:
        places = core_storage.KINDS[kind][1]
        assert len(fams) == len(places)
        for pn, (x, y, *room) in zip(fams, places):
            if not pn:
                continue
            if kind == 'L':
                setup = core_storage.standing(sizes[pn], quantities[pn], room)
                assert setup, pn
                print(pn, quantities[pn], setup)
                point = (5.725, (y+setup['front'][1]/2)/1000, -21.05)
            else:
                capacity = max(math.prod((n-10)//(s+2) for n, s in zip(room, dims))
                               for dims in permutations(sizes[pn]))
                assert capacity >= quantities[pn], (pn, capacity)
                point = (6.925+x/1000, y/1000, -21.05)
            assert math.dist((6.125, 1.63, -19.58), point) < 2.35, pn
    for d in bank['drawers']:
        if d['family'] in SHARED:
            assert math.dist((4.1, 1.63, .5), (4.1+d['x'], d['y'], bank['z1'])) < 2.35


def sweep(hall):
    # Bound all rolls by a cylinder along world X. Bench axes (Q+.39, A-.19, P).
    shut = [q for p in band.pieces if p.page != 'd6' for q in p.placed]
    opened, _ = band.spread_open(band.OPEN)
    extents = []
    for q in shut + [q for q in opened if q.piece.page != 'd6']:
        for p, f, a in product(*zip(q.lo, q.hi)):
            extents.append((abs(f+.39), math.hypot(p, a-band.MID)))
    # Full circle encloses every intermediate handle angle, including the extra
    # 22 mm once released. The pivot translates toward smaller P when opened.
    for q in shut:
        if q.key in band.HANDLE:
            for p, f, a in product(*zip(q.lo, q.hi)):
                radius = math.dist((p, f), band.PIV)
                extents.append((abs(band.ROW+.39)+radius+band.OPEN,
                                math.hypot(abs(band.PIV[0])+radius, a-band.MID)))
    length, radius = map(max, zip(*extents))
    for b in hall['benches'][:2]:
        s = b['span']
        assert length < (b['x1']-b['x0'])/2 and radius < s['radius']
        assert s['y']-radius > max(t['pod']['top'] for t in b['stations'])
        print(s['id'], 'half length %.3f, roll %.3f, over top %.3f' %
              (length, radius, s['y']-radius-b['top']))
    return length, radius


def route(layout, hip, length, radius):
    # Player and a vertical, edge-on strap (0.729 across, 0.048 thick).
    # This carry profile also encloses the other hand parts facing broadside.
    obstacles = [(u.id, r) for u in zones.units(layout, hip).values() for r in u.rects]
    obstacles.append(('trolley_home', zones.KEEP_CLEAR['trolley_home']))
    # Enclose the entire parked cassette between its two long rails.
    rails = [r for key, r in obstacles if key == 'arm_cassette']
    obstacles.append(('cassette', (min(r[0] for r in rails), max(r[1] for r in rails),
                                   min(r[2] for r in rails), max(r[3] for r in rails))))
    for b in layout['workshop']['parts_hall']['benches'][:2]:
        s = b['span']
        obstacles.append((s['id'], zones.rect(s['x'], s['z'], 2*length, 2*radius)))
    obstacles = [(k, r) for k, r in obstacles if r[1] > 2 and r[0] < 24 and r[2] < 9]
    # Yaw in degrees from +Z toward +X. Full swept bounds on translations,
    # conservative padding by one degree of arc on two-degree angular steps.
    def box(x, z, angle):
        t = math.radians(angle)
        sn, cs = math.sin(t), math.cos(t)
        w, d = .37*abs(cs)+.05*abs(sn), .37*abs(sn)+.05*abs(cs)
        return (x+1.1*sn-w, x+1.1*sn+w, z+1.1*cs-d, z+1.1*cs+d)

    def swept(a, b, pad):
        return tuple(fn(p, q)+sign*pad for fn, sign, p, q in zip(
            (min, max, min, max), (-1, 1, -1, 1), a, b))

    # Bank pickups are pocket parts. A short clear walk joins the loaded route.
    bank_path = (4.1-.26, 6.125+.26, .50-.26, .50+.26)
    assert min(zones.gap(bank_path, r) for _, r in obstacles) > .04
    for dest in [19.3, 21.9]:
        stops = [(6.125, -19.58, 180), (6.125, -19.58, 0), (6.125, .50, 0),
                 (6.125, .50, 90), (16.70, .50, 90), (16.70, .50, 0),
                 (17.32, .50, 0),
                 (17.32, 5.02, 0), (17.62, 5.02, 0),
                 (17.62, 5.48, 0), (17.62, 5.48, 50), (17.62, 5.72, 50),
                 (17.62, 5.72, 90), (17.62, 6.55, 90),
                 (dest, 6.55, 90), (dest, 6.55, 180)]
        bounds = []
        for a, b in zip(stops, stops[1:]):
            bounds.append(swept(zones.rect(*a[:2], .52, .52), zones.rect(*b[:2], .52, .52), 0))
            if a[2] == b[2]:
                bounds.append(swept(box(*a), box(*b), 0))
            else:
                assert a[:2] == b[:2]
                for t in range(min(a[2], b[2]), max(a[2], b[2])+1, 2):
                    q = box(*a[:2], t)
                    bounds.append(swept(q, q, 1.22*math.pi/180))
        distance = sum(math.dist(a[:2], b[:2]) for a, b in zip(stops, stops[1:]))
        closest = min((zones.gap(q, r), k, q) for k, r in obstacles for q in bounds)
        assert closest[0] > .04, closest
        print('bench x %.2f, %.2f m one way, gap %.3f at %s' % (dest, distance, *closest[:2]))


if __name__ == '__main__':
    layout, hip = zones.load()
    hall = layout['workshop']['parts_hall']
    storage(hall)
    route(layout, hip, *sweep(hall))
