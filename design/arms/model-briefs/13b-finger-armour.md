# Run 13b: the fingers' covers

**AM29 update.** Four numbers, 24 pieces. AR-565 fits only the fingers. AR-568 snaps onto all twelve finger forks. Keep the four spring catches and the saddle lands on the tines. [Brief 19](19-hand.md) supersedes sizes, quantities and shaping below for the changed covers.

Self-contained with the shared pages that [hand.md](hand.md) names, and that page. RUN is `arms_finger_armour`.

**What it is.** The plates the world sees when the robot makes a fist: three covers on each finger, and the last one on the thumb too. Three numbers, 13 pieces.

**Look.** From ten metres each cover is one clear block with broad bevels. **A finger is three different blocks in a row:** the first is long with a channel along it, the middle one tapers and has a band across it, the tip is dark and carries a nail. View `design/arms/parts/finger-together.jpg` too.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 563 | Back plate, first | 4 | Ivory | 435 × 256 × 148 | 10 | 1600 | A long cover, one channel along it |
| 564 | Back plate, middle | 4 | Ivory | 332 × 256 × 103 | 9 | 1400 | A cover that tapers to the fingertip, one band across |
| 565 | Tip cover | 5 | Frame | 256 × 248 × 53 | 9 | 1300 | A dark fingernail |

Z −6630 is the knuckle end of the first cover, −7065 its tip end. `|Y−140|` is the distance from the finger's middle.

## What the three share

Outside only: the insides are red and stay as drawn, `r.body` closes them and `r.holes` opens them again.

- **Side bevels.** The two long edges, where the flanks |Y−140| 128 meet the back, get one broad 45° bevel along the whole back: **24 each way on 563 and 564, 20 on 565, no more.** The check has room for exactly these. It carries on down the slopes as wide as the check lets it, 12 or so. 8 or more of metal stays behind it.
- **Bolt bosses.** The two Ø19 recesses stand at |Y−140| 100.5. The bevel and every other cut stop at a boss of radius 17 round each: full height, a small half-column standing in the bevel. **The hand bench holds the finger by these recesses: the mouth gets 1 at most, the bore nothing.** This matters most on 564.
- **End edges** and the edges between back and slopes: 4, but 2 at the tip end of 565, which is only 8 high.

## Part by part

**563.** Back at X 310, Z −6670 to −7030; slopes at both ends; the wall behind the back is 22 thick. Recesses at Z −6746. The Ø31 crank hole at Z −6672 marks the knuckle end.
- *The channel:* |Y−140| ≤ 56, from Z −6716 to the tip end, 6 deep. It runs out open through the tip-end slope, 6 deep square to that slope too, so it points at the fingertip. Its closed end is square to the finger, corners rounded by 14.
- The land round the crank hole, Z −6670 to −6716, stays full.
- *Flanks* Y 12 and 268: one field each, X 180 to 270, Z −6700 to −7030, 5 deep, 13 of wall left.
- In the channel's floor one rib across, 16 wide, left standing 3 high at Z −6880.
- `r.plain(563, 'the inside of a cover, hidden for good', '-X')`.

**564.** Back at X 265, Z −7190 to −7310, then a long slope to X 190 at Z −7460. Recesses at Z −7266. The wall is 21 thick, 18 at the knuckle-end slope and the flanks.
- *The band:* a groove across, |Y−140| ≤ 90, Z −7290 to −7300, 6 deep, closed at both ends: a hinge line above the slope.
- *The slope:* one field, |Y−140| ≤ 70, from 22 to 132 along the slope from its upper edge, 5 deep, with one rib across its middle, 16 wide, at full height.
- The top between band and knuckle end stays one plain armour face.

**565.** Back at X 215, Z −7590 to −7730, slopes at both ends; the wall is 20 thick, 16 at the knuckle-end slope. Recesses at Z −7666.
- *The nail:* |Y−140| ≤ 72 stays at full height over the whole length of the back, but for the two grooves below. On both sides of it one field sinks 6, Z −7604 to −7716, open sideways through the bevel. A land of 14 stays at each end, so the back keeps its height there. The slopes and the two bosses stay.
- Across the nail two grooves, |Y−140| ≤ 60, 10 wide, 5 deep, at Z −7638 and −7682.

## Order and budget

563 and look at it; 564, 565, and look at the three in a row. Triangles as listed, use 50 to 85%: big smooth faces cost nothing. **Export at most 350 KB.** At the end `look 563 564 565`.
