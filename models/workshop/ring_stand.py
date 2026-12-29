"""WM1 ring positioner. Shop dimensions below in mm, relative to tilt centre."""
import importlib.util, sys
from pathlib import Path
from math import sin, cos, radians
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rig_kit", HERE.parent/"rig-kit"/"build.py")
kit = importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
Part, obj, V, rot, move = kit.Part, kit.obj, kit.V, kit.rot, kit.move
kit.OUT = HERE/"output"
kit.PALETTE["slate"] = ("5d6a78",) + kit.PALETTE["slate"][1:]
kit.PALETTE.update(worn=("6f777d", .8, .45, 0), marking=("9c701d", .05, .5, 0), stripe=("222526", .05, .5, 0))

X, Y = (1,0,0), (0,1,0)
dark, grey, bare, gold = 'deep_slate', 'slate', 'steel', 'yellow'


def mm(coords):
    return tuple(i/1000 for i in coords)


def plate(p, paint, edge, lo, hi, bevel=2, axis='z'):
    p.prism(paint, [mm(v) for v in edge], axis, lo/1000, hi/1000, bevel/1000)


def block(p, paint, a, b, bevel=2):
    p.span(paint, mm(a), mm(b), bevel/1000)


def turn(p, paint, axis, profile, n=24):
    p.lathe(paint, (0,0,0), axis, [mm(pair) for pair in profile], n)


def screw(p, pos, axis=Y, r=7, h=5):
    start = V(*mm(pos))
    normal = V(*axis)
    p.rod('worn', start-normal*.001, start+normal*.002, .00138*r, 10)
    p.hexa(bare, start+normal*.001, axis, r/1000, (h+1)/1000)


def circle(count, radius):
    for i in range(count):
        a = radians(360*i/count)
        yield radius*cos(a), radius*sin(a)


def foundation():
    p = Part()
    plate(p, dark, [(-240,-112),(-202,-150),(202,-150),(240,-112),
                    (240,112),(202,150),(-202,150),(-240,112)], -600,-586,3,'y')
    for x in (-201,201):
        for z in (-112,112):
            screw(p,(x,-586,z),Y,13,9)
    turn(p,bare,Y,[(-587,148),(-581,148),(-581,116),(-574,116)],24)
    for x,z in circle(5,134):
        screw(p,(x,-581,z),Y,6,4)
    return p


def swing():
    p = Part()
    turn(p,dark,Y,[(-576,114),(-571,114)],24)
    turn(p,gold,Y,[(-572,119),(-570,122),(-559,122),(-556,119)],24)
    block(p,gold,(-105,-557,-83),(66,-548,83))
    for x in (-77,36):
        for z in (-66,66):
            screw(p,(x,-548,z),Y,9,3)

    # Paired cheek webs between continuous rolled caps.
    inner = [(-32,-550),(-96,-543),(-188,-518),(-275,-477),(-354,-422),
             (-421,-355),(-475,-311),(-506,-301),(-562,-301),
             (-579,-296),(-588,-278),(-588,-25)]
    lip = [(-32,-560),(-99,-553),(-192,-528),(-280,-486),(-361,-430),
           (-428,-363),(-480,-321),(-506,-311),(-565,-311),
           (-586,-304),(-598,-280),(-598,-25)]
    outer = [(-93,-565),(-170,-565),(-223,-558),(-284,-538),(-345,-508),
             (-453,-428),(-558,-354),(-619,-298),(-635,-274),(-638,-248),(-638,-64)]
    rim = [(-93,-555),(-169,-555),(-221,-548),(-280,-528),(-340,-499),
           (-447,-420),(-552,-346),(-611,-291),(-625,-271),(-628,-248),(-628,-64)]
    plate(p,gold,inner+lip[::-1],-78,78)
    plate(p,gold,outer+rim[::-1],-79,79)
    web = [(-86,-549),(-188,-523),(-276,-481),(-358,-426),(-425,-359),
           (-477,-316),(-506,-306),(-564,-306),(-582,-300),(-593,-279),
           (-593,-26),(-633,-26),(-633,-248),(-630,-272),(-615,-295),
           (-555,-350),(-450,-424),(-342,-504),(-282,-533),(-222,-553),
           (-170,-560),(-86,-560)]
    for s in (-1,1):
        def rib(edge, z, width, paint=gold, bevel=2):
            plate(p,paint,edge,*sorted((s*z,s*(z+width))),bevel)
        rib(web,39,12,bevel=0)
        rib([(-125,-555),(-99,-543),(-18,-548),(-18,-553),(-100,-562)],30,11,bevel=0)
        rib([(-563,-307),(-617,-289),(-612,-297),(-554,-349),(-521,-325)],50,20,bevel=0)
        rib([(-348,-499),(-356,-493),(-324,-450),(-315,-456)],50,21,bevel=0)
        for y in (-104,-143):
            rib([(-629,y),(-597,y+18),(-597,y+2),(-629,y-16)],50,2,'stripe',0)
        for x,y,dx,dy in [(-558,-354,26,-18),(-520,-381,10,-7),(-619,-298,16,-15)]:
            rib([(x,y),(x+dx,y+dy),(x+dx+2,y+dy+2),(x+2,y+2)],76,3,'worn',0)

    turn(p,gold,X,[(-630,68),(-627,71),(-589,71),(-586,68)],24)
    turn(p,dark,X,[(-636,58),(-634,60),(-629,60)])
    turn(p,bare,X,[(-639,31),(-635,31)])
    for y,z in circle(4,46):
        screw(p,(-636,y,z),(-1,0,0),6,3)
    return p


