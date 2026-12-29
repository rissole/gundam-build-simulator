"""blender -b -t 3 --factory-startup --python-exit-code 1 -P models/hip-pv01/src/waist.py

Dimensions in mm about the lean axis, +Y forward. Each UID is a workshop item.
Use -- sheets or -- audit for the review passes.
"""
import bpy
import bmesh
import json
import sys
from math import cos, sin, pi, radians, atan2, hypot
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output' / 'waist'
OUT.mkdir(exist_ok=True)
sys.path[:0] = [str(ROOT / 'src'), str(ROOT.parent / 'kit/src')]
from finish import finish

game = json.loads((ROOT.parents[1] / 'game/workshop/assets/hip-workshop.json').read_text())
D = bpy.data
scene = bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
F, S, G, O, B, R, C, T = 'Frame Steel Gap Ochre Bronze Red Chrome Rubber'.split()
palette = {F:'414b54', S:'9ba1a2', G:'1c2329', O:'ee9f18', B:'ad7842',
           R:'c5452d', C:'d0d8de', T:'242629'}
for name, hexcode in palette.items():
    mat = D.materials.new('K.' + name)
    mat.diffuse_color = [pow(int(hexcode[i:i+2], 16)/255, 2.2) for i in (0,2,4)] + [1]
    mat.metallic = .12 if name in (T,O,R) else .78 if name in (C,B,S) else .42
    mat.roughness = .23 if name == C else .36 if name in (S,B) else .53

    mat.use_nodes = True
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
        for t in sides:
            y = t*580
            cut(rail,drum((x,y,350),141,140,n=48))
            drum((x,y,356),140,72,F,19,5,48)
            drum((x,y,396),131,8,S,19,2,48)
            drum((x,y,397),38,6,G,19,1)
            # Holes are on the key centreline, 60 mm apart.
            for d in sides:
                cut(rail,drum((920*s,t*250+d*30,355),7,100,n=12))
            pad = box((920*s,t*250,395),(92,148,10),S,2,corner=12)
            for d in sides:
                cut(pad,drum((920*s,t*250+d*30,395),7,20,n=12))
            box((s*784,t*250,395),(72,136,10),F,2,corner=15)
            drum((s*784,t*250,400),24,1,S,14,0,20)
            cut(rail,drum((s*784,t*250,390),14,52,n=20))
            drum((s*784,t*250,380),11,30,G,0,2,12)
        # Inboard load webs keep the cap screws and the service face clear.
        prism([(72,-96),(72,96),(-225,196),(-320,196),(-320,-196),(-225,-196)],
              -46,46,F,6,X,(s*629,0,0))
        drum((s*629,0,0),102,100,F,45,6,40,X)
        drum((s*691,0,0),68,24,S,43,2,32,X)
        # Open saddle drops onto the pre-installed index pin.
        boss = drum((s*716,0,0),50,26,S,27,2,32,X)
        if s>0:
            cut(boss,box((716,0,-37),(40,55,74)))
        box((s*705,0,288),(220,326,64),F,7,corner=24)
        box((s*711,0,237),(78,160,38),F,3,corner=8)
        for t in sides:
            box((s*710,t*159,255),(154,22,132),F,4)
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
    box((0,0,313),(1410,882,14),G,3)
    for s in sides:
        box((s*691,0,347),(28,880,68),F,4)
        box((0,s*439,347),(1360,26,68),F,4)
    for s in sides:
        for x in (s*610,s*710):
            ear = box((x,520,251),(16,112,140),F,3)
            cut(ear,drum((x,520,220),21,38,n=20,axis=X))
    part('PV-320__001')
