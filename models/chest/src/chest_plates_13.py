"""Display frames, optical stacks and inner door sheet. Robot millimetres."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from math import atan2, ceil, copysign, cos, pi, sin, tan

r = Run('chest_plates_13')

for number in (669, 686):
    r.as_drawn(number, 'Parallel optical glass with polished edges under the snap clips.')
    r.plain(number, 'Both optical faces must stay flat across the picture.', '-X +X')
r.as_drawn(664, 'The copper strip beds on the channel and wipes both tile contacts.')
# The sheet and lens travel from the same side on s-glass. The lens
# closes the opening after the sheet is down. Keep all seated checks.
r.together(667, 'Lay the spreader on the tiles before seating the seal and clipping in the glass.')


def split_folds(o):
    if folded(o.data):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def finish(o, *seats):
    split_folds(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for edge in bm.edges:
        if edge.calc_face_angle(0) > 17*pi/180:
            edge.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

    def ground(p, n):
        for side, plane in seats:
            i = 'XYZ'.index(side[1])
            if n[i]*(1 if side[0] == '+' else -1) > .9999 and abs(p[i]*1000-plane) < .05:
                return True
        return False

    if seats:
        r.paint(o, 'K.Steel', ground)


def rect(a, b, c, d):
    return [(a,c), (b,c), (b,d), (a,d)]


def path(line, radius, steps):
    """CCW tangent points and outward normals, with fixed arc centres."""
    def bearing(a, b):
        return atan2(b[1]-a[1], b[0]-a[0])

    for i,(x,y) in enumerate(line):
        a = bearing(line[i-1], line[i])
        b = bearing(line[i], line[(i+1) % len(line)])
        sweep = (b-a+pi) % (2*pi)-pi
        if not radius:
            mid = a+sweep/2
            yield x, y, sin(mid)/cos(sweep/2), -cos(mid)/cos(sweep/2)
            continue
        rad = copysign(radius, sweep)
        run = rad*tan(sweep/2)
        cx = x-run*cos(a)-rad*sin(a)
        cy = y-run*sin(a)+rad*cos(a)
        count = max(1, ceil(abs(sweep)*2*steps/pi-1e-8))
        for j in range(count+1):
            t = a+sweep*j/count
            nx, ny = sin(t), -cos(t)
            yield cx+rad*nx, cy+rad*ny, nx, ny


def loft(o, rows, forward):
    """Travel along the cross product of the outline axes for forward = 1."""
    n = len(rows[0])
    assert all(len(row) == n for row in rows)
    verts = [r.local(o, p) for row in rows for p in row]
    faces = [list(reversed(range(n))), list(range(len(verts)-n, len(verts)))]
    for k in range(0, len(verts)-n, n):
        for i in range(n):
            a, b = k+i, k+(i+1)%n
            faces.append([a,b,b+n,a+n])
    if forward < 0:
        faces = [f[::-1] for f in faces]
    die = bpy.data.meshes.new('section')
    die.from_pydata(verts, [], faces)
    die.update()
    return die


def field(o, side, station, room, depth, radius, draft, steps=8,
          clip=0, raised=False, inset_mm=0):
    """Room at the work surface. Continue the die's slope through the skin."""
    axis = 'XYZ'.index(side[1])
    inward = 1 if side[0] == '-' else -1

    def xyz(u,v,d=0):
        p = [u,v]
        p.insert(axis, station+inward*d)
        return tuple(a/1000 for a in p)

    line = clipped(rect(*room), clip) if isinstance(room, tuple) else turned(room)
    u,U = min(x for x,y in line), max(x for x,y in line)
    v,V = min(y for x,y in line), max(y for x,y in line)
    f = Face(xyz(u,v), xyz(U,v), xyz(U,V), xyz(u,V), inside=xyz(u,v,1))
    outline = list(path(line, radius, steps))
    levels = [(-depth,draft), (1,-draft/depth)] if raised else [
        (-10,-10*draft/depth), (depth,draft)]
    rows = [[f.at((x-u-nx*(inset_mm+s))/1000, (y-v-ny*(inset_mm+s))/1000, d/1000)
             for x,y,nx,ny in outline] for d,s in levels]
    # YZ, XZ and XY face +X, -Y and +Z respectively.
    die = loft(o, rows, inward*(-1 if axis == 1 else 1))
    split_folds(o)
    if raised:
        r.join(o, die)
    else:
        r.cut(o, die)
    split_folds(o)


