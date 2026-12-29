"""Draw the cut parts in Blender. Drawing only requires numpy, manifold3d and Pillow."""
import os, sys, json, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent

def meshes(parts):
    from manifold3d import Manifold as M
    import numpy as np
    def solid(a):
        rings = [f[1] if f[0] == "soft" else f for f in a.faces]
        outer = M.hull_points(np.array([v for ring in rings for v in ring], float))
        # Tubes have three additional strips of quads, including the bore.
        if all(f[0] == "soft" for f in a.faces):
            inside = rings[3*len(rings)//4:]
            outer -= M.hull_points(np.array([v for ring in inside for v in ring], float))
        return outer
    for p in parts:
        body = M()
        for a in p.add: body += solid(a)
        for c in p.cut: body -= solid(c)
        assert body.volume() > 0, p.pn
        m = body.to_mesh()
        for q in p.placed:
            vertices = [q.put(v) for v in m.vert_properties.tolist()]
            faces = m.tri_verts
            if np.linalg.det(q.rot)<0: faces = faces[:,::-1]
            yield p.pn, p.mat, vertices, faces.tolist()

def draw(closed, opened=None):
    from PIL import Image
    import tempfile
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        path = Path(folder)
        for name, parts in [('closed', closed), ('open', opened)]:
            if parts:
                (path/name).write_text(json.dumps(list(meshes(parts))))
        subprocess.run(['blender','-b','-t','6','--factory-startup','--python-exit-code','1','-P',__file__,'--',folder],check=True)
        sheet = Image.open(HERE.parent/'images/sheet-a.jpg')
        board = Image.new('RGB',(1536,1050),'white')
        for i,(name,crop) in enumerate([('quarter',(4,0,995,987)),('front',(1040,30,1470,484)),('side',(1040,519,1440,964)),('rear',None),('open',None)]):
            if not crop and not opened: continue
            im = Image.open(path/(name+'.png')).convert('RGBA')
            bg = Image.new('RGB',im.size,'white')
            bg.paste(im,mask=im.getchannel('A'))
            if opened and name!='side':
                bg.save(HERE/f'whole-{name}.jpg',quality=96,subsampling=0)
            if crop:
                for row,img in enumerate([sheet.crop(crop),bg.crop(im.getbbox())]):
                    width = (490,428,412)[i]
                    img = img.resize((width, round(img.height*width/img.width)),Image.Resampling.LANCZOS)
                    board.paste(img,(512*i+(512-img.width)//2,525*row+508-img.height))
        board.save(HERE/'form-compare.jpg',quality=96,subsampling=0)

def render(path):
    import bpy, math
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    full=(path/'open').exists()
    scene.render.engine='CYCLES'
    scene.cycles.samples=12 if full else 4
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=3
    scene.render.film_transparent=True
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new('Softbox')
    scene.world.color=(.55,.55,.55)
    def point(obj,pos,target=(0,0,16.7)):
        obj.location=pos
        obj.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    for pos,power,size in [((-3,4,21),440,3),((3,2,18),145,3),((0,-4,20),620,3)]:
        bpy.ops.object.light_add(type='AREA')
        lamp=bpy.context.object
        point(lamp,pos)
        lamp.data.energy=power
        lamp.data.size=size
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    cam.data.type='ORTHO'
    palette=dict(glass=(.09,.07,.035),ivory=(.8,.69,.59),dark=(.046,.045,.046),rubber=(.009,.009,.011),steel=(.27,.28,.3),ochre=(.91,.235,.003),yellow=(1,.45,.01),red=(.75,.008,.002))
    def load(name):
        for obj in list(scene.objects):
            if obj.type=='MESH': bpy.data.objects.remove(obj,do_unlink=True)
        for pn,key,v,f in json.loads((path/name).read_text()):
            mesh=bpy.data.meshes.new(pn)
            mesh.from_pydata(v,[],f)
            obj=bpy.data.objects.new(pn,mesh)
            scene.collection.objects.link(obj)
            mat=bpy.data.materials.new(key)
            mat.use_nodes=True
            bs=mat.node_tree.nodes.get('Principled BSDF')
            bs.inputs['Base Color'].default_value=(*palette[key],1)
            bs.inputs['Metallic'].default_value=.38
            bs.inputs['Roughness'].default_value=.4
            if pn=='HD-EYE' or (pn=='HD-306' and name=='closed'):
                bs.inputs['Emission Color'].default_value=(1,.28,.002,1)
                bs.inputs['Emission Strength'].default_value=9 if pn=="HD-EYE" else 5
            mesh.materials.append(mat)
            mod=obj.modifiers.new('Edge break','BEVEL')
            plate = pn.startswith(('HD-10','HD-20','HD-22','HD-30','HD-31','HD-40','HD-41')) and key in ('ivory','dark','ochre')
            mod.width=.007 if plate else .002
            if plate:
                # Tiny edges around drilled holes can clamp the mesh bevel.
                # Keep the same edge radius in the Cycles normals there.
                edge=mat.node_tree.nodes.new('ShaderNodeBevel')
                edge.inputs['Radius'].default_value=.007
                edge.samples=6
                mat.node_tree.links.new(edge.outputs['Normal'],bs.inputs['Normal'])
            mod.segments=2
            mod.harden_normals=True
    load('closed')
    for name,a,e in [('front',0,0),('quarter',-25,3),('side',90,2),('rear',158,9),('open',-20,11)]:
        if not full and name in ('rear','open'): break
        if name=='open': load('open')
        a,e=map(math.radians,(a,e))
        target=(0,.42 if name=='open' else .25 if name=='quarter' else 0,16.71)
        point(cam,Vector(target)+Vector((math.sin(a),math.cos(a),math.tan(e)))*9,target)
        cam.data.ortho_scale=3.65 if name=='open' else 3.36
        scene.render.resolution_x=1200 if full else 620
        scene.render.resolution_y=1100 if full else 570
        scene.render.filepath=str(path/(name+'.png'))
        bpy.ops.render.render(write_still=True)

if __name__=='__main__': render(Path(sys.argv[-1]))
