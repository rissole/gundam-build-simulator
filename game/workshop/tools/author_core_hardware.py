"""assets/power-core/hardware.glb: the power core's plain screws, washer and dowel.

Four kinds are the game's own (H-12030, H-12040, H-12050, W-12): their meshes are
taken over byte for byte from the models that already draw them. The five the core
adds are turned here from design/torso/core/interfaces.md ("Shared hardware").
One mesh a kind; every copy in the core, in the hand and on the bench shares it.

Frame of every mesh, metres: +Y points out of the hole, toward the head. Origin:
cap screws under the head; flush screws at the flat top; the washer on the part;
the dowel in its middle. core_parts.py places them by the same rule.
"""
import math
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_io import encode, read  # noqa: E402

ASSETS = Path(__file__).resolve().parents[1] / "assets"
PATH = ASSETS / "power-core" / "hardware.glb"
# kind: (GLB, node, how far its origin lies below ours: these three were drawn on a 2.5 mm washer)
TAKEN = {"H-12030": ("foot-fa02/foot-fa02-frame.glb", "H-12030__3001", 0.0),
         "H-12040": ("foot-fa02/foot-fa02-frame.glb", "H-12040__3001", 0.0),
         "H-12050": ("robot-look/knee-left.glb", "H-12050__001", .0025),
         "W-12": ("foot-fa02/foot-fa02-frame.glb", "W-12__3001", 0.0)}
SIDES = 24                      # a multiple of 6, so the hex socket shares the head's points
SMOOTH = math.radians(35)


def cap(shank, length, head, tall, hexagon, chamfer=.0008):
    """(radius, y, hexagonal) from the socket's floor, over the head, to the tip."""
    s, r = shank / 2, head / 2
    return [(0, tall * .4, 0), (hexagon / 2, tall * .4, 1), (hexagon / 2, tall, 1), (r - chamfer, tall, 0), (r, tall - chamfer, 0),
            (r, 0, 0), (s, 0, 0), (s, chamfer - length, 0), (s - chamfer, -length, 0), (0, -length, 0)]


def flush(shank, length, head, tall, hexagon, land=.0008):
    s, r = shank / 2, head / 2
    cone = r - s                # 90 degrees: as deep as it is wide
    lip = max(tall - cone, 0) if tall - cone < land * 2 else land
    return [(0, -tall * .6, 0), (hexagon / 2, -tall * .6, 1), (hexagon / 2, 0, 1), (r, 0, 0), (r, -lip, 0),
            (s, -lip - cone, 0), (s, .0008 - length, 0), (s - .0008, -length, 0), (0, -length, 0)]


def dowel(size, length, chamfer=.001):
    r, h = size / 2, length / 2
    return [(0, h, 0), (r - chamfer, h, 0), (r, h - chamfer, 0), (r, chamfer - h, 0), (r - chamfer, -h, 0), (0, -h, 0)]


TURNED = {"PC-F12X25": flush(.012, .025, .024, .007, .008), "PC-F8X16": flush(.008, .016, .016, .005, .005),
          "PC-H8X20": cap(.008, .020, .013, .008, .006), "PC-H16X30": cap(.016, .030, .024, .009, .010),
          "PC-D12X25": dowel(.012, .025)}


def point(ring, i, sides=SIDES):
    radius, y, hexagonal = ring
    a = 2 * math.pi * i / sides
    if hexagonal:               # `radius` is half the width across the flats
        radius /= math.cos((a % (math.pi / 3)) - math.pi / 6)
    return (radius * math.cos(a), y, radius * math.sin(a))


def turned(profile, sides=SIDES):
    """Positions, normals and triangles, wound counterclockwise seen from outside."""
    P, N, T = [], [], []
    for a, b in zip(profile, profile[1:]):
        for i in range(sides):
            quad = [point(a, i, sides), point(b, i, sides), point(b, i + 1, sides), point(a, i + 1, sides)]
            faces = [f for f in ((0, 2, 1), (0, 3, 2)) if len({tuple(round(c, 7) for c in quad[k]) for k in f}) == 3]
            for f in faces:
                p = [quad[k] for k in f]
                u, v = ([p[k][c] - p[0][c] for c in range(3)] for k in (1, 2))
                n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
                size = math.sqrt(sum(c * c for c in n))
                n = [c / size for c in n]
                for k in range(3):
                    normal = n
                    if not (a[2] or b[2]) and math.hypot(p[k][0], p[k][2]) > 1e-6:   # round: smooth round the axis
                        slope = math.sqrt(max(0.0, 1 - n[1] ** 2))
                        r = math.hypot(p[k][0], p[k][2])
                        sign = 1 if n[0] * p[k][0] + n[2] * p[k][2] >= 0 else -1
                        normal = [sign * slope * p[k][0] / r, n[1], sign * slope * p[k][2] / r]
                    T.append(len(P)); P.append(p[k]); N.append(normal)
    return P, N, T


