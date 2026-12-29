"""The front thigh brackets' forged knuckle, strut and web (L8). Drawing dimensions in mm.

  blender --background --python-exit-code 1 -P src/bracket_reshape.py -- BASE.blend [OUT.blend]
BASE is the leg from before the change (git show 8b9f4d77:models/leg-3d02/leg-3d02.blend); OUT is
leg-3d02.blend unless given. Then run bracket_access_check.py.
"""
from pathlib import Path
from math import sin, cos, tau, tan
import sys
import bpy
import bmesh
from mathutils import Vector, geometry

leg = Path(__file__).resolve().parents[1]
base, *out = sys.argv[sys.argv.index('--') + 1:]
out = Path(out[0]).resolve() if out else leg / 'leg-3d02.blend'
sys.path.insert(0, str(leg.parent / 'kit/src'))
from finish import finish

bpy.ops.wm.open_mainfile(filepath=str(Path(base).resolve()))
bpy.context.preferences.filepaths.save_version = 0


def separate(bm):
    remaining = set(bm.verts)
    while remaining:
        group = {remaining.pop()}
        stack = list(group)
        while stack:
            v = stack.pop()
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in remaining:
                    remaining.remove(w)
                    group.add(w)
                    stack.append(w)
        yield group


def shorten(bm, sign):
    # Use the long rails of the existing octagonal sections as slide guides.
    for group in list(separate(bm)):
        centre = sum((v.co for v in group), Vector()) * 1000 / len(group)
        if any((centre - Vector((sign*x,y,z))).length < 12
               for x,y,z in [(-370,514,6955), (-345,505,6790)]):
            bmesh.ops.delete(bm, geom=list(group), context='VERTS')
            continue
        for x,y,z,target in [(-326,629,6675,6741), (-376,706,7480,7037)]:
            if (centre - Vector((sign*x,y,z))).length > 12:
                continue
            rail = max((e for v in group for e in v.link_edges), key=lambda e:e.calc_length())
            axis = rail.verts[1].co - rail.verts[0].co
            end = [v for v in group if (v.co.z-centre.z*.001)*(target-z)>0]
            shift = axis*((target*.001-sum(v.co.z for v in end)/len(end))/axis.z)
            for v in end:
                v.co += shift


def inset(points, amount):
    for i,p in enumerate(points):
        a = (p-points[i-1]).normalized()
        b = (points[(i+1)%len(points)]-p).normalized()
        yield p + Vector((-a.y-b.y,a.x+b.x))*(amount/(1+a.dot(b)))


def rounded(points, radii):
    points = list(map(Vector,points))
    for i,p in enumerate(points):
        if i not in radii:
            yield p
            continue
        a = (points[i-1]-p).normalized()
        b = (points[(i+1)%len(points)]-p).normalized()
        r = radii[i]
        half = a.angle(b)/2
        c = p + (a+b).normalized()*(r/sin(half))
        u,v = (p+d*(r/tan(half))-c for d in (a,b))
        for j in range(7):
            yield c + u.slerp(v,j/6)


def forging(bm, sign):
    low_wear = set()

    def ring(coords):
        return [bm.verts.new((sign*x*.001,y*.001,z*.001)) for x,y,z in coords]

    def connect(a,b,wall=False):
        for i in range(len(a)):
            f = bm.faces.new((a[i-1],a[i],b[i],b[i-1]))
            if wall:
                low_wear.add(f)

    def section(profile, depth, bevel, xyz, holes=()):
        # Inset each cap in drawing space. The bore rings stay coaxial even
        # though the two caps of the knuckle lean forward with the chord.
        outline = list(map(Vector,profile))
        inner = list(inset(outline,bevel))
        lips = []
        for z in holes:
            def circle(radius):
                return [Vector((-370+radius*cos(tau*i/32),z-radius*sin(tau*i/32)))
                        for i in range(32)]
            lips.append(circle(33))
            rings = [ring(xyz(x,h,d) for x,h in pts)
                     for pts,d in [(lips[-1],0),(circle(29.8),3.2),
                                   (circle(29.8),depth-3.2),(lips[-1],depth)]]
            for i in range(3):
                connect(rings[i],rings[i+1],i==1)
        loops = [inner]+lips
        triangles = geometry.tessellate_polygon(loops)
        caps = []
        for d in (0,depth):
            cap = ring(xyz(x,h,d) for x,h in inner)
            for pts in lips:
                cap.extend(ring(xyz(x,h,d) for x,h in pts))
            for tri in triangles:
                # Like the bores, small triangles on broad flats are not wear edges.
                low_wear.add(bm.faces.new([cap[i] for i in tri]))
            caps.append(cap[:len(inner)])
        sides = [caps[0], *[ring(xyz(x,h,d) for x,h in outline)
                             for d in (bevel,depth-bevel)], caps[1]]
        for a,b in zip(sides,sides[1:]):
            connect(a,b)

    section([(-362,6682),(-298,6682),(-290,6692),(-303,6788),
             (-322,6864),(-322,7027),(-325,7054),(-331,7060),
             (-409,7060),(-415,7054),(-418,7027),(-418,6778),
             (-412,6758),(-374,6692)], 70,5.5,
            lambda x,z,d:(x,658.5+.122*(z-6675)-d,z), (6813,6987))

    # Octagonal strut with a spreading root at the front.
    previous = None
    for y,left,right,low,high in [(351,-402,-326,6877,6933),
                                  (554,-402,-326,6877,6933),
                                  (620,-409,-324,6866,6946),
                                  (637,-409,-324,6866,6946)]:
        r = 5.5
        row = ring((x,y,z) for x,z in [
            (left+r,low),(right-r,low),(right,low+r),(right,high-r),
            (right-r,high),(left+r,high),(left,high-r),(left,low+r)])
        if previous is None:
            bm.faces.new(row)
        else:
            connect(previous,row)
        previous = row
    bm.faces.new(previous)

    # The strut itself closes the window at the top.
    web = rounded([(354,6779),(361,6779),(598,6691),(618,6691),
                   (629,6891),(576,6891),(576,6742),(385,6814),
                   (385,6891),(354,6891)], {5:23,6:19,7:14,8:22})
    section(list(web),15,3,lambda y,z,d:(-340+d,y,z))
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.000002)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    for f in bm.faces:
        f.smooth = True
    bm.faces.index_update()
    return [f.index for f in low_wear]


for suffix,sign in [('A',1),('B',-1)]:
    obj = bpy.data.objects['LG-260-'+suffix+'__001']
    mesh = obj.data
    body = bmesh.new()
    body.from_mesh(mesh)
    shorten(body,sign)
    new = bmesh.new()
    low_wear_indices = forging(new,sign)
    tmp = bpy.data.meshes.new('L8 forging')
    new.to_mesh(tmp)
    new.free()
    finish(tmp)
    mask = tmp.color_attributes['COLOR_0'].data
    for index in low_wear_indices:
        for loop in tmp.polygons[index].loop_indices:
            mask[loop].color[0] = .08
    body.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)
    body.to_mesh(mesh)
    body.free()
    mesh.update()

bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False)
