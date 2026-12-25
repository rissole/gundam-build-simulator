"""Finish one built part: smooth shading, Detail UVs and wear masks. Call skin(o) last,
once per mesh, from Blender with models/kit/src on sys.path.

  from skin import skin, material
  skin(o, fine=True)            # new models: on small parts the grain and the wear shrink with the part

finish.py decides "edge" by the size of each facet, so a round or cut face made of narrow
facets was worn all over, and one dark corner streaked across a whole flat. Here facets that
meet at under 17 degrees count as one face: only narrow broken edges between two faces wear,
and a dark corner stays on facets that end within 40 mm of it: on longer ones it drew the
triangles, as spokes round a boss or a dark wedge across a flat. Give rounds 24 sides or more.
K.Copper, K.CoreGlow and K.CoreGlass come from here too, the same in every file.

The surface picture is one size, 0.5 m a repeat, so on a part the size of a thumb its grain read as
hammer marks and its chips as blisters. fine=True keeps the picture in step with the part: one whose
second longest side is under FULL wears it, and its edge and corner widths, as if it were that big. A long
slim part, a rail of 40 mm and 1.6 m, still has the edges of a big one: they wear up to a width that goes by its length. The
height of the relief shrinks with the square of that share, or a small turned part would only be a rough
casting in miniature; the square is COLOR_0's alpha, 1 on everything else, read here and in the game
(robot_kit_finish.gdshader). chips=False keeps bright chips off what can't lose paint: red rubber, foam.
"""
import math

JOIN, SHARP = .30, .53      # rad: one face below JOIN; shaded as an edge from SHARP
BROKEN = .0075              # m: widest broken edge that wears
LONG = .4                   # m: with fine=True a part this long wears them up to BROKEN, a shorter one in proportion, however slim it is
NOT_AN_EDGE = 1.35          # rad: past this a face is a side, not a broken edge
FULL = .18                  # m: from this second longest side up, the surface picture at its own size

# colour in sRGB hex, metallic, roughness, emission strength, viewport alpha, and the finish of kit.blend
# whose dust, grain and chips it wears (none: plain)
EXTRA = {
    'K.Copper': ('aa6840', 1, .38, 0, 1),       # copper right through: never flecked
    'K.CoreGlow': ('f59a0a', 0, .6, .6, 1),     # the frosted arc tube: opaque, lights up
    'K.CoreGlass': ('f59a0a', 0, .25, 0, .35),  # clear amber glass
    'K.Glass': ('cfdad8', 0, .12, 0, .2),       # clear glass: whole parts only, with something behind them
    'K.BlueGlass': ('12303f', 0, .08, 0, 1),    # dark display glass: clean, and not see-through
    'K.Leather': ('4a3024', 0, .6, 0, 1, 'K.Rubber'),       # brown padding: never flecked
    'K.MotorGreen': ('3a5e4b', .08, .45, 0, 1, 'K.Grey'),   # paint of small electric things
}


def masks(co, faces, cavity=0.0, widest=BROKEN):
    """Per face, per corner (wear, cavity, grime). co: points in metres; faces: index lists; widest: broken edge that wears, m."""
    sub = lambda a, b: (a[0]-b[0], a[1]-b[1], a[2]-b[2])
    dot = lambda a, b: a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
    cross = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
    normal, area, sides = [], [], {}
    for i, f in enumerate(faces):
        n = (0, 0, 0)
        for a, b in zip(f, f[1:]+f[:1]):
            c = cross(sub(co[a], co[f[0]]), sub(co[b], co[f[0]]))
            n = (n[0]+c[0], n[1]+c[1], n[2]+c[2])
            sides.setdefault((min(a, b), max(a, b)), []).append((i, a, b))
        size = math.sqrt(dot(n, n))
        area.append(size/2)
        normal.append(tuple(v/(size or 1) for v in n))
    group = list(range(len(faces)))

    def find(i):
        while group[i] != i:
            group[i] = group[group[i]]
            i = group[i]
        return i
    bends = []                  # (length, signed angle, edge, faces); convex is positive
    for edge, use in sides.items():
        if len(use) != 2:
            continue
        (i, a, b), (j, _, _) = use
        along = sub(co[b], co[a])
        turn = cross(normal[i], normal[j])
        angle = math.atan2(math.sqrt(dot(turn, turn)), dot(normal[i], normal[j]))
        angle = math.copysign(angle, dot(turn, along))
        if abs(angle) < JOIN:
            group[find(i)] = find(j)
        else:
            bends.append((math.sqrt(dot(along, along)), angle, edge, (i, j)))
    whole, around, broken = {}, {}, {}
    for i, a in enumerate(area):
        whole[find(i)] = whole.get(find(i), 0)+a
    hollow, dark = {}, {}       # (face, corner) -> the concave edges there; how dark that corner is
    for length, angle, (a, b), pair in bends:
        for i in pair:
            g = find(i)
            around[g] = around.get(g, 0)+length
            if 0 < angle < NOT_AN_EDGE:
                broken[g] = broken.get(g, 0)+length
            if angle < 0:
                line = tuple(v/(length or 1) for v in sub(co[b], co[a]))
                for v in (a, b):
                    hollow.setdefault((g, v), []).append((line, -angle))
    # Every triangle of a face shares its corner's darkness, or the edge comes out as saw teeth.
    reach = {}
    for i, f in enumerate(faces):
        for v in f:
            edges = hollow.get((find(i), v))
            if edges:
                far = max(min(math.sqrt(dot(c, c)) for c in (cross(line, sub(co[w], co[v])) for line, _ in edges)) for w in f)
                reach[find(i), v] = max(reach.get((find(i), v), 0), far)
    for key, edges in hollow.items():
        dark[key] = max(angle for _, angle in edges)*.42*max(0, min(1, (.04-reach[key])/.03))
    out = []
    for i, f in enumerate(faces):
        g = find(i)
        edge = around.get(g, 0) > 0 and 2*whole[g]/around[g] < widest and broken.get(g, 0) > .7*around[g]
        wear = 1.0 if edge else .08
        row = []
        for v in f:
            ao = min(1, cavity+dark.get((g, v), 0))
            x, y = co[v][0], co[v][1]
            row.append((wear, ao, max(0, min(1, .12+.45*ao+.21*wear+.09*math.sin(x*34+y*57)))))
        out.append(row)
    return out