def weld(P, N, T):
    seen, out = {}, ([], [], [])
    for i in T:
        key = tuple(round(c, 6) for c in (*P[i], *N[i]))
        if key not in seen:
            seen[key] = len(out[0]); out[0].append(P[i]); out[1].append(N[i])
        out[2].append(seen[key])
    return out


def build(turn=TURNED, taken=TAKEN, finish={}, sides={}, generator="author_core_hardware.py"):
    """The GLB of plain hardware; author_chest_hardware.py turns the chest's with its own tables."""
    doc = dict(asset=dict(version="2.0", generator=generator), scene=0, scenes=[dict(nodes=[])],
               nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{}])
    blob = bytearray()
    names = {}

    def material(name):
        if name not in names:
            names[name] = len(doc["materials"]); doc["materials"].append(dict(name=name))
        return names[name]

    def accessor(raw, kind, component, count, low=None, high=None, normalized=False):
        blob.extend(b"\0" * (-len(blob) % 4))
        doc["bufferViews"].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(raw)))
        blob.extend(raw)
        entry = dict(bufferView=len(doc["bufferViews"]) - 1, componentType=component, count=count, type=kind)
        if low is not None:
            entry.update(min=low, max=high)
        if normalized:
            entry["normalized"] = True
        doc["accessors"].append(entry)
        return len(doc["accessors"]) - 1

    def node(kind, primitives, shift=0.0):
        doc["meshes"].append(dict(name=kind, primitives=primitives))
        entry = dict(name=kind, mesh=len(doc["meshes"]) - 1, extras=dict(instance_id=kind, part_id=kind))
        if shift:
            entry["translation"] = [0, -shift, 0]
        doc["scenes"][0]["nodes"].append(len(doc["nodes"])); doc["nodes"].append(entry)

    width = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
    many = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
    for kind, (path, name, shift) in taken.items():
        data, binary = read(ASSETS / path)
        source = next(n for n in data["nodes"] if n.get("extras", {}).get("instance_id", n["name"]) == name)

        def copy(index):
            a = data["accessors"][index]; view = data["bufferViews"][a["bufferView"]]
            size = width[a["componentType"]] * many[a["type"]]; stride = view.get("byteStride", size)
            start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
            raw = b"".join(binary[start + i * stride:start + i * stride + size] for i in range(a["count"]))
            return accessor(raw, a["type"], a["componentType"], a["count"], a.get("min"), a.get("max"), a.get("normalized", False))

        node(kind, [dict(attributes={k: copy(v) for k, v in sorted(p["attributes"].items())}, indices=copy(p["indices"]),
                         material=material(data["materials"][p["material"]]["name"])) for p in data["meshes"][source["mesh"]]["primitives"]], shift)
    for kind, profile in turn.items():
        P, N, T = weld(*turned(profile, sides.get(kind, SIDES)))
        pack = lambda rows, form: b"".join(struct.pack(form, *row) for row in rows)  # noqa: E731
        uv = [((p[0] + p[2]) * 4, p[1] * 4) for p in P]            # the kit's detail, 4 repeats a metre
        axis = [[min(p[c] for p in P) for c in range(3)], [max(p[c] for p in P) for c in range(3)]]
        node(kind, [dict(attributes=dict(COLOR_0=accessor(pack([(0, 0, 0, 1)] * len(P), "<4f"), "VEC4", 5126, len(P)),
                                         NORMAL=accessor(pack(N, "<3f"), "VEC3", 5126, len(P)),
                                         POSITION=accessor(pack(P, "<3f"), "VEC3", 5126, len(P), *axis),
                                         TEXCOORD_0=accessor(pack(uv, "<2f"), "VEC2", 5126, len(P))),
                         indices=accessor(pack([(i,) for i in T], "<H"), "SCALAR", 5123, len(T)), material=material(finish.get(kind, "K.Frame")))])
    doc["buffers"][0]["byteLength"] = len(blob) + (-len(blob) % 4)
    return encode(doc, bytes(blob))


if __name__ == "__main__":
    PATH.parent.mkdir(exist_ok=True)
    PATH.write_bytes(build())
    print(PATH.name, PATH.stat().st_size, "bytes")
