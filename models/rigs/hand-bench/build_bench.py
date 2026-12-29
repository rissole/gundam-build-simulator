"""Hand assembly portal. Shop dimensions below are in millimetres."""
import json
import sys
from contextlib import contextmanager
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, sin, pi, sqrt, tau
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(s)
s.loader.exec_module(kit)
kit.OUT = HERE/"output"
SPEC = json.loads((HERE/"spec.json").read_text())
MAST = kit.rot((1, 0, 0), -90)
S,D,T,B,G,R,Y = "slate deep_slate steel bronze graphite rubber yellow".split()
X,A,Z = (1,0,0),(0,1,0),(0,0,1)
DOWN = (0,0,-1)
objects = {}


def at(x,y,z):
    return (x,z,-y)


class Part(kit.Part):
    def mesh(self,name):
        mesh = super().mesh(name)
        # Check winding separately for every shell, including the annular parts.
        bm = bmesh.new()
        bm.from_mesh(mesh)
        remaining = set(bm.faces)
        while remaining:
            faces = [remaining.pop()]
            for f in faces:
                for edge in f.edges:
                    for other in edge.link_faces:
                        if other in remaining:
                            remaining.remove(other)
                            faces.append(other)
            origin = faces[0].verts[0].co
            if sum((f.calc_center_median()-origin).dot(f.normal)*f.calc_area()
                   for f in faces) < 0:
                bmesh.ops.reverse_faces(bm,faces=faces)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        return mesh


@contextmanager
def node(name):
    global p, box, rod, cut, ring, turn, bolt
    data = model["nodes"][name]
    pos = Vector(data["at"])
    parent = data["parent"]
    p = Part()
    box, rod, cut = p.span, p.rod, p.prism
    ring, turn, bolt = p.ring_solid, p.lathe, lambda *args: p.hexa(T,*args)
    yield
    p.bm.transform(Matrix.Translation(-pos) @ MAST @ Matrix.Scale(.001,4))
    offset = pos - Vector(model["nodes"][parent]["at"]) if parent else pos
    objects[name] = kit.obj(name,p,at=at(*offset),parent=objects.get(parent))


def mirror(sign):
    return p.frame(Matrix.Diagonal((sign,1,1,1)))


def rounded(x0,y0,x1,y1,r,front=True,back=True,n=4):
    pts = []
    for i,(x,y) in enumerate([(x1,y1),(x0,y1),(x0,y0),(x1,y0)]):
        if back if i<2 else front:
            for j in range(n+1):
                a = (i+j/n)*pi/2
                pts.append((x+r*(cos(a)+(1 if i in (1,2) else -1)),
                            y+r*(sin(a)+(1 if i>=2 else -1))))
        else:
            pts.append((x,y))
    return pts


def bored(m,x,h,y,z,w,r,n=16,vertical=False):
    # Square boss with a circular through hole
    def loop(d,outer):
        pts = []
        for i in range(n):
            a = tau*i/n
            c,b = cos(a),sin(a)
            k = w/max(abs(c),abs(b)) if outer else r
            if outer and x==690 and i%4==2:
                k -= 3
            pts.append((z+k*b,y+k*c,d) if vertical else (d,y+k*c,z+k*b))
        return pts
    p.loft([loop(x,1),loop(h,1),loop(h,0),loop(x,0)],m,closed=True)


def screw(x,y,z,r):
    # Flush socket head, recessed drive
    def loop(d,a):
        return [(x+a*cos(tau*i/12),y+a*sin(tau*i/12),d) for i in range(12)]
    p.loft([loop(z-2,r-1),loop(z,r),loop(z-.9,r*.42)],T)


def mat():
    with node("Mat"):
        cut(R,rounded(-250,-300,250,300,30,n=6),'z',0,13,4)
        for y in range(-252,253,36):
            cut(R,rounded(-228,y-4,228,y+4,4,n=2),'z',12,15,.9)


def covers():
    for name,data in model["nodes"].items():
        a,b = [Vector(t)*1000 for t in data["rooms"][0]]
        with node(name):
            box(T,a,(b.x,b.y,364),2)
            u,v = (5,5) if name=='Cover_Near' else (2,3)
            for i in range(u+1):
                for j in range(v+1):
                    if i in (0,u) or j in (0,v):
                        screw(a.x+12+(b.x-a.x-24)*i/u,a.y+12+(b.y-a.y-24)*j/v,365,8)


