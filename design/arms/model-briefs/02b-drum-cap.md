# Run 2b: the elbow's drum cap

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open other documents. RUN is `arms_elbow_forged`.

**Where it stands.** `models/arms/src/arms_elbow_forged.py` shapes the elbow's five drawings and passes. **252, 254, 255 and 259 are right: leave their functions and `rounded`, `field`, `turn`, `forge`, `lathe`, `sector` as they are.** Only `cap(o)`, AR-261, is too plain: a flat disc with a flat boss. Four of them are what anyone sees of the elbow from outside, so the cap decides how the joint looks. This run rewrites `cap(o)` and nothing else.

**Look.** View once: `design/arms/images/arm-mix.jpg`, the panel ELBOW, two dark caps one above the other. Read them from outside in: a wide plain rim, a broad sloping flank, a flat ring whose edges catch the light, a clear step, a flat centre. **Four or five rings about one centre, each a different width and depth, no holes, no spokes, no pattern round the circle.** Then `models/arms/output/arms_elbow_forged.jpg` for the drum it closes.

**What it is.** A turned aluminium cap, 360 across and 75 deep, hollow behind like any light casting. Its lip screws into the drum's mouth, a strap wrench turns it by the smooth rim. Its axis runs along X at Y 200, Z −2750.

## The section, turned round that axis

Millimetres. X is the depth: 585 at the lip, 660 at the front. A test turned to these numbers with **40 sides** passes the whole check at 1,520 triangles. 48 sides come to 1,824, over the limit.

| From outside in | Radius | X | |
| --- | --- | --- | --- |
| Rim, for the strap | 180 | 610 to 623.5 | **stays**, smooth. Edge broken 1.5 to radius 178.5 at X 625 |
| Outer ring | 178.5 to 166 | 625 | the bright line round the cap |
| First step, sloping | 166 to 160 | 625 to 619 | |
| Trough | 160 to 108 | 619 | never under X 618.5: the metal behind it ends at X 610 |
| Foot of the boss | 108 to 105 | 619 to 622 | |
| Boss, upright | 105 | 622 to 647 | |
| Flank, one broad 45° facet | 105 to 92 | 647 to 660 | the picture's sloping flank. One facet, not a rounding |
| Front ring | 92 to 80 | 660 | the front of the cap |
| Second step, steep | 80 to 76 | 660 to 652 | |
| Middle ring | 76 to 54 | 652 | |
| Third step | 54 to 50 | 652 to 646 | |
| Centre | 50 to 0 | 646 | flat |
| Hollow behind | 86 at X 636, 92 at X 610 | 610 to 636 | **new, exactly so:** open to the back, flat bottom at X 636 |
| Ledge inside the lip | 92 to 114 | 610 | **stays** |
| Back of the rim | 125 to 180 | 610 | **stays**: it seats on the drum |
| Lip | 114 to 125 | 585 to 610 | **stays** |

- You may move the first step, the trough, the foot of the boss, the second and third step, the middle ring and the centre by up to 4 in radius and 2 in X where the picture asks for it, or round the foot of a step with one more ring of faces. What says **stays** doesn't move, nor do the outer ring's X 625, the boss's radius 105 and the front's X 660: the check refuses that.
- The picture's front ring is broader than the test's: you may run it from radius 92 in to 70 and shift the second step and middle ring inward to suit. **The flank stays 13 wide, radius 105 to 92:** the check takes a wider one for an outline that steps back.
- **Nothing stands out past the drawing,** not by 0.5: radius 180 to X 625, radius 105 beyond it, front at X 660. All form is cut in.
- **Walls:** 8 at least between front and back everywhere in the new hollow. The lip is 11 as drawn and stays so.
- Every ring is closed all the way round and shares one centre. Turn the whole section as one closed outline with `lathe`, as now, no boolean.
- **Finish:** dark all over, as it starts. No second paint.
- Take out the line `r.plain(261, ...)`: with the steps the cap needs no excuse.
- **Triangles:** at most 1,600 for one: 40 sides, and one more ring of faces at most. **Export:** at most 2,300 KB, as before (1,448 KB now).

## Rounds and evidence

`python3 models/arms/src/run.py arms_elbow_forged only 261` first, and view `models/arms/work/arms_elbow_forged/only.png`. Then one full round, `python3 models/arms/src/run.py arms_elbow_forged`, and `python3 models/arms/src/run.py arms_elbow_forged look 261`. At most two full rounds, a third only for a failed hard check. Look at the last picture and ask: can I count the rings from a few steps away, and do three edges catch the light?

**Pass:** the runner prints PASS for all five drawings, and `python3 models/arms/src/accept.py arms_elbow_forged 2300` prints PASS, or "PASS, but 1 left plain".

**A refusal doesn't stop the run:** do [what the README says](README.md#when-the-check-refuses-what-a-brief-asks-for).

**Stop and report** when a fix needs a file other than `models/arms/src/arms_elbow_forged.py`. Write `CHECKPOINT.md` in the work folder first. End in at most ten lines. Commit nothing.
