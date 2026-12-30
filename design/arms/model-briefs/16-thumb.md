# Run 16: the thumb's bones

Self-contained with the shared pages that [hand.md](hand.md) names, and that page. RUN is `arms_thumb`.

**What it is.** A yoke that turns on a spindle beside the palm, two side cheeks, the knuckle that ties their far ends, and the two plates that close the turning drive. Five numbers, six pieces.

**Look.** Excavator forging like the fingers' cheeks, with the same hubs, ring grooves and broad edges. View `models/arms/output/arms_finger_bones.jpg` too, if it is there.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 594 | Yoke | 1 | Frame | 498 × 430 × 264 | 10 | 5400 | A forged fork on a flange and spindle |
| 595 | Knuckle | 1 | Frame | 264 × 250 × 207 | 10 | 2800 | A forged U with round ears |
| 596 | Thumb cheek | 2 | Frame | 424 × 200 × 62 | 15 | 2500 | A side plate on a round hub |
| 592 | Base flange | 1 | Frame | 430 × 260 × 29 | 11 | 1600 | A bolted base with a ring round the spindle |
| 593 | Rear wall | 1 | Frame | 245 × 170 × 29 | 9 | 1300 | A small cast end plate |

Split the large faces into triangles before cutting, on all five: the check found them folded. **Ears** (594, 595): on each outer face a flat hub from the pinhead's recess (radius 26.5) out to radius 42, painted `K.Steel`, then a ring groove, radius 42 to 70, 6 deep. On each inner face a ring groove, radius 42 to 66, 4 deep.

## Part by part

**594.** The spindle runs along Y at X −40, Z −6000, with its flange at Y 513.5 to 540.5. The ears turn on the pin along X at Y 730, Z −6240: outer faces X 92 and −172, inner X 64 and −144. The end Y 815 lies under the yoke cap: no cut there.
- *Flanks* X 92 and −172: two fields each, Y 560 to 768, Z −6090 to −6014 and −5998 to −5922, 10 deep. A rib of 16 stays between them.
- *Face* Z −5900: two fields, Y 562 to 730, X −150 to −48 and −32 to 70, 7 deep.
- *Face* Z −6120.5: one field, X −150 to 70, Y 558 to 632, 10 deep.
- *Flange's underside* Y 513.5: a ring groove, radius 50 to 90, 5 deep.
- *Edges:* ears and flange 2, spindle below Y 512 1.3, the rest 4. The check left long ones square: break the whole outline of both flanks, ears included.

**595.** A cross plate, Z −6535 to −6580.5, and two ears towards the tip, pin along Y at X −40, Z −6700: outer faces Y 598 and 862, inner Y 626 and 834.
- *Plate's face* Z −6535: fields X −92 to 12, Y 706 to 840, and X −118 to 38, Y 614 to 664, 10 deep.
- *Plate's face inside the fork* Z −6580.5: fields X −36 to 46, Y 640 to 690, and X −126 to 46, Y 772 to 824, 8 deep. Keep the point X 13, Y 699 uncut.
- *End* Y 862: one field, X −117 to 37, Z −6618 to −6552, 8 deep.
- *Bench:* the plate's edge face Y 598 (Z −6535 to −6580.5) takes no cut and edges of 3 at most.
- *Edges:* the whole outline of both ears 2 (the check found them square), the rest 4.

**596.** A hub of radius 85 round the pin (Y 730, Z −6240), a thick block at Z −6333 to −6440, then a plate to Z −6579. The thumb plate lies on X −172: `r.plain(596, 'the thumb plate lies on it', '-X')`.
- *Hub,* face X −139.5: a ring groove, radius 36 to 66, 5 deep.
- *Face* X −110: one field, Y 684 to 776, Z −6425 to −6285, 4 deep.
- *Face* X −144: one field, Y 666 to 794, Z −6528 to −6458, 8 deep. No nearer the tip: the knuckle bears from Z −6535 on.
- *Notches* in the faces Y 630 and 830: X −160 to −122, 8 deep, at Z −6430 to −6402 and at Z −6370 to −6342.
- *Edges:* the whole outline of the hub 1.5 (the check found it square), the rest 3.

**592.** The face Y 480 rests on the thumb post (X −230 to −100 and 176 to 200) and closes against it for good: `r.plain(592, 'lies on the thumb post, hidden for good', '-Y')`.
- *Face* Y 509.5: a ring groove round the spindle (X −40, Z −6000), radius 48 to 92, 6 deep. Fields X −190 to −148, Z −6088 to −5912, and X 116 to 186, Z −6046 to −5954, 8 deep.
- *Bench:* a strip 12 wide round that face takes no cut. All edges 3.

**593.** Keep a round boss of radius 21 round the lead's hole at X 94, Z −5976. In both faces it runs into the field's nearest walls: no thin slot between.
- *Face* Y 310.5: one field, X 2 to 118, Z −6071 to −5929, 8 deep.
- *Face* Y 340: one field, X 2 to 100, Z −6052 to −5948, 6 deep. All edges 3.

## Order and budget

- Hubs and grooves get edges of 1.5.
- Thin in the design and right so: at 594's spindle end 3.4 round the lead, 2.6 at the circlip groove and 7.2 across the hexagon; on 596, 4 behind the two M10 holes at Y 650 and 810, Z −6460.
- 594 and look at it; 595, 596, 592, 593. Triangles as listed, use 60 to 90%. **Export at most 1020 KB.** At the end `look 594 595 596 592 593`.
