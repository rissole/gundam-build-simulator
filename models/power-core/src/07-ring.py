"""Run from repo root with blender -b -t 6 -P models/power-core/src/07-ring.py [-- --render].
Requires manifold3d 4.0.0 for Blender's Python (or pip --target models/power-core/work/07-ring/lib
--no-deps --python-version 3.13 --only-binary=:all:). Render sheets use system Python with Pillow.
Construction and inspection use mm, Blender stores metres.
"""
import csv
import itertools
import sys
from pathlib import Path
from math import cos, sin, radians, sqrt, pi, atan2, degrees
import runpy
import bpy
import numpy as np
from mathutils import Vector, Matrix

ROOT = Path.cwd()
BASE = ROOT/'models/power-core'
OUT = BASE/'output'
WORK = BASE/'work/07-ring'
WORK.mkdir(parents=True, exist_ok=True)
OUT.mkdir(exist_ok=True)
sys.dont_write_bytecode = True
sys.path[:0] = [str(WORK/'lib'), str(ROOT/'models/kit/src'), str(BASE/'src')]
from manifold3d import Manifold as M, CrossSection as C, Mesh64
from skin import skin, material

bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(ROOT/'models/kit/kit.blend')) as (src, dst):
    dst.materials = [k for k in src.materials if k.startswith('K.')]
with (ROOT/'design/torso/core/core-components.csv').open() as f:
    parts = {r['part_id']: r for r in csv.DictReader(f)}
parts['PC-H16-CAPTIVE'] = parts['PC-H16']  # its part number; the model keeps its working name
scene = bpy.context.scene
group = bpy.data.collections.new('07-ring')
scene.collection.children.link(group)
bolt = 'H16-CAPTIVE'
finishes = {n: k for k, ns in {
    'Frame': [241,252,243,bolt,255,282], 'Chrome': [242,253],
    'Bronze': [244], 'Rubber': [251], 'Copper': [254,256,257,258],
    'Ochre': [281]}.items() for n in ns}
objects = {n: [] for n in finishes}


def pol(r, a):
    return r*cos(radians(a)), r*sin(radians(a))


def pos(r, a, y):
    x, z = pol(r,a)
    return (x,y,z)


def spin(s, a):
    return s.rotate((0,-a,0))


def box(x, X, y, Y, z, Z):
    return M.cube((X-x,Y-y,Z-z)).translate((x,y,z))


def rect(x, X, z, Z):
    return C.square((X-x,Z-z)).translate((x,z))


def profile(pts):
    return C([pts])


def round_rect(x, X, z, Z, r):
    return rect(x+r,X-r,z+r,Z-r).offset(r,quality=48)


def slab(section, y, Y):
    return section.extrude(Y-y).rotate((90,0,0)).translate((0,Y,0))


def disk(r, x=0, z=0, n=32):
    return C.circle(r,n).translate((x,z))


def drill(r, y, Y, x=0, z=0, n=32):
    return slab(disk(r,x,z,n),y,Y)


def radial(r, x, X, y, z=0, end=None):
    return M.cylinder(X-x,r,r if end is None else end,32).rotate((0,90,0)).translate((x,y,z))


def turn(path, n=32):
    return profile(path).revolve(n).rotate((-90,0,0))


def sector(r, R, a, b, steps):
    return profile([pol(rad,t) for rad,start,end in [(R,a,b),(r,b,a)]
                    for t in np.linspace(start,end,steps+1)])


def add(n, shape, angles=(0,), offsets=None, pivot=None):
    """Finish in local coordinates before sharing a single data block."""
    pid = 'PC-'+str(n)
    row = parts[pid]
    shape = shape.simplify(.002)
    assert shape.volume()>0 and len(shape.decompose())==1, (pid,shape.status(),len(shape.decompose()))
    raw = shape.to_mesh64()
    v = np.asarray(raw.vert_properties)[:,:3]
    center = np.array(pivot) if pivot is not None else (v.min(0)+v.max(0))/2
    assert bool(pivot)==bool(row['motion_group'])
    mesh = bpy.data.meshes.new(pid)
    mesh.from_pydata(((v-center)*.001).tolist(), [], raw.tri_verts.tolist())
    mesh.update()
    key = 'K.'+finishes[n]
    mesh.materials.append(bpy.data.materials.get(key) or material(key))
    for i,(a,d) in enumerate(zip(angles,offsets or [(0,0,0)]*len(angles)),1):
        name = f'{pid}__{i:03d}'
        o = bpy.data.objects.new(name,mesh)
        group.objects.link(o)
        o.rotation_euler.y = radians(-a)
        o.location = (o.rotation_euler.to_matrix() @ Vector(center)+Vector(d))*.001
        for key in ['part_id','finish','merge_group','motion_group']:
            if row[key]:
                o[key] = row[key]
        # Quarters and pads are fitted one at a time: the CSV's range becomes this copy's own key.
        for key,first,last in [(k,*row[k].split('..')) for k in ('merge_group','motion_group') if '..' in row[k]]:
            copy = i if n in (281,282) else round(degrees(atan2(o.location.z,o.location.x))/90)%4+1
            assert copy<=int(last[-1])
            o[key] = f'{first[:-1]}{copy}'
        o['part_name'],o['instance_id'] = row['name'],name
        o['armor'] = o['provisional'] = False
        if i==1:
            bpy.context.view_layer.objects.active = o
            skin(o, fine=True)
            mesh = o.data
        objects[n].append(o)
    assert len(objects[n])==int(row['qty'])
    print(pid,len(mesh.polygons),mesh.materials[0].name,flush=True)


