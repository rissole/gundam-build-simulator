"""02g. Re-form only the ivory skins of the saved 02r guards, in millimetres."""
from pathlib import Path
from math import cos, sin, pi, atan2, radians
import sys
import bpy, bmesh
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root.parent / 'kit/src'))
from finish import finish
objects = bpy.data.objects
inner = objects["LG-325-L__001"]
outer = objects["LG-320-L__001"]
source = inner.data

# Take the original rear arris and socket profiles directly off the plate.
def point(i):
    return source.vertices[i].co * 1000

def profile(i):
    return point(i).yz

assert (point(1617) - Vector((772,-610,4792))).length < .01
outline = [profile(i) for i in (1617,1619,1629)]
outline += [Vector(p) for p in [(-230,4714),(159,4719),(388,4940),
                                 (388,5274),(161,5481),(-230,5494)]]
outline += [profile(i) for i in (1647,1625,1623)]

# True parallel offsets at corners. Fixed Y sections define the runout
# of the two face bevels and the underside of the folded edge.
def offset(j,d):
    p = outline[j]
    a = (p-outline[j-1]).normalized()
    b = (outline[(j+1)%len(outline)]-p).normalized()
    return p + d * Vector((-a.y-b.y,a.x+b.x))/(1+a.dot(b))

def station(j,y,d):
    p,q = offset(j,d),offset(j+1,d)
    return p.lerp(q,(y-p.x)/(q.x-p.x))

bm = bmesh.new()
def vertex(x,p):
    return bm.verts.new((x*.001,p.x*.001,p.y*.001))

def face(vs):
    vs = list(dict.fromkeys(vs))
    if len(vs)>2:
        bm.faces.new(vs)

def join(a,b):
    for i in range(len(a)-1):
        face([a[i],a[i+1],b[i+1],b[i]])

# Each section runs from the face over the outside edge, around the
# heel of the return, and back to the flat seat plane at X=766.
sections = []
def section(at,t=0,fold=0):
    def v(x,d):
        return vertex(x,at(d))
    row = [v(821-17*t,60-24*t),v(791-5*t,0),v(772-35*fold,0),
           v(766-34*fold,6-1*fold)]
    if fold:
        row += [v(732,21),v(737,26),v(761,26),v(766,31)]
    sections.append(row)

def along(j,reverse=False):
    marks = [(-375,0,0),(-341,1,0),(-302,1,0),(-247,1,1)]
    for y,t,f in marks[::-1] if reverse else marks:
        section(lambda d:station(j,y,d),t,f)

for j in range(3):
    section(lambda d:offset(j,d))
along(2)
for j in range(3,9):
    section(lambda d:offset(j,d),1,1)
along(8,True)
for j in range(9,12):
    section(lambda d:offset(j,d))
for a,b in zip(sections,sections[1:]+sections[:1]):
    join(a[:4],b[:4])
    if len(a)==len(b)==8:
        join(a[3:],b[3:])
    elif len(a)!=len(b) and 8 in (len(a),len(b)):
        # Taper the return out on a mitre at the mounting lobe.
        short,long = sorted((a,b),key=len)
        end = vertex(766,station(2 if short is a else 8,-302,31))
        join([short[3],short[3],end,end,end],long[3:])
        short.append(end)

# Close the back, stepped face and sloped shoulder. Keep the broad flats planar.
face([v for i,s in enumerate(sections) for v in (s[3:] if i==5 else s[3:][::-1] if i==14 else [s[-1]])])
top = [s[0] for s in sections]
face(top[-4:]+top[:4])
face(top[3:5]+top[-5:-3])
face(top[4:-4])
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
mesh = bpy.data.meshes.new("Collar forming")
bm.to_mesh(mesh)
bm.free()
body = bpy.data.objects.new("Collar forming",mesh)
bpy.context.scene.collection.objects.link(body)
bpy.context.view_layer.objects.active = body

# Cut the actual bearing seat and both original octagonal countersinks.
def bore(loops, operation="DIFFERENCE"):
    global bm
    bm = bmesh.new()
    rings = [[vertex(x,p) for p in pts] for x,pts in loops]
    for a,b in zip(rings,rings[1:]):
        join(a+a[:1],b+b[:1])
    face(rings[0])
    face(rings[-1])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    m = bpy.data.meshes.new("Form tool")
    bm.to_mesh(m)
    bm.free()
    tool = bpy.data.objects.new("Form tool",m)
    bpy.context.scene.collection.objects.link(tool)
    mod = body.modifiers.new("Socket",'BOOLEAN')
    mod.operation = operation
    mod.solver = 'EXACT'
    mod.object = tool
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool,do_unlink=True)
    bpy.data.meshes.remove(m)

def circle(r):
    return [Vector((r*cos(u),5100+r*sin(u))) for u in
            (2*pi*(i+.5)/80 for i in range(80))]
# Roll the bore inward to overlap the rim in X while clearing the fork.
bore([(739,circle(330)),(743,circle(334)),(778,circle(334))],"UNION")
bore([(720,circle(318)),(739,circle(318)),(742,circle(315)),
      (792,circle(315)),(830,circle(353))])
for start in (1660,1680):
    pts = [profile(i) for i in range(start,start+8)]
    c = sum(pts,Vector((0,0)))/8
    pts.sort(key=lambda p:atan2((p-c).y,(p-c).x))
    bore([(745,pts),(803,pts),(839,[c+1.5*(p-c) for p in pts])])

# Keep the original captive hardware lands, liners, keys and stiffeners.
for obj,sign in ((inner,1),(outer,-1)):
    bm = bmesh.new()
    bm.from_mesh(body.data)
    if sign<0:
        for v in bm.verts:
            v.co.x *= -1
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    for f in bm.faces:
        f.smooth = True
    bm.normal_update()
    for e in bm.edges:
        e.smooth = e.calc_face_angle() < radians(22)
    start = len(bm.verts)
    bm.from_mesh(obj.data)
    old = [v for v in list(bm.verts)[start:] if abs(abs(v.co.x)-.821)<1e-5]
    skin = set(old)
    while old:
        v = old.pop()
        for e in v.link_edges:
            w = e.other_vert(v)
            if w not in skin:
                skin.add(w)
                old.append(w)
    assert len(skin)==84
    bmesh.ops.delete(bm,geom=list(skin),context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.name = obj.name+" | 02g"
    obj.data.update()
    print(obj.name, len(obj.data.vertices),"verts")
bpy.data.objects.remove(body,do_unlink=True)
bpy.data.meshes.remove(mesh)
for data in {o.data for o in bpy.data.collections['knee'].all_objects if o.type=='MESH'}:
    finish(data)
scene = bpy.context.scene
scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
bpy.context.view_layer.objects.active = inner
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'leg-3d02.blend'))
