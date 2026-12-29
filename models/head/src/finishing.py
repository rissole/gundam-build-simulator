"""Finish exposed stock without running a reducer through drilled holes."""
import bmesh
import math
from mathutils.kdtree import KDTree


def contacts(r, part):
    # Use the same placed copies as the final check, including screw heads.
    if not hasattr(part, 'dots'):
        r.check(part.pn, part.solid.copy())
    points = [*part.dots, *part.under]
    index = KDTree(len(points))
    for i, point in enumerate(points):
        index.insert(point, i)
    index.balance()
    return index if points else None


def machine_blank(mesh, width, index):
    """Retain the bearing lines. Cut the outside of the undrilled blank."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    # A triangulated flat must not clamp the break at every diagonal.
    bmesh.ops.dissolve_limit(bm, angle_limit=.0001, verts=bm.verts, edges=bm.edges)
    bm.normal_update()

    def free(e):
        if not e.is_manifold or e.calc_face_angle_signed(0) < .85:
            return False
        if not index:
            return True
        a, b = (v.co for v in e.verts)
        count = max(1, math.ceil(e.calc_length()/width))
        return all(index.find(a.lerp(b,i/count))[2] > width*1.05
                   for i in range(count+1))

    edges = [e for e in bm.edges if free(e)]
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=width, segments=1,
                        affect='EDGES', clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def clean(mesh):
    # Remove hidden boolean subdivisions on flat stock. Never resample
    # the circumference of a bore or merge across a change of slope.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm, angle_limit=.0001, verts=bm.verts, edges=bm.edges)
    straight = [v for v in bm.verts if len(v.link_edges)==2
                and v.calc_edge_angle(0)>math.pi-.0001]
    if straight:
        bmesh.ops.dissolve_verts(bm, verts=straight)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def reduce_blank(o, target, index):
    """Collapse only before drilling, biasing away from contact lands."""
    import bpy
    mesh = o.data
    count = sum(len(f.vertices)-2 for f in mesh.polygons)
    if count <= target:
        return
    mod = o.modifiers.new('Free faces', 'DECIMATE')
    mod.ratio = target/count
    fixed = o.vertex_groups.new(name='Contacts')
    if index:
        fixed.add([v.index for v in mesh.vertices if index.find(v.co)[2]<.003],
                  1, 'REPLACE')
        mod.vertex_group = fixed.name
        mod.invert_vertex_group = True
        mod.vertex_group_factor = 100
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    o.vertex_groups.clear()


def optical_blank(mesh, faces, local):
    """Keep all 36 points on both seating circles of a ground lens.

    The drawing has five equally spaced radial bands per face. The inner
    bands have just half as much circumference to describe or less.
    Use 18 stations there and join them to the full rim without T joints.
    """
    if len(faces)!=396 or any(len(f)!=4 for f in faces):
        return False
    bm = bmesh.new()
    def vertex(p):
        return bm.verts.new(local(p))
    def cap(offset):
        centre = vertex(faces[offset][0])
        a,b,rim = [[vertex(faces[offset+36*j+i][3]) for i in range(0,36,step)]
                   for j,step in ((1,2),(3,2),(4,1))]
        for i in range(18):
            bm.faces.new([centre,a[i-1],a[i]])
            bm.faces.new([a[i-1],a[i],b[i],b[i-1]])
            j = 2*i
            bm.faces.new([b[i-1],rim[j-2],rim[j-1]])
            bm.faces.new([b[i-1],rim[j-1],b[i]])
            bm.faces.new([b[i],rim[j-1],rim[j]])
        return rim
    front,back = cap(0),cap(180)
    for i in range(36):
        bm.faces.new([front[i-1],front[i],back[i],back[i-1]])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return True
