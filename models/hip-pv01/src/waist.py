"""blender -b -t 3 --factory-startup --python-exit-code 1 -P models/hip-pv01/src/waist.py

Dimensions in mm about the lean axis, +Y forward. Each UID is a workshop item.
Use -- sheets or -- audit for the review passes.
"""
import bpy
import bmesh
import json
import sys
from math import cos, sin, pi, atan2, hypot, sqrt
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output' / 'waist'
OUT.mkdir(exist_ok=True)
sys.path[:0] = [str(ROOT / 'src'), str(ROOT.parent / 'kit/src')]
from finish import finish

game = json.loads((ROOT.parents[1] / 'game/workshop/assets/hip-workshop.json').read_text())
D = bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
F, S, G, O, B, R, C, T = 'Frame Steel Gap Ochre Bronze Red Chrome Rubber'.split()
palette = {F:'414b54', S:'9ba1a2', G:'1c2329', O:'ee9f18', B:'ad7842',
           R:'c5452d', C:'d0d8de', T:'242629'}
for name, hexcode in palette.items():
    mat = D.materials.new('K.' + name)
    mat.diffuse_color = [pow(int(hexcode[i:i+2], 16)/255, 2.2) for i in (0,2,4)] + [1]
    mat.metallic = .12 if name in (T,O,R) else .78 if name in (C,B,S) else .42
    mat.use_backface_culling = True
    mat.roughness = .23 if name == C else .36 if name in (S,B) else .53

    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Metallic'].default_value = mat.metallic
    shader.inputs['Roughness'].default_value = mat.roughness

X = Matrix.Rotation(pi/2, 4, 'Y')
Y = Matrix.Rotation(-pi/2, 4, 'X')
Z = Matrix.Identity(4)
sides = (-1, 1)
pieces = []
models = {}
frames = {'pelvis':1700, 'hip_yaw':310, 'hip_lean':0}


def source(uid):
    if uid.startswith('liner'):
        return {'liner-yaw':'hip_yaw','liner-lean':'hip_lean','liner-floor':'pelvis'}[uid],Vector((0,0,0))
    family = uid.split('__')[0]
    frame = ('hip_lean' if family in ('PV-320','PV-321','PV-404') else
             'hip_yaw' if family.startswith(('PV-31','PV-33','PV-P')) else 'pelvis')
    x,z,y = game['sources'][uid]['position']
    return frame, Vector((1000*x,-1000*y,1000*z-frames[frame]))


