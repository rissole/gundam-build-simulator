# Hinge frame: spine and cross beams

[spine.py](spine.py), [spine.csv](spine.csv). Pictures: [apart](spine-apart.jpg), [together](spine-together.jpg). 192 pieces, 62 part numbers (51 our own, 11 shared hardware), 14 pages, about 42 minutes, 3.1 t.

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
`spine.py strength` prints it, with the loads of [arms](arms.md): a booster of 3.7 t, 0.9 m from its post, on an arm of 1.0 t. That is 46 kN and 38 kNm a side, 35 kN across each eye. The lower beam's four plates are 690 MPa steel, everything else 355. Its section is taken every 10 mm with rails, holes and the deepest fields a model may cut; slanting ribs, webs and floor aren't counted.

| MPa | At rest | Three times | May be |
| --- | --- | --- | --- |
| Post, solid Ø0.16 | 95 | 286 | 355 |
| **Lower beam at the power tubes' holes, X 0.35: its hardest place** | 205 | 616 | 690 |
| Lower beam between the pads, X 0.59; at them, X 0.85; just beyond, X 1.05; fields cut | 187; 179; 142 | 562; 536; 426 | 690 |
| Rear plate's tabs, four from pad to eye: sheared; pressed against their slots | 54; 286 | 161; 859 | 400; 1035 |
| Front plate's tabs, the same | 32; 169 | 95; 506 | 400; 1035 |
| Upper beam at the pads | 98 | 294 | 355 |
| Spine box on the rig, a finished booster on each arm: both webs alone at Z 13.42, fields 7 deep on both faces | 40 | 121 | 355 |
| Spring shelf beside its cup, the drop beam landing on it alone | 54 | 161 | 355 |
| Upper hooks before the bolts: plate at the gusset's foot (27 kN each) | 86 | 259 | 355 |
| Hook finger; tenon with only two hooks carrying (62 kN each) | 20; 27 | 60; 81 | 355; 200 |

- **Eleven tabs along each long edge, not seven.** Two from pad to eye would have been pressed to 1,681 of 1,035: the plates would have slipped on each other. X 1.00 and 1.60 are new.
- **How deep a field may be** (`FIELD`, `INNER`, `FULL` in the script): from X 1.05 outward the front plate 8 in front and 4 behind, the rear 3 a face, top and bottom 4.5 a face; further in 4 and 3, 3, 3. **None from 0.26 to 0.44:** ribs may stand there, nothing is cut.
- **The spine's box** holds the beams apart and carries the drive; on the chest the pads take the boosters' pull at each beam. Its frame B depth is there for its look and is three times what it needs.
- Tabs and dowels must fit tightly: loose tabs would leave four separate plates.
- The upper hook would stand 362 if its gusset did nothing. The gusset is screwed down before the crane comes.

## Weights and lifts
Front plate 239 kg, rear 174, top 110, bottom 102, an eye 78, floor plate 29 (two hands, on the rig). All four plates hang on the crane; a hand holds none. **The rear plate's ribs put its middle 1 mm behind its own back face,** so it falls out of its notches when let go: the crane holds it until the top plate is on. The front plate's middle stays inside it.
The frame weighs 3.15 t, its middle at Y−1.72, Z 13.58. A web 270 kg, a side plate 129, the front plate 127, a corner plate 35 or 36, all on the crane; a shelf 26 (two hands), a rib 14. Hung with arms, engines, lower armour and drive it is a **9.6 t ride with its middle at (0, −2.04, 13.69).** No lifting points are drawn yet: whoever draws them puts them over that line, not over the spine's own middle 0.33 in front of it. No crane on the page has a rated load.

## Ready-made
Only the **grease nipple** (4): a sealed valve with ball and spring, 20 mm. Everything else is a plate, casting, forging, screw or ring the player fits. Bushes are over the size limit and are pressed in singly.

## Clashes with the README
1. **Wiring room** |X| 0.47..0.54 from Z 12.90 lies outside `spine()`, which is only 0.517 wide there and has its corner cut. Inside our plates it is free in full from Z 13.08; below that to |X| 0.494, Y−2.08.
2. **Beam room** reaches (0.46, −2.33) up to Z 14.86, but the outline tapers above Z 14.80. We keep the room free and leave the spine's back open above the cover's outer strips.
3. **Cross shaft:** inside the outline it leaves through the cut front corner (a long hole in the corner plate), just in front of the side plate, not through it.
4. The necks rise to Z 14.90 but the roof starts at Z 14.86, in front of Y−2.158: the necks must drop to the carriage behind that line.

## Not proved
Fatigue, screw preload, twist and shake in flight; the chest's pads themselves; tolerances over 5 m (the eyes should be bored in line after page 9). Neither crane nor rig has a rating to hold the weights against. The kit doesn't draw holes, so the pictures lay dark patches where they open.
Counts run over the brief: 192 pieces for 180, 62 part numbers for 35, with right and left plates counted apart.
