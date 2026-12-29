"""Build the three fixtures, in hall metres and Y up, from the repository root."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'chamber-frames'))
from build import kit, Part, obj, move, bolt, turn, Y, Z

KIT = HERE.parents[2]/'game/workshop/assets/rig-kit'


def cart_pit():
    well, deck = Part(), Part()
    # Give the 1400 mm chassis running clearance on all four faces.
    well.box('deep_slate',(0,-3.56,0),(1.48,.06,1.48),.003)
    deck.box('deck',(0,-.04,0),(1.4,.08,1.4),.004)
    for s in (-1,1):
        well.box('slate',(.725*s,-1.765,0),(.03,3.53,1.48),.002)
        well.box('slate',(0,-1.795,.725*s),(1.42,3.47,.03),.002)
        # Independent leaves travel north/south under the adjacent floor.
        lid = Part()
        lid.box('deck',(0,-.022,.354*s),(1.406,.044,.7),.003)
        for x in (-.65,.65):
            for z in (.052,.655):
                turn(lid,'worn',(x,-.004,z*s),Y,.004,.014,8)
            turn(deck,'worn',(x,-.004,.65*s),Y,.004,.014,8)
        obj('Cover%d'%int(s>0),lid)
        for x in (-.46,.46):
            with well.frame(move(x,0,s*.46)), deck.frame(move(x,0,s*.46)):
                turn(well,'deep_slate',(0,-3.53,0),Y,1.84,.119,24,.091)
                turn(well,'slate',(0,-1.79,0),Y,.09,.157,24,.091)
                turn(well,'rubber',(0,-1.701,0),Y,.018,.116,24,.09)
                for i in range(6):
                    with well.frame(kit.rot(Y,i*60)):
                        bolt(well,(.135,-1.70,0),Y)
                turn(deck,'steel',(0,-1.91,0),Y,1.79,.088,24)
                turn(deck,'slate',(0,-.124,0),Y,.045,.146,24)
    obj('Well',well)
    obj('Platen',deck,(0,-1.50,0))


def export(name, make):
    kit.OUT = KIT
    kit.reset()
    make()
    kit.bpy.context.view_layer.update()
    kit.export(name)
    print(name,kit.triangles())


if __name__ == '__main__':
    export('engine_cart_pit',cart_pit)