def rails():
    travel = SPEC["away"]*1000
    end = 5050+travel
    with node("Rails"):
        for side in (1,-1):
            with mirror(side):
                count = round((end-3000)/300)
                for i in range(3):
                    a,b = 3000+(end-3000)*i/3,3000+(end-3000)*(i+1)/3
                    box(T,(775,a,-30),(835,b,-17),1)
                    for x in (775,812):
                        box(T,(x,a,-18),(x+23,b,1.5),1)
                for a,b in [(3000,3080),(end-40,end)]:
                    box(T,(797,a,-18),(813,b,1.5),.8)
                for i in range(count):
                    for x in (786,824):
                        screw(x,3000+(i+.5)*(end-3000)/count,1.5,7)
        for y in (4850,4850+travel):
            bored(T,-12,.5,y,0,60,27,24,True)
            ring(T,(0,y,-52),Z,[(0,26),(48,26),(50,29),(53.5,29)],19,24)
            rod(T,(0,y,-58),(0,y,-48),25,24)
            for x in (-44,44):
                for j in (-44,44):
                    screw(x,y+j,1.5,8)


def channel():
    for z in (2630,2742):
        box(S,(765,2980,z),(845,5120,z+8),1.5)
    start = 2980
    for y in (3303.6,4330):
        box(S,(837,start,2638),(845,y-22,2742))
        for a,b in [(2638,2667),(2711,2742)]:
            box(S,(837,y-22,a),(845,y+22,b))
        bored(S,837,845,y,2689,22,16)
        ring(B,(835,y,2689),X,[(0,16.5),(10,16.5),(10,20),(13,20)],11.5)
        start = y+22
    box(S,(837,start,2638),(845,5120,2742))
    for a,b in [(3090,3128),(4505,4550)]:
        box(R,(766,a,2638),(837,b,2742),5)


def frame():
    box(S,(765,2960,245),(845,5120,365),5)
    box(S,(765,5020,365),(845,5120,2630),5)
    box(S,(765,2980,365),(845,3045,2630),4)
    for a,b in [(765,798),(812,845)]:
        box(S,(a,3041,365),(b,3080,2630),3)
    for a,b in [(365,500),(2440,2630)]:
        box(S,(795,3042,a),(815,3079,b),1)
    turn(T,(845,3030,2520),X,[(0,30),(2,30),(3,28)],20)
    bolt((848,3030,2520),X,16,7,1)
    channel()
    for y,d in [(3080,1),(5020,-1)]:
        for x in (775,827):
            for z,l,h in [(365,175,60),(2618,135,-138)]:
                cut(D,[(z,y),(z,y+l*d),(z+h*.19,y+l*d),(z+h,y+14*d),(z+h,y)],'x',x,x+8,1.5)
                wx = x + (6 if x==775 else 2)
                rod(S,(wx,y+4*d,z+(5 if h>0 else -5)),
                    (wx,y+(l-4)*d,z+(5 if h>0 else -5)),5,12)
        lo,hi=sorted((y,y+150*d))
        box(D,(765,lo,2618),(845,hi,2630),2)
        for x in (793,817):
            for t in (23,122):
                bolt((x,y+t*d,2618),DOWN,10.5,10,1)
    # External fillets at the sill and head of each upright.
    for y,z,d in [(5070,365,1),(5070,2630,-1),(3030,2630,-1)]:
        cut(S,[(842,z),(845,z+8*d),(850,z),(845,z-4*d)],'y',y-43,y+43,1)
    for y in (3040,4850):
        box(D,(752,y-70,245),(765,y+70,325),3)
        for t in (-53,53):
            for z in (261,309):
                bolt((752,y+t,z),(-1,0,0),10,7,1)
    for a,b in [(3076,3088),(4802,4814)]:
        box(D,(415,a,235),(475,b,325),2)
    box(S,(415,3088,235),(475,4802,325),4)
    for y in (3089,4801):
        rod(S,(472,y,242),(472,y,318),3,12)
    for x in (440,740):
        box(D,(x,3280,335),(x+25,3760,353),2)