# The rear half spans -40..50, front -50..40. Leave the narrow rim intact
# above the laps. All three sectors share the same turned datums.
quarters = (0,90,180,270)
wall = turn([(192.5,-1030),(190,-1032.5),(190,-1057),(193,-1060),
             (397,-1060),(400,-1063),(400,-1137),(403,-1140),
             (466.5,-1140),(469,-1139),(470,-1136.5),
             (470,-1033),(467,-1030)],96)
def wedge(a,b,y=-1150,Y=-1020):
    return slab(sector(100,650,a,b,8),y,Y)

wall = wall ^ wedge(-50,50)
rim = drill(420,-1155,-1010,n=96)
wall -= (wedge(38,60)+wedge(-60,-38))-rim
wall -= wedge(-60,-45,-1150,-1060)+wedge(45,60,-1150,-1060)
wall -= wedge(-60,-40,-1060,-1043)+wedge(40,60,-1043,-1010)
wall -= drill(8.5,-1150,-1020,445)+drill(15,-1150,-1120,445)+drill(14,-1056,-1020,445)


def latch_blank(r, start):
    # End the circular section exactly at the ends of the 14 mm chord.
    a = degrees(atan2(7, sqrt(r*r-49)))
    outline = profile([pol(r,t) for t in np.linspace(a,360-a,40)])
    return outline.extrude(439-start).rotate((90,0,90)).translate((start,-1100,0))


for sign in (-1,1):
    x,z = pol(330,45*sign)
    if sign>0:
        wall -= drill(8.5,-1061,-1042,x,z)+drill(14,-1061,-1050,x,z)
    else:
        wall -= drill(8,-1044,-1028,x,z)
    wall -= drill(6,-1060,-1033,*pol(290,45*sign))
    x,z = pol(360,22*sign)
    wall -= drill(8.5,-1061,-1029,x,z)+drill(14,-1061,-1047,x,z)
    pocket = box(350,490,-1145,-1092,43,124)
    # Break the two rear edges of each milled hinge pocket by 3 mm.
    for t,d in [(43,-1),(124,1)]:
        corner = [(-1141,t),(-1141,t+4*d),(-1137,t)]
        if d>0:
            corner.reverse()
        pocket += profile(corner).extrude(140).rotate((90,0,90)).translate((350,0,0))
    for lo in [35,124]:
        pocket += M.cylinder(8,11,11,32).translate((420,-1120,lo))
    wall -= pocket if sign>0 else pocket.mirror((0,0,1))
    bore = latch_blank(23,390)
    slot = box(390,439,-1150,-1100,-8,8)
    wall -= spin(bore+slot,sign*22.5)
# A 2 mm edge break outlines the adjoining laps on the turned floor,
# and the end faces of the rim. Stop just inside the well's root fillet.
def bevel_edge(y,x,X):
    return profile([(y-1,-3),(y+2,0),(y-1,3)]).extrude(X-x).rotate((90,0,90)).translate((x,0,0))


for t in (-40,50):
    wall -= spin(bevel_edge(-1060,180,397),t)
for t in (-45,45):
    wall -= spin(bevel_edge(-1140,399,422),t)
for t in (-38,38):
    wall -= spin(bevel_edge(-1140,420,475),t)
add(241,wall,quarters)

# Clip both lips against the same polygonal well. A small running clearance
# keeps the curved leading edge flush even between facets.
sleeve = latch_blank(22.95,397)
sleeve -= radial(19,395,440,-1100)+radial(23,397.5,401.5,-1100,end=19)
sleeve -= slot
sleeve -= drill(400,-1145,-1065,n=96)
add(242,sleeve,[a+d for a in quarters for d in (-22.5,22.5)])
keeper = disk(13)-disk(10)
for a in range(0,360,60):
    keeper += profile([(7.8,-1.7),(8.1,-2),(10.3,-2),(10.3,2),(8.1,2),(7.8,1.7)]).rotate(a)