def solid(verts, faces, m=F, edge=0):
    mesh = D.meshes.new('casting')
    mesh.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    if edge:
        edges = [e for e in bm.edges if e.calc_face_angle(0) > .54]
        bmesh.ops.bevel(bm, geom=edges, offset=edge, segments=1, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(D.materials['K.'+m])
    obj = D.objects.new('cast', mesh)
    scene.collection.objects.link(obj)
    pieces.append(obj)
    return obj


def strip(n, layers=2, closed=False):
    return [(i*n+j, i*n+(j+1)%n, ((i+1)%layers)*n+(j+1)%n, ((i+1)%layers)*n+j)
            for i in range(layers if closed else layers-1) for j in range(n)]


def prism(poly, a, b, m=F, edge=0, axis=Z, centre=(0,0,0), scale=1):
    n = len(poly)
    return solid([Vector(centre)+axis@Vector((x*k,y*k,z)) for z,k in ((a,1),(b,scale)) for x,y in poly],
                 strip(n)+[tuple(range(n)),tuple(range(n,2*n))],m,edge)


def box(p, size, m=F, edge=0, axis=Z, corner=0):
    x,y,z = [v/2 for v in size]
    w = corner
    poly = [(-x,-y),(x,-y),(x,y),(-x,y)] if not w else [
        (-x+w,-y),(x-w,-y),(x,-y+w),(x,y-w),(x-w,y),(-x+w,y),(-x,y-w),(-x,-y+w)]
    return prism(poly,-z,z,m,edge,axis,p)


def turn(p, profile, m=F, n=32, axis=Z, bore=True):
    verts = [Vector(p)+axis@Vector((r*cos(2*pi*i/n),r*sin(2*pi*i/n),z))
             for r,z in profile for i in range(n)]
    faces = strip(n,len(profile),bore)
    if not bore:
        faces += [tuple(range(n)),tuple(range(len(verts)-n,len(verts)))]
    return solid(verts,faces,m)


def drum(p,r,h,m=F,inner=0,edge=0,n=32,axis=Z):
    z = h/2
    path = [(r,-z),(r,z)] if not edge else [(r-edge,-z),(r,-z+edge),(r,z-edge),(r-edge,z)]
    if inner:
        path += [(inner,z),(inner,-z)]
    return turn(p,path,m,n,axis,bool(inner))


def cut(obj,*tools):
    for cutter in tools:
        mod = obj.modifiers.new('bore','BOOLEAN')
        mod.operation = 'DIFFERENCE'
        mod.solver = 'EXACT'
        mod.object = cutter
        bpy.context.view_layer.update()
        old = obj.data
        obj.data = D.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        obj.modifiers.remove(mod)
        D.meshes.remove(old)
        pieces.remove(cutter)
        D.objects.remove(cutter, do_unlink=True)
        assert len(obj.data.polygons)
    return obj


def circle(r,n=24,start=.5):
    for i in range(n):
        a = (i+start)*2*pi/n
        yield r*cos(a),r*sin(a)


def part(uid, piece=None):
    frame, origin = source(uid)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for obj in pieces:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = pieces[0]
    if len(pieces)>1:
        bpy.ops.object.join()
    obj = pieces[0]
    pieces.clear()
    obj.data.transform(Matrix.Scale(.001,4))
    finish(obj.data)
    # The kit shader uses screen derivatives. Share corner masks at a
    # vertex and weight the bevel normals towards their broad neighbours.
    mesh = obj.data
    mesh.uv_layers.remove(mesh.uv_layers.active)
    mask = mesh.color_attributes['COLOR_0']
    colours = [(0.,0.,0.,1.)]*len(mesh.vertices)
    for loop in mesh.loops:
        v = loop.vertex_index
        colours[v] = tuple(map(max,colours[v],mask.data[loop.index].color))
    mesh.color_attributes.remove(mask)
    mask = mesh.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='POINT')
    for item,col in zip(mask.data,colours):
        item.color = col
    mesh.color_attributes.active_color = mask
    for poly in mesh.polygons:
        poly.use_smooth = True
    for e in mesh.edges:
        e.use_edge_sharp = False
    mesh.set_sharp_from_angle(angle=1.12)
    mod = obj.modifiers.new('Seat normals','WEIGHTED_NORMAL')
    mod.keep_sharp = True
    mod.weight = 70
    bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.data.transform(Matrix.Translation(-origin*.001))
    obj.location = origin*.001
    if uid not in models:
        root = obj
        if piece:
            root = D.objects.new(uid,None)
            scene.collection.objects.link(root)
        root.name = uid
        root['instance_id'] = uid
        root['part_id'] = uid.split('__')[0]
        root['render_frame'] = frame
        root['merge_group'] = {'pelvis':'waist-base','hip_yaw':'yoke','hip_lean':'cradle'}[frame]
        root['motion_group'] = frame
        models[uid] = root
    if piece:
        obj.parent = models[uid]
        obj.name = uid+'_'+piece
    obj.data.name = obj.name


