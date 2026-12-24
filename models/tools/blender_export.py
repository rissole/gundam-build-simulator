"""Export one Blender collection as a robot-look GLB, with the finish contract checked.

  /opt/homebrew/bin/blender --background SCENE.blend --python models/tools/blender_export.py -- \
      --collection knee --out models/<run>/output/<name>.glb [--csv triangles.csv]
      [--split PART_ID ...] [--piece-motion PIECE=GROUP ...] [--require KEY ...]
      [--parts CSV --where CLAUSE ... --per N [--subset] [--hardware-totals]] [--max-tris N]

Never saves the .blend: modifiers are baked and kit material trees simplified on
this session's copy only. Before export, every exported object must be a mesh
with no scale or mirror (det 1), instance_id == object name, the finish contract
(UV0 named "Detail", active colour attribute "COLOR_0", from models/kit/src/
finish.py), the required extras typed (see glb_audit.py), kit K.* materials only.
Objects with exclude_from_export are skipped. Export: GLB, Y-up, extras on, no
animation, COLOR_0 by name, normals and UVs, one node per instance, one glTF mesh
per shared Blender mesh. --split turns each listed part's vertex groups into child
pieces "<instance>.<group>" under an empty carrying the instance's extras
(merge_group "" on pieces; motion_group from --piece-motion, else the parent's).
A moving piece with its own pivot is a child object instead: parented straight to
its instance, in the same collection, named "<instance>.<piece>", its origin on
the pivot, with its own motion_group and merge_group and no instance_id. It is
exported as a child node, and its pivot is read back from the file.
Glowing kit materials (glb_audit.GLOW) keep the emission colour and strength set
on their Principled node; every other material exports without emission.
After export: per-instance world bounds and triangle counts are compared with the
scene, then glb_audit runs on the file. The GLB is written beside --out and moved
into place only on PASS, so a failed run never replaces a good file. Exits 1 on
any failure.
"""
import argparse, os, sys
from collections import Counter
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import glb_audit  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(prog="blender_export.py")
ap.add_argument("--collection", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--csv", help="write per-instance triangle CSV here")
ap.add_argument("--split", nargs="*", default=[], metavar="PART_ID")
ap.add_argument("--piece-motion", nargs="*", default=[], metavar="PIECE=GROUP")
ap.add_argument("--require", action="append", default=[], metavar="KEY")
ap.add_argument("--parts")
ap.add_argument("--where", action="append", default=[])
ap.add_argument("--qty-col")
ap.add_argument("--per", type=int, default=1)
ap.add_argument("--subset", action="store_true")
ap.add_argument("--hardware-totals", action="store_true")
ap.add_argument("--max-tris", type=int)
a = ap.parse_args(argv)
target = Path(a.out).resolve()
target.parent.mkdir(parents=True, exist_ok=True)
piece_motion = dict(p.split("=", 1) for p in a.piece_motion)
fail = []

coll = bpy.data.collections[a.collection]
if coll.get("exclude_from_export"):
    sys.exit(f"FAIL collection {a.collection!r} is marked exclude_from_export")
inventory = {o.name: o for o in coll.all_objects if not o.get("exclude_from_export")}
if not inventory:
    sys.exit(f"FAIL collection {a.collection!r} has nothing to export")
layer = bpy.context.view_layer.objects
skipped = len(coll.all_objects) - len(inventory)
graph = bpy.context.evaluated_depsgraph_get()
required = dict(glb_audit.REQUIRED, **{k: None for k in a.require})
# Child objects with their own pivots: instance name -> its moving pieces.
moving = {}
for o in inventory.values():
    if o.parent and o.parent.name in inventory:
        moving.setdefault(o.parent.name, []).append(o)
piece_of = {o.name: root for root, pieces in moving.items() for o in pieces}


def plain(v):
    return v.to_list() if hasattr(v, "to_list") else v.to_dict() if hasattr(v, "to_dict") else v


for name, o in inventory.items():
    if name not in layer:
        fail.append(f"{name}: not in the active view layer (collection excluded?)")
    if o.type != "MESH":
        fail.append(f"{name}: {o.type}, not a mesh")
        continue
    root = piece_of.get(name)
    if root:
        if root in piece_of:
            fail.append(f"{name}: child of the piece {root}; parent it to the instance")
        if inventory[root].get("part_id") in a.split:
            fail.append(f"{name}: child of a --split part; use one or the other")
        if not name.startswith(root + "."):
            fail.append(f"{name}: child of {root}, so its name must be {root}.<piece>")
        if "instance_id" in o:
            fail.append(f"{name}: a moving piece carries no instance_id")
        if not o.get("motion_group"):
            fail.append(f"{name}: a moving piece needs its own motion_group")
    elif o.get("instance_id") != name:
        fail.append(f"{name}: instance_id {o.get('instance_id')!r} != object name")
    for k, t in ({"merge_group": str, "motion_group": str} if root else required).items():
        if k not in o:
            fail.append(f"{name}: missing property {k}")
        elif t and type(plain(o[k])) is not t:
            fail.append(f"{name}: {k} is {type(plain(o[k])).__name__}, want {t.__name__}")
    if abs(o.matrix_world.to_3x3().determinant() - 1) > 1e-5:
        fail.append(f"{name}: scaled or mirrored transform (apply scale; mirror as its own part)")
    mesh = o.evaluated_get(graph).data
    if not mesh.uv_layers or mesh.uv_layers[0].name != "Detail":
        fail.append(f"{name}: UV0 is not 'Detail' (run kit finish())")
    if not mesh.color_attributes.active_color or mesh.color_attributes.active_color.name != "COLOR_0":
        fail.append(f"{name}: active colour attribute is not COLOR_0 (run kit finish())")
    mats = {s.material.name if s.material else None for s in o.material_slots}
    if mats - glb_audit.KIT:
        fail.append(f"{name}: non-kit materials {sorted(map(str, mats - glb_audit.KIT))}")
    if o.get("part_id") in a.split and not o.vertex_groups:
        fail.append(f"{name}: --split part has no vertex groups")
glow = {}  # material name -> (emission colour, strength), read before the trees are simplified
for m in {s.material for o in inventory.values() if o.type == "MESH" for s in o.material_slots
          if s.material and s.material.name in glb_audit.GLOW}:
    lit = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"] if m.node_tree else []
    sockets = [lit[0].inputs["Emission Color"], lit[0].inputs["Emission Strength"]] if lit else []
    if not sockets or any(s.is_linked for s in sockets) or sockets[1].default_value <= 0 \
            or not any(sockets[0].default_value[:3]):
        fail.append(f"{m.name}: set a plain emission colour and strength on its Principled node")
    else:
        glow[m.name] = (tuple(sockets[0].default_value), sockets[1].default_value)
if not any(i.packed_file and "surface" in i.name.lower() for i in bpy.data.images):
    print("WARN no packed kit surface image in this .blend")
if fail:
    for m in fail[:25]:
        print("FAIL " + m)
    print(f"FAIL ({len(fail)}) before export; nothing written")
    sys.exit(1)

# Bake modifiers once per shared source mesh (and per piece for split parts).
baked, selected, expected, parents = {}, {}, Counter(), {}
for name, o in inventory.items():
    multi = o.get("part_id") in a.split
    if multi:
        parents[name] = {}
    for piece in ([g.name for g in o.vertex_groups] if multi else [""]):
        key = (o.data, piece)
        if key not in baked:
            mesh = bpy.data.meshes.new_from_object(o.evaluated_get(graph), depsgraph=graph,
                                                   preserve_all_data_layers=True)
            if multi:
                # Keep the weighted split normals on the surviving loops.
                normals = np.array([x.vector for x in mesh.corner_normals])
                bm = bmesh.new()
                bm.from_mesh(mesh)
                old = bm.loops.layers.int.new("original_loop")
                for face in bm.faces:
                    for loop, index in zip(face.loops, mesh.polygons[face.index].loop_indices):
                        loop[old] = index
                group = o.vertex_groups[piece].index
                src = o.data.vertices
                bmesh.ops.delete(bm, geom=[v for v in bm.verts
                                           if all(g.group != group for g in src[v.index].groups)],
                                 context="VERTS")
                bm.to_mesh(mesh)
                bm.free()
                data = mesh.attributes["original_loop"]
                keep = normals[[x.value for x in data.data]]
                mesh.attributes.remove(data)
                mesh.normals_split_custom_set(keep.tolist())
            baked[key] = mesh
        mesh = baked[key]
        mesh.calc_loop_triangles()
        expected[piece_of.get(name, name)] += len(mesh.loop_triangles)
        if multi:
            child = bpy.data.objects.new(f"{name}.{piece}", mesh)
            coll.objects.link(child)
            child["merge_group"] = ""
            child["motion_group"] = piece_motion.get(piece, o.get("motion_group", ""))
            if "render_frame" in o:
                child["render_frame"] = o["render_frame"]
            parents[name][piece] = child
            selected[child.name] = child
        else:
            selected[name] = o
for name, o in inventory.items():
    if name in parents:
        node = bpy.data.objects.new("Instance", None)
        coll.objects.link(node)
        node.matrix_world = o.matrix_world
        for k in o.keys():
            node[k] = o[k]
        o.name = "source_" + name
        node.name = name
        for child in parents[name].values():
            child.parent = node
        selected[name] = node
    else:
        o.modifiers.clear()
        o.data = baked[(o.data, "")]
bpy.ops.object.select_all(action="DESELECT")
for o in selected.values():
    o.select_set(True)
bpy.context.view_layer.update()

# Portable factors only; the node trees are not saved.
for m in bpy.data.materials:
    if not m.name.startswith("K.") or not m.node_tree:
        continue
    tree = m.node_tree
    tree.nodes.clear()
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = m.diffuse_color
    bsdf.inputs["Metallic"].default_value = m.metallic
    bsdf.inputs["Roughness"].default_value = m.roughness
    if m.name in glow:
        bsdf.inputs["Emission Color"].default_value, bsdf.inputs["Emission Strength"].default_value = glow[m.name]
    tree.links.new(bsdf.outputs[0], tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])

