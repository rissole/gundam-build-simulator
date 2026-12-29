"""Bake small catalogue images from the foot's source meshes, without opening a window.
Pure Python + Pillow; orthographic triangle rendering, shared by drawers and HUD.

Each part type bakes from one source instance (the pitch scenario's parts and
foot-build-content.json `images`), drawn in its part frame: sources.json's
node_offset re-bases the GLB mesh (fa02-identity-switch-plan.md §3.9). Kit
materials (K.*) take the kit's base colours (robot_kit_finish.gd); the FA-01
placeholders keep their own. A kind whose instance is still a placeholder draws
a modelled FA-02 instance of the same kind when there is one.
Core, chest, engine and booster parts bake from their models the same way.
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
       'K.Copper': 'aa6840', 'K.CoreGlass': 'f59a0a', 'K.CoreGlow': 'f59a0a',
       'K.Glass': 'cfdad8', 'K.BlueGlass': '12303f', 'K.Leather': '4a3024', 'K.MotorGreen': '3a5e4b',
       'K.Machined': 'dcdad3', 'K.Milled': '8f8e89', 'K.Cast': '6f6f6b'}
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
def bake(kind,gltf,binary,meshes):
    """One 192 px picture of `meshes`, [(mesh index, place(point))]."""
    triangles=[]; all_points=[]
    for prim,placed in [(prim,placed) for mesh,placed in meshes for prim in gltf['meshes'][mesh]['primitives']]:
        points=[placed(p) for p in accessor(gltf,binary,prim['attributes']['POSITION'])];indices=[x[0] for x in accessor(gltf,binary,prim['indices'])]
        projected=[(dot(p,right),dot(p,up),dot(p,look)) for p in points]
        all_points+=projected
        material=gltf.get('materials',[])[prim.get('material',0)]
        color=linear(KIT[material['name']]) if material.get('name') in KIT else material.get('pbrMetallicRoughness',{}).get('baseColorFactor',[0.65,0.75,0.80,1])
        for i in range(0,len(indices),3):
            a,b,c=[indices[i+j] for j in range(3)];normal=unit(cross(sub(points[b],points[a]),sub(points[c],points[a])))
            # Keep back faces too, so washers and other open surfaces stay legible.
            shade=0.42+0.58*max(0,dot(normal,light))
            rgb=tuple(max(25,min(255,int((v**(1/2.2))*255*shade))) for v in color[:3])+(255,)
            face=[projected[j] for j in [a,b,c]]
            triangles.append((face,rgb))
    xmin=min(p[0] for p in all_points);xmax=max(p[0] for p in all_points)
    ymin=min(p[1] for p in all_points);ymax=max(p[1] for p in all_points)
    size=512;scale=440/max(xmax-xmin,ymax-ymin);cx=(xmin+xmax)/2;cy=(ymin+ymax)/2
    # The nearest face at each pixel: long thin faces have no one depth to paint them by.
    shown=[(0,0,0,0)]*(size*size);near=[-math.inf]*(size*size)
    for face,color in triangles:
        (ax,ay,az),(bx,by,bz),(gx,gy,gz)=[(256+(p[0]-cx)*scale,256-(p[1]-cy)*scale,p[2]) for p in face]
        area=(bx-ax)*(gy-ay)-(by-ay)*(gx-ax)
        if abs(area)<1e-9:continue
        for y in range(max(0,math.ceil(min(ay,by,gy)-.5)),min(size-1,math.floor(max(ay,by,gy)-.5))+1):
            py=y+.5
            # Where the pixel row crosses the face's edges.
            cuts=[px+(py-qy)*(rx-px)/(ry-qy) for px,qy,rx,ry in ((ax,ay,bx,by),(bx,by,gx,gy),(gx,gy,ax,ay)) if (qy<=py)!=(ry<=py)]
            if not cuts:continue
            for x in range(max(0,math.ceil(min(cuts)-.5)),min(size-1,math.floor(max(cuts)-.5))+1):
                u=((x+.5-ax)*(gy-ay)-(py-ay)*(gx-ax))/area;v=((bx-ax)*(py-ay)-(by-ay)*(x+.5-ax))/area
                depth=az+u*(bz-az)+v*(gz-az);at=y*size+x
                if depth>near[at]:near[at]=depth;shown[at]=color
    im=Image.new('RGBA',(size,size));im.putdata(shown)
    im.resize((192,192),Image.Resampling.LANCZOS).save(output/(kind+'.png'))
only = {"--bands-only":"boosters/band.json", "--pumps-only":"boosters/pump.json","--chamber-only":"boosters/chamber.json", "--thrust-only":"boosters/thrust.json"}
selected = {path for flag,path in only.items() if flag in sys.argv}
for kind,uid in source.items():
    if selected:break
    name,node=nodes[uid];gltf,binary=glbs[name]
    offset=fs.record(uid)['node_offset']
    bake(kind,gltf,binary,[(node['mesh'],lambda p:tuple(a+b for a,b in zip(fs.rotate(offset['quaternion'],p),offset['position'])))])
# The power core's, the chest's and the calf engine's kinds (author_core_parts.py, author_chest_parts.py, author_leg_engine.py), each from its own model node and, for a winding, its turns.
count=0 if selected else len(source)
for path in ('power-core/core-parts.json','chest/chest-parts.json','leg-engine/engine-parts.json','boosters/band.json','boosters/pump.json','boosters/chamber.json','boosters/thrust.json'):
    if selected and path not in selected:continue
    core=json.loads((ASSETS/path).read_text());count+=len(core['parts'])
    files={name:read(ASSETS/path.removeprefix('res://assets/')) for name,path in core['models'].items()}
    first={}
    for item in core['items']:first.setdefault(item['kind'],core['sources'][item['source_id']])
    for kind in core['parts']:
        gltf,binary=files[first[kind]['model']];found=[]
        def collect(node,place):
            if 'mesh' in node:found.append((node['mesh'],place))
            for child in (gltf['nodes'][c] for c in node.get('children',())):
                turn,move=child.get('rotation',(0,0,0,1)),child.get('translation',(0,0,0))
                collect(child,lambda p,turn=turn,move=move:place(tuple(a+b for a,b in zip(fs.rotate(turn,p),move))))
        collect(next(n for n in gltf['nodes'] if n['name']==first[kind]['node']),lambda p:tuple(p))
        bake(kind,gltf,binary,found)
print('Baked',count,'source-mesh catalogue images')
