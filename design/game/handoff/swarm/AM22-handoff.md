# AM22: the rest of the hand, and its calm plates

Branch `swarm/hand-models`, worktree `.claude/worktrees/AM19`, not pushed. Follows [AM19](AM19-handoff.md), whose "How to judge a run" still holds. Scratch: `AM22/` in the swarm's scratch folder; its `one.sh`, `shots.py` and `grid.py` are AM19's, pointed there.

## 1. Judging

| Run | Commit | State |
| --- | --- | --- |
| 13a plates | `26309338` | Round and `accept.py` pass, brought in. 638 is close to the picture; 639, 599 and 600 are not, because of the brief. `shots.py` counted 6 folded edges in 639: look at them once it is modelled again |
| 15a wrist plate | `a80c88c7` | Looks right, round and acceptance pass, brought in |
| 15b palm frame | `b05c48cd` | the same, brought in |
| 16 thumb | `4d3f76b9` | Looks right. **Round still running, 21:55: read `AM22/w2.out`** |
| 18 hand drive | `9c71f05b` | **Not looked at close up.** Its round comes after 16's, in the same file |

The job is `one.sh`, process 15744, and holds one Blender slot until `w2.out` ends in `END`. Where a run then has "accept exit 0": `git checkout -- models/arms` in its worktree, merge with `--no-ff`, copy `facts.txt` and `start.jpg`.

**Run 18's two questions.** *Limits:* 541, 545, 547 and 548 were missing from the table in `design.py`; they now have their brief's numbers (`e9d1394d`). The same line lies uncommitted in the run's worktree, so that the running job uses it: put it back before merging. *Count:* both are right. The run exports 54, each machine once (long finger, short finger, thumb); the hand holds 14 + 15 + 15 + 15 + 30 + 1 = 90, as the brief says.

Pictures: `AM22/hand-beside.jpg` (the assembled hand beside the picture), `13a-close.jpg`, `15a-close.jpg`, `15b16.jpg`.

## 2. Calm plates

**Decided, in `finger.py`:**

- *Width:* 563 and 564 are 236 wide instead of 256 (half-width 118). That leaves 8 outside each screw recess, the smallest wall our briefs allow, and 14 elsewhere. The dark gap goes from 24 to 44 of 280; in the picture it is 13 to 20%, ours 16%. 565 stays 256.
- *Outline of 564:* it tapers because its tip corner is the front of the fist, which has to stay within e −0.700 (`finger.md`): 0.866 h + 0.5 s ≤ 0.2865. As square as the first it reaches −0.751. So its back is lower, h 170 instead of 205, and flat from s 58 to 277 instead of 70 to 190, with one short slope behind it. Fist front −0.7008.
- *Compared by eye* in `AM22/m2.jpg`, drawn by `mock.py` from `m2.json`, straight and as a fist (66, 84, 84): the lower back reads as one square plate, the full height still as a taper.

`finger.py` passes and is committed (`71877cfc`, fist front −0.701). **Still to run with it: `thumb.py` and `palm.py`.** Change `finger.md` too: line 34 (the outline) and line 46 (the recess in the second cover is 39 deep from the screw head's top, not 74).

**The hand bench has to follow.** With 564's back lower, only about 13.5 of each 40 mm sleeve of the finger post's second pair still sits in its recess. A32's way out, by hand and not checked on the solids: a sleeve of its own for that pair, at most 33 long, nose near f 4.038, `MOUTH[1]` at 4.074. That is A33's, in `finger_post.py` and `hand_cart.py`. If it doesn't hold, 564's outline is open again: outline A in `AM22/m2.json` keeps the back at 205 and the 74, but looks tapered.

**For the fix brief, one for both runs:**

- 563, 564: no channel, rib, band or field; no standing rings. Recess mouths whole in the flat face. That leaves 6 across the back for the side bevel; 18 down the flank makes it read broader (`m2.jpg`, first two against the third).
- 565: no nail and grooves; the picture's tips are plain. Bevel 16 instead of 20 keeps the recess whole.
- 638: no line. 639: no fields in front, the back stays. 599: no channels, no fields on the wings outside. 600: no ring and dish.
- The bench's places on 638 and 639 stay as in 13a. The backs stay as they are.
- `r.plain` with '+X' for 563, 564, 565 and 639, '-X' for 599, '+Y' for 600; the flanks may need '+Y' and '-Y'.
- **One change to a check:** the lines for 563, 564 and 565 in `STEPPED` (`shape.py`) let 24 and 20 be broken off at the old width. With small bevels they are not needed: take them out, which makes the check stricter.

Not written yet: the brief itself, its reader, the launch arguments.

## 3. The thumb post's front screws

A32 has the place, and it is **two** holes, not one: C-12050@front along the lip, x −0.185, **−0.120**, **0.320**, 0.365 (was −0.185, −0.010, 0.155, 0.365). Both in 623 and 621, so 15a's script is run again. Their numbers: 14.6 of wall in 623 and 13.6 in 621; the screws' spread along the lip goes from 0.165 to 0.248 m². I have not checked these. The line is `screws("front", ...)` in `palm.py`, commit "Put the plate's screw before the cheek's..." on `swarm/A11`; take only that line, and the screw order in `finger.py` and `thumb.py` if that commit is merged.

## 4. At the end

As in AM19's handoff. Nothing of it is done.
