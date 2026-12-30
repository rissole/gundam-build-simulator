# Run 13a again: the hand's big plates, calm

**AM29 update.** Five numbers, five pieces. AR-599 and AR-602 have raised ivory faces on the outer return. Each takes two H-10040 through the back. The rounded end of AR-602 screens the hinge. Keep the inner edge at Y 602 for the lift. [Brief 19](19-hand.md) supersedes sizes, quantities and shaping below for the changed covers.

Self-contained with [run 13a](13a-hand-armour.md), [hand.md](hand.md) and the shared pages that one names. Where this page differs, it rules. RUN is `arms_hand_armour`; your script is `models/arms/src/arms_hand_armour.py`, as the first run left it.

**Why again.** The first run made what its brief asked, and it was the wrong thing: rows of pressed rectangles where the approved picture has calm armour. View once: HAND in `design/arms/images/arm-mix.jpg`, then `models/arms/output/arms_hand_armour.jpg`. **Each plate outside is one large quiet face with a clean bevel round it and its screw holes, nothing else.** The backs, legs and holes are right: leave those lines of the script as they are.

**Two rules for every edge the player sees.** The finish wears a bevel under 7.5 wide black, as a dashed line.
- A bevel is at least 6 each way (8.5 wide), or the edge stays as drawn, without any. Never 1.5 to 5, but where this page says so.
- Bends under 57° need no bevel: leave them as one crisp crease.

## Part by part

**638, back plate.** Take the line outside away, all of it.
- The rim's 10 stays. **At the bench's three places it runs out to nothing, not to 3,** and the edge is square, as drawn: Y −620, Z −6033 to −6087 and −6353 to −6407; Y 620, Z −6198 to −6262. These rule, not 13a's: the check lets no more than 124 of one edge stay square. The run-outs lie outside them, 10 long, and between them, up to the corner and down to the knuckle edge the bevel is the full 10.
- The knuckle edge Z −6440 outside stays square too: the guard covers it.
- The eight bays, bosses and lands behind stay.

**639, knuckle guard.** No fields and no ribs in front.
- Bevels in front: 12 along Z −6620 and at both ends, 8 along Z −6440. From |Y| 222 to 278, not wider, both long edges stay square for the bench's clamps: the bevel runs out to nothing over its own width on each side.
- Back and legs stay. But the first model has six folded edges, where each leg meets the bar's upper edge behind: X 563, Z −6440 to −6443, |Y| 29 to 32, 348 to 351 and 409 to 412. The cut along that edge may change there, so that none is left.
- `r.plain(639, 'the calm bar of the approved picture', '+X')`.

**599, thumb plate.** No channels and no bosses in the base, no fields outside on the wings. The two Ø19 recesses then open in a plain face.
- Outer edges of both ends, Z −6345 and −6600: 6 along the base, round the folds and along the wings to X 60. From there it runs out to the 1.5 the thin wing ends have now, at X 88. Inner edges as now.
- The fields inside on the wings stay.
- `r.plain(599, 'calm outside, and the thumb cheeks bear inside', '+X -X +Y -Y')` in place of the line there.

**600, yoke cap.** No ring and no dish. Edges Z −5900 and −6112: 6 instead of 5. The two lower edges X −172 and 92 at Y 815: 6 instead of 3. The field underneath stays. `r.plain(600, 'a calm cap', '+Y')`.

## Rounds

`python3 models/arms/src/run.py arms_hand_armour only 638 639 599 600`, then the full round, then `look 638 639 599 600`. Ask of the picture: is there a dark dashed line, a dent or a step anywhere on a face outside? Mend it. Two full rounds at most, a third only for a failed hard check.

Far fewer triangles than 13a allows is right here: a plain face needs none. **Pass:** the runner prints PASS and `python3 models/arms/src/accept.py arms_hand_armour 400` prints PASS. Change no file but your script. End in at most ten lines, and one more for each change. Commit nothing.

## AM27 revision

AR-638 keeps the four M12 seats, threads and spacers. Dish the outer 4 mm around each bore to a 34 mm radius floor. Finish the slope in frame steel and the flat in steel. AR-639 has the same dark slope at each end, centred at Y ±535, Z −6530, with a 25 mm radius floor in ochre. These two circles are blind. The six fasteners through the legs stay where they are. Keep the bench flats and the backs of both parts.

The guard now continues behind the ochre edge. Use the 1240 × 720 × 274 blank in palm.py. Break the dark return edges with 3 mm mitres, 2 at the ends. Leave the rail contacts, guard jaws and spacer paths clear. These folds belong to the same casting.
