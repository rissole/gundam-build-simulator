"""Read and write binary glTF (GLB 2.0): the JSON chunk and the one binary chunk.

Used by author_foot_sources.py (pending.glb), render_part_images.py and the parts tools
(author_leg_engine.py, author_chest_parts.py), which take over some of a file's nodes.
"""
import json
import struct
from pathlib import Path


def read(path): return decode(Path(path).read_bytes())


def decode(raw):
    if len(raw) < 28 or struct.unpack_from('<III', raw) != (0x46546C67, 2, len(raw)):
        raise ValueError('Expected a complete GLB 2.0 file')
    chunks = {}; offset = 12
    while offset < len(raw):
        size, kind = struct.unpack_from('<II', raw, offset); offset += 8
        if offset + size > len(raw) or kind in chunks:
            raise ValueError('Invalid or duplicate GLB chunk')
        chunks[kind] = raw[offset:offset + size]; offset += size
    return json.loads(chunks[0x4E4F534A]), chunks.get(0x004E4942, b'')


def encode(data, binary):
    encoded = json.dumps(data, separators=(',', ':'), ensure_ascii=False).encode()
    encoded += b' ' * (-len(encoded) % 4)
    binary += b'\0' * (-len(binary) % 4)
    return (struct.pack('<III', 0x46546C67, 2, 28 + len(encoded) + len(binary)) +
            struct.pack('<II', len(encoded), 0x4E4F534A) + encoded +
            struct.pack('<II', len(binary), 0x004E4942) + binary)


def subset(path, keep, stand=False, mirror={}):
    """A GLB with only the nodes `keep` names (node -> instance id) and only their data: at the origin, or with `stand`
    where they stood. `mirror` (node -> instance id) adds a node's mirror image, x turned about, at the origin."""
    data, blob = read(path)
    out = dict(asset=data["asset"], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{}])
    raw = bytearray(); paints, shapes = {}, {}

    def accessor(index):
        a = dict(data["accessors"][index]); view = dict(data["bufferViews"][a["bufferView"]]); start = view.get("byteOffset", 0)
        raw.extend(b"\0" * (-len(raw) % 4)); view["byteOffset"] = len(raw); raw.extend(blob[start:start + view["byteLength"]])
        out["bufferViews"].append(view); a["bufferView"] = len(out["bufferViews"]) - 1; out["accessors"].append(a); return len(out["accessors"]) - 1

    def mirrored(index, turn):
        """An accessor's rows after `turn`, in a view of their own."""
        a = {k: v for k, v in data["accessors"][index].items() if k not in ("byteOffset", "min", "max")}; view = data["bufferViews"][data["accessors"][index]["bufferView"]]
        form = "<" + {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]] * {5121: "B", 5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]; size = struct.calcsize(form)
        start = view.get("byteOffset", 0) + data["accessors"][index].get("byteOffset", 0); step = view.get("byteStride", size)
        rows = turn([struct.unpack_from(form, blob, start + i * step) for i in range(a["count"])])
        if "min" in data["accessors"][index]: a.update({k: [f(r[i] for r in rows) for i in range(len(rows[0]))] for k, f in (("min", min), ("max", max))})
        raw.extend(b"\0" * (-len(raw) % 4)); out["bufferViews"].append(dict(buffer=0, byteOffset=len(raw), byteLength=size * len(rows))); raw.extend(b"".join(struct.pack(form, *r) for r in rows))
        out["accessors"].append(dict(a, bufferView=len(out["bufferViews"]) - 1)); return len(out["accessors"]) - 1

    about = {"POSITION": lambda rows: [(-r[0], *r[1:]) for r in rows], "NORMAL": lambda rows: [(-r[0], *r[1:]) for r in rows], "TANGENT": lambda rows: [(-r[0], r[1], r[2], -r[3]) for r in rows]}
    back = lambda rows: [r for i in range(0, len(rows), 3) for r in reversed(rows[i:i + 3])]  # noqa: E731
    for node in data["nodes"]:
        if node["name"] not in keep: continue
        if node["mesh"] not in shapes:
            mesh = data["meshes"][node["mesh"]]; faces = []
            for p in mesh["primitives"]:
                if p["material"] not in paints:
                    paint = {k: v for k, v in data["materials"][p["material"]].items() if k != "pbrMetallicRoughness"}
                    plain = data["materials"][p["material"]].get("pbrMetallicRoughness", {}); assert not any("Texture" in k for k in plain), path
                    paints[p["material"]] = len(out["materials"]); out["materials"].append(dict(paint, pbrMetallicRoughness=plain))
                faces.append(dict(p, attributes={k: accessor(v) for k, v in p["attributes"].items()}, indices=accessor(p["indices"]), material=paints[p["material"]]))
            shapes[node["mesh"]] = len(out["meshes"]); out["meshes"].append(dict(name=mesh["name"], primitives=faces))
        pose = {k: node[k] for k in ("translation", "rotation") if stand and k in node}
        out["scenes"][0]["nodes"].append(len(out["nodes"]))
        out["nodes"].append(dict(name=keep[node["name"]], mesh=shapes[node["mesh"]], extras=dict(node["extras"], instance_id=keep[node["name"]]), **pose))
        if node["name"] in mirror:
            own = data["meshes"][node["mesh"]]; name = mirror[node["name"]]; out["scenes"][0]["nodes"].append(len(out["nodes"]))
            out["nodes"].append(dict(name=name, mesh=len(out["meshes"]), extras=dict(node["extras"], instance_id=name)))
            out["meshes"].append(dict(name=own["name"] + "-mirrored", primitives=[dict(p, attributes={k: mirrored(v, about.get(k, lambda rows: rows)) for k, v in p["attributes"].items()},
                                                                                       indices=mirrored(p["indices"], back), material=paints[p["material"]]) for p in own["primitives"]]))
    assert len(out["nodes"]) == len(keep) + len(mirror), (path, keep, mirror)
    out["buffers"][0]["byteLength"] = len(raw) + -len(raw) % 4
    return encode(out, bytes(raw))


def refinish(raw, finishes):
    """The GLB `raw` with some of its pieces in other materials: `finishes` is part number -> {old: new}."""
    data, blob = decode(raw)
    names = [m["name"] for m in data["materials"]]; changed = False
    for node in data["nodes"]:
        if "mesh" not in node: continue
        new = finishes.get(node["extras"]["part_id"], {})
        for p in data["meshes"][node["mesh"]]["primitives"]:
            if not (want := new.get(names[p["material"]])): continue
            if want not in names: data["materials"].append(dict(data["materials"][p["material"]], name=want)); names.append(want)
            p["material"] = names.index(want); changed = True
    if not changed: return raw
    used = sorted({p["material"] for m in data["meshes"] for p in m["primitives"]}); data["materials"] = [data["materials"][i] for i in used]
    for m in data["meshes"]:
        for p in m["primitives"]: p["material"] = used.index(p["material"])
    return encode(data, blob)
