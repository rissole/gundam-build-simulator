"""Before/after views for the 07c wiring fix (headless EEVEE, square pixels, 1400 x 1050).

  blender --background FOOT.blend --python models/foot-fa02/src/wiring_fix_views.py -- ACTUATORS.blend OUTDIR TAG
FOOT/ACTUATORS: the pre-fix copies (work/foot-07c-fix/pre-*.blend) or the fixed scenes.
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
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1400, 1050, 100
sc.render.pixel_aspect_x = sc.render.pixel_aspect_y = 1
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
SHIN = 'LG-100.structural-shin-beam.01 Structural shin beam'


def show(names, extra=()):
    def walk(lc):
        for c in lc.children:
            c.hide_viewport = False
            c.exclude = False
            walk(c)
    walk(bpy.context.view_layer.layer_collection)
    for o in sc.objects:
        if o.type == 'MESH':
            keep = any(o.name in D.collections[n].all_objects for n in names if n in D.collections) or o.name in extra
            o.hide_render = not keep


def shoot(name, names, eye, look, lens=40, extra=()):
    show(names, extra)
    cam.data.lens = lens
    cam.location = V(eye)
    cam.rotation_euler = (V(look) - V(eye)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = '%s/%s_%s.png' % (out, tag, name)
    bpy.ops.render.render(write_still=True)


wiring = ['junction-box', 'harnesses', 'rear-fittings']
shoot('pitch_loop', ['rear-frame', 'pitch-actuator'] + wiring, (.3, .05, -.45), (-.3, .66, .5), 34)
shoot('pitch_socket', ['rear-frame', 'pitch-actuator'] + wiring, (-.2, .95, .95), (-.42, .66, .6), 55)
shoot('roll_loop', ['rear-frame', 'roll-actuator', 'lg01_ankle'] + wiring, (1.6, -1.9, 1.35), (.25, -.35, .85), 40)
shoot('box', wiring + ['rear-frame'], (.95, 1.25, 1.05), (.3, .62, .58), 50)
shoot('shin_plug', wiring + ['lg01_ankle'], (1.35, .55, 1.6), (.3, .06, 1.3), 45, (SHIN,))