add(243,slab(keeper,-1034,-1030).translate((445,0,0)),quarters,pivot=(445,-1034,0))
screw = turn([(0,-1136),(11,-1136),(12,-1135),(12,-1120),(8,-1120),
              (8,-1011),(7,-1010),(0,-1010)])
screw -= drill(14/sqrt(3),-1137,-1127,n=6)
add(bolt,screw.translate((445,0,0)),quarters,pivot=(445,-1120,0))

# Mouth is the +Z end. Turn around Y for the opposite-facing bearing.
bush = M.cylinder(8,10.98,10.98,32) - M.cylinder(8,8.25,8.25,32)
bush -= profile([(-14,0),(-6,8),(-6,10),(-14,10)]).extrude(30).rotate((90,0,90)).translate((-15,0,0))
add(244,bush.translate((0,0,-4)),(0,180,0,180),
    [(-420,-1120,z) for z in (39,128,-128,-39)])

# Front contact. The three outer holders pass through the widened bus,
# the fourth through the eye of the separate blade.
stations = (-75,45,165)
centers = [(0,0)]+[pol(110,a) for a in stations]
posts = [(x,0,z) for x,z in centers]
plate = disk(150,n=112)+round_rect(-90,90,-352,-70,9)
plate += round_rect(120,250,-30,30,6).rotate(45)
board = slab(plate,262,290)
for x,z in centers:
    board -= drill(16.2,260,291,x,z)+drill(21.2,260,268,x,z)
for x in (-50,50):
    board -= drill(6.5,261,291,x,-300)
add(251,board)

base = slab(sector(378,390,258,282,12),290,400)
base += slab(round_rect(-80,80,-378,-250,5),290,314)
base += M.cylinder(6,14.8,14.8,40).translate((0,345,-394.5))
for sign in [-1,1]:
    x = sign*50
    base -= drill(6,289,315,x,-300)
    # A flat round seat for the washer at its underside, 26 across, edge broken 0.5: a boss
    # on the curved base, spot faced where the base stands a hair higher.
    seat = -372.88
    base -= M.cylinder(5,13,13,48).translate((x,356,seat))
    base += M.cylinder(seat+380-.5,13,13,48).translate((x,356,-380))
    base += M.cylinder(.5,13,12.5,48).translate((x,356,seat-.5))
    base -= M.cylinder(32,6.5,6.5,32).translate((x,356,-400))
    # Fit the web to the curved top of the casting.
    web = []
    for side in (65,75):
        h = -sqrt(378**2-side**2)
        web.extend((side*sign,y,z) for y,z in [(314,h-3),(344,h-3),(344,h),(314,h+30)])
    base += M.hull_points(np.array(web))
add(252,base)

holder = turn([(20.5,262),(21,262.5),(21,268),(16,268),(16,329.25),
               (15.25,330),(0,330),(0,324),(12.25,324),(12.25,267.2),
               (14.1,267.2),(14.1,264.8),(12.25,264.8),(12.25,262.5),(12.75,262)],48)
add(253,holder,(0,)*4,posts)
dome = [(10*sin(t),249-10*cos(t)) for t in np.linspace(0,pi/2,10)]
pin = turn(dome+[(10,267),(12,267),(12,311.6),(11.6,312),(7.5,312),(7.5,299),(0,299)],48)
add(254,pin,(0,)*4,posts,pivot=(0,239,0))

# Eyelets are oval in plan so the full 6 mm tangential width fits the
# 3.5 mm radial stock without pinching the shank or clipping the groove.
clip = (disk(14,n=64)-disk(10.5,n=64))-rect(-4,4,8,16)
for sign in [-1,1]:
    x,z = pol(12.2,90+sign*19)
    ear = disk(1).scale((3,1.82)).rotate(19*sign).translate((x,z))
    clip += ear
    clip -= disk(1.25,x,z)
add(255,slab(clip,265,267),(0,)*4,posts)

bus = sector(95,125,-75,165,80)+rect(110,244,-22,22).rotate(45)
for x,z in centers[1:]:
    bus += disk(22,x,z,48)
    bus -= disk(16.2,x,z)
