"""Blender -b -t 6 -P models/power-core/src/06b-nose-catches.py [-- evidence].
Build in mm, then finish in metres. Run from the repository root.
"""
import bpy, bmesh, csv, sys
from math import radians, degrees, atan2, hypot, sqrt, cos, sin, pi, acos, asin
from pathlib import Path
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
root = Path.cwd()
dest = root/'models/power-core'
tag = '06b-nose-catches'
work = dest/'work'/tag
work.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(root/'models/kit/src'))
from skin import skin, material, corner_normals
with open(root/'design/torso/core/core-components.csv', encoding='utf-8-sig') as f:
    parts = {row['part_id']:row for row in csv.DictReader(f)}

bpy.ops.wm.read_factory_settings(use_empty=True)
D = bpy.data
S = bpy.context.scene
S.unit_settings.system = 'METRIC'
bpy.context.preferences.filepaths.save_version = 0
with D.libraries.load(str(root/'models/kit/kit.blend'), link=False) as (src, dst):
    dst.materials = ['K.'+name for name in ('Frame','Chrome','Rubber','Ivory')]
C = D.collections.new(tag)
S.collection.children.link(C)
pieces = {}
identity = M.Identity(4)
def rot(axis, a):
    return M.Rotation(radians(a), 4, axis)
def xyz(x=0, y=0, z=0):
    return V((x,y,z))
def polar(r,a,y=0):
    return xyz(r*cos(radians(a)), y, r*sin(radians(a)))
def arc(r,a,b,n):
    return [(v.x,v.z) for v in (polar(r,a+(b-a)*i/n) for i in range(n+1))]
def sector(ri,ro,a,b,n):
    return arc(ro,a,b,n)+arc(ri,b,a,n)
def raw(v,f):
    mesh = D.meshes.new('stock')
    mesh.from_pydata(v,[],f)
    mesh.update()
    obj = D.objects.new('stock',mesh)
    C.objects.link(obj)
    return obj
def edit(o, width=0, keep=None):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.001)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.0001)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    if width:
        edges = [e for e in bm.edges if e.calc_face_angle(0)>.35 and (not keep or keep(e))]
        bmesh.ops.bevel(bm,geom=edges,offset=width, segments=1,affect='EDGES',clamp_overlap=True)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return o
def band(j,k,n):
    return [(j+i,j+(i+1)%n,k+(i+1)%n,k+i) for i in range(n)]
def extrude(profile,lo,hi,axis='Y',bevel=0):
    point = {'X':lambda a,b,h:(h,a,b), 'Y':lambda a,b,h:(a,h,b), 'Z':lambda a,b,h:(a,b,h)}[axis]
    n = len(profile)
    return edit(raw([point(a,b,h) for h in (lo,hi) for a,b in profile],
                    [tuple(range(n)),tuple(range(n,2*n))]+band(0,n,n)),bevel)
def box(x,X,y,Y,z,Z,b=0):
    return extrude([(x,z),(X,z),(X,Z),(x,Z)],y,Y,bevel=b)
def turned(profile,n=64,at=xyz(),orient=identity,solid=False):
    # Profile follows the outside first, then returns through the bore.
    v = [at+orient@polar(r,360*i/n,h) for r,h in profile for i in range(n)]
    m = len(v)
    f = [q for j in range(0,m-n,n) for q in band(j,j+n,n)]
    if solid:
        f.extend((tuple(range(n)),tuple(range(m-n,m))))
    else:
        f.extend(band(m-n,0,n))
    return edit(raw(v,f))
def drill(r,lo,hi,at=xyz()):
    return turned([(r,lo),(r,hi)],at=at,solid=True)
def radial(a,y,profile):
    return turned(profile,at=xyz(y=y),orient=rot('Y',-a)@rot('Z',-90),solid=True)
def mill(o,tool,join=False):
    mod = o.modifiers.new('mill','BOOLEAN')
    mod.operation = 'UNION' if join else 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = tool
    with bpy.context.temp_override(object=o,active_object=o):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    D.objects.remove(tool,do_unlink=True)
    assert len(o.data.vertices), 'empty cut'
    return o
def add(o,tool):
    return mill(o,tool,True)
