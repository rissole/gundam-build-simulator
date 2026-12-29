"""Arm mast rack, load collar and four-start draw screw. Dimensions in metres."""
import json
import sys
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
from math import sin, cos, pi, tau, asin, sqrt
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(s)
s.loader.exec_module(kit)
kit.OUT = HERE/"output"
MAST = kit.rot((1, 0, 0), -90)
SPEC = json.loads((HERE/"hooks_spec.json").read_text())
HELD = SPEC["held"]
RACK = SPEC["models"]["mast_hooks"]
ROOM = {name: bounds for name, *bounds in RACK["room"]}
X, Z = (1,0,0), (0,0,1)
S, D, Y, G, B = "steel", "deep_slate", "yellow", "graphite", "slate"


def at(x,f,h):
    return (x,h,-f)


def plate(p, name, rows, side=1):
    x0, x1, a,b,c,d = ROOM[name]
    k = .019
    p.prism(B, [(c,a+k),(c+k,a),(d-k,a),(d,a+k),(d,b-k),(d-k,b),(c+k,b),(c,b-k)],
            'x', min(side*.70,side*.725), max(side*.70,side*.725), .003)
    for f,h in rows:
        axis = (side,0,0)
        p.rod(D,(side*.724,f,h),(side*.729,f,h),.018,12)
        p.bolt((side*.729,f,h),axis,.013,.012)


def rest(p, side):
    name = 'Rest_Collar_'+('R' if side>0 else 'L')
    x,f,h = RACK["nodes"][name]["at"]
    with p.frame(Matrix.Diagonal((side,1,1,1))):
        p.prism(B, [(.725,-1.50),(.755,-1.50),(.755,-1.25),(.79,-1.20),
                    (.862,-1.20),(.88,-1.18),(.88,-1.14),(.741,-1.14),(.725,-1.156)],
                'z',1.56,1.61,.003)
        p.prism(D,[(.75,-1.32),(.842,-1.195),(.75,-1.18)],'z',1.565,1.578,.002)
        p.lathe(D,(abs(x),f,h),Z,[(-.024,.05),(-.019,.06),(-.003,.06),(0,.057)],16)
        p.lathe(S,(abs(x),f,h),Z,[(-.003,.033),(.496,.033),(.50,.029)],16)


def fork(p, tool, room, radius, h, reach):
    x,f = HELD[tool]["axis"]
    a = radius+.002
    back = x-a-.014
    lo,hi = ROOM[room][-2:]
    p.prism(B,[(.723,lo+.003),(.760,lo+.003),(back+.004,h-.018),
               (back+.004,h+.018),(.76,hi-.004),(.723,hi-.004)],
            'y',f-.017,f+.017,.002)
    p.span(B,(.724,f-.026,lo+.002),(.739,f+.026,hi-.002),.002)
    # Folded strap and projecting sacrificial shoe, including the flared entry.
    for mat,g,t,w in [(S,a+.004,.008,.024),(Y,a,.005,.020)]:
        def edge(r):
            j = r*.58
            return [(x+reach,f-r-.005),(x+reach-.018,f-r),(x+j-r,f-r),
                    (x-r,f-r+j),(x-r,f+r-j),(x+j-r,f+r),
                    (x+reach-.018,f+r),(x+reach,f+r+.005)]
        # Tangents to the circular tool at 45 degrees.
        p.prism(mat,edge(g)+edge(g+t)[::-1],'z',h-w,h+w,.001)
    for sign in (-1,1):
        p.bolt((x-.004,f+sign*(a+.012),h),(0,sign,0),.006,.003)


