"""Power-core pressure door. Run from repo root in Blender with --background
--factory-startup --python-exit-code 1 --python models/power-core/src/01-door.py
Append -- render to make the sheet after checking. Geometry dependency for
Blender 5.2 on this host, from the repository root:
python3 -m pip install --target models/power-core/work/01-door/lib --no-deps \
    --only-binary=:all: --python-version 3.13 manifold3d==4.0.0
"""
import sys
sys.dont_write_bytecode = True
import csv
from pathlib import Path
from math import sin, cos, tan, pi, radians, sqrt, dist
from itertools import combinations
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

base = Path("models/power-core").resolve()
work = base / "work/01-door"
work.mkdir(exist_ok=True, parents=True)
out = base / "output"
out.mkdir(exist_ok=True)
sys.path[:0] = [str(work / "lib"), "models/kit/src", "design/torso/core"]
import door_checks as D
from skin import skin, material
import manifold3d as mf

M = mf.Manifold
with open('design/torso/core/core-components.csv') as f:
    table = {row["part_id"]: row for row in csv.DictReader(f)}
finishes = dict(zip(("gunmetal", "dark steel", "bright steel", "ochre",
                     "black rubber", "dark amber glass"),
                    ("Frame", "Frame", "Chrome", "Ochre", "Rubber", "CoreGlass")))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
collection = bpy.data.collections.new("01-door")
scene.collection.children.link(collection)
with bpy.data.libraries.load(str(Path("models/kit/kit.blend").resolve())) as (src, dst):
    dst.materials = [x for x in src.materials if x in {"K."+f for f in finishes.values()}]

# Construction coordinates in mm: (u,w,d) is a right-handed frame.
def xy(r, a):
    return r*cos(radians(a)), r*sin(radians(a))

def spin(s, a):
    return s.rotate((0,0,a))

def cut(s, tools):
    return M.batch_boolean([s, *tools], mf.OpType.Subtract)

def box(x, X, y, Y, d, end):
    return M.cube((X-x,Y-y,end-d)).translate((x,y,d))

def drill(x, y, r, d, end, n=24):
    return M.cylinder(end-d,r,r,n).translate((x,y,d))

def along(x, end, y, d, r, n=24):
    return drill(0,0,r,0,end-x,n).rotate((0,90,0)).translate((x,y,d))

def upright(y, end, x, d, r, n=32):
    return drill(0,0,r,0,end-y,n).rotate((-90,0,0)).translate((x,y,d))

def turned(profile, n=96):
    return mf.CrossSection(profile).revolve(n)

def sink(x, y, r, start, end, clearance=0):
    # 90 deg cone plus the cylindrical continuation at major thread diameter
    return turned([(0,start-1),(2*r+clearance+1,start-1),
                   (r+clearance,start+r),(r+clearance,end),(0,end)],
                  32 if r==6 else 24).translate((x,y,0))

def arc(r, a, b, n):
    return [xy(r,a+(b-a)*i/n) for i in range(n+1)]

def sector(r, R, angle, d, end, n=12):
    pts = arc(R,-angle,angle,n)+arc(r,angle,-angle,n)
    return mf.CrossSection(pts).extrude(end-d).translate((0,0,d))

def oval(r, small, pitch, d, end):
    return M.batch_hull([drill(x,0,small if x else r,d,end,32 if x else 64)
                         for x in (-pitch,0,pitch)])

signs = (-1,1)
axes = range(0,360,45)
screws = [p[1] for p in D.pieces(0) if p[0]=='PC-506']
cover_angles = (7.5,127.5,187.5,307.5)
notch = box(300,410,-80,80,-1,82) - drill(0,0,345,-2,83,96)

def plate():
    blank = turned([(0,0),(104.7,0),(105,.3),(105,3),(150.1,3),
        (150.1,0.45),(150.55,0),(152.5,0),(153,.5),(153,8),(180,8),
        (180,.65),(180.65,0),(239.25,0),(240,.75),(240,10),(270,10),
        (270,.75),(270.75,0),(393.4,0),(395,1.6),(395,18.6),(393.6,20),
        (36,20),(36,31.3),(35.3,32),(31,32),(31,14),(0,14)])
    tools = [notch,spin(oval(41,10.5,92,-1,14),67.5)]
    tools += [drill(*xy(92,a),6,13,19) for a in (67.5,247.5)]
    tools += [drill(*xy(88,a),4,-1,8) for a in cover_angles]
    tools += [spin(sink(372,0,6,0,21,.08),a) for a in screws]
    for a in axes:
        tools.extend([spin(sector(106.5,150.1,18,2.95,17),a),
                      spin(sector(110,150,15,16,21),a),
                      spin(sink(130,0,4,0,16),a+22.5),
                      spin(box(288,332,-32,32,18,21),a+22.5)])
        for s in signs:
            tools += [drill(*xy(361,a+s*14.6),6,7.5,21),
                      spin(drill(310,25.3*s,4,8,19),a+22.5)]
    return cut(blank,tools)