# Centre of curvature at r244, Y306. Inside and outside radii 6 and 16.
elbow = sector(6,16,-90,0,12).translate((244,306)).extrude(44).translate((0,0,-22))
leg = box(250,260,306,424,-22,22)
terminal = box(260,300,366,404,-22,22)+box(260,272,346,424,-22,22)
# Small edge breaks along the copper landing and terminal cheek.
for s in (-1,1):
    # Expose a 1 mm chamfer on the inner edge of the upright.
    cut = profile([(249,20),(251,22),(249,24)]).extrude(120).rotate((90,0,0)).translate((0,425,0))
    nose = profile([(297,23),(301,19),(301,23)]).extrude(40).rotate((90,0,0)).translate((0,405,0))
    leg -= cut if s>0 else cut.mirror((0,0,1))
    terminal -= nose if s>0 else nose.mirror((0,0,1))
for y in (355,415):
    leg -= radial(4,249,261,y)
    terminal -= radial(4.5,259,273,y)
terminal -= radial(13,278,298,385)+radial(13,298,300,385,end=15)
# The M32 thin nuts sit flat on the bars, from Y300; only the springs start at Y299.
bar = slab(bus,290,300)+spin(elbow+leg,45)
add(256,bar)
eye = turn([(16.2,290),(34,290),(35,291),(35,299),(34,300),(16.2,300)],64)
blade = profile([(290,30),(478,30),(485,37),(485,73),(480,78),(294,78),(290,74)])
blade = blade.extrude(8).rotate((90,0,90)).translate((-4,0,0))
for s in (-1,1):
    blade = blade.trim_by_plane((-s,0,1),28/sqrt(2))
    blade = blade.trim_by_plane((-s,-1,0),-487/sqrt(2))
add(257,eye+blade)
add(258,spin(terminal,45))

# Pad in a local tangent frame (+X outward). Round the perimeter and
# roll the exposed edges over a 6 mm tool radius before cutting the seat.
pads = (46.8,133.2)
pad = M.batch_hull([M.sphere(6,40).translate(c) for c in itertools.product((416,449),(56,244),(-49,49))])
pad -= drill(420,40,260,n=192)
pad -= round_rect(69.9,230.1,-40.1,40.1,3).extrude(12).rotate((90,0,90)).translate((449,0,0))
face = round_rect(70,230,-40,40,3).extrude(6).rotate((90,0,90)).translate((449,0,0))
for s in (-1,1):
    pad -= spin(radial(6.5,405,470,150)+radial(10,442,470,150),s*4.5)
    face -= radial(10,448,456,150,36*s)
    y = 150+s*60
    pad -= radial(4,435,450,y)
    face -= radial(4.5,448,456,y)+radial(4.5,451.3,455,y,end=8.2)
add(281,pad,pads)
add(282,face,pads)
bpy.context.view_layer.update()


# Inspect the finished, skinned meshes, including the actual object transforms.
def solid(o):
    mesh = o.data
    mesh.calc_loop_triangles()
    m = np.array(o.matrix_world)
    points = np.array([v.co for v in mesh.vertices])
    points = (points @ m[:3,:3].T + m[:3,3])*1000
    tris = np.array([tri.vertices[:] for tri in mesh.loop_triangles], dtype=np.uint64)
    shape = M(Mesh64(np.ascontiguousarray(points),tris))
    assert shape.status().name=='NoError' and shape.volume()>0 and len(shape.decompose())==1, o.name
    return shape


solids = {o:solid(o) for o in group.objects}
triangles = sum(len(os[0].data.loop_triangles) for os in objects.values())
assert triangles <= 30000, triangles
assert len({o.data for o in solids})==len(objects)==15
print(f'PASS {len(solids)} closed solids; {triangles} triangles once per type', flush=True)
failures = []


def check(condition,*details):
    if not condition:
        failures.append(details)
        print('FAIL',*details,flush=True)


def clear(label, a, b):
    # Floating-point transforms can leave a sub-micron film at shared planes.
    # Bound its volume by the smaller surface times 0.0001 mm.
    aa,bb = np.array(a.bounding_box()), np.array(b.bounding_box())
    if (aa[:3]>=bb[3:]).any() or (bb[:3]>=aa[3:]).any():
        return
    overlap = a ^ b
    check(overlap.status().name=='NoError' and overlap.volume() <=
          .0001*min(a.surface_area(),b.surface_area()), label, f'{overlap.volume():.6f} mm³')


