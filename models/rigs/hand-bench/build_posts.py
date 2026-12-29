"""Run spec_posts.py first. Blender -- --blocks writes the plain fit models under work/posts."""
import sys, json
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_bench import rounded, kit, Part, MAST, at, Vector, Matrix, bpy, S, D, T, B, G, R, Y, X, A, Z
N = "nylon"
kit.PALETTE[N] = ("e6e2d6", 0, .55, 0)
WORK = HERE/"work"/"posts"
models = json.loads((WORK/"posts.json").read_text())
blocks = "--blocks" in sys.argv

def paint(n,i,j):
    if n=="Finger_Post": return T if i in (4,5) or 10<=i<=13 else Y if i==9 else S if i in (0,3,6) else D
    if n=="Front_Post": return Y if i in (5,6,17,19,20,22) else R if i==21 else T if 7<=i<=16 else S if i in (0,18) else D
    if n=="Front_Places": return B if j==0 else G
    if n=="Front_Pin": return T if not i else Y
    if n in ("Row_Trigger","Front_Grip"): return Y
    if n=="Carriage": return Y if i<8 else R if i==16 else T if i<12 or i>16 else S
    if n=="Post_Lever": return [T,Y,R,T,B][i]
    if n=="Ram" and i==4: return D
    if n=="Beam" and i in (4,5): return R
    if n=="Bar": return (Y if not j else B) if not i else Y if i in (4,9,10,14) else R if i==11 else T
    if n=="Fork_Out": return Y if i in (0,5,6) else N if i in (7,8) else T
    if n=="Release": return [T,Y,Y,R,R,B][i]
    if n=="Hub_Pin" and i: return Y
    if n.startswith("Jaws"): return R if i>=5 and j else B if i>=5 else T
    if n.startswith("Plug"): return N if i==0 else B if i<3 else T
    if n.startswith("Nose"): return B if not i else T
    if n.startswith("Clamp"): return [N,N,Y,B,T][i]
    if n.startswith("Jaw"): return N
    if n.startswith("Chain"): return S if j%10<2 else T
    return T

def stock(p,n,i,j,q):
    mat=paint(n,i,j)
    if n.startswith("Plug") and i==0 and j>=6:
        if j==6:
            x=(q[1][0]+q[2][0])/2
            z=q[1][2]+.062
            def loop(y,r):
                return [(u,y,v) for u,v in rounded(x-r,z-r,x+r,z+r,r-.051)]
            a,b=q[1][1],q[2][1]
            p.loft([loop(a,.061),loop(a+.001,.062),loop(b-.002,.062),loop(b,.060),
                    loop(b,.056),loop(b-.001,.055),loop(a+.001,.055),loop(a,.056)],N,closed=True)
        return
    if q[0]=="box":
        a,b=map(Vector,q[1:])
        if min(b-a)<.00001: return
        bevel=min(.0015,min(b-a)*.14)
        if n.startswith("Chain"): bevel=0
        if n.startswith("Jaw_"): bevel=.001
        if n.startswith("Plug") or n=="Front_Post": bevel=min(.001,min(b-a)*.14)
        if n=="Front_Post" and i in (3,4): bevel=.0008
        p.span(mat,a,b,bevel)
    else:
        _,a,d,l,r,bore=q
        seg=24 if bore or r>.02 else 16
        if n.startswith("Tube") or n=="Front_Post" and 7<=i<=12: seg=32
        if n=="Front_Places": seg=12
        if n in ("Ram","Bar","Carriage","Jaws_Fix","Jaws_Out","Post_Lever","Release","Fork_Out","Finger_Post") and r>=.005:
            seg=48 if r>.04 else 28
        if bore: p.ring_solid(mat,a,d,[(0,r),(l,r)],bore,seg)
        else:
            h=min(.001,r*.1,l*.18)
            p.lathe(mat,a,d,[(0,r-h),(h,r),(l-h,r),(l,r-h)],seg)

def fastener(p,base,d,r=.006,h=.004):
    axis=Vector(d)
    p.lathe(G,Vector(base)-axis*.00025,d,[(0,1.33*r),(.001,1.33*r),(.0014,1.17*r)],12)
    p.lathe(T,base,d,[(.001,r),(.8*h,r),(h,.81*r)],6,False)

def casting(p,mat,axis,sections):
    """Cross sections along the draw axis, each with four radiused corners."""
    loops=[]
    for t,u,v,a,b,r in sections:
        loop=rounded(u-a,v-b,u+a,v+b,r,n=3)
        loops.append([{'x':(t,y,x),'y':(x,t,y),'z':(x,y,t)}[axis] for x,y in loop])
    p.loft(loops,mat)