def rim(k):
    band = turned([(351,20),(391.5,20),(395,23.5),(395,76),
                   (391,80),(352,80),(350,78),(350,21)])
    band = band ^ box(300,410,-180,180,10,90)
    # Parallel cuts, offset 20 from each neighbouring bolt's centreline.
    tools = []
    for s in signs:
        end_shape = [(20,20),(20,77),(23,80),(23,85),(-225,85),(-225,10),(20,10)]
        end_cut = mf.CrossSection(end_shape).extrude(500).rotate((90,0,90))
        if s==1:
            end_cut = end_cut.mirror((0,1,0))
        tools += [spin(end_cut,s*22.5),drill(*xy(361,s*14.6),6,19,33)]
    band = cut(band, tools)
    if k==503:
        band = (band-notch) + box(325,345,-100,100,20,60)
        # The dowels' holes reach into the web, so they are drilled again through it.
        band = cut(band,[along(320,348,62*s,40,6) for s in signs]
                   +[drill(*xy(361,s*14.6),6,19,33) for s in signs])
    if k==504:
        tools = [box(300,410,-45,45,40,81)-drill(0,0,388,39,82,96)]
        for s in signs:
            tools += [box(366,405,*sorted((s*45,s*122)),35,82),
                      box(310,405,*sorted((s*115,s*165)),19,81)-drill(0,0,393,18,82,96)]
            for h in (64.5,102.5):
                tools += [along(305,350,s*h,57.5,13,32),along(349,370,s*h,57.5,6)]
        band = cut(band,tools)
    return cut(band,[drill(*xy(372,a),6.06,19,40) for a in
                     ((0,) if k==502 else (-16.4,16.4))])

def handle():
    bar = upright(-62,62,375,40,14)
    for s in signs:
        bar += M.sphere(14,32).translate((375,62*s,40)) + along(345,375,62*s,40,14,32)
        bar -= along(344,363,62*s,40,6)
    return bar

def flush():
    head = turned([(0,0),(11.74,0),(11.86,.14),(6,6),(6,39.5),
                   (5.5,40),(0,40)],32)
    return (head-drill(0,0,8/sqrt(3),-1,5,6)).translate((372,0,0))

def barrel():
    axis = turned([(0,-38.5),(24,-38.5),(25,-37.5),(25,37.5),(24,38.5),
                   (0,38.5)],48).rotate((-90,0,0)).translate((420,0,60))
    strap = mf.CrossSection([(366,35),(418,35),(420,36),(420,79),
                             (418,80),(367,80),(366,79)]).extrude(77)
    strap = strap.rotate((90,0,0)).translate((0,38.5,0))
    tools = [upright(-40,40,420,60,8.25)]
    for s in signs:
        tools.extend([along(365,388,s*19,57.5,6),
                      box(415.5,424.5,*sorted((s*9.5,s*26.5)),60,90)])
    return cut(axis+strap,tools)

def hinge_pin():
    pin = turned([(0,14.5),(6.5,14.5),(8,16),(8,45),(6.5,46.5),
                  (0,46.5)],32).rotate((-90,0,0)).translate((420,0,60))
    return pin-drill(420,22,4.05,54,70,24)

def stud():
    stem = turned([(0,54),(3.65,54),(4,54.35),(4,86),(6.25,86),(6.25,95.7),
                   (5.95,96),(0,96)],24)
    teeth = [xy(7 if i%2 else 6.32,i*7.5) for i in range(48)]
    grip = mf.CrossSection(teeth).extrude(8.9).translate((0,0,86.5))
    return (stem+grip).translate((420,22,0))


def helix(length, wire, turns):
    # Axial/radial section, including both half-wire allowances at the seats.
    r = wire/2
    R = 7.5-r
    sides, steps = 8, 24*turns
    vertices, faces = [], []
    for i in range(steps+1):
        for j in range(sides):
            dr, dz = xy(r,360*j/sides)
            vertices.append((*xy(R+dr,360*i/24), r+(length-wire)*i/steps+dz))
            if i:
                a = (i-1)*sides+j
                b = (i-1)*sides+(j+1)%sides
                faces.extend([(a,a+sides,b+sides),(a,b+sides,b)])
    for j in range(1,sides-1):
        t = sides*steps
        faces += [(0,j,j+1),(t,t+j+1,t+j)]
    return M(mf.Mesh64(np.array(vertices,np.float64),np.array(faces,np.uint64)))

