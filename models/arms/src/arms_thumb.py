import sys
sys.path.insert(0, 'models/arms/src')
from arms import *
import math

r = Run('arms_thumb')


def forge(o, width):
    r.body(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    zero = r.local(o, (0, 0, 0))
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm, angle_limit=.001, verts=list(bm.verts), edges=list(bm.edges))
    bm.normal_update()
    groups = {}
    for e in bm.edges:
        if e.calc_face_angle_signed(0) < .65:
            continue
        a, b = [(v.co-zero)*1000 for v in e.verts]
        size = width(*((a+b)/2))
        if size:
            groups.setdefault(size, []).append(e)
    for size in sorted(groups, reverse=True):
        bmesh.ops.bevel(bm, geom=[e for e in groups[size] if e.is_valid],
                        offset=size/1000, segments=1, affect='EDGES', clamp_overlap=False)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.000002)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def die(o, axis, face, depth, sections, closed=False):
    # Sections are measured into the face. Extend the die past the mouth.
    tool = r.solid('box', 0,.1,0,.1,0,.1, on=o)
    bm = bmesh.new()
    loops = []
    for h, outline in sections:
        row = []
        for u, v in outline:
            p = [u,v]
            p.insert(axis, face + math.copysign(1, depth)*h)
            row.append(bm.verts.new(r.local(o, Vector(p)/1000)))
        loops.append(row)
    if not closed:
        bm.faces.new(loops[0])
        bm.faces.new(loops[-1])
    for a,b in zip(loops, loops[1:]+loops[:int(closed)]):
        for i in range(len(a)):
            bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>4])
    bm.to_mesh(tool)
    bm.free()
    tool.update()
    return tool


def field(o, axis, face, depth, left, right, low, high, radius=12, steps=6, boss=False):
    def outline(t):
        pts = []
        for i,(x,y) in enumerate(((right-radius,high-radius),(left+radius,high-radius),
                                   (left+radius,low+radius),(right-radius,low+radius))):
            if boss and right == 100 and i == 0:
                continue
            for j in range(steps+1):
                a = (i+j/steps)*math.pi/2
                pts.append((x+(radius-t)*math.cos(a), y+(radius-t)*math.sin(a)))
        if boss:
            for j in range(17):
                a = -math.pi/2-j*math.pi/16
                pts.append((94+(21+t)*math.cos(a), -5976+(21+t)*math.sin(a)))
            if right == 100:
                pts.append((94,high-t))
        return pts
    d = abs(depth)
    return die(o, axis, face, depth, [(-1,outline(-2/d)),(d,outline(2))])


def groove(o, axis, face, depth, x, y, inner, outer, n=32):
    d = abs(depth)
    def circle(rad):
        return [(x+rad*math.cos(i*math.tau/n), y+rad*math.sin(i*math.tau/n)) for i in range(n)]
    r.cut(o, die(o, axis, face, depth, [
        (-1,circle(inner-1.5/d)),(d,circle(inner+1.5)),
        (d,circle(outer-1.5)),(-1,circle(outer+1.5/d))], True))


def ears(o, axis, centre, u, v, n):
    for side in (-1,1):
        groove(o,axis,centre+side*132,-6*side,u,v,42,70,n)
        groove(o,axis,centre+side*104,4*side,u,v,42,66,n)
    r.holes(o)

    def hub(at, normal):
        p = [c*1000 for c in at]
        h = p.pop(axis)
        return (abs(abs(h-centre)-132)<.05 and abs(normal[axis])>.999
                and math.hypot(p[0]-u,p[1]-v)<42.1)
    r.paint(o,'K.Steel',hub)


def yoke(o):
    def width(x,y,z):
        # The shoulder meets the corners of the hex with only 0.1 mm of land.
        if abs(y-540.5)<.1:
            return 2
        if abs(y-440.5)<.1:
            return 0
        if 345 < y < 440:
            return 2.8
        if y < 512:
            return 1.3
        if y < 539.5:
            return 2
        return 2.5
    forge(o,width)
    # Turn the narrow shoulder without folding the bevel into the hex.
    def rim(rad):
        return [(-40+rad*math.cos(i*math.tau/24), -6000+rad*math.sin(i*math.tau/24))
                for i in range(24)]
    r.cut(o,die(o,1,440.5,1,[(-1.5,rim(15.4)),(0,rim(13.9)),(3,rim(16.9)),
                             (3,rim(20)),(-1.5,rim(20))],True))
    for x,d in ((92,-10),(-172,10)):
        for z in (-6090,-5998):
            r.cut(o,field(o,0,x,d,560,768,z,z+76,12,5))
    for x in (-150,-32):
        r.cut(o,field(o,2,-5900,-7,x,x+102,562,730))
    r.cut(o,field(o,2,-6120.5,10,-150,70,558,632))
    groove(o,1,513.5,5,-40,-6000,50,90,32)
    ears(o,0,-40,730,-6240,24)


def knuckle(o):
    forge(o,lambda x,y,z: 2)
    for x0,x1,y0,y1 in ((-92,12,706,840),(-118,38,614,664)):
        r.cut(o,field(o,2,-6535,-10,x0,x1,y0,y1,12,3))
    for x0,x1,y0,y1 in ((-36,46,640,690),(-126,46,772,824)):
        r.cut(o,field(o,2,-6580.5,8,x0,x1,y0,y1,12,3))
    r.cut(o,field(o,1,862,-8,-117,37,-6618,-6552,12,3))
    ears(o,1,730,-40,-6700,24)


def cheek(o):
    forge(o,lambda x,y,z: 2)
    groove(o,0,-139.5,5,730,-6240,36,66)
    r.cut(o,field(o,0,-110,-4,684,776,-6425,-6285))
    r.cut(o,field(o,0,-144,-8,666,794,-6528,-6458))
    for y,d in ((630,8),(830,-8)):
        for z in (-6430,-6370):
            r.cut(o,field(o,1,y,d,-160,-122,z,z+28,7,5))
    r.holes(o)


def base(o):
    forge(o,lambda x,y,z: 3)
    groove(o,1,509.5,-6,-40,-6000,48,92,48)
    r.cut(o,field(o,1,509.5,-8,-190,-148,-6088,-5912))
    r.cut(o,field(o,1,509.5,-8,116,186,-6046,-5954))
    r.holes(o)


def split_faces(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def rear(o):
    forge(o,lambda x,y,z: 3)
    for y,d,right,low,high in ((310.5,8,118,-6071,-5929),(340,-6,100,-6052,-5948)):
        # Run both tangents of the boss out to the wall.
        r.cut(o,field(o,1,y,d,2,right,low,high,8,7,boss=True))
        split_faces(o)
    r.holes(o)
    split_faces(o)


r.plain(596,'the thumb plate lies on it','-X')
r.plain(592,'lies on the thumb post, hidden for good','-Y')
r.shape(594,yoke)
r.shape(595,knuckle)
r.shape(596,cheek)
r.shape(592,base)
r.shape(593,rear)
r.finish()
