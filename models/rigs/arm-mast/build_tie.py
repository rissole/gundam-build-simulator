"""Build the tie and left rack in mast metres. Run with blender -b --python build_tie.py."""
import sys
from pathlib import Path
from math import pi, sin, cos
import bpy
from mathutils import Matrix
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_hooks import kit, MAST, at, X, Z, Y, S, B, D, G

kit.PALETTE["red"] = ("e13823", .1, .4, 0)
O = (0,0,0)


def drill(obj, centre, radius, depth):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=radius, depth=depth, location=centre)
    tool = bpy.context.object
    mod = obj.modifiers.new("Bore","BOOLEAN")
    mod.operation = 'DIFFERENCE'
    mod.use_self = True
    mod.object = tool
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool,do_unlink=True)


def stub(p):
    p.lathe(S,O,X,[(-.001,.035),(.030,.035),(.04,.025)],40)
    p.span(S,(.004,-.006,.023),(.036,.006,.041),.0008)


def bar():
    p = kit.Part()
    with p.frame(MAST):
        for x,angle in ((.04,180),(2.12,0)):
            with p.frame(Matrix.Translation((x,0,0)) @ kit.rot(Z,angle)):
                stub(p)
        for a,b in ((.04,.30),(1.93,2.12)):
            p.lathe(S,O,X,[(a,.05),(b,.05)],48)
        p.lathe(Y,O,X,[(.29,.075),(.295,.08),(1.935,.08),(1.94,.075)],64)
    root = kit.obj("Bar",p)
    for x in (.022,2.138):
        drill(root,(x,0,-.035),.00825,.020)


def seat():
    p = kit.Part()
    with p.frame(MAST):
        # Extrude the keyed socket, including the square shoulders of the slot.
        outline = []
        for i in range(65):
            a = .19+(2*pi-.38)*i/64
            outline.append((.0353*sin(a),.0353*cos(a)))
        outline.extend([(-.00665,.042),(.00665,.042)])
        def section(x,inner):
            if inner: return [(x,f,h) for f,h in outline]
            return [(x,.054*f/(f*f+h*h)**.5,.054*h/(f*f+h*h)**.5) for f,h in outline]
        p.loft([section(0,False),section(.043,False),section(.043,True),section(0,True)],B,closed=True)
        p.lathe(B,O,X,[(.0404,.05),(.047,.05),(.05,.047)],32)
        p.span(Y,(0,-.10,.08),(.10,.10,.10),.002)
        for sign in (-1,1):
            with p.frame(Matrix.Diagonal((1,sign,1,1))):
                p.prism(B,[(.008,.023),(.04,.023),(.095,.08),(.095,.083),(.008,.083)],'y',.034,.046,.002)
        p.ring_solid(B,(.018,0,0),Z,[(-.10,.017),(-.048,.017)],.01325,32)
    root = kit.obj("Seat",p)
    drill(root,(.018,0,-.05),.0083,.046)
    p = kit.Part()
    with p.frame(MAST):
        p.lathe(S,O,Z,[(-.039,.008),(.037,.008),(.04,.005)],24)
        p.rod("red",(0,0,-.035),(0,0,-.025),.013,24)
        p.lathe(Y,O,Z,[(-.060,.015),(-.058,.017),(-.036,.017),(-.035,.016)],24)
    kit.obj("Pin",p,at=at(.018,0,-.065),parent=root)


def foot(p,sign):
    rings = []
    for i in range(33):
        a = .012+(pi-.024)*i/32
        rings.append([(x,r*cos(a),sign*r*sin(a)) for x,r in
                      ((-.0225,.0503),(.0225,.0503),(.0225,.062),(.019,.065),(-.019,.065),(-.0225,.062))])
    p.loft(rings,Y)


def holder():
    p = kit.Part()
    with p.frame(MAST):
        foot(p,1)
        p.span(Y,(-.015,-.03,.056),(.015,.03,1.447),.003)
        c = (0,0,1.4796)
        p.ring_solid(Y,c,X,[(-.0225,.042),(-.019,.045),(.019,.045),(.0225,.042)],.029,32)
        p.ring_solid("bronze",c,X,[(-.0225,.03),(.0225,.03)],.0205,48)
        for x in (-.021,.014):
            p.span(Y,(x,-.073,-.006),(x+.007,-.054,.026),.001)
            p.span(Y,(x,.05,.014),(x+.007,.073,.029),.001)
        for f,h in ((-.066,0),(.066,.022)):
            p.rod(S,(-.023,f,h),(.023,f,h),.004,16)
    root = kit.obj("Holder",p)
    p = kit.Part()
    with p.frame(MAST):
        with p.frame(Matrix.Translation((0,.066,0))):
            foot(p,-1)
        p.span(B,(-.013,-.008,-.022),(.013,.011,.006),.002)
    kit.obj("Jaw",p,at=at(0,-.066,0),parent=root)
    p = kit.Part()
    with p.frame(MAST):
        p.prism(Y,[(h,f) for f,h in [(.008,.046),(-.005,.046),(-.005,-.004),(.001,-.014),
                   (.001,-.048),(-.012,-.048),(-.012,-.055),(.008,-.058)]],'x',-.012,.012,.001)
    kit.obj("Catch",p,at=at(0,.066,.022),parent=root)


def cuff(length):
    p = kit.Part()
    with p.frame(MAST):
        p.lathe(S,O,X,[(0,.016),(.004,.02),(length+.006,.02)],32)
        p.lathe(Y,(length,0,0),X,[(0,.048),(.002,.05),(.018,.05),(.02,.048)],32)
        p.sweep(G,kit.fillet(
                [(length+.018,-.032,0),(length+.072,-.032,0),(length+.072,.032,0),(length+.018,.032,0)],.014,4),.008,12)
    kit.obj("Pin",p)


def rack():
    root = None
    for label,h in (("Lower",1.05),("Upper",1.80)):
        p = kit.Part()
        with p.frame(MAST):
            p.box(B,(-.72,-1.54,h),(.04,.115,.125),.004)
            with p.frame(Matrix.Translation((-.74,-1.54,h)) @ kit.rot(Z,180)):
                stub(p)
        o = kit.obj(label,p,parent=root)
        drill(o,(-.758,-1.54,h-.035),.00825,.020)
        if root is None: root = o
    p = kit.Part()
    with p.frame(MAST):
        p.span(B,(-.724,-1.78,2.26),(-.701,-1.68,2.41),.003)
        p.span(B,(-.838,-1.763,2.40),(-.70,-1.413,2.42),.002)
        p.lathe(S,(0,-1.73,2.32),X,[(-.955,.015),(-.949,.019),(-.93,.019),
                (-.926,.018),(-.879,.018),(-.878,.019),(-.872,.019),(-.871,.018),
                (-.824,.018),(-.82,.019),(-.72,.019)],24)
    o = kit.obj("Ledge",p,parent=root)
    for f in (-1.58,-1.47): drill(o,(-.775,f,2.41),.021,.05)


for name,make in (("tie_bar",bar),("end_seat",seat),("bar_holder",holder),
                  ("cuff_pin_front",lambda:cuff(.47)),("cuff_pin_rear",lambda:cuff(.32)),("tie_rack",rack)):
    kit.reset()
    make()
    kit.export(name)
