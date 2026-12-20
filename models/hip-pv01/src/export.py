"""Export selected inventory only, split moving pieces, verify binary attributes and bounds."""
import bmesh,bpy,csv,json,struct
import numpy as np
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'output/pv200'
target=out.parent/'hip-pv01-cylinder.glb'
coll=bpy.data.collections['pv200']
inventory=dict(coll.objects.items())
assert len(inventory)==12
bpy.ops.object.select_all(action='DESELECT')
graph=bpy.context.evaluated_depsgraph_get()
baked={}
selected={}
expected={}
parents={}
for name,o in inventory.items():
    assert o['instance_id']==name and o.type=='MESH'
    assert not o.get('exclude_from_export')
    assert o.data.uv_layers[0].name=='Detail'
    assert o.data.color_attributes.active_color.name=='COLOR_0'
    multi=o['part_id'] in ('PV-207','PV-P60220')
    if multi:
        children={}
        parents[name]=children
    for piece in ([g.name for g in o.vertex_groups] if multi else ['']):
        key=o.data,piece
        if key not in baked:
            mesh=bpy.data.meshes.new_from_object(o.evaluated_get(graph),depsgraph=graph,preserve_all_data_layers=True)
            if multi:
                # Preserve weighted split normals on the surviving loops.
                n=np.array([x.vector for x in mesh.corner_normals])
                bm=bmesh.new()
                bm.from_mesh(mesh)
                old=bm.loops.layers.int.new('original_loop')
                for face in bm.faces:
                    for loop,index in zip(face.loops,mesh.polygons[face.index].loop_indices):
                        loop[old]=index
                group=o.vertex_groups[piece].index
                bmesh.ops.delete(bm,geom=[v for v in bm.verts if all(g.group!=group for g in o.data.vertices[v.index].groups)],context='VERTS')
                bm.to_mesh(mesh)
                bm.free()
                data=mesh.attributes['original_loop']
                normals=n[[x.value for x in data.data]]
                mesh.attributes.remove(data)
                mesh.normals_split_custom_set(normals.tolist())
            baked[key]=mesh
        mesh=baked[key]
        if multi:
            child=bpy.data.objects.new(name+'.'+piece,mesh)
            coll.objects.link(child)
            child['merge_group']=''
            child['motion_group']='pv200_rod' if piece=='rod' else o['motion_group']
            child['render_frame']=o['render_frame']
            children[piece]=child
            selected[child.name]=child
        else:
            selected[name]=o
        expected[name]=expected.get(name,0)+len(mesh.loop_triangles)
for name,o in inventory.items():
    if name in parents:
        node=bpy.data.objects.new('Instance',None)
        coll.objects.link(node)
        node.matrix_world=o.matrix_world
        for k in o.keys():node[k]=o[k]
        o.name='source_'+name
        node.name=name
        for child in parents[name].values():child.parent=node
        selected[name]=node
    else:
        o.modifiers.clear()
        o.data=baked[o.data,'']
for o in selected.values():o.select_set(True)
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
assert {n["name"] for n in doc["nodes"]} == set(selected)
assert len(doc["nodes"]) == len(selected)
assert {m["name"] for m in doc["materials"]} <= {
    "K." + n
    for n in "Ivory Frame Ochre Red Chrome Steel Bronze Rubber Gap Grey".split()
}
assert any(i.packed_file and "surface" in i.name.lower() for i in bpy.data.images)
assert len(doc["meshes"]) == len(baked)
groups = Counter()
rows = []
counts = Counter()
resources = {}
for node in doc["nodes"]:
    name = node["name"]
    obj = selected[name]
    extras = node["extras"]
    for k, v in obj.items():
        if hasattr(v, "to_list"):
            assert np.allclose(extras[k],list(v))
        else:
            assert extras[k] == v, (name,k)
    if name in parents:
        assert "mesh" not in node
        assert {doc["nodes"][i]["name"] for i in node["children"]} == {o.name for o in parents[name].values()}
        continue
    assert resources.setdefault(obj.data,node["mesh"]) == node["mesh"]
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
    original = np.array([obj.matrix_local @ v.co for v in obj.data.vertices])[
        :, [0, 2, 1]
    ] * [1, 1, -1]
    for fn in (np.min, np.max):
        assert np.allclose(fn(original, 0), fn(world, 0), atol=0.000005), name
    assert tris == len(obj.data.loop_triangles)
    counts[name.split(".")[0]] += tris
    groups[extras["merge_group"]] += tris
assert counts == expected
for name in sorted(counts):
    e=selected[name]
    rows.append([name,e["part_id"],e.get("owner",""),e["merge_group"],counts[name]])
with (out / "triangles.csv").open(
    "w", newline=""
) as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["instance", "part_id", "owner", "merge_group", "triangles"])
    writer.writerows(rows)
print(len(rows), "instances", dict(groups), "total", sum(groups.values()))

(out / "export.json").write_text(
    json.dumps(
        dict(
            instances=len(rows), nodes=len(selected),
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
