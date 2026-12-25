"""Measure the finished power core models: every part number's tightest box, in millimetres.

python3 measure_core.py writes core-sizes.json, which plan.py and core_slice.py read;
--check only compares. Standard library. The files are Y-up, so the core's axis is Z here.
"""
import json
import math
import struct
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[2]/'models/power-core/output'
OUT = HERE/'core-sizes.json'
sys.path.insert(0, str(HERE.parents[2]/'game/workshop/tools'))
from part_numbers import PART_NUMBERS  # noqa: E402  the screws' models keep their working names


def quaternion(q, v):
    x, y, z, w = q
    a, b, c = v
    t = 2*(y*c-z*b), 2*(z*a-x*c), 2*(x*b-y*a)
    return (a+w*t[0]+y*t[2]-z*t[1], b+w*t[1]+z*t[0]-x*t[2], c+w*t[2]+x*t[1]-y*t[0])


def points(path):
    """Each node's part number, its points in its own frame and its points where it is fitted."""
    data = path.read_bytes()
    n = struct.unpack('<I', data[12:16])[0]
    gltf, blob = json.loads(data[20:20+n]), data[28+n:]
    nodes = gltf['nodes']
    parent = {c: i for i, node in enumerate(nodes) for c in node.get('children', [])}

    def place(i, vs):
        node = nodes[i]
        q, s, t = node.get('rotation', (0, 0, 0, 1)), node.get('scale', (1, 1, 1)), node.get('translation', (0, 0, 0))
        assert 'matrix' not in node
        vs = [tuple(a+b for a, b in zip(quaternion(q, (v[0]*s[0], v[1]*s[1], v[2]*s[2])), t)) for v in vs]
        return place(parent[i], vs) if i in parent else vs

    for i, node in enumerate(nodes):
        if 'mesh' not in node:
            continue
        j = i
        while 'part_id' not in nodes[j].get('extras', {}):
            j = parent[j]
        vs = set()
        for primitive in gltf['meshes'][node['mesh']]['primitives']:
            a = gltf['accessors'][primitive['attributes']['POSITION']]
            view = gltf['bufferViews'][a['bufferView']]
            assert a['componentType'] == 5126 and 'extensions' not in primitive
            start, step = view.get('byteOffset', 0)+a.get('byteOffset', 0), view.get('byteStride', 12)
            vs.update(struct.unpack_from('<3f', blob, start+k*step) for k in range(a['count']))
        extras = nodes[j]['extras']
        yield PART_NUMBERS.get(extras['part_id'], extras['part_id']), nodes[j]['name'], sorted(vs), place(i, sorted(vs))


def tightest(own, fitted):
    """The smallest box, in the part's own frame or turned about any of the core's three axes."""
    def box(vs):
        return tuple(max(c)-min(c) for c in zip(*vs))
    found = [box(own)]
    for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        flat = hull([(v[a], v[b]) for v in fitted])
        deep = max(v[c] for v in fitted)-min(v[c] for v in fitted)
        for step in range(180):
            u, w = math.cos(math.radians(step/2)), math.sin(math.radians(step/2))
            across, up = [x*u+y*w for x, y in flat], [y*u-x*w for x, y in flat]
            found.append((max(across)-min(across), max(up)-min(up), deep))
    return sorted(min(found, key=math.prod), reverse=True)


def hull(ps):
    ps = sorted(set(ps))
    if len(ps) < 3:
        return ps
    def half(row):
        out = []
        for p in row:
            while len(out) > 1 and (out[-1][0]-out[-2][0])*(p[1]-out[-2][1])-(out[-1][1]-out[-2][1])*(p[0]-out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    return half(ps)+half(ps[::-1])


def measure():
    pieces = {}
    for path in sorted(MODELS.glob('*.glb')):
        for part, uid, own, fitted in points(path):
            a, b = pieces.setdefault((part, path.name, uid), ([], []))
            a += own
            b += fitted
    sizes = {}
    for (part, _, _), (own, fitted) in pieces.items():
        size = tightest(own, fitted)
        sizes[part] = [max(p) for p in zip(size, sizes.get(part, size))]
    return {k: [math.ceil(1000*v-.05) for v in sizes[k]] for k in sorted(sizes)}


if __name__ == '__main__':
    now = measure()
    if '--check' in sys.argv:
        kept = json.loads(OUT.read_text())['measured']
        wrong = [k for k in sorted(set(now) | set(kept)) if now.get(k) != kept.get(k)]
        print('NO' if wrong else 'ok', len(now), 'numbers measured', wrong[:8])
        sys.exit(bool(wrong))
    rows = ',\n  '.join(f'"{k}": {json.dumps(v)}' for k, v in now.items())
    OUT.write_text('{\n "note": "Written by measure_core.py from models/power-core/output. Millimetres, longest first.",\n "measured": {\n  '+rows+'\n }\n}\n')
    print(len(now), 'numbers')