def shaped(p,n,i,j,q):
    if n=="Finger_Post" and i==3:
        # Two continuous cap halves with through ways for the chains.
        if not j:
            for k in (-1,1):
                def cap(z,x,w,h):
                    return [(-.30+k*x+u,5.01+v,z) for u,v in rounded(-w,-h,w,h,.002)]
                p.loft([cap(2.12,.0575,.0575,.070),cap(2.14,.0575,.0575,.070),
                        cap(2.14,.0225,.010,.010),cap(2.12,.0225,.010,.010)],S,closed=True)
    elif n=="Carriage" and i in (1,5):
        # Extrude the side elevation. A constant edge break leaves the long
        # highlights planar where the hood tapers into the grip.
        x=(-.357 if i==1 else -.243)
        top=[(5.030,.126),(5.039,.130),(5.069,.130),
             (5.175,.114),(5.209,.118),(5.228,.118),(5.235,.110)]
        outline=top+[(y,-h) for y,h in reversed(top)]
        p.prism(Y,[(1.025+h,y) for y,h in outline],'x',x-.005,x+.005,.001)
    elif n=="Front_Post" and (i,j) in ((5,0),(6,1)):
        k=-1 if i==5 else 1
        casting(p,Y,'x',[(.06+k*d,1.196,4.270,h,w,.006) for d,h,w in
            [(.1005,.050,.020),(.114,.050,.020),(.147,.032,.016),
             (.155,.029,.016),(.160,.022,.013)]])
    elif n=="Fork_Out" and i in (7,8):
        if not j:
            p.prism(N,[(-.458,4.334),(-.452,4.334),(-.449,4.337),
                       (-.449,4.506),(-.489,4.506),(-.489,4.352)],'z',q[1][2],q[2][2],.0015)
    elif n=="Carriage" and i==16:
        p.prism(R,rounded(-.360,5.195,-.240,5.235,.014),'z',.865,.895,.003)
    elif n=="Finger_Post" and i in (0,1,2):
        a,b=q[1:]
        p.prism(paint(n,i,j),rounded(a[0],a[1],b[0],b[1],.012 if not i else .007),'z',a[2],b[2],.0015)
    elif n=="Front_Post" and i==0 and not j:
        p.prism(S,rounded(-.020,4.23,.14,4.31,.012,back=False),'z',.365,.385,.0015)
    elif n.startswith("Chain"):
        a,b=q[1:]
        if j%10<2:
            x=(a[0]+b[0])/2
            p.prism(S,[(x+u,z) for u,z in [(0,a[2]),(.0042,a[2]+.002),
                  (.0042,b[2]-.002),(0,b[2]),(-.0042,b[2]-.002),(-.0042,a[2]+.002)]],
                  'y',a[1],b[1])
        else:
            # Four flats on each roller at this scale, with the pin ends proud of the plates.
            x,z=(a[0]+b[0])/2,(a[2]+b[2])/2
            p.lathe(T,(x,5.0054,z),A,[(0,.0029),(.0092,.0029)],4,False)
    elif n=="Bar" and i==0 and not j:
        p.ring_solid(Y,q[1],A,[(0,.084),(.003,.088),(.026,.088),(.029,.085)],.065,48)
    elif n=="Bar" and i==10:
        casting(p,Y,'x',[(x,.95,4.7485,h,w,.006) for x,h,w in
            [(-.051,.018,.0175),(-.027,.018,.0175),(.046,.013,.014),
             (.36,.013,.014),(.39,.018,.0175),(.420,.018,.0175)]])
    elif (n=="Finger_Post" and i in range(10,14)) or (n=="Front_Post" and i in range(13,17)):
        # Disc spring stack captured between two washers.
        a=q[1]
        p.lathe(G,a,Z,[(0,.015),(.002,.0153),(.081,.0153),(.085,.015)],20)
        for z in (.002,.076):
            p.lathe(T,Vector(a)+Vector((0,0,z)),Z,[(0,.0159),(.001,.0155),(.006,.0155)],20)
    else: return False
    return True