def table():
    # Front casting, recessed seat and underside webs
    for a,b,front in [(3000,3080,True),(3920,4000,False)]:
        c,d = (3000,3055) if front else (3945,4000)
        cut(D,rounded(-440,a,440,b,24,front,not front),'z',337,353,2)
        cut(D,rounded(-440,c,440,d,24,front,not front),'z',351,362,1)
        cut(T,rounded(-438,c+2,438,d-2,22,front,not front),'z',362,365,.8)
        for x in range(-360,361,120):
            box(D,(x-5,a+5,325),(x+5,b-5,338),1)
    for sign in (-1,1):
        with mirror(sign):
            box(D,(400,3080,337),(440,3920,353),1)
            box(D,(425,3055,351),(440,3945,362),1)
            box(T,(427,3057,362),(438,3943,365),.8)
            box(D,(422,3030,325),(437,3970,338),2)
    cut(D,rounded(-440,4050,440,5100,26),'z',333,341,1.5)
    for y in (4080,4200,4320,4440,4560,4680,4800,4850,4980,5070):
        box(D,(-435,y-7,325),(435,y+7,334),1)
    for x in (-430,-210,0,210,430):
        box(D,(x-6,4070,325),(x+6,5080,334),1)
    slots(-440,440,4050,5100,[4262,4960,5040],True)
    for sign in (-1,1):
        with mirror(sign):
            for a,b,grooves in [(4230,4350,[4262]),(4910,5090,[4960,5040])]:
                box(D,(440,a,325),(765,b,341),2)
                slots(440,765,a,b,grooves,False)
                for x in (462,743):
                    for y in ([4294,4328] if a==4230 else [4928,5072]):
                        bolt((x,y,363),Z,11,2,2)


def slots(x,h,a,b,grooves,cast):
    start = a
    for end in grooves+[b+12]:
        stop=end-12
        front,back = cast and start==a,cast and stop==b
        if front or back:
            cut(D,rounded(x,start,h,stop,26,front,back),'z',341,362,1)
            cut(T,rounded(x+2,start+2, h-2,stop-2,24,front,back),'z',362,365,.6)
        else:
            box(D,(x,start,341),(h,stop,362),1)
            box(T,(x+2,start+2,362),(h-2,stop-2,365 if cast else 363),.4)
        start=end+12
    for y in grooves:
        for j in (-1,1):
            l,u=sorted((y+7*j,y+16*j))
            box(T,(x,l,353),(h,u,365),.6)


def fork(y):
    back = y==4950
    outline = [(245,y-50),(95,y-50),(60,y-23),(60,y+23),(90,y+50)]
    if back:
        outline += [(150,5090),(245,5090)]
        rod(T,(769,5070,190),(845,5070,190),8,16)
    else:
        outline += [(245,y+50)]
    for x in (767,833):
        cut(D,outline,'x',x,x+10,2)
        rod(D,(x+5,y-40,240),(x+5,y+40,240),5,12)
    rod(T,(769,y,100),(853,y,100),12,16)
    turn(T,(842,y,100),X,[(0,25),(4,25),(5,23)],16)
    bolt((847,y,100),X,17,5,1)
    rod(G,(851,y-20,101),(851,y+20,101),1.6,12)
    rod(G,(851,y-20,101),(851,y-23,108),1.5,12)


def wheel(y):
    ring(T,(785,y,100),X,[(0,95),(2,98),(15,98),(15,113),(25,113),
                            (25,98),(38,98),(40,95)],76,24)
    ring(T,(786,y,100),X,[(0,32),(38,32)],20,16)
    ring(B,(785,y,100),X,[(0,21),(40,21)],13,16)
    for i in range(6):
        c,s = cos(tau*i/6),sin(tau*i/6)
        cut(T,[(100+u*s+v*c,y+u*c-v*s) for u,v in
               [(24,-14),(67,-9),(79,-16),(79,16),(67,9),(24,14)]],'x',794,816,2)


