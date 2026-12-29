# Run 14b: the fingers' foot, tip and bridge

Self-contained with the shared pages that [hand.md](hand.md) names, and that page. RUN is `arms_finger_ends`.

**What it is.** The foot that bolts a finger to the palm, the blunt cap at its end, and the small cast tie that holds two side cheeks apart. Three numbers, 17 pieces, the thumb's tip among them.

**Look.** View `design/arms/parts/finger-apart.jpg` too, and `models/arms/output/arms_finger_bones.jpg` if it is there: the side cheeks these parts belong to, with the same hubs, grooves and edges.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 555 | Finger foot | 4 | Frame | 278 × 264 × 235 | 11 | 2700 | A forged fork on a bolted plate, with a square root on top |
| 562 | Fingertip | 5 | Frame | 256 × 226 × 171 | 9 | 1700 | A blunt toe cap with a tread |
| 550 | Bridge | 8 | Frame | 224 × 150 × 30 | 5 | 850 | A small cast tie between the cheeks |

X −40 is the grip side, X 160 the back, under the ivory covers.

## Part by part

**555.** The two ears turn on the pin at X 60, Z −6600. The plate, Z −6500 to −6512.5, is only 12.5 thick and lies flat on the palm: its top stays: `r.plain(555, 'the sole that lies on the palm', '+Z')`. Its edges get 1.5.
- *Ears,* Y 244 to 272 and 8 to 36, about X 60, Z −6600: outside round the pinhead's recess (radius 26.5) a flat hub to radius 42 stays full and is painted `K.Steel`; round it a ring groove, radius 42 to 70, 6 deep; the rim outside it stays.
- *Tail under the plate:* X 155 to 240, Y 80 to 200, 3.5 deep. The four screw holes (X 175 and 225, Y 50 and 230) keep 20 of flat round them.
- *Root,* the 120 square on top, Z −6450 to −6505: a lead of 4 round its top, but 2 along the edge Y 200, where the lead's passage runs 4 behind the flank. On its flank Y 80 one field, X 14 to 106, 10 deep, Z −6462 to −6492; on its flank Y 200 only X 14 to 58, because the lead's passage runs 4 behind the rest. Its flanks X 0 and 120 are 4 thick in the design: leave them.
- Where ears and plate meet, inside and out, the corner stays as drawn: the next cheek turns there.

**562.** The edge X −65, Z −7653, above the two screw recesses, gets 1.5. Shell Z −7721.5 to −7800, hollow behind, and a front plate X −41 to −65 that carries a rubber pad: that face stays.
- *Tread* in the end Z −7800: four grooves along Y, |Y−140| ≤ 100, X −22 to −6, 18 to 34, 58 to 74, 98 to 114, 6 deep, open at neither end. 12 stays behind them.
- *Flanks* Y 12 and 268: one field each, X −35 to 125, Z −7732 to −7778, 12 deep.
- *Corners* Y 12 and 268 against the end Z −7800: a broad bevel, 9 each way: the toe is blunt, not square.

**550.** 30 thick. The two tongues at Y 28 and 252 stay. Fields 8 deep, on two faces:
- *Z −7370:* X 5 to 46 and 74 to 115, Y 48 to 114, and X 5 to 46, Y 166 to 232.
- *Z −7400:* the same places, but Y 48 to 104 and 176 to 232: the quadrant bears on the middle, Y 110 to 170. `r.plain(550, 'the quadrant bears there', '-Z')`.
- The fourth place, X 74 to 115 beside Y 185, stays on both faces: the lead's rubber ring sits there. So does the web X 46 to 74, where two threaded holes run.

## Order and budget

- Hubs, grooves, ears and all of 550 get edges of 1.5. `K.Steel` on the hubs only, whole rings with the groove as their edge.
- Thin in the design and right so: 4 at 555's root (X 0 and 120, beside the lead's passage, and over the two M10 holes at X 18 and 102), 3 between its hollow and that passage. What you newly cut on 550 leaves at least 6.
- 555 and look at it; 562, 550. Triangles as listed, use 60 to 90%. **Export at most 430 KB.** At the end `look 555 562 550`.
