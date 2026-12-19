"""Export a derived, static board. Never save the temporary evaluation scene."""
import bpy as b, csv, sys, os
from mathutils import Matrix
sys.path.insert(0,os.path.dirname(__file__))
from finish import finish
D=b.data
scene=b.context.scene
gallery=D.collections['Gallery']
scene.collection.children.unlink(gallery)
library=list(D.collections)
for c in library:
    scene.collection.children.link(c)
b.context.view_layer.update()
dg=b.context.evaluated_depsgraph_get()
cache={}
def evaluated(o):
    if o not in cache:
        ev=o.evaluated_get(dg)
        me=D.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
        if o.type=='CURVE':
            finish(me)
        assert me.color_attributes.get('COLOR_0') and me.uv_layers.get('Detail'),o.name
        assert len(me.polygons),o.name
        cache[o]=me,ev.matrix_world.copy()
    return cache[o]
def parts(c):
    return [o for o in c.objects if o.type in {'MESH','CURVE'}]
with open('output/kit-manifest.csv','w',newline='') as fp:
    out=csv.writer(fp)
    out.writerow(['item','kind','parameters','triangles','materials'])
    for c in library:
        if c==gallery or c['kind']=='stage':continue
        assert c.asset_data,c.name
        meshes=[evaluated(o)[0] for o in parts(c)]
        tris=sum(len(me.loop_triangles) for me in meshes)
        materials=sorted({m.name for me in meshes for m in me.materials if m})
        out.writerow([c.name,c['kind'],c['parameters'],tris,' '.join(materials)])
layout=[]
for inst in gallery.objects:
    if inst.type=='MESH':
        me,mat=evaluated(inst)
        layout.append((inst.name,me,mat))
    elif inst.instance_collection:
        for o in parts(inst.instance_collection):
            me,mat=evaluated(o)
            layout.append((inst.instance_collection.name+' / '+o.name,me,inst.matrix_world@mat))
for c in library:
    scene.collection.children.unlink(c)
for name,me,mat in layout:
    o=D.objects.new('Board / '+name,me)
    scene.collection.objects.link(o)
    o.matrix_world=mat
for m in D.materials:
    if not m.name.startswith('K.'): continue
    assert m.asset_data
    tree=m.node_tree
    tree.nodes.clear()
    shader=tree.nodes.new('ShaderNodeBsdfPrincipled')
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Metallic'].default_value=m.metallic
    shader.inputs['Roughness'].default_value=m.roughness
    tree.links.new(shader.outputs[0],tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
b.context.view_layer.update()
print('Board',len(layout),sum(len(me.loop_triangles) for _,me,_ in layout))
b.ops.export_scene.gltf(filepath=os.path.abspath('output/kit-board.glb'),export_format='GLB',
    export_yup=True,export_animations=False,export_vertex_color='NAME',
    export_vertex_color_name='COLOR_0',export_normals=True,export_texcoords=True)