def finish(num,o,k,centre=None,group=None):
    pid = f'PC-{num}'
    row = parts[pid]
    if centre is None:
        coords = list(zip(*(v.co for v in o.data.vertices)))
        centre = V([(min(c)+max(c))/2 for c in coords])
    edit(o)
    o.data.transform(M.Scale(.001,4)@M.Translation(-centre))
    o.location = centre*.001
    o.data.name = pid
    o.data.materials.clear()
    o.data.materials.append(D.materials.get('K.'+k) or material('K.'+k))
    def identify(ob,mg):
        objects = pieces.setdefault(num,[])
        ob.name = f'{pid}__{len(objects)+1:03}'
        ob['instance_id'] = ob.name
        ob['part_id'],ob['part_name'],ob['finish'] = (row[t] for t in ('part_id','name','finish'))
        ob['armor'] = ob['provisional'] = False
        ob['merge_group'] = mg or row['merge_group']
        if num in (228,234):                            # near is 1, far is 2; copies of a keeper or hook alternate
            side = 1+len(objects)%2
            ob['merge_group'] = f'PC-110_{side}' if num==228 else f'PC-112.hook_{side}'
        if num==234:
            ob['motion_group'] = f'catch_{side}'
        objects.append(ob)
    identify(o,group)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.context.view_layer.update()
    skin(o, fine=True)
    o.select_set(False)
    def copy(offset,orient=identity,mg=None):
        ob = o.copy()
        C.objects.link(ob)
        ob.matrix_world = M.Translation(offset*.001)@orient@o.matrix_world
        identify(ob,mg or group)
    return copy

def nose():
    disc = turned([(299,540),(300,541),(300,569),(299,570),(57.2,570),
                   (56.2,569),(56.2,541),(57.2,540)],112)
    mill(disc,box(-200,200,535,575,150,310))
    mill(disc,box(80,110,535,575,-20.2,20.2))
    mill(disc,box(71.9,118.1,535,546,-28.1,28.1))
    lip = extrude(sector(285,335,226,314,36),528,540)
    edit(lip,1,lambda e: all(v.co.y<539 or hypot(v.co.x,v.co.z)>310 for v in e.verts))
    add(disc,lip)
    for a in (235,258,282,305):
        mill(disc,turned([(14.2,526),(6.5,533.7),(6.5,542)],at=polar(318,a),solid=True))
    finish(207,disc,'Ivory')

    plug = turned([(55,515),(56,516),(56,570),(89,570),(90,571),(90,642),(82,650),
                   (31.2,650),(30.2,649),(30.2,634),(22.2,634),(22.2,521),
                   (30.2,521),(30.2,516),(31.2,515)],64)
    mill(plug,box(80,95,569,651,-20.1,20.1))
    finish(208,plug,'Frame')
    key = box(72,118,540,546,-28,28,1)
    add(key,box(80,110,545,650,-20,20,1))
    finish(209,key,'Frame')
    rim = []
    alpha = degrees(acos((125**2+131**2-14**2)/(2*125*131)))
    beta = degrees(acos((14**2+131**2-125**2)/(2*14*131)))
    for a in range(0,360,45):
        p = polar(131,a)
        rim.extend((p.x+x,p.z+z) for x,z in arc(14,a+180+beta,a+180-beta,22)[:-1])
        rim.extend(arc(125,a+alpha,a+45-alpha,12)[:-1])
    ring = extrude(rim,515,540)
    edit(ring,1,lambda e: abs(e.verts[0].co.y-e.verts[1].co.y)<.01)
    mill(ring,turned([(58,514),(56,516),(56,539),(58,541)],64,solid=True))
    finish(210,ring,'Frame')
    bush = turned([(21.5,588),(22,588.5),(22,634),(30,634),(30,649),(29,650),
                   (22.7,650),(22.2,649.5),(22.2,640),(16.2,640),(16.2,588)])
    finish(211,bush,'Rubber')(xyz(y=1155),rot('X',180))
    stud = turned([(15.5,478),(16,478.5),(16,640),(22,640),(22,649.5),(21.5,650)],solid=True)
    mill(stud,box(-25,25,477,515,13,25))
    finish(212,stud,'Copper')
    fork = box(-30,30,495,505,-30,80,1)
    flat = degrees(asin(13.2/16.2))
    mill(fork,extrude(arc(16.2,180-flat,360+flat,56),493,507))
    for s in (-1,1):
        jaw = [(s*x,z) for x,z in ((4,30),(8,30),(8,80),(6.5,80),(4,73))]
        add(fork,extrude(jaw,440,497,bevel=.6))
    finish(213,fork,'Copper')
    nut = extrude(arc(21/cos(pi/6),0,360,6)[:-1],483,495,bevel=1)
    mill(nut,turned([(18,482),(16,484),(16,494),(18,496)],solid=True))
    return finish(214,nut,'Chrome',group='PC-100')