def cradle():
    # Continuous load rails with bored pad bosses and two transverse ties.
    for s in sides:
        x = s*840
        rail = box((x,0,355),(272,1100,70),F,6,corner=30)
        cut(rail,box((s*870,0,322),(260,164,56)))
        for t in sides:
            y = t*580
            cut(rail,drum((x,y,350),141,140,n=48))
            drum((x,y,356),140,72,F,19,5,48)
            drum((x,y,396),131,8,S,38,2,48)
            drum((x,y,395),38,6,G,19,1,48)
            # Holes are on the key centreline, 60 mm apart.
            for d in sides:
                cut(rail,drum((920*s,t*250+d*30,355),7,100,n=12))
            pad = box((920*s,t*250,395),(92,148,10),S,2,corner=12)
            for d in sides:
                cut(pad,drum((920*s,t*250+d*30,395),7,20,n=12))
            lug = box((s*784,t*250,395),(72,136,10),F,2,corner=15)
            cut(lug,drum((s*784,t*250,395),14,30,n=20))
            drum((s*784,t*250,400.5),24,1,S,14,0,20)
            cut(rail,drum((s*784,t*250,390),14,52,n=20))
            drum((s*784,t*250,380),11,30,G,0,2,12)
        # Inboard load webs keep the cap screws and the service face clear.
        prism([(72,-96),(72,96),(-225,196),(-320,196),(-320,-196),(-225,-196)],
              -46,46,F,6,X,(s*629,0,0))
        drum((s*629,0,0),102,100,F,45,6,40,X)
        drum((s*688,0,0),65,18,S,43,2,32,X)
        # Open saddle drops onto the pre-installed index pin.
        boss = drum((s*713,0,0),48,32,S,27,2,32,X)
        if s>0:
            cut(boss,box((716,0,-37),(40,55,74)))
        box((s*670,0,288),(154,326,64),F,7,corner=24)
        box((s*709,0,237),(82,160,38),F,3,corner=8)
        for t in sides:
            box((s*710,t*159,257),(154,22,126),F,4)
    for t in sides:
        y = t*580
        tie = box((0,y,357),(1480,280,74),F,6)
        for s in sides:
            cut(tie,drum((840*s,y,355),141,120,n=48))
            box((s*340,t*451,337),(164,42,34),F,3)
            pad = box((s*340,y,396),(178,206,4),S,1,corner=24)
            for j in sides:
                x = s*340+j*50
                for block in (pad,tie):
                    cut(block,drum((x,y,390),19,52,n=20))
                drum((x,y,382),18,34,G,10,2,20)
                drum((x,y,398),16,4,B,10,1,20)
            box((s*510,t*716,357),(46,10,26),O,1)
    # Recessed diaphragm closes the view down through the band.
    box((0,0,327),(1410,882,14),G,3)
    for s in sides:
        box((s*691,0,347),(28,880,68),F,4)
        box((0,s*439,351),(1360,26,62),F,4)
    for s in sides:
        for x in (s*611,s*709):
            ear = box((x,520,251),(16,112,140),F,3)
            cut(ear,drum((x,520,220),21,38,n=20,axis=X))
    part('PV-320__001')