def hardware(p,n,data):
    back=(0,-1,0)
    if n=="Finger_Post":
        for k in (-1,1):
            x=-.3+k*.092
            casting(p,S,'z',[(z,x,5.01,a,b,.006) for z,a,b in
                [(.3846,.027,.069),(.393,.027,.069),(.415,.022,.064)]])
            for side,s in ((A,5.048),(back,4.972)):
                c=(-.3+k*.066,s,2.178)
                p.lathe(S,c,side,[(0,.023),(.003,.021),(.005,.016)],20)
                fastener(p,Vector(c)+Vector(side)*.005,side,.009,.004)
            for s in (4.96,5.04):
                p.hexa(T,(-.3+k*.040,s,.486),Z,.011,.009,embed=.0002)
            # Conduit between the lower release housing and the cap, retained by saddles.
            x=-.3+k*.117
            path=[(x,5.018,.449),(x,5.026,.46),(x,5.036,.52),
                  (x,5.036,2.07),(x,5.012,2.117),(x,5.010,2.13)]
            p.sweep(R,kit.fillet(path,.012),.0025,8)
            for z in (.452,.92,1.48,2.057):
                p.box(S,(-.3+k*.117,5.036 if z>.46 else 5.024,z),(.0055,.026,.014),.001)
            for z in (.533,2.047):
                p.lathe(B,(x,5.036,z),Z,[(0,.0029),(.013,.0029)],8)
    elif n=="Front_Post":
        for x in (0,.04,.08,.12):
            p.hexa(T,(x,4.262,.486),Z,.011,.012)
        for k in (-1,1):
            d=(k,0,0)
            fastener(p,(.06+k*.070,4.290,1.790),d,.008,.006)
            # Root of the head casting, then a round gland at each barrel.
            casting(p,Y,'x',[(.06+k*x,z,4.272,h,.017,.005) for x,z,h in
                [(.050,1.132,.014),(.063,1.132,.014),(.096,1.141,.005)]])
            x=.06+k*.080
            p.ring_solid(S,(x,4.290,1.19645),A,[(0,.029),(.007,.029),(.019,.024),(.025,.023)],.02055,24)
            for z in (1.163,1.229):
                fastener(p,(.06+k*.114,4.290,z),A,.006,.005)
            # Air hose with unions on the manifold and the closed end of the barrel.
            x=.06+k*.057
            p.hexa(B,(x,4.29,1.213),A,.005,.015)
            p.rod(R,(x,4.301,1.213),(x,4.342,1.213),.0038)
            p.sweep(R,kit.fillet([(x,4.341,1.213),(x,4.36,1.213),
                    (x,4.447,1.211),(x,4.49,1.211),(x+.005*k,4.493,1.211)],.010),.0038,10)
            p.hexa(B,(x,4.493,1.211),d,.004,.0055)
            p.hexa(T,(.06+k*.08,4.498,1.19645),A,.010,.0015)
        # Bowden housing returns to the grip through the back of the post.
        p.sweep(R,kit.fillet([(.060,4.34,.472),(.060,4.34,.482),(.077,4.34,.514),
                (.077,4.34,.558),(.077,4.334,.568)],.012),.0032,10)
        p.ring_solid(B,(.06,4.34,.440),Z,[(0,.008),(.028,.008),(.033,.006)],.0054,20)
        p.box(S,(.077,4.337,.568),(.014,.0145,.016),.002)
    elif n=="Carriage":
        for k in (-1,1):
            p.box(Y,(-.3+k*.036,5.215,.896),(.022,.033,.014),.002)
            for z in (.943,1.107):
                for y in (5.118,5.212):
                    fastener(p,(-.3+k*.062,y,z),(k,0,0),.007,.005)
            for z in (.910,1.14):
                fastener(p,(-.3+k*.036,5.235,z),A,.005,.004)
            x=-.3+k*.0225
            p.lathe(B,(x,5.01,1.155),Z,[(0,.015),(.004,.014),(.009,.010)],16)
    elif n=="Post_Lever":
        p.lathe(Y,(-.3,5.124,.498),A,[(0,.021),(.006,.025),(.038,.025),(.041,.020)],28)
        fastener(p,(-.3,5.165,.498),A,.011,.004)
    elif n=="Ram":
        from math import cos,sin,tau
        for i in range(6):
            a=tau*i/6
            # Flush dark socket and bright lip within the retaining ring thickness.
            c=(-.3+.051*cos(a),4.524,.95+.051*sin(a))
            p.lathe(G,c,back,[(-.001,.006),(.00055,.006)],12)

    elif n in ("Bar","Fork_Out"):
        x=-.086 if n=="Bar" else -.606
        for k in (-1,1):
            z=.950+k*.1005
            p.ring_solid(B,(x,4.582,z),A,[(0,.013),(.008,.013)],.003,12)
            if n=="Bar":
                # Blend each bar flat into the hub without crossing its running bore.
                casting(p,Y,'x',[(-.3+k*u,.95,4.547,h,.012,.005) for u,h in
                    [(.070,.053),(.082,.047),(.100,.028)]])
            else:
                for u in (-.48,-.458):
                    fastener(p,(u,4.526,.950+k*.044),A,.005,.005)
    elif n.startswith("Plug"):
        x,y,z=data["at"]
        p.ring_solid(Y,(x,y+.008,z),A,[(0,.027),(.003,.026),(.008,.023)],.02155,24)
    elif n=="Release":
        p.lathe(Y,(-.010,4.514,.950),X,[(0,.012),(.019,.012)],16)


