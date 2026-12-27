"""Two chambers after the bands and pumps. Geometry study only, all changes in memory."""
import argparse
import csv
import json
import math
import struct
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
import WB2
from WB2 import AISLE, PARTS, ROOT, block, bp, core_storage, zones
import chamber
from chamber import kit
from glb_io import read


# Continue WB2's two runs. The P bays are the hall's double-width panel racks.
WEST = [
    ('m', bp(152, 153, 154, 155, 160, 166, 168, 170, 176, 178, 179, 182, 183,
             184, 186, 187, 188) + ['D-10030', 'H-10035', 'H-12035', 'OR-037', 'OR-068', None]),
    ('P', bp(151)), ('P', bp(161)), ('L', bp(159, 177)), ('L', bp(162, 163)),
]
EAST = [
    ('L', bp(164, 171)), ('s', bp(158, 165, 167)), ('s', bp(169, 172) + ['OR-410']),
    ('k', bp(173, 174, 175, 180, 181, 185)), ('s', ['OR-327'] + bp(189, None)),
]
FLOOR = {'BP-156', 'BP-157'}
# Local bell coordinates of the G/H pivot. Positive U towards the pointer.
PIVOT = (.018, 0, .207)
WEDGES = (.64, 1.82)
FLARES = (3.00, 4.23)
ROW_Z, PAD = 2.05, .44
CART = (-.65, 18.50)
SERVICE = (-1.55, 4.45, 20., 21.2)


def layout_study(layout, hip):
    hall, old = WB2.install(layout, hip)
    before = zones.audit(layout, hip, quiet=True)
    run = dict(id=AISLE['id'], title='Boosters', codes='BP', colour=core_storage.COLOUR,
               west=WB2.WEST+WEST, east=WB2.EAST+EAST)
    stock = [pn for _, names in WEST+EAST for pn in names if pn]
    start = [dict(x0=c['x0'], z0=c['z1'], z1=-8.85) for c in old if c['z1'] == -9.05]
    _, _, _, new = block.deep_half(AISLE, run, start, WB2.STOCK + stock)
    # Only empty shelf area is available. The pumps stay in the same bins.
    def location(c):
        return tuple(c[k] for k in ('face', 'type', 'x0', 'x1', 'z0', 'z1'))
    for c in old:
        if any(c['families']):
            assert any(location(c) == location(b) and c['families'] == b['families'] for b in new)
    hall['columns'] = [c for c in hall['columns'] if c not in old] + new
    assert before == zones.audit(layout, hip, quiet=True)
    bins = Counter(f for c in hall['columns']+hall['end_bays'] for f in c['families'])
    bins.update(d['family'] for d in hall['fasteners']['drawers'])
    bins.update(FLOOR)
    assert len(stock) == len(set(stock)) == 44
    assert all(bins[pn] == 1 for pn in stock+list(FLOOR | WB2.SHARED))
    return hall, new


def measure(rows, register):
    counts, sizes = Counter(), {}
    design = Counter()
    for row in rows:
        pn = row['part_no']
        count = int(row['count'])
        design[row['page'], pn] += count
        counts[pn] += 2*count
        size = sorted(map(int, row['size_mm'].split('x')), reverse=True)
        sizes[pn] = tuple(map(max, zip(sizes.get(pn, size), size)))
    assert len(counts) == 48 and sum(counts.values()) == 318
    assert design == Counter((p.page, p.pn.split('@')[0]) for p in chamber.pieces for _ in p.placed)
    sources = register['sources'] | register['missing']
    all_ids = set()
    for unit in (1, 2):
        pages = [p for p in register['order'] if p['sub'] == 'chamber' and p['unit'] == unit]
        assert len(pages) == 15 and pages[2]['waits'] == [] and set(pages[-1]['waits']) == {'c14', 'c2'}
        actual = Counter()
        for page in pages:
            for uid in page['slots']:
                assert uid not in all_ids
                all_ids.add(uid)
                s = sources[uid]
                assert (s['sub'], s['unit']) == ('chamber', unit)
                actual[page['page'], s['family']] += 1
        assert actual == design
        assert [sum(len(p['slots']) for p in section) for section in
                (pages[:2], pages[2:14], pages[14:])] == [13, 130, 16]
    missing = Counter(register['missing'][uid]['family'] for uid in sorted(all_ids & register['missing'].keys()))
    assert missing.keys() <= {'OR-037', 'OR-068', 'OR-327', 'OR-410'}
    print('2 × 159 seats. Missing exports', dict(missing))
    for pn in counts.keys()-missing.keys()-WB2.SHARED:
        box, = register['parts'][pn.lower()]['collision_shapes']
        sizes[pn] = tuple(sorted((math.ceil(v*1000) for v in box['size']), reverse=True))
    return counts, sizes


