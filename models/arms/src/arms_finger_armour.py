"""Left finger covers. Dimensions in mm, stations increasing towards the tip."""
import sys
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_finger_armour')


def local(o, p):
    return r.local(o, tuple(c / 1000 for c in p))


def blank(o):
    # Machine the old back before joining its rolled edge.
    part = r.parts[o.name]
    shapes = D.solids(part.piece)[0]
    r.swap(o,build(shapes[0],part.at))
    for shape in shapes[1:-1]:
        r.join(o,build(shape,part.at))


def roll(o):
    part = r.parts[o.name]
    lip = build(D.solids(part.piece)[0][-1],part.at)
    bm = bmesh.new()
    bm.from_mesh(lip)
    bm.normal_update()
    edges = [e for e in bm.edges if e.calc_face_angle(0) > .38]
    bmesh.ops.bevel(bm,geom=edges,offset=.0018,segments=1,affect='EDGES')
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(lip)
    bm.free()
    r.join(o,lip)


def shell(o, profile, half_width, back_bevel, knuckle_depth, bend=None, tip_corner=True):
    """Clip the blank with mitred planes. Profile travels down the outside."""
    blank(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)

    def clip(p, n):
        result = bmesh.ops.bisect_plane(
            bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
            plane_co=local(o, p), plane_no=n.normalized(), dist=0.0000002,
            clear_outer=True)
        rim = [e for e in result['geom_cut']
               if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
        if rim:
            bmesh.ops.holes_fill(bm, edges=rim)

    path = [Vector((x, 140, -t)) for x, t in profile]
    along = [(b-a).normalized() for a, b in zip(path, path[1:]+path[:1])]
    # Break only the two lower corners and the specified steep bend.
    for i, size in ((0, 4), (5, 4), (bend, 6)):
        if i is not None:
            clip(path[i]+along[i]*size, along[i-1]-along[i])

    # Each pair measures across the profile face, then down the flank.
    corner = (16, 16)
    # The finish measures twice the area divided by the perimeter. Short
    # knuckle facets need extra depth to keep wear off the outside.
    knuckle = (12, knuckle_depth)
    slope = (15, 15) if tip_corner else back_bevel
    cuts = [knuckle, slope, back_bevel, (15, 15) if tip_corner else back_bevel,
            corner if tip_corner else None, (3, 3)]
    for sign in (-1, 1):
        side = Vector((0, sign, 0))
        # Let the wide bevel run out beside each driver sleeve.
        seat = profile[0][1]+116
        for end, direction in ((profile[0][1], -1), (profile[-1][1], 1)):
            start = seat+direction*22
            clip(Vector((profile[2][0],140+sign*114,-start)),
                 Vector((1,sign,14/(start-end))))
        for i, cut in enumerate(cuts):
            if cut is None:
                continue
            across, down = cut
            normal = along[i].cross(Vector((0, 1, 0)))
            clip(path[i]+side*(half_width-across), normal*across+side*down)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    if tip_corner:
        # Distal pair in HAND. Blind finish marks, no extra hardware.
        x, t = profile[2][0]/1000, (profile[3][1]-24)/1000
        for y in (.055,.225):
            r.cut(o, r.solid('rod', (x-.002,y,-t), (1,0,0), .004, .008, m=12, on=o))
    roll(o)
    r.holes(o)
    r.paint(o, "K.Frame", lambda p,n: p.z > -profile[0][1]/1000)
    if tip_corner:
        # Carry the dark finger up the vertical walls. Only the cap,
        # its slopes and the bevel catching the light are ivory.
        r.paint(o, 'K.Frame', lambda p,n: n.x < .25)
        r.paint(o, 'K.Frame', lambda p,n: x-.0021 < p.x < x-.0001 and
                (abs(p.y-.14)-.085)**2 + (p.z+t)**2 < .009**2)
        # Darken the two deep bores so the steel heads read in shadow.
        r.paint(o, 'K.Frame', lambda p,n: p.x > .181 and
                (abs(p.y-.14)-.1005)**2 + (p.z+seat/1000)**2 < .010**2)


def first(o):
    shell(o, [(162, 6630), (260, 6630), (310, 6670), (310, 7030),
              (260, 7065), (162, 7065)], 118, (4, 7), 16)


def middle(o):
    shell(o, [(162, 7150), (197, 7150), (230, 7178), (230, 7397),
              (186.7, 7472), (162, 7472)], 118, (4, 7), 16, bend=4)


def mould(o):
    if o.name == "AR-565":
        blank(o)
    else:
        r.body(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=.0002, verts=list(bm.verts), edges=list(bm.edges))
    bm.normal_update()
    zero = Vector(r.local(o,(0,0,0)))
    # Leave the flexible beads and both bearing strips sharp.
    edges = []
    for e in bm.edges:
        a,b = [v.co-zero for v in e.verts]
        if not e.is_convex or e.calc_face_angle(0)<.55:
            continue
        if o.name == 'AR-568' and ((a.x+b.x)/2-.06)**2+((a.z+b.z)/2+6.6)**2 < .03**2:
            continue
        if o.name == 'AR-565' and abs((a.z+b.z)/2+7.623)<.001:
            continue
        edges.append(e)
    bmesh.ops.bevel(bm, geom=edges, offset=.00145, segments=1, affect='EDGES')
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    if o.name == 'AR-568':
        # Hollow only the unsupported roof between the fork tines.
        r.cut(o,r.solid('prism',[(.141,-6.524),(.150,-6.528),(.150,-6.610),
                                 (.141,-6.616)],'y',.074,.206,on=o))
    else:
        roll(o)
    r.holes(o)


r.shape(563, first)
r.shape(564, middle)
r.shape(565, mould)
r.shape(568, mould)
r.plain(568, "smooth spring sides shield the pins", "+Y -Y +X -X")
r.plain(563, 'a calm cover, hidden inside', '+X -X +Y -Y')
r.plain(564, 'a calm cover', '+X')
r.plain(565, 'continuous cheek returns close the tip', '+X +Y -Y')
for number in (563, 564, 565):
    r.as_drawn(number, 'a calm cover of the approved picture')
r.finish(budgets={563: 1600, 564: 1400, 565: 1300})
