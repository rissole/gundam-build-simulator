"""Hand bench side arms. Shop dimensions below are millimetres."""
import json, sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from math import sin, cos, pi, tau
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(s)
s.loader.exec_module(kit)
kit.PALETTE["nylon"] = ("e6e2d6", 0, .55, 0)
kit.OUT = HERE/"output"
MAST = kit.rot((1, 0, 0), -90)
at = lambda x, y, z: (x, z, -y)
SPEC = json.loads((HERE/"spec_palm.json").read_text())
MODEL = "hand_bench_side_arm"
nodes = SPEC[MODEL]["nodes"]
Y,S,B,N,D,G,H = 'yellow','steel','bronze','nylon','slate','graphite','rubber'
X,A,Z = (1,0,0),(0,1,0),(0,0,1)
axes = [X,A,Z]

def rooms(name):
    return [[round(t*1000,4) for t in a+b] for a,b in nodes[name]['rooms']]

def mid(q):
    return [(a+b)/2 for a,b in zip(q,q[3:])]

def span(q,m=Y,b=0):
    p.span(m,q[:3],q[3:],b)

def bolt(pt,d,r=4,h=3.5):
    p.hexa(S,pt,d,r,h,.4)

def point(i,x,y,z):
    return [(z,x,y),(x,z,y),(x,y,z)][i]

def rounded(a,b,c,d,r,n=3):
    return [(x+r*cos(t),y+r*sin(t))
            for j,(x,y) in enumerate([(c-r,d-r),(a+r,d-r),(a+r,b+r),(c-r,b+r)])
            for k in range(n+1) for t in [(j+k/n)*pi/2]]

def loft(i,sections,m,smooth=False,closed=False):
    old=len(p.bm.faces)
    p.loft([[point(i,x,y,h) for x,y in line] for h,line in sections],m,smooth,closed)
    if smooth:
        for f in list(p.bm.faces)[old:]:
            f.normal_update()
            if max(map(abs,f.normal))>.99999:
                f.smooth=False

def cast(q,i=0,r=5,b=1.6,m=Y,n=3):
    a,c=[k for k in range(3) if k!=i]
    u,v=q[i],q[i+3]
    ends=[(u,b),(u+b,0),(v-b,0),(v,b)] if b else [(u,0),(v,0)]
    loft(i,[(t,rounded(q[a]+e,q[c]+e,q[a+3]-e,q[c+3]-e,r-e,n))
            for t,e in ends],m,True)

def ring(i,x,y,u,v,r,h,m=S,n=24,ch=0):
    def circle(w):
        return [(x+w*cos(tau*k/n),y+w*sin(tau*k/n)) for k in range(n)]
    profile=[(u,r),(v,r),(v,h),(u+ch,h)]
    if ch:
        profile.append((u,h+ch))
    loft(i,[(a,circle(b)) for a,b in profile],m,True,True)

def shaft(q,r=16,m=S,n=24,flat=False):
    _,y,z=mid(q)
    loop=[(y+r*cos(tau*j/n),z+min(14 if flat else r,r*sin(tau*j/n))) for j in range(n)]
    loft(0,[(q[0],loop),(q[3],loop)],m,True)

def sleeve(q,key=False):
    a,b=q[0],q[3]
    _,y,z=mid(q)
    ring(0,y,z,a,b,23,21)
    if key:
        ring(0,y,z,a+1,b-1,21,16.5,B)
        span([a+2,y-7,z+14.3,b-2,y+7,z+19],S,.5)
    else:
        p.lathe(D,(b,y,z),X,[(0,25),(5,25),(6,24)],24)
        for k in range(3):
            t=tau*k/3
            bolt((b+6,y+18*cos(t),z+18*sin(t)),X)

def housing(q,y,z):
    # Rectangular outer wall with the same radial stations as the bore.
    a,b=q[0],q[3]
    bore=[(y+23*cos(tau*k/24),z+23*sin(tau*k/24)) for k in range(24)]
    # Distribute stations along flats as well as around corners.
    rect=[]
    for k in range(24):
        c,d=cos(k*tau/24),sin(k*tau/24)
        l=min((q[4]-y)/max(.001,abs(c)),(q[5]-z)/max(.001,abs(d)))
        rect.append((y+c*l,z+d*l))
    loft(0,[(a,rect),(b,rect),(b,bore),(a,bore)],Y,True,True)