final, target = target, target.with_name(target.stem + ".partial.glb")
bpy.ops.export_scene.gltf(
    filepath=str(target), export_format="GLB", use_selection=True, export_apply=False,
    export_yup=True, export_extras=True, export_animations=False,
    export_vertex_color="NAME", export_vertex_color_name="COLOR_0",
    export_normals=True, export_texcoords=True,
)

# Read back: world bounds (Blender Z-up -> glTF Y-up) and triangles per instance.
doc, blob, bin_at = glb_audit.load(target)
nodes = doc.get("nodes", [])
if not nodes:
    target.unlink()
    sys.exit("FAIL the exporter wrote no nodes (objects hidden or not selectable?); nothing written")


def local(n):
    x, y, z, w = n.get("rotation", [0, 0, 0, 1])
    return Matrix.LocRotScale(Vector(n.get("translation", [0, 0, 0])), Quaternion((w, x, y, z)),
                              Vector(n.get("scale", [1, 1, 1])))


if len(doc["meshes"]) != len(baked):
    fail.append(f"{len(doc['meshes'])} glTF meshes for {len(baked)} baked meshes (instancing lost)")
by_name = {n["name"]: i for i, n in enumerate(nodes)}
if set(by_name) != set(selected) | {f"{p}.{c}" for p, cs in parents.items() for c in cs}:
    fail.append("exported node names differ from the selection")
