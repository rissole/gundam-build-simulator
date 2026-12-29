"""Arm mast controls. Profiles and attachment points below are in millimetres."""
import sys
from math import pi, sin, cos, radians
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(s)
s.loader.exec_module(kit)
kit.OUT = HERE/"output"
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
O = (0,0,0)
G, R, S, D, A, B = 'graphite','rubber','steel','deep_slate','yellow','slate'


def node(name, p, at=O, parent=None):
    if p:
        for v in p.bm.verts:
            v.co *= .001
    return kit.obj(name, p, at=Vector(at)*.001, parent=parent)


def screw(p, pos, axis=X, r=2.5, h=1.6):
    p.hexa(S, pos, axis, r, h, embed=1.2)


def cushion(p, mat, levels, corner=5):
    # Rounded rectangular sections, locally compressed at the stitching.
    rings = []
    for z, lo, hi, w in levels:
        c = min(corner, (hi-lo)*.42, w*.65)
        rings.append([(x,y,z) for x,y in [
            (lo+c,-w),(hi-c,-w),(hi,-w+c),(hi,w-c),
            (hi-c,w),(lo+c,w),(lo,w-c),(lo,-w+c)]])
    p.loft(rings, mat, smooth=True)


def joint(p, end=None, thumb=False):
    # The fork plates straddle the following segment's trunnion.
    w = 14 if end is None else 16
    p.rod(S,(0,-w,0),(0,w,0),12.8,12)
    for sign in (-1,1):
        axis = (0,sign,0)
        if thumb or (end and end > 65):
            screw(p,(0,sign*w,0),axis,6,1.5 if end is None else 3)
        if end:
            outline = [(12.8*cos(i*pi/6),-end+12.8*sin(i*pi/6)) for i in range(6,19)]
            outline += [(8,-end+20),(-7,-end+19)]
            p.prism(S,outline,'y',*sorted((sign*13,sign*17.5)))
            screw(p,(0,sign*17.5,-end),axis,6,1.8)


def segment(name, parent, origin, length, thumb=False):
    p = kit.Part()
    joint(p,length,thumb)
    tip = length is None
    if tip:
        cushion(p,G,[(-9,-6,7,11),(-17,-11,10,15),(-23,-14,9,15),(-31,-10,6,12)])
        cushion(p,R,[(-21,-12,7,14),(-27,-16,10,15),(-35,-16,10,15),
                     (-40,-12,8,12),(-42,-7,4,8)])
        for z in (27,32,37):
            p.box(R,(-15,0,-z),(6,21,2.6))
        a,b,top,w = 16.6,36,13,14
    else:
        a,b = 16.6,length-16.6
        top,w = (18,17) if length>65 else (17,16)
        depth = 21 if length>65 else 19
        levels = [(-9,-6,7,11),(-a,-13,11,17),(-24,-depth,12,18)]
        for frac in ((.36,.64) if thumb else (.5,)):
            t = length*frac
            levels += [(-t+3,-depth,12,18),(-t,-depth+4,11,16),(-t-3,-depth,12,18)]
        levels += [(24-length,-depth,12,18),(-b,-13,11,17),(9-length,-6,7,11)]
        cushion(p,G,levels,6)
    mid = (a+b)/2
    p.box(A,((top+6)/2,0,-mid),(top-6,2*w,b-a),3)
    p.rod(S,(top+1,0,-a),(top+1,0,-b),2,12)
    p.prism(A,[(top-2,-5),(top+2,-5),(top+4,-3),(top+4,3),
               (top+2,5),(top-2,5)],'z',-mid-3,-mid+3)
    for sign in (-1,1):
        screw(p,(top,sign*(w-6),-mid+sign*(b-a)*.17))
    return node(name,p,origin,parent)


def finger(g,i,y):
    length = 73.32 if i in (1,4) else 78
    prefix = f"Finger{i}_"
    a = segment(prefix+'A',g,(9,y,-120),length)
    b = segment(prefix+'B',a,(0,0,-length),60)
    segment(prefix+'C',b,(0,0,-60),None)


def sleeve(p):
    p.lathe(R,O,Z,[(-12,50),(-5,54),(0,46),(5,54),(10,46),(15,54),
                   (20,46),(24,53),(26,51)],40)
    p.lathe(G,O,Z,[(25,49),(30,58),(70,58),(140,72),(180,72),
                   (240,80),(240,67),(190,64)],40)
    p.rod(R,(0,0,188),(0,0,191),66,40)
    p.ring_solid(S,O,Z,[(232,79.5),(238,81),(241,78)],66,40)
    for z,r,slope in [(100,64,.2),(203,75.067,2/15)]:
        p.ring_solid(A,O,Z,[(z-9,r+3-9*slope),(z+9,r+3+9*slope)],r-3,40)
        p.box(D,(r+3,0,z),(10,42,25),3)
        p.box(S,(r+8,0,z),(6,26,17),2)
        p.box(G,(r+11,0,z),(3,17,7),1)
        for y in [-16,16]:
            screw(p,(r+8,y,z))
    p.lathe(R,(0,-70,225),(0,-1,0),[(0,14),(10,14),(12,12),(23,12)],16)


