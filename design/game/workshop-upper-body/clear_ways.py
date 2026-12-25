"""How wide the ways past the core's waiting rack are, and how far the hall's parts are carried.

python3 clear_ways.py [old-layout.json]   Exits 1 if a way is too narrow.
The floor is a 5 cm grid of everything standing on it (workshop_zones.units). A way's width is
the widest round thing that gets through; a walk is the shortest one for the 0.52 m player.
"""
import heapq
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'game/workshop/tools'))
import workshop_zones as zones

ASSETS = ROOT/'game/workshop/assets'
NEW = json.loads((ASSETS/'workshop-layout.json').read_text())
HIP = json.loads((ASSETS/'hip-workshop.json').read_text())
CELL, X0, Z0, NX, NZ = .05, -13.85, -22.2, 794, 900
PLAYER = .26
# The parts trolley: 1.30 x 0.70, turned on the spot in 1.48 (its diagonal); pushed straight in 0.70.
TROLLEY_TURNS = 1.48
SPOTS = {'home': (8.15, -.55), 'benches': (20.6, 7.2), 'rig': (6.6, 16.08)}


def floor(layout, without=()):
    """Distance in metres from every grid square to the nearest thing standing, up to 2 m."""
    near = [9.]*(NX*NZ)
    rects = [q for u in zones.units(layout, HIP).values() if u.id not in without+('leg_rig_parked',) for q in u.rects]
    x0, x1, z0, z1 = zones.INTERIOR
    halls = [(r['x0'], r['x1'], r['z0'], r['z1']) for r in layout['workshop']['parts_hall']['deep']]
    heap = []
    for i in range(NX):
        x = X0+(i+.5)*CELL
        for k in range(NZ):
            z = Z0+(k+.5)*CELL
            inside = x0 <= x <= x1 and z0 <= z <= z1 or any(a <= x <= b and c <= z <= d+.3 for a, b, c, d in halls)
            if not inside:
                near[i*NZ+k] = 0.
                heap.append((0., i, k))
    for a, b, c, d in rects:
        for i in range(max(0, int((a-X0-2)/CELL)), min(NX, int((b-X0+2)/CELL)+1)):
            x = X0+(i+.5)*CELL
            dx = max(a-x, 0, x-b)
            for k in range(max(0, int((c-Z0-2)/CELL)), min(NZ, int((d-Z0+2)/CELL)+1)):
                z = Z0+(k+.5)*CELL
                v = math.hypot(dx, max(c-z, 0, z-d))
                if v < near[i*NZ+k]:
                    near[i*NZ+k] = v
    # Outside walls: spread their distance in.
    heapq.heapify(heap)
    while heap:
        v, i, k = heapq.heappop(heap)
        if v > near[i*NZ+k] or v > 1.5:
            continue
        for di in (-1, 0, 1):
            for dk in (-1, 0, 1):
                a, b = i+di, k+dk
                w = v+CELL*math.hypot(di, dk)
                if 0 <= a < NX and 0 <= b < NZ and w < near[a*NZ+b]:
                    near[a*NZ+b] = w
                    heapq.heappush(heap, (w, a, b))
    return near


def cell(at):
    return int((at[0]-X0)/CELL), int((at[1]-Z0)/CELL)


def widest(near, start, end):
    """The widest way between two points: (its narrowest width, where that is)."""
    s, e = cell(start), cell(end)
    best, heap = {s: near[s[0]*NZ+s[1]]}, [(-near[s[0]*NZ+s[1]], s, s)]
    while heap:
        v, at, tight = heapq.heappop(heap)
        if at == e:
            return round(-2*v, 2), tuple(round(o+(t+.5)*CELL, 2) for o, t in zip((X0, Z0), tight))
        for di, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            to = at[0]+di, at[1]+dk
            if 0 <= to[0] < NX and 0 <= to[1] < NZ:
                here = near[to[0]*NZ+to[1]]
                w = min(-v, here)
                if w > best.get(to, 0):
                    best[to] = w
                    heapq.heappush(heap, (-w, to, to if here < -v else tight))
    return 0., None


def walks(near, start, room=PLAYER):
    """Shortest walk in metres from a point to every square."""
    s = cell(start)
    far, heap = {s: 0.}, [(0., s)]
    while heap:
        v, at = heapq.heappop(heap)
        if v > far[at]:
            continue
        for di, dk in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), (1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)):
            to = at[0]+di, at[1]+dk
            if 0 <= to[0] < NX and 0 <= to[1] < NZ and near[to[0]*NZ+to[1]] >= room:
                w = v+CELL*math.hypot(di, dk)
                if w < far.get(to, 1e9):
                    far[to] = w
                    heapq.heappush(heap, (w, to))
    return far