def brake():
    ring(D,(781,5070,190),X,[(0,15),(48,15)],8.5)
    cut(D,[(182,5058),(150,5057),(132,5062),(87,5066),(79,5076),(174,5083),
           (189,5080)],'x',784,826,2)
    for x in (781,813):
        arc = [(z,4950+sqrt(99**2-(z-100)**2)) for z in (72,82,91,100,110,120,130,139,145)]
        cut(R,arc+[(145,5066),(72,5071)],'x',x,x+16)
    box(R,(796,5065,72),(814,5073,145),1)


def push():
    box(D,(770,5120,960),(840,5126,1080),2)
    for x in (783,827):
        for z in (976,1064):
            bolt((x,5126,z),A,10,6,1)
    box(Y,(790,5126,1000),(817,5280,1040),4)
    rod(T,(768,5180,1020),(790,5180,1020),10,16)
    turn(Y,(500,5280,1020),X,[(0,20),(289,20),(291,21),(314,21),(316,18)],16)
    turn(T,(815,5280,1020),X,[(0,17),(3,17),(5,15)],16)
    rod(Y,(199,5280,1020),(501,5280,1020),18,12)
    turn(R,(200,5280,1020),X,[(0,19),(2,20.5),(298,20.5),(300,19)],16)


def cable(points):
    p.sweep(R,[Vector(q) for q in points],4,12)


def cables():
    # Split the runs at room boundaries, with swaged ends and saddle clips.
    cable([(-771,5180,1020),(-761,5180,1020),(-753,5172,1020),
           (-753,5115,1020),(-753,5100,1005),(-753,5100,990)])
    rod(T,(-774,5180,1020),(-760,5180,1020),7,12)
    cable([(-753,5100,1000),(-753,5100,285)])
    for z in (901,601,301):
        box(D,(-766,5092,z-8),(-747,5108,z+8),2)
        bolt((-747,5100,z),X,5,4,1)
    cable([(-753,5100,288),(-753,5090,276),(-753,4896,276)])
    cable([(-753,4896,276),(753,4896,276)])
    for x in range(-600,601,300):
        box(D,(x-8,4886,268),(x+8,4903,284),2)
        bolt((x,4903,276),A,5,4,1)
    cable([(-36,4896,276),(-36,4896,215)])
    cable([(-36,4896,218),(-36,4884,206),(-36,4850,206),(-24,4850,206)])
    rod(T,(-42,4850,206),(-24,4850,206),7,12)
    for sign in (-1,1):
        with mirror(sign):
            cable([(753,4896,276),(753,5057,276),(753,5070,263),(753,5070,214),(769,5070,209)])
            rod(T,(751,5070,209),(770,5070,209),7,12)
            box(D,(744,4887,267),(765,4906,285),2)


def bench():
    with node("Bench"):
        table()
        for y in (3040,4850):
            box(S,(-752,y-36,235),(752,y+36,325),4)
        for sign in (-1,1):
            with mirror(sign):
                frame()
                fork(3140)
                fork(4950)
                push()
        rod(Y,(-200,5280,1020),(200,5280,1020),20,16)
        ring(D,(0,4850,70),Z,[(0,24),(4,28),(21,28),(23,25),(135,25),(152,30)],16,20)
        bored(D,220,232,4850,0,30,16,16,True)
        box(D,(-30,4820,232),(30,4880,235))
        for x in (-21,21):
            for y in (4829,4871):
                bolt((x,y,220),DOWN,8,7,1)
        cables()
    with node("Latch"):
        turn(T,(0,4850,-40),Z,[(0,9),(12,15),(220,15)],20)
    with node("Bail"):
        rod(G,(-787,5252.1,944.9),(787,5252.1,944.9),8,16)
        for sign in (-1,1):
            with mirror(sign):
                ring(G,(771,5180,1020),X,[(0,14),(16,14)],10.5)
                cut(G,[(1008,5175),(938,5249),(947,5258),(1026,5192)],'x',771,787,1)
    with node("Bridge"):
        bridge()
    for sign,label in [(1,"R"),(-1,"L")]:
        with node("Brake_"+label), mirror(sign):
            brake()
        with node("Track_Pin_"+label), mirror(sign):
            rod(T,(700,4330,2689),(850,4330,2689),10,16)
        with node("Trigger_"+label), mirror(sign):
            ring(G,(939,4940,1800),X,[(0,11),(17,11)],6.5)
            cut(G,[(1793,4934),(1501,4980),(1504,4994),(1795,4948)],'x',939,956,2)
        for end,y,t in [('F',3140,4210),('B',4950,4450)]:
            with node("Wheel_"+end+label), mirror(sign):
                wheel(y)
            with node("Roller_"+end+label), mirror(sign):
                turn(T,(745,t,2689),X,[(0,47),(3.5,50.5),(76.5,50.5),(80,47)],24)
                rod(T,(728,t,2689),(750,t,2689),15,16)
    for name,(parent,pos,_) in model["empties"].items():
        kit.obj(name,at=at(*(Vector(pos)-Vector(model["nodes"][parent]["at"]))),parent=objects[parent])