def glove(left=False):
    p = kit.Part()
    sleeve(p)
    cushion(p,G,[(-105,-4,19,68),(-88,-37,27,82),(-73,-39,30,84),
                 (-68,-33,32,80),(-63,-39,32,84),(-33,-39,32,81),
                 (-26,-32,30,74),(-21,-36,29,71),(0,-28,23,47)],12)
    p.prism(D,[(-103,-76),(-103,76),(-90,86),(-21,86),(0,54),
               (0,-54),(-24,-86),(-90,-86)],'x',5,54,6)
    p.prism(A,[(-103,-80),(-103,80),(-37,80),(-11,57),(-11,-57),
               (-37,-80)],'x',39,71,5)
    for y in (-63,-21,21,63):
        p.prism(A,[(15,-103),(28,-110),(69,-101),(81,-84),(81,-47),
                   (68,-30),(51,-30)],'y',y-11,y+11,3)
        for z in (-80,-52):
            screw(p,(81,y,z),X,4,2.4)
        p.box(D,(11,y,-106),(21,25,17))
        for sign in (-1,1):
            p.rod(S,(9,y+sign*12,-120),(9,y+sign*18,-120),12.8,12)
    p.rod(D,(-6,65,-30),(-6,90,-30),16,16)
    p.rod(S,(-6,85,-30),(-6,100,-30),12,16)
    p.lathe(G,(69,0,-60),X,[(0,17),(15,15),(21,13)],16)
    g = node('Glove',p)
    lamp = kit.Part()
    lamp.lathe('lamp',O,X,[(-3,9),(3,9),(5,7)],16)
    node('Lens',lamp,(90,0,-60),g)
    node('Loom',None,(0,-82,225),g)
    for i,y in enumerate((-63,-21,21,63),1):
        finger(g,i,y)
    a = segment('Thumb_A',g,(-6,109.5,-30),105,True)
    segment('Thumb_B',a,(0,0,-105),None,True)
    if left:
        for o in bpy.data.objects:
            o.location.x *= -1
            if o.type == "MESH":
                for v in o.data.vertices:
                    v.co.x *= -1
                o.data.flip_normals()


def cradle(p,z,r):
    def channel(inner,outer,half,mat):
        def edge(d):
            return [(-d,1030)] + [(d*sin(i*pi/24),1020-d*cos(i*pi/24))
                                  for i in range(-12,13)] + [(d,1030)]
        p.prism(mat,edge(inner)+edge(outer)[::-1],'z',z-half,z+half)
    channel(r+6,r+17,18,B)
    channel(r+2,r+7,19.5,R)
    for sign in (-1,1):
        x = sign*(r+10)
        p.box(G,(x,1028,z),(12,16,34),4)
        screw(p,(x,1027,z-17),(0,0,-1),3,1.7)
    p.box(B,(0,(1901-r)/2,z),(82,115-r,36),5)
    for x in (-29,29):
        screw(p,(x,908,z-18),(0,0,-1),5,2)


def stand():
    p = kit.Part()
    p.box(D,(0,12.5,0),(185,25,240),4)
    for x in (-70,70):
        for z in (-93,93):
            p.rod(S,(x,24,z),(x,29,z),16,12)
            screw(p,(x,29,z),Y,11,11)
    for k in (-1,1):
        for offset in (-32,32):
            p.prism(B,[(42*k,22),(87*k,22),(87*k,30),(42*k,62)],
                    'z',offset-6,offset+6,2)
    p.box(B,(0,453,0),(90,860,90),5)
    p.box(D,(0,47,0),(103,44,103),4)
    p.box(D,(0,858,0),(99,91,103),4)
    p.prism(B,[(-325,877),(-310,866),(-127,844),(-65,802),
               (38,802),(38,905),(-325,905)],'x',-42,42,4)
    p.box(B,(0,898,-142),(96,14,365),3)
    for sign in (-1,1):
        for y in (830,878):
            for z in (-27,26):
                screw(p,(sign*49.5,y,z),(sign,0,0),6,3.5)
    cradle(p,-170,58)
    cradle(p,-280,72)
    p.lathe(S,(0,620,-43),(0,0,-1),[(0,26),(8,26),(13,20),(17,20)],16)
    p.lathe(R,(0,620,-55),(0,0,-1),[(0,16),(10,16),(18,13)],16)
    p.rod(R,(0,24,-45),(0,608,-45),9,16)
    for y in (75,315,580):
        p.box(B,(0,y,-48),(39,14,14),2)
        for x in (-14,14):
            screw(p,(x,y,-53),(0,0,-1),3,1.8)
    post = node('Stand',p)
    node('Mount_Glove',None,(0,1020,-120),post)
    node('Loom_Post',None,(0,620,-55),post)


