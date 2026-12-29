"""Bake small catalogue images from workshop meshes, without opening a window.
Imported project + GODOT_BIN + Pillow; orthographic triangle rendering, shared by drawers and HUD.

Each part type bakes from one source instance (the pitch scenario's parts and
foot-build-content.json `images`), drawn in its part frame: sources.json's
node_offset re-bases the GLB mesh (fa02-identity-switch-plan.md §3.9). Kit
materials (K.*) take the kit's base colours (robot_kit_finish.gd); the FA-01
placeholders keep their own. A kind whose instance is still a placeholder draws
a modelled FA-02 instance of the same kind when there is one.
Core, chest, engine and booster parts bake from their models the same way.
"""
import argparse, base64, io, json, math, os, struct, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import foot_sources as fs  # noqa: E402
from glb_io import read  # noqa: E402
ASSETS = Path(__file__).resolve().parents[1] / 'assets'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check', action='store_true')
filters = parser.add_mutually_exclusive_group()
for name in ('bands', 'pumps', 'chamber', 'models'):
    filters.add_argument('--'+name+'-only', action='store_true')
parser.add_argument('--kinds', nargs='+', help='Registered kinds for a component recipe check')
args = parser.parse_args()
if args.kinds and not args.models_only:
    parser.error('--kinds requires --models-only')

# Read the active FINISHES (including conditional colours) directly from Godot.
with tempfile.TemporaryDirectory() as tmp:
    prefix = Path(tmp)/'models'
    subprocess.run([os.environ.get('GODOT_BIN','godot'), '--headless', '--path', ASSETS.parent,
                    '--script', 'res://tools/card_sources.gd', '--', prefix, '--models'], check=True)
    models = json.loads(prefix.with_suffix('.json').read_text())
    geometry = io.BytesIO(prefix.with_suffix('.bin').read_bytes())
KIT = models['palette']

def save(path, data):
    if args.check:
        if path.read_bytes() != data:
            raise ValueError(f'Regenerate {path.name}')
    elif not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)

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
    buffer = io.BytesIO()
    draw_part(triangles, all_points).save(buffer, 'PNG')
    save(output/(kind+'.png'),buffer.getvalue())

def draw_part(triangles, all_points):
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
    return im.resize((192,192),Image.Resampling.LANCZOS)


def visible_faces(triangles, points):
    """Depth-test intersecting parts of the mechanism at subpixel resolution."""
    xs, ys, _ = zip(*points)
    scale = 440/max(max(xs)-min(xs),max(ys)-min(ys))
    cx, cy = (max(xs)+min(xs))/2, (max(ys)+min(ys))/2
    image = Image.new('RGBA',(512,512))
    pixels = image.load()
    depth = [[-math.inf]*512 for _ in range(512)]
    for face, color in triangles:
        a,b,c = sorted(((255.5+(x-cx)*scale,255.5-(y-cy)*scale,z) for x,y,z in face),
                       key=lambda p:p[1])
        if math.ceil(a[1]) == math.ceil(c[1]):
            continue
        # Interpolate x and depth along the long edge and each short edge.
        for u,v in ((a,b),(b,c)):
            for y in range(math.ceil(u[1]),math.ceil(v[1])):
                t = (y-a[1])/(c[1]-a[1])
                s = (y-u[1])/(v[1]-u[1])
                left, low = a[0]+t*(c[0]-a[0]), a[2]+t*(c[2]-a[2])
                right, high = u[0]+s*(v[0]-u[0]), u[2]+s*(v[2]-u[2])
                if right < left:
                    left,right,low,high = right,left,high,low
                if right == left:
                    continue
                slope = (high-low)/(right-left)
                row = depth[y]
                for x in range(math.ceil(left),math.ceil(right)):
                    z = low+(x-left)*slope
                    if z > row[x]:
                        row[x] = z
                        pixels[x,y] = color
    return image.resize((192,192),Image.Resampling.LANCZOS)