def support(q,index):
    a,y,z=mid(q)
    u,v=q[0],q[3]
    sleeve(q,index==28)
    if index==26:
        housing(R[27],y,z)
        return
    ring(0,y,z,u,R[index+1][3],25,23,Y)
    sign=1 if z<mid(R[0])[2] else -1
    height=abs(z-(R[0][2] if sign==1 else R[0][5]))
    left=max(853,u+.5)
    # Concave saddle, with a wide flared toe against the beam.
    edge=[(-17,15.4),(-13,18.6),(-7,21.65),(0,22.8),(7,21.65),(13,18.6),(17,15.4),
          (17,height-12),(18,height-8),(21,height-4),(25,height),(25,height+.8)]
    edge += [(-w,h) for w,h in edge[-1:-6:-1]]
    sections=[]
    for x,b in [(left,1.8),(left+1.8,0),(896.7,0),(898.5,1.8)]:
        sections.append((x,[(y+w*(1-b/17),z+sign*(h+b*max(0,min(1,(29-h)/10)))) for w,h in edge]))
    loft(0,sections,Y,True)
    if index!=28:
        # Split collar ears and tangential pinch bolt.
        for d in [-1,1]:
            span([868,y+(d-1)*4+.35,z-sign*27-4,884,y+(d+1)*4-.35,z-sign*27+4],Y,.75)
        bolt((876,y+8,z-sign*27),A,4,3)
        p.rod(S,(876,y-9,z-sign*27),(876,y+8,z-sign*27),2.5,8)

def boss(number):
    q=R[0]
    _,y,z=mid(q)
    sleeve(q)
    if number=='629':
        housing(R[1],y,z)
    else:
        for a,b in [(q[0],865.5),(884.5,R[1][3])]:
            ring(0,y,z,a,b,25,23,Y)
            side=[(-25,-1),(-23,-10),(-17,-17),(-15,-26),(-15,-98),
                  (-12,-103),(-7,-105),(7,-105),(12,-103),(15,-98),
                  (15,-26),(17,-17),(23,-10),(25,-1)]
            side += [(23.1*cos(k*pi/12),-23.1*sin(k*pi/12)) for k in range(13)]
            loft(0,[(x,[(y+w,z+h) for w,h in side]) for x in (a,b)],Y,True)
        for w in R[2:4]:
            h=mid(w)[2]
            for a,b in [(864,868.4),(881.6,886)]:
                span([a,y-14,h-6,b,y+14,h+6],Y,1)
        for w in R[4:]:
            span(w,Y,1.5)
    for w in R[2:4]:
        x,_,h=mid(w)
        ring(1,x,h,w[1],w[4],8.8,6.3,B,16)


def beam():
    x,a,z,X1,b,Z1=R[0]
    for h,d in [(z,1),(Z1,-1)]:
        for u,v,depth in [(a,3178,14),(3178,3310,6),(3310,b,14)]:
            path=[(x+6,0),(X1-6,0)]
            path.extend((X1-6+6*sin(t),6-6*cos(t)) for t in [pi/6,pi/3,pi/2])
            if depth>6:
                path.extend([(X1,depth-1.6),(X1-1.6,depth),(X1-4.4,depth),(X1-6,depth-1.6),(X1-6,7.6),(X1-7.6,6),(x+7.6,6),(x+6,7.6),(x+6,depth-1.6),(x+4.4,depth),(x+1.6,depth),(x,depth-1.6)])
            path.extend((x+6-6*sin(t),6-6*cos(t)) for t in [pi/2,pi/3,pi/6])
            loft(1,[(k,[(j,h+d*l) for j,l in path]) for k in (u,v)],Y,True)
    for j in [x,X1-6]:
        for u,v in [(a,3178),(3310,3509.6),(3557.6,b)]:
            span([j,u,z+14,j+6,v,Z1-14],Y,1.6)
        for u,v in [(3509.6,3557.6)]:
            for k in [z+14,Z1-20]:
                span([j,u,k,j+6,v,k+6])
    for y in [a,b-6]:
        span([x+6,y,z+6,X1-6,y+6,Z1-6],Y,1.6)
    for i in [1,2,12,13]:
        plate=R[i][:]
        if i==12:
            plate[1]+=2.5
        elif i==13:
            plate[4]-=2.5
        cast(plate,1,5,1)
    for i in range(8,12):
        q=R[i]
        x,y,z=mid(q)
        p.rod(S,(x,q[1],z),(x,q[4],z),6,16)
        if i>=10:
            d=1 if i==11 else -1
            bolt((x,R[i+2][4 if d>0 else 1]-d*2.5,z),(0,d,0),5,2.5)