def cover():
    half = degrees(acos(199/299))
    cap = extrude([(-199,150),(199,150)]+arc(299,half,180-half,48),540,570,bevel=1)
    mill(cap,box(-180,180,548,562,147,156))
    for a in (70,110):
        mill(cap,radial(a,555,[(6,281),(6,291),(11.2,291),(11.2,301)]))
    hollow = [(x+s*35,z+225) for s,a in ((1,-90),(-1,90)) for x,z in arc(15,a,a+180,32)]
    mill(cap,extrude(hollow,537,552,bevel=1))
    finish(271,cap,'Ivory')
    lips = [(548.2,156),(548.2,151)]
    for c in (551.2,558.8):
        lips.extend((c+y,151+z) for y,z in arc(3,180,360,32)[1:])
        if c<555:
            lips.extend([(555,152.2),(555.8,151)])
    lips.append((561.8,156))
    finish(272,extrude(lips,-180,180,'X'),'Rubber')


stations = [370,-30,-430,-830]
pivot = xyz(225.2,370,303)
def repeat_catch(num,o,k,centre=None):
    o.data.transform(M.Translation(xyz(y=370)))
    copy = finish(num,o,k,centre)
    for y in stations:
        if y!=370:
            copy(xyz(y=y-370))
        copy(xyz(y=y+370),rot('Z',180))

def latch():
    # The upper lip climbs at 45 degrees until it meets the rolled edge.
    outer = arc(398,40.5,46.4,10)
    inner = arc(390,degrees(asin(270.7/390)),40.5,6)
    profile = outer+[(274.4,282.1),(268,275.7),(268,270.7)]+inner
    keeper = extrude(profile,-30,30)
    edit(keeper,1,lambda e: abs(e.verts[0].co.y-e.verts[1].co.y)<.01)
    for y in (-20,20):
        mill(keeper,radial(42.5,y,[(10.2,388),(4.5,393.7),(4.5,400)]))   # countersunk from inside
    repeat_catch(228,keeper,'Chrome')

    # Cut the channel from solid stock. Leave a relieved roof above the eye
    # and the spring seat, and a full-depth bridge across the trailing end.
    body = extrude(sector(384,390,50,60,16),-32.5,32.5)
    edit(body,1,lambda e: abs(e.verts[0].co.y-e.verts[1].co.y)<.01)
    add(body,extrude(sector(366,386,50,60,16),-12.5,12.5))
    mill(body,extrude(sector(362,389.45,49.5,59.3,20),-6.25,6.25))
    mill(body,drill(6,-15,15,xyz(225.2,0,303)))
    for y in (-22.5,22.5):
        mill(body,radial(57.5,y,[(4.5,382),(4.5,392)]))
    mill(body,radial(56.7,0,[(7.5,365),(7.5,392)]))
    repeat_catch(233,body,'Frame')

    def rt(r,t):
        p = polar(r,56.7)+polar(t,146.7)
        return (p.x,p.z)
    nose = [(267,279),(267,270.2),(272,270.2),(272,267.5),(267,262.7),
            (259,262.7),(259,268)]
    web = [rt(370,-27),rt(370,370*sin(radians(1.8))),rt(381,381*sin(radians(1.8))),
           rt(384,7.2),rt(384,-7.2),rt(382,-14),rt(382,-29),(259,279)]
    hook = extrude(nose+web,-6,6)
    add(hook,drill(11,-6,6,xyz(225.2,0,303)))
    mill(hook,drill(6.2,-8,8,xyz(225.2,0,303)))
    edit(hook,.65,lambda e: abs(e.verts[0].co.y-e.verts[1].co.y)<.01)
    repeat_catch(234,hook,'Chrome',pivot)

def round_wire(mesh,axis):
    # skin() breaks every edge past 30 degrees: shade the six-sided wire round instead,
    # keep its ends crisp, and leave it worn all over with no dark corners.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    for e in bm.edges:
        e.smooth = e.calc_face_angle()<1.2 and not any(abs(f.normal.dot(axis))>.9999 for f in e.link_faces)
    normals = corner_normals(bm)
    bm.to_mesh(mesh)
    bm.free()
    mesh.normals_split_custom_set(normals)
    colour = mesh.color_attributes['COLOR_0'].data
    for p in mesh.polygons:
        wear = .08 if abs(p.normal.dot(axis))>.9999 else 1
        for i in p.loop_indices:
            x,y = mesh.vertices[mesh.loops[i].vertex_index].co[:2]
            colour[i].color = (wear,0,.12+.21*wear+.09*sin(x*34+y*57),colour[i].color[3])

