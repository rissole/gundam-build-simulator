"""Right camera, duplicated as a unit for the other eye. Sections in mm."""
import sys
sys.path.insert(0, 'models/head/src')
from head import *
from mathutils.geometry import tessellate_polygon

r = Run('head_camera')


def ring(o, profile, sides):
    m = build(('turn',(.30,.41,16.36),(0,1,0),
               [(x*.001,y*.001) for x,y in profile],sides),r.parts[o.name].home)
    r.swap(o,m)
    r.holes(o)


def finish(o, count):
    if triangles(o.data) <= count:
        return
    mod = o.modifiers.new('Turned stock', 'DECIMATE')
    mod.ratio = count/triangles(o.data)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)


def glass(o):
    finish(o,680)


def retainer(o):
    ring(o,[(117.2,77.2),(128,77.2),(128.5,76.7),(128.5,75.4),
            (128.1,75),(117.2,75)],48)


def diffuser(o):
    ring(o,[(108,94.7),(122.2,94.7),(122.2,97.2),(123.4,97.2),
            (125.4,95.2),(125.4,85.4),(123.4,83.4),(122.2,83.4),
            (122.2,85.9),(108,85.9)],34)


def rim(o):
    ring(o,[(108,99.05),(119,102.8),(125,102.8),(129.5,98),(129.5,95.2),
            (127.8,93.5),(125.6,93.5),(125.6,97.7),(108,97.7)],38)


def turn_stock(o, profile, sides):
    return build(('turn',(.30,.41,16.36),(0,1,0),
                  [(x*.001,y*.001) for x,y in profile],sides),r.parts[o.name].home)


def drill(o, omit=()):
    # Keep both levels of a counterbore and the true depth of its seat.
    p=r.parts[o.name]
    tools=[]
    for i,c in enumerate(bores(p.piece)):
        if i in omit:
            continue
        if c[0]=='turn':
            c=(*c[:4],8)
        tools.append(build(c,p.home,True))
    r.cut(o,*tools)
    # Discard coplanar boolean seams, keeping every shoulder.
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm,angle_limit=.0002,verts=bm.verts,edges=bm.edges)
    bmesh.ops.dissolve_degenerate(bm,dist=.000001,edges=bm.edges)
    # A circular well cut through an annular face can leave unused
    # vertices where the radial face seams met its straight sides.
    straight = [v for v in bm.verts if len(v.link_edges)==2 and
                v.calc_edge_angle(0)>math.pi-.0005]
    if straight:
        bmesh.ops.dissolve_verts(bm,verts=straight)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def carrier(o):
    # The shallow wiper groove is part of the turning, before drilling.
    profile=[(90.2,97.6),(122,97.6),(122,95.1),(98.5,95.1),
             (98.5,94.0),(93.7,93.6),(93.7,87.3),(98.5,86.9),
             (98.5,85.7),(122,85.7),(122,83.3),(98.5,83.3),
             (98.5,84.4),(93.5,84.4),(93.5,83.3),(90.2,83.3)]
    r.swap(o,turn_stock(o,profile,32))
    drill(o,(4,))


def cap(o):
    # Connect each landing directly to its neighbours. No radial seams
    # across the screw wells. The pilot keeps its full 32 stations.
    bm=bmesh.new()
    def loop(y,rad,n,x=0,z=0,phase=0):
        def at(a):
            return r.local(o,(.3+.001*(x+rad*math.cos(a)),.41+.001*y,
                              16.36+.001*(z+rad*math.sin(a))))
        return [bm.verts.new(at(phase+math.tau*j/n)) for j in range(n)]
    def floor(outer,*holes):
        rows=[outer]+[row[::-1] for row in holes]
        flat=[v for row in rows for v in row]
        polygons=[[Vector((v.co.x,v.co.z,0)) for v in row] for row in rows]
        for tri in tessellate_polygon(polygons):
            bm.faces.new([flat[i] for i in tri])
    def shoulder(a,b):
        for i in range(len(a)):
            bm.faces.new([a[i-1],a[i],b[i],b[i-1]])
        return b
    rim=loop(-100,95.2,24)
    back=shoulder(rim,loop(-106,95.2,24))
    front_holes=[]
    rear_holes=[]
    for a in map(math.radians,D.camera.S4):
        centre=(89.3*math.cos(a),89.3*math.sin(a),a)
        def well(y,rad):
            return loop(y,rad,7,*centre)
        hole=well(-100,3.1)
        front_holes.append(hole)
        shaft=shoulder(hole,well(-104.2,3.1))
        land=shoulder(shaft,well(-104.2,5.79))
        rear_holes.append(shoulder(land,well(-106,5.79)))
    pilot=loop(-100,81.65,32)
    floor(rim,pilot,*front_holes)
    lip=shoulder(pilot,loop(-97,81.65,32))
    land=shoulder(lip,loop(-97,76.15,32))
    floor(shoulder(land,loop(-100,76.15,32)))
    # Draw the free ring tips in, keeping the roots at their full width.
    for radius,n in ((66,12),(48,12),(30,10)):
        base=loop(-106,radius+4,n)
        floor(back,base,*rear_holes)
        rear_holes=[]
        high=shoulder(base,loop(-112,radius+3.3,n))
        inner=shoulder(high,loop(-112,radius+.7,n))
        back=shoulder(inner,loop(-106,radius,n))
    floor(back)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    mesh=bpy.data.meshes.new('Turned rear cover')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    r.swap(o,mesh)


