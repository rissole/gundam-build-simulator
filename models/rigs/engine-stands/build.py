"""Engine fixtures, in Godot metres. Run from the repository root."""
import sys
from pathlib import Path
from math import sin, cos, radians, sqrt

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'chamber-frames'))
from build import kit, Part, obj, V, rot, move, bolt, turn, X, Y, Z

OUT = HERE/'output'
# Machine origin is the hanging chamber axis. Block coordinates relative to its centre.
BLOCK = (-1.765, 0, 2.34)
XS = (-1.035, -.345, .345, 1.035)


def block():
    p = Part()
    p.box('deep_slate',(0,.02,0),(2.75,.04,.51),.007)
    for x in XS:
        with p.frame(move(x,0,0)):
            p.box('slate',(0,.054,0),(.325,.028,.42),.006)
            for a in (-1,1):
                for b in (-1,1):
                    p.anchor(.124*a,.068,.164*b)
                p.prism('slate',[(a*z,y) for z,y in [(.059,.068),(.142,.068),(.142,.10),(.078,.22),(.059,.22)]],
                        'x',-.009,.009,.002)
            p.box('slate',(0,.219,0),(.152,.302,.122),.008)
            for y in (.071,.367):
                for a in (-1,1):
                    p.rod('worn',(-.069,y,.061*a),(.069,y,.061*a),.004)
            p.box('slate',(0,.38,0),(.37,.02,.29),.004)
            for a in (-1,1):
                p.prism('slate',[(a*x,y) for x,y in [(.075,.25),(.163,.352),(.163,.371),(.075,.371)]],
                        'z',-.009,.009,.002)
    # Continuous rolled beam under all four receiver plates.
    for s in (-1,1):
        p.box('deep_slate',(0,.436,.103*s),(2.73,.092,.015),.002)
    p.box('slate',(0,.491,0),(2.75,.018,.414),.003)
    for x in XS:
        with p.frame(move(x,0,0)):
            p.box('deep_slate',(0,.521,0),(.446,.042,.396),.007)
            p.box('rubber',(0,.546,0),(.116,.008,.30),.001)
            for s in (-1,1):
                p.box('slate',(.133*s,.559,0),(.15,.034,.396),.003)
                p.box('rubber',(.109*s,.578,0),(.114,.004,.296),.001)
                p.box('rubber',(.055*s,.56,0),(.006,.036,.292),.001)
                p.box('rubber',(0,.561,.149*s),(.104,.038,.012),.001)
                p.box('slate',(0,.559,.1765*s),(.116,.034,.043),.002)
                for t in (-1,1):
                    bolt(p,(s*.183,.576,t*.16),Y,.013,.011)
            # Pointer inset at the key end.
            p.prism('steel',[(-.019,.187),(.019,.187),(0,.159)],'y',.575,.577)
    root = obj('AxleBlock',p,BLOCK)
    for i,x in enumerate(XS):
        obj('Shoulder%d'%i,at=(x,.58,0),parent=root)


def export(name, make):
    kit.OUT = OUT
    kit.reset()
    make()
    kit.bpy.context.view_layer.update()
    kit.export(name)
    print(name,kit.triangles())


if __name__ == '__main__':
    export('axle_block',block)
