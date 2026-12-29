import json, sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import bpy
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.PALETTE["red"] = ("e13823", .1, .4, 0)
kit.OUT = HERE/"output"; MAST = kit.rot((1, 0, 0), -90); at = lambda x, f, h: (x, h, -f)
SPEC = json.loads((HERE/"hold_spec.json").read_text())
def box(p, node, piece, bevel=.002):                       # a piece that is a plain plate or bar, straight from the JSON
    q = SPEC["pieces"][node][piece]; p.span(q["mat"], *zip(q["x"], q["f"], q["h"]), bevel)
def pipe(p, mat, lo, hi, hole, c=.002):                    # a square tube along f: corners (x, f, h), hole ((x, h), (x, h)), every edge cut by c
    def ring(x0, x1, h0, h1, f, c): return [(x, f, h) for x, h in ((x0+c, h0), (x1-c, h0), (x1, h0+c), (x1, h1-c), (x1-c, h1), (x0+c, h1), (x0, h1-c), (x0, h0+c))]
    (x0, f0, h0), (x1, f1, h1) = lo, hi; (a0, b0), (a1, b1) = hole; o = lambda f, e=0: ring(x0+e, x1-e, h0+e, h1-e, f, c); n = lambda f, e=0: ring(a0-e, a1+e, b0-e, b1+e, f, .0005)
    p.loft([o(f0, c), o(f0+c), o(f1-c), o(f1, c), n(f1, c), n(f1-c), n(f0+c), n(f0, c)], mat, closed=True)

from math import cos, sin, tau

X, BACK, UP = (1,0,0), (0,-1,0), (0,0,1)
O = (0,0,0)


def bounds(q):
    return tuple(zip(q['x'], q['f'], q['h']))


def mid(pair):
    return sum(pair)/2


def nipple(p, x, f, h):
    p.hexa('steel', (x,f,h), X, .006, .003)
    p.lathe('steel', (x,f,h), X, [(.002,.0035),(.006,.0025),(.009,.004),(.011,.0025)])


def bearing(p, q, hole, clear):
    (x,f,h),(u,g,k) = bounds(q)
    (a,b),(c,d) = clear
    for l,r in [(x,a),(c,u)]:
        p.span(q['mat'], (l,f,h), (r,g,k), .0006)
    for l,r in [(h,b),(d,k)]:
        p.span(q['mat'], (a,f,l), (c,g,r), .0006)


def sleeve(p, parts, stage):
    if stage:
        hole = ((.728,-.054),(.792,.054))
        clear = ((.7295,-.0525),(.7905,.0525))
        names = 'beam','collar','collar pads'
    else:
        hole = ((.713,1.257),(.805,1.383))
        clear = ((.7215,1.2595),(.7985,1.3805))
        names = 'sleeve','mouth frame','mouth pads'
    for name in names[:2]:
        q = parts.pop(name)
        pipe(p,q['mat'],*bounds(q),hole)
    bearing(p,parts.pop(names[2]),hole,clear)
    if stage:
        nipple(p,.8035,-.018,0)
    else:
        for h in (1.28,1.36):
            nipple(p,.816,-1.355,h)


def fixed(p, parts):
    sleeve(p,parts,False)
    parts.pop("brace")
    p.prism("slate",[(1.376,-2.37),(1.376,-1.71),(1.428,-1.71),(1.401,-2.37)],"x",.701,.714,.002)
    for y in (-2.31,-1.95):
        p.prism("slate",[(.71,1.387),(.755,1.387),(.71,1.401)],"y",y-.006,y+.006,.001)
    for side in ('front','rear'):
        x,f,h = SPEC['bolts'][side+" foot's bolts"]['box']
        for y in (f[0]+.018,f[1]-.018):
            for z in (h[0]+.023,h[1]-.019):
                p.bolt((parts[side+' foot']['x'][1],y,z),X,.012,.009)
    for name in ('upper gland','lower gland'):
        q = parts.pop(name)
        a,b = q['f']
        base = (mid(q['x']),b,mid(q['h']))
        p.lathe(q['mat'],base,BACK,[(0,.017),(.012,.017),(.014,.015)])
        p.hexa(q['mat'],(base[0],b-.014,base[2]),BACK,.012,b-a-.014)
    q = parts.pop('oil pipe')
    x,f,h = .790, q['f'][0]+.005, 1.2425
    path = [(q['x'][0],f,base[2]),(x,f,base[2]),(x,f,h),(x,q['f'][1],h)]
    p.sweep(q['mat'],kit.fillet(path,.012,3),.005,12)
    q = parts.pop('pipe clips')
    for y in (q['f'][0]+.006,mid(q['f']),q['f'][1]-.006):
        p.span(q['mat'],(q['x'][0],y-.006,q['h'][0]),(q['x'][1],y+.006,q['h'][1]))
    q = parts.pop('reel cheeks')
    a,b = q['f']
    l,r = q['h']
    for u in (q['x'][0],q['x'][1]-.007):
        p.prism(q['mat'],[(r,a),(r,b),(l+.009,b),(l,b-.009),(l,b-.026),(r-.03,a)],'x',u,u+.007,.002)
    q = parts.pop('reel axle')
    p.rod(q['mat'],*((u,mid(q['f']),mid(q['h'])) for u in q['x']),.008,12)