def spring():
    # Six helical turns, closed and ground on the two bearing faces.
    n, m = 96, 6          # sixteen sections a turn, a six-sided wire
    v,f = [],[]
    for i in range(n+1):
        t = i/16
        h = .25+2.16*t+(24.5-6*2.16)*min(1,max(0,(t-1)/4))
        tangent = polar(1,360*t+90)
        pitch = 2.16 if t<1 or t>5 else 2.16+(24.5-6*2.16)/4
        normal = (xyz(y=1)-tangent*(pitch/(12*pi))).normalized()
        for j in range(m):
            a = j*2*pi/m
            p = polar(6+cos(a),360*t,h)+normal*sin(a)
            p.y = max(0,min(25,p.y))-12.5
            v.append(p)
        if i:
            f.extend(band((i-1)*m,i*m,m))
    f.extend((tuple(range(m)),tuple(range(n*m,n*m+m))))
    o = edit(raw(v,f))
    base = polar(396.5,56.7,370)
    aim = rot('Y',-56.7)@rot('Z',-90)
    o.data.transform(M.Translation(base)@aim)
    copy = finish(235,o,'Chrome',base,'PC-112')
    round_wire(o.data,polar(1,56.7))
    for y in stations:
        if y!=370:
            copy(xyz(y=y-370))
        copy(xyz(y=y+370),rot('Z',180))
    def contact(p):
        copy(p-aim.inverted()@base,aim.inverted(),'PC-170')
    return contact

nut = nose()
cover()
latch()
coil = spring()
for axis in [xyz()]+[polar(110,a) for a in (45,165,285)]:
    nut(axis+xyz(y=-183),identity,'PC-170')
    coil(axis+xyz(y=311.5))
bpy.context.view_layer.update()

def solids():
    total = 0
    counts = {}
    groups = {}
    for num,obs in pieces.items():
        o = obs[0]
        assert len(obs)==int(parts[o['part_id']]['qty']), num
        for ob in obs:
            assert ob.data==o.data and ob.parent is None
            groups.setdefault(ob['merge_group'],set()).add(ob.get('motion_group'))
        bm = bmesh.new()
        bm.from_mesh(o.data)
        counts[num] = sum(len(f.verts)-2 for f in bm.faces)
        total += counts[num]
        bad = [e for e in bm.edges if not e.is_manifold or not e.is_contiguous]
        if bad: print(num, [(e.is_manifold,e.calc_length()) for e in bad[:6]])
        assert not bad and bm.calc_volume(signed=True)>0,(num,len(bad),bm.calc_volume(signed=True))
        seen = set()
        stack = [next(iter(bm.verts))]
        while stack:
            v = stack.pop()
            if v not in seen:
                seen.add(v)
                stack.extend(e.other_vert(v) for e in v.link_edges)
        assert len(seen)==len(bm.verts),num
        bm.free()
    assert all(len(g)==1 for g in groups.values())
    print(counts)
    print('Closed, connected solids, groups and quantities PASS',len(C.objects),'pieces',total,'triangles')
    assert total<=25000,total

solids()


# Inspect the finished triangles in assembly coordinates, in mm.
X,Y,Z = xyz(1),xyz(y=1),xyz(z=1)
class Solid:
    def __init__(self,ob,change=identity):
        self.name = ob.name
        mat = change@M.Scale(1000,4)@ob.matrix_world
        self.v = [mat@v.co for v in ob.data.vertices]
        self.f = [tuple(t.vertices) for t in ob.data.loop_triangles]
        self.tree = BVHTree.FromPolygons(self.v,self.f,all_triangles=True)
        self.lo = V([min(c) for c in zip(*self.v)])
        self.hi = V([max(c) for c in zip(*self.v)])
    def hit(self,start,direction):
        point = self.tree.ray_cast(start,direction)[0]
        assert point is not None,(self.name,'miss',start,direction)
        return point
    def inside(self,p,tol=.003):
        if any(x<=a+tol or x>=b-tol for x,a,b in zip(p,self.lo,self.hi)):
            return False
        _,normal,_,distance = self.tree.find_nearest(p)
        if distance<tol or self.tree.ray_cast(p+normal*tol,-normal,2*tol)[0] is not None:
            return False
        ray = xyz(.317,.83,.421).normalized()
        n = self.tree.ray_cast(p,ray)[1]
        return n is not None and n.dot(ray)>0

