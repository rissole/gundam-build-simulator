"""Temporary missing castings for the mast. Run from the repository root with blender -b -P."""
import sys
from pathlib import Path
import bpy
import bmesh

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("design/arms/parts").resolve()))
import bone

bpy.ops.wm.read_factory_settings(use_empty=True)


def solid(part, shape):
    points, faces = {}, []
    for face in shape.faces:
        vertices = face[1] if face[0] == "soft" else face
        loop = []
        for v in vertices:
            xyz = tuple(round(c, 7) for c in part.put(v))
            loop.append(points.setdefault(xyz, len(points)))
        loop = list(dict.fromkeys(loop))
        if len(loop) >= 3:
            faces.append(loop)
    mesh = bpy.data.meshes.new(part.key)
    mesh.from_pydata(list(points), [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(part.key, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


for piece in bone.P:
    if piece.pn.split("@")[0] not in {"AR-160", "AR-161", "AR-164", "AR-169",
                                      "AR-170", "AR-171", "AR-174"}:
        continue
    for part in piece.placed:
        body = solid(part, piece.add[0])
        bpy.context.view_layer.objects.active = body
        for op, shapes in [("UNION", piece.add[1:]), ("DIFFERENCE", piece.cut)]:
            for shape in shapes:
                tool = solid(part, shape)
                mod = body.modifiers.new("Casting", "BOOLEAN")
                mod.object, mod.operation = tool, op
                bpy.ops.object.modifier_apply(modifier=mod.name)
                bpy.data.objects.remove(tool, do_unlink=True)
        assert body.data.polygons, piece.pn
        if piece.pn.startswith("AR-164"):
            for face in body.data.polygons:
                face.use_smooth = face.center.length > .33
        mat = bpy.data.materials.new(piece.mat)
        mat.diffuse_color = {"steel": (.42, .48, .51, 1), "dark": (.09, .12, .15, 1),
                             "ochre": (.8, .36, .045, 1)}[piece.mat]
        mat.metallic, mat.roughness = .64, .37
        body.data.materials.append(mat)

out = Path("game/workshop/assets/rig-kit/arm-mast/bone_fill.glb").resolve()
bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB")