def assembly():
    groups = {}
    for o in solids:
        groups.setdefault(o['merge_group'],set()).add(o.get('motion_group'))
        check(('motion_group' in o)==(o['part_id'] in ('PC-H16-CAPTIVE','PC-243','PC-254')),o.name)
    for k,values in groups.items():
        check(len(values)==1,k,values)
    for o,p in itertools.combinations(solids,2):
        # Spring keeper tips engage the M16 thread major diameter.
        if {o['part_id'],p['part_id']}=={'PC-243','PC-H16-CAPTIVE'}:
            continue
        clear((o.name,p.name),solids[o],solids[p])
    ring = [o for o in solids if o['merge_group'].startswith('PC-120')]
    front = [o for o in solids if o['merge_group'].startswith('PC-170')]
    for o in front:
        if o not in objects[254]:
            check(solids[o].bounding_box()[1]>=261.999,o.name,'rear limit')
        # The entire vertical sweep stays in the same Y slab.
        for p in ring:
            check(solids[o].bounding_box()[1]>solids[p].bounding_box()[4],o.name,p.name,'800 lift')
    for x,z in centers:
        nut = drill(30,300,312,x,z,64)-drill(16,298,313,x,z,48)
        spring = drill(7,299,324,x,z)
        for o in front:
            clear(('PC-214',o.name),nut,solids[o])
            clear(('PC-235',o.name),spring,solids[o])
    for o in objects[254]+objects[243]+objects[bolt]:
        pin_motion = o in objects[254]
        dy = 6 if pin_motion else -20
        for p in (front if pin_motion else ring):
            if p['merge_group']==o['merge_group']:
                continue
            clear((o.name,p.name,'travel'), solids[o].translate((0,dy,0)), solids[p])
    gap = solids[objects[256][0]].min_gap(solids[objects[257][0]],100)
    check(gap>=10,'PC-256 / PC-257',gap)
    print(f'Bar / link gap {gap:.3f} mm',flush=True)


assembly()

def quarter_fit():
    # Each depth band tiles 360° with four 90° wedges. Translation along
    # the bisector direction increases both boundary half-space distances,
    # hence separates the *entire* stroke including the stepped laps.
    for i,o in enumerate(objects[241]):
        a = i*90
        q = spin(solids[o],-a)
        for lo,hi,start in [(-1140,-1060,-45),(-1060,-1043,-40),(-1043,-1030,-50)]:
            layer = q.trim_by_plane((0,1,0),lo+.001).trim_by_plane((0,-1,0),-hi+.001)
            v = np.array(layer.to_mesh64().vert_properties)[:,[0,2]]
            for dx in (0,200):
                angles = np.degrees(np.arctan2(v[:,1],v[:,0]+dx))
                check(angles.min()>=start-.001 and angles.max()<=start+90.001,o.name,lo,dx)
                if not dx:
                    check(abs(angles.min()-start)<.001 and abs(angles.max()-start-90)<.001,
                          o.name,'open joint',lo)
                    for edge in (start,start+90):
                        # Check that the joint reaches both the lip and the rim.
                        seam = v[abs(angles-edge)<.001]
                        r = np.linalg.norm(seam,axis=1)
                        check(abs(r.max()-420)<.5 and abs(r.min()-(397 if hi==-1060 else 190))<.5,
                              o.name,'seam',lo,r.min(),r.max())
        for p in solids:
            if p['merge_group'].startswith('PC-120') and p not in objects[241]:
                v = np.array(spin(solids[p],-a).to_mesh64().vert_properties)[:,[0,2]]
                az = np.degrees(np.arctan2(v[:,1],v[:,0]))
                check((abs(az)<40).all() or (abs(az)>50).all(),o.name,p.name,'stroke')


quarter_fit()
# Each probe intersects a line in a local measuring frame with the final
# triangles. Require every named interface (including blind ends and shoulders)
# to be present in that section. All dimensions in mm.
measurements = 0


def probe(n,axis,point,expected,angle=0,i=0):
    global measurements
    a = radians(angle)
    rot = np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
    direction = rot[:,axis]
    origin = rot @ np.array(point,dtype=float)
    hits = solids[objects[n][i]].ray_cast(origin-1800*direction,origin+1800*direction)
    values = [np.dot(h.position,direction) for h in hits]
    for target in expected:
        measurements += 1
        check(any(abs(d-target)<=.5 for d in values),n,'XYZ'[axis],point,angle,target,np.round(values,3))


def X(n,y,z,*values,a=0,i=0):
    probe(n,0,(0,y,z),values,a,i)


def Y(n,x,z,*values,a=0,i=0):
    probe(n,1,(x,0,z),values,a,i)


def Z(n,x,y,*values,a=0,i=0):
    probe(n,2,(x,y,0),values,a,i)


def vertex(n,point,a=0,i=0):
    global measurements
    measurements += 1
    v = np.array(spin(solids[objects[n][i]],-a).to_mesh64().vert_properties)
    distance = np.linalg.norm(v-point,axis=1)
    check(distance.min()<=.5,n,point,'nearest vertex',np.round(v[distance.argmin()],3))