geo = {n:[Solid(o) for o in obs] for n,obs in pieces.items()}
def clear(a,b):
    if any(l>=h-.002 or r<=k+.002 for l,r,k,h in zip(a.lo,a.hi,b.lo,b.hi)):
        return
    cross = a.tree.overlap(b.tree)
    for src,tgt,ix in ((a,b,0),(b,a,1)):
        # Detect containment as well as edge penetration between exterior vertices.
        if not cross:
            assert not tgt.inside(src.v[0]),(src.name,tgt.name,'containment')
            continue
        ids = {pair[ix] for pair in cross}
        for j in {k for i in ids for k in src.f[i]}:
            p = src.v[j]
            assert not tgt.inside(p),(src.name,tgt.name,'vertex',tuple(p),tgt.tree.find_nearest(p))
        edges = {tuple(sorted((u,v))) for i in ids for u,v in zip(src.f[i],src.f[i][1:]+src.f[i][:1])}
        for u,v in edges:
            p,q = src.v[u],src.v[v]
            for start,end in ((p,q),(q,p)):
                d = end-start
                length = d.length
                if length<.02:
                    continue
                d.normalize()
                hit,n,_,s = tgt.tree.ray_cast(start+d*.005,d,length-.01)
                if hit is not None and n.dot(d)<-.001:
                    sample = hit+d*min(.025,(length-s-.005)*.5)
                    assert not tgt.inside(sample),(src.name,tgt.name,'edge',tuple(sample))
def separation():
    from itertools import combinations
    for (n,a),(m,b) in combinations([(n,o) for n,obs in geo.items() for o in obs],2):
        if {n,m}=={272,207}: # proud lips, before compression
            continue
        clear(a,b)
    print('Static separation PASS (uncompressed seal excepted)')

def motion():
    body,hook,keeper,spring = [geo[n][0] for n in (233,234,228,235)]
    spin = M.Translation(pivot)@rot('Y',8)@M.Translation(-pivot)
    loose = Solid(pieces[234][0],spin)
    clear(loose,body)
    # Moving lid parts stay inward of the keeper's innermost X, for the
    # entire vertical sweep. Spring length changes as the tail rises.
    for a in (body,loose,spring):
        assert a.hi.x<keeper.lo.x,(a.name,keeper.name,a.hi.x,keeper.lo.x)
    for mm in range(1,61):
        clear(Solid(pieces[234][0],M.Translation(Z*mm)@spin),keeper)
    top = hook.hit(xyz(270,370,270.5),-Z)
    lip = keeper.hit(xyz(270,370,270.5),Z)
    near(hook.hi.x-keeper.lo.x,4,'underlap',.01)
    near(lip.z-top.z,.5,'lip gap',.01)
    print('Latch PASS 8 degrees, lift 1..60 mm, underlap %.3f, gap %.3f, released clearance %.3f' %
          (hook.hi.x-keeper.lo.x,lip.z-top.z,keeper.lo.x-loose.hi.x))
    # The full swept blade fills this prism. Similarly use the complete
    # cover/gasket envelope above the sill, starting at the seated height.
    for a,block in [(geo[213][0],box(-4,4,400,485,30,180)),
                    (geo[207][0],box(-199,199,540,570,150,450))]:
        bpy.context.view_layer.update()
        clear(a,Solid(block))
        D.objects.remove(block,do_unlink=True)
    print('Blade drop and cover descent PASS')

def near(value,target,label,tol=.5):
    assert abs(value-target)<=tol,(label,value,target)
def one(n):
    return geo[n][0]
separation()
motion()