def model_picture(record):
    # Godot uses clockwise faces. Light from above the viewer's left shoulder.
    view = unit(VIEWS.get(record['family'], (.8,1.2,1.7)))
    across = unit(cross((0,1,0),view))
    vertical = cross(view,across)
    points, triangles = [], []
    geometry.seek(record["offset"])
    for material, count, length in record['surfaces']:
        vertices = [(dot(p,across),dot(p,vertical),dot(p,view))
                    for p in struct.iter_unpack('<3f',geometry.read(count*12))]
        points.extend(vertices)
        color = bytes.fromhex(KIT[material])
        # As in manual_diagram.gd, lift rubber for thin seals and wiring
        # that disappear against the dark panel at hotbar scale.
        if material == 'K.Rubber':
            color = bytes.fromhex('b4b4bc')
        for i,j,k in struct.iter_unpack('<3i',geometry.read(length*4)):
            a,b,c = vertices[i],vertices[j],vertices[k]
            normal = unit(cross(sub(c,a),sub(b,a)))
            if normal[2] <= 0:
                continue
            shade = .53 + .57*max(0,dot(normal,light))
            rgb = tuple(max(25,min(255,round((v+max(0,128-v)*.28)*shade))) for v in color)
            triangles.append(((a,b,c),rgb))
    buffer = io.BytesIO()
    visible_faces(triangles,points).save(buffer,'PNG')
    payload = base64.b64encode(buffer.getvalue()).decode()
    # Keep the authored catalogue paths and Godot import UIDs. ThorVG reads
    # the same transparent PNG that the physical card printer uses.
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'width="192" height="192"><image width="192" height="192" '
            f'xlink:href="data:image/png;base64,{payload}"/></svg>\n').encode()


# Show the pinion and cradle from below, caps and couplings face on,
# and the broad faces of the leg plates and paired side skirts.
VIEWS = {
    'PV-301': (-.8,-1.5,1), 'PV-320': (.7,-.65,-1.5),
    'PV-312': (2,.55,.6), 'PV-404': (2,.6,.9), 'PV-330': (2,.45,1), 'PV-P40120': (-1,.9,1.7),
    'PV-311': (1.6,.8,1), 'PV-310': (-.8,1.5,-1.4),
    'LG-220-L': (.4,.6,-2), 'LG-225-L': (.4,.6,2), 'LG-330': (-2,.5,.9),
    'LG-130': (2,.6,1), 'LG-135': (2,.6,1), 'LG-150': (-2,.6,1),
    **{key: (-2,.7,.8) for key in ('LG-210-L','LG-215-L',
                                    'LG-410-L','LG-415-L','LG-460-A','LG-460-B')},
    **{f'PV-{n}-{side}': (x,1,1.4) for n in (542,552) for side,x in [('L',-2),('R',2)]},
}
if args.models_only or not (args.bands_only or args.pumps_only or args.chamber_only):
    pictures = models['pictures']
    names = [kind+'.svg' for kind in args.kinds] if args.kinds else pictures.keys()
    for name in names:
        save(output/name,model_picture(pictures[name]))
    print(len(names), 'registered model pictures')
if args.models_only:
    sys.exit()
only = {"--bands-only":"boosters/band.json", "--pumps-only":"boosters/pump.json","--chamber-only":"boosters/chamber.json"}
selected = {path for flag,path in only.items() if flag in sys.argv}
for kind,uid in source.items():
    if selected:break
    name,node=nodes[uid];gltf,binary=glbs[name]
    offset=fs.record(uid)['node_offset']
    bake(kind,gltf,binary,[(node['mesh'],lambda p:tuple(a+b for a,b in zip(fs.rotate(offset['quaternion'],p),offset['position'])))])
# The power core's, the chest's and the calf engine's kinds (author_core_parts.py, author_chest_parts.py, author_leg_engine.py), each from its own model node and, for a winding, its turns.
count=0 if selected else len(source)
for path in ('power-core/core-parts.json','chest/chest-parts.json','leg-engine/engine-parts.json','boosters/band.json','boosters/pump.json','boosters/chamber.json'):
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