def rear_dimensions():
    X(241,-1049,1,190,470)
    X(241,-1100,2,400,470)
    Y(241,245,1,-1060,-1030)
    Y(241,416,2,-1140,-1030)
    for r,y in [(193,-1060),(190,-1057),(397,-1060),(400,-1063),
                (400,-1137),(403,-1140),(470,-1136.5),(467,-1030)]:
        vertex(241,(r,y,0))
    for s in (-1,1):
        X(241,-1090,.1,420,a=s*41)
        X(241,-1090,.1,470,a=s*37.9)
        X(241,-1090,.1,420,a=s*38.1)
        Y(241,250,.1,*((-1060,-1043) if s>0 else (-1043,-1030)),a=47*s)
        X(241,-1055 if s>0 else -1036,.01,284,296,a=45*s)
        if s<0:
            Y(241,290,.1,-1033,-1030,a=-45)
            X(241,-1039,.01,322,338,a=-45)
        else:
            X(241,-1057,.01,316,344,a=45)
            X(241,-1046,.01,321.5,338.5,a=45)
            Y(241,341,.1,-1050,-1043,a=45)
        X(241,-1055,.01,346,374,a=22*s)
        X(241,-1040,.01,351.5,368.5,a=22*s)
        Y(241,371,.1,-1047,-1030,a=22*s)
        Y(241,420,s*80,-1092)
        Z(241,440,-1118,43*s,124*s)
        Z(241,440,-1139.9,40*s,127*s)
        Z(241,420,-1120,35*s,132*s)
        for t in (39,128):
            X(241,-1120,t*s,409,431)
        a = 22.5*s
        Z(241,416,-1099.99,-23,23,a=a)
        Z(241,416,-1134,-8,8,a=a)
        X(241,-1100,.1,439,a=a)
        Y(241,415,.1,-1100+sqrt(480),a=a)
        for n in (241,242):
            vertex(n,(439,-1100+sqrt(480),7*s),a if n==241 else -22.5)
    Z(241,445,-1132,-15,15)
    Z(241,445,-1091,-8.5,8.5)
    Z(241,445,-1044,-14,14)
    Y(241,456,.1,-1120,-1056)
    Z(242,412,-1100,-23,-19,19,23,a=-22.5)
    Z(242,412,-1120,-8,8,a=-22.5)
    X(242,-1079,.1,400,439,a=-22.5)
    X(242,-1080.95,.01,401.5,a=-22.5)
    Y(243,457,.1,-1034,-1030)
    for a in range(0,360,60):
        for r,t in [(7.8,1.7),(8.1,-2),(8.1,2)]:
            x,z = pol(r,a)
            dx,dz = pol(t,a+90)
            vertex(243,(445+x+dx,-1034,z+dz))
    Z(243,445,-1032,-13,-10,10,13)
    Y(bolt,455,.01,-1136,-1120)
    Y(bolt,445,.01,-1127,-1010)
    Z(bolt,445,-1131,-12,-7,7,12)
    Z(bolt,445,-1044,-8,8)
    for i,mid in enumerate([39,128,-128,-39]):
        Z(244,-410,-1120,mid-4,mid+4,i=i)
        X(244,-1120,mid,-431,-428.25,-411.75,-409,i=i)
        vertex(244,(-420,-1130.98,mid+(-.98 if i in (0,2) else .98)),i=i)


rear_dimensions()