def nose(p, parts):
    q = parts.pop('nose')
    (x,f,h),(u,g,k) = bounds(q)
    p.prism(q['mat'],[(h,f),(k,f),(k,g-.024),(k-.016,g),(h+.016,g),(h,g-.024)],'x',x,u,.004)
    for a in (x+.014,u-.014):
        for b in (h+.014,k-.014):
            p.bolt((a,f,b),BACK,.009,.008)
    q = parts.pop("ram's pin")
    p.lathe(q['mat'],(mid(q['x']),mid(q['f']),0),UP,[(q['h'][0],.013),(q['h'][1]-.002,.013),(q['h'][1],.011)],12)
    for name in ('upper rollers','lower rollers'):
        q = parts.pop(name)
        a,b = q['x']
        f,h = mid(q['f']),mid(q['h'])
        p.rod('steel',(a+.005,f,h),(b-.005,f,h),.006,12)
        for x in (a,b-.015):
            p.lathe(q['mat'],(x,f,h),X,[(0,.012),(.001,.013),(.014,.013),(.015,.012)])
    if 'tube gland' in parts:
        gland(p,parts.pop('tube gland'),.013,.0068)


def gland(p,q,r,hole):
    a,b = q['h']
    p.ring_solid(q['mat'],(mid(q['x']),mid(q['f']),0),UP,
                 [(a,r-.001),(a+.002,r),(b-.002,r),(b,r-.001)],hole)


def carrier(p,parts):
    q = parts.pop('key')
    p.prism(q['mat'],[(-.130,-.2975),(-.070,-.2975),(-.060,-.277),(-.140,-.277)],'x',*q['x'],.001)
    gland(p,parts.pop("pin's guide"),.0142,.0082)
    # Bridge the viewing gap ahead of the two cheeks.
    p.span("yellow",(.745,-.2695,.052),(.775,-.260,.0798),.001)
    nipple(p,parts['outer wall, high']['x'][1],-.321,-.030)
    if 'oil tube' in parts:
        q = parts.pop('oil tube')
        p.rod(q['mat'],*((mid(q['x']),mid(q['f']),z) for z in q['h']),.006,16)
        q = parts['valve block']
        for y in (q['f'][0]+.028,q['f'][1]-.028):
            p.bolt((mid(q['x']),y,q['h'][0]),(0,0,-1),.014,.009)
        q = parts['wheel arm']
        for x in q['x']:
            p.box(q['mat'],(x,mid(q['f']),mid(q['h'])),(.006,.254,.039),.002)


def cheek(p,q,aft):
    (x,f,h),(u,g,k) = bounds(q)
    def rim(y, inset, radius, start=x):
        points = []
        for j,(a,b) in enumerate(((u-inset,k-inset),(start+inset,k-inset),
                                  (start+inset,h+inset),(u-inset,h+inset))):
            for i in range(3):
                t = tau*(2*j+i)/8
                points.append((a+radius*(cos(t)-(1 if j in (0,3) else -1)), y,
                               b+radius*(sin(t)-(1 if j<2 else -1))))
        return points

    rings = [rim(f,.003,.001),rim(f+.003,0,.004),rim(g-.003,0,.004),rim(g,.003,.001)]
    if aft:
        # Leave full stock under the lining on the exposed face.
        rings[:0] = [rim(f+.003,.019,.012),rim(f,.016,.015)]
    start = .611 if aft else x
    rings.extend([rim(g,.016,.015,start),rim(g-.003,.019,.012,start)])
    p.loft(rings,q['mat'])