def sizes():
    def bounds(n,lo,hi,i=0):
        o = geo[n][i]
        for p,target in ((o.lo,lo),(o.hi,hi)):
            for v,t in zip(p,target):
                if t is not None:
                    near(v,t,o.name)
    def measure(n,start,direction,expected,i=0):
        p = geo[n][i].hit(start,direction)
        near((p-start).length,expected,(n,start,direction))
    def surface(n,p,d):
        # Sample a specified point on a face, starting 0.8 mm in free space.
        measure(n,p+d*.8,-d,.8)
    def bore(n,y,diam,i=0):
        for direction in (Z,-Z):
            measure(n,y*Y,direction,diam/2,i)
    def hole(n,a,r,y,diam):
        for d in (Y,-Y):
            measure(n,polar(r,a,y),d,diam/2)
    def span(n,lo,hi,a=0):
        d = polar(1,a)
        vv = [v.dot(d) for v in one(n).v]
        near(min(vv),lo,n)
        near(max(vv),hi,n)
    bounds(207,(-300,528,-335),(300,570,None))
    for sign in (-1,1):
        measure(207,xyz(0,555,180),X*sign,200)
        measure(207,xyz(95,556,0),Z*sign,20.2)
        measure(207,xyz(95,542,0),Z*sign,28.1)
        measure(207,xyz(95,542,0),X*sign,23.1)
        measure(207,xyz(95,554,0),X*sign,15)
    measure(207,xyz(0,555,185),-Z,35)
    measure(207,xyz(76,538,0),Y,8)
    bore(207,553,112.4)
    for r,y,d in [(285,534,-1),(335,534,1),(300,555,1)]:
        surface(207,polar(r,270,y),-Z*d)
    for a,d in [(226,-1),(314,1)]:
        surface(207,polar(319,a,534),polar(d,a+90))
    for a in (235,258,282,305):
        for y,r in [(528.1,12.1),(534,6.5),(539,6.5)]:
            measure(207,polar(318,a,y),polar(1,a),r)
    bounds(208,(-90,515,-90),(None,650,90))
    for y,d in [(517,60.4),(522,44.4),(633,44.4),(635,60.4)]:
        bore(208,y,d)
    for y,r in [(520,56),(569,56),(572,90),(642,90),(646,86),(649.9,82.1)]:
        surface(208,xyz(-r,y),-X)
    for y in (570.5,615,641):
        measure(208,xyz(85,y),-X,5)
        for sign in (1,-1):
            measure(208,xyz(85,y),sign*Z,20.1)
    measure(208,xyz(25,510),Y,11)
    measure(208,xyz(25,652),-Y,18)
    bounds(209,(72,540,-28),(118,650,28))
    surface(209,xyz(75,546),Y)
    for s in (-1,1):
        surface(209,xyz(95+s*15,600),X*s)
        surface(209,xyz(95,620,20*s),Z*s)
    bounds(210,(None,515,None),(None,540,None))
    bore(210,525,112)
    for a in range(0,360,45):
        for offset,rr in [(0,117),(22.5,125)]:
            u = polar(1,a+offset)
            measure(210,u*140+Y*526,-u,140-rr)
        for d in (-1,1):
            measure(210,polar(120,a,526),polar(d,a+90),sqrt(14**2-11**2))
    for i,face,sign in ((0,650,-1),(1,505,1)):
        bounds(211,(-30,min(face,face+sign*62),-30),(30,max(face,face+sign*62),30),i)
        bore(211,face+sign*5,44.4,i)
        bore(211,face+sign*45,32.4,i)
        measure(211,xyz(20,face),sign*Y,10,i)
        measure(211,xyz(26,face+25*sign),-sign*Y,9,i)
        measure(211,xyz(32,face+28*sign),-X,10,i)
    bounds(212,(-22,478,-22),(22,650,22))
    for y,z in [(480,13),(514.9,13),(515.1,16),(639,16),(640.5,22),(649.9,21.6)]:
        surface(212,xyz(0,y,z),Z)
    measure(212,xyz(19,635),Y,5)
    bounds(213,(-30,440,-30),(30,505,80))
    measure(213,Y*500,Z,13.2)
    for s in (-1,1):
        measure(213,Y*500,X*s,16.2)
        measure(213,xyz(0,460,50),s*X,4)
        measure(213,xyz(10*s,480,55),-s*X,2)
        measure(213,xyz(6*s,480,20),Z,10)
        measure(213,xyz(0,460,79),s*X,6.14)
    measure(213,xyz(20,480),Y,15)
    bounds(214,(None,483,-21),(None,495,21))
    bore(214,490,32)
    for a in (30,90,150):
        span(214,-21,21,a)
    bounds(271,(-199,540,150),(199,570,299))
    for d in (-1,1):
        measure(271,xyz(0,555,153),d*X,180)
        measure(271,xyz(10,555,153),d*Y,7)
        measure(271,xyz(0,545,225),d*X,50)
        measure(271,xyz(0,545,225),d*Z,15)
    measure(271,xyz(0,555,146),Z,10)
    measure(271,xyz(0,538,225),Y,14)
    for a in (70,110):
        hole(271,a,296,555,22.4)
        hole(271,a,286,555,12)
        for offset,depth in ((0,19),(8,9)):
            measure(271,polar(300,a,555+offset),-polar(1,a),depth)
    bounds(272,(-180,548.2,148),(180,561.8,156))
    for y in (551.2,558.8):
        measure(272,xyz(0,y,145),Z,3)
    bounds(228,(268,340,None),(None,400,None))
    for r,d in ((390,-1),(398,1)):
        surface(228,polar(r,43,370),polar(d,43))
    for a,d in ((40.5,-1),(46.4,1)):
        near(min((p-polar(398,a,341)).length for p in one(228).v),0,228)
    for x in (268.1,271,274):
        measure(228,xyz(x,370,300),-Z,300-(x+7.7))
        measure(228,xyz(x,370,265),Z,5.7)
    for y in (350,390):
        hole(228,42.5,397,y,9)
        hole(228,42.5,390.1,y,16.2)
    bounds(233,(None,337.5,None),(None,402.5,None))
    for a,d in ((50,-1),(60,1)):
        surface(233,polar(375,a,379),polar(d,a+90))
    for s in (1,-1):
        p = polar(373,51,370)
        measure(233,p,s*Y,6.25)
        measure(233,p+Y*(15*s),-s*Y,2.5)
        for u in (X,Z,-Z,-X):
            measure(233,pivot+Y*(9*s),u,6)
        hole(233,57.5,386,370+22.5*s,9)
    for y,r,d in [(379,366,-1),(379,390,1),(395,384,-1),(395,390,1)]:
        surface(233,polar(r,52,y),polar(d,52))
    hole(233,56.7,389.7,370,15)
    bounds(234,(None,364,None),(272,376,None))
    for d in (X,Z,-X,-Z):
        measure(234,pivot,d,6.2)
    for d in (polar(1,53.38),polar(-1,53.38)):
        measure(234,pivot+12*d,-d,1)
    for x,z in ((267,279),(267,270.2),(272,270.2),(272,267.5),(267,262.7),(259,262.7),(259,279)):
        near(one(234).tree.find_nearest(xyz(x,370,z))[3],0,(234,x,z))
    assert min(hypot(v.x,v.z) for v in one(234).v)>=365
    near(max(degrees(atan2(v.z,v.x)) for v in one(234).v),58.5,234,.06)
    surface(234,polar(384,56.7,370),polar(1,56.7))
    for i in range(8):
        sign = (-1)**i
        y = stations[i//2]
        for n in (228,233,234,235):
            s = geo[n][i]
            near((s.lo.y+s.hi.y)/2,y,n)
            assert s.lo.x*sign>0
        near((pieces[234][i].location*1000-xyz(sign*225.2,y,303)).length,0,234)
        u = polar(1,56.7 if sign>0 else 123.3)
        for func,target in ((min,384),(max,409)):
            near(func(p.dot(u) for p in geo[235][i].v),target,235)
    for i,axis in enumerate([xyz()]+[polar(110,a) for a in (45,165,285)]):
        for n,j,y,h in [(214,i+1,300,12),(235,i+8,299,25)]:
            o = geo[n][j]
            near(((o.lo+o.hi)*.5-axis-xyz(y=y+h/2)).length,0,o.name)
            near(o.lo.y,y,o.name)
            near(o.hi.y,y+h,o.name)
    wire = geo[235][8]
    near(wire.hi.x-wire.lo.x,14,235)
    near(min(hypot(v.x,v.z) for v in wire.v),5,235)
    # Count complete loops and measure the wire across each crossing.
    for turn in range(6):
        p = xyz(6,299+.25+turn*2.16+max(0,turn-1)*2.885)
        for s in (-1,1):
            measure(235,p,X*s,1,8)
    print('Mesh dimensions, pivots, stations and spring turns PASS')
sizes()
bpy.context.view_layer.objects.active = None
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest/(tag+'.blend')),compress=True)


