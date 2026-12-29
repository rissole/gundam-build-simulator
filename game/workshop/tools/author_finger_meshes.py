"""blender -b --factory-startup --python-exit-code 1 -P game/workshop/tools/author_finger_meshes.py

Only the seats without delivered meshes. Use the designer's faces and bore cuts.
"""
import sys
from pathlib import Path
import bpy
import bmesh

sys.dont_write_bytecode = True
GAME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GAME.parents[1]/"design/arms/parts"))
import finger
import kit

bpy.ops.wm.read_factory_settings(use_empty=True)


def solid(shape, seat, centre):
    mesh = bmesh.new()
    vertices = {}
    for face in shape.faces:
        loop = []
        for point in face[1] if face[0] == "soft" else face:
            key = tuple(round((a-b)*1000, 6) for a,b in zip(seat.put(point),centre))
            if key not in vertices:
                vertices[key] = mesh.verts.new(key)
            if vertices[key] not in loop:
                loop.append(vertices[key])
        if len(loop) >= 3 and not mesh.faces.get(loop):
            mesh.faces.new(loop)
    bmesh.ops.recalc_face_normals(mesh, faces=list(mesh.faces))
    data = bpy.data.meshes.new("Drawing")
    mesh.to_mesh(data)
    mesh.free()
    obj = bpy.data.objects.new("Drawing", data)
    bpy.context.collection.objects.link(obj)
    return obj


def draw(seat, name):
    centre = [(a+b)/2 for a,b in zip(seat.lo,seat.hi)]
    p = seat.piece
    body = solid(p.add[0],seat,centre)
    bpy.context.view_layer.objects.active = body
    for op, shapes in (("UNION",p.add[1:]),("DIFFERENCE",p.cut)):
        for shape in shapes:
            tool = solid(shape,seat,centre)
            mod = body.modifiers.new("Design", "BOOLEAN")
            mod.operation, mod.object = op,tool
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(tool,do_unlink=True)
    assert body.data.polygons[:], name
    for v in body.data.vertices:
        v.co *= .001
    body.name = body["instance_id"] = name
    body["part_id"] = kit.short(p.pn)


def drawings():
    for page in finger.SUB.pages[:-1]:
        for p in finger.SUB.on(page):
            if kit.short(p.pn) in {"AR-"+str(n) for n in (550,551,552,553,555,562,563,564,565,568)}:
                continue
            for i,q in enumerate(p.placed):
                yield q, p.pn.replace("@","_")+"__"+str(i)


if __name__ == "__main__":
    for q,name in drawings():
        draw(q,name)
    path = GAME/"assets/arms/drawings.glb"
    path.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_extras=True, export_texcoords=False)