def cast(o):
    # Continuous lathe section. Relieve the lower sector of all thirteen
    # fins to the same line, leaving the running surface of the saddle.
    # Use fewer angular stations on the cooling bank than on the pilot
    # and lip. Each rib closes against the same two vertical end faces.
    profile=[(-94,95.45)]
    # Draft both sides of each fin. The saddle floor and the square
    # lands either side of the bank retain their full widths.
    for i in range(13):
        y=-90+i*12
        profile.extend([(y,95.45),(y+.45,101.15),(y+2.55,101.15),(y+3,95.45)])
    profile.append((64,95.45))
    p=r.parts[o.name]
    add=D.solids(p.piece)[0]
    def point(a,y,rad):
        return r.local(o,(.3+.001*rad*math.cos(math.radians(a)),
                          .41+.001*y,16.36+.001*rad*math.sin(math.radians(a))))
    bm=bmesh.new()
    angles=[-53,-35,-17,0,18,36,54,72,90,108,126,144,162,180,197,215,233]
    low=[233+74*i/8 for i in range(1,8)]
    def row(at,y,rad):
        return [bm.verts.new(point(a,y,rad)) for a in at]
    def bridge(a,b,closed=True):
        for i in range(int(not closed),len(a)):
            bm.faces.new([a[i-1],a[i],b[i],b[i-1]])
    bank=[row(angles,y,rad) for y,rad in profile]
    for a,b in zip(bank,bank[1:]):
        bridge(a,b,False)
    for i in range(1,len(bank)-1,4):
        for j in (0,-1):
            bm.faces.new([bank[t][j] for t in range(i,i+4)])
    lower=[]
    for i in (0,-1):
        lower.append(row(low,profile[i][0],95.1))
    bridge(lower[0],lower[1],False)
    for j,k in ((-1,0),(0,-1)):
        bm.faces.new([lower[0][k],lower[1][k]]+
                     [bank[t][j] for t in reversed(range(len(bank)))
                      if t%4 in (0,1)])
    # Step promptly back to the accurately turned wall for the eight
    # axial screws and the four radial screws behind the front shoulder.
    rear=bank[0]+lower[0]
    front=bank[-1]+lower[1]
    # Transition collars are short and share the cooling bank's stations.
    line=[(66,95.1),(83,95.1),(83,98.6),(90,98.6),(90,85.6),
          (70,85.6),(70,84.6),(-100,84.6),(-100,95.1),(-96,95.1)]
    circles=[row([i*360/32 for i in range(32)],y,d) for y,d in line]
    for a,b in zip(circles,circles[1:]):
        bridge(a,b)
    for end,band in ((circles[0],front),(circles[-1],rear)):
        # Stitch the 24 outside stations to the 32 seat stations in
        # angular order, triangulating only these two transition bands.
        end=end[-5:]+end[:-5]
        i=j=0
        while i<32 or j<24:
            a,b=end[i%32],band[j%24]
            if j==24 or (i<32 and (i+1)*11.25-56.25<(angles+low+[307])[j+1]):
                i+=1
                c=end[i%32]
            else:
                j+=1
                c=band[j%24]
            bm.faces.new([a,b,c])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    m=bpy.data.meshes.new('Fin bank')
    bm.to_mesh(m)
    bm.free()
    m.update()
    r.swap(o,m)
    r.join(o,*[build(c,p.home) for c in add[-2:]])
    drill(o)


for number,why in [(631,"ground optical surface"),(632,"threaded glass retainer"),(653,"optical coupling faces and light output")]:
    r.as_drawn(number,why)
for number,fn in [(631,glass),(632,retainer),(648,cast),(649,carrier),
                  (653,diffuser),(655,rim),(658,cap)]:
    r.shape(number,fn)
r.finish()
