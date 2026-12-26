"""Hip receiver. Build with blender -b --factory-startup --python-exit-code 1 --python models/workshop/hip_grip.py

Single-node models at the centres of the corresponding workshop-layout solids.
Mount inside the existing body frame with no offset. The jaws, pins and levers
have three independent frames per station. Never bake their poses together.
The sheet shows the installed assembly, with left hooks locked and right parked.
"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import workshop as w

kit, Part, move, rot = w.kit, w.Part, w.move, w.rot
kit.OUT = HERE / 'output'
data = json.loads((w.ROOT/'game/workshop/assets/workshop-layout.json').read_text())['workshop']
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
SIGNS = (-1,1)


def crosshead(p, a, h, b):
    # Twin webs with collars over both columns and a full-depth
    # diaphragm behind each arm. Bottom flange lands at column height.
    for s in SIGNS:
        p.box('deep_slate',(0,s*(h-.024),0),(2*a,.048,2*b),.007)
        p.box('slate',(0,0,s*.143),(2*a-.032,2*h-.096,.028),.004)
        p.box('deep_slate',(s*(a-.012),0,0),(.024,.50,.568),.003)
        for x in (.83,1.53,2.23,3.20,3.86,4.42):
            p.box('slate',(s*x,0,0),(.022,.504,.54),.003)
        for x in (1.88,4.20):
            for end in SIGNS:
                p.box('slate',(x*s,0,end*.272),(.566,.504,.028),.006)
                for i in SIGNS:
                    for j in SIGNS:
                        p.bolt((x*s+i*.238,j*.194,end*.286),(0,0,end),.026,.014)
    for z in SIGNS:
        p.rod('graphite',(-4.4,.122,z*.20),(4.4,.122,z*.20),.019)


def arm(p,a,h,b):
    # Longitudinal shear webs, tapered lower returns and root doublers.
    # Keep the covers full length. The end plates sit between their returns.
    p.box('deep_slate',(0,h-.016,0),(2*a,.032,2*b),.006)
    p.box('deep_slate',(0,-h+.016,0),(2*a,.032,2*b),.006)
    for s in SIGNS:
        p.box('slate',(s*.116,0,0),(.028,2*h-.064,2*b-.072),.003)
        p.prism('slate',[(b-.54,.122),(b-.036,.122),(b-.036,-.122)],
                'x',s*.147-.017,s*.147+.017,.003)
        for z in (-1.39,-.72,0,.72,1.39):
            p.box('slate',(s*.161,0,z),(.062,.256,.021),.004)
        p.rod('steel',(s*.157,-.052,-b+.036),(s*.157,-.052,b-.036),.014)
        p.box('slate',(0,0,s*(b-.019)),(.438,.30,.034),.007)
        for x in SIGNS:
            for y in SIGNS:
                p.bolt((x*.183,y*.085,s*(b-.036)),(0,0,-s),.018,.014)


def head(p,a,h,b):
    # Cast saddle and opposed bearing caps on the common horizontal axle.
    p.box('deep_slate',(0,0,b-.024),(2*a,2*h,.048),.009)
    p.box('slate',(0,h-.019,-.024),(.424,.038,2*b-.048),.005)
    for s in SIGNS:
        p.prism('slate',[(-b,.122),(-b,-.012),(-.117,-.158),
                         (.16,-.158),(b-.048,-.09),(b-.048,.122)],
                'x',s*.122-.036,s*.122+.036,.008)
        n = (s,0,0)
        p.lathe('deep_slate',(s*.158,0,-.076),n,
                [(0,.145),(.014,.152),(.036,.152),(.040,.127)],24)
        p.lathe('steel',(s*.198,0,-.076),n,[(0,.096),(.010,.096),(.012,.082)],20)
        p.lathe('bronze',(s*.210,0,-.076),n,[(0,.055),(.008,.055),(.010,.045)],16)
        for y in SIGNS:
            for z in SIGNS:
                p.bolt((s*.194,.089*y,-.076+.089*z),n,.015,.014)
    p.rod('steel',(-.16,0,-.076),(.16,0,-.076),.088,16)


def nose(p,a,h,b):
    # Exact 140 x 330 horn seat. Recess the sides below the pad.
    p.prism('yellow',[(-b,h-.022),(-b,-.005),(-.072,-h),(b,-h),(b,h-.022)],
            'x',-a+.002,a-.002,.006)
    p.box('steel',(0,h-.011,-.025),(2*a,.022,.33),.001)
    for s in SIGNS:
        p.box('graphite',(s*(a-.004),-.005,0),(.008,.046,.18),.003)


def bracket(p,a,h,b):
    p.box('slate',(0,h-.018,0),(2*a,.036,2*b),.004)
    p.box('deep_slate',(0,-.018,b-.014),(2*a,2*h-.036,.028),.004)
    for s in SIGNS:
        p.prism('slate',[(-b,.044),(b-.028,.044),(b-.028,-h)],
                'x',s*.108-.014,s*.108+.014,.004)
        p.bolt((s*.065,-.018,b-.028),(0,0,-1),.016,.013)


def post(p,a,h,b):
    p.lathe('steel',(0,-h,0),Y,[(.002,.036),(.02,.036),(.024,.027),
            (2*h-.019,.027),(2*h-.015,.038),(2*h,.038)],16)
    p.lathe('deep_slate',(0,-h,0),Y,[(0,.04),(.048,.04),(.059,.031)],12)
    # The fixed keeper bears against the collar below the rotating bush.
    p.lathe('deep_slate',(0,-h+.154,0),Y,[(0,.031),(.008,.04),(.106,.04)],16)


def keeper(p,a,h,b):
    # Slot centred on the captive rod in the closed or rearward seat.
    x = .0075 if a>.03 else 0
    p.ring_solid('steel',(x,-h,0),Y,[(0,.020),(.006,.020),(2*h-.005,.020),(2*h,.019)],.016)
    if a>.03:
        p.box('slate',(-.021,0,0),(.023,2*h,.044),.003)
    else:
        for s in SIGNS:
            p.box('slate',(s*.020,0,0),(.010,2*h-.016,.037),.002)


def boss(p,a,h,b):
    p.ring_solid('yellow',(-.015,-h,0),Y,[(0,.029),(.008,.030),(.092,.030),(.10,.029)],.028)
    for s in SIGNS:
        p.box('yellow',(.018,0,s*.044),(.054,.094,.032),.004)


def finger(p,a,h,b):
    # Two webs leave the centre open around the retracting rod, 20 mm
    # from the heel. The rubber contact face is flush at the lower limit.
    for s in SIGNS:
        p.prism('yellow',[(-a,-.037),(a-.018,-.037),(a,-.011),
                           (a,.022),(a-.054,h),(-a,h)],
                'z',s*.040-.018,s*.040+.018,.004)
    p.box('deep_slate',(.018,0,0),(2*a-.076,.061,.047),.004)
    p.box('rubber',(.018,-h+.0065,0),(2*a-.076,.013,2*b),.002)
    p.ring_solid('steel',(-a+.020,-.037,0),Y,
                 [(0,.020),(.077,.020),(.079,.020),(.087,.020)],.016)


def pin(p,a,h,b):
    p.lathe('steel',(0,-h,0),Y,[(0,.009),(.005,.014),(.149,.014),
            (.151,.015),(.17,.015)],12)


def handle(p,a,h,b):
    p.rod('deep_slate',(0,h-.042,-b),(0,h-.042,b),.042,16)
    p.lathe('yellow',(0,-h,0),Y,[(0,.039),(.013,.046),(.028,.046),
            (.033,.032),(.153,.032),(.166,.044),(.178,.044),(.188,.023),(.21,.023)],16)
    for i in range(6):
        p.rod('graphite',(0,-h+.041+i*.018,0),(0,-h+.055+i*.018,0),.037,12)


def dowel(p,a,h,b):
    p.lathe('steel',(0,-h,0),Y,[(0,a),(.018,a),(.03,.022)],16)


def members():
    for row in data['solids']:
        code = row['id']
        if not code.startswith(('gantry_crosshead','gantry_arm_','gantry_bearing_','gantry_jaw_')):
            continue
        key = code.removeprefix('gantry_')
        if key.startswith('arm_'): key = 'arm'
        if key.startswith('bearing_'): key = key.split('_')[-1]
        if key.startswith('jaw_'): key = key.split('_',3)[3]
        model = {'keeper_open':keeper,'pin_rod':pin}.get(key,globals().get(key))
        assert callable(model),code
        name = 'grip_'+key
        if key=='finger':name += '_'+str(round(row['size'][0]*1000))
        flip = '_r_' in code and key in ('keeper','boss','finger')
        yield row,name,model,flip


def main():
    made = {}
    for row,name,build,flip in members():
        size = row['size']
        if name in made:
            assert all(abs(a-b)<1e-6 for a,b in zip(size,made[name]))
            continue
        kit.reset()
        p = Part()
        build(p,*(v/2 for v in size))
        node = w.obj(name,p)
        w.bpy.context.view_layer.update()
        for point in node.bound_box:
            assert all(abs(x)<=dim/2+.0001 for x,dim in zip(point,(size[0],size[2],size[1]))),(name,point)
        print(name,kit.triangles(),'triangles')
        kit.export(name)
        made[name]=size

    w._draw['reset'](False)
    for row,name,build,flip in members():
        xf = move(*row['position'])
        parent = row['parent']
        while parent:
            group = data['groups'][parent]
            # Open right, closed left. Exact stroke endpoints from hook_frames.
            if parent.startswith('gantry_jaw_r'):
                if parent.endswith('_lever'):xf = rot(Z,60) @ xf
                elif not parent.endswith('_pin'):xf = move(0,.10,0) @ rot(Y,90) @ xf
            xf = move(*group['position']) @ xf
            parent = group['parent']
        w._place(name,(0,0,0),kit.OUT,xf @ rot(Y,180 if flip else 0))
    views = [((5,14,20),(13,10.8,29),43),((10,11.94,25.6),(11,11.17,26.75),32),
             ((16.3,11.88,25.96),(14.84,11.15,26.93),35),((12,9.4,26.5),(11.2,10.58,27.68),40)]
    tiles = [(w._shot(eye,at,fov,(960,640)),(i%2*960,i//2*640))
             for i,(eye,at,fov) in enumerate(views)]
    w._board(tiles,(1920,1280),kit.OUT/'hip_grip.jpg')


if __name__=='__main__':
    main()
