"""Generate the clamp band's 3 × 25 mm split pin. Run with --check to compare.

Both glTF nodes use the midpoint of band.py's shaft, eye toward +X and
legs opening sideways in XZ. Rotate around Y by pi for the cradle.
P-03025__home replaces P-03025 after bending, on the same physical piece.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import struct

OUTPUT = Path(__file__).resolve().parents[1] / "output/booster_pin.glb"


def unit(v):
    length = math.hypot(*v)
    return tuple(x / length for x in v)


def cross(a, b):
    return tuple(a[i-2]*b[i-1] - a[i-1]*b[i-2] for i in range(3))


def leg(sign, tip, bent):
    """Flat side of one leg, from the eye toward the tip, in mm."""
    yield 12.2, sign * .15
    yield 11, sign * .15
    yield -8.25, sign * .15  # clear of BP-305's 8 mm radius
    if not bent:
        yield -tip, sign * .15
        return
    radius = 2
    for degree in range(10, 71, 10):
        angle = math.radians(degree)
        x = -8.25 - radius * math.sin(angle)
        z = .15 + radius * (1 - math.cos(angle))
        yield x, sign * z
    tail = tip - 8.25 - radius * angle
    yield x - tail * math.cos(angle), sign * (z + tail * math.sin(angle))


def pin(bent):
    # Like chest/src/small.py split_pin, sweep a half-round section from
    # the longer leg around the eye and back to the shorter leg.
    path = list(reversed(list(leg(1, 12.5, bent))))
    for degree in range(40, -221, -20):
        angle = math.radians(degree)
        path.append((15.95 - 1.5*math.sin(angle), 1.5*math.cos(angle)))
    path.extend(leg(-1, 11.7, bent))
    section = [(0, -1.41), (.92, -1.05), (1.35, 0), (.92, 1.05), (0, 1.41)]
    k = len(section)
    points, faces = [], []
    for i, (x, z) in enumerate(path):
        before = path[max(0, i-1)]
        after = path[min(len(path)-1, i+1)]
        a = unit((x-before[0], z-before[1])) if i else (0, 0)
        b = unit((after[0]-x, after[1]-z)) if i+1 < len(path) else a
        tx, tz = unit((a[0]+b[0], a[1]+b[1]))
        scale = 1 / (tx*b[0] + tz*b[1])
        for j, (r, y) in enumerate(section):
            points.append((x - tz*r*scale, y, z + tx*r*scale))
            if i:
                u, v = i*k+j, i*k+(j+1)%k
                faces.extend([(u-k, u, v), (u-k, v, v-k)])
    end = len(points) - k
    for j in range(1, k-1):
        faces.extend([(0, j, j+1), (end, end+j+1, end+j)])

    # Verify a closed, consistently wound shell. The BP-305 cross-bore
    # has a 1.8 mm circumradius and 12 sides. The straight shank and both
    # straight tips must slide through its inscribed circle.
    edges = Counter((f[j-1], f[j]) for f in faces for j in range(3))
    assert all(n == edges[b, a] == 1 for (a, b), n in edges.items())
    assert max(math.hypot(y, z) for x, y, z in points if (-8 if bent else -13) <= x <= 11) <= 1.501
    assert min(abs(x) for x, y, z in points if math.hypot(y, z) > 1.51) > 8
    assert (max(abs(z) for x, y, z in points if x < -8) > 1.8) == bent
    volume = 0
    normals = [[0., 0., 0.] for _ in points]
    for face in faces:
        a, b, c = [points[i] for i in face]
        volume += sum(x*y for x, y in zip(a, cross(b, c))) / 6
        normal = unit(cross([x-y for x, y in zip(b, a)], [x-y for x, y in zip(c, a)]))
        for index in face:
            for j in range(3):
                normals[index][j] += normal[j]
    assert volume > 0
    return [tuple(x/1000 for x in p) for p in points], list(map(unit, normals)), faces


def generate():
    binary = bytearray()
    views, accessors, nodes, meshes = [], [], [], []

    def accessor(rows, indices=False):
        start = len(binary)
        pack = struct.Struct("<3H" if indices else "<3f").pack
        for row in rows:
            binary.extend(pack(*row))
        views.append(dict(buffer=0, byteOffset=start, byteLength=len(binary)-start,
                          target=34963 if indices else 34962))
        entry = dict(bufferView=len(views)-1, componentType=5123 if indices else 5126,
                     type="SCALAR" if indices else "VEC3", count=len(rows)*(3 if indices else 1))
        if not indices:
            columns = list(zip(*struct.iter_unpack("<3f", binary[start:])))
            entry.update(min=list(map(min, columns)), max=list(map(max, columns)))
        accessors.append(entry)
        binary.extend(bytes(-len(binary) % 4))
        return len(accessors)-1

    for bent, name in enumerate(("P-03025", "P-03025__home")):
        positions, normals, faces = pin(bent)
        attrs = dict(POSITION=accessor(positions), NORMAL=accessor(normals))
        primitive = dict(attributes=attrs, indices=accessor(faces, True), material=0)
        meshes.append(dict(name=name, primitives=[primitive]))
        nodes.append(dict(name=name, mesh=bent, extras=dict(part_id="P-03025")))
    steel = dict(name="K.Steel", pbrMetallicRoughness=dict(baseColorFactor=[.8, .8, .8, 1]))
    scene = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[0, 1])],
                 nodes=nodes, meshes=meshes, materials=[steel], accessors=accessors,
                 bufferViews=views, buffers=[dict(byteLength=len(binary))])
    data = json.dumps(scene, separators=(",", ":"), allow_nan=False).encode()
    data += b" " * (-len(data) % 4)
    return (struct.pack("<4sIII4s", b"glTF", 2, 28+len(data)+len(binary), len(data), b"JSON")
            + data + struct.pack("<I4s", len(binary), b"BIN\0") + binary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = generate()
    if args.check:
        if OUTPUT.read_bytes() != data:
            raise SystemExit("Regenerate booster_pin.glb")
    else:
        OUTPUT.write_bytes(data)
    print(f"{OUTPUT.name}: straight and bent, {len(data)} bytes")