def yoke():
    flange = drum((0,0,-270),650,80,F,400,7,96)
    for x,y in circle(550):
        cut(flange,drum((x,y,-270),14,110,n=12))
        drum((x,y,-227.5),32,5,S,14,1,16)
    drum((0,0,-226),485,8,S,400,2,72)
    drum((0,0,-226),649,8,G,636,2,80)
    # Central dirt shield. The service column enters from below.
    shield = drum((0,0,-98),410,248,G,392,4,56)
    cut(shield,box((0,0,-198),(232,900,104)))
    drum((0,0,31),412,10,F,392,2,56)
    for s in sides:
        # Stop land inside the ring, clear of the parked cassette.
        pad = box((0,s*352,-263),(228,174,66),F,5,corner=25)
        for x in (-60,60):
            cut(pad,drum((x,s*300,-240),7,70,n=12))
        # Inboard and outboard plinths connected above the motor.
        box((s*628,0,-206),(80,310,50),F,6,corner=20)
        box((s*711,0,-158),(248,366,44),F,6,corner=20)
        cheek = box((s*770,0,-18),(138,318,236),F,10,corner=45)
        seat = drum((s*775,0,0),145,130,F,80.5,6,44,X)
        cut(cheek,drum((s*770,0,0),81,200,n=44,axis=X))
        for obj in (cheek,seat):
            cut(obj,box((s*712,0,88),(42,106,192)))
        for t in sides:
            for d in sides:
                for obj in (cheek,seat):
                    cut(obj,drum((s*821,90*t,90*d),14,62,n=14,axis=X))
            # Sling holes through the shoulders.
            tab = box((s*762,t*176,-49),(50,66,170),F,5)
            cut(tab,drum((s*762,t*178,4),20,80,n=20,axis=X))
            drum((s*789,t*178,4),25,4,S,20,1,20,X)
            box((s*762,t*208,-75),(28,4,12),O,1)
        # Lower forks run tangentially off the deck.
        for x in (611*s,709*s):
            ear = box((x,469,-251),(16,170,96),F,3)
            cut(ear,drum((x,500,-250),21,44,n=20,axis=X))
        prism([(s*524,287),(s*593,207),(s*708,376),(s*601,401)],-295,-237,F,4)
        box((s*656,389,-250),(122,40,92),F,4)
    part('PV-310__001')


def gear(x,z,count,phase=0):
    # Module 15, common rack pitch. Narrow tips leave backlash.
    r = count*7.5
    for i in range(count):
        a = (i+phase)*2*pi/count
        prism([(r-19,-15),(r+14,-6),(r+14,6),(r-19,15)],-18,18,S,0,
              Matrix.Rotation(a,4,'Z'),(x,0,z))


def bearing():
    # Detachable shoes on the four stand pads. PV-103 occupies their height.
    for s in sides:
        for t in sides:
            box((360*s,430*t,-520),(190,96,60),G,6,corner=16)
    part('PV-300__001','shoes')
    drum((0,0,-474),647,32,F,425,4,84)
    # The outboard bolt pads let the fixed band pass between the last two
    # holes on each side. Their seats are flush with the top of PV-103.
    drum((0,0,-472),730,36,F,642,4,96)
    for x,y in circle(760):
        angle = atan2(y,x)
        # The other sixteen centres are in PV-103 itself.
        if max(abs(x),abs(y))<730:
            continue
        block = box((x,y,-520),(80,76,60),F,4,Matrix.Rotation(angle,4,'Z'),12)
        cut(block,box((0,0,-520),(1461,1461,80),corner=218))
        if abs(y)>730:
            cut(block,box((x,770*(1 if y>0 else -1),-490),(200,64,24)))
        cut(block,drum((x,y,-520),14,90,n=12))
        for j in sides:
            tang = Matrix.Rotation(angle,4,'Z')
            if abs(x)>730:
                box(Vector((x,y,-480))+tang@Vector((-24,j*31,0)),(50,10,20),F,2,tang)
            else:
                box((x+j*29,729*(1 if y>0 else -1),-481),(10,20,18),F,1)
    drum((0,0,-438),651,32,S,425,3,84)
    drum((0,0,-414),640,16,T,430,2,80)
    drum((0,0,-398),652,16,F,425,3,84)
    for x,y in circle(647,8,0):
        rot = Matrix.Rotation(atan2(y,x),4,'Z')@X
        for d,r,h,m in [(7,12,12,B),(17,6,10,S),(24,8,6,B)]:
            drum((x+d*x/647,y+d*y/647,-437),r,h,m,0,1,8,rot)
    drum((0,0,-365),657,50,G,425,4,96)
    gear(0,-364,90)
    face = drum((0,0,-325),648,30,S,425,4,96)
    for x,y in circle(550):
        cut(face,drum((x,y,-325),14,50,n=12))
    cut(face,drum((0,0,-310),494,8,G,460,0,80))
    drum((0,0,-313),492,2,G,462,0,80)
    drum((0,0,-311.5),481,1,B,477,0,80)
    for x,y in circle(612,4,0):
        axis = Matrix.Rotation(atan2(y,x),4,'Z')
        cut(face,box((x,y,-310),(29,10,4),F,0,axis))
        box((x,y,-311.5),(28,9,1),O,0,axis)
    part('PV-300__001','body')


