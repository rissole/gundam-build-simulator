# Run 15a: the palm's wrist plate and posts

Self-contained with the shared pages that [hand.md](hand.md) names, and that page. RUN is `arms_palm_plate`.

**What it is.** The palm's frame: a flat plate that bolts to the wrist, and a side wall under each of two edges. The thumb is towards +Y, the heel of the hand towards −Y. Three numbers, one piece each.

**Look.** Excavator forging: few big shapes, ribbed bays and bosses, no scatter. The plate reads as a wrist flange, the thumb post as a gearbox, the heel post as a window frame. View `design/arms/parts/palm-apart.jpg` and `palm-together.jpg`.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 621 | Wrist plate | 1 | Frame | 1030 × 795 × 65 | 22 | 4200 | A ringed wrist seat, ribbed bays, two feet |
| 623 | Thumb post | 1 | Frame | 675 × 526 × 220 | 22 | 4400 | A side wall with the thumb's drive box on it |
| 622 | Heel post | 1 | Frame | 805 × 526 × 95 | 15 | 3400 | A forged window frame with one end turned in |

## Part by part

**621.** The plate is 24 thick: Z −5800 faces the wrist, Z −5824 faces into the palm. Two feet, 30 wide, run to Z −5865: at Y −500 to −470, and at Y 420 to 450. The posts screw to their outer sides.
- *Wrist face, Z −5800.* The wrist ball bears in the middle. Round it a ring groove, radius 230 to 248 about X 0, Y 0, 5 deep.
  - Field X 262 to 404, Y −236 to 240, 7 deep. A rib at Y 29 to 49 and a boss of radius 20 at X 321, Y 39 stay.
  - Field X −338 to −262, Y −240 to 330, 7 deep, rib Y 37 to 53.
  - Two long fields, 5 deep: X −330 to 410, Y −512 to −446; and X −205 to 410, Y 402 to 462. Each keeps ribs at X −98 to −82 and 172 to 188.
- *Palm face, Z −5824,* all 5 deep: a ring field, radius 50 to 110 about X 0, Y 0; X −335 to −225, Y −225 to 335, rib Y 37 to 53; X 110 to 400, Y 108 to 240, rib X 247 to 263.
- *Edges* 5, but 3 all along Y −550 and X 440. The bench holds both faces at X −145 to −95 and 215 to 265 (Y −550 to −520), and at X 410 to 440 (Y 70 to 130): no cut there.
- *Feet.* Break both long edges of each foot at Z −5865, or the check counts them square: 5 on the free sides (Y −470 and 420), 3 against the posts (Y −500 and 450).
- *Thin in the design:* the M10 holes at (269, −318) and (321, 39) stop 4 under the wrist face. The feet's screw holes stop 8 short of their free sides.

**623.** A wall at Y 450 to 480. On its inner side the drive box: X −230 to 210, Y 260 to 450, Z −6132 to −5868.
- *Wall, both faces,* three fields each, 7 deep on Y 480 and 6 deep on Y 450: X 389 to 426, Z −6230 to −5975; X 225 to 395, Z −5946 to −5876; X 268 to 395, Z −6316 to −6262. On Y 450 only, one more: X −221 to −189, Z −6320 to −6150, 6 deep.
- *Drive box,* one field on each of four faces, each split by a rib 16 wide:
  - Y 260: X −8 to 120, Z −6095 to −5892, 8 deep, rib Z −6008 to −5992;
  - Z −6132: X −212 to 192, Y 298 to 438, 10 deep, rib X −10 to 6; and Z −5868: X −212 to 192, Y 275 to 412, 5 deep, rib X −10 to 6;
  - X 210: Y 298 to 438, Z −6112 to −5888, 12 deep, rib Z −6008 to −5992.
- *Edges* 4, but 3 at the box's corner X 125 to 210, Z −6132 to −6070, Y 260 to 285. The bench holds that corner, the 34 hole, and pins on Y 260 at X −90 and 150 (Z −5975 and −6100): no cut there.
- *Thin in the design:* 8 between the screw holes at X 175 and the drive's pocket; 9 from the rail and spacer screws to both wall faces.

**622.** A wall at Y −530 to −500 with a big window. Its end at X −365 to −335 turns in to Y −435.
- *Outer face, Y −530.* Three fields, 8 deep: X −345 to −150, Z −6095 to −5935; X 318 to 424, Z −6095 to −5935; X 318 to 424, Z −6280 to −6145. Two long fields, 6 deep: X −196 to 280, Z −6314 to −6284; X −116 to 286, Z −5922 to −5870.
- *Inner face, Y −500.* 7 deep: X −322 to −150, Z −6170 to −5880, rib Z −6033 to −6017; X 318 to 424, Z −6280 to −5930, rib Z −6113 to −6097. One groove, 6 deep: X −196 to 280, Z −6314 to −6284.
- *Turned-in end,* its inner face X −335: one field 5 deep, Y −486 to −449, Z −6170 to −5880. 8 stays over the M10 holes.
- *Edges* 4. The bench holds pins of 16 on Y −530 (X −250 and 380, Z −5910 and −6120), the window's end walls and the cut corner: no cut there.
- *Thin in the design:* 9 from the rail and spacer screws to both wall faces.

## Order and budget

621 and look at it; 623, 622. Stay within the listed triangles. **Export at most 900 KB.** At the end `look 621 623 622`.
