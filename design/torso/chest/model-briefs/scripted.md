# The chest's parts that need no modeller

597 of 861 part numbers: 465 made by script from the design's own solids, 132 plain hardware. The same tool as the Astra runs builds, checks, places and exports them, so holes, seats and ways in are proven the same way. Lists: [model-runs.md](../model-runs.md), kept true by its script.

`blender --background --factory-startup --python models/chest/src/made.py -- FAMILY` makes one family: `models/chest/chest_FAMILY.blend`, `output/chest_FAMILY.glb` and a sheet with one small picture a type.

| Order | Family | Types | How | Needs |
| --- | --- | --- | --- | --- |
| 1 | Round | 125 | Solid from the design, outward edges broken by thickness, bores and cross holes cut in last | First version: 123 of 125 pass, picture below. Left: CH-154, CH-714 |
| 2 | Plain hardware | 132 | One generator from the number: socket-head screw with its recess, washer, nut, dowel, split pin, seal, bearing. Heads the player looks for are ochre | A look at one of each at 0.5 m; thread as a plain cylinder or a normal map (open) |
| 3 | Flat and straight | 260 | As round, plus: plates over 0.3 m get a 3 to 5 mm chamfer, bars and channels keep their mill radius inside | The biggest, CH-101, 102, 202, 221, 227, beside run 1's castings; any that looks like a plain box moves to an Astra run |
| 4 | Springs | 19 | Real coil: wire, diameter and length from the tube the design draws, turns from its page, ends closed and flat | Turn counts by hand from the pages, in one table |
| 5 | Toothed | 12 | Involute teeth on the drawn disc: tooth counts from the page | The same table; meshing pairs checked for overlap at rest |
| 6 | Cables, straps, wires | 33 | Swept along the design's own rods, corners rounded, a sag of at most 5 mm | Soft parts are checked at rest only |
| 7 | Mirrored lefts | 16 | The right one's finished mesh, mirrored, then checked as the left's own number | Runs 12 and 16 |

![Round parts, first version](round.jpg)

- **Round, still to do:** 18 types keep sharp edges because the check refused a broken one. Bronze, steel and rubber smaller than about 4 cm look hammered: the kit's surface picture is far too coarse for them, in this picture and perhaps in the game. Slim rods are hard to judge at this size.
- **Look first:** each family's sheet is looked at before the next family starts.
- **Budget:** 320 triangles for a part that comes in dozens, otherwise by how it is carried; screws 120. Every piece at its limit would make 1.9 million triangles in the finished chest; the plain solids come out at about a third of their limits, so expect 0.6 to 1 million. Not measured in the game yet.
- **What a script can't tell** is a part whose number covers two shapes, or a left and a right. The tool names them; they go back to Build Sequence.
