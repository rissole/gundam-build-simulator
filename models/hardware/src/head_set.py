"""Head hardware. Keep the design poses on the nodes, like the other head GLBs.

The head's kit rotates copies (including nested groups) and reflects some.
Use the common threaded meshes for standard fasteners. Preserve shoulders,
slots, cross holes and flanges on the special fasteners from their own solids.
"""
from pathlib import Path
from collections import Counter

import bpy
from mathutils import Matrix, Vector
from chest import boolean, build, is_closed, save, skin, triangles

SPECIAL = {f"HD-{i}" for i in (
    208, 512, 513, 522, 544, 580, 583, 603, 607, 610, 611, 640, 641,
    668, 669, 692, 710, 721, 733, 735, 740, 745, 772, 795)}
EXACT = SPECIAL | {"D-08110", "P-3016", "G-10008", "H-10020", "R-5012"}


def profile(D, p):
    add, cut = D.solids(p)
    origin = [(a+b)/2 for a, b in zip(p.placed[0].piece.add[0].lo, p.placed[0].piece.add[0].hi)]
    body, *rest = [build(a, origin) for a in add]
    if rest:
        boolean(body, rest, "UNION")
    if cut:
        boolean(body, [build(a, origin, True) for a in cut], "DIFFERENCE")
    # The box plug is the same connector turned a quarter turn.
    basis = Matrix.Identity(3)
    if p.pn in ("HD-733@b", "HD-735@b"):
        basis = Matrix.Rotation(1.5707963267948966, 3, 'Z')
        body.transform(basis.transposed().to_4x4())
    return body, origin, basis


def generate(D, run, homes, measure, make):
    import importlib
    root = Path(D.ROOT) / 'models/hardware'
    sub = [*D.SUBS.values(), importlib.import_module("range").SUB]
    count, meshes = Counter(), {}
    for group in sub:
        for p in group.pieces:
            pn = D.kit.short(p.pn)
            if pn not in EXACT and pn.split('-')[0] not in {'D','H','L','N','C','W'}:
                continue
            key = p.pn if pn in EXACT else pn
            if pn in EXACT:
                mesh, origin, basis = profile(D, p)
            else:
                s = measure(D, p)
                assert s, p.pn
                origin = s["at"]
                up = -s["way"] if s["kind"] in "HL" else s["way"]
                basis = up.to_track_quat('Z', 'Y').to_matrix()
                s.update(at=Vector((0,0,0)), way=Vector((0,0,-1 if s["kind"] in "HL" else 1)))
                if key not in meshes:
                    mesh = make(s, pn)
                    home = make(s, pn+"__home", True)
                    home.materials.append(run.stuff(D.finish(p)[1]))
                    item = bpy.data.objects.new(home.name, home)
                    homes.objects.link(item)
                    item['part_id'] = pn
                    skin(item, fine=True, chips=False)
            if key not in meshes:
                assert is_closed(mesh), key
                mesh.name = key
                mesh.materials.append(run.stuff(D.finish(p)[1]))
                meshes[key] = mesh
                print("ok", key, triangles(mesh), flush=True)
            for q in p.placed:
                count[pn] += 1
                turn = Matrix(q.rot) @ basis
                name = f"{pn}__{count[pn]:03}"
                shape = key
                if turn.determinant() < 0:
                    flip = Matrix.Diagonal((-1,1,1))
                    turn = turn @ flip
                    if pn in EXACT:
                        shape += "-mirrored"
                        if shape not in meshes:
                            mirrored = meshes[key].copy()
                            mirrored.name = shape
                            mirrored.transform(flip.to_4x4())
                            mirrored.flip_normals()
                            meshes[shape] = mirrored
                item = bpy.data.objects.new(name, meshes[shape])
                run.group.objects.link(item)
                item.matrix_world = Matrix.Translation(q.put(origin)) @ turn.to_4x4()
                item['part_id'] = pn
                item['instance_id'] = name
                if item.data.users == 1:
                    skin(item, fine=True, chips=False)
    save(str(root/'head.blend'))
    bpy.ops.export_scene.gltf(filepath=str(root/'output/head.glb'), export_format='GLB',
                              export_extras=True, export_image_format='NONE')
    print('PASS hardware head', len(count), 'numbers', sum(count.values()), 'seats')
