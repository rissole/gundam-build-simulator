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
| `stand_lip` | 40 | the same, with a stop to 0.07 above | 280 | 188 | The same head with a stop on its outer side: a bent plate with two ribs behind it and a rubber face. Four of them, turned to face each other, hold a part between them |
| `divider_48`, `_80`, `_166` | 300 | 0.007 × 0.568, as high as the name | 180 | 80, 92, 116 | A plate's neighbour in an upright slot: sheet steel with a rolled front edge and a big round front corner so that a hand can guide a plate in; windows to save weight, with rounded corners; a black rubber bead along the front edge and the foot. It stands on the shelf and touches the back panel: show how it is held at both |
| `bar_40`, `_80`, `_160` | 45 | 0.35, 0.75 and 1.55 long, 0.042 high, 15 thick | 140 | 56 | Keeps tall parts from falling out. It lifts off: a flat steel bar with a rubber face behind, and at each end a hook that drops into a pocket on the post. Thin, so its outline has to say it: a crank before each hook |
| `rack_strip` | 24 | 0.05 × 1.80, 15 thick | 460 | 344 | The post's slotted face again, screwed to the back panel, for the arms |
| `rack_arm` | 120 | 0.044 × 0.545, 0.06 deep at the root | 260 | 96 | The trolley's arm, longer and stronger: a folded trough, deep at the root and thin at the tip, two claws and a safety pin at the strip, a rubber strip on top, a turned-up tip |
| `saddle_60`, `saddle_200` | 90 | 0.09 and 0.21 wide | 160 | 100 | A V block for a round bar across the shelf, 60 and 200 across: cast or bent plate with a rib, rubber on both slopes, a wide foot with a rolled edge. The check rolls a bar in: it must just touch both slopes. Smaller and larger ones lie there too |

## In this run

- **It has to look able to carry a tonne.** The stand is the thing nearest the spawn point: gussets run from load to load, plates are thick, nuts stand proud.
- **Pads and rubber are black, never yellow.** Yellow pads are what these replace.
- `stand_post` and `stand_beam` are stretched, so nothing that would show it may be on them: no bolts, no holes, no end caps. Detail belongs on foot, head and end plate.
- Order: `stand_foot`, `stand_head`, `stand_lip`, `stand_end`, `stand_beam`, `stand_post`; `rack_arm`, `rack_strip`; dividers; bars; saddles.

## Done

`PASS S2, 16 models`, in at most 2 rounds after the first full sheet. Report as the README says.
