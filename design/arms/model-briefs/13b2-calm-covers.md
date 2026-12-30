# Run 13b again: the fingers' covers, calm and narrower

**AM29 update.** Four numbers, 24 pieces. AR-565 fits only the fingers. AR-568 snaps onto all twelve finger forks. Keep the four spring catches and the saddle lands on the tines. [Brief 19](19-hand.md) supersedes sizes, quantities and shaping below for the changed covers.

Self-contained with [run 13b](13b-finger-armour.md), [hand.md](hand.md) and the shared pages that one names. Where this page differs, it rules. RUN is `arms_finger_armour`; your script is `models/arms/src/arms_finger_armour.py`, as the first run left it.

**Why again.** The first run made what its brief asked, and it was the wrong thing: channels, ribs and bands where the approved picture has calm plates. The design has changed as well: 563 and 564 are narrower now, and 564's back is lower and longer, as square as the first cover. View once: HAND in `design/arms/images/arm-mix.jpg`, then `models/arms/output/arms_finger_armour.jpg`, which is the old model. **Each cover is one large quiet face with a clean bevel along both sides and its screw holes, nothing else.**

**Take out of the script:** every field, channel, rib, band, groove, the nail, and `bosses`. What is left of each number is `r.body`, the bevels below, `r.holes`.

## The shapes

Outlines as X and −Z in millimetres, from the knuckle end over the outside to the tip end. `|Y−140|` is the distance from the finger's middle. The insides are red and stay as drawn.

| AR- | Outline, outside | Half-width | Recesses, Ø19 at \|Y−140\| 100.5 |
| --- | --- | --- | --- |
| 563 | 162, 6630 · 260, 6630 · 310, 6670 · 310, 7030 · 260, 7065 · 162, 7065 | 118 | Z −6746 |
| 564 | 162, 7150 · 197, 7150 · 230, 7178 · 230, 7397 · 186.7, 7472 · 162, 7472 | 118 | Z −7266 |
| 565 | 162, 7550 · 190, 7550 · 215, 7590 · 215, 7730 · 170, 7798 · 162, 7798 | 128 | Z −7666 |

**The finish wears a bevel under 7.5 wide black, as a dashed line.** So the bevels seen from outside are wider than that. Of the bends across the finger, between back, slopes and ends, only two are steep enough to need one, 6 each way: 564's at X 186.7, Z −7472, and 565's at X 190, Z −7550. The others get none: leave each as one crisp crease.

- **563 and 564, both sides, along slope, back and slope:** one flat bevel, **4 across the back and 7 down the flank,** 8 wide. Steeper than that and the finish smooths it into the flank, so it doesn't show. It reaches |Y−140| 114 and no further: the hand bench's sleeve stands on a flat ring of radius 13.5 round each recess.
- **565, the same edges:** 45°, 14 each way.
- **All three, the upright corners where a flank meets an end:** 4 across, 7 along the flank. 565 at the knuckle end only: at the tip end nothing is left of them.
- **The lower edges at X 162:** as the script has them now, 4 at the ends and 3 along the flanks. They lie against the cheeks, so their dark dashes may stay.
- **Recesses:** mouth 1 at most, bore smooth. The Ø31 crank hole in 563's slope: as now.
- **564's knuckle end stays as drawn** from X 162 to 197 and up the slope to Z −7178, |Y−140| 25 to 65: the bench feels there which finger it holds.

`r.plain(563, 'a calm cover, hidden inside', '+X -X +Y -Y')`, `r.plain(564, 'a calm cover', '+X')`, `r.plain(565, 'a calm cover', '+X')`, in place of the line there. The check takes a calm cover for an unworked block, so each of the three also gets `r.as_drawn(NUMBER, 'a calm cover of the approved picture')`. That is allowed here; it also stops the check of square edges, so look at every edge yourself.

## Rounds

`python3 models/arms/src/run.py arms_finger_armour only 563 564 565`, then the full round, then `look 563 564 565`. Ask of the picture: is there a dark dashed line, a dent, a step or a stray crease anywhere on a face outside? Mend it. Two full rounds at most, a third only for a failed hard check.

Far fewer triangles than 13b allows is right here: a plain face needs none. **Pass:** the runner prints PASS and `python3 models/arms/src/accept.py arms_finger_armour 300` prints PASS. Change no file but your script. End in at most ten lines, and one more for each change. Commit nothing.

## AM27 revision

Use finger.py for the current blank widths. The ivory covers taper from half-width 118 at stations 124–168 to 112 at both ends. Keep the driver flats out to 114 through that central band. The bright bevel widens towards the ends, reaching a half-width of 100 on the projected back plane. Break the upright knuckle corners 12 across from the old 118 datum. AR-565 now has half-width 118 throughout and also keeps a flat at the wells.

Keep the two deep wells dark. The further two dots on each ivory face are blind Ø16 finish marks, 2 deep, 85 either side of centre and 24 before the end of the flat. Add no stock or assembly step.

Finish the upright flanks and ends of AR-563 and AR-564 in frame steel. Keep the crown, slopes and visible bevels ivory.
