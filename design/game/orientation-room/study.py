#!/usr/bin/env python3
"""Regenerate spatial-study.md and spatial-study.svg with Python 3.9+."""
import json
from html import escape
from itertools import product
from math import atan2, cos, degrees, dist, hypot, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
layout = json.loads((HERE.parents[2] / 'game/workshop/assets/workshop-layout.json').read_text())
routes = json.loads((HERE.parent / 'crane-hook-ride/routes.json').read_text())
w = layout['workshop']
hall, crane = w['parts_hall'], w['crane']
tasks = layout['crane']['tasks']
assert tasks.keys() == routes.keys()
H, EYE, BODY, REACH = 5.04, 1.63, .52, 2.35
GUARD, MARGIN = w['access']['guard_height'], .15
WEST = w['shell']['center'][0] - w['shell']['size'][0]/2
WALL = WEST + w['shell']['wall']/2
END = WEST - w['shell']['wall']/2
Z = 3.2
EDGE, NORTH, SOUTH = -10.95, 1.45, 5
SX, SW, RAIL = -12.75, 1.8, .08
N, TREAD, LAND, HEAD = 14, .27, 2, 6.3
RUN, RISE = N*TREAD, H/(2*N)
MID, LOW, TOE = HEAD+RUN, HEAD+RUN+LAND, HEAD+2*RUN+LAND
PITCH = degrees(atan2(RISE, TREAD))
START = (-34.65, H, Z)
SPAWN = (-6, 0, 3.4)
RAIL_EYE = (EDGE-.38, H+EYE, NORTH+.38)
DOOR_EYE = (WEST, H+EYE, Z)
ZERO = (0, 0, 0)


# Boxes are (min x,y,z, max x,y,z). Keep interval hulls for sweeps.
def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def box(center, size):
    half = tuple(x/2 for x in size)
    return sub(center, half) + add(center, half)


def hull(*points):
    return tuple(min(v) for v in zip(*points)) + tuple(max(v) for v in zip(*points))


def grow(b, m):
    return tuple(x-m for x in b[:3]) + tuple(x+m for x in b[3:])


def shift(b, vec):
    return add(b[:3], vec) + add(b[3:], vec)


def gap(a, b):
    return hypot(*(max(0, a[i]-b[i+3], b[i]-a[i+3]) for i in range(3)))


def nearest(a, b):
    return min((gap(x, y), i, j) for i, x in a.items() for j, y in b.items())


def center(b):
    return tuple((x+y)/2 for x, y in zip(b, b[3:]))


def rotate(p, angles):
    # Godot YXZ, applied from the inside out.
    x, y, z = p
    a, b, c = map(radians, angles)
    x, y = x*cos(c)-y*sin(c), x*sin(c)+y*cos(c)
    y, z = y*cos(a)-z*sin(a), y*sin(a)+z*cos(a)
    return x*cos(b)+z*sin(b), y, z*cos(b)-x*sin(b)


def world(p, group):
    while group:
        g = w['groups'][group]
        p = add(g['position'], rotate(p, g['rotation_degrees']))
        group = g['parent']
    return p


def solid(s):
    return hull(*(world(add(s['position'], rotate(v, s.get('rotation_degrees', ZERO))),
                        s['parent']) for v in product(*[(-n/2, n/2) for n in s['size']])))


def unit(u, height):
    return (u['x0'], 0, u['z0'], u['x1'], height, u['z1'])


scene = {s['id']: solid(s) for s in w['solids']}
assert len(scene) == len(w['solids'])
wall = scene.pop('wall_x-14')
floor = scene.pop('floor')
assert abs(wall[3]-WALL) < 1e-6 and floor[4] == 0
shelves = {u['id']: unit(u, hall['height']) for u in hall['units']}
shelves['Fasteners'] = unit(hall['fasteners'], 1.6)
headers = {}
for a in hall['sections']:
    lo, hi = hall['header']
    headers[a['title']+' header'] = box((a['cx'], (lo+hi)/2, a['z1']-.04),
                                       (a['width']+.16, hi-lo, .08))
    for x in [a['x0']-.04, a['x1']+.04]:
        headers[f'post {x:g}'] = box((x, (lo+hall['height'])/2, a['z1']-.04),
                                     (.06, lo-hall['height'], .06))
benches = {u['title']: unit(u, u['top']) for u in hall['benches']}
bench_work = {}
for u in hall['benches']:
    for a in u['stations']:
        bench_work[a['letter']] = box((a['x'], a['y'], a['z']), [2*a['radius']]*3)
        bench_work['pod '+a['letter']] = unit(a['pod'], a['pod']['top'])
lifts = {}
for name, e in w['elevators'].items():
    x, _, z = e['origin']
    dx, dz = e['shaft_size']
    lifts[name+' lift'] = (x-dx/2, 0, z-dz/2, x+dx/2, max(e['levels'])+1.5, z+dz/2)
ropes = {}
for a in w['rope_stations']:
    x, y, z = world(a['anchor'], a['parent'])
    ropes[a['id']] = (x-1.5, 0, z-1.5, x+1.5, y, z+1.5)
x0, x1, z0, z1 = w['bays']['foot']['bounds']
bay = (x0, 0, z0, x1, 0, z1)
walk = (WALL, 0, w['bays']['stock']['bounds'][3], scene['wall_x26'][0], 2.1, z0)
stores = {k: b for k, b in scene.items() if 'foot_store' in k}
# Enclose both possible placements of supported_fixture.gd including the
# rotated foot, console, flush rails, access ramp and carriage.
fixtures = {}
for key, pose in w['foot_storage'].items():
    x, y, z = pose['position']
    fixtures[key+' rig'] = (x-1.1, 0, z-2.15, x+2.8, y+1.1, z+4.1)
bridge = scene['crane_bridge']

