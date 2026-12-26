"""The finished calf engine as one model, assets/robot-look/calf-engine.glb: what shows of the built
engine from outside and into its bell, from the engine's own models, one surface a finish. Only the right leg's
two visual attachments use this mesh. The left uses both real builds. Both nodes share one mesh and
stand where the engines go in the left leg's calf (author_engine_fit.py SEATS).
"""
import json
import struct
from array import array
from pathlib import Path

import glb_io

ASSETS = Path(__file__).resolve().parents[1] / "assets"
PARTS = ASSETS / "leg-engine" / "engine-parts.json"
# Closed in once the engine is finished.
INSIDE = {"LG-602", "LG-603", "LG-604", "LG-605", "LG-606", "LG-607", "LG-608", "LG-610", "LG-611", "LG-614", "LG-618", "LG-619", "LG-620", "LG-621", "LG-622", "LG-625", "LG-627",
          "LG-643", "LG-645", "H-10025", "H-10050", "N-36", "B-20042", "D-06018", "H-08030", "LG-613", "R-44", "R-12", "OR-024", "OR-026", "OR-374", "OR-412", "OR-470", "OR-536", "OR-590"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
CODE = {5126: "f", 5123: "H", 5121: "B", 5125: "I"}
SCALE = {5126: 255.0, 5123: 1 / 257, 5121: 1.0}


def rotated(q, v):
    x, y, z, w = q
    t = [2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])]
    return [v[0] + w * t[0] + y * t[2] - z * t[1], v[1] + w * t[1] + z * t[0] - x * t[2], v[2] + w * t[2] + x * t[1] - y * t[0]]


def _read(data, binary, index):
    a = data["accessors"][index]
    view = data["bufferViews"][a["bufferView"]]
    width, code = WIDTH[a["type"]], CODE[a["componentType"]]
    size = struct.calcsize(code) * width
    stride, start = view.get("byteStride", size), view.get("byteOffset", 0) + a.get("byteOffset", 0)
    return [struct.unpack_from("<%d%s" % (width, code), binary, start + i * stride) for i in range(a["count"])], a["componentType"]


def surfaces():
    """{finish: (material, positions, normals, uvs, colours, indices)} of the first engine, in the engine's frame."""
    parts = json.loads(PARTS.read_text())
    files, out = {}, {}
    for uid, source in parts["sources"].items():
        if "__EB" in uid or source["family"] in INSIDE:
            continue
        if source["model"] not in files:
            files[source["model"]] = glb_io.read(ASSETS / parts["models"][source["model"]].removeprefix("res://assets/"))
        data, binary = files[source["model"]]
        node = next(n for n in data["nodes"] if n.get("extras", {}).get("instance_id") == source["node"])
        for primitive in data["meshes"][node["mesh"]]["primitives"]:
            material = data["materials"][primitive["material"]]
            _, points, normals, uvs, colours, faces = out.setdefault(material["name"], (material, [], [], [], [], []))
            first = len(points)
            read = {name: _read(data, binary, index) for name, index in primitive["attributes"].items()}
            points += [[a + b for a, b in zip(rotated(source["quaternion"], p), source["position"])] for p in read["POSITION"][0]]
            normals += [rotated(source["quaternion"], n) for n in read["NORMAL"][0]]
            uvs += read["TEXCOORD_0"][0]
            shade, kind = read["COLOR_0"]
            colours += [[min(255, round(v * SCALE[kind])) for v in row] for row in shade]
            faces += [first + row[0] for row in _read(data, binary, primitive["indices"])[0]]
    for name, (material, *corners, faces) in out.items():
        # A corner the parts' own exporter wrote twice is one here.
        seen, kept, moved = {}, [], []
        for corner in zip(*corners):
            key = tuple(tuple(round(v, 5) for v in row) for row in corner)
            if key not in seen:
                seen[key] = len(kept); kept.append(corner)
            moved.append(seen[key])
        out[name] = (material, *([list(row) for row in rows] for rows in zip(*kept)), [moved[k] for k in faces])
    return out


def glb(seats):
    """The model's bytes. `seats`: {instance id: (position, quaternion)} in the leg's source space."""
    views, accessors, binary, materials, primitives = [], [], bytearray(), [], []

    def add(rows, code, kind, component, target, **extra):
        flat = array(code, [v for row in rows for v in row] if kind != "SCALAR" else rows)
        binary.extend(b"\0" * (-len(binary) % 4))
        views.append(dict(buffer=0, byteOffset=len(binary), byteLength=len(flat) * flat.itemsize, target=target))
        binary.extend(flat.tobytes())
        accessors.append(dict(bufferView=len(views) - 1, componentType=component, count=len(rows), type=kind, **extra))
        return len(accessors) - 1

    for name, (material, points, normals, uvs, colours, faces) in sorted(surfaces().items()):
        materials.append(material)
        primitives.append(dict(material=len(materials) - 1, attributes=dict(
            POSITION=add(points, "f", "VEC3", 5126, 34962, min=[min(p[k] for p in points) for k in range(3)], max=[max(p[k] for p in points) for k in range(3)]),
            NORMAL=add(normals, "f", "VEC3", 5126, 34962), TEXCOORD_0=add(uvs, "f", "VEC2", 5126, 34962), COLOR_0=add(colours, "B", "VEC4", 5121, 34962, normalized=True)),
            indices=add(faces, *(("H", "SCALAR", 5123) if len(points) < 65536 else ("I", "SCALAR", 5125)), 34963)))
    nodes = [dict(name=uid, mesh=0, translation=at, rotation=q, extras=dict(
        instance_id=uid, part_id="LG-450", part_name="Calf engine", finish="gunmetal", subassembly="thruster-unit", category="thruster", armor=False, provisional=False,
        motion_group="shin", merge_group="calf_internal", owner="LG-440__001")) for uid, (at, q) in seats.items()]
    data = dict(asset=dict(version="2.0", generator="tools/finished_engine.py"), scene=0, scenes=[dict(name="Scene", nodes=list(range(len(nodes))))], nodes=nodes,
                meshes=[dict(name="LG-450", primitives=primitives)], materials=materials, accessors=accessors, bufferViews=views, buffers=[dict(byteLength=len(binary) + -len(binary) % 4)])
    return glb_io.encode(data, bytes(binary))