def bank_stock(hall, counts, assets):
    # No loose copies from the supplied calf engine or offline chest overlays.
    def load(name):
        return json.loads((assets/name).read_text())
    stock = {i['instance_id']: i['part_id'] for i in load('chest/chest-parts.json')['items']}
    for name in ('leg-engine/engine-build.json', 'boosters/band.json', 'boosters/pump.json'):
        if name == 'boosters/pump.json' and not (assets/name).exists():
            with (PARTS/'pump.csv').open() as file:
                pumps = Counter()
                for row in csv.DictReader(file):
                    if row['part_no']:
                        pumps[row['part_no']] += 2*int(row['count'])
            continue
        doc = load(name)
        built = {uid for b in doc['builds'] for uid in b.get('prepared', {}).values()}
        loose = {i['instance_id']: i['part_id'] for i in doc['items']
                 if i.get('location') == 'bin' and i['instance_id'] not in built}
        if name == 'boosters/pump.json':
            pumps = Counter(loose.values())
            assert sum(pumps.values()) == 216 and not (stock.keys() & loose.keys())
        else:
            stock.update(loose)
    old = Counter(stock.values()) + pumps
    bank = hall['fasteners']
    assert not old['H-10035'] and not old['H-12035']
    for d in bank['drawers']:
        pn = d['family']
        if pn not in WB2.SHARED:
            continue
        total = old[pn]+counts[pn]
        room = [round(1000*v) for v in bank['clear'][d['size']]]
        assert WB2.capacity((33, 13, 13), room) >= total
        x = (bank['x0']+bank['x1'])/2 + d['x']
        assert math.dist((4.1, 1.63, .5), (x, d['y'], bank['z1'])) < 2.35
        print(pn, old[pn], '+', counts[pn], '=', total)


def vertices(source, model):
    """Registered GLB vertices in the right engine's P, Q, A axes."""
    data, blob = model
    node = next(n for n in data['nodes'] if n['name'] == source['node'])
    assert node.get('scale', [1]*3) == [1]*3 and not node.get('children')
    turn = core_storage.turned(source['quaternion'])
    for face in data['meshes'][node['mesh']]['primitives']:
        a = data['accessors'][face['attributes']['POSITION']]
        assert a['type'] == 'VEC3' and a['componentType'] == 5126
        view = data['bufferViews'][a['bufferView']]
        start = view.get('byteOffset', 0)+a.get('byteOffset', 0)
        for i in range(a['count']):
            point = struct.unpack_from('<3f', blob, start+i*view.get('byteStride', 12))
            x, y, z = chamber.plus(source['position'], kit._mv(turn, point))
            yield x, -z, y


def level(point):
    turn, origin = kit.BELL[1]
    return kit._mv(tuple(zip(*turn)), tuple(a-b for a, b in zip(point, origin)))


