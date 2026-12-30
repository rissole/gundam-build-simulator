# AM17: the left hand's Astra briefs

Branch `swarm/AM6`, worktree `.claude/worktrees/AM6`, not pushed. Replaces the older hand pages. It holds `swarm/hand-gears` `1a424c77` and `swarm/arm-briefs` `7f4f27d9`. Scratch: `AM17/` in the swarm's scratch folder.

**The hand is nine runs,** listed with their briefs in [hand.md](../../../arms/model-briefs/hand.md). That page holds what they share: axes, five rules, evidence. They write no file in common, so all may run side by side, each in its own worktree. Nobody tries shapes out: Astra checks and corrects its own.

## State

| Brief | `start` on this base | Sent |
| --- | --- | --- |
| [13a](../../../arms/model-briefs/13a-hand-armour.md) big plates, [13b](../../../arms/model-briefs/13b-finger-armour.md) finger covers | passes | yes |
| [14a](../../../arms/model-briefs/14a-finger-cheeks.md) cheeks, [14b](../../../arms/model-briefs/14b-finger-ends.md) foot, tip, bridge | not run: Astra makes it first | yes |
| [16](../../../arms/model-briefs/16-thumb.md) thumb, [17](../../../arms/model-briefs/17-hand-grip.md) grip, [18](../../../arms/model-briefs/18-hand-drive.md) drives | not run, the same | yes |
| [15a](../../../arms/model-briefs/15a-palm-plate.md), [15b](../../../arms/model-briefs/15b-palm-frame.md) palm | not run, the same | with the closing report |

All nine had one number check by a fresh reviewer, and every fault it found is corrected. The corrections weren't read again. No `start` may be taken for granted until it ends in PASS, least of all 18: on an older base the tool refused the solids of 548 and 591.

**Next**

1. Judge each finished model by its `look` pictures against `design/arms/images/arm-mix.jpg`, then the bench's hold on it: recess mouths of 564, edges of 621 and 638. KEPT doesn't guard the bench's places on 592 (12 round the edge at Y 509.5) and 595 (edge face Y 598): look there too.
2. Bring each run's script, `.blend` and output into one branch. `shape.py` changed after 13a, 14a and 14b were sent, so `accept.py` asks for one more full round of those there.

## Launching one

A new worktree from this branch needs only what git doesn't hold: `models/arms/work/RUN/` (`start.jpg`, `facts.txt`), copied from this worktree. Without it Astra makes them itself, one Blender start. Arguments, with RUN and BRIEF filled in:

`astra-run.sh WORKTREE RUN design/arms/model-briefs/BRIEF.md 'models/arms/(src/RUN\.py|RUN\.blend1?|output/RUN\.(glb|jpg))$'`

After a run: bring its script, `.blend` and output here, then `python3 models/arms/src/accept.py RUN KB` with the brief's kilobytes. A pass holds only while `design.py`, `shape.py` and the other tool files are as they were in the run, so settle those before the launch, not after.

## What was changed in the shared check

- `KEPT`: the hand bench's grips on 638, 639, 621, 624, 626, 627, 629, from `holds()` in `hand_cart.py` on `swarm/A11`. They only tighten.
- `STEPPED`: 24, 24 and 20 off the two long back edges of 563, 564, 565. No room along Z, so end edges and flanks keep the usual limit. 24 and 20 pass; 27 and 23 are refused.
- `SQUARE_LEFT`: 1 for 545, 546, 547 (all teeth), .99 for 548 and 591, whose long edges still have to be broken.
- Triangle limits for 546 (1,100) and 591 (1,000), which came out over the usual ones with plain teeth.

The coordinator said yes to the second and third. Planted faults on all five parts are refused: `AM17/plant.txt`, and `AM17/plant2.txt` for the covers' width after the limit was tightened.

## Not proven

- No shape was tried on this base. The drafts behind 15 to 18 were tried on an older one, and what was refused then is worded differently now.
- The fist wasn't swept again. Nothing may stand out over 0.5 (`TIGHT`), and the plain solids were swept with 2 or more of air, so cuts can't touch. That covers the parts in `SOLID` in `finger.py`, `thumb.py` and `palm.py`, not the wires.
- The bench's hold on the finished models: judge it when they exist, first the recess mouths of 564.
