"""Seals in booster chamber grooves, local +Z from the lower seating face.

blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/chamber_hardware.py
The register supplies the axis, origin and consumed ID. Dimensions in mm.
"""
import math
from pathlib import Path
import runpy
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, 'models/boosters/src')
from pump_hardware import Part, ROOT, circle, save, seal

NAME = 'boosters_chamber_hardware'


def bore():
    """The jacket was bored at 52 facets through a 48-sided turned blank.

    The union has 96 tips and 88 intervening changes of face. A single
    regular polygon leaves a visible gap up to 0.31 mm at the liner.
    """
    def radius(a, n):
        return 165*math.cos(math.pi/n)/math.cos(a%(math.tau/n)-math.pi/n)

    # Common tips lie on the quadrants. Work in one quadrant, then repeat.
    tips = sorted([0.] + [i*math.tau/n for n in (48,52) for i in range(1,n//4)])
    for quadrant in range(4):
        offset = quadrant*math.pi/2
        for i,a in enumerate(tips):
            yield a+offset, 165.
            if i==0 or i==len(tips)-1:
                continue
            lo, hi = a, tips[i+1]
            for _ in range(32):
                b = (lo+hi)/2
                if (radius(b,48)>radius(b,52)) == (radius(a,48)>radius(a,52)):
                    lo = b
                else:
                    hi = b
            yield b+offset, radius(b,48)


def section(name, inner, outer, depth, counts, bottom=0, volume=None):
    """Closed loops with separate counts at the groove floor and housing bore.

    Walk each pair in azimuth order, splitting faces at the next vertex
    on either loop. This keeps both sides of the rubber on their actual
    flats even where the two metal parts use different facet counts.
    """
    def shape(land):
        centre = (inner+outer)/2
        widths = (centre-land, centre+land, outer, centre+land, centre-land, inner)
        levels = (0, 0, .5, 1, 1, .5)
        if name == 'OR-327':
            # A pointed section squeezed radially. Keep the mating loops at
            # full resolution and the free upper and lower crowns lighter.
            widths = (centre, outer, centre, inner)
            levels = (0, .5, 1, .5)
        loops = [[(a, circle(rho, a, bottom+h*depth)) for a,rho in
                  (bore() if n==0 else [(math.tau*i/n,r) for i in range(n)])]
                 for r, h, n in zip(widths, levels, counts)]
        for a, b in zip(loops, loops[1:]+loops[:1]):
            i = j = 0
            while i < len(a) or j < len(b):
                ai = a[i+1][0] if i+1<len(a) else math.tau
                bj = b[j+1][0] if j+1<len(b) else math.tau
                face = [a[i][1], b[j][1]]
                if bj <= ai+1e-10:
                    j += 1
                    face.append(b[j % len(b)][1])
                if ai <= bj+1e-10:
                    i += 1
                    face.append(a[i % len(a)][1])
                yield face

    def capacity(half):
        from mathutils import Vector
        # Use the same triangles for measuring volume and building the mesh.
        return abs(math.fsum(Vector(a).dot(Vector(b).cross(Vector(c))) / 6
                             for a, b, c in triangles(half)))

    def triangles(half):
        for face in shape(half):
            yield face[:3]
            if len(face) == 4:
                yield [face[0], face[2], face[3]]

    half = (outer-inner)/4
    if volume is not None:
        # Compression changes the width of the end bands, not rubber volume.
        lo, hi = 0, half*1.8
        for _ in range(20):
            half = (lo+hi)/2
            if capacity(half) < volume:
                lo = half
            else:
                hi = half
        assert abs(capacity(half)/volume - 1) < 1e-5
    p = Part(name, 'K.Rubber')
    for face in triangles(half):
        p.face(*(p.vertex(v) for v in face))
    p.finish_mesh(48)
    return capacity(half)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str((ROOT.parent/'kit/kit.blend').resolve())) as (_, dst):
        dst.materials = ['K.Rubber']

    # Both crossover plugs have 16-sided grooves and bores. The main
    # valve has 24. Their installed axes come from the chamber drawing.
    seal('OR-037', 15.5, 18.5, 4, 16, 20)
    seal('OR-068', 31.2, 34.5, 4, 24, 24)

    # The liner groove seals radially. The injector groove seals axially.
    # Both drawings are 3.5 mm deep despite the rounded envelope in the CSV.
    # Its actual floor is half a millimetre below the cover seat datum.
    vol = section('OR-327', 160.3, 165, 3.5, [36,0,36,48])
    section('OR-327__cover', 160.8, 165.2, 3.5, [48]*6, bottom=-.5, volume=vol)

    # The bayonet turns relative to the 56-sided receiver. During travel
    # the outer edge stays just within the apothem. Release at the stop.
    vol = section('OR-410', 201.7, 205.5, 4, [48,48,56,48,48,52])
    section('OR-410__turn', 201.7, 205.17, 4, [48,48,52,48,48,52], volume=vol)

    path = str((ROOT / (NAME+'.blend')).resolve())
    for image in bpy.data.images:
        if image.packed_file:
            texture = ROOT.parent/'kit/textures'/Path(image.filepath).name
            assert image.packed_file.data == texture.read_bytes()
            image.unpack(method='REMOVE')
            image.filepath_raw = '//../kit/textures/' + texture.name
    save(path)
    sys.argv = ['blender', '--', path]
    runpy.run_path('models/tools/blend_clean.py')
    bpy.ops.export_scene.gltf(filepath=str((ROOT/'output'/(NAME+'.glb')).resolve()),
                              export_format='GLB', export_extras=True, export_image_format='NONE')


if __name__ == '__main__':
    main()