def contact_dimensions():
    Y(251,-60,8,262,290)
    X(251,273,.01,-150,150)
    X(251,273,-276,-90,90)
    Z(251,45,271,-352)
    Z(251,212,270,-30,30,a=45)
    X(251,270,.02,250,a=45)
    for i,(x,z) in enumerate(centers):
        X(251,265,z,x-21.2,x+21.2)
        X(251,272,z,x-16.2,x+16.2)
        Y(251,x+18,z,268,290)
        n = 256 if i else 257
        X(n,295,z,x-16.2,x+16.2)
        Y(n,x+18,z,290,300)
        if i:
            # The tangential edges merge into the arc. At 45° the outer
            # edge also continues into the full-width tail.
            X(n,296,.01,88,a=stations[i-1])
            if i!=2:
                X(n,296,.01,132,a=stations[i-1])
                Z(n,110,296,-22 if i==1 else 22,a=stations[i-1])
        X(253,263,z,x-21,x-12.25,x+12.25,x+21,i=i)
        X(253,266,z,x-14.1,x+14.1,i=i)
        X(253,318,z,x-16,x-12.25,x+12.25,x+16,i=i)
        Y(253,x+18,z,262,268,i=i)
        Y(253,x+13,z,264.8,267.2,i=i)
        Y(253,x+.01,z,324,330,i=i)
        Y(254,x+.01,z,239,299,i=i)
        Y(254,x+11,z,267,312,i=i)
        X(254,258,z,x-10,x+10,i=i)
        X(254,303,z,x-12,x-7.5,x+7.5,x+12,i=i)
        X(255,266,z,x-14,x-10.5,x+10.5,x+14,i=i)
        Y(255,x+12,z,265,267,i=i)
    for s in (-1,1):
        Z(255,12.2,266,-1.25,1.25,-3*s,a=90+19*s)
        x = 50*s
        X(251,280,-300,x-6.5,x+6.5)
        X(252,302,-300,x-6,x+6)
        X(252,356,-381,x-6.5,x+6.5)
        Y(252,x,-381,349.5,362.5)
        X(252,322,-361,70*s-5,70*s+5)
        for side in (65,75):
            h = -sqrt(378**2-side**2)
            vertex(252,(side*s,314,h+30))
            vertex(252,(side*s,344,h))
        X(252,350,.1,378,390,a=270+11.9*s)
        vertex(252,pos(390,270+12*s,400))
    Y(252,22,-280,290,314)
    X(252,303,-280,-80,80)
    Z(252,2,301,-390,-250)
    Z(252,.01,378,-390,-378)
    Y(252,24,-383,290,400)
    Z(252,.01,345,-394.5)
    X(252,345,-392,-14.8,14.8)
    Y(252,.01,-392,330.2,359.8)
    for a in (-45,12,93,145):
        X(256,295,.01,95,125,a=a)
    Y(256,110,.01,290,300,a=90)
    Z(256,195,296,-22,22,a=45)
    X(256,370,.01,250,260,a=45)
    Y(256,256,12,424,a=45)
    for t in (-90,-45,0):
        for r in (6,16):
            dr,dy = pol(r,t)
            vertex(256,(244+dr,306+dy,22),a=45)
    X(257,296,.01,-35,35)
    Y(257,32,.01,290,300)
    X(257,370,50,-4,4)
    Z(257,.1,364,30,78)
    Y(257,.1,52,290,485)
    Z(257,3.99,374,32)
    Y(257,3.99,52,483)
    Y(258,265,11,346,424,a=45)
    Y(258,280,18,366,404,a=45)
    X(258,350,.01,260,272,a=45)
    X(258,385,18,260,300,a=45)
    X(258,385,.01,278,a=45)
    Z(258,284,385,-22,-13,13,22,a=45)
    Z(258,299.95,385,-15,15,a=45)
    for y in (355,415):
        Z(256,255,y,-4,4,a=45)
        Z(258,266,y,-4.5,4.5,a=45)


def pad_dimensions():
    for i,a in enumerate(pads):
        Y(281,435,.1,50,250,a=a,i=i)
        Z(281,435,119,-55,55,a=a,i=i)
        X(281,61,.1,420,455,a=a,i=i)
        X(281,115,.1,420,449,a=a,i=i)
        Y(281,452,1,70,230,a=a,i=i)
        Z(281,451,132,-40,40,a=a,i=i)
        X(282,137,.1,449,455,a=a,i=i)
        Y(282,452,1,70,230,a=a,i=i)
        Z(282,452,132,-40,40,a=a,i=i)
        for s in (-1,1):
            vertex(281,(455,150+s*94,49*s),a=a,i=i)
            vertex(281,(449,150+s*100,49*s),a=a,i=i)
            t = a+4.5*s
            Y(281,433,0,143.5,156.5,a=t,i=i)
            Y(281,446,0,140,160,a=t,i=i)
            X(281,158,0,442,a=t,i=i)
            Y(282,452,36*s,140,160,a=a,i=i)
            y = 150+60*s
            X(281,y,0,435,a=a,i=i)
            Z(281,440,y,-4,4,a=a,i=i)
            Z(282,450,y,-4.5,4.5,a=a,i=i)
            Z(282,454.98,y,-8.2,8.2,a=a,i=i)
            X(282,y,6,452.8,a=a,i=i)


contact_dimensions()
pad_dimensions()
if failures:
    raise RuntimeError(f'{len(failures)} failed measurements or pairs')
print(f'PASS {measurements} mesh dimensions, overlaps, groups, pin and bolt travel, '
      '200 mm quarter strokes, 800 mm lift',flush=True)

