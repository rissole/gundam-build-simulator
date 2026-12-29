"""Run with the design drawing Python from the project root."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path('models/head')


def draw():
    sys.path.insert(0, 'design/head/parts')
    import studio, whole
    from PIL import Image
    with tempfile.TemporaryDirectory(dir=ROOT/'work') as folder:
        work = Path(folder).resolve()
        # The saved runs omit the stock fasteners. Use their cut design solids.
        hardware = [p for p in whole.ALL + whole.face.pieces
                    if not p.pn.startswith('HD-') or p.pn in ('HD-208','HD-COL','HD-IN')]
        (work/'hardware.json').write_text(json.dumps(list(studio.meshes(hardware))))
        subprocess.run(['blender','-b','-t','6','--factory-startup','--python-exit-code','1',
                        '-P',__file__,'--',str(work)],check=True)
        ref = Image.open('design/head/images/sheet-a.jpg')
        board = Image.new('RGB',(1100,1590),'white')
        for i,box in enumerate(((4,0,995,987),(1040,30,1470,484),(1040,519,1440,964))):
            for j,im in enumerate((ref.crop(box),Image.open(work/f'{i}.png'))):
                ratio = min(530/im.width,516/im.height)
                im = im.resize((round(im.width*ratio),round(im.height*ratio)),Image.Resampling.LANCZOS)
                board.paste(im,(550*j+(550-im.width)//2,530*i+(530-im.height)//2),
                            im.getchannel('A') if j else None)
        board.save(ROOT/'output/head_HM10.jpg',quality=96,subsampling=0)


def render(work):
    import bpy
    sys.path.insert(0,'models/power-core/src')
    from studio import Studio
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    s = Studio(scene,work,samples=16)
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.exposure=.05
    for i,power in enumerate((72,14,10,8)):
        s.lamps[i]=(*s.lamps[i][:2],power)
    parts=[]
    for key in ('guards','rings','bowl','brow','crest','face','mask'):
        name='head_'+key
        with bpy.data.libraries.load(str(ROOT/(name+'.blend'))) as (_,dst):
            dst.collections=[name]
        collection=dst.collections[0]
        scene.collection.children.link(collection)
        parts.extend(collection.objects)
    for pn,key,v,f in json.loads((work/'hardware.json').read_text()):
        mesh=bpy.data.meshes.new(pn)
        mesh.from_pydata(v,[],f)
        obj=bpy.data.objects.new(pn,mesh)
        scene.collection.objects.link(obj)
        mat=bpy.data.materials.new(key)
        shade=.006 if key=='rubber' else .023 if key=='dark' else .075
        mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(shade,shade,shade,1)
        bs.inputs['Metallic'].default_value=.6
        mat.diffuse_color=(shade,shade,shade,1)
        mat.metallic=.55
        mesh.materials.append(mat)
        parts.append(obj)
    for i,(a,e) in enumerate(((-25,3),(0,0),(90,2))):
        angle=math.radians(a)
        s.view(str(i),(980,960),(math.sin(angle),math.cos(angle),math.tan(math.radians(e))),
               parts,padding=1.045)


if __name__=='__main__':
    if '--' in sys.argv:
        render(Path(sys.argv[-1]))
    else:
        draw()
