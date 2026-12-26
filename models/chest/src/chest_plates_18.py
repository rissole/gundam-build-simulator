"""Moulded seals and anti-rattle rubber. Section dimensions in mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from math import atan2, sin, cos, pi

r = Run('chest_plates_18')
r.as_drawn(944, 'The post bears the whole height and both long edges register against the skins.')
r.as_drawn('349-F', 'Reversible 2 mm washer sheet between the ivory corner and its cover.')
r.as_drawn('349-E', 'The sill rubber must pass the skin on insertion and bear on the full width of the bar.')
r.plain('349-E', 'Both faces of the sill need full contact around the peg slots and the screw line.', '-Y +Y')
r.plain('349-F', 'Either cheek bears on the corner pressing, according to the hand.', '-Y +Y')


def finish(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for edge in bm.edges:
        if edge.calc_face_angle(0) > rad(17):
            edge.smooth = False
    if folded(o.data):
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    assert triangles(o.data) <= .95*r.limit(o.name), triangles(o.data)


def sweep(o, rows, loop=False, bias=False):
    """One closed profile carried between stations, including the mitres."""
    bm = bmesh.new()
    paths = [[bm.verts.new(r.local(o, [v/1000 for v in p])) for p in row]
             for row in rows]
    for a, b in zip(paths, paths[1:] + (paths[:1] if loop else [])):
        assert len(a) == len(b)
        for i in range(len(a)):
            bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
    if not loop:
        for end in (paths[0], paths[-1]):
            if bias:
                # Divide the square end of the strip from the slant cut.
                bm.faces.new(end[2:-3])
                bm.faces.new(end[-4:]+end[:3])
            else:
                bm.faces.new(end)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    m = bpy.data.meshes.new('Seal')
    bm.to_mesh(m)
    bm.free()
    r.swap(o, m)
    if folded(m):
        finish(o)


def blank_corners(o):
    r.body(o)
    at = r.parts[o.name].at
    return [tuple((at[i]+v.co[i])*1000 for i in range(3)) for v in o.data.vertices]


def rain_seal(o):
    # The heel locates in the back plate channel. Both working faces
    # stay at their drawn height. Tuck in the cheeks for compression.
    a = rad(4)
    def corner(sx, sz, d, t):
        h = (1654-d if sz > 0 else d)
        return (sx*(582.5-d), 1999.3+h*sin(a)+t*cos(a), 12873.7+h*cos(a)-t*sin(a))

    cheek = [(.75, 0), (.75, .65), (4.7, 3.65), (4.7, 4.05),
             (.75, 7.05), (.75, 7.7)]
    section = cheek + [(17-d,t) for d,t in reversed(cheek)]
    sweep(o, [[corner(sx, sz, d, t) for d, t in section]
              for sx, sz in [(-1,-1), (1,-1), (1,1), (-1,1)]], loop=True)
    finish(o)


def edge_trim(o):
    # Both Y faces are lands, one on each hand. Opposed compression
    # grooves in the free edges follow the rake of the armour.
    section = [(.8, 0), (0, .8), (0, 5.1), (1.05, 6.1), (3.8, 6.1)]
    section += [(3.8+1.15*cos(rad(q)), 7.25+1.15*sin(rad(q)))
                for q in range(-75,91,15)]
    section += [(1.05,8.4), (0,9.4), (0,13.7), (.8,14.5)]
    rows = []
    points = blank_corners(o)
    for z in (13140, 14760):
        xs = [x for x,y,h in points if abs(h-z) < .1]
        rows.append([(min(xs)+u,1120+v,z) for u,v in section] +
                    [(max(xs)-u,1120+v,z) for u,v in reversed(section)])
    sweep(o, rows)
    finish(o)


def lip(o, along, width, gauge, end, reach):
    """Follow the actual slant of a strip. Across the edge a flexible
    neck opens to a bevelled bead, kept inside the two bearing planes.
    The bead is cut back on a bias at either end."""
    points = blank_corners(o)
    points.sort(key=lambda p: p[along])
    rows = []
    for side, corners in [(1, points[:4]), (-1, points[4:])]:
        corners.sort(key=lambda p: end*p[width])
        a,b = sorted(corners[:2], key=lambda p: p[gauge])
        c,d = sorted(corners[2:], key=lambda p: p[gauge])
        span = abs(c[width]-a[width])
        def place(u, t):
            w = 1+u/span
            p = [(1-t)*(x+w*(z-x))+t*(y+w*(v-y))
                 for x,y,z,v in zip(a,b,c,d)]
            p[along] += side*max(0, u)*1.6
            return p
        line = [(-span, .21), (-span+.65, 0), (0, 0), (.45, .07),
                (1.1, .07), (1.55, 0), (reach-.6, 0), (reach, .2),
                (reach, .72), (reach-.72, .96), (2.05, .96), (1.1, .59),
                (0, .59), (0, 1), (-span+.65, 1), (-span, .79)]
        if along == 2:
            # Flat tab roots on the web, out to the first shoulder.
            line[3:5] = [(1.4, .07)]
            line[4] = (1.95, 0)
            line[-5] = (1.4, .59)
        rows.append([place(u,t) for u,t in line])
    sweep(o, rows, bias=True)
    r.holes(o)
    finish(o)


def post_strip(o):
    sheet(o, .72)


def roof_strip(o):
    lip(o, 1, 0, 2, -1, 3.5)


def sheet(o, radius):
    # Die-cut stock. Ease the perimeter before punching, keeping each
    # bore and the rectangular sill windows square through the gauge.
    r.body(o)
    broken(o, radius/1000)
    r.holes(o)
    finish(o)


def web_strip(o):
    # Continue the web's oblique faces toward the tunnel. The opposite
    # edge must stay clear of the returns on both face plates.
    lip(o, 2, 0, 1, -1, 5.2)
    # Leave tabs only where the inner and middle cam lugs and hooks
    # miss the edge through the full 50 mm drop, in either orientation.
    for low, high in [(13320,13465), (13555,13975), (14105,14525), (14615,14760)]:
        r.cut(o, r.solid('box', .69, .7046, 2.1, 2.25, low/1000, high/1000, on=o))
    finish(o)


def sill(o):
    sheet(o, .46)


def corner_sheet(o):
    sheet(o, .44)


# Each rib keeps a full strip from screw to screw. The projecting
# edge is uphill, clear of the skin below, even at the large foot bores.
def nose_rib(o):
    lip(o, 0, 2, 1, 1, 3.6)


def hanger_rib(o):
    lip(o, 0, 2, 1, 1, 3.6)


def top_rib(o):
    lip(o, 0, 2, 1, 1, 3.6)


def foot_rib(o):
    lip(o, 0, 2, 1, 1, 3.4)


def core_cord(o):
    # Take every angular station from the design, including the two
    # end cuts. Preserve the square foot and crown the exposed side.
    base = sorted([(x,z) for x,y,z in blank_corners(o) if y > -1025],
                  key=lambda p: atan2(p[1]-11950, p[0]))
    rows = []
    for i in range(0, len(base), 2):
        (x,z),(X,Z) = sorted(base[i:i+2])
        section = [(0,-1024), (1,-1024)]
        section += [(.5+.5*cos(rad(q)), -1033-3*sin(rad(q))) for q in range(0,181,30)]
        rows.append([(x+(X-x)*u,y,z+(Z-z)*u) for u,y in section])
    sweep(o, rows)
    finish(o)


r.shape('895-C', rain_seal)
r.shape(944, post_strip)
r.shape(928, roof_strip)
r.shape('918-C', edge_trim)
r.shape('918-D', web_strip)
r.shape('349-E', sill)
r.shape('349-C', nose_rib)
r.shape('349-B', hanger_rib)
r.shape('349-A', top_rib)
r.shape(161, core_cord)
r.shape('349-F', corner_sheet)
r.shape('349-D', foot_rib)
r.finish()