annex = (END-22, H, Z-3, END, H+4.5, Z+3)
lectern = box((-31.8, H+.55, 1.85), (.55, 1.1, .65))
rack = box((-26, H+hall['height']/2, Z+2.7), (1.6, hall['height'], .6))
bench = box((-21, H+.4, 1.05), (2.6, .8, .8))
housing = (-14.48, H+.65, 4.75, END, H+1.95, 6.1)
door = (END, H, Z-1.5, WALL, H+3.5, Z+1.5)
pocket = shift(door, (0, 3.5, 0))
sensor = (END-.15, H, door[2], WALL+.15, door[4], door[5])
table = box((-13.52, H+.45, 5.2), (.55, .90, .65))
book = box((-13.52, H+.96, 5.2), (.35, .12, .45))
deck = (WALL, H-.2, NORTH, EDGE, H, SOUTH)
apron = (WALL, H-.2, SOUTH, -11.8, H, HEAD)
supports = {}
for z in [1.7, 4.75]:
    supports[f'bracket {z}'] = (WALL, H-1, z-.08, -11.45, H-.2, z+.08)
for z in [MID+.12, LOW-.12]:
    for x in [SX-.81, SX+.81]:
        supports[f'post {x} {z}'] = box((x, (H/2-.2)/2, z), (.14, H/2-.2, .14))
flights = [(HEAD, H), (LOW, H/2)]
stair = {'landing': (SX-SW/2, H/2-.2, MID, SX+SW/2, H/2+GUARD, LOW)}
for z, y in flights:
    for i in range(N):
        stair[f'tread {z} {i}'] = (SX-SW/2, max(0, y-(i+1)*RISE-.2), z+i*TREAD,
                                  SX+SW/2, y-i*RISE+GUARD, z+(i+1)*TREAD)
balcony = {'deck': deck, 'return': apron}
edges = [((WALL+.025, NORTH), (EDGE, NORTH)), ((EDGE, NORTH), (EDGE, SOUTH)),
         ((EDGE, SOUTH), (apron[3], SOUTH)), ((apron[3], SOUTH), (apron[3], HEAD)),
         ((apron[3], HEAD), (SX+SW/2, HEAD)), ((WALL+.025, HEAD), (SX-SW/2, HEAD))]
for i, ((x, z), (u, v)) in enumerate(edges):
    for h in (.55, GUARD-.025):
        balcony[f'rail {i} {h}'] = grow(hull((x, H+h, z), (u, H+h, v)), .025)
    for f in ([0, .5, 1] if hypot(x-u, z-v) > 2 else [0, 1]):
        balcony[f'newel {i} {f}'] = box((x+f*(u-x), H+GUARD/2, z+f*(v-z)), (.05, GUARD, .05))
furniture = {'table': table, 'book': book}
build = {**balcony, **stair, **supports, **furniture}
# Explicit west wall cut for open-door sightlines.
jambs = {'north jamb': (*wall[:5], door[2]), 'south jamb': (*wall[:2], door[5], *wall[3:]),
         'sill': (*wall[:4], H, wall[5]), 'lintel': (wall[0], door[4], *wall[2:])}
obstacles = {**scene, **shelves, **headers, **benches, **lifts, **jambs, **build}


def entry(a, b, bounds):
    """First box hit on the open segment, excluding target surface contact."""
    lo, hi = 0., 1.
    for i in range(3):
        delta = b[i]-a[i]
        if abs(delta) < 1e-10:
            if not bounds[i] <= a[i] <= bounds[i+3]:
                return None
            continue
        t, u = (bounds[j]-a[i] for j in (i, i+3))
        if delta < 0:
            t, u = u, t
        lo, hi = max(lo, t/delta), min(hi, u/delta)
        if hi < lo:
            return None
    if lo < 1-1e-7 and hi > 1e-7:
        return lo


def blocker(eye, target, boxes):
    return min(((t, k) for k, b in boxes.items()
                if (t := entry(eye, target, b)) is not None), default=(1, ''))[1]


def angles(eye, pt):
    x, y, z = sub(pt, eye)
    return degrees(atan2(z, x)), degrees(atan2(-y, hypot(x, z)))


targets = {a['title']: (a['cx'], .01, a['z1']) for a in hall['sections']}
for name, b in benches.items():
    targets[name] = (center(b)[0], b[4], center(b)[2])
targets.update({'Foot Bay': w['bays']['foot']['datum'], 'Walkway': (-6, .01, 3.4),
                'Robot origin': w['robot']['origin'], 'Bridge': (center(bridge)[0], bridge[1], center(bridge)[2])})


def aisle_depth(a, eye, boxes):
    # Cull once for the entire ray fan. Record separate intervals behind headers.
    fan = hull(eye, (a['cx'], .01, a['z0']), (a['cx'], .01, a['z1']))
    test = {k: b for k, b in boxes.items() if gap(fan, b) < 1e-6}
    spans, last = [], None
    for j in range(round(100*(a['z1']-a['z0']))+1):
        hit = blocker(eye, (a['cx'], .01, a['z1']-j/100), test)
        if hit != last:
            spans.append([j/100, j/100, hit])
            last = hit
        spans[-1][1] = j/100
    return spans


def view(h):
    dy = (0, h-H, 0)
    eye = add(RAIL_EYE, dy)
    boxes = {**obstacles, **{k: shift(b, dy) for k, b in {**balcony, **furniture}.items()}}
    return [aisle_depth(a, eye, boxes) for a in hall['sections']]


def union(*boxes):
    return hull(*(p for b in boxes for p in (b[:3], b[3:])))


def local_load(stop):
    return shift(stop['load_bounds'], sub(ZERO, stop['mast_at_bar']))