def glass():
    return sector(110.25,148.95,14.9,0,3) + sector(107.5,149,17.5,3,6)

def gasket():
    g = sector(106.6,149.85,17.96,3,17)
    return cut(g,[sector(112,146,13.5,2,18),
                  sector(107.45,149.05,17.54,2,6),
                  sector(107.45,149.05,17.54,14,18)])

def frame():
    f = sector(105.25,149.82,22.3,0,3,16)-sector(110,152,15,-1,4)
    return cut(f,[sink(*xy(130,a),4,0,5) for a in (-22.5,22.5)])

def seal(inner, outer, front, back, r):
    def corner(x,a):
        return [(x+u,front+r+v) for u,v in arc(r,a,a+90,4)]
    return turned([(inner,back)]+corner(inner+r,180)+corner(outer-r,270)+[(outer,back)])

def crank():
    c = oval(21.5,7.5,26,8,13.4)
    c -= drill(0,0,18.1,7,14,48) ^ box(-14.05,14.05,-20,20,6,15)
    for s in signs:
        c += turned([(0,-.5),(4.65,-.5),(5,-.15),(5,8.1),(0,8.1)],24).translate((26*s,0,0))
    return c

def strut(rod):
    eye, bore, run, collar = (8,5.06,3,10) if rod else (9.5,6,4.8,9.5)
    s = turned([(0,-.5),(eye-.3,-.5),(eye,-.2),(eye,7.6),(eye-.3,7.9),(0,7.9)],32)
    s += along(eye-2,54,0,4,run)
    flange = turned([(0,collar),(6.7,collar),(7,collar+.3),
                      (7,collar+1.8),(6.8,collar+2),(0,collar+2)],24)
    flange = flange.rotate((0,90,0)).translate((0,0,4))
    if rod:
        flange -= box(9,13,-8,8,7.9,12)
    s = (s+flange)-drill(0,0,bore,-1,9,24)
    if not rod:
        s -= along(9.5,55,0,4,3.2)
    # The front cover restricts the collars and tube to d >= -0.5.
    return s-box(-10,55,-10,10,-5,-.5)

def cover():
    c = turned([(0,-8),(102.7,-8),(104,-6.7),(104,-.55),(103.45,0),(0,0)])
    return cut(c,[oval(41.5,10.5,92,-4,1),
                  *[drill(x,0,6,-6,1) for x in (-92,92)],
                  *[sink(*xy(88,a-67.5),4,-8,1) for a in cover_angles]])

def solids():
    yield 501, plate()
    for k in (502,503,504):
        yield k, rim(k)
    yield 505, handle()
    yield 506, flush()
    yield 507, barrel()
    yield 508, hinge_pin()
    yield 509, helix(29,1.6,9).rotate((-90,0,0)).translate((420,-14.5,60))
    yield 510, stud()
    yield 511, glass()
    yield 512, gasket()
    yield 513, frame()
    yield 514, seal(244,266,-3,10,4)
    yield 515, seal(155,178,-10,8,5)
    yield 540, crank()
    yield 541, turned([(12,0),(16.6,0),(17,.4),(17,8),(6,8),(6,6)],32)
    yield 542, strut(True)
    yield 543, strut(False)
    span = dist(xy(26,16.5),xy(92,67.5))-12-11.5
    yield 544, helix(span,2.5,14).rotate((0,90,0)).translate((12,0,4))
    yield 545, cover()

# Local bounds in the construction frame, including the asymmetric notch.
expected = {
    501:(-395,-395,0,sqrt(395**2-80**2),395,32),
    502:(sqrt(350**2-20**2)*cos(pi/8)+20*sin(pi/8),-1,20,395,1,80),
    503:(325,-1,20,sqrt(395**2-80**2),1,80),
    504:(0,-1,20,395,1,80),
    505:(345,-76,26,389,76,54),506:(360,-12,0,384,12,40),
    507:(366,-38.5,35,445,38.5,85),508:(412,14.5,52,428,46.5,68),
    509:(412.5,-14.5,52.5,427.5,14.5,67.5),510:(413,15,54,427,29,96),
    514:(-266,-266,-3,266,266,10),515:(-178,-178,-10,178,178,8),
    540:(-33.5,-21.5,-.5,33.5,21.5,13.4),541:(-17,-17,0,17,17,8),
    542:(-8,-8,-.5,54,8,7.9),543:(-9.5,-9.5,-.5,54,9.5,11),
    544:(12,-7.5,-3.5,66.8,7.5,11.5),545:(-104,-104,-8,104,104,0)
}
for k in (502,503,504):
    r = 393 if k==504 else 395
    w = sqrt(r*r-400)*sin(pi/8)-20*cos(pi/8)
    expected[k] = (expected[502][0] if k==504 else expected[k][0],-w,20,expected[k][3],w,80)