def export():
    bpy.ops.object.select_all(action='DESELECT')
    for obj in scene.objects:
        if obj.type in ('EMPTY','MESH'):
            obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT.parent/'hip-pv01-waist.glb'),use_selection=True,
        export_all_vertex_colors=False,export_extras=True,export_vertex_color='ACTIVE',export_yup=True,export_cameras=False,
        export_format='GLB',export_animations=False)


def drive():
    # Compact offset gearbox above the output wheel, motor alongside.
    gear(810,-364,18,.5)
    drum((810,0,-364),117,36,S,42,2,36)
    drum((810,0,-367),41,50,G,0,3,20)
    drum((810,0,-339),56,14,B,0,2,20)
    case = box((886,0,-308),(290,304,48),F,6,corner=34)
    motor = box((905,0,-264),(252,278,40),F,6,corner=46)
    for x in (770,1010):
        for y in (-120,120):
            cut(case,drum((x,y,-307),14,70,n=12))
            drum((x,y,-247),25,74,F,14,2,16)
            cut(motor,drum((x,y,-258),26,80,n=16))
    drum((904,0,-235),105,18,G,0,3,28)
    drum((904,0,-224),97,4,S,0,1,28)
    drum((904,0,-221),79,2,F,0,0,28)
    for x,y in circle(87,6):
        drum((904+x,y,-220),6,4,G,0,0,6)
    box((1018,0,-407),(32,164,150),F,5,corner=10)
    drum((960,0,-436),53,92,G,0,4,20,X)
    drum((965,0,-436),46,86,F,0,4,20,X)
    box((1029,0,-267),(8,90,24),O,2)

    part('PV-301__001')


def stops():
    for kind, width, depth, h, pitch, bore in [('302',140,140,100,40,14),('314',200,60,80,60,7)]:
        for i in (1,2):
            uid = f'PV-{kind}__{i:03}'
            _, (x,y,z) = source(uid)
            sign = 1 if y>0 else -1
            if kind=='302':
                # The inner corner follows the stationary race.
                body = box((x,y+sign*9,z),(width,depth-18,h),F,4,corner=11)
                cut(body,drum((0,0,z),668,120,n=80))
                cut(body,drum((0,0,-480),731,54,n=96))
            else:
                body = box((x,y,z),(width,depth,h),F,4,corner=8)
            for j in sides:
                p = (x+j*pitch,y,z)
                cut(body,drum(p,bore,h+20,n=16))
            box((x,y+sign*(depth/2-2),z),(width-22,8,h-18),T,2)
            box((x,y+sign*(depth/2+2),z),(24,1,h-26),O)
            part(uid)


def journals():
    for i,s in enumerate(sides,1):
        drum((s*780,0,0),80,100,S,70,2,32,X)
        drum((s*780,0,0),70,94,B,53,1,32,X)
        drum((s*780,0,0),53,100,C,50,1,32,X)
        for t in sides:
            drum((s*780+t*48,0,0),69,4,T,54,0,32,X)
        part(f'PV-311__{i:03}')
        cap = drum((s*860,0,0),140,40,F,44,4,44,X)
        for t in sides:
            for d in sides:
                cut(cap,drum((s*860,t*90,d*90),25,60,n=24,axis=X))
                drum((s*860,t*90,d*90),25,40,F,14,2,24,X)
        cut(cap,drum((s*880,0,0),99,16,n=36,axis=X))
        drum((s*875,0,0),98,6,S,46,1,36,X)
        drum((s*879,0,0),84,2,G,61,0,32,X)
        if s<0:
            drum((-858,0,0),44,36,S,0,2,24,X)
            drum((-878,0,0),25,4,G,0,0,6,X)
        part(f'PV-312__{i:03}')