if __name__ == "__main__" and "sheet" not in sys.argv:
    for n,f in [('mast_glove_r',glove),('mast_glove_l',lambda: glove(True)),
                ('mast_glove_stand',stand)]:
        kit.reset()
        f()
        kit.export(n)


def sheet():
    from array import array
    dest = HERE/'work/glove'
    dest.mkdir(exist_ok=True,parents=True)
    pixels = array('f',[0])*1800*1200*4
    views = [
        ((.85,-1.15,.65),.59,0),
        ((-.68,1,.39),.51,.52),
        ((-.67,1,.46),.46,1),
        ((-1,-.35,.39),.59,0),
        ((1,-.74,.54),.68,0),
        ((-.84,-1,.42),1.35,0)]
    for i,(eye,width,curl) in enumerate(views):
        for old in list(bpy.data.objects):
            bpy.data.objects.remove(old,do_unlink=True)
        kit.reset()
        scene = bpy.context.scene
        if i != 5:
            glove()
            for o in bpy.data.objects:
                if o.name.startswith('Finger'):
                    ratio = curl
                    if i == 1:
                        ratio += (.24,.07,-.08,-.22)[int(o.name[6])-1]
                    o.rotation_euler.z = radians(dict(A=66,B=90,C=84)[o.name[-1]]*ratio)
                elif o.name.startswith('Thumb'):
                    o.rotation_euler.z = radians((49 if o.name.endswith('A') else -70)*curl)
            g = bpy.data.objects['Glove']
            if i == 4:
                g.location = (0,.12,1.02)
                g.rotation_euler.z = pi
            else:
                g.location.z = .16
        if i >= 4:
            stand()
        bpy.context.view_layer.update()
        target = Vector((0,.14,1)) if i==4 else Vector((0,.10,.54))
        direction = Vector(eye).normalized()
        rot = (-direction).to_track_quat('-Z','Y')
        if i < 4:
            verts = [rot.inverted() @ (o.matrix_world @ v.co)
                     for o in scene.objects if o.type=='MESH' for v in o.data.vertices]
            target = rot @ Vector([(min(a)+max(a))/2 for a in zip(*verts)])
            width = 1.13*max(max(a)-min(a) for a in list(zip(*verts))[:2])
        bpy.ops.mesh.primitive_plane_add(size=12, location=(0,0,0))
        mat = bpy.data.materials.new('Floor')
        mat.diffuse_color = (.29,.31,.34,1)
        bpy.context.object.data.materials.append(mat)
        bpy.ops.object.camera_add(location=target+direction*4)
        cam = scene.camera = bpy.context.object
        cam.rotation_euler = rot.to_euler()
        cam.data.clip_end = 50
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = width
        bpy.ops.object.light_add(type='SUN')
        sun = bpy.context.object
        sun.rotation_euler = (-(rot @ Vector((-.65,.85,.72))+Vector((0,0,.55)))).to_track_quat('-Z','Y').to_euler()
        sun.data.energy = 3
        sun.data.angle = .25
        scene.world = bpy.data.worlds.new('Sky')
        scene.world.color = (.67,.76,.91)
        scene.view_settings.exposure = -.8
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.render.engine = 'CYCLES'
        scene.cycles.samples = 8
        scene.cycles.use_denoising = True
        scene.render.resolution_x = scene.render.resolution_y = 600
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = 'PNG'
        tmp = dest/'panel.png'
        bpy.context.view_layer.update()
        print('view',i,len(scene.objects),target,width,cam.location,flush=True)
        scene.render.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        tile = bpy.data.images.load(str(tmp),check_existing=False)
        data = array('f',[0])*(600*600*4)
        tile.pixels.foreach_get(data)
        for row in range(600):
            start = ((row+600*(1-i//3))*1800+600*(i%3))*4
            pixels[start:start+2400] = data[row*2400:(row+1)*2400]
        bpy.data.images.remove(tile)
        tmp.unlink()
    out = bpy.data.images.new('Sheet',1800,1200,float_buffer=True)
    out.pixels.foreach_set(pixels)
    scene.view_settings.view_transform = 'Standard'
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 95
    out.save_render(str(dest/'sheet.jpg'),scene=scene)


if 'sheet' in sys.argv:
    sheet()