def carriage():
    for i in (3,4):
        q=R[i][:]
        q[1],q[4]=R[5][4]-5,R[6][1]+5
        cast(q,2,3,2)
    for i in (5,6):
        for j in (0,1):
            q=R[i][:]
            q[3 if j==0 else 0]=806
            cast(q,2,5,2)
    for y in (2972,3088):
        for z in (2140,2370):
            p.rod(D,(857,y,z),(858.5,y,z),9,12)
            bolt((858.5,y,z),X,7.5,5.8)
    cast(R[7],2,3,1)
    for d in [-1,1]:
        bolt((805,3066,R[7][5 if d>0 else 2]),(0,0,d))
    for i in range(30,34):
        x,y,z,u,v,w=R[i]
        d=1 if i%2 else -1
        foot=z if d>0 else w
        path=[(0,0),(43,0),(43,6),(34,10),(25,17),(18,26),(12,38),(8,53),(6,70),(6,80),(0,80)]
        loft(1,[(s,[(x+t,foot+d*h) for t,h in path]) for s in (y,v)],Y,True)

def plumbing():
    x,y,z,u,v,w=R[34]
    cast([x,y,z,u-7,v,w],0,5,1.5,G)
    for j in range(7):
        h=z+5+6*j
        span([u-7,y+4,h,u,v-4,h+2],D,.6)
    for j in range(5):
        t=y+8+11*j
        p.rod(B,(u-7,t,w-10),(u-3,t,w-10),5,10)
        bolt((u-3,t,w-10),X,4,2)
    for d,indices in [(-1,[14,20,22,24]),(1,[16,18,26])]:
        h=mid(R[0])[2]+d*42
        end=mid(R[indices[-1]])[1]
        top=w if d>0 else z
        start=3133 if d>0 else 3102
        path=[(910,start,top),(910,start,h),(910,3140,h),(910,3145.3,h),(910,end,h)]
        p.sweep(H,kit.fillet(path,4,2),4,8)
        p.rod(B,(910,start,top),(910,start,top+4*d),5,8)
        for i in indices:
            _,t,k=mid(R[i])
            sign=1 if k>h else -1
            face=k-sign*22
            p.rod(H,(910,t,h),(910,t,face-5*sign),3,8)
            p.rod(B,(910,t,face-6*sign),(910,t,face),4.8,8)
            p.hexa(D,(910,t,face-6*sign),(0,0,sign),5,2,0)
        for t in (3170,3340,3510):
            if t<end:
                span([905,t-4,h-6,916,t+4,h+6],Y,1)

def arm():
    beam()
    carriage()
    for i in range(14,30,2):
        support(R[i],i)
    plumbing()


def padded(q,i,d,thick=3.5):
    body=q[:]
    pad=q[:]
    face=i+3 if d>0 else i
    body[face]-=d*thick
    pad[face-3*d]=body[face]
    for j in range(3):
        if j!=i:
            pad[j]+=1
            pad[j+3]-=1
    cast(body,i)
    cast(pad,i,4,.55,N)

def jaw(number,name):
    if number=='624':
        padded(R[0],1,1 if '_F_' in name else -1)
        padded(R[1],0,-1)
        padded(R[2],0,1)
    elif number in ('621','639'):
        padded(R[0],1,-1 if number=='621' else 1)
        for q in R[1:]:
            x,y,z=mid(q)
            p.rod(S,(x,q[1],z),(x,q[4],z),4,12)
    else:
        slide=R[0][:]
        slide[5 if number=="638" else 4]-=.35
        padded(slide,0,1)

def air_cap(q,i,d):
    q=q[:]
    face=i+3 if d>0 else i
    q[face]-=2*d
    c=mid(q)
    c[i]=q[face]
    axis=Vector(axes[i])*d
    a,b=[j for j in range(3) if j!=i]
    r=min(16,(q[a+3]-q[a])/2-2,(q[b+3]-q[b])/2-2)
    p.rod(D,c,Vector(c)+axis*1.2,r,16)
    for k in range(4):
        t=pi/4+k*pi/2
        v=Vector(c)+axis*1.2
        v[a]+=.75*r*cos(t)
        v[b]+=.75*r*sin(t)
        bolt(v,axis,1.6,.8)
    return q

