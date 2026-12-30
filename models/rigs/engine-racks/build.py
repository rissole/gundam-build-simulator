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
                # A millimetre proud: flush, the two paints would share a face.
                turn(lid,'worn',(x,-.004,z*s),Y,.005,.014,8)
            turn(deck,'worn',(x,-.004,.65*s),Y,.005,.014,8)
        obj('Cover%d'%int(s>0),lid)
        for x in (-.46,.46):
            with well.frame(move(x,0,s*.46)), deck.frame(move(x,0,s*.46)):
                turn(well,'deep_slate',(0,-3.53,0),Y,1.84,.119,24,.091)
                turn(well,'slate',(0,-1.79,0),Y,.09,.157,24,.118)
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
        frame.box('deep_slate',(.755*side,.010,0),(.132,.020,1.2),.003)
        frame.box('slate',(0,.0245,.395*side),(1.42,.047,.064),.004)
        for s in (-1,1):
            frame.box('slate',(.755*side,.028,.513*s),(.19,.016,.101),.002)
            for x in (-.056,.056):
                frame.anchor(.755*side+x,.036,s*.513)
    for i,(sx,sz) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):
        x,z = sx*.755,sz*.20
        turn(frame,'steel',(x,.018,z),Y,.45,.022,16)
        turn(frame,'deep_slate',(x,.466,z),Y,.015,.042,16)
        bolt(frame,(x,.481,z),Y,.011)
        for j,(_,y) in enumerate(PLATES):
            # Flanged bushes above and below each swinging bearer.
            for h in ((-.069,.002) if j<3 else (.002,)):
                turn(frame,'worn',(x,y+h,z),Y,.008,.042,16,.023)
            if j:
                turn(frame,'slate',(x,y+.01,z),Y,PLATES[j-1][1]-y-.079,.038,16,.023)
            arm = Part()
            paint = 'yellow' if j<3 else 'slate'
            turn(arm,paint,(0,-.06,0),Y,.061,.05,16,.024)
            arm.prism(paint,[(-sx*u,h) for u,h in
                             [(.036,-.058),(.355,-.038),(.373,-.025),(.373,-.012),(.036,-.012)]],
                      'z',-.031,.031,.003)
            arm.box('rubber',(-sx*(.32 if j%2 else .225),-.006,0),(.060,.012,.052),.002)
            obj('Rest%d%d'%(j,i),arm,(x,y,z))
    obj('PlateRack',frame)


def hand_rack():
    from seats import bays, pads
    frame = Part()
    # Five rear uprights carry two open cantilever tiers. Clear fronts for straight picks.
    for x in (-2.385,-1.015,.385,1.41,2.43):
        frame.box('deep_slate',(x,.02,0),(.108,.04,.68),.005)
        frame.box('slate',(x,.705,-.292),(.069,1.33,.068),.004)
        frame.box('worn',(x,1.373,-.292),(.074,.006,.073),.002)
        frame.prism('slate',[(-.26,.04),(-.26,.285),(-.216,.25),(-.092,.04)],'x',x-.009,x+.009,.002)
        for z in (-.07,.264):
            frame.anchor(x,.04,z)
        for y in (.46,1.15):
            frame.box('slate',(x,y-.105,-.012),(.06,.062,.498),.004)
            frame.prism('slate',[(-.26,y-.134),(-.26,y-.274),(.065,y-.134)],'x',x-.008,x+.008,.002)
            frame.box('deep_slate',(x,y-.103,-.252),(.086,.123,.014),.002)
            for h in (-.15,-.058):
                bolt(frame,(x,y+h,-.245),Z)
    for y in (.46,1.15):
        for z in (-.158,.181):
            frame.box('slate',(0,y-.049,z),(4.91,.05,.072),.004)
    for z in (-.16,.16):
        frame.box('slate',(0,.071,z),(4.91,.062,.074),.004)
    for uid,x,y,z,angle in bays():
        for s in (-1,1):
            for u in sorted({a for a,_ in pads(uid)}):
                X = x+s*u
                frame.box('worn',(X,y-.017,.011),(.078,.014,.399),.003)
                for w in (-.158,.155 if angle and u==.20 else .181):
                    bolt(frame,(X,y-.01,w),Y,.006,.004)
                contacts = [z+q for a,q in pads(uid) if u==a]
                frame.box('rubber',(X,y-.005,sum(contacts)/len(contacts)),
                          (.065,.01,max(contacts)-min(contacts)+.039),.002)
    # Two ties hold its end upright to the wall column's rear flange, clear over the kerb.
    for y in (.80,1.27):
        frame.box('slate',(2.43,y,-.357),(.069,.09,.062),.002)
        frame.box('deep_slate',(2.64,y,-.393),(.49,.09,.014),.002)
        bolt(frame,(2.43,y,-.258),Z)
        for x in (2.76,2.83):
            bolt(frame,(x,y,-.386),Z)
    obj('HandRack',frame)


def export(name, make):
    kit.OUT = KIT
    kit.reset()
    make()
    kit.bpy.context.view_layer.update()
    kit.export(name)
    print(name,kit.triangles())


if __name__ == '__main__':
    sys.path.insert(0,str(HERE))
    for name,make in [('engine_cart_pit',cart_pit),('engine_plate_rack',plate_rack),
                      ('engine_hand_rack',hand_rack)]:
        if '--' not in sys.argv or name in sys.argv:
            export(name,make)
