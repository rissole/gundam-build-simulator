"""Before/after review views for the 2026-12-22 fix pass (headless EEVEE, square pixels).

  blender --background FOOT.blend --python models/foot-fa02/src/foot_fix_views.py -- ACTUATORS.blend OUTDIR TAG
FOOT/ACTUATORS are the pre-fix copies (work/foot-fix/pre-*.blend) or the fixed scenes.
Writes OUTDIR/TAG_<view>.png at 1400 x 1050.
"""
import bpy, math, sys
from mathutils import Vector as V

act, out, tag = sys.argv[sys.argv.index('--') + 1:][:3]
D = bpy.data
sc = bpy.context.scene
with D.libraries.load(act) as (src, dst):
    dst.collections = ['pitch-actuator', 'roll-actuator', 'forefoot-actuator']
for c in dst.collections:
    sc.collection.children.link(c)
for lc in bpy.context.view_layer.layer_collection.children:
    if lc.name == 'context':
        lc.exclude = True
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1400, 1050, 100
sc.render.pixel_aspect_x = sc.render.pixel_aspect_y = 1
sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX'
sc.render.image_settings.file_format = 'PNG'
w = D.worlds.new('grey')
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .36, .38, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .9
sc.world = w
for e, rot in ((3.5, (50, 10, 40)), (1.5, (60, -20, 220))):
    l = D.objects.new('sun', D.lights.new('sun', 'SUN'))
    l.data.energy = e
    l.rotation_euler = [math.radians(a) for a in rot]
    sc.collection.objects.link(l)
cam = D.objects.new('cam', D.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam


def show(names):
    """Hide every top collection except those named (child collection names allowed)."""
    def walk(lc):
        for c in lc.children:
            if c.name == 'context':
                continue
            c.hide_viewport = False
            c.exclude = False
            walk(c)
    walk(bpy.context.view_layer.layer_collection)
    for o in sc.objects:
        if o.type == 'MESH':
            keep = any(o.name in D.collections[n].all_objects for n in names if n in D.collections)
            o.hide_render = not keep


def shoot(name, names, eye, look, lens=40):
    show(names)
    cam.data.lens = lens
    cam.location = V(eye)
    cam.rotation_euler = (V(look) - V(eye)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = '%s/%s_%s.png' % (out, tag, name)
    bpy.ops.render.render(write_still=True)


frame = ['foot_frame']
shoot('cradle_q', ['rear-frame'], (-2.6, 2.4, 2.2), (0, 0.15, .75), 45)
shoot('outrigger_side', ['rear-frame', 'pitch-actuator'], (-2.9, .55, 1.0), (-.4, .55, .75), 45)
shoot('outrigger_top', ['rear-frame', 'pitch-actuator'], (-.9, .55, 3.0), (-.45, .55, .6), 50)
shoot('plate_stage', ['rear-frame', 'forefoot-frame', 'pitch-actuator', 'upper-plate', 'rear-sole', 'forefoot-sole'], (-2.6, -1.4, 2.4), (-.3, .4, .7), 42)
shoot('pitch_barrel', ['pitch-actuator'], (-.15, .95, 1.05), (-.5, .52, .78), 70)
shoot('pitch_eye', ['pitch-actuator'], (-1.1, .45, 1.15), (-.54, .4, .86), 60)
shoot('fa102_boss', ['rear-frame', 'forefoot-actuator'], (-.9, .3, 1.0), (0, .85, .45), 45)
shoot('nose', ['forefoot-frame', 'toe-cap'], (-.9, 3.3, .7), (-.3, 2.35, .3), 45)