def pickups(layout):
    """{part number: where the player stands to take it}, 0.75 in front of its shelf or drawer."""
    hall, out = layout['workshop']['parts_hall'], {}
    for c in hall['columns']+hall['end_bays']:
        x, z = (c['x0']+c['x1'])/2, (c['z0']+c['z1'])/2
        step = {'east': (1.05, 0), 'west': (-1.05, 0), 'south': (0, 1.05), 'north': (0, -1.05)}[c['facing']]
        out.update({f: (x+step[0], z+step[1]) for f in c['families'] if f})
    bank = hall['fasteners']
    out.update({d['family']: ((bank['x0']+bank['x1'])/2+d['x'], bank['z1']+.75) for d in bank['drawers'] if d['family']})
    return out


def main():
    bad = []
    new, bare = floor(NEW), floor(NEW, ('core_rack',))
    ends = {**SPOTS, 'bench front': (19.3, 6.3), 'core rig': (3.25, 10.6), 'hall front': (8.15, .3)}
    for a, b, need in (('bench front', 'core rig', 0), ('hall front', 'benches', TROLLEY_TURNS), ('hall front', 'rig', TROLLEY_TURNS), ('benches', 'rig', TROLLEY_TURNS)):
        (with_rack, at), (without, _) = widest(new, ends[a], ends[b]), widest(bare, ends[a], ends[b])
        # The walk keeps an aisle's 2.85 or what it had; the trolley can turn anywhere on its way.
        good = with_rack >= need if need else with_rack >= min(2.85, without)-.001
        print('ok' if good else 'NO', f'{a} to {b}: {with_rack} m wide at its narrowest, at {at}; {without} without the rack')
        bad += [] if good else [(a, b)]
    x, z = NEW['workshop']['core_rack']['position'][0], NEW['workshop']['core_rack']['position'][2]
    others = [(u.id, q) for u in zones.units(NEW, HIP).values() if u.id != 'core_rack' for q in u.rects if q[2] < z+1.8 and q[3] > z-1.8]
    for name, found in (('east', [(q[0]-x-.325, i) for i, q in others if q[0] > x]), ('west', [(x-.325-q[1], i) for i, q in others if q[1] < x])):
        print('beside the rack, %s: %.2f m to the %s' % (name, *min(found)))
    for name, spot in SPOTS.items():
        i, k = cell(spot)
        print(f'trolley {name} {spot}: {min(new[i*NZ+k], 2):.2f} m or more from its middle to the nearest thing')
    if len(sys.argv) > 1:
        old = json.loads(Path(sys.argv[1]).read_text())
        was, now = pickups(old), pickups(NEW)
        moved = [f for f in was if was[f] != now.get(f)]
        spots = {'Foot cradle': (12.6, 2.3), 'bench 2': (19.3, 5.2), 'leg rig': (10.6, 14.4), 'module rig': (3.25, 10.6)}
        before = floor(old)
        print(len(was), 'numbers before,', len(moved), 'moved:', ' '.join(moved))
        for name, spot in spots.items():
            a, b = walks(before, spot), walks(new, spot)
            rows = [(f, a.get(cell(was[f])), b.get(cell(now[f]))) for f in was]
            assert all(u and v for _, u, v in rows), [r for r in rows if not (r[1] and r[2])][:4]
            worst = max(rows, key=lambda r: r[2]-r[1])
            kept = max((r for r in rows if r[0] not in moved), key=lambda r: r[2]-r[1])
            print(f'{name}: there and back, mean {2*sum(r[1] for r in rows)/len(rows):.1f} -> {2*sum(r[2] for r in rows)/len(rows):.1f},'
                  f' longest {2*max(r[1] for r in rows):.1f} -> {2*max(r[2] for r in rows):.1f};'
                  f' most added {2*(worst[2]-worst[1]):.1f} ({worst[0]}), to a part that did not move {2*(kept[2]-kept[1]):.1f}')
            core = {f: 2*b[cell(at)] for f, at in now.items() if f.startswith('PC-')}
            far = max(core, key=core.get)
            print(f'  core parts from {name}: mean {sum(core.values())/len(core):.1f}, longest {core[far]:.1f} ({far})')
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
