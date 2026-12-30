"""Installed rubber and spring stock. Local +Z from the lower A face, mm."""
import sys
from pathlib import Path
from math import sin, cos, tau, pi
import runpy
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, 'models/boosters/src')
from pump_hardware import Part, ROOT, circle, save, seal

NAME = 'boosters_thrust_hardware'


def spring(squeeze):
    p = Part('R-80'+('__squeezed' if squeeze else ''), 'K.Chrome')
    radius = 36-squeeze
    span = 36*tau*22/24
    def point(x,y,z):
        return p.vertex(circle(radius+y, pi+(x-span/2)/radius, z))
    # Unroll the strip in neutral arc length. Drill both ends before rolling.
    def wall(a,b):
        p.face(point(*a,0),point(*b,0),point(*b,2.3),point(*a,2.3))
    def skins(a,b,c,d):
        for z in (0,2.3):
            p.face(*(point(*q,z) for q in (a,b,c,d)))
    for i in range(16):
        a,b = [12+(span-24)*j/16 for j in (i,i+1)]
        for y in (-6,6):
            wall((a,y),(b,y))
            skins((a,y),(b,y),(b,0),(a,0))
    for c,join in ((6,12),(span-6,span-12)):
        edge,hole = [],[]
        for i in range(8):
            x,y = cos(i*pi/4),sin(i*pi/4)
            r = 6/max(abs(x),abs(y))
            edge.append((c+r*x,r*y))
            hole.append((c+2*x,2*y))
        for i in range(8):
            skins(edge[i-1],edge[i],hole[i],hole[i-1])
            wall(hole[i-1],hole[i])
            if max(abs(edge[j][0]-join) for j in (i-1,i))>1e-6:
                wall(edge[i-1],edge[i])
    p.finish_mesh(24)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    with bpy.data.libraries.load(str((ROOT.parent/'kit/kit.blend').resolve())) as (_, dst):
        dst.materials = ['K.Rubber','K.Chrome']
    seal('OR-038',15,19,3.7,20,20)
    spring(0)
    spring(2.5)
    # The pipe is bored to 28 and the pump inlet to 66. Match the
    # installed outer loops to those flats, including the 24-sided inlet.
    from chamber_hardware import section
    section('OR-028',12.1,14,3,[20,20,24,20,20,16])
    seal('OR-066',29.6,33,4,24,24)
    seal('OR-552',270.2,276.2,3,48,48)
    seal('OR-552__flange',270.2,276.2,3.2,48,48,stock=3)
    seal('OR-080',33.5,40,2.6,24,24)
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
