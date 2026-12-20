"""Static delivery from leg-3d02.blend, with the kit's portable material factors."""

import csv
import json
import struct
import sys
from collections import Counter
from pathlib import Path

import bpy

root = Path(__file__).resolve().parents[1]
out = root / "output"
knee = "--knee" in sys.argv
target = out / ("leg-3d02-knee.glb" if knee else "leg-3d02-thigh-armour.glb")
selected = bpy.data.collections["knee" if knee else "thigh_armour"].objects
bpy.ops.object.select_all(action="DESELECT")
graph = bpy.context.evaluated_depsgraph_get()
expected = {}
for obj in selected:
    obj.select_set(True)
    mesh = obj.evaluated_get(graph).data
    assert mesh.uv_layers[0].name == "Detail"
    assert mesh.color_attributes.active_color.name == "COLOR_0"
    assert obj["instance_id"] == obj.name
    assert isinstance(obj["provisional"], bool)
    if not knee:
        assert obj.get("trace_mesh") or obj["provisional"]
    assert obj.matrix_world.is_identity
    expected[obj.name] = len(mesh.loop_triangles)

# Do not save this transient simplification of the Blender material trees.
for m in bpy.data.materials:
    if not m.name.startswith("K."):
        continue
    tree = m.node_tree
    tree.nodes.clear()
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = m.diffuse_color
    bsdf.inputs["Metallic"].default_value = m.metallic
    bsdf.inputs["Roughness"].default_value = m.roughness
    tree.links.new(
        bsdf.outputs[0], tree.nodes.new("ShaderNodeOutputMaterial").inputs[0]
    )

bpy.ops.export_scene.gltf(
    filepath=str(target),
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_yup=True,
    export_extras=True,
    export_animations=False,
    export_vertex_color="NAME",
    export_vertex_color_name="COLOR_0",
    export_normals=True,
    export_texcoords=True,
)

blob = target.read_bytes()
magic, version, length, size, kind = struct.unpack_from("<4s4I", blob)
assert (magic, version, length, kind) == (b"glTF", 2, len(blob), 0x4E4F534A)
doc = json.loads(blob[20 : 20 + size])
assert {n["name"] for n in doc["nodes"]} == set(expected)
assert len(doc["nodes"]) == len(expected)
groups = Counter()
rows = []
for node in sorted(doc["nodes"], key=lambda n: n["name"]):
    name = node["name"]
    extras = node["extras"]
    for k in ("instance_id", "part_id", "part_name", "finish", "armor", "merge_group"):
        assert extras[k] == selected[name][k]
    assert extras["provisional"] == selected[name]["provisional"]
    if knee:
        assert extras["rigid_body"] == selected[name]["rigid_body"]
    tris = 0
    for p in doc["meshes"][node["mesh"]]["primitives"]:
        assert p.get("mode", 4) == 4
        tris += doc["accessors"][p["indices"]]["count"] // 3
        assert doc["materials"][p["material"]]["name"].startswith("K.")
        attrs = {
            k: doc["accessors"][p["attributes"][k]]
            for k in ("POSITION", "NORMAL", "TEXCOORD_0", "COLOR_0")
        }
        assert len({a["count"] for a in attrs.values()}) == 1
        assert attrs["POSITION"]["min"][1] > (4.4 if knee else 5.7)
        mask = attrs["COLOR_0"]
        assert mask["type"] == "VEC4"
        fmt, full = {5123: ("<4H", 65535), 5121: ("<4B", 255), 5126: ("<4f", 1)}[
            mask["componentType"]
        ]
        assert full == 1 or mask["normalized"]
        view = doc["bufferViews"][mask["bufferView"]]
        start = 28 + size + view.get("byteOffset", 0) + mask.get("byteOffset", 0)
        stride = view.get("byteStride", struct.calcsize(fmt))
        for i in range(mask["count"]):
            rgba = struct.unpack_from(fmt, blob, start + i * stride)
            assert rgba[3] == full and all(0 <= c <= full for c in rgba)
    assert tris == expected[name], (name, tris, expected[name])
    groups[extras["merge_group"]] += tris
    rows.append(
        [
            name,
            extras["part_id"],
            extras["part_name"],
            extras.get("owner", ""),
            extras["merge_group"],
            tris,
        ]
    )

with (out / ("knee" if knee else "detail") / "triangles.csv").open(
    "w", newline=""
) as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(
        ["instance_id", "part_id", "part_name", "owner", "merge_group", "triangles"]
    )
    writer.writerows(rows)
print(len(rows), "instances", dict(groups), "total", sum(groups.values()))
