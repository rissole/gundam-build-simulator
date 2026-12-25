"""Bake small catalogue images from the foot's and the power core's source meshes,
without opening a window.
Pure Python + Pillow; orthographic triangle rendering, shared by drawers and HUD.

Each part type bakes from one source instance (the pitch scenario's parts and
foot-build-content.json `images`), drawn in its part frame: sources.json's
node_offset re-bases the GLB mesh (fa02-identity-switch-plan.md §3.9). Kit
materials (K.*) take the kit's base colours (robot_kit_finish.gd); the FA-01
placeholders keep their own. A kind whose instance is still a placeholder draws
a modelled FA-02 instance of the same kind when there is one.
"""
import json, math, struct, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import foot_sources as fs  # noqa: E402
from glb_io import read  # noqa: E402
ASSETS = Path(__file__).resolve().parents[1] / 'assets'
# robot_kit_finish.gd FINISHES base colours (sRGB), as linear factors.
KIT = {'K.Ivory': 'd2c8bc', 'K.Frame': '4c4c4b', 'K.Ochre': 'd4861d', 'K.Red': 'c2332a', 'K.Chrome': 'd6d4d0',
       'K.Steel': '898881', 'K.Bronze': 'b97a39', 'K.Rubber': '202024', 'K.Gap': '111116', 'K.Grey': '777674',
       'K.Copper': 'aa6840', 'K.CoreGlass': 'f59a0a', 'K.CoreGlow': 'f59a0a'}
def linear(hex_colour): return [(int(hex_colour[i:i+2], 16)/255)**2.2 for i in (0, 2, 4)]
glbs = {name: read(fs.DIR/name) for name in fs.GLBS}
nodes = {}
for name, (gltf, _) in glbs.items():
    for n in gltf['nodes']:
        if 'mesh' in n:nodes[n.get('extras', {}).get('instance_id') or '__'.join(n['name'].split('__')[:2])] = (name, n)
def accessor(gltf, binary, index):
    a=gltf['accessors'][index];v=gltf['bufferViews'][a['bufferView']]
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    fmt={5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]
    size=struct.calcsize('<'+fmt*n);stride=v.get('byteStride',size)
    offset=v.get('byteOffset',0)+a.get('byteOffset',0)
    return [struct.unpack_from('<'+fmt*n,binary,offset+i*stride) for i in range(a['count'])]
def unit(v):
    length=math.sqrt(sum(x*x for x in v))
    return tuple(x/length for x in v) if length else (0,0,0)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
look=unit((0.8,1.2,1.7));right=unit(cross((0,1,0),look));up=cross(look,right);light=unit((-0.5,1.0,1.2))
scenario=json.loads((ASSETS/'pitch-workshop.json').read_text())
source={p['kind']:p['instance_id'] for p in scenario['parts']}
# The frame-up foot's part types (author_foot_build.py) bake from their own source instance.
foot_content=json.loads((ASSETS/'foot-build-content.json').read_text())
source.update(foot_content['images'])
# A kind whose chosen instance is still an FA-01 placeholder draws a modelled
# FA-02 instance of the same kind when one exists (the shared hardware drawers).
by_kind={}
for p in scenario['parts']+foot_content['parts']:by_kind.setdefault(p['kind'],[]).append(p.get('source_id',p['instance_id']))
for kind,uid in source.items():
    if fs.placeholder(uid):
        modelled=sorted((u for u in by_kind.get(kind,[]) if u in fs.RECORDS and not fs.placeholder(u)),key=fs.natural)
        if modelled:source[kind]=modelled[0]
output=ASSETS/'part-images';output.mkdir(exist_ok=True)

def shaded(points, indices, color):
    """[(depth, projected face, rgb)] of one primitive's triangles."""
    projected=[(dot(p,right),dot(p,up),dot(p,look)) for p in points]
    faces=[]
    for i in range(0,len(indices),3):
        a,b,c=[indices[i+j] for j in range(3)];normal=unit(cross(sub(points[b],points[a]),sub(points[c],points[a])))
        # Keep back faces too, so washers and other open surfaces stay legible.
        shade=0.42+0.58*max(0,dot(normal,light))
        rgb=tuple(max(25,min(255,int((v**(1/2.2))*255*shade))) for v in color[:3])+(255,)
        face=[projected[j] for j in [a,b,c]]
        faces.append((sum(p[2] for p in face)/3,face,rgb))
    return faces