def shelf(p):
    x,f = HELD["draw screw"]["axis"]
    _,end,rear,front,_,deck = ROOM["shelf and its ribs"]
    # Split the deck on the axis of the key clearance hole.
    for sign,edge in ((1,end),(-1,.91)):
        arc = [(x+sign*.020*cos(i*pi/20), f+.020*sin(i*pi/20)) for i in range(-10,11)]
        outline = arc+[(x,front),(edge-sign*.018,front),(edge,front-.018),
                       (edge,rear+.018),(edge-sign*.018,rear),(x,rear)]
        p.prism(B,outline,'z',deck-.020,deck)
    p.span(B,(end-.020,rear+.021,.23),(end,front-.021,.262),.002)
    # The edge turns down round both chamfered corners too.
    for y,sign in ((front,1),(rear,-1)):
        p.prism(B,[(end,y-sign*.018),(end-.018,y),(end-.040,y),(end-.020,y-sign*.024)],'z',.23,.262)
    for y in (-1.55,-1.785):
        p.prism(B,[(.724,.998),(.746,.998),(.946,.384),(.946,.257),
                   (.916,.257),(.916,.382),(.724,.964)],'y',y-.014,y+.014,.003)
        p.prism(B,[(.724,.994),(.790,.820),(.728,.937)],'y',y-.009,y+.009)
        p.prism(D,[(.94,.355),(.997,.279),(.94,.279)],'y',y-.008,y+.008)
        p.prism(B,[(.916,.262),(.937,.231),(1.18,.231),(1.18,.262)],'y',y-.008,y+.008)
    for tool,r,outer in [('tie bar',.082,.091),('turning bar',.032,.046)]:
        data = HELD[tool]
        x0,y0 = data['axis']
        h = data['stands']
        base = (x0,y0,h)
        if tool=='tie bar':
            p.ring_solid(G,base,Z,[(0,.083),(.032,.081),(.034,.079)],.043,24)
        if tool=='turning bar':
            p.lathe(D,base,Z,[(-.121,.057),(-.11,.057),(-.105,.036),
                              (-.034,.036),(-.021,.047),(-.016,.047)],20)
            for i in range(4):
                with p.frame(Matrix.Translation(base) @ kit.rot(Z,90*i)):
                    p.prism(B,[(.031,-.113),(.056,-.113),(.056,-.103),(.031,-.044)],
                            'y',-.006,.006,.0015)
        p.lathe(D,base,Z,[(-.020,outer-.003),(-.017,outer-.0015),(-.005,outer-.0015)],20)
        p.lathe(G,base,Z,[(-.007,r+.002),(0,r+.002)],24)
        p.ring_solid(S,base,Z,[(-.006,outer),(.027,outer),(.030,outer-.002)],r+.003,24)
        p.ring_solid(G,base,Z,[(-.002,r+.004),(.028,r+.004)],r,24)
    base = (x,f,HELD["draw screw"]["stands"])
    p.ring_solid(D,base,Z,[(-.05,.055),(-.042,.055),(-.033,.043),(-.011,.043),
                           (-.006,.038)],.020,20)
    p.ring_solid(G,base,Z,[(-.008,.036),(0,.036)],.020,20)


def hooks():
    p = kit.Part()
    with p.frame(MAST):
        plate(p,'lower plate',[(f,h) for f in (-1.746,-1.596,-1.455) for h in (1.012,1.137)])
        plate(p,'upper plate',[(f,h) for f in (-1.754,-1.614,-1.522) for h in (1.474,1.578)])
        plate(p,"left collar's plate",[(f,h) for f in (-1.746,-1.526) for h in (1.526,1.584)],-1)
        for side in (-1,1):
            rest(p,side)
        shelf(p)
        fork(p,'tie bar',"tie bar's fork",.080,1.48,.059)
        fork(p,'turning bar',"turning bar's fork",.030,1.04,.049)
        fork(p,'draw screw',"draw screw's fork",.030,1.48,.034)
    root = kit.obj("Hooks",p)
    for name,node in RACK["nodes"].items():
        if node.get("empty"):
            kwargs = dict(m=kit.rot((0,1,0),180)) if name.endswith('_L') else {}
            kit.obj(name,at=at(*node["at"]),parent=root,**kwargs)


def collar():
    p = kit.Part()
    with p.frame(MAST):
        # A C section with independently trimmed outer and bore arcs.
        def section(z,r,bore,slot=False,lip=.0345):
            def arc(rad):
                stop = pi-asin(min(1,lip/rad))
                if slot:
                    stop = min(stop,pi/2+asin(.019/rad))
                return [(rad*cos(i*stop/12),rad*sin(i*stop/12),z) for i in range(-12,13)]
            return arc(r)+arc(bore)[::-1]

        last = [section(0,.0455,.0345),section(.001,.046,.0345),
                section(.024,.046,.0345),section(.0241,.046,.036)]
        for z in (.12,.44):
            lo,hi = z-.011,z+.011
            p.loft(last+[section(lo,.046,.036)],Y)
            p.loft([section(h,.046,.036,True) for h in (lo,hi)],Y)
            last = [section(hi,.046,.036)]
            for sign in (-1,1):
                with p.frame(Matrix.Diagonal((1,sign,1,1))):
                    path = [(-.0225,.0265),(-.0225,.040),(-.019,.0435),(-.010,.0465),
                            (0,.0475),(.010,.0465),(.019,.0435),(.024,.0408),
                            (.0233,.0395),(.0184,.0421),(.0097,.045),(0,.046),
                            (-.0097,.045),(-.0182,.0422),(-.021,.0395),(-.021,.0265)]
                    p.prism(S,path,'z',z-.010,z+.010)
                    for angle in (.01,.37):
                        axis = (sin(angle),cos(angle),0)
                        p.lathe(S,(0,0,z),axis,[(.042,.004),(.048,.004),(.0496,.0026)],12)
        p.loft(last+[section(.542,.046,.036)],Y)
        p.loft([section(.540,.126,.0366,lip=.0365),section(.542,.128,.036),
                section(.551,.128,.036),section(.553,.128,.0366,lip=.0365)],Y)
        p.loft([section(.552,.127,.036),section(.554,.127,.036),
                section(.556,.125,.036)],S)
        for angle in (22.5,67.5,112.5):
            for side in (-1,1):
                with p.frame(kit.rot(Z,side*angle)):
                    rib(p,.044,.118,.006)
        for side in (-1,1):
            with p.frame(Matrix.Translation((0,side*.043,0)) @ kit.rot(Z,180)):
                rib(p,.001,.118,.007,False)
        for z in (.205,.345):
            before = len(p.bm.verts)
            p.lathe(S,(0,0,z),X,[(.041,.018),(.058,.018),(.060,.016),
                                  (.060,.010),(.105,.010)],16)
            p.bm.verts.ensure_lookup_table()
            for v in list(p.bm.verts)[before:]:
                v.co.z = max(.190,min(.360,v.co.z))
        profile = [(.20,.011),(.202,.013),(.216,.013),(.218,.0115)]
        for i in range(7):
            z = .22+i*.016
            profile.extend([(z,.0115),(z+.001,.013),(z+.010,.013),(z+.011,.0115)])
        profile.extend([(.334,.013),(.348,.013),(.35,.011)])
        p.lathe(G,(.105,0,0),Z,profile,12)
    root = kit.obj("Ram_Collar",p)
    kit.obj("Hand",at=at(*SPEC["models"]["ram_collar"]["nodes"]["Hand"]["at"]),parent=root)