def tilt():
    p = Part()
    turn(p,bare,X,[(-597,36),(-565,36)])
    turn(p,'worn',X,[(-579,59),(-577,63),(-571,63),(-570,59)])
    turn(p,grey,X,[(-572,50),(-549,50)])
    plate(p,grey,[(-43,0),(43,0),(44,-125),(57,-199),(57,-250),
                  (-57,-250),(-57,-199),(-44,-125)],-570,-550,3,'x')
    plate(p,grey,[(-570,-165),(-550,-165),(-550,-207),(-536,-211),
                  (-475,-222),(-78,-225),(-78,-258),(-477,-273),
                  (-534,-277),(-558,-268),(-570,-249)],-41,41,3)
    plate(p,grey,[(-536,-210),(-475,-219),(-64,-220),(-64,-229),
                  (-476,-228),(-536,-219)],-56,56)
    plate(p,grey,[(-558,-258),(-533,-268),(-477,-267),(-68,-252),
                  (-68,-261),(-476,-277),(-534,-279),(-558,-269)],-56,56)
    for s in (-1,1):
        plate(p,grey,[(-569,-123),(-558,-123),(-551,-208),(-463,-220),
                      (-487,-276),(-535,-278),(-559,-268),(-569,-249)],
              *sorted((s*40,s*60)),3)
        for x,y,length in [(-534,-278,18),(-508,-277,9)]:
            block(p,'worn',(x,y,min(57*s,60*s)),(x+length,y+3,max(57*s,60*s)),0)

    turn(p,grey,Y,[(-272,73),(-268,78),(-230,78),(-228,94),(-217,92)])
    turn(p,'graphite',Y,[(-218,69),(-210,69)])
    turn(p,bare,Y,[(-211,65),(-206,65)])
    for x,z in circle(4,81):
        screw(p,(x,-217,z),Y,5,4)
    return p


def finger(p):
    # Local +X runs outwards from the offset bore centre.
    plate(p,dark,[(26,-170),(337,-170),(402,-164),(460,-164),
                  (460,-184),(373,-193),(26,-197)],-23,23,3)
    plate(p,grey,[(39,-179),(363,-179),(432,-174),(431,-191),
                  (385,-197),(82,-206),(39,-206)],-9,9,0)
    plate(p,dark,[(25,-40),(115,-40),(232,-21),(232,21),(115,40),(25,40)],
          -196,-171,0,'y')

    # Saddle and two rails flank the moving jaw.
    plate(p,grey,[(387,-171),(421,-161),(482,-161),(478,-180),
                  (458,-191),(406,-191),(387,-184)],-32,32,3)
    for z in (-31,21):
        block(p,bare,(407,-169,z),(480,-152,z+10))
    block(p,dark,(420,-165,-22),(488,-149,22))
    block(p,'bronze',(463,-153,-21),(491,-147,21),1.5)
    block(p,'bronze',(439,-151,-21),(461,-125,21))
    block(p,'rubber',(460,-148,-20),(463,-126,20),1)
    block(p,'worn',(442,-127,19),(457,-125,21),0)
    block(p,'worn',(443,-127,-21),(453,-125,-19),0)
    p.rod(bare,(.397,-.165,0),(.488,-.165,0),.007,10)
    screw(p,(487,-165,0),X,6,3)


def chuck():
    p = Part()
    turn(p,dark,Y,[(-207,89),(-201,95),(-170,95),(-166,91)],24)
    turn(p,bare,Y,[(-167,63),(-163,63),(-161,60)])
    for angle in (45,165,285):
        with p.frame(move(-.018,0,0) @ rot(Y,angle)):
            finger(p)
    return p


kit.reset()
for name, make in [('Base',foundation),('Arm',swing),('Yoke',tilt),('Cradle',chuck)]:
    obj(name,make())
kit.bpy.context.view_layer.update()
kit.export("ring_stand")
