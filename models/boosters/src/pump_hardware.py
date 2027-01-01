"""Stock meshes for the booster pump and the fan's shared bearing and circlip.

blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/pump_hardware.py

All dimensions below are millimetres. The lower seating face is at zero.
Local +Z becomes glTF +Y. The register sets pose and individual piece IDs.
"""
import math
from pathlib import Path
import runpy
import sys

import bmesh
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, 'models/boosters/src')
from boosters import save, skin, triangles

ROOT = Path('models/boosters')
NAME = 'boosters_pump_hardware'


def circle(r, angle, h):
    return (r * math.cos(angle), r * math.sin(angle), h)


class Part:
    def __init__(self, name, finish):
        self.name = name
        self.finish = finish
        self.mesh = bmesh.new()
        self.points = {}

    def vertex(self, xyz):
        key = tuple(round(v, 8) for v in xyz)
        if key not in self.points:
            self.points[key] = self.mesh.verts.new(tuple(v / 1000 for v in key))
        return self.points[key]

    def face(self, *v, shield=False):
        self.mesh.faces.new(v).material_index = int(shield)

    def profile(self, rows, shields=()):
        # Half-count loops between the races keep the bearing within budget.
        loops = [[self.vertex(circle(r, math.tau*i/n, h)) for i in range(n)]
                 for r, h, n in rows]
        for k, b in enumerate(loops):
            a = loops[k-1]
            if len(b) > len(a):
                a, b = b, a
            if len(a) == len(b):
                for i in range(len(a)):
                    self.face(a[i-1], a[i], b[i], b[i-1], shield=k in shields)
            else:
                assert len(a) == 2*len(b)
                for i in range(len(b)):
                    self.face(a[i*2-2], a[i*2-1], b[i-1])
                    self.face(a[i*2-1], b[i], b[i-1])
                    self.face(a[i*2-1], a[i*2], b[i])

    def finish_mesh(self, n):
        bm = self.mesh
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert all(f.calc_area() > 1e-10 for f in bm.faces)
        assert bm.calc_volume(signed=True) > 0
        data = bpy.data.meshes.new(self.name)
        bm.to_mesh(data)
        bm.free()
        data.materials.append(bpy.data.materials[self.finish])
        if self.name == 'B-30062':
            data.materials.append(bpy.data.materials['K.Rubber'])
        obj = bpy.data.objects.new(self.name, data)
        bpy.context.scene.collection.objects.link(obj)
        obj['part_id'] = self.name.split('__')[0]
        skin(obj, fine=True, chips=False)
        # Same cap as chest.Run.limit for a turned annulus (8n triangles).
        cap = 20 * math.ceil(1.6 * 8 * n / 20)
        print(self.name, triangles(data), 'triangles of', cap)
        assert triangles(data) <= cap


def bearing():
    # A bought, sealed 30 x 62 x 16 cartridge. Each face has two steel
    # lands separated by the dark dust shield. Clear the shaft corners
    # even at the middle of a facet while the inner race is spinning.
    # The exported frame has a 20-sided outer seat. The journal takes
    # twice that resolution for clearance through a complete rotation.
    p = Part('B-30062', 'K.Steel')
    p.profile([(15.05, 0, 40), (19.6, 0, 20), (25.7, 0, 20), (31, 0, 20),
               (31, 16, 20), (25.7, 16, 20), (19.6, 16, 20), (15.05, 16, 40)],
              shields=(2, 6))
    p.finish_mesh(32)


def seal(name, inner, outer, depth, n, drawn, stock=None):
    # Compressed rounded section with two flat sealing bands.
    p = Part(name, 'K.Rubber')
    # The sectional area is depth*(half-width + half-land). Keep the
    # same rubber volume when less compression lets a seat stand taller.
    r = (outer+inner)/2
    w = (outer-inner)*(.75*(stock or depth)/depth - .5)
    p.profile([(r-w, 0, n), (r+w, 0, n), (outer, depth/2, n),
               (r+w, depth, n), (r-w, depth, n), (inner, depth/2, n)])
    p.finish_mesh(drawn)


def ring(squeezed):
    # Draw the open spring as a strip of constant neutral length rolled
    # around two radii. The installation state passes through the 62 mm
    # bore. Both bored tips move towards one another during this stroke.
    circlip('R-62' + ('__squeezed' if squeezed else ''), 27.95 if squeezed else 31.15,
            2.65, 1.4, 31.15 * math.radians(320), 1)


def circlip(name, radius, half, height, span, hole_radius):
    p = Part(name, 'K.Chrome')
    start = (math.tau - span/radius) / 2

    def point(s, y, z):
        return p.vertex(circle(radius+y, start+s/radius, z))

    # Continue the main strip to the tangencies of the drilled ends.
    xs = [2*half + (span-4*half)*i/24 for i in range(25)]
    for a, b in zip(xs, xs[1:]):
        for y in (-half, half):
            p.face(point(a,y,0), point(a,y,height), point(b,y,height), point(b,y,0))
        for z in (0, height):
            for y in (-half, 0):
                p.face(point(a,y,z), point(a,y+half,z), point(b,y+half,z), point(b,y,z))

    for side in (1, -1):
        centre = half if side == 1 else span-half
        # Eight sectors from the plier hole out to the strip edges.
        border, hole = [], []
        for i in range(8):
            s, y = math.cos(i*math.pi/4), math.sin(i*math.pi/4)
            k = half/max(abs(s),abs(y))
            border.append((centre+k*s, k*y))
            hole.append((centre+s*hole_radius, y*hole_radius))
        for i in range(8):
            for z in (0, height):
                p.face(point(*border[i-1],z), point(*border[i],z),
                       point(*hole[i],z), point(*hole[i-1],z))
            for edge in (border, hole):
                if edge is border and all(abs(edge[j][0]-centre-side*half)<1e-7
                                          for j in (i-1,i)):
                    continue
                p.face(point(*edge[i-1],0), point(*edge[i],0),
                       point(*edge[i],height), point(*edge[i-1],height))
    p.finish_mesh(32)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(Path('models/kit/kit.blend').resolve())) as (src, dst):
        dst.materials = ['K.Steel', 'K.Rubber', 'K.Chrome']
    bearing()
    ring(False)
    ring(True)
    seal('OR-072', 33, 36, 2.8, 24, 32)
    seal('OR-072__pipe', 33, 36, 3, 24, 32, stock=2.8)
    seal('OR-098', 45.5, 49, 2.5, 28, 40)
    seal('OR-218', 106.1, 109.3, 2.5, 48, 48)
    # BP-124's actual underside is at −621.8 mm, 0.2 above the datum.
    seal('OR-218__return', 106.1, 109.3, 2.7, 48, 48, stock=2.5)
    export_stock(NAME)


def export_stock(name):
    path = str((ROOT / (name+'.blend')).resolve())
    # The appended kit starts at //textures. Resolve it relative to
    # this model before the first save and check the packed source.
    for image in bpy.data.images:
        if image.packed_file:
            texture = Path('models/kit/textures') / Path(image.filepath).name
            assert image.packed_file.data == texture.read_bytes()
            image.unpack(method='REMOVE')
            image.filepath_raw = '//../kit/textures/' + texture.name
    save(path)
    sys.argv = ['blender', '--', path]
    runpy.run_path('models/tools/blend_clean.py')
    bpy.ops.export_scene.gltf(filepath=str((ROOT/'output'/(name+'.glb')).resolve()),
                              export_format='GLB', export_extras=True, export_image_format='NONE')


if __name__ == '__main__':
    main()