def locks():
    # The moving grab rings are supplied by module_supports.
    drum((920,0,0),25,200,C,12,2,24,X)
    drum((906,0,0),40,44,F,25,3,24,X)
    drum((934,0,0),37,12,O,25,1,24,X)
    drum((1004,0,0),32,30,S,25,2,12,X)
    drum((986,0,0),31,6,T,25,0,20,X)
    part('PV-313__001')
    drum((0,700,-341),10,78,S,0,1,20)
    drum((0,700,-302),28,44,S,10,2,20)
    drum((0,700,-307),34,30,F,28,2,24)
    drum((0,700,-289),33,6,O,28,1,24)
    part('PV-303__001')


def keys():
    for i in range(1,5):
        uid = f'PV-321__{i:03}'
        _, (x,y,z) = source(uid)
        block = box((x,y,z-10),(80,120,100),S,3,corner=9)
        lead = prism([(-40,-60),(40,-60),(40,60),(-40,60)],40,60,B,1,Z,(x,y,z),.75)
        for t in sides:
            for obj in (block,lead):
                cut(obj,drum((x,y+t*30,z),7,150,n=12))
        part(uid)


def cartridges():
    for i,s in enumerate(sides,1):
        x = 660*s
        base = Vector((x,500,-250))
        tilt = Matrix.Rotation(-atan2(20,470),4,'X')
        def at(d,dx=0,dy=0):
            return base + tilt@Vector((dx,dy,d))
        for d in (0,hypot(470,20)):
            p = at(d)
            drum(p,55,66,F,36,4,28,X)
            drum(p,36,72,B,25,2,24,X)
            drum(p,25,80,S,21,1,24,X)
        drum(at(143),47,190,F,0,4,24,tilt)
        drum(at(64),49,22,S,0,2,24,tilt)
        drum(at(80),48,6,O,0,0,24,tilt)
        drum(at(238),50,26,S,0,2,24,tilt)
        drum(at(258),46,14,G,20,2,24,tilt)
        drum(at(268),40,6,B,20,1,24,tilt)
        drum(at(340),20,180,C,0,1,24,tilt)
        drum(at(404),32,24,S,20,2,8,tilt)
        box(at(166,0,46),(40,10,104),G,2,tilt)
        box(at(160,0,52),(24,6,54),S,1,tilt)
        for d in (141,179):
            drum(at(d,0,55),5,5,G,0,0,6,tilt@Y)
        box(at(277,0,-44),(18,11,286),S,1,tilt)
        box(at(235,0,-45),(25,13,39),F,2,tilt)
        box(at(233,0,-52),(14,2,7),O,0,tilt)
        part(f'PV-330__{i:03}')
        for j,(y,z) in enumerate(((500,-250),(520,220))):
            drum((x+2*s,y,z),20,108,C,0,1,20,X)
            drum((x+59*s,y,z),27,2,S,0,1,16,X)
            drum((x-56*s,y,z),20,8,O,13,1,16,X)
            drum((x+57*s,y,z),20,2,G,0,0,16,X)
            part(f'PV-P40120__{(i-1)*2+j+1:03}')