# Temporary studio for the evidence board. These changes are never saved.
def evidence():
    S.render.engine = 'CYCLES'
    S.cycles.samples = 12
    S.cycles.use_denoising = True
    S.cycles.max_bounces = 4
    S.render.film_transparent = True
    S.render.resolution_x = S.render.resolution_y = 610
    S.render.resolution_percentage = 100
    S.render.image_settings.file_format = 'PNG'
    S.render.image_settings.color_mode = 'RGBA'
    S.view_settings.view_transform = 'AgX'
    S.view_settings.look = 'AgX - Medium High Contrast'
    S.world = D.worlds.new('Studio')
    S.world.use_nodes = True
    S.world.node_tree.nodes.get('Background').inputs[0].default_value = (.52,.60,.73,1)
    cam = D.objects.new('Ortho',D.cameras.new('Ortho'))
    S.collection.objects.link(cam)
    S.camera = cam
    cam.data.type = 'ORTHO'
    lights = []
    for pos,w,h,p,c in [
        ((-1.3,1.8,1.45),1.8,1.1,104,(1,.91,.79)),
        ((1,.45,1.4),.55,2,72,(.73,.83,1)),
        ((.53,1.8,.08),1.25,1.1,25,(.96,.98,1)),
        ((0,1,-1),1.5,.38,27,(.95,.98,1)),
        ((-.5,-1.1,.95),2,.5,102,(.81,.9,1))]:
        l = D.lights.new('Panel','AREA')
        l.shape = 'RECTANGLE'
        l.color = c
        lamp = D.objects.new('Panel',l)
        S.collection.objects.link(lamp)
        lights.append((lamp,xyz(*pos),w,h,p))
    home = {o:o.matrix_world.copy() for o in C.objects}
    def frame(i,view,layout):
        orientation = V(view).to_track_quat('Z','Y')
        right,up,normal = [orientation@d for d in (X,Y,Z)]
        for ob in C.objects:
            ob.hide_render = True
        points = []
        for key,move in layout.items():
            num,j = key if isinstance(key,tuple) else (key,0)
            o = pieces[num][j]
            o.hide_render = False
            o.matrix_world = home[o]
            if i==4 and num==234:
                p = pivot*.001
                o.matrix_world = M.Translation(p)@rot('Y',8)@M.Translation(-p)@home[o]
            if i==4 and num==235:
                # In the released illustration only, compress the wire against
                # the turned tail. The outer bearing face remains at r=409.
                u = polar(1,56.7)
                seat = pivot+rot('Y',8)@(u*384+370*Y-pivot)
                outward = rot('Y',8)@u
                original = o.data
                o.data = original.copy()
                for v in o.data.vertices:
                    h = 1000*v.co.dot(u)
                    foot = 1000*v.co+u*(384-h)+370*Y
                    deflection = (seat-foot).dot(outward)/outward.dot(u)
                    v.co += u*((12.5-h)*deflection*.001/25)
            if i==5:
                # Spread on the image plane while preserving each orientation.
                o.location += (right*move[0]+up*move[1])*.001
            else:
                o.location += V(move)*.001
            bpy.context.view_layer.update()
            points.extend(orientation.inverted()@(o.matrix_world@v.co) for v in o.data.vertices)
        dims = [(min(c),max(c)) for c in zip(*points)]
        centre = orientation@V([(a+b)/2 for a,b in dims])
        size = max(b-a for a,b in dims[:2])*1.11
        cam.data.ortho_scale = size
        cam.location = centre+normal*(size*3)
        cam.rotation_euler = orientation.to_euler()
        for lamp,pos,w,h,power in lights:
            lamp.location = centre+size*(right*pos.x+normal*pos.y+up*pos.z)
            lamp.rotation_euler = (centre-lamp.location).to_track_quat('-Z','Y').to_euler()
            lamp.data.size,lamp.data.size_y = size*w,size*h
            lamp.data.energy = power*size**2
        S.render.filepath = str(work/f'{i}.png')
        bpy.ops.render.render(write_still=True)
        if i==4:
            pieces[235][0].data = original
    home_nose = {n:(0,0,0) for n in [207,208,209,210,211,(211,1),212,213,214,271,272]}
    frame(0,(.26,1,.24),home_nose)
    frame(1,(.45,-1,.27),home_nose)
    frame(2,(1,.72,1.05),{214:(0,-398,0),213:(0,-321,0),(211,1):(0,-252,0),
          210:(0,-135,0),208:(0,28,0),209:(105,28,-38),211:(0,164,0),212:(0,370,0)})
    frame(3,(.006,-1,-.004),{n:(0,0,0) for n in (228,233,234,235)})
    frame(4,(.28,-1,.32),{n:(0,0,0 if n==228 else 29) for n in (228,233,234,235)})
    frame(5,(-.5,-1,-.46),{228:(24,-11),233:(-20,0),234:(-16,-62),235:(16,29)})

if 'evidence' in sys.argv:
    evidence()

