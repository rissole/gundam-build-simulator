"""A run's saved pieces standing together as they hang on the robot. Single parts don't show a gap or a spike between two of them; this does.

    blender -b --python models/arms/src/whole_view.py -- OUT FILE.blend [more .blend files] view AZ EL [AZ EL ...]
    blender -b --python models/arms/src/whole_view.py -- OUT FILE.blend at X Y Z SIZE view AZ EL        a close-up: level metres, x out, y forward, z up

PAULDRON=1 in front adds the pauldron's parts that aren't in the files as plain dark solids, so that a gap shows what stands behind it.
Writes OUT-0.jpg, OUT-1.jpg and so on. AZ turns from the front (0) to the outside (90) and the back (180), EL is up, both in degrees. The approved picture's side is about 28 8; 150 -12 shows it from behind and below.
Not named whole.py: design/arms/parts has a module of that name.
"""
import bpy, math, os, re, sys
from mathutils import Matrix, Vector
out, *rest = sys.argv[sys.argv.index('--')+1:]
views = [float(v) for v in rest[rest.index('view')+1:]]; rest = rest[:rest.index('view')]
spot = [float(v) for v in rest[rest.index('at')+1:]] if 'at' in rest else None; files = rest[:rest.index('at')] if spot else rest
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
scene = bpy.context.scene; mine = []
for f in files:
    with bpy.data.libraries.load(os.path.abspath(f)) as (src, dst): dst.objects = list(src.objects)
    mine += [o for o in dst.objects if o and o.type == 'MESH']
for o in mine: scene.collection.objects.link(o); o.hide_render = False
if os.environ.get('PAULDRON'):
    sys.dont_write_bytecode = True; sys.path.insert(0, os.environ.get('DESIGN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../design/arms/parts')); sys.argv = sys.argv[:1]
    import kit, pauldron
    have = {re.match(r'AR-\d+', o.name)[0] for o in mine if o.name.startswith('AR-')}; dark = bpy.data.materials.new('dark'); dark.use_nodes = True; dark.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.03, .032, .036, 1)
    for p in pauldron.P:
        if kit.short(p.pn) in have: continue
        for q in p.placed:
            V, F = [], []
            for f in q.faces(): F.append(range(len(V), len(V)+len(f[0]))); V += f[0]
            m = bpy.data.meshes.new(p.pn); m.from_pydata(V, [], F); m.materials.append(dark); o = bpy.data.objects.new(p.pn, m); scene.collection.objects.link(o); mine.append(o)
c, s = math.cos(math.radians(18.5)), math.sin(math.radians(18.5))          # arm axes, hung 18.5 degrees out, to level ones
hang = bpy.data.objects.new('hang', None); scene.collection.objects.link(hang); hang.matrix_world = Matrix(((c, 0, -s, 2.45), (0, 1, 0, 0), (s, 0, c, 14.4), (0, 0, 0, 1)))
for o in mine: o.parent = hang
bpy.context.view_layer.update()
box = [o.matrix_world@Vector(b) for o in mine for b in o.bound_box]; lo, hi = (Vector([f(p[i] for p in box) for i in range(3)]) for f in (min, max))
mid, size = (Vector(spot[:3]), spot[3]) if spot else ((lo+hi)/2, (hi-lo).length)
world = bpy.data.worlds.new('world'); scene.world = world; world.use_nodes = True; back = world.node_tree.nodes['Background'].inputs; back[0].default_value = (.75, .78, .82, 1); back[1].default_value = .55
for way, energy, colour in (((-.4, 1, .9), 3.2, (1, .97, .92)), ((1, .3, .5), 1.6, (.9, .95, 1))):
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy, sun.color, sun.angle = energy, colour, .1; o = bpy.data.objects.new('sun', sun); scene.collection.objects.link(o); o.rotation_euler = Vector(way).to_track_quat('Z', 'Y').to_euler()
lens = bpy.data.cameras.new('camera'); lens.lens = 70; lens.clip_start = .01; camera = bpy.data.objects.new('camera', lens); scene.collection.objects.link(camera); scene.camera = camera
scene.render.engine = next(e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items if 'EEVEE' in e.identifier)
scene.render.resolution_x, scene.render.resolution_y = 1000, 900; scene.render.image_settings.file_format = 'JPEG'; scene.view_settings.view_transform = 'Standard'
for i, (az, el) in enumerate(zip(views[::2], views[1::2])):
    az, el = math.radians(az), math.radians(el); way = Vector((math.sin(az)*math.cos(el), math.cos(az)*math.cos(el), math.sin(el)))
    camera.location = mid+way*size*2.05; camera.rotation_euler = way.to_track_quat('Z', 'Y').to_euler(); scene.render.filepath = os.path.abspath(f'{out}-{i}.jpg'); bpy.ops.render.render(write_still=True)
print('WHOLE', len(mine), 'pieces:', *sorted(o.name for o in mine))