def rib(p,start,end,w,radial=True):
    p.prism(Y,[(start,.480),(.067,.480),(end,.533),(end,.541),(start,.541)],
            'y',-w,w)
    for side in (-1,1):
        y = side*w
        p.prism(Y,[(.541,y-side*.001),(.541,y+side*(.004 if radial else .001)),(.536,y-side*.001)],
                'x',max(.018,start+.002),end-.002)
        if radial:
            p.prism(Y,[(.044,y),(.049,y-side*.001),(.044,y+side*(.004 if radial else .001))],'z',.483,.539)


def screw():
    p = kit.Part()
    zero = (0,0,0)
    with p.frame(MAST):
        p.lathe(S,zero,X,[(-.056,.0095),(-.053,.0125),(.001,.0125)],24)
        for side in (-1,1):
            lug = [(side*.012,-.0035),(side*.012,.0035)]
            lug.extend((side*sqrt(.0175**2-f**2),f) for f in (.0035,0,-.0035))
            p.prism(S,lug,'x',-.039,-.027)
        p.lathe(S,zero,X,[(0,.027),(.003,.030),(.147,.030),(.15,.026),
                         (1.24,.026),(1.244,.021),(1.249,.021)],24)
        # Trapezoidal lands. Increasing axial distance turns clockwise about +x.
        for start in range(4):
            rings = []
            for i in range(101):
                x = .150+1.090*i/100
                a = start*pi/2-tau*(x-.15)/.2525
                rings.append([(x+dx*(.01 if i in (0,100) else 1),r*cos(a),r*sin(a)) for dx,r in
                              [(-.011,.025),(-.006,.030),(.006,.030),(.011,.025)]])
            p.loft(rings,S)
        flat = [(.017*cos(tau*i/20),min(.014,.017*sin(tau*i/20))) for i in range(20)]
        p.prism(S,flat,'x',1.247,1.279)
        p.lathe(S,zero,X,[(1.273,.024),(1.277,.024),(1.278,.023)],16)
        p.hexa(S,(1.278,0,0),X,.020,.012)
    root = kit.obj("Draw_Screw",p)
    nodes = SPEC["models"]["draw_screw"]["nodes"]
    p = kit.Part()
    with p.frame(MAST):
        p.ring_solid(S,zero,X,[(0,.081),(.002,.083),(.005,.083)],.0305,24)
        p.ring_solid(Y,zero,X,[(.004,.085),(.017,.085),(.020,.082)],.0305,24)
        p.ring_solid("bronze",zero,X,[(.019,.050),(.028,.050),(.030,.048),
                     (.030,.037),(.048,.037),(.050,.035)],.0305,20)
        for i in range(6):
            a = tau*i/6
            p.bolt((.030,.043*cos(a),.043*sin(a)),X,.0055,.005)
    kit.obj("Nut_Plate",p,at=at(*nodes["Nut_Plate"]["at"]),parent=root)
    kit.obj("Mount_Wheel",at=at(*nodes["Mount_Wheel"]["at"]),parent=root,m=kit.rot((0,1,0),90))


def build():
    for name,make in (("mast_hooks",hooks),("ram_collar",collar),("draw_screw",screw)):
        kit.reset()
        make()
        kit.export(name)