def fastened(p,q,axis,sign,spacing):
    """Cut two countersinks and model the seated heads as part of the surface."""
    import bmesh
    from mathutils import Vector
    bm = p.bm
    lo,hi = bounds(q)
    p.span(q['mat'],lo,hi,.002)
    centre = (Vector(lo)+Vector(hi))/2
    centre[axis] = (lo if sign<0 else hi)[axis]
    def transform(v):
        return Vector(kit.xyz(p.stack[-1] @ v))
    face = min(bm.faces,key=lambda f:(f.calc_center_median()-transform(centre)).length)
    edges = list(face.edges)
    bm.faces.remove(face)
    if 'steel' not in p.slots:
        p.slots.append('steel')
    steel = p.slots.index('steel')
    plate = p.slots.index(q['mat'])
    for shift in (-spacing,spacing):
        def ring(radius,depth,count):
            verts = []
            for i in range(count):
                v = centre.copy()
                v[axis] -= sign*depth
                v[(axis+1)%3] += radius*cos(tau*i/count)
                v[(axis+2)%3] += radius*sin(tau*i/count)
                v[1 if axis==2 else 2] += shift
                verts.append(bm.verts.new(transform(v)))
            return verts

        mouth = ring(.009,0,12)
        head = ring(.0075,.0015,12)
        socket = ring(.004,.0015,6)
        tip = ring(0,.006,1)[0]
        for i in range(12):
            bm.faces.new((mouth[i-1],mouth[i],head[i],head[i-1])).material_index = plate
            edges.append(bm.edges.get((mouth[i-1],mouth[i])))
        for i in range(6):
            for vs in ((head[2*i-2],head[2*i-1],socket[i-1]),
                       (head[2*i-1],head[2*i],socket[i],socket[i-1]),
                       (socket[i-1],socket[i],tip)):
                bm.faces.new(vs).material_index = steel
    for item in bmesh.ops.triangle_fill(bm,edges=edges,use_beauty=True)['geom']:
        if isinstance(item,bmesh.types.BMFace):
            item.material_index = plate


def shoe(p,parts):
    fastened(p,parts.pop('sole lining'),2,1,.153)
    q = parts.pop('lower slide bar')
    p.prism(q['mat'],[(-.250,-.295),(-.1322,-.295),(-.1422,-.2745),(-.250,-.2745)],'x',*q['x'],.002)
    q = parts.pop('upper slide bar')
    a,b = q['x']
    for l,r,t in [(a,.580,.012),(.580,.600,-.012),(.600,.750,.012),(.750,.770,-.012),(.770,b,.012)]:
        p.prism(q['mat'],[(-.0678,-.295),(-.0578,-.2745),(t,-.2745),(t,-.295)],'x',l,r,.001)
    for side,sign in [('front',1),('aft',-1)]:
        q = parts.pop(side+' gussets')
        a,b = sorted(q['f'],key=abs)
        l,r = q['h']
        for x in (q['x'][0],q['x'][1]-.010):
            p.prism(q['mat'],[(l,b),(r,b),(l,a)],'x',x,x+.010,.001)
        q = parts.pop(side+' cheek')
        cheek(p,q,sign<0)
        fastened(p,parts.pop(side+' lining'),1,-sign,.084)
        fastened(p,parts.pop(side+' lip'),0,1,.019)
        # Weld crowns tucked into the bevels at the sole joint.
        for x in (.5475,.6195):
            p.prism('steel',[(x,-.266),(x+.0024,-.263),(x,-.260),(x-.0024,-.263)],
                    'y',min(q['f'])+.003,max(q['f'])-.003)
        for x in (.553,.597):
            for edge in (x+.001,x+.009):
                p.prism('yellow',[(edge-.001,-.251),(edge+.001,-.251),(edge,-.248)],
                        'y',*sorted((sign*.201,sign*.247)))
                p.prism('yellow',[(edge-.001,sign*.251),(edge+.001,sign*.251),(edge,sign*.248)],
                        'z',-.245,-.201)
    # Keep the slide welds inside the side bevels and clear of the guide.
    for x in (.547,.798):
        for lo,hi in ((-.244,-.157),(-.049,.006)):
            p.prism('yellow',[(x-.0019,-.275),(x,-.277),(x+.0019,-.275),(x,-.273)],
                    'z',lo,hi)
    parts.pop("pull stem")
    parts.pop("pull bar")
    p.rod("steel",(.5865,.29,-.286),(.5865,.38,-.286),.011,12)
    p.lathe("rubber",(.5865,.38,-.286),X,[(-.045,.012),(-.042,.015),(.042,.015),(.045,.012)],12)