def corner_normals(bm):
    """One normal per face corner. Each flat weighs with its whole area, however many triangles it is cut
    into; weighed one by one, slivers let a rounded edge bend the light across the flat beside it."""
    bm.faces.index_update()
    flat, size = [-1]*len(bm.faces), []
    for start in bm.faces:
        if flat[start.index] >= 0:
            continue
        flat[start.index], todo, total = len(size), [start], 0
        while todo:
            f = todo.pop()
            total += f.calc_area()
            for e in f.edges:
                for g in e.link_faces:
                    if flat[g.index] < 0 and e.is_manifold and g.normal.dot(start.normal) > .99999:
                        flat[g.index] = len(size)
                        todo.append(g)
        size.append(total)
    out = {}
    for v in bm.verts:
        left = set(v.link_faces)
        while left:                                     # faces round the vertex, up to its sharp edges
            fan, todo = set(), [left.pop()]
            while todo:
                f = todo.pop()
                fan.add(f)
                for e in f.edges:
                    if e.smooth and v in e.verts:
                        for g in e.link_faces:
                            if g in left:
                                left.discard(g)
                                todo.append(g)
            n = sum(({flat[f.index]: f.normal*size[flat[f.index]] for f in fan}).values(), v.normal*0)
            n = n.normalized() if n.length else v.normal
            for f in fan:
                out[f.index, v.index] = n.copy()
    return [out[f.index, v.index] for f in bm.faces for v in f.verts]


def share(points):
    """How much smaller than its own size a part this big wears the surface picture; 1 from FULL up."""
    return min(1, max(.04, sorted(max(a)-min(a) for a in zip(*points))[1]/FULL))


def relief(m):
    """The bump's height times COLOR_0's alpha, in a material made before the alpha meant anything."""
    tree = m.node_tree if m else None
    for n in list(tree.nodes) if tree else ():
        if n.type == 'BUMP' and not n.inputs['Distance'].is_linked:
            t = tree.nodes.new('ShaderNodeMath')
            t.operation, t.inputs[1].default_value = 'MULTIPLY', n.inputs['Distance'].default_value
            tree.links.new(next(k for k in tree.nodes if k.type == 'VERTEX_COLOR').outputs['Alpha'], t.inputs[0])
            tree.links.new(t.outputs[0], n.inputs['Distance'])


def skin(o, cavity=0.0, fine=False, chips=True):
    import bpy
    import bmesh
    from finish import finish
    m = o.data
    a = share([tuple(v.co) for v in m.vertices]) if fine else 1
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = e.is_manifold and e.calc_face_angle() < SHARP
    normals = corner_normals(bm)
    bm.to_mesh(m)
    bm.free()
    finish(m)                   # Detail UVs; its masks are replaced here
    if a < 1:
        for uv in m.uv_layers['Detail'].data:
            uv.uv = uv.uv/a
        for k in m.materials:
            relief(k)
    points = [tuple(v.co/a) for v in m.vertices] if a < 1 else [tuple(v.co) for v in m.vertices]
    long = a*max(max(c)-min(c) for c in zip(*points))
    rows = masks(points, [list(p.vertices) for p in m.polygons], cavity, BROKEN*max(1, min(1, long/LONG)/a) if fine else BROKEN)
    layer = m.color_attributes['COLOR_0'].data
    for p, row in zip(m.polygons, rows):
        for i, mask in zip(p.loop_indices, row):
            layer[i].color = (mask[0] if chips else 0, *mask[1:], a*a)
    m.update()
    m.normals_split_custom_set(normals)


def like(name, source, rgb, metal, rough):
    """A finish of kit.blend under a new name, with its own colour, metallic and roughness."""
    import os
    import bpy
    m = bpy.data.materials.get(name)
    if not m:
        first = bpy.data.materials.get(source)
        if first:
            m = first.copy()
        else:
            kit = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit.blend')
            with bpy.data.libraries.load(os.path.normpath(kit)) as (_, wanted):
                wanted.materials = [source]
            m = wanted.materials[0]
        m.name = name
        m.asset_clear()
    node = m.node_tree.nodes
    node['Mix (Legacy)'].inputs['Color1'].default_value = (*rgb, 1)
    node['Math.006'].inputs[2].default_value = metal
    grain = node['Math.007'].inputs
    grain[2].default_value = rough-grain[1].default_value/2
    m.diffuse_color, m.metallic, m.roughness = (*rgb, 1), metal, rough
    return m


def material(name):
    """One of EXTRA, made once and the same in every file."""
    import bpy
    hexa, metal, rough, glow, alpha, *source = EXTRA[name]
    rgb = tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(hexa))
    if source:
        return like(name, source[0], rgb, metal, rough)
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    p = tree.nodes.new('ShaderNodeBsdfPrincipled')
    tree.links.new(p.outputs[0], tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    m.diffuse_color, m.metallic, m.roughness = (*rgb, alpha), metal, rough
    for key, value in (('Base Color', (*rgb, 1)), ('Metallic', metal), ('Roughness', rough),
                       ('Alpha', alpha), ('Emission Color', (*rgb, 1)), ('Emission Strength', glow)):
        p.inputs[key].default_value = value
    return m