def sheet():
    import numpy as np
    work = HERE/'work'/'hooks'
    work.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 6
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.world = bpy.data.worlds.new("Soft sky")
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs[0].default_value = (.68,.77,.93,1)
    sky.inputs[1].default_value = .50
    bpy.ops.object.light_add(type='SUN',location=(2,-2,5))
    light = bpy.context.object
    light.rotation_euler = (-.30,.96,.1)
    light.data.energy = 3.1
    light.data.angle = .22
    bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.003))
    floor = bpy.context.object
    grey = bpy.data.materials.new('Floor')
    grey.diffuse_color = (.12,.13,.15,1)
    floor.data.materials.append(grey)
    bpy.ops.object.camera_add()
    camera = scene.camera = bpy.context.object
    camera.data.clip_start = .002
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'

    def load(name,folder=kit.OUT):
        bpy.ops.import_scene.gltf(filepath=str(folder/(name+'.glb')))
        return list(bpy.context.selected_objects)

    def show(objects,on):
        for ob in objects:
            ob.hide_render = not on

    def pose(objects,point,rotation=0):
        for ob in objects:
            if not ob.parent:
                ob.matrix_world = Matrix.Translation(point) @ Matrix.Rotation(rotation,4,'Y') @ ob.matrix_world
        bpy.context.view_layer.update()

    board = np.ones((1200,1800,4),dtype=np.float32)
    def view(i,eye,target,lens,ortho=0,size=600):
        camera.location = eye
        camera.rotation_euler = (Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        camera.data.type = 'ORTHO' if ortho else 'PERSP'
        camera.data.lens = lens
        if ortho:
            camera.data.ortho_scale = ortho
        scene.render.resolution_x = scene.render.resolution_y = size
        scene.render.filepath = str(work/f'{i}.png')
        bpy.ops.render.render(write_still=True)
        pic = bpy.data.images.load(scene.render.filepath)
        pixels = np.array(pic.pixels[:],dtype=np.float32).reshape(size,size,4)
        y,x = (600 if i<4 else 0),((i-1)%3)*600
        if i==8:
            x,y = 0,1200-size
        if i==7:
            x,y = 1200,600-size
        board[y:y+size,x:x+size] = pixels
        bpy.data.images.remove(pic)

    rack = load('mast_tower')+load('mast_hoist')+load('mast_hooks')
    bar = load(HELD['turning bar']['model'])
    pose(bar,RACK['nodes']['Rest_Bar']['at'],-pi/2)
    tie = load(HELD['tie bar']['model'])
    pose(tie,RACK['nodes']['Rest_Tie']['at'],-pi/2)
    collars = []
    for side in ('R','L'):
        parts = load('ram_collar')
        pose(parts,RACK['nodes']['Rest_Collar_'+side]['at'])
        if side=='L':
            for ob in parts:
                if not ob.parent:
                    ob.rotation_euler.z += pi
        collars += parts
    draw = load('draw_screw')
    pose(draw,RACK['nodes']['Rest_Screw']['at'],-pi/2)
    wheel = load('hand_wheel',HERE.parents[1]/'rig-kit'/'output')
    rim = next(o for o in wheel if o.name=='Wheel')
    show([o for o in wheel if o!=rim and o not in rim.children_recursive],False)
    rim.parent = None
    bpy.context.view_layer.update()
    rim.matrix_world = next(o for o in draw if o.name.startswith('Mount_Wheel')).matrix_world.copy()
    rim.hide_render = False
    bpy.context.view_layer.update()
    view(1,(2.3,-1.2,1.6),(.95,-1.48,1.46),16)
    view(8,(1.38,-2.48,1.99),(.95,-1.68,1.57),56,0,177)
    show(bar+tie+collars+draw+wheel,False)
    view(2,(1.9,-.5,1.3),(.91,-1.48,1.18),21)
    view(3,(1.51,-1.87,.97),(1.025,-1.566,.32),43)
    show(rack,False)
    solo = load('ram_collar')
    view(4,(-.98,-1.28,.67),(0,0,.284),88)
    view(5,(-.75,.085,.27),(-.014,0,.49),88)
    show(solo,False)
    tool = load('draw_screw')
    pose(tool,(0,0,.095))
    view(6,(.55,-1.7,1.42),(.61,0,.095),50,1.50)
    view(7,(-.15,-.25,.246),(-.011,0,.095),88,0,270)
    result = bpy.data.images.new('Hooks',1800,1200)
    result.pixels.foreach_set(board.ravel())
    result.filepath_raw = str(work/'sheet.jpg')
    result.file_format = 'JPEG'
    result.save()


if __name__ == "__main__":
    if '--sheet' in sys.argv:
        sheet()
    else:
        build()