def geometry(root, register, sizes):
    model = read(root / register['models']['boosters_chamber'])
    def points(n):
        return vertices(register['sources']['BP-%d__001' % n], model)
    # The registered box spans a slanted ring. Test actual mesh limits when
    # level, including both copies one behind the other in one P bay.
    upright = [level(v) for v in points(151)]
    for axis, (lo, hi) in zip(zip(*upright), [(-.49, .49), (-.49, .49), (.06, .24)]):
        assert abs(min(axis)-lo) < .0001 and abs(max(axis)-hi) < .0001
    assert math.hypot(*sizes['BP-151'])/2000 > .55
    sizes['BP-151'] = (981, 981, 181)
    pair = upright + [level(p) for p in points(156)]
    chamber_body = list(points(157))
    for piece in chamber.pieces:
        if piece.pn in ('BP-151', 'BP-156', 'BP-157'):
            continue
        for q in piece.placed:
            for face, *_ in q.faces():
                if piece.page in ('c1', 'c2'):
                    pair.extend(level(p) for p in face)
                    if piece.pn in ('BP-152', 'BP-155'):
                        pair.extend(level(chamber.plus(p, chamber.away(.0135))) for p in face)
                elif piece.page != 'c15':
                    chamber_body.extend(face)
    radius = max(math.dist(v, PIVOT) for v in pair)
    assert radius < .54
    assert max(math.hypot(p, q) for p, q, a in pair) < .55
    assert max(math.hypot(p, q) for p, q, a in chamber_body) < .51
    turn = max(math.dist(v, (0, 0, -1.4175)) for v in chamber_body)
    assert turn < .71
    assert min(a for p, q, a in chamber_body) >= -1.9351
    assert max(a for p, q, a in chamber_body) <= -.8999
    supports(register, model)
    assert abs(min(v[2] for v in points(151))+2.2961) < .0001
    assert .45+.190+2.2961 < zones.CORRIDORS['leg_members'][1]
    # Left pair is clocked nine holes, with no reflection or new copies.
    frames = register['frames']
    left, wedge = (core_storage.turned(frames[k]['quaternion'])
                   for k in ('booster.left', 'booster.left.wedge'))
    local = kit._mm(tuple(zip(*left)), wedge)
    for i, angle in enumerate(chamber.holes16):
        x, y, _ = chamber.pol(angle, .452)
        u, v, _ = chamber.pol(chamber.holes16[(i+9) % 16], .452)
        assert math.dist(kit._mv(local, (x, 0, -y)), (u, 0, -v)) < 1e-6
    print('Pair radius %.4f, body inversion %.4f' % (radius, turn))


def supports(register, model):
    # Shoe contact centres. Before inversion the outer pads take the
    # flare. After inversion the inner six pads bear only on guide lands.
    for angle in (45, 165, 285):
        wedge = chamber.bell_pt(chamber.pol(angle, .450, .2405))
        assert chamber.one('BP-156').placed[0].depth(wedge) > .0004
        ring = chamber.bell_pt(chamber.pol(angle, .477, .0605))
        assert chamber.one('BP-151').placed[0].depth(ring) > .0004
    for angle in chamber.ring_of(6, 30):
        assert chamber.one('BP-157').placed[0].depth(chamber.pol(angle, .425, -1.9345)) > .0004
    guides = chamber.one('BP-178').placed
    assert len(guides) == 6
    for i, (angle, guide) in enumerate(zip(chamber.ring_of(6, 30), guides), 1):
        p = chamber.pol(angle, .326, -.90)
        assert abs(guide.hi[2]-p[2]) < 1e-6
        land = [v for v in vertices(register['sources']['BP-178__%03d' % i], model)
                if abs(v[2]-p[2]) < .0001]
        assert land and math.dist(tuple((max(d)+min(d))/2 for d in zip(*land)), p) < .001
        # A 12 mm pad clears both ports, even allowing their full flanges.
        assert math.dist(p[:2], (-.18, -.18)) > .073+.006
        assert not (.125-.006 < p[0] < .235+.006 and .125-.006 < p[1] < .235+.006)
    # Opposed turnover shoes clamp the armour rim between its fasteners.
    for angle in (0, 180):
        for z in (-1.7645, -1.7355):
            assert chamber.one('BP-161').placed[0].depth(chamber.pol(angle, .485, z)) > .0004