def services():
    drum((0,0,-595),40,210,F,24,3,32)
    drum((0,0,-477),140,26,S,24,3,36)
    for x,y in circle(115,8):
        drum((x,y,-460),12,8,G,0,1,6)
    drum((0,0,-445),95,38,G,60,2,32)
    for i,(x,y) in enumerate(circle(103,12)):
        drum((x,y,-409),24,40,B if i%3==0 else S,14,2,8)
        drum((x,y,-310),17,190,T,0,0,12)
        drum((x,y,-237),22,40,S,17,1,12)
        drum((x,y,-208),21,16,O if not i%3 else B,11,1,12)
    drum((0,0,-318),124,26,F,84,2,36)
    part('PV-403__001')
    for i,s in enumerate(sides,1):
        face = box((s*799,0,250),(190,156,38),F,4,X,16)
        for j in sides:
            for t in sides:
                y,z = 36*j,250+42*t
                cut(face,drum((s*799,y,z),17,60,n=16,axis=X))
                drum((s*766,y,z),16,32,T,9,1,16,X)
                drum((s*770,y,z),21,20,S,11,2,8,X)
                drum((s*827,y,z),29,18,S,17,2,16,X)
                drum((s*840,y,z),22,14,B,13,1,16,X)
                drum((s*834,y,z),13,24,G,8,0,16,X)
            drum((s*833,0,250+79*j),8,30,C,0,1,12,X)
        part(f'PV-404__{i:03}')


def liners():
    # Band liners based on the daylight study belong to the installed stack. Keep
    # them out of the three transport envelopes and the loose stock.
    # Fixed returns beside PV-103, relieved for the outer bearing lugs.
    for s in sides:
        floor = box((s*885,0,-495),(308,1470,8),G)
        box((s*870,610,-203),(338,8,18),G)
        box((s*1035,610,-260),(10,8,100),G)
        box((s*773,-195,-443),(84,12,104),G)
        box((s*734,-194,-439),(20,10,98),G)
        box((s*730,-230,-485),(10,146,8),G)
        box((s*734,-194,-377),(20,10,26),G)
        for t in sides:
            cut(floor,box((s*764,t*100,-495),(94,106,20)))
    part('liner-floor')
    # A rear wall above the pinion and two webs below the window sills.
    box((0,-429,-100),(2049,16,166),G,1)
    box((0,-429,-194),(1154,16,22),G,1)
    for s in sides:
        box((s*850,-203,-189),(300,8,12),G)
        box((s*638,-204,-195),(132,10,22),G)
        box((s*1007,-80,-189),(28,8,12),G)
        box((s*997,-141,-189),(6,127,12),G)
        box((s*702,-315,-189),(12,224,12),G)
    for s in sides:
        box((s*478,0,-106),(16,1380,158),G,1)
        box((s*478,0,-195),(16,1120,23),G,1)
        box((s*478,0,-213),(16,900,18),G,1)
        box((s*478,0,-221),(16,80,2),G)
        # Return inside the fixed band's swept boundary. The arc at each
        # end keeps the same radius as the daylight study at any lean.
        arc = [(s*sqrt(723**2-h**2),h) for h in range(-185,1,5)]
        prism([(-h,y) for y,h in [(s*650,-185)]+arc+[(s*650,0)]],-10,10,G,0,X)
        box((0,s*580,-195),(20,242,22),G)
        box((0,s*625,-170),(20,90,34),G)
    part('liner-yaw')
    for s in sides:
        # The moving band has a through window on each side.
        box((s*539,0,102),(16,580,420),G,2)
        box((s*539,0,316),(16,580,8),F,1)
        box((s*1031,0,-130),(16,60,102),G,1)
        box((s*1031,-338,110),(16,72,444),G,1)
        box((s*1031,-170,-106),(16,340,20),G,1)
        box((s*1009,0,337),(60,1470,24),G,2)
        box((s*977.5,0,337),(3,320,22),G,1)
        box((0,s*730,337),(1960,18,24),G,1)
        for t in sides:
            box((s*1031,t*729,140),(16,18,370),G,1)
    part('liner-lean')


def build():
    cradle()
    yoke()
    bearing()
    drive()
    stops()
    journals()
    locks()
    keys()
    cartridges()
    services()
    liners()
    bpy.context.view_layer.update()


if __name__=='__main__':
    if 'audit' not in sys.argv:
        build()
    if 'sheets' in sys.argv:
        from waist_views import sheets
        sheets(globals())
    elif 'audit' in sys.argv:
        from waist_audit import review
        review(globals())
    else:
        export()