for k,r,R,a,d,end in [(511,107.5,149,17.5,0,6),(512,106.5,150,18,3,17),(513,105.2,150,22.3,0,3)]:
    x = xy(r,a)[0]
    w = xy(R,a)[1]
    expected[k] = (x,-w,d,xy(R,15)[0] if k==513 else R,w,end)

def placements(k):
    parts = [p for p in D.pieces(0) if p[0]==f'PC-{k}']
    for j,p in enumerate(parts):
        a,x,y = p[1:4]
        flip = np.eye(3)
        d = 0
        if k in (508,510) and j%2==0:
            flip = np.diag([-1,-1,1])
            x += 840
        if k==511 and j%2:
            flip = np.diag([1,-1,-1])
            d = 20
        c,s = xy(1,a)
        turn = np.array([[c,-s,0],[s,c,0],[0,0,1]])
        yield turn@flip, turn@np.array([x,y,d])

# X,Z,-Y to Blender metres.
basis = np.array([[1.,0,0],[0,0,-1],[0,1,0]])
origin = np.array([0,-1.06,0])
def instance(mesh,k,j,R,T,centre):
    pid = f"PC-{k}"
    row = table[pid]
    tag = f"{pid}__{j:03}"
    group = f"hinge_pin_{j}" if k in (508,510) else "lever" if k in (540,541) else "door"
    obj = bpy.data.objects.new(tag,mesh)
    collection.objects.link(obj)
    obj.location = origin+basis@(T+R@centre)/1000
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Matrix((basis@R).tolist()).to_quaternion()
    for key,value in dict(instance_id=tag,part_id=pid,part_name=row['name'],finish=row['finish'],
                          merge_group='PC-150 '+group,motion_group=group,armor=False,provisional=False).items():
        obj[key] = value
    return obj


def build():
    instances = []
    triangles = 0
    worst = 0
    for k,solid in solids():
        pid = f"PC-{k}"
        solid = solid.simplify(.004)
        assert solid.status()==mf.Error.NoError and len(solid.decompose())==1, (pid,solid.status())
        data = solid.to_mesh64()
        points = np.asarray(data.vert_properties)[:,:3]
        faces = np.asarray(data.tri_verts)
        centre = (points.max(0)+points.min(0))/2
        if k in (540,541):
            centre = np.zeros(3)
        if k==507:
            centre = np.array([420.,0,60.])
        mesh = bpy.data.meshes.new(pid)
        mesh.from_pydata(((points-centre)/1000).tolist(),[],faces.tolist())
        mesh.update()
        assert not mesh.validate(verbose=False), pid
        name = "K."+finishes[table[pid]["finish"]]
        mesh.materials.append(bpy.data.materials.get(name) or material(name))
        poses = list(placements(k))
        assert len(poses)==int(table[pid]['qty'])==D.S[pid][1],pid
        for j,(R,T) in enumerate(poses,1):
            obj = instance(mesh,k,j,R,T,centre)
            if j==1:
                skin(obj, fine=True)
                xyz = np.array([v.co[:] for v in mesh.vertices])*1000+centre
                tri = np.array([p.vertices[:] for p in mesh.polygons],np.uint64)
                actual = M(mf.Mesh64(xyz,tri))
                assert actual.status()==mf.Error.NoError and actual.volume()>0, (pid,actual.status())
                bounds = np.r_[xyz.min(0),xyz.max(0)]
                error = max(abs(bounds-expected[k]))
                assert error<.5,(pid,bounds,expected[k])
                worst = max(worst,error)
                triangles += len(tri)
                tree = BVHTree.FromPolygons(xyz.tolist(),tri.tolist(),all_triangles=True)
            instances.append((obj,k,centre,tree,bounds,actual.transform(np.column_stack((R,T)))))
    bpy.context.view_layer.update()
    assert len({o.data for o in collection.objects})==21
    assert triangles<=45000,triangles
    print(f"PASS {len(instances)} pieces, 21 shared solids, {triangles} triangles, worst dimension {worst:.3f} mm")
    return instances

