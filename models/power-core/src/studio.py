"""The heart sheet's light, for every power-core sheet: same lamps, same exposure, so finishes compare.

  sys.path.insert(0, 'models/power-core/src'); from studio import Studio
  s = Studio(scene, work_dir)
  s.view('back', (800, 640), eye=(-.3, -1, .2), parts=objects)     # eye: from the target to the camera
  s.board('models/power-core/output/NAME.png', [('back', 0, 0), ...], (1600, 1220))

Everything it adds is for the picture only: save the .blend before, never after.
"""
import subprocess
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

LAMPS = [(49, 2.8, .92, (1, .87, .73), (-1.2, 1.5, 1.6)), (32, 2, .42, (.74, .86, 1), (1.3, -1, 1)),
         (88, 3, .42, (.85, .92, 1), (.4, 1.5, -1)), (20, 1.6, .65, (1, .8, .62), (-1.6, -.3, -.4))]


class Studio:
    def __init__(self, scene, work, samples=16):
        self.scene, self.work, self.tiles = scene, Path(work), {}
        self.work.mkdir(parents=True, exist_ok=True)
        r, c, v = scene.render, scene.cycles, scene.view_settings
        r.engine = 'CYCLES'
        r.film_transparent = False
        r.resolution_percentage = 100
        r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGB'
        c.samples, c.use_denoising, c.max_bounces, c.transparent_max_bounces = samples, True, 6, 10
        v.view_transform, v.look, v.exposure = 'AgX', 'AgX - Medium High Contrast', -.35
        world = scene.world = bpy.data.worlds.new('Studio')
        if not world.node_tree:
            world.use_nodes = True
        tree = world.node_tree
        mix = tree.nodes.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value, mix.inputs[2].default_value = (.14, .155, .185, 1), (.036, .046, .064, 1)
        tree.links.new(tree.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'], mix.inputs[0])
        tree.links.new(mix.outputs[0], tree.nodes['Background'].inputs[0])
        self.camera = scene.camera = self._add(bpy.data.cameras.new('Ortho'))
        self.camera.data.type = 'ORTHO'
        self.lamps = []
        for power, w, h, colour, at in LAMPS:
            lamp = bpy.data.lights.new('Softbox', 'AREA')
            lamp.shape, lamp.size, lamp.size_y, lamp.color = 'RECTANGLE', w, h, colour
            self.lamps.append((self._add(lamp), Vector(at), power))

    def _add(self, data):
        o = bpy.data.objects.new(data.name, data)
        self.scene.collection.objects.link(o)
        return o

    def view(self, name, size, eye, parts, up=(0, 0, 1), padding=1.09, target=None, scale=None):
        """parts frame the picture; target and scale (metres across) do instead when given."""
        bpy.context.view_layer.update()
        e = Vector(eye).normalized()
        right = Vector(up).cross(e).normalized()
        basis = Matrix([right, e.cross(right), e]).transposed()
        w, h = size
        if target is None:
            seen = [basis.transposed()@(o.matrix_world@v.co) for o in parts for v in o.data.vertices]
            lo, hi = (Vector(f(axis) for axis in zip(*seen)) for f in (min, max))
            target = basis@((lo+hi)*.5)
            scale = scale or max(hi.x-lo.x, (hi.y-lo.y)*w/h)*padding
        target = Vector(target)
        self.camera.rotation_euler = basis.to_euler()
        self.camera.location = target+e*8
        self.camera.data.ortho_scale = scale*max(1, h/w)      # Blender measures the longer side
        far = max(1, scale/2.4)
        for lamp, at, power in self.lamps:
            lamp.location = target+(basis@at)*far
            lamp.rotation_euler = (target-lamp.location).to_track_quat('-Z', 'Y').to_euler()
            lamp.data.energy = power*far**2
        self.scene.render.resolution_x, self.scene.render.resolution_y = size
        self.tiles[name] = self.work/(name+'.png')
        self.scene.render.filepath = str(self.tiles[name])
        bpy.ops.render.render(write_still=True)

    def board(self, path, places, size):
        call = ['magick', '-size', '%dx%d' % size, 'xc:#10151d']
        for name, x, y in places:
            call += [str(self.tiles[name]), '-geometry', '+%d+%d' % (x, y), '-composite']
        subprocess.run(call+['-strip', str(path)], check=True)
        print('PASS sheet', path)
