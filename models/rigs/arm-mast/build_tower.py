"""Arm mast stationary steelwork, travelling ballast and one pitch of leaf chain."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, sin, tau
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location("rig_kit", HERE.parents[1] / "rig-kit/build.py")
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
kit.OUT = HERE / "output"
MAST = kit.rot((1, 0, 0), -90)
X, F, H = (1, 0, 0), (0, 1, 0), (0, 0, 1)
BACK = (0, -1, 0)
S, D, M, G = "slate", "deep_slate", "steel", "graphite"
SIDES = (-1, 1)


def at(x, f, h):
    return (x, h, -f)


def anchor(p, x, f, h):
    p.rod(M, (x, f, h-.001), (x, f, h+.007), .033, 8)
    p.bolt((x, f, h+.007), H, .025, .024)
    p.rod(G, (x, f, h+.03), (x, f, h+.038), .014, 8)


def deck(p):
    for a, b, c, d in [(-1.66, -.002, -1.80, -.302), (.002, 1.95, -1.80, -.302),
                       (-1.66, -.002, -.298, 1.2), (.002, 1.95, -.298, 1.2),
                       (-1.02, 1.02, -2.55, -1.804)]:
        p.span(D, (a, c, 0), (b, d, .02), .003)
        for x in (a+.065, b-.065):
            for f in (c+.065, d-.065):
                p.rod(M, (x, f, .017), (x, f, .021), .018, 8)


def column(p, s):
    x = s*.52
    p.box(G, (s*.63, -1.68, .03), (.68, .74, .02), .003)
    p.box(S, (s*.63, -1.68, .06), (.70, .76, .04), .004)
    for f in (-1.355, -1.99):
        for u in (.4, .63, .89):
            anchor(p, s*u, f, .08)
    for f in (-1.70, -1.50):
        p.prism(S, [(s*u, h) for u, h in [(.695,.079), (.95,.079), (.95,.10),
                                         (.70,.80), (.695,.80)]], 'y', f-.02, f+.02, .003)
    outline = [(x+u, -1.60+v) for u,v in
               [(-.18,-.18), (-.16,-.20), (.16,-.20), (.18,-.18),
                (.18,.18), (.16,.20), (-.16,.20), (-.18,.18)]]
    for lo, hi in ((.079,5.249), (5.251,8.50)):
        p.prism(S, outline, 'z', lo, hi, .003)
    for h, w, height in ((.83,.15,.19), (5.25,.36,.32)):
        p.box(D, (s*.707, -1.60, h), (.016,w,height), .003)
        p.box(D, (x, -1.807, h), (w-.01,.016,height), .003)
        for i in SIDES:
            for j in SIDES:
                z = h+j*(height/2-.035)
                p.bolt((s*.715,-1.60+i*(w/2-.035),z), (s,0,0), .015, .005)
                p.bolt((x+i*(w/2-.04),-1.815,z), BACK, .015, .005)


def rail(p, s):
    x = .52*s
    for lo, hi in ((.45,3.048), (3.052,5.698), (5.702,8.36)):
        p.box(M, (x,-1.387,(lo+hi)/2), (.05,.026,hi-lo), .002)
        p.box(M, (x,-1.357,(lo+hi)/2), (.10,.034,hi-lo), .003)
        for h in (lo+.08,(lo+hi)/2,hi-.08):
            p.rod(G, (x,-1.345,h), (x,-1.339,h), .012, 8)
    p.box(D, (x,-1.37,.173), (.17,.06,.07), .004)
    p.lathe("rubber", (x,-1.37,.207), H, [(0,.03),(.115,.03),(.123,.024)], 12)
    for i in SIDES:
        p.bolt((x+i*.059,-1.34,.173), F, .014, .009)

    # Extrude the side elevation with a narrow chamfer down each front arris.
    levels = [(.45, -1.37)]
    for k in range(31):
        h = .67+.25*k
        levels.extend([(h-.02,-1.37), (h-.0195,-1.385),
                       (h+.0195,-1.385), (h+.02,-1.37)])
    levels.append((8.36,-1.37))
    a, b = s*.405-.025, s*.405+.025
    # Keep the rear wall continuous. Only the front four vertices change
    # with each step, so the hidden back needs no subdivisions.
    mat = "ochre"
    if mat not in p.slots:
        p.slots.append(mat)

    def vertex(x,f,h):
        return p.bm.verts.new(kit.xyz(p.stack[-1] @ kit.Vector((x,f,h))))

    def face(vs):
        p.bm.faces.new(vs).material_index = p.slots.index(mat)

    rows = [[vertex(a,f-.0015,h),vertex(a+.0015,f,h),
             vertex(b-.0015,f,h),vertex(b,f-.0015,h)] for h,f in levels]
    for lower,upper in zip(rows,rows[1:]):
        for i in range(3):
            face([lower[i],lower[i+1],upper[i+1],upper[i]])
    ends = [[vertex(x,f,h) for x,f in ((b,-1.3985),(b-.0015,-1.40),
                                        (a+.0015,-1.40),(a,-1.3985))]
            for h in (.45,8.36)]
    for i in range(3):
        face([ends[0][i],ends[0][i+1],ends[1][i+1],ends[1][i]])
    for i in (0,1):
        face([end[3-3*i] for end in ends]+[r[3*i] for r in reversed(rows)])
    face(rows[0]+ends[0])
    face(rows[-1]+ends[1])


def raker(p, s):
    x = s*.52
    p.box(S, (x,-2.36,.055), (.36,.38,.07), .004)
    for i in SIDES:
        for j in SIDES:
            anchor(p, x+i*.138, -2.36+j*.135, .09)
    p.box(D, (x,-1.821,2.81), (.344,.046,.36), .004)
    for i in SIDES:
        for h in (2.69,2.93):
            p.bolt((x+.139*i,-1.844,h), BACK, .021, .015)
    p.prism(S, [(.088,-2.455),(.088,-2.269),(2.59,-1.799),
                (2.903,-1.799),(2.903,-1.92)], 'x', x-.10,x+.10,.008)
    for shape in [[(.089,-2.29),(.089,-2.19),(.46,-2.208)],
                  [(2.51,-1.844),(2.955,-1.844),(2.955,-1.941)]]:
        p.prism(S, shape, 'x', x-.018,x+.018,.003)


def beam():
    p = kit.Part()
    with p.frame(MAST):
        p.box(S, (0,-1.842,0), (1.33,.024,.224))
        for s in SIDES:
            p.box(S, (0,-1.89,s*.12), (1.33,.12,.02), .002)
            p.box(D, (s*.52,-1.815,0), (.35,.034,.29), .003)
            p.box(S, (s*.328,-1.896,0), (.019,.09,.222))
            for dx in (-.127,-.043,.043,.127):
                for j in SIDES:
                    p.bolt((s*.52+dx,-1.854,j*.069), BACK,.017,.012)
    return p


def crown(p):
    p.box(S,(0,-1.868,8.59),(1.56,.22,.18),.004)
    p.box(D,(0,-1.533,8.59),(.12,.466,.18),.004)
    p.rod(M,(-.324,-1.52,8.66),(.36,-1.52,8.66),.034,16)
    for s in SIDES:
        p.box(S,(s*.50,-1.537,8.59),(.56,.446,.18),.004)
        p.box(D,(s*.537,-1.615,8.494),(.524,.572,.036),.003)
        for x in (.494,.734):
            for f in (-1.415,-1.854):
                p.bolt((s*x,f,8.68),H,.024,.019)
        for x in (.04,.21):
            p.prism(D, [(8.569,-1.632),(8.569,-1.408),(8.703,-1.408),
                        (8.765,-1.465),(8.765,-1.575),(8.703,-1.632)],
                    'x',s*x-.028,s*x+.028,.006)
            p.rod("bronze",(s*x-.031,-1.52,8.66),(s*x+.031,-1.52,8.66),.05,16)
        for x in (.362,.702):
            p.bolt((s*x,-1.312,8.59),F,.022,.012)
    p.prism(S, [(8.574,-1.83),(8.574,-1.373),(8.736,-1.373),
                (8.815,-1.452),(8.815,-1.598),(8.71,-1.83)],'x',.24,.46,.01)
    p.lathe(D,(.455,-1.52,8.66),X,[(0,.119),(.018,.119),(.024,.11)],24)
    for i in range(6):
        t = tau*i/6
        p.bolt((.479,-1.52+.093*cos(t),8.66+.093*sin(t)),X,.012,.009)


def wheel():
    p = kit.Part()
    with p.frame(MAST):
        p.ring_solid(M,(0,0,0),X,[(-.04,.20),(-.032,.20),(-.032,.184),
                                  (.032,.184),(.032,.20),(.04,.20)],.15,28)
        # Keep the flange shoulders distinct from the running surface.
        for face in p.bm.faces:
            face.smooth = False
        p.rod(M,(-.04,0,0),(.04,0,0),.064,24)
        p.box(G,(0,0,.034),(.076,.017,.012))
        for i in range(3):
            with p.frame(kit.rot(X,i*60)):
                p.prism(M,[(-.156,-.014),(-.156,.014),(.156,.014),(.156,-.014)],
                        'x',-.017,.017,.003)
    return p


def power_pack(p):
    for s in SIDES:
        p.box(D,(s*.263,-2.27,.069),(.092,.514,.098),.004)
    p.box(S,(0,-2.27,.327),(.715,.46,.43),.012)
    p.box(D,(0,-2.27,.546),(.75,.49,.028),.003)
    p.box(S,(0,-2.27,.565),(.735,.477,.018),.003)
    for x in (-.331,0,.331):
        for f in (-2.467,-2.073):
            p.bolt((x,f,.574),H,.015,.011)
    # Rear service face and capped supply and return.
    p.box(D,(-.24,-2.507,.343),(.084,.024,.276),.004)
    p.box("bronze",(-.24,-2.522,.343),(.024,.012,.17),.003)
    for h in (.23,.456):
        p.bolt((-.24,-2.519,h),BACK,.013,.009)
    p.hexa("bronze",(.25,-2.50,.183),BACK,.027,.028)
    p.hexa(G,(-.092,-2.50,.18),BACK,.023,.033)
    for x in (.108,.236):
        p.hexa("bronze",(x,-2.04,.424),F,.036,.022)
        p.rod(G,(x,-2.019,.424),(x,-2.001,.424),.028,12)
    p.lathe(G,(-.251,-2.144,.57),H,[(0,.038),(.06,.038),(.06,.049),(.087,.049)],16)
    # Motor saddle, cooling fins, fan shroud and coupling.
    p.box(D,(-.061,-2.32,.628),(.30,.211,.112),.005)
    shaft = (-.318,-2.32,.791)
    p.lathe(S,shaft,X,[(0,.11),(.02,.137),(.094,.137),(.10,.118),(.391,.118),
                       (.404,.103)],24)
    p.rod(G,(-.328,-2.32,.791),(-.315,-2.32,.791),.09,24)
    for i in range(12):
        t = tau*i/12
        def fin(u,v):
            return (.791+u*cos(t)-v*sin(t), -2.32+u*sin(t)+v*cos(t))
        p.prism(D,[fin(.113,-.007),fin(.113,.007),fin(.135,.007),fin(.135,-.007)],
                'x',-.212,.058)
    p.rod(G,(.081,-2.32,.791),(.164,-2.32,.791),.076,24)
    p.box(S,(.229,-2.32,.79),(.16,.195,.19),.011)
    # Removable pump end plate, with a lead from the tank gland to the saddle.
    p.box(D,(.229,-2.422,.79),(.139,.014,.166),.003)
    for i in SIDES:
        for j in SIDES:
            p.bolt((.229+i*.048,-2.429,.79+j*.06),BACK,.012,.009)
    p.hexa("bronze",(.229,-2.429,.79),BACK,.031,.018)
    p.sweep("rubber",kit.fillet([(-.092,-2.526,.18),(-.145,-2.526,.18),
                                (-.145,-2.526,.634),(-.145,-2.411,.634)],.04,4),.012,12)
    p.rod(D,(.229,-2.32,.571),(.229,-2.32,.71),.043,16)
    p.lathe(D,(.229,-2.131,.573),H,[(0,.048),(.177,.048),(.188,.041)],16)
    p.hexa("bronze",(.229,-2.131,.761),H,.029,.021)
    p.hexa("bronze",(.23,-2.32,.882),H,.023,.056)
    p.rod(G,(.23,-2.29,.949),(.23,-2.356,.949),.061,24)
    p.rod(M,(.23,-2.355,.949),(.23,-2.36,.949),.049,16)
    p.rod(G,(.23,-2.361,.949),(.21,-2.361,.978),.004,8)


def copies(top, part, locations):
    first = None
    for name, pos in locations:
        if first is None:
            first = kit.obj(name, part, at=pos, parent=top)
        else:
            obj = bpy.data.objects.new(name, first.data)
            bpy.context.collection.objects.link(obj)
            obj.parent = top
            obj.location = (pos[0], -pos[2], pos[1])


def tower():
    p = kit.Part()
    with p.frame(MAST):
        deck(p)
        for s in SIDES:
            column(p,s)
            rail(p,s)
            raker(p,s)
        crown(p)
        power_pack(p)
    top = kit.obj("Tower",p,at=(0,0,0))
    copies(top, beam(), [(f"Beam_{i}", at(0,0,h))
                         for i,h in enumerate((.55,3.15,4.55,5.95,7.35),1)])
    copies(top, wheel(), [("Sheave_L",at(-.12,-1.52,8.66)),
                          ("Sheave_R",at(.12,-1.52,8.66))])


def weight():
    p = kit.Part()
    with p.frame(MAST):
        for i in range(8):
            p.box(D,(0,-.005,(i-3.5)*.172),(.47,.247,.172),.011)
        p.box(S,(0,0,-.716),(.52,.26,.068),.004)
        p.box(S,(0,.03,.708),(.52,.20,.064),.004)
        for a,b in ((-.26,-.155),(-.085,.085),(.155,.26)):
            p.span(S,(a,-.13,.676),(b,-.069,.74),.003)
        for s in SIDES:
            p.box(S,(s*.245,0,0),(.03,.179,1.39),.003)
            x = s*.189
            p.rod(M,(x,.125,-.754),(x,.125,.779),.016,12)
            p.bolt((x,.125,.74),H,.022,.029)
            for j in SIDES:
                p.box(S,(s*.285,0,j*.62),(.058,.188,.128),.009)
                p.box("bronze",(s*.324,0,j*.62),(.024,.17,.119),.003)
                p.bolt((s*.285,.094,j*.62),F,.017,.011)
                p.box(S,(s*.12+j*.041,-.109,.732),(.012,.097,.087),.003)
            p.rod(M,(s*.12-.052,-.13,.748),(s*.12+.052,-.13,.748),.013,12)
    kit.obj("Weight",p,at=(0,0,0))


def link():
    p = kit.Part()
    with p.frame(MAST):
        for i in range(5):
            x = (i-2)*.010
            w = .009 if i%2 == 0 else .008
            profile = [(-.05,-.007),(-.05,.007),(-.044,w),(0,.006),
                       (.044,w),(.05,.007),(.05,-.007),(.044,-w),
                       (0,-.006),(-.044,-w)]
            if i%2:
                profile = [pt for pt in profile if pt[0]]
            p.prism(M,profile,'x',x-.0047,x+.0047)
        p.lathe(M,(0,0,.04),X,[(-.03,.0098),(-.024,.0098),(-.024,.006),
                                (.024,.006),(.024,.0098),(.03,.0098)],8)
    kit.obj("Link",p,at=(0,0,0))


MODELS = {"mast_tower": tower, "mast_weight": weight, "leaf_link": link}
names = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(MODELS)
for name in names:
    kit.reset()
    MODELS[name]()
    kit.export(name)
