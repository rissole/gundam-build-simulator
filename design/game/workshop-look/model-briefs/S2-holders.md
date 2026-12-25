# Run S2: what holds the parts

Read [README.md](README.md) first; with it this brief is complete. RUN is `S2`, your script is `models/workshop/holders.py`. Size: about 35 steps.

Today parts lie loose on bare boards, long ones run through the shelves, and large ones stand on naked posts with yellow blocks. This run gives every part something shaped to hold it: slots for plates, bars that keep tall things in, long arms, saddles for round bars, and one low stand built from pieces for everything that is lifted by crane.

The sheet draws them on the shelving of run S1 (`models/workshop/output/`), or on its block-out while that isn't there. If `models/workshop/output/upright.glb` is missing, run `rough.py -- S1` first. Then view the block-out once: `rough.py -- S2`, `models/workshop/work/rough/S2.jpg`. **If S1's script `models/workshop/storage.py` is there,** take its post, slots and shelf lip as the family look: view `output/S1.jpg` once.

## Models

| Model | Times in the hall | Size, m | Triangles | Block-out | Shape it as |
| --- | --- | --- | --- | --- | --- |
| `stand_foot` *first* | 70 | 0.32 × 0.32, under 0.20 high | 520 | 360 | A post's foot like t1-style's "base plate" picture, the best known detail of this hall: grout pad, plate 26 thick with broken edges, four gussets, washers and nuts with the stud's end. The post, 0.12 square with its corners cut 10, slides in from above and must find its room empty |
| `stand_post` | 70 | 0.12 square, 1 high | 60 | 28 | The game stretches it to each height: a plain square tube with cut corners, every point on y 0 or y 1. Nearly right as it is |
| `stand_beam` | 60 | 1 long, 0.09 × 0.14 | 80 | 44 | The same, stretched along x: a rolled channel or I, clear flanges, a deep web |
| `stand_end` | 120 | 0.12 × 0.19, at most 0.03 thick | 160 | 124 | Where the beam meets the post: end plate, four bolts, a weld bead round the beam |
| `stand_head` | 40 | 0.24 square, 0.07 | 220 | 112 | The post's top: a stepped cap, a slate pan with a turned-up rim, in it a thick black pad with rounded edges. The part lies on y 0 |
| `stand_cup`, `stand_tilt` | 30 | 0.13 square, 0.05; pad 0.21 square | 220, 320 | 152, 252 | A pad that leans: four of them, each turned to the slope above it, cradle a rounded or sloping part. The cup is a turned socket on a plate; the pad has a ball below, a slate pan with ribs, thick rubber on top. The pad's origin is the ball's middle, and the game leans it by up to 30°: cup and pan must not meet |
| `stand_lip` | 40 | the same, with a stop to 0.07 above | 280 | 188 | The same head with a stop on its outer side: a bent plate with two ribs behind it and a rubber face. Four of them, turned to face each other, hold a part between them |
| `divider_48`, `_80`, `_166` | 300 | 0.007 × 0.568, as high as the name | 180 | 80, 92, 116 | A plate's neighbour in an upright slot: sheet steel with a rolled front edge and a big round front corner so that a hand can guide a plate in; windows to save weight, with rounded corners; a black rubber bead along the front edge and the foot. There are 7 mm of width in all, so no brackets: the bead at its foot grips the mat, and its back edge stands against the panel |
| `bar_40`, `_80`, `_160`, `_240` | 50 | 0.35, 0.75, 1.55 and 2.35 long, 0.042 high, 15 thick | 160 | 104 | Keeps tall parts from falling out. It lifts off: a flat steel bar with a rubber face behind, and at each end a flat hook that passes over the post's edge into its slot. Two neighbours share a slot, half each. The boxes for the hooks are in `BARS`' `joint` |
| `rack_strip` | 24 | 0.05 × 1.80, 15 thick | 820 | 560 | The post's face again, screwed to the back panel, with a slot every 40 for the arms: all 43 stay free |
| `rack_arm` | 180 | 0.044 × 0.56, 0.06 deep at the root | 260 | 120 | The trolley's arm, longer and stronger: a folded trough, deep at the root and thin at the tip, two claws into the strip's slots (their boxes are its `joint`), a rubber strip on top, a turned-up tip |
| `clip_arm` | 60 | for a card 114 × 38 | 110 | 96 | The card holder of a long-arm place: S1's frame, hung over the middle arm's tip |
| `saddle_60`, `saddle_200` | 90 | 0.09 and 0.21 wide | 160 | 100 | A V block for a round bar across the shelf, 60 and 200 across: cast or bent plate with a rib, rubber on both slopes, a wide foot with a rolled edge. The check rolls a bar in: it must just touch both slopes. Smaller and larger ones lie there too |

## In this run

- **It has to look able to carry five tonnes on four posts.** The stand is the thing nearest the spawn point: gussets run from load to load, plates are thick, nuts stand proud.
- **Pads and rubber are black, never yellow.** Yellow pads are what these replace.
- `stand_post` and `stand_beam` are stretched, so nothing that would show it may be on them: no bolts, no holes, no end caps. Detail belongs on foot, head and end plate.
- Order: `stand_foot`, `stand_head`, `stand_lip`, `stand_cup`, `stand_tilt`, `stand_end`, `stand_beam`, `stand_post`; `rack_arm`, `rack_strip`, `clip_arm`; dividers; bars; saddles.

## Done

`PASS S2, 20 models`, in at most 2 rounds after the first full sheet. Report as the README says.