def checks(instances):
    rng = np.random.default_rng(501)
    errors = []
    ray = Vector((.206,.419,.884)).normalized()
    for obj,k,centre,tree,bounds,solid in instances:
        transform = np.array(obj.matrix_world)
        pos = transform[:3,3]
        linear = transform[:3,:3].T
        v = np.array([p.co[:] for p in obj.data.vertices])@linear+pos
        r = np.hypot(v[:,0],v[:,2])*1000
        d = (-1.06-v[:,1])*1000
        low = {514:-3,515:-10,540:-.5,542:-.5,543:-.5,544:-3.5,545:-8}.get(k,0)
        if min(d)<low-.001 or (k not in range(507,511) and max(r)>395.001):
            errors.append((obj.name,"envelope",min(d),max(r)))
        if k>=540 and max(r)>105:
            errors.append((obj.name,"central recess"))
        # Rejection sampling in the local bounding box. An interior point
        # exits through an outward-facing triangle on the first ray hit.
        interior = []
        while len(interior)<1000:
            for p in rng.uniform(bounds[:3],bounds[3:],(2048,3)):
                normal = tree.ray_cast(Vector(p),ray)[1]
                if normal is not None and normal.dot(ray)>0:
                    interior.append(p)
                    if len(interior)==1000:
                        break
        world = (np.array(interior)-centre)/1000@linear+pos
        for q in world:
            if not D.holds(obj['part_id'],*map(float,q)):
                errors.append((obj.name,"shape",((q-origin)@basis*1000).round(4).tolist()))
                break
    for left,right in combinations(instances,2):
        a,b = left[-1],right[-1]
        l,r = a.bounding_box(),b.bounding_box()
        if any(min(l[i+3],r[i+3])-max(l[i],r[i])<.0001 for i in range(3)):
            continue
        hit = a^b
        # Single-precision Blender coordinates can split coincident faces.
        if hit.volume()>max(.0001,hit.surface_area()*.00005):
            errors.append((left[0].name,right[0].name,round(hit.volume(),5),'mm^3'))
    if errors:
        for e in errors[:12]:
            print("FAIL",*e)
        raise RuntimeError(f"{len(errors)} check failures")
    print(f"PASS {len(instances)*1000} interior samples, envelope, shared panes and barrels, pairwise intersections")

# Run builder
instances = build()
checks(instances)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(base/"01-door.blend"),compress=True)


def sheet():
    # Transient studio, created only after the production scene is saved.
    sys.path.insert(0,str(base/"src"))
    from studio import Studio
    studio=Studio(scene,work)
    places=[]
    def view(label,x,y,w,h,target,eye,scale):
        studio.view(label,(w,h),eye,[],target=target,scale=scale*min(1,w/h))
        places.append((label,x,y))

    view("back",0,0,628,644,(-.026,-1.10,0),(-.34,-1,.21),.94)
    view("front",636,0,628,644,(-.026,-1.10,0),(.22,1,.18),.94)
    view("hinge",1272,0,328,644,(-.395,-1.115,0),(-.72,-1,.21),.342)
    cover_obj=bpy.data.objects['PC-545__001']
    cover_obj.hide_render=True
    view("snatch",0,652,568,568,(0,-1.06,0),(.12,1,.1),.33)
    cover_obj.hide_render=False
    # Explode along the normal. Lay hinge internals and struts out in
    # individual columns so they stay visible in the oblique projection.
    stations={510:.07,508:.145,509:.21,507:.30,505:.395,
              502:.675,503:.675,504:.675,501:1.105,506:1.25,
              514:1.455,515:1.69,512:2.035,513:2.375,
              540:2.5,541:2.58,542:2.655,543:2.735,544:2.815,545:2.97}
    for obj,k,*_ in instances:
        idx=int(obj.name[-3:])
        station=(1.865 if idx%2==0 else 2.205) if k==511 else stations[k]
        obj.location.y+=(station-1.545)*sqrt(1.25)
        if k in (507,508,509,510):
            obj.location.y-=.21-.06
            obj.location.z*=1.45
        if k==505:
            obj.location.y+=.225
        if k in (502,503,504):
            obj.location.x*=1.12
            obj.location.z*=1.12
        if k in (508,510):
            obj.location.z+=(.022,-.022,.022,-.022)[idx-1]
        if k in (542,543,544):
            obj.location.z+=.048 if obj.location.z>0 else -.048
    view("apart",576,652,1024,568,(0,-1.06,0),(1,.50,.24),3.12)
    studio.board(out/"01-door.png",places,(1600,1220))

if "--" in sys.argv and "render" in sys.argv[sys.argv.index("--")+1:]:
    sheet()

