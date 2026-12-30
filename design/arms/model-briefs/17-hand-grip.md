# Run 17: the grip's liner, pads and shoes

Self-contained with the shared pages that [hand.md](hand.md) names, and that page. RUN is `arms_hand_grip`.

**What it is.** What the hand takes hold with: a liner across the heel with three soft pads, metal shoes on the finger bones, and the ribbed pads that snap into the shoes. Six numbers, 32 pieces.

**Look.** Moulded rubber with a clear tread: deep, straight, evenly spaced. The liner and shoes are dark backing plates with a few broad fields. Pads face −X, except the thumb's, which faces +X.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 624 | Grip liner | 1 | Frame | 745 × 300 × 25 | 12 | 1800 | A long backing plate, pocketed behind |
| 625 | Palm pad | 3 | Rubber | 250 × 180 × 49 | 0 | 900 | A moulded block with a square tread |
| 559 | Grip pad | 19 | Rubber | 244 × 60 × 38 | 0 | 500 | A ribbed rubber strip |
| 558 | Shoe, first | 4 | Frame | 270 × 250 × 64 | 7 | 1000 | A hollow carrier with bevelled ends |
| 560 | Shoe, middle | 4 | Frame | 250 × 182 × 34 | 7 | 900 | The same, smaller |
| 598 | Thumb shoe | 1 | Frame | 250 × 112 × 18 | 6 | 800 | A thin carrier with grooved bevels |

Four faces here lie under other parts and stay plain, named below. That is one more than the shared page's three.

## Part by part

**624.** The pads sit on X −390. X −365 is the back.
- *Back:* eight fields, 8 deep, in two rows, Z −6162 to −6038 and −6022 to −5898, at Y −420 to −345, −295 to −150, −84 to 67 and 117 to 185.
- *Front:* two grooves, 5 deep, in the gaps between the pads, Y −224 to −210 and −18 to −4, Z −6166 to −5894. Then `r.plain(624, 'the pads lie on it', '-X')`.
- *Bench:* Y −145 to −95, within 30 of both long edges, takes no cut on either face. The stud hole at Y −114, Z −5965 takes the bench's pin.
- *Edges* 3, all round.

**625.** A block 30 thick with two studs behind. `r.plain(625, 'its back lies on the liner', '+X')`.
- *Tread* on X −420, grooves 9 wide and 7 deep: three along Z at Y −365, −320 and −275, from Z −6139 to −5921; three along Y at Z −6092.5, −6030 and −5967.5, from Y −394 to −246.
- *Edges:* round the tread face 5, round the back 2.

**559.** A strip 25 thick with two studs behind, on X −105.
- *Ribs:* five grooves across the face X −130, at Y 60, 100, 140, 180 and 220, 8 wide, 6 deep, Z −6876 to −6836.
- *Edges:* round the back 1, the rest 3.

**558.** A hollow plate with a 45° bevel at both Z ends. The finger's cheek bears on X −41: no cut there.
- *Sides* Y 15 and 265: one field each, X −92 to −52, Z −6900 to −6790, 5 deep.
- *Face* X −105, beside the pad: one groove, Y 36 to 244, Z −6818 to −6786, 4 deep.
- *Bevels:* one field on each, Y 62 to 218, between X −74 and −51, 4 deep.
- *Edges* 3. The check found a deeper draft breaking into a hole or the hollow. If it still does, make that pocket shallower (not under 3) or move it.

**560.** The pad covers its narrow face: no groove there.
- *Sides* Y 15 and 265: one field each, X −67 to −50, Z −7365 to −7275, 5 deep.
- *Bevels:* one field on each, Y 62 to 218, between X −68 and −52, 5 deep.
- *Edges* 2.

**598.** The thumb cheek bears on X 92 and a grip pad covers X 110: `r.plain(598, 'the thumb cheek bears on it', '-X')` and `r.plain(598, 'the pad covers it', '+X')`.
- *Bevels* (the two long slopes from X 92 to X 110): one groove along the middle of each, Y 622 to 838, 8 wide, 3 deep, walls drafted 1. That leaves 4 or more to the face X 92.
- *Edges* 2.

## Order and budget

- Thin in the design and right so: 3 behind the six stud holes of 624, 2 behind the two of 598. On 558 and 560 the stud holes run into the hollow.
- 624 and look at it; 625, 559, 558, 560, 598. Triangles as listed, use 60 to 90%. **Export at most 450 KB.** At the end `look 624 625 559 558 560 598`.
