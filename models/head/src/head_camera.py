"""Right camera, duplicated as a unit for the other eye. Sections in mm."""
import sys
sys.path.insert(0, 'models/head/src')
from head import *

r = Run('head_camera')


def ring(o, profile, sides):
    m = build(('turn',(.30,.41,16.36),(0,1,0),
               [(x*.001,y*.001) for x,y in profile],sides),r.parts[o.name].home)
    r.swap(o,m)
    r.holes(o)


def finish(o, count):
    if triangles(o.data) <= count:
        return
    mod = o.modifiers.new('Turned stock', 'DECIMATE')
    mod.ratio = count/triangles(o.data)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)


def glass(o):
    finish(o,680)


def retainer(o):
    ring(o,[(117.2,77.2),(128,77.2),(128.5,76.7),(128.5,75.4),
            (128.1,75),(117.2,75)],48)


def diffuser(o):
    ring(o,[(108,94.7),(122.2,94.7),(122.2,97.2),(123.4,97.2),
            (125.4,95.2),(125.4,85.4),(123.4,83.4),(122.2,83.4),
            (122.2,85.9),(108,85.9)],34)


def rim(o):
    ring(o,[(108,99.05),(119,102.8),(125,102.8),(129.5,98),(129.5,95.2),
            (127.8,93.5),(125.6,93.5),(125.6,97.7),(108,97.7)],38)


def carrier(o):
    ring(o,[(90.2,97.5),(122,97.5),(122,95),(98.5,95),(98.5,93.5),
            (93.7,93.5),(93.7,87.2),(98.5,87.2),(98.5,85.6),
            (122,85.6),(122,83.2),(90.2,83.2)],32)


def cap(o):
    profile = [(-100,95),(-105,95),(-106,94)]
    for rad in (66,48,30):
        profile.extend([(-106,rad+4),(-112,rad+3),(-112,rad+1),(-106,rad)])
    profile.extend([(-106,0),(-100,0),(-100,76),(-97,76),(-97,81.5),(-100,81.5)])
    ring(o,profile,32)


def cast(o, target):
    r.body(o)
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0) > .9 and e.calc_length() > .006]
    bmesh.ops.bevel(bm,geom=edges,offset=.0014,segments=1,affect='EDGES',clamp_overlap=True)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    r.holes(o)
    finish(o,target)


for number,why in [(631,'ground optical surface'),(632,'threaded glass retainer'),(653,'optical coupling faces and light output')]:
    r.as_drawn(number,why)
for number,fn in [(631,glass),(632,retainer),(648,lambda o:cast(o,1150)),(649,carrier),
                  (653,diffuser),(655,rim),(658,cap)]:
    r.shape(number,fn)
r.leave(648,"890 of 3406 kept points moved, worst 3.3 mm when reducing the 13 fins to budget")
r.leave(649,"673 of 700 points under screws and washers moved at 884 triangles. Full seats require 1772 in the turned version")
r.leave(658,"80 of 704 points under screws and washers moved at 850 triangles. Turned heat rings need 1704")
r.finish()