def press(o, side, station, line, radius, steps=8, clip=0):
    # 4 mm sheet. Turn the shoulder out first, then follow the same
    # centres with the smaller die. The flat crown retains 6.25 mm.
    back = ('-' if side[0] == '+' else '+') + side[1]
    field(o, side, station, line, 7.5, radius, 7, steps, clip, raised=True)
    field(o, back, station+(-4 if side[0] == '+' else 4), line,
          5.25, radius, 5, steps, clip, inset_mm=6)


def inner_sheet(o):
    # Draw towards the pads, in the space between their two pairs.
    # The lower swage forks round the projecting stud at (0, 13428).
    lower = [(-416,13412), (-356,13352), (-114,13352), (-61,13486),
             (61,13486), (114,13352), (356,13352), (416,13412),
             (416,13562), (-416,13562)]
    press(o, '-Y', 1004, lower, 32, 10)
    press(o, '-Y', 1004, (-416,416,13646,13855), 36, 12, (0,0,78,78))
    finish(o)


def panel_back(o):
    # Leave a transverse strip for the board posts and rubber fan mounts.
    # The upper return is below both latch windows. The lower shoulder
    # widens out to the end rails.
    press(o, '+X', 680, (-301,751,13388,13516), 28, 6, (0,0,46,46))
    press(o, '+X', 680, (-268,718,13655,13784), 36, 7)
    finish(o)


def main_back(o):
    # The cable opening sets the bottom edge. Keep the head of the
    # second pressing between the two keyhole tracks, even at full lift.
    press(o, '+X', 680, (1060,1740,13484,13625), 0, clip=(22,22,54,54))
    press(o, '+X', 680, (1156,1644,13817,13914), 0, clip=(36,36,17,17))
    finish(o)


def panel_long(o):
    # One straight draw along the cap. X624 leaves 7.2 to the nearest
    # foot socket. Keep the full front arris under the link plug.
    field(o, '+Z', 13868, (611,624,-366,816), 7, 5.5, 1.6, 9)
    # Step down from above the outer clip mortises into the space
    # between each knob and the inner clips. Mirror about Y225.
    wing = [(-369,13844), (-178,13844), (-178,13860), (-369,13860)]
    cheek = [(-123,13833), (76,13833), (93,13845), (93,13860), (-123,13860)]
    for hand in (1,-1):
        def mirror(line):
            return [(225+hand*(y-225),z) for y,z in line]
        field(o, '-X', 600, mirror(wing), 6, 6, 1.5, 7)
        field(o, '-X', 600, mirror(cheek), 8, 7, 2, 8)
    # Leave the thin tongues below both latch bays at full thickness.
    for a,b in [(36,184),(266,414)]:
        field(o, '-Z', 13813, (631,660,a,b), 10, 11, 2, 8)
    finish(o, ('+X',676), ('+X',664))


def main_long(o):
    # The tunnel wall beds on X600, the cover on X676. Put both
    # shoulders on top. Even over the lock the web is 17-7-3 = 7.
    field(o, '+Z', 14000, (613,661,1049,1751), 7, 18, 3, 13)
    field(o, '+Z', 13993, (628,646,1120,1680), 3, 8, 1, 10)
    # Thick ribs over the latch and the cable socket, full end lands
    # over the two uprights (ending at 1035 and starting at 1765).
    for a,b in [(1054,1334),(1466,1590),(1650,1746)]:
        field(o, '-Z', 13945, (628,656,a,b), 13, 11, 2.5, 10)
    finish(o, ('+X',676), ('+X',664), ('-Y',980))


def panel_short(o):
    # The back of the corner screws ends at X650. Stop the outer groove
    # at 642 and keep the cross section solid below the bus ends.
    field(o, '-Y', -385, (614,642,13374,13797), 10, 12, 2.2, 14)
    field(o, '+Y', -330, (625,661,13401,13770), 13, 14, 2.5, 14)
    field(o, '-X', 600, (-375,-354,13380,13791), 6, 9, 1.8, 12)
    finish(o, ('+X',676), ('+X',664), ('-Z',13358), ('+Z',13813))


