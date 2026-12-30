"""Export missing arm cart hardware as indexed triangles in seat coordinates.
From repository root use blender -b -P game/workshop/tools/author_bone.py.
"""
import json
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



def casting(row, piece, part):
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

    row["points"] = [[round(x,7) for x in (v.co.x,v.co.z,-v.co.y)] for v in body.data.vertices]
    row["faces"] = [list(reversed(f.vertices[:])) for f in body.data.loop_triangles]



if __name__ == "__main__":
    import lines
    import kit

    root = Path("game/workshop/assets/arms")
    ledger = json.loads((root/"rest/arm-rest.json").read_text())
    rows = []
    for page in ledger["order"][:16]:
        sub = lines.SUB if page["key"]=="lines.1" else bone.SUB
        parts = [p for p in sub.pieces if p.page==page["page"]]
        placements = [(p,q) for p in parts for q in p.placed]
        for uid,(piece,part) in zip(page["slots"],placements):
            seat = ledger["pieces"][uid]
            assert seat["family"]==kit.short(piece.pn) and seat["seat"]==part.key
            row = dict(uid=uid, page=page["key"], name=seat["name"], centre=seat["centre"], way=seat["way"])
            rows.append(row)
            if uid.startswith("AR-") and not uid.startswith("AR-351"):
                continue
            casting(row, piece, part)

    assert len(rows)==165
    (root/"bone.json").write_text(json.dumps(rows,ensure_ascii=False,separators=(",",":"))+"\n")