for name in inventory:
    if name in piece_of:
        continue  # measured with its instance
    ri = by_name.get(name)
    if ri is None:
        fail.append(f"{name}: not exported")
        continue
    root_m = local(nodes[ri])
    pts, tris = [], 0
    for i in [ri] + nodes[ri].get("children", []):
        n = nodes[i]
        if "mesh" not in n:
            continue
        m = root_m @ local(n) if i != ri else root_m
        for p in doc["meshes"][n["mesh"]]["primitives"]:
            tris += doc["accessors"][p["indices"]]["count"] // 3
            v = np.array(glb_audit.read_vec3(doc, blob, bin_at, p["attributes"]["POSITION"]))
            pts.append(v @ np.array(m.to_3x3()).T + np.array(m.translation))
    world = np.concatenate(pts)
    src = [inventory[name]] + moving.get(name, []) if name not in parents else list(parents[name].values())
    for o in moving.get(name, []):
        i = by_name.get(o.name)
        if i not in nodes[ri].get("children", []):
            fail.append(f"{o.name}: not exported as a child of {name}")
            continue
        pivot, want = root_m @ local(nodes[i]).translation, o.matrix_world.translation
        if (pivot - Vector((want.x, want.z, -want.y))).length > 5e-6:
            fail.append(f"{o.name}: exported pivot differs from the scene")
    orig = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in src])
    orig = orig[:, [0, 2, 1]] * [1, 1, -1]
    if not (np.allclose(orig.min(0), world.min(0), atol=5e-6)
            and np.allclose(orig.max(0), world.max(0), atol=5e-6)):
        fail.append(f"{name}: exported world bounds differ from the scene")
    if tris != expected[name]:
        fail.append(f"{name}: {tris} exported triangles, scene has {expected[name]}")

afail, warn, rows, s = glb_audit.audit(target, a.require, a.parts, a.where, a.qty_col, a.per,
                                       a.subset, a.hardware_totals)
fail += afail
if a.max_tris and s["triangles"] > a.max_tris:
    fail.append(f"total triangles {s['triangles']} > --max-tris {a.max_tris}")
if a.csv:
    import csv
    with open(a.csv, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["instance", "part_id", "owner", "merge_group", "triangles"])
        for r in sorted(rows, key=lambda r: r["instance"]):
            w.writerow([r["instance"], r["part_id"], r["owner"], r["merge_group"], r["triangles"]])
print(f"{final.name}: {s['instances']} instances ({skipped} skipped), {s['meshes']} meshes, "
      f"{s['triangles']} tris, {target.stat().st_size // 1024} KB")
print("  groups " + ", ".join(f"{k} {v}" for k, v in s["merge_groups"].items()))
for m in warn[:10]:
    print("  WARN " + m)
for m in fail[:25]:
    print("  FAIL " + m)
print("PASS" if not fail else f"FAIL ({len(fail)})")
if fail:
    target.unlink()
    print(f"nothing written to {final}")
    sys.exit(1)
os.replace(target, final)
print(f"wrote {final}")
