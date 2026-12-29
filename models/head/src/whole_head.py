"""From the repository root run python3 -B models/head/src/whole_head.py.
Use the saved placed collections and the cut drawings of unexported fasteners.
"""
import math
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
root = Path('models/head')
work = Path(os.environ['SWARM_SCRATCH'])/'HD10'
out = root/'output'


def photos():
    from PIL import Image
    work.mkdir(parents=True, exist_ok=True)
    subprocess.run(['blender','-b','-t','5','--factory-startup','--python-exit-code','1',
                    '-P',__file__,'--','photos'],check=True)
    board = Image.new('RGB',(1100,1600),'white')
    ref = Image.open('design/head/images/sheet-a.jpg')
    for i,box in enumerate(((4,0,995,987),(1040,30,1470,484),(1040,519,1440,964))):
        for j,im in enumerate((ref.crop(box),Image.open(work/f'whole{i}.png'))):
            ratio = min(530/im.width,516/im.height)
            im = im.resize((round(im.width*ratio),round(im.height*ratio)),Image.Resampling.LANCZOS)
            board.paste(im,(550*j+(550-im.width)//2,533*i+(533-im.height)//2),
                        im.getchannel('A') if j else None)
    board.save(out/'head_whole.jpg',quality=96,subsampling=0)
    for key in ('on_stand','section'):
        im = Image.open(work/(key+'.png'))
        if key=='on_stand':
            bg = Image.new('RGB',(1600,1600),'white')
            im.thumbnail((1120,980),Image.Resampling.LANCZOS)
            bg.paste(im,(240,12),im.getchannel('A'))
            detail = Image.open(work/'detail.png')
            bg.paste(detail,(0,1020),detail.getchannel('A'))
        else:
            bg = Image.new('RGB',im.size,'white')
            bg.paste(im,mask=im.getchannel('A'))
        bg.save(out/('head_'+key+'.jpg'),quality=96,subsampling=0)


def load(scene):
    from collections import Counter
    from head import D, Matrix, build, boolean, bpy
    parts = []
    for run in D.RUN:
        with bpy.data.libraries.load(str(root/(run+'.blend'))) as (_,dst):
            dst.collections = [run]
        collection = dst.collections[0]
        scene.collection.children.link(collection)
        parts.extend(collection.objects)
    sub = lambda o:o['page'].split('.')[0]
    seen = Counter((sub(o),o['part_id']) for o in parts)
    expected = Counter((s,D.kit.short(q.key)) for s,q in D.PLACED)
    assert not seen-expected,seen-expected
    assert not set(expected-seen).intersection(seen),expected-seen
    print('Drawn hardware',expected-seen,flush=True)
    for s,q in D.PLACED:
        pn = D.kit.short(q.key)
        if (s,pn) in seen:
            continue
        assert pn in ('HD-208','L-10030','L-08070','L-08050','L-12100'),pn
        add,cut = D.solids(q.piece)
        mesh = build(add[0],(0,0,0))
        if len(add)>1:
            boolean(mesh,[build(a,(0,0,0)) for a in add[1:]],'UNION')
        if cut:
            boolean(mesh,[build(c,(0,0,0),True) for c in cut],'DIFFERENCE')
        mesh.materials.append(bpy.data.materials['K.Steel'])
        o = bpy.data.objects.new(pn,mesh)
        o.matrix_world = Matrix.Translation(q.off) @ Matrix(q.rot).to_4x4()
        o['part_id'],o['page'] = pn,s+'.'+q.piece.page
        scene.collection.objects.link(o)
        parts.append(o)
    for o in list(parts):
        if sub(o)=='camera':
            other = o.copy()
            scene.collection.objects.link(other)
            other.location.x -= .6
            parts.append(other)
    bpy.context.view_layer.update()
    return parts


def section(parts):
    from head import bmesh,Vector
    for o in parts:
        if o['page'].split('.')[0] not in ('guards','face','bowl','crest'):
            continue
        xs = [(o.matrix_world @ Vector(v)).x for v in o.bound_box]
        if min(xs)>=0:
            continue
        if max(xs)<=0:
            o.hide_render=True
            continue
        o.data=o.data.copy()
        bm=bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        cut=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                plane_co=(0,0,0),plane_no=(1,0,0),clear_inner=True,dist=.000001)
        edges=[e for e in cut['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
        if edges:
            bmesh.ops.holes_fill(bm,edges=edges)
        bm.transform(o.matrix_world.inverted())
        bm.to_mesh(o.data)
        bm.free()


def render():
    sys.path.insert(0,'models/head/src')
    from head import D,Matrix,bpy,Vector
    from studio import Studio
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    parts=load(scene)
    if sys.argv[-1]=='fit':
        from rim_fit import check
        return check(parts)
    studio=Studio(scene,work,samples=16)
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.exposure=.05
    for i,power in enumerate((72,14,10,8)):
        studio.lamps[i]=(*studio.lamps[i][:2],power)
    def visible():
        return [o for o in parts if not o.hide_render]
    for o in parts:
        o.hide_render=o['page'].startswith('stand.')
    for i,(a,e) in enumerate(((-25,3),(0,0),(90,2))):
        t=math.radians(a)
        studio.view(f'whole{i}',(980,960),(math.sin(t),math.cos(t),math.tan(math.radians(e))),
                    visible(),padding=1.045)
    # A small bounce into the opening from below the brow. Keep the
    # outside comparison and the section under the original softboxes.
    fill = bpy.data.lights.new('Aisle bounce','AREA')
    fill.shape = 'DISK'
    fill.size = .85
    fill.energy = 24
    bounce = bpy.data.objects.new('Aisle bounce',fill)
    scene.collection.objects.link(bounce)
    bounce.location = (.06,1.30,16.12)
    bounce.rotation_euler = (Vector((0,.30,16.40))-bounce.location).to_track_quat('-Z','Y').to_euler()
    closed={}
    for o in parts:
        closed[o]=o.matrix_world.copy()
        o.hide_render=False
        if o['page'].startswith('face.'):
            R,t=D.face.swing(0)
        elif o['part_id'] in ('HD-554','HD-555'):
            R,t=D.latch.JAW(0)
        elif o['part_id']=='HD-556':
            R,t=D.latch.PAWL(D.latch.RIDE/D.latch.LIFT)
        else:
            continue
        o.matrix_world=Matrix.Translation(t) @ Matrix(R).to_4x4() @ closed[o]
    # Step back along the rope side of the aisle to frame both doors at standing eye height.
    eye=Vector((D.face.ROPE[0],3.85,14.65+1.63))
    target=Vector((.13,.48,16.27))
    camera=studio.camera
    camera.data.type='PERSP'
    camera.data.lens=26
    def position(scene):
        camera.location=eye
    bpy.app.handlers.render_pre.append(position)
    studio.view('on_stand',(1600,1400),eye-target,parts,target=target,scale=4.4)
    # Second frame from the actual closing rope, still at standing eye height.
    eye=Vector((*D.face.ROPE,14.65+1.63))
    target=Vector((.13,.46,16.26))
    camera.data.lens=16
    studio.view('detail',(1600,580),eye-target,parts,target=target,scale=4.4)
    bpy.app.handlers.render_pre.remove(position)
    bounce.hide_render=True
    camera.data.type='ORTHO'
    for o in parts:
        o.matrix_world=closed[o]
        o.hide_render=o['page'].startswith('stand.')
    bpy.context.view_layer.update()
    section(parts)
    studio.view('section',(1600,1450),(-1,.56,.29),visible(),padding=1.06)


if __name__=='__main__':
    render() if '--' in sys.argv else photos()