# The shared checker requires a withdrawal direction even in solids-only
# mode. Supply directions in memory only; the assembly strokes are tested above.
argv = sys.argv
try:
    for o in solids:
        g = o['merge_group']
        if g.startswith('PC-120_'):
            v = Vector((o.location.x,0,o.location.z)).normalized()
        elif g.startswith('PC-120.bolt'):
            v = Vector((0,-1,0))
        elif g.startswith('PC-160'):
            v = o.rotation_euler.to_matrix() @ Vector((1,0,0))
        else:
            v = Vector((0,0,1))
        o['withdrawal'] = list(v)
    sys.argv = ['blender','--','--parts','07-ring','--skip','paths','contacts',
                '--clearance','PC-256__001','PC-257__001','10']
    try:
        runpy.run_path(str(ROOT/'models/tools/fit_check.py'),run_name='__main__')
    except SystemExit as e:
        if e.code:
            raise RuntimeError('fit_check failed') from e
finally:
    sys.argv = argv
    for o in solids:
        del o['withdrawal']

scene.unit_settings.system='METRIC'
bpy.ops.object.select_all(action='DESELECT')
bpy.context.preferences.filepaths.save_version = 0
path = BASE/'07-ring.blend'
if '--render-only' not in argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(path))

def evidence():
    from studio import Studio
    studio = Studio(scene,WORK,samples=10)
    poses = {o:o.matrix_world.copy() for o in solids}
    by_id = lambda *ids: [o for n in ids for o in objects[n]]
    ring = by_id(241,242,243,244,bolt)
    quarter = [o for o in ring if o.location.x < -abs(o.location.z)]
    contact = by_id(*range(251,259))
    pad = [objects[n][0] for n in (281,282)]
    places = []

    def view(name,x,y,w,h,eye,pieces,up=(0,0,1)):
        for o in solids:
            o.hide_render = o not in pieces
        bpy.context.view_layer.update()
        scene.view_settings.exposure = {'rear':1.5,'well':1.15,'ring':1.65,
                                        'pins':.85,'copper':.5,'pad':.35,'apart':.95}[name]
        result = studio.view(name,(w,h),eye,pieces,up=up,padding=1.09)
        places.append((name,x,y))
        print(name,result,flush=True)

    view('rear',0,0,500,570,(.36,-1,.24),quarter)
    view('well',500,0,500,570,(1,-.54,.32),quarter)
    view('ring',1000,0,600,570,(0,-1,.001),ring)
    view('pins',0,570,500,550,(-.28,-1,.16),contact)
    view('copper',500,570,500,550,(.68,1,.32),contact)
    view('pad',1000,570,600,550,(1,-.58,1.6),pad,up=(0,1,0))

    # Explode only the render scene. Arrange three subassemblies along
    # the camera's horizontal, with the interfaces exposed in depth.
    eye = Vector((.8,-1,.38)).normalized()
    right = Vector((0,0,1)).cross(eye).normalized()
    up = eye.cross(right).normalized()
    def offset(x,y):
        return x*right+y*up

    for i,(x,y) in enumerate(((.49,0),(0,.42),(-.49,0),(0,-.42))):
        q = objects[241][i]
        q.location = offset(x,y)
        # The two sleeves move into the empty well along their bore axes.
        for j in (2*i,2*i+1):
            sleeve = objects[242][j]
            v = Vector((sleeve.location.x,0,sleeve.location.z)).normalized()
            sleeve.location += q.location-poses[q].translation-.127*v
        for n in (243,bolt):
            o = objects[n][i]
            o.location += q.location-poses[q].translation
            if i in (1,3):
                o.location += offset(-.32,-.075) if n==bolt else offset(.28,.025)
            elif i==2:
                o.location += offset(-.235,-.065) if n==bolt else offset(.28,.025)
            else:
                o.location += offset(-.36,-.065) if n==bolt else offset(.125,.025)
    for o in objects[244]:
        o.location += objects[241][2].location-poses[objects[241][2]].translation+offset(-.12,0)

    for n,x,y in [(254,.93,-.07),(255,1.135,-.035),(253,1.35,0),
                  (251,1.61,.06),(252,1.84,.10),(257,1.86,.11),
                  (256,2.14,.11),(258,2.31,.18)]:
        for o in objects[n]:
            o.location += offset(x,y)-Vector((0,.29,0))
    for i in range(2):
        for n in (281,282):
            o = objects[n][i]
            o.location = offset(2.78 if n==281 else 2.97,.22 if i else -.22)
            # Present the second pad's mounting surface to the same camera.
            if i:
                o.rotation_euler.y += radians(65)
    bpy.context.view_layer.update()
    view('apart',0,1120,1600,480,tuple(eye),list(solids))
    for o,matrix in poses.items():
        o.matrix_world = matrix
        o.hide_render = False
    studio.board(OUT/'07-ring.png',places,(1600,1600))


if '--render' in argv or '--render-only' in argv:
    evidence()
