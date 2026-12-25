# Hinge frame: spine and cross beams

[spine.py](spine.py), [spine.csv](spine.csv). Pictures: [apart](spine-apart.jpg), [together](spine-together.jpg). 192 pieces, 62 part numbers (51 our own, 11 shared hardware), 14 pages, about 42 minutes, 2.8 t.

**How it carries the load.** Real aircraft pylons and crane jibs are built this way: thin plates on edge, held apart by diaphragms, shut into boxes. A booster hangs on an upright post through two **eyes**. Its weight stands on the lower eye; its wish to tip becomes a push on one eye and a pull on the other. Two box **beams**, 5 m wide, bring that to four **hooks** on the chest's pads. The **spine** ties the beams together and holds the drive between its two **webs**.

**On the rig.** It stands upright. The rig touches only the underside of the lower beam and the floor plate, Z 12.70 to 12.72; everything else is free. Nothing is turned over.

## Pages
| Page | Pieces | Control | Joint | What you see |
| --- | --- | --- | --- | --- |
| 1 First plate | 8 | Crane | Tab and slot | One long plate, then an open trough with six walls in it |
| 2 Lower beam | 14 | Bolts | Tapered dowels, long screws through the diaphragms | An eye slides into each end; the trough becomes a box |
| 3 Webs | 15 | Slide in | Notch, foot in a slot, cleats | Two uprights over 2 m tall rise from the beam |
| 4 Tubes and seats | 10 | Push in | Press fit and spring ring | You look right through the power tubes |
| 5 Shelves and ribs | 8 | Tab in | Tab and slot, fine thread | Shelves stick out both sides like branches |
| 6 Spine front | 15 | Bolts | Feet in slots, screws, spigot | The spine gets a front and two folded corners |
| 7 Side plates | 12 | Press | Plate over tabs, then screws | Six tabs come through flush: a box, open behind |
| 8 Upper beam | 17 | Crane | Four notches, dowels from behind | The second long plate rides in from the front: the frame has its shape |
| 9 Tie rods | 17 | Nuts | Rod, washer, nut | The front plate slides over four rods and is pulled shut |
| 10 Hinge bushes | 12 | Press | Press fit, grease nipple | Eight bronze rings, in line from top to bottom |
| 11 Pad hooks | 18 | Mallet | Tenon and drive-in wedge | Each blow pulls a hook tighter; a gusset then hides the wedge |
| 12 Back plates | 12 | Hang | Tongues, shoulder screws | The first armour colour; pads and bolt holes stay open |
| 13 Chin and roof | 22 | Quarter turn | Folded plates, lid on a pivot | The ends close; swing the lid once, then lock it |
| 14 Rear cover | 12 | Slide up | Screws | Everything you built inside goes behind one plate |

**Page 14 waits** for `gears`, `beam` and `lines`, with the beam parked up and the hand wheel not yet on. The cover comes in 0.28 low, under the parked beam, then rises so its open slots pass the two necks. Its long hole lets it rise past the wheel shaft; the wheel plate then leaves the round Ø0.10 opening.

**For the others.** `gears`: shaft seats bored Ø0.09 in the webs at |X| 0.20 to 0.245, a blind bore Ø0.07 for the front of the wheel shaft, four M12 threads in each web (Y−2.27 and −1.78, Z 13.28 and 13.74), two M12 in each lower eye's top.
`beam`: rod cups Ø0.04 at (±0.35, −2.04), foot at Z 13.15, rods dropped in through the roof: **our proposal, not an agreed number**. `lines`: tubes bored Ø0.16, Y−2.085 to −1.51; the chin and the floor's edge leave Ø0.195 round their ends for the port caps. `brow`: four M10 threads and a catch hole in the lower beam's bottom plate, from below. **The eight M24:** M24×100 fits all; Ø60 holes and open space let the wrench in from behind.

## Strength, by hand
Steel with 355 MPa yield. Each booster 2.5 t, 0.9 m from its post: 24.5 kN, 22 kNm, 20 kN across each eye. The frame with arms and drive is taken as 1.5 times this part's weight. `spine.py strength` prints it.

| Where | At rest | Three times |
| --- | --- | --- |
| Post, solid Ø0.16 | 55 MPa | 165 |
| Lower beam at the pads, weight and side push together | 79 | 238 |
| Upper beam at the pads | 56 | 169 |
| Upper hooks before the bolts: plate at the gusset's foot (19 kN each) | 61 | 183 |
| Same hook if its gusset did nothing, down to the tenon | 86 | 259 |
| Hook finger; tenon with only two hooks carrying (45 kN each) | 14; 20 | 43; 59 |
| Tabs that hold the lower beam's plates together, thinner rear plate, shear | 24 | 71 |

**No plate must be thicker.** The front plates and hooks need their 20 and 50 mm; the lower beam is the tightest, at two thirds of yield. Tabs and dowels must fit tightly: loose tabs would leave four separate plates.

## Ready-made
Only the **grease nipple** (4): a sealed valve with ball and spring, 20 mm. Everything else is a plate, casting, forging, screw or ring the player fits. Bushes are over the size limit and are pressed in singly.

## Clashes with the README
1. **Wiring room** |X| 0.47..0.54 from Z 12.90 lies outside `spine()`, which is only 0.517 wide there and has its corner cut. Inside our plates it is free in full from Z 13.08; below that to |X| 0.494, Y−2.08.
2. **Beam room** reaches (0.46, −2.33) up to Z 14.86, but the outline tapers above Z 14.80. We keep the room free and leave the spine's back open above the cover's outer strips.
3. **Cross shaft:** inside the outline it leaves through the cut front corner (a long hole in the corner plate), just in front of the side plate, not through it.
4. The necks rise to Z 14.90 but the roof starts at Z 14.86, in front of Y−2.158: the necks must drop to the carriage behind that line.

## Not proved
Fatigue, screw preload, twist and shake in flight; the chest's pads themselves; tolerances over 5 m (the eyes should be bored in line after page 9). The 2.8 t was not in the crane or rig sums. The kit doesn't draw holes, so the pictures lay dark patches where they open.
Counts run over the brief: 192 pieces for 180, 62 part numbers for 35, with right and left plates counted apart.

**Later:** a finished booster weighs about 3.6 t, not 2.5 t, and its arm 1.2 t. All figures above grow by 1.75 (35 kN an eye instead of 20), so the lower cross piece must be 690 MPa steel ([direction page](../direction.md#built-from-single-pieces)).