def guided(i,d):
    q=R[i][:]
    x,y,z=mid(q)
    if d>0:
        q[4]-=.3
    if d<0:
        q[4]=R[i+1][1]
    for a,b in [(-1e3,-18.5),(-6.5,6.5),(18.5,1e3)]:
        w=q[:]
        w[2],w[5]=max(q[2],z+a),min(q[5],z+b)
        cast(w,1,2,.6,n=2)
    for h in (z-12.5,z+12.5):
        ring(1,x,h,q[1],q[4],6,4.5,B,12)
    padded(air_cap(R[i+1],1,-d),1,d)

def tray():
    q=R[0]
    x,y,z,u,v,w=q
    for a,b,c in [(y,3245.6,u),(3245.6,3396.6,829.5),(3396.6,v,u)]:
        span([x,a,z,c,b,w-3.5],Y,1.5)
        span([x+1,a,w-3.5,c-1,b,w],N,.45)
    padded(R[1],0,1)
    padded(R[2],1,1)
    padded(R[3],1,-1)
    for q in R[4:]:
        shaft(q)
        _,t,h=mid(q)
        path=[(t+17*cos(pi*k/12),h+17*sin(pi*k/12)) for k in range(13)]
        loft(0,[(a,path) for a in (833.5,845)],Y,True)
    p.rod(S,(839,3241,2345),(839,3401,2345),3,12)

def catch():
    padded(R[0],0,-1)
    finger=R[1][:]
    finger[5]=R[2][2]
    cast(finger,0)
    x,y,z,u,v,w=R[2]
    p.prism(Y,[(x,z),(u,z),(u,w),(x+7,w),(x,w-7)],'y',y,v,1.5)
    for a,b in [(3256,3291),(3351,3386)]:
        ring(1,839,2345,a,b,8,3.4,Y,16)
    coil=[(839+4.6*cos(t),3310+k*.36,2345+4.6*sin(t)) for k in range(25) for t in [tau*k/8]]
    p.sweep(D,[(840,3309,2353)]+coil+[(840,3319,2353)],1,3)

def head(number):
    if number=='640':
        tray()
    elif number=='624':
        shaft(R[0],7.5,B,16)
        for q in R[1:3]:
            plate=q[:]
            plate[3]-=2.4
            cast(plate)
            for dy in (-23,23):
                for dz in (-15,15):
                    bolt((plate[3],mid(q)[1]+dy,mid(q)[2]+dz),X,4,2.4)
            shaft([plate[3],*q[1:3],q[3],*q[4:]],17,Y)
        for q in R[3:]:
            shaft(q)
    elif number=='639':
        guided(0,-1)
        guided(2,-1)
        # Through bolts tie both long clamp backs to the vertical rail.
        bar=R[4][:]
        bar[3]-=3.4
        cast(bar,2,5,2)
        for plate in [R[0],R[2]]:
            for dz in [-13,13]:
                bolt((bar[3],mid(bar)[1],mid(plate)[2]+dz),X,5.5,3.4)
        x,y,z,u,v,w=R[5]
        line=[(y,z+9),(y+3,z+4),(y+10,z+3),(v,z),(v,w),(y+10,w-3),(y+3,w-4),(y,w-9)]
        p.prism(Y,[(h,t) for t,h in line],'x',x,u,1.6)
        shaft(R[6],flat=True)
    else:
        shaft(R[-1])
        if number=='621':
            guided(0,1)
        else:
            padded(R[0],0,-1)
            i=2 if number=='638' else 1
            fixed=air_cap(R[1],i,1)
            if number=='627':
                padded(fixed,1,-1)
                cast(R[2],1)
                q=R[3]
                x,y,z=mid(q)
                p.rod(B,(x,q[1],z),(x,q[4],z),5,16)
            else:
                cast(fixed,i)

def draw(name):
    kind,*fields=name.split('_')
    if kind=='Arm':
        arm()
    elif kind=='Chain':
        x,y,z,u,v,w=R[0]
        for a in [x,u-3]:
            span([a,y,z,a+3,v,w],G)
        for k in range(99):
            p.box(G,mid(R[0])[:2]+[529.5+k*nodes[name]['move']['pitch']*1000],(9,6,6))
    elif kind=='Boss':
        boss(fields[0])
    elif kind=='Head':
        head(fields[0])
    elif kind=='Jaw':
        jaw(fields[0],name)
    elif kind=='Catch':
        catch()
    else:
        radii=(20.75,18.5) if kind=='TubeA' else (18.25,16.25)
        for q in R:
            _,y,z=mid(q)
            ring(0,round(y*5)/5,round(z),q[0],q[3],*radii,ch=.8)

