"""Cutters in the part drawing's axes, millimetres and degrees."""
import math
from curved import broken, rings


class Mill:
    @classmethod
    def on(cls, run, obj):
        """Cut a body already turned and drilled by the run."""
        mill = cls.__new__(cls)
        mill.r, mill.o = run, obj
        return mill

    def __init__(self, run, obj, bevel):
        self.r, self.o = run, obj
        run.body(obj)
        if bevel:
            dressed(obj, bevel / 1000) if bevel >= 2 else broken(obj, bevel / 1000)
        if obj.name in ('AR-725','AR-728'):
            trim_rims(obj,.002)
        run.holes(obj)

    def box(self, *bounds):
        self.r.cut(self.o, self.r.solid('box', *(x / 1000 for x in bounds), on=self.o))

    def tube(self, a, b, inner, outer, x=0, y=0, axis=(0, 0, 1)):
        start = tuple((v + a*d)/1000 for v, d in zip((x, y, 0), axis))
        self.r.cut(self.o, self.r.solid('rod', start, axis, (b-a)/1000,
                                       outer/1000, r0=inner/1000, on=self.o))

    def sweep(self, a, b, sections):
        tool = rings(self.r, self.o, [[(*xy, z) for xy in sections] for z in (a, b)],
                     lambda *p: tuple(x/1000 for x in p))
        self.r.cut(self.o, tool)

    def radial(self, a, b, x, end, y, side, angle):
        t = math.radians(angle)
        c, s = math.cos(t), math.sin(t)
        self.sweep(a, b, [(u*c-v*s, v*c+u*s) for u, v in
                          ((x,y), (end,y), (end,side), (x,side))])

    def bays(self, a, b, inner, outer, width, count, start=0, steps=5):
        for j in range(count):
            mid = start+360*j/count
            angles = [math.radians(mid+width*(i/steps-.5)) for i in range(steps+1)]
            self.sweep(a, b, [(r*math.cos(t), r*math.sin(t))
                              for r, arc in ((inner,angles), (outer,reversed(angles))) for t in arc])


def fold_edges(obj, width):
    """Bevel long convex folds without letting small guide edges clamp the entire sheet."""
    import bmesh
    from chest import is_closed, folded, volume
    mesh = obj.data
    for minimum in (.055, .12, .24):
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.dissolve_limit(bm,angle_limit=.0001,verts=list(bm.verts),edges=list(bm.edges))
        bm.normal_update()
        edges = [e for e in bm.edges if e.calc_length() >= minimum and e.calc_face_angle_signed(0) > .34
                 and min(t.calc_length() for v in e.verts for t in v.link_edges) > width*1.6]
        bmesh.ops.bevel(bm,geom=edges,offset=width,segments=1,affect='EDGES',clamp_overlap=False)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        candidate = mesh.copy()
        bm.to_mesh(candidate)
        bm.free()
        candidate.update()
        if is_closed(candidate) and not folded(candidate) and .96 < volume(candidate)/volume(mesh) < 1.001:
            obj.data = candidate
            return
    broken(obj,width)


def dressed(obj, width):
    """Break continuous convex rims, including short segments of round edges."""
    import bmesh
    from chest import is_closed, folded, volume
    mesh = obj.data
    for scale in (1, .75, .5):
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.000005)
        bmesh.ops.dissolve_limit(bm, angle_limit=.0005, verts=list(bm.verts), edges=list(bm.edges))
        bm.normal_update()
        offset = width*scale
        edges = [e for e in bm.edges if e.calc_face_angle_signed(0) > .8 and
                 all(t.calc_length() > offset*1.3 for v in e.verts for t in v.link_edges if t != e)]
        bmesh.ops.bevel(bm, geom=edges, offset=offset, segments=1, affect='EDGES',
                        clamp_overlap=False)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>3])
        candidate = mesh.copy()
        bm.to_mesh(candidate)
        bm.free()
        candidate.update()
        if is_closed(candidate) and not folded(candidate) and .96 < volume(candidate)/volume(mesh) < 1.001:
            obj.data = candidate
            return
    fold_edges(obj,width)


def trim_rims(obj, width):
    """Cut independent chamfers where a short adjacent edge jams a bevel."""
    import bmesh
    from chest import build, boolean
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    tools = []
    for edge in bm.edges:
        if edge.calc_length() < .036 or edge.calc_face_angle_signed(0) <= 1:
            continue
        a,b = (v.co for v in edge.verts)
        direction = (b-a).normalized()
        n,m = (f.normal for f in edge.link_faces)
        outside = (n+m).normalized()
        across = (n-m).normalized()
        depth = width*abs(n.dot(across))
        # Stop short of the mitres. The ends of the tool stay clear of
        # the neighbouring fold and leave the corner datum intact.
        vertices = [tuple(p + direction*t + outside*d + across*w)
                    for p,t in ((a,width*1.5),(b,-width*1.5))
                    for d in (-depth,width)
                    for w in (-width*1.3,width*1.3)]
        tools.append(build(('hull',vertices),(0,0,0)))
    bm.free()
    if tools:
        boolean(obj.data, tools, 'DIFFERENCE')


def compact(obj, limit, protect):
    """Collapse the shortest splits on a drilled casting before its fit checks."""
    import bpy
    from chest import triangles
    count = triangles(obj.data)
    if count <= limit:
        return
    modifier = obj.modifiers.new('Casting', 'DECIMATE')
    group = obj.vertex_groups.new(name='Free surfaces')
    group.add([v.index for v in obj.data.vertices if not protect(v.co+obj.location)],1,'REPLACE')
    modifier.vertex_group = group.name
    modifier.vertex_group_factor = 1000
    modifier.ratio = limit/count
    modifier.use_collapse_triangulate = True
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    obj.modifiers.remove(modifier)
    obj.vertex_groups.remove(group)
    obj.data = mesh