def sweep(key):
    """Yield (phase, element, box) for continuous segments, including endpoints."""
    route, task = routes[key], tasks[key]
    src, dst = route['source'], route['receiver']
    points = task['route_positions']
    assert dist(points[0], src['datum']) < .001 and dist(points[-1], dst['datum']) < .001
    offset = sub(dst['mast_at_bar'], dst['datum'])
    path = [src['mast_at_bar'], *route['carry_mast_at_bar']]
    path.extend(add(p, offset) for p in points[len(path):])
    rotating = key in ('left_arm', 'right_arm')
    if not rotating:
        for p, m in zip(points[1:], path[1:]):
            assert dist(add(p, offset), m) < .001, key
    load = union(local_load(src), local_load(dst))
    contacts = [sub(p, path[0]) for p in route['cable_contacts']+route['lifting_points']]
    anchors = task.get('spreader_points', contacts)
    dx = max(abs(p[0]) for p in anchors)+.14
    dz = max(abs(p[2]) for p in anchors)+.17
    spread = (-dx, -.09, -dz, dx, .09, dz)
    lines = union(spread, grow(hull(*contacts), .07))
    hook = box((0, .54, 0), (.64, .64, .64))
    deck_offset = route['deck_from_mast_at_bar']
    rider = shift((-.75, -.06, -.75, .75, 1.8, .75), deck_offset)
    hanger = grow(hull((0, .54, 0), add(deck_offset, route['post_from_deck'])), .06)
    rig = {'hook': hook, 'spreader': spread, 'rider': rider, 'hanger': hanger}
    if key in layout['crane']['ride']['routes']:
        live = layout['crane']['ride']['routes'][key]
        xyz = tuple(v*live['offset'] for v in live['side'])
        rig['live hip'] = shift((-.85, -.12, -.85, .85, 2, .85), add(xyz, (0, live['deck_y'], 0)))
        rig['live link'] = grow(hull(ZERO, xyz), .85)
    loaded = {**rig, 'lines': lines, 'load': load}
    for i, (a, b) in enumerate(zip(path, path[1:])):
        # The arms rotate around the shoulder, far east of the study.
        # Cover every orientation, including intermediate mast/deck positions.
        if rotating:
            yield 'route', 'arm system', grow(hull(points[i], points[i+1]), 10)
            continue
        # Split diagonal carries to keep X/Z correlation near the shin rack.
        n = 100 if abs(a[0]-b[0])>.01 and abs(a[2]-b[2])>.01 else 1
        for j in range(n):
            ends = [tuple(x+(y-x)*f for x, y in zip(a, b)) for f in (j/n, (j+1)/n)]
            for label, shape in loaded.items():
                yield 'route', label, union(*(shift(shape, p) for p in ends))
            mast = grow(hull(*ends), .03)
            yield 'route', 'mast cable', (*mast[:4], bridge[1], mast[5])
    # Vertical empty stops and travel lane (crane_route.gd). Include
    # the 0.55 stowed drop, even over the full spreader footprint.
    empty = {**rig, 'stowed': union(spread, shift(spread, (0, -.55, 0)))}
    stops = [route[k]['mast'] for k in ('boarding', 'get_off')]
    if key in layout['crane']['ride']['routes']:
        stops.append(sub(live['boarding'], add(xyz, (0, live['deck_y'], 0))))
    for p in [*stops, path[1], path[route['landing_capture']['waypoint']]]:
        x, y, z = p
        for label, shape in empty.items():
            yield 'empty', label, union(shift(shape, p), shift(shape, (x, max(y, 20.6), z)))
        yield 'empty', 'mast cable', (x-.03, y, z-.03, x+.03, bridge[1], z+.03)
    yield 'empty', 'high transfer', (WALL, 16, -9, 26, 25, 39)
    for name in ('pickup_capture', 'landing_capture'):
        cap = route[name]
        x, _, z = cap['mast_at_bar']
        radius = cap['radius']
        bounds = (max(x-radius, cap.get('x_min', -100)), cap['y'][0], z-radius,
                  min(x+radius, cap.get('x_max', 100)), cap['y'][1], min(z+radius, cap.get('z_max', 100)))
        for label, shape in (empty if name == 'pickup_capture' else loaded).items():
            yield 'capture', label, union(shift(shape, bounds[:3]), shift(shape, bounds[3:]))
        yield 'capture', 'mast cable', (*bounds[:4], bridge[1], bounds[5])


def crane_check():
    fixed = {'balcony': {**balcony, **furniture}, 'stair': stair, 'supports': supports,
             'door': {'sensor': sensor, 'pocket': pocket, 'annex': annex}}
    closest = {}
    # The bridge and trolley sweep the whole runway above these additions.
    overhead = (crane['runways'][0], min(bridge[1], scene['crane_trolley'][1]),
                crane['runway_span'][0], crane['runways'][1], 25, crane['runway_span'][1])
    for pieces in fixed.values():
        assert nearest(pieces, {'bridge': grow(overhead, MARGIN)})[0] > 0
    for key in tasks:
        for phase, label, b in sweep(key):
            padded = grow(b, MARGIN)
            for group, pieces in fixed.items():
                d, item, _ = nearest(pieces, {key: padded})
                for tag in (group, phase, label, key):
                    result = (d, key, label, item, phase, gap(pieces[item], b))
                    closest[tag] = min(closest.get(tag, result), result)
    return closest


def fmt(p):
    return ', '.join(f'{v:.2f}' for v in p)


def verdict(ok):
    return 'Pass' if ok else '**Fail**'


def clearance_rows():
    def select(*tokens):
        return {k: b for k, b in scene.items() if any(t in k for t in tokens)}
    groups = {
        f"All {len(scene)} other layout boxes": scene,
        'Collision solids only': {s['id']: scene[s['id']] for s in w['solids']
                                  if s['solid'] and s['id'] in scene},
        'Column + base at Z 1': {k: b for k, b in scene.items() if k.endswith('_-12.5_1')},
        'Column + base at Z 19': select('_-12.5_19'),
        'West runway': select('runway_-12.5'),
        'Foot Bay floor': {'bay': bay},
        'Foot stores and rig envelopes': {**stores, **fixtures},
        'Bench 1 including work spheres': {'top': benches['Workbench 1'], **{k: bench_work[k] for k in ['A', 'B', 'pod A', 'pod B']}},
        'Walkway to Y 2.10': {'walkway': walk},
        'Shelves and headers': {**shelves, **headers},
        'Rope drops ±1.50': ropes,
        'Lift shafts': lifts,
        'Access decks and hardware': select('8.4', '20.6', 'rear_inner', 'rear_outer'),
        'Spawn capsule box': {'spawn': box(add(SPAWN, (0, .85, 0)), (BODY, 1.7, BODY))},
    }
    rows = []
    for label, parts in groups.items():
        ds = [nearest(g, parts)[0] for g in (balcony, stair, furniture, supports)]
        rows.append(f"| {label} | " + ' | '.join(f'{d:.3f}' for d in ds) + f" | {verdict(min(ds)>0)} |")
    return '\n'.join(rows)