def bridge():
    box(Y,(-721,4304,2520),(721,4356,2630),2)
    for side in (-1,1):
        def faces(a,b):
            return sorted([4330+side*a,4330+side*b])
        for z,h in [(2520,2565),(2585,2630)]:
            a,b=faces(24,45)
            box(Y,(-450,a,z),(450,b,h),2)
        for z,h in [(2563,2569),(2581,2587)]:
            a,b=faces(36,45)
            box(T,(-450,a,z),(450,b,h),.6)
        a,b=faces(25,28)
        box(T,(-450,a,2563),(450,b,2587))
        with mirror(side):
            for a,b in [(4285,4305),(4355,4375)]:
                box(Y,(450,a,2520),(721,b,2630),2)
            box(Y,(721,4285,2520),(733,4375,2630),2)
            truck()
            handle()


def truck():
    box(Y,(733,4160,2520),(740,4500,2663),2)
    box(Y,(733,4160,2715),(740,4500,2735),1)
    start=4160
    for y,r in [(4210,16),(4330,11.5),(4450,16)]:
        box(Y,(733,start,2663),(740,y-26,2715))
        bored(Y,733,740,y,2689,26,20)
        ring(B,(732 if y==4330 else 733,y,2689),X,[(0,21),(8,21)],r)
        start=y+26
    box(Y,(733,start,2663),(740,4500,2715))
    for y in (4298,4362):
        for z in (2535,2615):
            bolt((740,y,z),X,10,5,1)
    box(Y,(690,4300,2630),(733,4360,2659),3)
    bored(Y,690,733,4330,2689,30,11.5)
    box(Y,(690,4300,2719),(733,4360,2735),3)


def handle():
    box(Y,(740,4307.5,2540),(925,4352.5,2610),4)
    box(Y,(925,4307.5,2540),(970,4924,2610),4)
    cut(Y,[(872,4352),(926,4352),(926,4411),(915,4411),(872,4364)],'z',2547,2557,2)
    turn(Y,(947.5,4900,1450),Z,[(0,17),(3,20),(30,20),(30,18),
                               (310,18),(310,20),(1092,20)],16)
    turn(R,(947.5,4900,1480),Z,[(0,18.5),(2,20.5),(278,20.5),(280,18.5)],16)
    for x in (927,958):
        cut(Y,[(1785,4900),(1785,4940),(1793,4954),(1807,4954),
               (1815,4940),(1815,4900)],'x',x,x+10,2)
    rod(T,(925,4940,1800),(970,4940,1800),6,12)


MODELS = {"hand_bench":bench, "hand_bench_covers":covers,
          "hand_bench_rails":rails, "kneeling_mat":mat}


def build():
    global model
    names = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(MODELS)
    for name in names:
        model = SPEC[name]
        objects.clear()
        kit.reset()
        MODELS[name]()
        kit.export(name)


if __name__ == "__main__":
    build()