def main_short(o):
    # Only the inner edge is open on both hands. Keep the four feed
    # pockets and the centre cover screw on the heavy flanges.
    field(o, '+Y', 1035, (624,665,13489,13861), 12, 17, 2.5, 16)
    field(o, '+Y', 1023, (635,653,13532,13818), 7, 8, 1.5, 12)
    finish(o, ('-Y',980), ('+X',676), ('+X',664),
           ('-Z',13405), ('+Z',13945))


def feed(o, a, b, z, steps, rib):
    # Keep both 24 square ends in the pockets. Along the tapped-off
    # length the back wall is only 7.5, so form the rib outwards.
    # One continuous groove below the hooks leaves 15-5 = 10.
    low,high = rib
    field(o, '+X', 654, (a,b,z+low,z+high), 3.4, 4, 1.5, steps, raised=True)
    field(o, '-Z', z, (636,648,a+13,b-13), 5, 5, 1.4, steps)
    finish(o)


def panel_feed(o):
    # Keep the full rib below the rail toes at Z13376 as it slides in.
    feed(o, -308,758,13360,18,(4,13))


def main_feed(o):
    # The second bar faces this one. Leave the opposing edges square.
    feed(o, 1056,1744,13449.5,14,(6,18))


def tile_rail(o):
    # Seven behind the copper. Carry a shallow hat section outwards,
    # staying inside X650 and well short of the two snap seats.
    field(o, '+X', 646, (-232,-206,13398,13799), 3.6, 11, 3, 16, raised=True)
    field(o, '+X', 649.6, (-224,-214,13425,13772), 2.55, 4, 1, 11)
    finish(o, ('-X',639), ('-X',634))


def optical_blank(o, bounds, radius, steps):
    # Single closed profile. The long edges and corners share the
    # same polish, and the faces between them are parallel.
    outline = list(path(rect(*bounds), radius, steps))
    sections = [(605,.55),(605.55,0),(610.55,0),(611,.45)]
    rows = [[(x/1000, (y-ny*s)/1000, (z-nz*s)/1000)
             for y,z,ny,nz in outline] for x,s in sections]
    r.swap(o, loft(o, rows, 1))
    finish(o)


def contact_strip(o):
    # Taper only the free tips. Keep the whole 23 across the wipes,
    # and the full back between the stops. First tile starts at 13413.
    rows = []
    for x,lead in [(634.5,4),(636,0),(639,0)]:
        line = rect(-230.5,-207.5,13389+lead,13808-lead)
        rows.append([(x/1000,y/1000,z/1000) for y,z,_,_ in path(line,2.5,10)])
    r.swap(o, loft(o, rows, 1))
    finish(o)


def spread(o, bounds, steps, radius=29):
    # Form into the 3.6 air gap towards the lens. At the crest the
    # glass still has 0.7 clear and the sheet is 1.4+2.9-2.7 thick.
    field(o, '-X', 614.6, bounds, 2.9, radius, 4, steps, raised=True)
    field(o, '+X', 616, bounds, 2.7, radius, 3.8, steps, inset_mm=1.5)


def panel_spreader(o):
    # A broad centre draw between tile banks and two narrow stiffening
    # beads along the free margins. Leave the tile faces fully supported.
    spread(o, (-306,756,13543,13628), 10)
    for z in (13376,13772):
        spread(o, (-288,738,z,z+23), 7, 10)
    finish(o)


def main_spreader(o):
    # The three shorter stacks leave two vertical light mixing bands.
    # Centre them halfway between the feeds at 1157, 1400 and 1643.
    for y in (1278.5,1521.5):
        spread(o, (y-46,y+46,13431,13919), 10)
    finish(o)


def panel_glass(o):
    optical_blank(o, (-339,789,13349,13822), 11, 22)


def main_glass(o):
    optical_blank(o, (1026,1774,13396,13954), 9, 16)


r.shape(605, inner_sheet)
r.shape(658, panel_back)
r.shape(683, main_back)
r.shape(651, panel_long)
r.shape(681, main_long)
r.shape(652, panel_short)
r.shape(682, main_short)
r.shape(666, panel_feed)
r.shape(684, main_feed)
r.shape(663, tile_rail)
r.shape(664, contact_strip)
r.shape(667, panel_spreader)
r.shape(685, main_spreader)
r.shape(669, panel_glass)
r.shape(686, main_glass)
r.finish()