def sightlines():
    rows = []
    az, pitch = [], []
    depths = view(H)
    for i, (name, pt) in enumerate(targets.items()):
        yaw, down = angles(RAIL_EYE, pt)
        az.append(yaw)
        pitch.append(down)
        hit = blocker(RAIL_EYE, pt, obstacles)
        door_hit = blocker(DOOR_EYE, pt, obstacles)
        if door_hit.startswith('crane_column'):
            door_hit = 'Z 1 column'
        extra = '—'
        if i < len(depths):
            seen = [f'{a:.2f}–{b:.2f}' for a, b, k in depths[i] if not k]
            first = next((k for _, _, k in depths[i] if k), '')
            extra = ', '.join(seen)+' / '+first.replace('divider_', 'divider ')
            for _, b, k in depths[i]:
                if not k:
                    az.append(angles(RAIL_EYE, sub(pt, (0, 0, b)))[0])
        rows.append(f"| {name} | {yaw:+.1f}° | {down:+.1f}° | {verdict(not hit)+(' '+hit if hit else '')} | "
                    f"{verdict(not door_hit)+(' '+door_hit if door_hit else '')} | {extra} |")
    yaws = [angles(RAIL_EYE, t)[0] for t in targets.values()]
    return '\n'.join(rows), max(yaws)-min(yaws), max(az)-min(az), max(pitch)-min(pitch)


def work_check():
    template = hall['benches'][0]
    delta = sub(center(bench), center(benches[template['title']]))
    stations, pods, pads = [], [], []
    for s in template['stations']:
        p = add((s['x'], s['y'], s['z']), delta)
        stations.append(p)
        pads.append(box((p[0], bench[4]+.025, p[2]), (.50, .05, .32)))
        pods.append(shift(unit(s['pod'], s['pod']['top']), delta))
    rad = template['stations'][0]['radius']
    pair = dist(*stations)-2*rad
    walls = [(*annex[:3], annex[3], annex[4], annex[2]),
             (annex[0], annex[4], annex[2], *annex[3:])]
    spare = min(gap(box(p, ZERO), b)-rad for p in stations
                for b in [*walls, *pods, *pads, bench, rack, lectern, housing])
    worker = (-21, H+EYE, 2.45)
    reach = max(dist(worker, p)+rad for p in stations)
    controls = max(dist(worker, (x, b[4], z)) for b in pods
                   for x, z in product(b[::3], b[2::3]))
    bins = max(dist((-26, H+EYE, 4.3), (x, H+y, rack[2]))
               for x, levels in [(-26.4, hall['drawer_centres']), (-25.6, hall['shelves'])]
               for y in levels)
    lock_eye = (-16, H+EYE, 5.4)
    points = [(-14.58, H+1.48, 5.8), (-14.64, H+1.10, 5.1), (-14.78, H+.84, 5.65)]
    rays = [angles(lock_eye, p) for p in points]
    lock_dist = [dist(lock_eye, p) for p in points]
    # After seating, bound the projecting hub and ring for the lower controls.
    cog = box(points[0], (.20, .35, .35))
    clear = not blocker(lock_eye, points[0], {'case': housing}) and all(
        not blocker(lock_eye, p, {'case': housing, 'cog': cog}) for p in points[1:])
    yaw, down = [max(v)-min(v) for v in zip(*rays)]
    first = dist(add(START, (0, EYE, 0)), (-31.8, H+1.1, 1.85))
    pick = dist((SX, H+EYE, 4.3), (-13.52, book[4], 5.2))
    assert gap((-22.3, H, bench[5], -19.7, H+1.70, bench[5]+1.2), rack) > 0
    assert min(spare, pair)>0 and max(reach, controls, bins, pick, *lock_dist)<REACH
    assert clear and yaw < 90 and down < 75
    return f"""- **Pass · approach.** The booklet starts {first:.2f} away. Walk to X −33 on Z {Z} for a {dist((-33,H+EYE,Z),(-31.8,H+1.1,1.85)):.2f} pickup. The robot book is {pick:.2f} from X,Z ({SX}, 4.30). The door axis misses the table by {table[2]-Z:.3f}.
- **Pass · rack.** Face south at (−26, 4.30). Front Z {rack[2]:.2f}, drawer centres at +{fmt(hall['drawer_centres'])}, shelves +{fmt(hall['shelves'])} above H. Farthest front {bins:.2f} against {REACH}.
- **Pass · bench.** Keep Z 1.45–2.65 free. Face north at (−21, 2.45). Stand centres X {fmt([s[0] for s in stations])}, Y {stations[0][1]:.2f}, Z 1.05. Radius {rad} leaves {pair:.2f} between spheres and {spare:.2f} over pads. Farthest sphere surface {reach:.2f}, pod top {controls:.2f}.
- **Pass · lock.** Face east at (−16, 5.40). Shaft, pin and lever tips at {' / '.join('('+fmt(p)+')' for p in points)} are {fmt(lock_dist)} away. Clear rays span {yaw:.1f}° across and {down:.1f}° vertically, including the seated cog for the lower two."""