def sheet():
    # One composite render. Each scene uses the same meshes and lights.
    kit.reset()
    dst = HERE/"work"/"bench"
    dst.mkdir(parents=True,exist_ok=True)
    main = bpy.context.scene
    for name in MODELS:
        bpy.ops.import_scene.gltf(filepath=str(kit.OUT/(name+".glb")))
    bpy.data.objects["Rails"].location.z += .003
    bpy.data.objects["Mat"].location = (-.32,5.65,0)
    bpy.ops.mesh.primitive_plane_add(size=100)
    grey = bpy.data.materials.new("Floor")
    grey.diffuse_color = (.07,.078,.09,1)
    if grey.node_tree:
        grey.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=grey.diffuse_color
    bpy.context.object.data.materials.append(grey)
    bpy.ops.object.light_add(type='SUN', location=(4,6,8))
    sun=bpy.context.object
    sun.data.energy=3.5
    sun.data.angle=.25
    sun.rotation_euler=(.39,.48,-.45)
    sky=bpy.data.worlds.new("Soft sky")
    sky.color=(.46,.53,.64)
    if sky.node_tree:
        sky.node_tree.nodes.get("Background").inputs[0].default_value=(.46,.53,.64,1)
    views=[
        ((.9,6.6,1.65),(0,4.38,1.39),600,800,0,400,9.4),
        ((-3.4,1,2.15),(0,4.1,1.34),600,800,600,400,23),
        ((1.33,5.23,.235),(.805,4.99,.14),600,400,1200,800,39),
        ((-.41,6.13,1.32),(-.47,5.22,.94),600,400,1200,400,33),
        ((.546,3.93,2.728),(.747,4.274,2.641),600,400,0,0,32),
        ((1.66,5.19,1.78),(.947,4.94,1.64),600,400,600,0,42),
        ((-.25,5.215,2.17),(0,4.58,.35),600,400,1200,0,34)]
    def setup(sc,w,h):
        sc.world=sky
        sc.render.engine='CYCLES'
        sc.cycles.samples=3
        sc.cycles.use_denoising=True
        sc.cycles.max_bounces=3
        sc.render.resolution_x=w
        sc.render.resolution_y=h
        sc.render.resolution_percentage=100
        sc.render.film_transparent=False
    setup(main,1800,1200)
    if hasattr(main,"compositing_node_group"):
        tree=bpy.data.node_groups.new("Sheet","CompositorNodeTree")
        main.compositing_node_group=tree
        tree.interface.new_socket(name="Image",in_out='OUTPUT',socket_type='NodeSocketColor')
        output=tree.nodes.new("NodeGroupOutput")
    else:
        main.use_nodes=True
        tree=main.node_tree
        tree.nodes.clear()
        output=tree.nodes.new("CompositorNodeComposite")
    base=tree.nodes.new("CompositorNodeRLayers")
    bg=base.outputs["Image"]
    assets=list(main.objects)
    for i,(eye,target,w,h,x,y,lens) in enumerate(views):
        sc=bpy.data.scenes.new("Detail%d"%i)
        setup(sc,1800,1200)
        for ob in assets:
            sc.collection.objects.link(ob)
        cam=bpy.data.objects.new("Lens",bpy.data.cameras.new("Lens"))
        sc.collection.objects.link(cam)
        sc.camera=cam
        cam.location=eye
        cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        cam.data.clip_start=.01
        src=tree.nodes.new("CompositorNodeRLayers")
        src.scene=sc
        frame=src.outputs["Image"]
        if h==800:
            crop=tree.nodes.new("CompositorNodeCrop")
            tree.links.new(frame,crop.inputs[0])
            for key,val in zip(("X","Y","Width","Height","Alpha Crop"),(450,0,900,1200,True)):
                crop.inputs[key].default_value=val
            frame=crop.outputs[0]
        move=tree.nodes.new("CompositorNodeTransform")
        tree.links.new(frame,move.inputs[0])
        move.inputs["Scale"].default_value=h/1200
        move.inputs["X"].default_value=x+w/2-900
        move.inputs["Y"].default_value=y+h/2-600
        over=tree.nodes.new("CompositorNodeAlphaOver")
        tree.links.new(bg,over.inputs["Background"] if "Background" in over.inputs else over.inputs[1])
        tree.links.new(move.outputs[0],over.inputs["Foreground"] if "Foreground" in over.inputs else over.inputs[2])
        bg=over.outputs[0]
    tree.links.new(bg,output.inputs[0])
    main.camera=cam
    main.collection.objects.link(cam)
    main.cycles.samples=1
    main.render.filepath=str(dst/"sheet.jpg")
    main.render.image_settings.file_format='JPEG'
    main.render.image_settings.quality=95
    bpy.ops.render.render(write_still=True)
