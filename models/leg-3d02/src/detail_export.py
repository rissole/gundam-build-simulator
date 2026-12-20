"""Static delivery from leg-3d02.blend, with the kit's portable material factors."""

import csv
import json
import struct
import sys
from collections import Counter
from pathlib import Path

import bpy
import numpy as np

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
    assert obj.type == "MESH" and not obj.get("exclude_from_export")
    assert abs(obj.matrix_world.to_3x3().determinant() - 1) < 1.0e-5
    assert obj["motion_group"] in ("thigh", "shin")
    expected[obj.name] = len(mesh.loop_triangles)

# Apply normals once per source mesh on this unsaved export copy. Blender's
# per-object modifier export duplicates all the hardware buffers otherwise.
baked = {}
for obj in selected:
    if obj.data not in baked:
        mesh = bpy.data.meshes.new_from_object(
            obj.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True
        )
        baked[obj.data] = mesh
for obj in selected:
    obj.modifiers.clear()
    obj.data = baked[obj.data]
bpy.context.view_layer.update()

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
    export_apply=False,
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
assert {m["name"] for m in doc["materials"]} <= {
    "K." + n
    for n in "Ivory Frame Ochre Red Chrome Steel Bronze Rubber Gap Grey".split()
}
assert any(i.packed_file and "surface" in i.name.lower() for i in bpy.data.images)
assert len(doc["meshes"]) == len(baked)
for src in set(o.data for o in selected):
    assert (
        len({n["mesh"] for n in doc["nodes"] if selected[n["name"]].data == src}) == 1
    )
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
    for key in (
        "motion_group",
        "owner",
        "axis",
        "seat",
        "withdrawal",
        "source_id",
        "captive",
    ):
        if key in selected[name]:
            val = selected[name][key]
            if hasattr(val, "to_list"):
                assert np.allclose(extras[key], list(val))
            else:
                assert extras[key] == val
    pts = []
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
        # Mesh coordinates may be local to an instanced kit origin.
        for key, n in (("POSITION", 3), ("NORMAL", 3), ("TEXCOORD_0", 2)):
            a = attrs[key]
            assert a["componentType"] == 5126 and a["type"] == "VEC" + str(n)
            view = doc["bufferViews"][a["bufferView"]]
            numbers = np.ndarray(
                (a["count"], n),
                dtype="<f4",
                buffer=blob,
                offset=28 + size + view.get("byteOffset", 0) + a.get("byteOffset", 0),
                strides=(view.get("byteStride", 4 * n), 4),
            )
            assert np.isfinite(numbers).all()
            if key == "NORMAL":
                assert np.allclose(np.linalg.norm(numbers, axis=1), 1, atol=0.001), name
            if key == "POSITION":
                from mathutils import Matrix, Quaternion, Vector

                x, y, z, w = node.get("rotation", [0, 0, 0, 1])
                xf = Matrix.LocRotScale(
                    Vector(node.get("translation", [0, 0, 0])),
                    Quaternion((w, x, y, z)),
                    Vector(node.get("scale", [1, 1, 1])),
                )
                pts.append(numbers @ np.array(xf)[:3, :3].T + np.array(xf.translation))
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
    world = np.concatenate(pts)
    obj = selected[name]
    original = np.array([obj.matrix_world @ v.co for v in obj.data.vertices])[
        :, [0, 2, 1]
    ] * [1, 1, -1]
    for fn in (np.min, np.max):
        assert np.allclose(fn(original, 0), fn(world, 0), atol=0.000005), name
    assert tris == expected[name], (name, tris, expected[name])
    groups[extras["merge_group"]] += tris
    rows.append(
        [
            name,
            extras["part_id"],
            extras.get("owner", ""),
            extras["merge_group"],
            tris,
        ]
    )

with (out / ("knee" if knee else "detail") / "triangles.csv").open(
    "w", newline=""
) as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["instance", "part_id", "owner", "merge_group", "triangles"])
    writer.writerows(rows)
print(len(rows), "instances", dict(groups), "total", sum(groups.values()))

(target.parent / ("knee" if knee else "detail") / "export.json").write_text(
    json.dumps(
        dict(
            nodes=len(rows),
            unique_meshes=len(baked),
            triangles=sum(groups.values()),
            merge_groups=groups,
            materials=[m["name"] for m in doc["materials"]],
            checks=[
                "world_bounds",
                "extras",
                "normals",
                "UV0",
                "COLOR_0",
                "triangle_counts",
            ],
        ),
        indent=2,
    )
    + "\n"
)