def reel(p,parts):
    q = parts.pop('flanges')
    for x in q['x']:
        s = 1 if x>0 else -1
        p.ring_solid(q['mat'],O,(s,0,0),[(.015,.069),(.016,.070),(abs(x)-.002,.070),(abs(x),.068)],.0095,16)
    for i in range(SPEC['bolts']["reel's bolts"]['count']):
        t = tau*i/5
        p.bolt((q['x'][1],.046*cos(t),.046*sin(t)),X,.006,.003)
    q = parts.pop('wound hose')
    a,b = q['x']
    p.ring_solid(q['mat'],O,X,[(a+(b-a)*i/6,.053 if i%2 else .050) for i in range(7)],.0095,16)


def build(left):
    nodes = {}
    for name,info in SPEC['nodes'].items():
        if left and info.get('right'):
            continue
        kwargs = dict(at=at(*info['at']),parent=nodes.get(info['parent']))
        if info.get('empty'):
            if name not in ('Hand','Pull'):
                kwargs['m'] = kit.rot((0,1,0),-90 if left else 90)
            nodes[name] = kit.obj(name,**kwargs)
            continue
        p = kit.Part()
        parts = {k:v for k,v in SPEC['pieces'][name].items() if not (left and v.get('right'))}
        with p.frame(MAST):
            if name == 'Stage1':
                sleeve(p,parts,True)
                parts.pop("hose clip")
                p.ring_solid("graphite",(.77,0,-.103),(0,1,0),[(-.007,.014),(.001,.014)],.010,12)
                p.span("graphite",(.76,-.007,-.091),(.78,.001,-.063),.001)
            elif name == 'Pin':
                q = parts.pop('pin')
                p.lathe(q['mat'],O,UP,[(0,.003),(.002,.006),(.005,.0075),(q['h'][1],.0075)],12)
                band = parts.pop('band')
                p.lathe('red',O,UP,[(h,.013) for h in band['h']],16)
                q = parts.pop('knob')
                a,b = q['h']
                # Keep the full 34 mm grip clear of the carrier web behind the pin.
                p.lathe(q['mat'],(0,mid(q['f']),0),UP,[(a,.016),(a+.001,.017),(b-.002,.017),(b,.015)],16)
            elif name == 'Spring':
                q = parts.pop('spring')
                # Keep the outside of the wire just above the floor at full stretch.
                floor = SPEC['pieces']['Carrier']['floor']['h'][1]
                end = floor + SPEC['nodes']['Carrier']['at'][2] - info['at'][2] + .0001 + .0014
                rings = []
                for i in range(73):
                    t = tau*i/9
                    rings.append([((.009+r)*cos(t),(.009+r)*sin(t),i*end/72+h)
                                  for r,h in ((.0014,0),(0,.0014),(-.0014,0),(0,-.0014))])
                p.loft(rings,q['mat'],smooth=True)
            elif name == 'Hose':
                q = parts.pop('hose')
                p.rod(q['mat'],O,(0,q['f'][1],0),.008,12)
            else:
                dict(Hold=fixed,Stage2=nose,Carrier=carrier,Shoe=shoe,Reel=reel)[name](p,parts)
            for key in parts:
                box(p,name,key,.001 if 'stop' in key else .003)
        nodes[name] = kit.obj(name,p,**kwargs)
def export_holds():
    for name, left in (("elbow_hold_r", False), ("elbow_hold_l", True)):
        kit.reset(); build(left)
        if left:
            for o in bpy.data.objects:
                o.location.x *= -1
                if o.type == "MESH":
                    for v in o.data.vertices: v.co.x *= -1
                    o.data.flip_normals()
        kit.export(name)


