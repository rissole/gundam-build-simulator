# The chest's parts that need no modeller

Which numbers still have no model: `python3 models/chest/src/still_open.py`, read from the exported models; with a family's name it lists each one. Kinds and lists: [model-runs.md](../model-runs.md). The same tool as the Astra runs checks, places and exports them.

`blender -b --factory-startup --python models/chest/src/made.py -- SET` makes one set: `models/chest/chest_SET.blend`, `output/chest_SET.glb` and a sheet with one small picture a type. With part numbers behind it, it only checks and draws those. Shapes are in `small.py`.

| Family | Numbers | State, 26 December | How |
| --- | --- | --- | --- |
| Screws, nuts, washers, dowels | 117 | Done: `models/hardware/output/chest.glb`, for the game's drawer and hand; a lighter one of each for a screw that is home | `models/hardware/src/hardware.py -- chest` |
| Split pins, spring rings, seals, bearings, grease nipple, lock pin | 36 | Done, SET `hardware`; OR-828 by Astra | Two half-round legs from an eye; rings with ears and plier holes; seals round, wide ones with a bead; balls and cage in an open groove |
| Flat and straight | 9 | Done, in Astra's `chest_flat_beams` and `chest_flat_lift` | |
| Springs | 19 | Done, SET `springs`; 957 by Astra in `chest_small_shapes` | Wound wire; thickness and turns in `COIL` in made.py; clock spring and lift spring as strips; 976 is a leaf |
| Round | 144 | Done: 142 in the sets `round_1` to `round_3`; 828 and 843 by Astra in `chest_small_shapes` | `formed` in made.py turns the outlines in `outlines.py` |
| Toothed | 10 | Done, SET `toothed` | Flanks in `gears.py`: each pinion's is what its wheel leaves free as both turn. That file, run by itself with Blender's Python, tells how deep a pair bites: under 0.1 mm |
| Cables, straps, wires | 34 | Done: 27 cables, SET `cables`; 7 straps, SET `straps` | `cables.py`: lines from the design's own rods, bends, bare ends, plugs. The run also checks cables against each other as they are made, every copy where it hangs. Straps: woven bands, sewn ends, steel hooks and plates; the reel's band is a real roll |
| Lifting eyes E-12020, E-16027 | 2 | Done: `eyes.py`, `chest_eyes.blend` | DIN 580: thread as drilled, shoulder, ring; an empty where the hook bears |
| Mirrored lefts | 72 | Come with their right ones; 976-L with the springs | |

**Teeth, counted in the design:** 407 27, 408 and 409 8 each, 410 28; 407 and 409 stand 78.5 apart, 410 and 408 80.5, so module 4.486 and 4.472. Sun gear 486-B 18, meshing with planet 486-A. Gear 615 16, racks 616 pitch 10. Sectors 770 and 788 are drawn without teeth; their small gears sit in the sensors 771 and 776.

![Round parts, the first of three sets](../../../../models/chest/output/chest_round_1.jpg)

- **Small and round:** bronze, steel and rubber smaller than about 4 cm look hammered: the kit's surface picture is far too coarse for them, in this picture and perhaps in the game. Slim rods are hard to judge at this size.
- **Look first:** each family's sheet is looked at before the next family starts.
- **Budget:** 320 triangles for a part that comes in dozens, otherwise by how it is carried; screws 500 in the hand, 76 when home. More for a bearing, where every ball shows (28 in the chest), and for a spring, 120 a turn. Every piece at its limit would make 1.9 million triangles in the finished chest; the plain solids come out at about a third of their limits, so expect 0.6 to 1 million. Not measured in the game yet.
- **What a script can't tell** is a part whose number covers two shapes, or a left and a right. The tool names them; they go back to Build Sequence.
