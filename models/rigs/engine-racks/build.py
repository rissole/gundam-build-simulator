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


def plate_rack():
    from seats import PLATES
    frame = Part()
    for side in (-1,1):
        frame.box('deep_slate',(.755*side,.026,0),(.132,.052,1.2),.006)
        frame.box('slate',(.755*side,.093,0),(.082,.082,1.16),.004)
        frame.box('slate',(0,.093,.395*side),(1.44,.076,.064),.004)
        for s in (-1,1):
            frame.box('slate',(.755*side,.060,.513*s),(.19,.016,.101),.002)
            for x in (-.07,.07):
                frame.anchor(.755*side+x,.068,s*.513)
    for i,(sx,sz) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):
        x,z = sx*.755,sz*.20
        turn(frame,'slate',(x,.134,z),Y,.15,.061,16)
        turn(frame,'steel',(x,.275,z),Y,.59,.022,16)
        turn(frame,'deep_slate',(x,.850,z),Y,.025,.042,16)
        bolt(frame,(x,.875,z),Y,.013)
        for j,(_,y) in enumerate(PLATES):
            # Flanged bushes above and below each swinging bearer.
            for h in (-.069,.002):
                turn(frame,'worn',(x,y+h,z),Y,.008,.042,16,.023)
            if j:
                turn(frame,'slate',(x,y+.01,z),Y,.081,.038,16,.023)
            arm = Part()
            paint = 'yellow' if j<3 else 'slate'
            turn(arm,paint,(0,-.06,0),Y,.061,.05,16,.024)
            arm.prism(paint,[(-sx*u,h) for u,h in
                             [(.036,-.058),(.355,-.038),(.373,-.025),(.373,-.012),(.036,-.012)]],
                      'z',-.031,.031,.003)
            arm.box('rubber',(-sx*(.32 if j%2 else .225),-.006,0),(.060,.012,.052),.002)
            obj('Rest%d%d'%(j,i),arm,(x,y,z))
    obj('PlateRack',frame)


def export(name, make):
    kit.OUT = KIT
    kit.reset()
    make()
    kit.bpy.context.view_layer.update()
    kit.export(name)
    print(name,kit.triangles())


if __name__ == '__main__':
    sys.path.insert(0,str(HERE))
    for name,make in [('engine_cart_pit',cart_pit),('engine_plate_rack',plate_rack)]:
        if '--' not in sys.argv or name in sys.argv:
            export(name,make)