def sheet():
    from mathutils import Vector
    import numpy as np
    work = HERE/'work'/'hold'
    work.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    def load(path):
        bpy.ops.import_scene.gltf(filepath=str(path))
        return {o.name.split('.')[0]:o for o in bpy.context.selected_objects}

    load(kit.OUT/'mast_tower.glb')
    holds = []
    for side in 'rl':
        group = load(kit.OUT/f'elbow_hold_{side}.glb')
        holds.append(group)
        for key,asset in [('Wheel','hand_wheel'),('Lamp','wall_lamp')]:
            mount = group.get('Mount_'+key)
            if mount:
                for o in load(HERE.parents[1]/'rig-kit'/'output'/(asset+'.glb')).values():
                    if not o.parent:
                        o.parent = mount
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002))
    floor = bpy.data.materials.new('grey')
    floor.diffuse_color = (.24,.26,.29,1)
    bpy.context.object.data.materials.append(floor)
    scene.world = bpy.data.worlds.new('Sky')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value = (.52,.60,.73,1)
    bpy.ops.object.light_add(type='SUN',location=(4,2,6))
    sun = bpy.context.object
    sun.data.energy = 3.2
    sun.data.angle = .22
    sun.rotation_euler = Vector((-4,-2,-6)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.clip_start = .005
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    pixels = np.ones((1200,1800,4),dtype=np.float32)

    def view(i,eye,target,lens):
        cam.location = eye
        cam.rotation_euler = (Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens = lens
        scene.render.filepath = str(work/f'{i}.png')
        bpy.ops.render.render(write_still=True)
        tile = bpy.data.images.load(scene.render.filepath)
        tile.colorspace_settings.name = 'Non-Color'
        row,col = divmod(i-1,3)
        y,x = (1-row)*600,col*600
        pixels[y:y+600,x:x+600] = np.array(tile.pixels[:]).reshape(600,600,4)

    view(1,(2.05,2.8,1.60),(0,-1.17,1.37),51)
    for g in holds:
        for node in ('Stage1','Stage2'):
            g[node].location.y += SPEC['travel'][node]
        g['Shoe'].location.x = 0
        g['Reel'].rotation_euler.x = -1.3996/.062
        g['Hose'].scale.y = 10.4
    view(2,(1.55,.36,1.60),(.72,.50,1.31),30)
    holds[0]['Shoe'].location.x = SPEC['travel']['Shoe']
    view(3,(1.80,1.18,1.76),(.81,.53,1.32),44)
    def cutaway(obj, hidden, *camera):
        import bmesh
        original = obj.data
        obj.data = original.copy()
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        visited = set()
        remove = []
        for v in bm.verts:
            if v in visited:
                continue
            island = {v}
            stack = [v]
            while stack:
                cur = stack.pop()
                for e in cur.link_edges:
                    w = e.other_vert(cur)
                    if w not in island:
                        stack.append(w)
                        island.add(w)
            visited.update(island)
            if hidden(island):
                remove.extend(island)
        bmesh.ops.delete(bm,geom=remove,context='VERTS')
        bm.to_mesh(obj.data)
        bm.free()
        view(*camera)
        obj.data = original

    # Open the channel on the display copy to show the rollers and spring.
    def wall(island):
        return (min(w.co.x for w in island) > .778 and
                min(w.co.y for w in island) > -.346 and max(w.co.y for w in island) < -.305)

    cutaway(holds[0]['Carrier'],wall,4,(1.46,.055,1.31),(.77,.236,1.33),50)

    # The ribs and oil line obscure the lower bolts from the outside.
    def obstructions(island):
        if min(w.co.z for w in island) < 1.19 and all(.712 <= w.co.x <= .761 for w in island):
            return True
        return (min(w.co.x for w in island) > .75 and
                min(w.co.z for w in island) < 1.245 and max(w.co.z for w in island) < 1.31)

    cutaway(holds[0]['Hold'],obstructions,5,(2.0,-1.0,1.7),(.753,-1.87,1.30),48)
    view(6,(-.02,1.34,1.77),(-.65,.55,1.30),48)
    out = bpy.data.images.new('Sheet',width=1800,height=1200)
    out.pixels.foreach_set(pixels.ravel())
    out.file_format = 'JPEG'
    out.filepath_raw = str(work/'sheet.jpg')
    out.save()


if sys.argv[-1] == 'sheet':
    sheet()
else:
    export_holds()