def storage(hall, cols, counts, sizes, rows):
    targets = {}
    carry = {r['part_no']: r['carry'] for r in rows}
    for c in cols:
        kind = c['type']
        if not any(k in counts for k in c['families']):
            continue
        places = [(0, 210, 1590, 1700, 560)] if kind == 'P' else core_storage.KINDS[kind][1]
        assert len(places) == len(c['families'])
        side = 1 if c['face'] == 'west' else -1
        z = (c['z0']+c['z1'])/2
        for i, (pn, (across, y, *room)) in enumerate(zip(c['families'], places)):
            if pn not in counts:
                continue
            if kind == 'm':
                assert carry[pn] == 'pocket' and WB2.capacity(sizes[pn], room) >= counts[pn], pn
                dx, height = hall['furniture']['drawers'][kind][i]
            else:
                setup = core_storage.standing(sizes[pn], counts[pn], room)
                assert setup and setup['whole'], (pn, counts[pn], sizes[pn], room)
                decks = hall['furniture']['shelves'][kind]
                dx = across/1000
                height = decks[i//(len(places)//len(decks))]+setup['front'][1]/2000
            target = (c['x1'] if side == 1 else c['x0'], height, z-side*dx)
            assert math.dist((AISLE['cx'], 1.63, z), target) < 2.35, pn
            targets[pn] = (z, -90*side, None if carry[pn] == 'pocket' else sizes[pn])
    assert set(targets) == counts.keys()-WB2.SHARED-FLOOR
    print('44 new bins in aisle 8. Two bank drawers and two floor homes.')
    return targets


def fixtures(layout, hip, hall):
    # Butt the bed's low tie up to the yaw stand. Keep a single island
    # without moving the existing hip stand or its load.
    units = zones.units(layout, hip)
    deck = (.06, 4.79, 1.49, 2.61)
    tie = (3.16, 3.34, 2.61, 3.90)
    yoke = hip['equipment']['rack']['heavy_rack_yoke']['position']
    assert zones.gap(tie, deck) == zones.gap(tie, zones.rect(yoke[0], yoke[2], 1, 1)) == 0
    for r in (deck, tie):
        assert zones.inside(r, zones.ZONES['module']['rects'])
        for q in [*zones.KEEP_CLEAR.values(), *zones.AISLES.values(), *zones.boarding_strip(layout)]:
            assert not zones.overlap(r, q)
        for k, unit in units.items():
            for q in unit.rects:
                gap = zones.gap(r, q)
                if gap < .75:
                    assert r == tie and gap == 0 and k == 'heavy_part_rack', (k, gap)
    holds = []
    for i, x in enumerate(WEDGES+FLARES):
        r = zones.rect(x, ROW_Z, 1.1, 1.1)
        assert zones.inside(r, [deck]) and all(zones.gap(r, prev) > .06 for _, prev in holds)
        holds.append(('shoe%d' % i, r))
    # Existing benches, both moving bands, cassette and both foot pallets.
    boxes = WB2.obstacles(layout, hip, hall)
    for name, unit in units.items():
        for r in unit.rects:
            if (name, r) not in boxes:
                boxes.append((name, r))
    boxes.extend([('toe', tie), ('shoe bench', deck)])
    pumps = WB2.supports(hall)
    seats = hall['benches'][3]['stations']
    assert [s['letter'] for s in seats] == ['G', 'H']
    radius = WB2.envelope()
    for s in (*pumps, *seats):
        r = radius if s in pumps else .54
        assert s['radius'] > r and s['y']-r > s['pod']['top']+.04
        boxes.append((s['id'], zones.rect(s['x'], s['z'], 2*r, 2*r)))
    for a, b in zip((pumps[1], seats[0]), seats):
        assert b['x']-a['x']-a['radius']-b['radius'] > .19
    return boxes, seats


def walk(stops, blocks, size):
    # Model camera-level broadside holds per solid_handling.carry_offset.
    # While rotating at most half a degree separates any pose from a
    # sample. Expand each projected box by that corner travel.
    if size:
        across, tall, depth = (v/1000 for v in size)
        dist = 1.1+.65*max(0, across-.8)
        assert 1.63+tall/2 < block.CARRY_CLEAR
        pad = math.radians(.5)*math.hypot(dist+depth/2, across/2)
        def held(x, z, yaw):
            sn, cs = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
            w, d = across*abs(cs)+depth*abs(sn), across*abs(sn)+depth*abs(cs)
            return zones.rect(x+dist*sn, z+dist*cs, w, d)
    length, tight = 0., (math.inf, '')
    for a, b in zip(stops, stops[1:]):
        length += math.dist(a[:2], b[:2])
        sweeps = [WB2.swept(zones.rect(*a[:2], .52, .52), zones.rect(*b[:2], .52, .52))]
        if size:
            if a[2] == b[2]:
                sweeps.append(WB2.swept(held(*a), held(*b)))
            else:
                assert a[:2] == b[:2]
                for i in range(min(a[2], b[2]), max(a[2], b[2])+1):
                    q = held(*a[:2], i)
                    sweeps.append(WB2.swept(q, q, pad))
        union = (min(q[0] for q in sweeps), max(q[1] for q in sweeps),
                 min(q[2] for q in sweeps), max(q[3] for q in sweeps))
        for k, r in blocks:
            if zones.gap(union, r) < tight[0]:
                tight = min(tight, (min(zones.gap(q, r) for q in sweeps), k))
        assert tight[0] > .04, (a, b, size, tight)
    return length, tight


def paths(targets, seats, blocks):
    for x in [s['x'] for s in seats] + list(FLARES):
        bench = x not in FLARES
        needed = {p.pn.split('@')[0] for p in chamber.pieces if (p.page in ('c1', 'c2')) == bench}
        trips = []
        for pn, (z, yaw, size) in targets.items():
            if pn not in needed:
                continue
            # Step away from the face before turning the largest pieces.
            start = AISLE['cx']-yaw/900.
            direction = 90 if bench else -90
            path = [(AISLE['cx'], z, yaw), (start, z, yaw), (start, z, 0),
                    (17.4, z, 0), (17.4, -.22, 0), (17.4, -.22, direction)]
            if bench:
                path += [(17.4, .5, 90), (x+.1, .5, 90), (x+.1, -.35, 90), (x+.1, -.35, 0),
                         (x+.1, -.22, 0)]
            else:
                path += [(17.4, .56, -90), (x, .56, -90), (x, .02, -90), (x, .02, 0)]
            trips.append(walk(path, blocks, size))
        # Same bank for cap, cover, actuator, clamp and disc screws.
        walk([(4.1, .5), (x, .5)], blocks, None)
        if bench:
            s = next(s for s in seats if s['x'] == x)
            walk([(x+.1, -.22), (x+.1, .5), (24.1, .5), (24.1, 3.05), (x, 3.05)], blocks, None)
            eye = (x, 1.63, 3.05)
            assert math.dist(eye, (x, s['y'], s['z']))+.54 < 2.35
            pod = s['pod']
            for key in ('turn', 'tilt'):
                assert math.dist(eye, (pod[key], pod['top'], pod['z1'])) < 2.35
        else:
            walk([(x, .02), (x, .72)], blocks, None)
            assert math.hypot(ROW_Z-.72+.55, 1.63-PAD) < 2.35
        lengths, gaps = zip(*trips)
        print('x %.2f: %.2f..%.2f m, %.3f m at %s' % (x, min(lengths), max(lengths), *min(gaps)))


def earlier_lifts(layout, blocks):
    # These are the pickups beside the proposed extension. Sweep their
    # load columns and real deck offsets even at the high end of the trips.
    deck = next(q for name, q in blocks if name == 'shoe bench')
    crane = layout['crane']
    smallest = math.inf
    for key in ('hip_bearing', 'hip_yaw', 'hip_lean', 'foot_cradle'):
        route = crane['tasks'][key]['route_positions']
        ride = crane['ride']['routes'][key]
        dx, _, dz = (c*ride['offset'] for c in ride['side'])
        for a, b in zip(route, route[1:]):
            line = (min(a[0], b[0]), max(a[0], b[0]), min(a[2], b[2]), max(a[2], b[2]))
            rider = (line[0]+dx, line[1]+dx, line[2]+dz, line[3]+dz)
            smallest = min(smallest, zones.gap(deck, line)-1.2, zones.gap(deck, rider)-.8)
    assert smallest > .04
    print('Existing hip and cradle lifts, margin %.3f m' % smallest)


def overhead(layout, hip, hall, blocks):
    # Conservative vertical columns on the occupied floor, including both
    # occupied spans, the other pump and the other ring in *either* order.
    work = layout['workshop']
    units = zones.units(layout, hip)
    bench_y = {b['span']['id']: b['span']['y']+b['span']['radius'] for b in hall['benches']}
    bench_y.update({s['id']: s['y']+s['radius'] for b in hall['benches'][2:] for s in b['stations']})
    seen = []
    for k, r in blocks:
        top = bench_y.get(k, units[k].top if k in units else 2.6)
        if k in ('toe', 'shoe bench'):
            top = .10 if k == 'toe' else PAD
        seen.append((k, r, 0, top))
    for s in work['solids']:
        if s['solid'] and s['parent'] not in ('crane_bridge', 'crane_trolley'):
            lo, hi = zones.world_box(s, work['groups'])
            if hi[1] > 0:
                seen.append((s['id'], (lo[0], hi[0], lo[2], hi[2]), lo[1], hi[1]))
    for key, pose in zip(('pv-300', 'pv-310', 'pv-320'),
                         ('heavy_rack_bearing', 'heavy_rack_yoke', 'heavy_rack_cradle')):
        rack = hip['equipment']['rack'][pose]
        for shape in hip['parts'][key]['collision_shapes']:
            dims = shape.get('size') or [2*shape['radius'], shape['height'], 2*shape['radius']]
            basis = zones.euler_basis(shape.get('rotation_degrees', [0]*3))
            w, h, d = (sum(abs(v)*n for v, n in zip(row, dims)) for row in basis)
            x, y, z = chamber.plus(rack['position'], shape['position'])
            r = zones.rect(x, z, w, d)
            assert not zones.overlap(r, next(q for name, q in blocks if name == 'shoe bench'))
            seen.append((key, r, y-h/2, y+h/2))
    for x in WEDGES+FLARES:
        seen.append((x, zones.rect(x, ROW_Z, 1.1, 1.1), PAD, 1.84))
    # Reserve the service bed, loaded cart and low approach for the thrust
    # pages. The cart is still a future machine, outside the startup count.
    cart = zones.rect(*CART, 1.4, 1.4)
    assert zones.inside(cart, zones.ZONES['module']['rects'])
    assert all(zones.gap(cart, r) >= .75 for _, r in blocks)
    assert zones.gap(cart, SERVICE) >= zones.WALKWAY
    seen.extend([('cart', zones.rect(*CART, 1.8, 1.4), 0, 2.94),
                 ('service bed', SERVICE, 0, 2.95)])
    for band in work['access']['lower_swing_bands']+[work['access']['upper_band']]:
        x, y, z = band['position']
        dx, dy, dz = band['size']
        seen.append(('gantry', (x, x+dx, z, z+dz), y, y+dy))
    return seen


def flights(layout, seats, obstacles):
    crane = layout['workshop']['crane']
    high = 10.
    beam = 3.5
    clear = (math.inf, '')
    def sweep(a, b, half, bottom, top, omit=(), extension=0.):
        nonlocal clear
        plan = WB2.swept(zones.rect(a[0], a[2], 0, 0), zones.rect(b[0], b[2], 0, 0), half)
        plan = (*plan[:3], plan[3]+extension)
        lo = min(a[1], b[1])+bottom
        hi = max(a[1], b[1])+top if top is not None else crane['bridge_y']-.15
        assert zones.inside(plan, [zones.INTERIOR]) and lo > .04 and hi < crane['bridge_y']
        for k, r, low, ceiling in obstacles:
            if k not in omit:
                dist = max(zones.gap(r, plan), lo-ceiling, low-hi)
                assert dist > .04, (a, b, half, bottom, top, k, r, dist)
                clear = min(clear, (dist, str(k)))

    def fly(start, end, pickup, seat, inversion=False, cart=False):
        # Y here is bottom of the load, not the hook. Keep the telescoping
        # side arms, spreader, rider and vertical ropes inside these limits.
        path = [start, (start[0], high, start[2]), (end[0], high, start[2])]
        if cart:
            # t12. Work at chest height beside the cart before t13.
            path = path[:2] + [(1.46, high, start[2]), (1.46, high, CART[1]),
                               (1.46, 1.70, CART[1]), (1.46, 3.25, CART[1])]
        path.extend([(end[0], path[-1][1], end[2]), end])
        for i, (a, b) in enumerate(zip(path, path[1:])):
            touching = pickup if i == 0 else seat if i == len(path)-2 else ()
            # Spread the side arms for the high turn only. This box also
            # takes a 710 mm sweep around the body's mid-height trunnion.
            swing = inversion and a[1] == b[1] == high
            sweep(a, b, .85 if swing else .58, -.34 if swing else 0, beam, touching)
            sweep(a, b, .72, beam, None)
            rider = [chamber.plus(p, (0, 1.8, 2.35)) for p in (a, b)]
            sweep(*rider, .8, -.10, 2.15)
            sweep(a, b, .25, beam, 4.4, extension=2.35)  # rider arm
    for i, s in enumerate(seats):
        at_bench = (s['x'], s['y']+.24-PIVOT[2], s['z'])
        ring = (s['x'], s['y']+.06-PIVOT[2], s['z'])
        shoe = (FLARES[i], PAD, ROW_Z)
        # A shoe is the only allowed contact at the low end. Its neighbour
        # remains occupied even when a previous delivery could have emptied it.
        contact = ('shoe bench', FLARES[i])
        fly((WEDGES[i], PAD, ROW_Z), at_bench, ('shoe bench', WEDGES[i]), (s['id'],))
        fly(shoe, shoe, contact, contact, inversion=True)
        fly(ring, (FLARES[i], PAD+1.035, ROW_Z), (s['id'],), contact, inversion=True)
        fly(shoe, (CART[0], 1.54, CART[1]), contact, ('cart',), cart=True)
    print('Eight crane paths, margin %.3f m at %s' % clear)


def run(root):
    assets = root / 'game/workshop/assets'
    layout = json.loads((assets/'workshop-layout.json').read_text())
    hip = json.loads((assets/'hip-workshop.json').read_text())
    register = json.loads((assets/'boosters/rest/booster-rest.json').read_text())
    print('Pump storage', 'authored' if (assets/'boosters/pump.json').is_file() else 'WB2 in memory')
    hall, cols = layout_study(layout, hip)
    with (PARTS/'chamber.csv').open() as file:
        rows = list(csv.DictReader(file))
    counts, sizes = measure(rows, register)
    bank_stock(hall, counts, assets)
    geometry(root, register, sizes)
    targets = storage(hall, cols, counts, sizes, rows)
    blocks, seats = fixtures(layout, hip, hall)
    paths(targets, seats, blocks)
    earlier_lifts(layout, blocks)
    flights(layout, seats, overhead(layout, hip, hall, blocks))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stock-root', type=Path, default=ROOT,
                        help='Checkout to read game assets and exported meshes from')
    run(parser.parse_args().stock_root.resolve())