def draw_image(kind, triangles):
    all_points=[p for _,face,_ in triangles for p in face]
    xmin=min(p[0] for p in all_points);xmax=max(p[0] for p in all_points)
    ymin=min(p[1] for p in all_points);ymax=max(p[1] for p in all_points)
    size=512;scale=440/max(xmax-xmin,ymax-ymin);cx=(xmin+xmax)/2;cy=(ymin+ymax)/2
    im=Image.new('RGBA',(size,size));draw=ImageDraw.Draw(im)
    for _,face,color in sorted(triangles,key=lambda t:t[0]):draw.polygon([(256+(p[0]-cx)*scale,256-(p[1]-cy)*scale) for p in face],fill=color)
    im.resize((192,192),Image.Resampling.LANCZOS).save(output/(kind+'.png'))

def primitives(gltf, binary, mesh, placed):
    triangles=[]
    for prim in gltf['meshes'][mesh]['primitives']:
        points=[placed(p) for p in accessor(gltf,binary,prim['attributes']['POSITION'])];indices=[x[0] for x in accessor(gltf,binary,prim['indices'])]
        material=gltf.get('materials',[])[prim.get('material',0)]
        color=linear(KIT[material['name']]) if material.get('name') in KIT else material.get('pbrMetallicRoughness',{}).get('baseColorFactor',[0.65,0.75,0.80,1])
        triangles+=shaded(points,indices,color)
    return triangles

for kind,uid in source.items():
    name,node=nodes[uid];gltf,binary=glbs[name]
    offset=fs.record(uid)['node_offset']
    def placed(p):return tuple(a+b for a,b in zip(fs.rotate(offset['quaternion'],p),offset['position']))
    draw_image(kind,primitives(gltf,binary,node['mesh'],placed))

# The power core's playable pieces (core-build.json), from their own models.
def turned(q,p):
    """p turned by the glTF quaternion (x, y, z, w)."""
    t=tuple(2*v for v in cross(q[:3],p))
    return tuple(p[i]+q[3]*t[i]+cross(q[:3],t)[i] for i in range(3))

def local(node):
    q=node.get('rotation',[0,0,0,1]);at=node.get('translation',[0,0,0]);size=node.get('scale',[1,1,1])
    assert 'matrix' not in node
    return lambda p:tuple(a+b for a,b in zip(turned(q,tuple(x*y for x,y in zip(p,size))),at))

def gathered(gltf, binary, node, placed):
    """A piece's own mesh and its children's (a winding's turns), in the piece's frame."""
    triangles=primitives(gltf,binary,node['mesh'],placed) if 'mesh' in node else []
    for index in node.get('children',[]):
        child=gltf['nodes'][index];move=local(child)
        triangles+=gathered(gltf,binary,child,lambda p,move=move:placed(move(p)))
    return triangles

def reel(discs, sides=48):
    """core_parts.gd reel_mesh: a cylinder along Z for each disc."""
    triangles=[]
    for disc in discs:
        ring=[(disc['radius']*math.cos(2*math.pi*i/sides),disc['radius']*math.sin(2*math.pi*i/sides)) for i in range(sides)]
        points=[(x,y,z) for z in (disc['z0'],disc['z1']) for x,y in ring]+[(0,0,disc['z0']),(0,0,disc['z1'])]
        indices=[]
        for i in range(sides):
            j=(i+1)%sides
            indices+=[i,j,sides+j, i,sides+j,sides+i, 2*sides,j,i, 2*sides+1,sides+i,sides+j]
        triangles+=shaded(points,indices,linear(KIT[disc['material']]))
    return triangles

core=json.loads((ASSETS/'power-core'/'core-build.json').read_text())
models=json.loads((ASSETS/'power-core'/'core-parts.json').read_text())['models']
core_glbs={}
core_kinds={}
for item in core['items']:core_kinds.setdefault(item['kind'],item['source_id'])
for kind,uid in core_kinds.items():
    record=core['sources'][uid]
    if 'reel' in record:draw_image(kind,reel(record['reel']));continue
    if record['model'] not in core_glbs:core_glbs[record['model']]=read(ASSETS/models[record['model']].removeprefix('res://assets/'))
    gltf,binary=core_glbs[record['model']]
    node=next(n for n in gltf['nodes'] if n.get('extras',{}).get('instance_id')==record['node'])
    draw_image(kind,gathered(gltf,binary,node,lambda p:p))
print('Baked',len(source)+len(core_kinds),'source-mesh catalogue images')
