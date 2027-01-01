"""Bell stock in mm, +Z from the seating face.

blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/bell_hardware.py
"""
import math
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, 'models/boosters/src')
from pump_hardware import Part, ROOT, circlip, export_stock

NAME = 'boosters_bell_hardware'


def clip(spread):
    # 1.5 mm strip in the pin's 1.7 mm groove. Keep the neutral arc
    # length and both 1.5 mm plier holes as the tips spread past Ø16.
    circlip('R-16' + ('__spread' if spread else ''), 10.20 if spread else 9.55,
            1.95, 1.5, 9.55*math.radians(346), .75)


def gasket(name, inner, outer, sides, drawn):
    # Match the groove flats on the neck and collector, including their
    # azimuth. Both collector grooves are 4 mm deep (3.9 in the envelope).
    # Half counts only on the outer edge of each flat sealing band.
    p = Part(name, 'K.Rubber')
    d = (outer-inner)/4
    p.profile([(inner+d, 0, sides), (outer-d, 0, sides//2), (outer, 2, sides),
               (outer-d, 4, sides//2), (inner+d, 4, sides), (inner, 2, sides)])
    p.finish_mesh(drawn)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str((ROOT.parent/'kit/kit.blend').resolve())) as (_, dst):
        dst.materials = ['K.Chrome', 'K.Rubber']
    clip(False)
    clip(True)
    gasket('OR-898', 445, 449, 76, 64)
    gasket('OR-884', 440.2, 444, 76, 64)
    gasket('OR-1050', 522.5, 526.5, 84, 72)
    export_stock(NAME)


if __name__ == '__main__':
    main()