def walking():
    width = SW-2*RAIL
    # Check the whole rising corridor, including the landing and bottom flat.
    # Each stair box already reaches to guard height above the highest nosing.
    overhead = []
    for step in stair.values():
        for b in scene.values():
            if b[0] > step[3] or b[3] < step[0] or b[2] > step[5] or b[5] < step[2]:
                continue
            if b[4] > step[1]:
                overhead.append(b[1] - (step[4]-GUARD))
    headroom = min(overhead)
    duct = 15-.3
    toe_pad = (SX-SW/2, 0, TOE, SX+SW/2, 2.1, TOE+LAND)
    toe_gap = gap(toe_pad, scene['crane_base_-12.5_19'])
    pivot = -12.27
    assert nearest({'pad': toe_pad}, scene)[0] > 0
    # Horizontal hold through a full turn. At the uphill extreme
    # the sloping rail plane rises beyond the flat landing. Use normal distance.
    radii = [.175, hypot(.45, .35, .12)/2]
    slope = RISE/TREAD
    spare = [(EYE-GUARD-max(0, 1.1-LAND/2)*slope)/hypot(1, slope)-r for r in radii]
    side = pivot-(WALL+.08)-1.1-max(radii)
    body_gap = SX+width/2-pivot-BODY/2
    assert min(side, body_gap, width-1, 45-PITCH, min(duct-H, headroom)-2.1, toe_gap, *spare)>0
    return f"""**Pass · stair.** X {SX-SW/2:.2f}…{SX+SW/2:.2f}, {width:.2f} clear inside {RAIL} rails. Descend +Z. Both flights use {N} × {RISE:.2f} rise / {TREAD} going. Continuous hidden planes across the width run (Z,Y) ({HEAD}, {H}) → ({MID:.2f}, {H/2}) and ({LOW:.2f}, {H/2}) → ({TOE:.2f}, 0). Keep treads visual only, collision flush at all four joins. Pitch {PITCH:.1f}°, {45-PITCH:.1f}° below 45°. The {BODY} × 1.70 capsule has {width-BODY:.2f} spare across and {door[5]-door[2]-BODY:.2f} / {door[4]-H-1.7:.2f} spare across / up at the door.

**Pass · overhead.** At least {headroom:.2f} to fixed JSON steel, {duct-H:.2f} under the west duct after recessing the tray, against 2.10 required. The mid flat and floor runout are {width:.2f} × {LAND:.2f}. The latter ends at Z {TOE+LAND:.2f}, {toe_gap:.2f} before the column base. Keep the underside of the low flight closed to floor traffic.

**Pass · turns.** Stand toward the east rail at X {pivot} at Z {Z}, {MID+LAND/2:.2f} or {TOE+LAND/2:.2f}. Turn level over the rails. At 1.10 forward, spheres of radius {radii[0]:.3f}, {radii[1]:.3f} (cog, book diagonal) clear even the rising guard by {fmt(spare)} measured normal to slope. A full spin leaves {side:.2f} to the wall lining and {body_gap:.2f} from capsule to rail. From the centreline turn through east only. While walking the centreline the book clears the table by {SX-table[3]-max(radii):.2f} laterally. In play the cog stays in the lock and the manual becomes owned. Leave the stair walkable both ways after locking so a missed book remains reachable. No large cargo route assumed."""


def report():
    rays, span, full, vertical = sightlines()
    cc = crane_check()
    assert all(cc[k][0] > 0 for k in tasks)
    assert cc['capture'][1:3] == ('foot', 'rider') and cc['load'][1] == 'shin'
    assert nearest(build, scene)[0] > 0
    assert all(not blocker(RAIL_EYE, t, obstacles) for t in targets.values())
    assert sum(bool(blocker(DOOR_EYE, t, obstacles)) for t in targets.values()) == 5
    # Capsule fits between the rails at the eye station, and past the table.
    assert min(EDGE-RAIL_EYE[0], RAIL_EYE[2]-NORTH)-.025 > BODY/2
    assert SX-table[3] > BODY/2 and table[2] > door[5]
    assert pocket[4] < wall[4] and housing[2] > door[5]
    tray = (WALL, 4.55, -9, WALL+.35, 4.65, 39)
    assert nearest(stair, {'tray': tray})[0] == nearest(supports, {'tray': tray})[0] == 0
    def gaps(*names):
        return ' / '.join(f'{cc[k][0]:.3f}' for k in names)

    def first_two(height):
        spans = view(height)
        return ' / '.join(f'{s[0][1] if not s[0][2] else 0:.2f}' for s in spans[:2])

    return f"""# Orientation room · spatial study

**Use H = {H} m.** Step out to the north-east corner and pan from the parts hall to Foot Bay. All eleven targets have clear rays there. Five are hidden at the threshold.

[Plan and sections](spatial-study.svg) · [Design](../orientation-room-plan.md) · [Crane envelopes](../crane-hook-ride/routes.json) · Regenerate both files with `python3 design/game/orientation-room/study.py`. World metres, X east, Y up, Z south. Pairs are X,Z unless marked.

## From the booklet to the stair

- Clear box 22 × 6 × 4.50, X {annex[0]:.2f}…{END:.2f}, Z {annex[2]:.2f}…{annex[5]:.2f}. Start ({fmt(START)}) looking east. Lectern (−31.80, 1.85), top +1.10. North-facing drawer then shelf at (−26, 5.90), each 0.80 × 0.60 × 2.10. South-facing bench (−21, 1.05), 2.60 × 0.80, top +0.80. Lock case X −14.48…−14.15, Z 4.75…6.10, +0.65…1.95 above H.
- **Pass · bulkhead.** Cut collision and cladding X {END:.2f}…{WALL:.2f}, Z {door[2]:.2f}…{door[5]:.2f}, Y {H}…{door[4]:.2f}. Lift a 0.16 leaf within the 0.30 wall another 3.50 to Y {pocket[4]:.2f}. Reserve that pocket above the lintel. Keep the sill flush. Test the full capsule against X {sensor[0]:.2f}…{sensor[3]:.2f} over the same Y,Z. Close only on the deck with centre X > {sensor[3]+BODY/2:.2f}. Recheck through descent and reopen on re-entry.
- Deck X {WALL:.2f}…{EDGE}, Z {NORTH}…{SOUTH:.2f}, depth {EDGE-WALL:.2f}. Continue to Z {HEAD} only west of X {apron[3]}. Keep 1.10 guards continuous except at the stair and wall. Put the 0.55 × 0.65 × 0.90 table at (−13.52, 5.20) against the wall. Wall brackets at Z 1.70 and 4.75 reach down 1.00. Put 0.14 square posts under the mid landing at X −13.56 and −11.94, Z 10.20 and 11.96.

## View

Eyes at rail ({fmt(RAIL_EYE)}) and open door ({fmt(DOOR_EYE)}). Rail yaw from east toward south, positive depression down. Test floor centres at Z −4.05 and every centimetre into the 4.20 aisles, bench top centres, Foot datum (−7, 1.20, 8), spawn floor, (13, 1.40, 26) and parked bridge underside ({fmt(targets['Bridge'])}).

| Target | Yaw | Down | Rail | Door | Visible depth / first obstruction |
|---|---:|---:|---|---|---|
{rays}

**Fail · one 90° view.** Bearings span {span:.1f}° ({full:.1f}° including visible depths). Pitch spans {vertical:.1f}°. Pan and tilt. Rays use layout boxes in world space, lift shafts, 2.10 shelves, headers, bench tops, deck, 50 mm rail tubes and posts. Neither access level, lift nor gantry cuts the rail rays. Use the JSON rest poses, with no moving loads or finished robot. Point visibility cannot establish recognition.

**Height trade.** Unbroken Foot / Hip & legs depth is {first_two(4.5)} at H 4.50, {first_two(H)} at {H}, {first_two(8.4)} at 8.40. Raising the eye by {H-4.5:.2f} gains 0.47 over Fasteners in Hip & legs and loses 0.47 behind the Foot header. At 8.40 the rail interrupts the view, though the backs reappear beyond the headers. At equal pitch plus one landing the stair would end at Z {HEAD+8.4*TREAD/RISE+LAND:.2f}, crossing the Z 19 column. At {H} the stair ends alongside Foot Bay.

## Minimum gaps

**Pass.** Shortest 3D box separations, including rails, book and bracket envelopes. Exclude floor and west wall at intentional 0.00 contacts. Include markings in the first row, both possible foot rig positions and deployed rope drops. Foot Bay is a floor rectangle. Walkway Z {walk[2]}…{walk[5]} keeps its full width under the brackets. Spawn (−6, 3.40) stays put.

| Existing geometry | Balcony | Stair | Table | Supports | Check |
|---|---:|---:|---:|---:|---|
{clearance_rows()}

**Pass · {len(tasks)} crane tasks.** Closest is the left foot rider against the balcony return at pickup capture, {cc['capture'][5]:.3f} raw, {cc['capture'][0]:.3f} after expanding moving faces by {MARGIN}. Padded gaps to balcony / stair / supports / door including pocket are {gaps('balcony','stair','supports','door')}. Aligned travel minimum {gaps('route')}, empty stops and lane {gaps('empty')}. Hook / mast cable / spreader / lower lines / load minima {gaps('hook','mast cable','spreader','lines','load')}. The closest load is the shin.

Sweep the layout waypoints with the ride study's mast offsets, endpoint load boxes, rig anchors, suspended deck and hanger. Bound rotating arms within 10 m of the shoulder. Include capture rectangles, live hip offset, vertical boarding and exit stops and the high empty lane. These are conservative geometric bounds. Arbitrary steering, sway and runtime motion guards remain outside this check.

## Walking and work

{walking()}

{work_check()}

## Open questions

Approve the {H} m layout with a panning view from the corner? Book pickup and sightline readability remain player checks.

## Discrepancies

- The door faces east across the hall. The deck masks the near floor at the threshold. A single 90° frame cannot match the concept panorama.
- The suggested wall strip is only {(-12.7-WALL):.2f} inside the shell. Between columns the stair can extend to X {SX+SW/2:.2f} and still clear Foot Bay. A raised leaf also needs {pocket[4]-annex[4]:.2f} above the room ceiling inside the wall.
- **Fail if unchanged.** The decorative [west tray](../../../game/workshop/scripts/hangar_dressing.gd) at Y 4.55–4.65 projects 0.35 through the brackets and upper flight. Recess it flush over Z 1.45–16.00. The study assumes both cuts. Geometry only, with no game changes or rendered review.
"""


