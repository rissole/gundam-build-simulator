# AM19: judging the left hand's nine Astra models

Branch `swarm/hand-models`, worktree `.claude/worktrees/AM19`, not pushed. Follows [AM17](AM17-handoff.md); the briefs and what they share are in [hand.md](../../../arms/model-briefs/hand.md). Scratch: `AM19/` in the swarm's scratch folder.

## State

| Run | Commit judged | Verdict |
| --- | --- | --- |
| 14a cheeks | `9625e75d` | accepted, `223b50ec` |
| 14b foot, tip, bridge | `13b2738a` | accepted, `d6a7faba` |
| 13b covers | `cc703567` | made as briefed and brought in, `05054c48`; **not a match to the picture, see below** |
| 17 grip | `7a800275` | accepted, `93f29009` |
| 13a big plates | `26309338` on `swarm/AR-13a` | **judge this first** |
| 15a, 15b, 16, 18 | not ended when this was written | |

**13a, from the coordinator:** in the picture the ochre knuckle bar and the thumb's cover are calm; ours carry a row of pressed rectangles. Judge that on the assembled hand beside the picture. Astra also simplified the corners of 638's rear pockets, and changed thumb folds and guard edges for the check; 638 uses 87% of its triangles.

**13b beside the picture** (`AM19/13b-beside.jpg`). The order is right: ivory, ivory, dark tip, dark joints between them. Three things differ, and all three come from the design or the brief, not from Astra:

- *Marks.* The picture's plates are plain, with a small rivet in each corner. Ours carry a channel with a rib on 563, and a groove and two fields on 564. The screw bosses stand as rings in the side bevels; from afar they read as bolts.
- *Outline.* 564 tapers down a long slope; the picture's middle plate is as square as the first.
- *Width.* A cover fills 256 of the 280 from finger to finger, so the dark gaps look about half as wide as in the picture.

Marks can be calmed by a new brief, but the check for bare flats forbids a plain face, so that rule needs a decision for ivory plates first. Outline and width are the design's. It is the same question as 13a's rectangles: settle both at once, on the assembled hand.

Not seen: the thumb's shoe 598 close up (only in Astra's sheet), any part bent, the covers' screws in place. AM17's question about the bench's hold on 564 was only looked at: both mouths are whole and crisp.

**At the end, once all nine are in:** one full round each of 13a, 14a and 14b on this base (13b already ran on the present `shape.py`), a picture of the whole hand, and the clash check between the runs. For that, `models/arms/src/sweeps.py` shows how finished meshes take the place of the design's solids; the hand's own poses are in `more()` of `finger.py`, `on_palm()` of `thumb.py` and `travel()` of `palm.py`.

## How to judge a run

1. **Look first, checks after.** The arm's armour drifted from the approved picture in the design stage, and no check sees that. Put the parts together with those already accepted and look from the same angle as the HAND panel of `design/arms/images/arm-mix.jpg`. `AM19/hand-panel.jpg` is that panel, twice as large; `AM19/13b17.json` has the angle. The arm is drawn mirrored, on +X, so the thumb stands on the other side than in the picture: that is right, the game mirrors it.
2. **Then the round and `accept.py`** on the run's own base, in its own worktree. Put the worktree back with `git checkout -- models/arms` afterwards: a round rewrites the same files with other bytes.
3. Accepted: merge the run's commit here with `--no-ff`, and copy `facts.txt` and `start.jpg` from its `models/arms/work/RUN/`, which git doesn't hold. Then its worktree can go. Sent back: a fix brief of at most 25 lines, committed on the run's branch.

**One Blender job does it all:** `AM19/one.sh JOB WORKTREE RUN KB [WORKTREE RUN KB ...]`. It waits for one slot, draws the pictures of `AM19/JOB.json`, then runs each round and `accept.py`. `JOB` as `-` leaves the pictures out. The top of `AM19/shots.py` says how a job is written; `13b17.json` is one to copy. Waits of 10 minutes or more are usual and the queue has no order, so put everything you need into one job.

Read the speckle along edges in a picture without colour (`"clay": 1`): it is the finish's wear when it is gone there. The runner's sheets light the grip side (−X) warm, so dark parts look brown on it. Ask the export for the finish, not the sheet.

## What is counted where

Nothing is missing in the runs that export fewer pieces than their brief counts. A run draws each machine once: one long finger (Y 140), one short one (Y 420) and the thumb. The hand has two of each finger, and `whole.py` places all four. Counted in that placement, every number of all nine runs stands there as often as its brief and `design.count` say. To repeat it: `python3 AM19/count.py`, from the top of this worktree.

| Run | Standing in the hand | Exported |
| --- | --- | --- |
| 13b | 563 ×4, 564 ×4, 565 ×5 = 13 | 7 |
| 14a | 551 ×4, 561 ×4, 552 ×8, 553 ×10 = 26 | 14 |
| 14b | 555 ×4, 562 ×5, 550 ×8 = 17 | 9 |
| 17 | 624 ×1, 625 ×3, 559 ×19, 558 ×4, 560 ×4, 598 ×1 = 32 | 20 |

This is the design's placement. That the game's own hand puts them all in is for the hand's steps to show.