def build():
    global R,p
    kit.reset()
    objects={}
    for name,node in nodes.items():
        right=name[:-1]+'R'
        sign=1 if name==right else -1
        R=rooms(right)
        p=kit.Part()
        with p.frame(MAST):
            draw(right)
        base=Vector(node['at'])
        parent=node['parent']
        for v in p.bm.verts:
            v.co.x*=sign
            v.co=v.co-base*1000
        delta=base-Vector(nodes[parent]['at']) if parent else base
        o=objects[name]=kit.obj(name,p,at=at(*delta),parent=objects.get(parent))
        me=o.data
        # Orient each closed shell independently, including mirrored bores.
        adjacent=[[] for v in me.vertices]
        for face in me.polygons:
            for j in face.vertices:
                adjacent[j].append(face.index)
        seen=set()
        me.calc_loop_triangles()
        volume=[0.]*len(me.polygons)
        for t in me.loop_triangles:
            a,b,c=[me.vertices[j].co for j in t.vertices]
            volume[t.polygon_index]+=a.dot((b-a).cross(c-a))
        for face in me.polygons:
            if face.index in seen:
                continue
            todo=[face.index]
            group=set()
            while todo:
                i=todo.pop()
                if i in group:
                    continue
                group.add(i)
                for j in me.polygons[i].vertices:
                    todo.extend(adjacent[j])
            seen.update(group)
            if sum(volume[j] for j in group)<0:
                for j in group:
                    me.polygons[j].flip()
        for v in me.vertices:
            v.co*=.001
        me.update()
        count=sum(len(f.vertices)-2 for f in o.data.polygons)
        if count>node['most'] or name=='Arm_R':
            print(name,count,node['most'],flush=True)
    kit.export(MODEL)
    print(kit.triangles(),(kit.OUT/(MODEL+'.glb')).stat().st_size,flush=True)


def pictures():
    import subprocess
    folder=HERE/'work'/'side_arm'
    folder.mkdir(parents=True,exist_ok=True)
    kit.reset()
    bpy.ops.import_scene.gltf(filepath=str(kit.OUT/(MODEL+'.glb')))
    scene=bpy.context.scene
    for o in scene.objects:
        o.hide_render=o.name.endswith('_L')
    bpy.ops.mesh.primitive_plane_add(size=300)
    floor=bpy.data.materials.new("Floor")
    floor.diffuse_color=(.43,.43,.43,1)
    bpy.context.object.data.materials.append(floor)
    scene.world=bpy.data.worlds.new("Sky")
    scene.world.use_nodes=True
    sky=scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value=(.85,.89,.96,1)
    sky.inputs["Strength"].default_value=.82
    scene.view_settings.exposure=.15
    scene.view_settings.look="AgX - Medium High Contrast"
    bpy.ops.object.light_add(type='SUN')
    sun=bpy.context.object
    sun.rotation_euler=(.4,.55,-.3)
    sun.data.energy=3.1
    sun.data.angle=.24
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    cam.data.clip_start=.005
    scene.render.engine='CYCLES'
    scene.cycles.samples=6
    scene.cycles.max_bounces=4
    scene.cycles.use_denoising=True
    scene.render.resolution_percentage=100
    scene.render.resolution_x=900
    scene.render.resolution_y=900
    scene.render.image_settings.file_format='PNG'
    files=[]

    def frame(eye,target,width):
        cam.location=eye
        direction=Vector(target)-Vector(eye)
        cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
        cam.data.lens=cam.data.sensor_width*direction.length/width
        files.append(str(folder/f'view{len(files)+1}.png'))
        scene.render.filepath=files[-1]
        bpy.ops.render.render(write_still=True)

    frame((2.3,4.5,2.6),(.9,3.45,2.2),1.16)
    frame((1.55,2.76,2.55),(.863,3.055,2.255),.38)
    frame((-.1,3.9,2.45),(.85,3.45,2.2),1.24)
    for name,node in nodes.items():
        if name.endswith(('627_R','640_R')):
            move=node['move']
            bpy.data.objects[name].location+=Vector(move.get('shut',(move.get('x',0),move.get('s',0),0)))
    frame((-.25,4.13,2.92),(.47,3.45,2.365),.84)
    frame((.78,3.60,2.65),(.364,3.32,2.418),.26)
    frame((.16,3.10,1.79),(.825,3.302,2.11),.55)
    subprocess.run(['magick','(',*files[:3],'+append',')','(',*files[3:],'+append',')','-append','-resize','1800x1200',
                    '-quality','94',str(folder/'sheet.jpg')],check=True)



if __name__=="__main__":
    if "--pictures" in sys.argv:
        pictures()
    else:
        build()