def drawing():
    ink, muted, teal, gold = '#15364a', '#506c7c', '#00786d', '#d6931e'
    blue, violet, red, pale = '#256aa1', '#895594', '#b64b2c', '#e1edee'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 1900" width="1440" height="1900" role="img" aria-labelledby="title desc">',
           '<title id="title">Orientation room · west wall study</title>',
           '<desc id="desc">East from the annex to the rail. The stair descends south beside Foot Bay. Sections show the rising door and both ramps.</desc>',
           '<style>text{font-family:system-ui,Helvetica,Arial,sans-serif}</style>',
           '<defs><clipPath id="plan"><rect x="80" y="160" width="1280" height="1120"/></clipPath></defs>']
    emit = out.append

    def rect(x, y, dx, dy, fill, stroke='none', sw=1, extra=''):
        emit(f'<rect x="{x:.2f}" y="{y:.2f}" width="{dx:.2f}" height="{dy:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def line(pts, color=ink, width=1, dash=''):
        ps = ' '.join(f'{x:.2f},{y:.2f}' for x, y in pts)
        emit(f'<polyline points="{ps}" fill="none" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash or "none"}" stroke-linejoin="round"/>')

    def label(x, y, s, size=16, c=ink, anchor='start', weight=550):
        emit(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-weight="{weight}" fill="{c}" text-anchor="{anchor}">{escape(str(s))}</text>')

    def dot(x, y, r, color, stroke='white'):
        emit(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{color}" stroke="{stroke}" stroke-width="1.5"/>')

    def plan(x, z):
        return 1360+x*32, 480+z*32

    def footprint(b, color, stroke=ink, sw=1, extra=''):
        rect(*plan(b[0], b[2]), 32*(b[3]-b[0]), 32*(b[5]-b[2]), color, stroke, sw, extra)

    def trace(points, *style):
        line([plan(*p) for p in points], *style)

    rect(0, 0, 1440, 1900, '#f7faf9')
    label(80, 47, 'WORKSHOP    /    ORIENTATION                                    01    SPATIAL STUDY', 16, teal, weight=750)
    label(78, 103, 'From the annex to Foot Bay', 42, weight=740)
    label(1360, 96, f'Floor +{H:.2f} m    ·    East → +X    ·    South ↓ +Z', 20, muted, 'end')
    rect(80, 160, 1280, 1120, 'white', '#b6cbd1')
    for x in range(-40, 1, 5):
        u, _ = plan(x, 0)
        line([(u, 160), (u, 1280)], pale)
        label(u, 147, x, 14, muted, 'middle')
    for z in range(-10, 26, 5):
        _, v = plan(0, z)
        line([(80, v), (1360, v)], pale)
        label(65, v+5, z, 14, muted, 'end')
    emit('<g clip-path="url(#plan)">')
    footprint(walk, '#e3eff1', 'none')
    footprint(bay, '#fff7e8', gold, 2)
    footprint(scene['wall_z-9'], muted)
    for key in ('north jamb', 'south jamb'):
        footprint(jambs[key], muted)
    for b in shelves.values():
        footprint(b, '#9bb1bc', muted)
    for a, spans in zip(hall['sections'], view(H)):
        x, z = a['cx'], a['z1']
        if x > 0:
            continue
        trace([(x, z), (x, z-spans[0][1])], teal, 5)
        label(*plan(x, z-2.45 if a['n']>1 else z-3.55), a['title'], 13, ink, 'middle')
    for i, b in enumerate(benches.values(), 1):
        footprint(b, '#f9c590', red, 2)
        label(*plan(center(b)[0], -.6), f'Bench {i}', 14, ink, 'middle')
    for k, b in fixtures.items():
        footprint(b, 'none', muted, 1, 'stroke-dasharray="4 5"')
    for b in stores.values():
        footprint(b, muted)
    for k, b in scene.items():
        if k.startswith('crane_base_-'):
            footprint(b, '#cedbe0')
        if k.startswith('crane_column_-'):
            footprint(b, ink)
    trace([(-12.5, -8), (-12.5, 25)], muted, 1.5, '8 5')
    # Show the outer edges of the nearest padded sweeps, projected to XZ.
    for key in ('chest_store', 'right_foot', 'foot', 'shin', 'fork'):
        emit(f'<g><title>{key} · moving envelopes +0.15</title>')
        for phase, part, b in sweep(key):
            if b[0] > 0 or b[2] > 25:
                continue
            if phase=='route' and part in ('load', 'hook') and key in ('foot','right_foot','shin','chest_store'):
                # Omit internal seams of the subdivided diagonal carry.
                if key=='shin' and b[3]>-9.6:
                    continue
                color = blue if part=='hook' else violet
                footprint(grow(b, MARGIN), color, color, 1.2, 'fill-opacity=".09"')
            if part=='rider' and phase=='capture' and key in ('foot','shin','fork'):
                footprint(grow(b, MARGIN), red, red, 1.6, 'fill-opacity=".07" stroke-dasharray="6 3"')
        emit('</g>')
    for key in ('foot', 'right_foot', 'shin'):
        src = routes[key]['source']['mast_at_bar']
        trace([(v[0], v[2]) for v in [src]+routes[key]['carry_mast_at_bar']], blue, 2, '5 3')
        dot(*plan(src[0], src[2]), 4, blue)
    footprint(annex, '#f1faf7', teal, 3)
    footprint(lectern, muted)
    footprint(rack, '#a8bdc7')
    trace([(-26, rack[2]), (-26, rack[5])], ink, 2)
    footprint(bench, '#fac38d', red, 2)
    for x in [-21.65, -20.35]:
        dot(*plan(x, 1.05), .55*32, 'none', blue)
    footprint(housing, gold)
    footprint(deck, '#b9e5de', teal, 2)
    footprint(apron, '#b9e5de', teal, 2)
    for ends in edges:
        trace(ends, gold, 3)
    footprint(sensor, 'none', red, 2, 'stroke-dasharray="4 3"')
    footprint(table, 'white')
    footprint(book, ink)
    for b in stair.values():
        footprint(b, '#d5f1ea', teal)
    for k, b in supports.items():
        if k.startswith('post'):
            footprint(b, ink)
    for x in (SX-SW/2, SX+SW/2):
        trace([(x, HEAD), (x, TOE)], gold, 3)
    trace([(START[0], Z), (SX, Z), (SX, TOE+.85)], teal, 2, '7 5')
    trace([(SX-.23, TOE+.55), (SX, TOE+.85), (SX+.23, TOE+.55)], teal, 3)
    dot(*plan(START[0], Z), 7, teal)
    trace([(-34.1, Z-.18), (-33.8, Z), (-34.1, Z+.18)], teal, 3)
    for name in ['Foot', 'Foot Bay', 'Robot origin']:
        pt = targets[name]
        trace([(RAIL_EYE[0], RAIL_EYE[2]), (pt[0], pt[2])], teal, 1.5, '3 4')
    dot(*plan(RAIL_EYE[0], RAIL_EYE[2]), 6, teal)
    dot(*plan(SPAWN[0], SPAWN[2]), 6, ink)
    emit('</g>')
    label(116, 205, 'A     PLAN     /     WEST STRIP', 17, teal, weight=750)
    label(116, 243, 'The door faces east. Turn right for the stair.', 24)
    label(116, 277, 'All eleven targets span 128° from the corner.', 17, muted)
    for i, (color, txt) in enumerate([(teal, 'Sightlines'), (blue, 'Hook'), (violet, 'Load'), (red, 'Rider capture')]):
        x = 116+i*163
        line([(x, 327), (x+28, 327)], color, 4, '5 3' if i==3 else '')
        label(x+37, 332, txt, 15)
    label(116, 365, 'Selected crane sweeps in plan   ·   0.15 m included   ·   Shin shown at pickup', 15, muted)
    for i in range(5):
        rect(116+i*32, 401, 32, 7, ink if i%2==0 else 'white', ink)
    label(286, 410, '5 m', 14)
    label(551, 451, '22.00 m clear', 15, teal, 'middle')
    line([(204, 478), (204, 462), (907, 462), (907, 478)], teal)
    for x, y, txt in [(252, 622, 'Start'), (342, 521, 'Lectern'), (528, 642, 'Drawers + shelves'),
                      (688, 565, 'Bench'), (843, 623, 'Lock'), (858, 558, 'Door'),
                      (1122, 542, 'Walkway'), (1215, 595, 'Spawn'), (1287, 793, 'Foot Bay'),
                      (1287, 931, 'Chest transit'), (1290, 1170, 'Shin pickup')]:
        label(x, y, txt, 15, ink, 'middle', 650)
    for y, text, end in [(304, 'Z −7 column', (960, 256)), (399, 'Z 1 column', (960, 512)), (706, 'Robot manual', (928, 647)),
                         (756, '1.64 clear', (952, 756)), (835, 'Mid landing', (952, 835)),
                         (986, 'Z 15.86', (952, 987)), (1088, 'Z 19 column', (961, 1088))]:
        label(866, y+5, text, 14, muted, 'end')
        line([(875, y), (890, y), end], muted)
    label(1023, 517, 'Rail eye', 14, teal)
    label(1325, 675, 'Foot', 14, blue, 'end')
    label(1325, 842, 'Right foot', 14, blue, 'end')
    label(1310, 1030, 'To gantry ↘', 14, teal, 'end')
    label(1067, 773, 'Pickup', 13, red, 'middle')
    label(821, 1175, 'Rider zone', 14, red, 'middle')
    line([(865, 1170), (934, 1160)], red)
    label(1048, 1260, 'Structural stock', 14, muted)
    label(1180, 196, 'Parts hall   ·   west aisles', 15, ink, 'middle')


    # Cross-section within empty plan space west of the shell.
    rect(107, 738, 623, 514, '#f7faf9', '#c8dcdf')
    label(130, 772, 'B     DOOR     /     Z 3.20    ·    LOOK NORTH', 16, teal, weight=750)
    label(130, 799, 'Open leaf in blue   ·   Dashed sensor   ·   Bracket projected', 15, muted)
    scale = 29
    def door_pt(x, y):
        return 445+(x-WEST)*scale, 1202-y*scale

    def section(b, color, stroke=ink, extra=''):
        rect(*door_pt(b[0], b[4]), (b[3]-b[0])*scale, (b[4]-b[1])*scale, color, stroke, 1, extra)

    def cut(pts, *style):
        line([door_pt(x, y) for x, y in pts], *style)

    cut([(WEST, 0), (-5.4, 0)], ink, 3)
    cut([(-24.4, H), (EDGE, H)], teal, 6)
    cut([(-24.4, annex[4]), (END, annex[4])], muted, 4)
    cut([(WEST, 0), (WEST, H)], muted, 8)
    cut([(WEST, door[4]), (WEST, 13)], muted, 9)
    section(pocket, blue)
    section(sensor, 'none', red, 'stroke-dasharray="4 3"')
    for dy in [.55, GUARD]:
        cut([(EDGE, H), (EDGE, H+dy)], gold, 3)
        dot(*door_pt(EDGE, H+dy), 3, gold, gold)
    cut([(WALL, H-1), (-11.45, H-.2), (WALL, H-.2)], muted, 3)
    section(box((-15.8, H+.85, Z), (.52, 1.70, .52)), '#cce3df', teal)
    dot(*door_pt(-15.8, H+EYE), 3, teal)
    cut([(-15.8, H+EYE), (-7, H+EYE)], teal, 1.4, '6 4')
    label(135, 902, 'Ceiling 9.54', 15)
    label(135, 986, 'Annex', 18)
    label(135, 1018, '4.50 clear', 15, muted)
    label(135, 1087, f'H  +{H}', 17, teal)
    label(461, 857, 'Pocket top 12.04', 15, blue)
    label(461, 946, 'Lintel 8.54', 15)
    label(461, 974, '3.50 lift', 14, red)
    label(550, 1044, '1.10 rail', 14)
    label(536, 1102, '2.90 deck', 15, teal)
    label(520, 1177, 'Walkway below', 15, muted)
    label(445, 1229, 'X −14', 14, muted, 'middle')
    label(692, 1229, 'Y 0', 14, muted, 'end')

    label(80, 1331, 'C     STAIR     /     X −12.75    ·    LOOK EAST', 17, teal, weight=750)
    label(80, 1377, 'Two straight flights down the wall', 31, weight=720)
    label(1360, 1374, '14 × 0.18 / 0.27 each    ·    33.7° collision plane', 18, muted, 'end')
    def side(z, y):
        return 105+60*z, 1805-60*y

    def profile(pts, *style):
        line([side(z, y) for z, y in pts], *style)

    for h in (0, H/2, H):
        profile([(0, h), (20.5, h)], pale if h else ink, 1 if h else 3)
        label(88, side(0, h)[1]+5, f'{h:.2f}', 15, muted, 'end')
    for z in (1, 19):
        b = scene[f'crane_column_-12.5_{z}']
        rect(*side(b[2], 6.45), 60*(b[5]-b[2]), 6.45*60, '#cedbe0', muted)
        rect(*side(z-.4, .24), 48, .24*60, muted)
        label(side(z, 0)[0], 1840, f'Z {z}', 14, muted, 'middle')
    for a, b, h in [(NORTH, HEAD, H), (MID, LOW, H/2)]:
        rect(*side(a, h), (b-a)*60, 12, teal)
    # Project book, near guard, brackets and columns onto the flight centre section.
    rect(*side(table[2], table[4]), (table[5]-table[2])*60, .9*60, '#dbe7e8', ink)
    rect(*side(book[2], book[4]), (book[5]-book[2])*60, .12*60, ink)
    for z in [1.7, 4.75]:
        profile([(z, H-.2), (z, H-1)], muted, 6)
    for z in [MID+.12, LOW-.12]:
        profile([(z, H/2-.2), (z, 0)], muted, 8)
    for z, y in flights:
        for i in range(N):
            a, h = z+i*TREAD, y-i*RISE
            profile([(a, h), (a+TREAD, h)], ink, 3)
        profile([(z, y), (z+RUN, y-H/2)], red, 3, '7 3')
    guard = [(HEAD, H), (MID, H/2), (LOW, H/2), (TOE, 0)]
    for dy in [.55, GUARD]:
        profile([(z, h+dy) for z, h in guard], gold, 3)
    for z, h in guard+[(a+RUN/2, b-H/4) for a, b in flights]:
        profile([(z, h), (z, h+GUARD)], gold, 3)
    for z in (HEAD, MID, LOW, TOE, TOE+LAND):
        profile([(z, 0), (z, -.15)], ink, 1.5)
        label(side(z, 0)[0], 1840, f'{z:.2f}', 15, ink, 'middle')
    label(223, 1459, 'Door behind', 16, muted)
    profile([(NORTH, 4.60), (16, 4.60)], red, 1.3, '3 5')
    label(903, 1521, 'Recess west tray', 14, red)
    label(245, 1562, 'Balcony', 16, teal)
    label(767, 1559, '2.00 landing', 16, teal, 'middle')
    line([(850, 1460), (899, 1460)], red, 3, '7 3')
    label(913, 1465, 'Hidden ramp', 16, red)
    line([(850, 1491), (899, 1491)], ink, 3)
    label(913, 1496, 'Open treads', 16)
    label(1116, 1753, '2.00', 17, teal, 'middle')
    label(1116, 1775, 'Runout', 15, muted, 'middle')
    label(80, 1880, 'Sections use equal scales on both axes. Supports, table, guards and crane columns shown in projection.', 15, muted)
    label(1360, 1880, '+Z →', 16, teal, 'end')
    emit('</svg>')
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    md, svg = report(), drawing()
    (HERE / 'spatial-study.md').write_text(md, encoding='utf-8')
    (HERE / 'spatial-study.svg').write_text(svg, encoding='utf-8')