def build():
    for model,ns in models.items():
        kit.reset()
        objects={}
        for n,data in ns.items():
            p=Part()
            for i,g in enumerate(data["groups"]):
                for j,q in enumerate(g):
                    if blocks or not shaped(p,n,i,j,q): stock(p,n,i,j,q)
            if not blocks: hardware(p,n,data)
            # Split the turned walls from end faces before glTF triangulates
            # the annuli. Freshly lofted faces still have zero normals.
            p.bm.normal_update()
            for edge in p.bm.edges:
                if edge.is_manifold and edge.calc_face_angle(0)>.55: edge.smooth=False
            pos=Vector(data["at"])
            p.bm.transform(Matrix.Translation(-pos) @ MAST)
            parent=data["parent"]
            offset=pos-Vector(ns[parent]["at"]) if parent else pos
            objects[n]=kit.obj(n,p,at=at(*offset),parent=objects.get(parent))
        if blocks: kit.OUT=WORK
        kit.export(model)

def pictures():
    kit.reset()
    for name in (*models, "hand_bench","hand_bench_slots"):
        path=(WORK if blocks and name in models else HERE/"output")/(name+".glb")
        bpy.ops.import_scene.gltf(filepath=str(path))
    obs=bpy.data.objects
    obs["Bridge"].location.y+=json.loads((HERE/"spec.json").read_text())["bridge_run"]
    for n,d in models["hand_bench_finger_post"].items():
        if n.startswith("Chain_") and d["move"]:
            obs[n].hide_render = d["at"][2]+.0762>d["move"]["hide"]
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=8
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=-.55
    scene.cycles.max_bounces=3
    scene.cycles.use_denoising=True
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new('Sky')
    scene.world.color=(.45,.50,.59)
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.data.materials.append(kit.MATS[S])
    for loc,size,power in [((-3,2,5),3,450),((3,6,4),2,340),((0,4,6),2,250)]:
        bpy.ops.object.light_add(type='AREA',location=loc)
        light=bpy.context.object
        light.rotation_euler=(Vector((0,4.4,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        light.data.energy=power
        light.data.shape='DISK'
        light.data.size=size
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    def view(name,eye,target,lens,w,h):
        cam.location=eye
        cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        cam.data.clip_start=.005
        scene.render.resolution_x=w
        scene.render.resolution_y=h
        scene.render.filepath=str(WORK/(name+".png"))
        bpy.ops.render.render(write_still=True)
    for ob in obs:
        if ob.name.startswith("Nose") or ob.name=="Bar": ob.rotation_mode='XYZ'
    obs['Bar'].rotation_euler.y=-1.57079633
    view('left',(-1.30,4.60,1.65),(-.09,4.55,1.18),24,520,600)
    for n in models['hand_bench_front_post']:
        if '628' in n and n.startswith(('Tube','Plug')):
            obs[n].location.y+=models['hand_bench_front_post'][n]['move']['s']
        if n.startswith('Nose') and n.endswith('R'): obs[n].rotation_euler.y=3.14159265
    view('nose',(.31,3.48,1.76),(.06,3.76,1.635),61,520,310)
    view('right',(1.30,4.60,1.65),(.02,4.23,1.18),29,520,600)
    for n,data in models['hand_bench_front_post'].items():
        if '628' in n:
            obs[n].rotation_euler.y=0
            if n.startswith(('Tube','Plug')): obs[n].location.y-=data['move']['s']
    obs['Front_Post'].location.x+=.62
    obs['Bridge'].location.y-=json.loads((HERE/'spec.json').read_text())['bridge_run']
    obs['Bar'].rotation_euler.y=0
    view('head',(.995,4.72,1.40),(.680,4.32,1.205),53,520,310)
    view('park',(1.8,2.15,1.65),(0,4.55,1.15),37,520,600)
    view('lock',(.84,4.66,.537),(.68,4.33,.411),66,520,310)
    view('fork',(-.97,3.9,1.28),(-.32,4.48,.95),34,520,310)
    view('crown',(-.69,4.48,2.29),(-.30,5.01,2.086),43,520,310)
    view('lift',(-.76,5.5,1.31),(-.30,5.09,1.09),48,520,310)

if __name__=="__main__":
    build()
    if "--sheet" in sys.argv: pictures()
