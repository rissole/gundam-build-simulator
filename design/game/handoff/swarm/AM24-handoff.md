# AM24: the hand's calm plates are with Astra

Branch `swarm/hand-models`, worktree `.claude/worktrees/AM19`, not pushed. Follows [AM22](AM22-handoff.md); how to judge a run stands in [AM19](AM19-handoff.md). Scratch: `AM24/` in the swarm's scratch folder.

## Done

- **Runs 16 and 18 looked at and merged.** 16 passed its round and acceptance. 18 passed its round; its acceptance refused only the triangle limits that lay uncommitted in its worktree, and is asked again here (below). All worktrees and branches of 13a, 15a, 15b, 16, 18 are gone.
- **Design:** the thumb post's front screws stand at x 0.365, 0.320, −0.120, −0.185. `finger.py`, `thumb.py` and `palm.py` pass with the narrower covers. `finger.md` follows. The bevel check in `shape.py` lost its allowance for the covers.
- **The hand bench is cleared.** A33 proved the shorter sleeve on the solids, both hands, both lengths: 563 and 564 are final. It needs a flat ring of radius 13.5 round each recess (so |Y−140| 114 at most), and 564's knuckle end as drawn.
- **Two briefs instead of one,** read by a fresh reader and corrected: [13a2](../../../arms/model-briefs/13a2-calm-plates.md) and [13b2](../../../arms/model-briefs/13b2-calm-covers.md).

## Running

| What | Where | Then |
| --- | --- | --- |
| Astra on 13a2 | worktree `AR-28a`, launched 22:12, `AR-28a/plates-run.txt` | Judge it: calm beside the picture, no dashed line, round, `accept.py` 400 |
| Astra on 13b2 | worktree `AR-28b`, launch line in my report | The same, `accept.py` 300. Its numbers pass the check in a trial (`v0.log`) |
| My job `trial2.sh` | one Blender slot, `AM24/trial2.out`, ends in `TRIAL2END` | See below |

**Until `TRIAL2END`, don't commit `models/arms/src/arms_finger_armour.py` or `arms_hand_armour.py` in AM19:** the job swaps in throw-away trials and puts the originals back. If it dies, `git checkout --` both. Its last two lines matter: run 18's acceptance (`a18.log`), and **the wrist plate's round with the two moved screws** (`p15a.log`), which rewrites `arms_palm_plate`: look at 621 and 623, run `accept.py arms_palm_plate 900`, commit.

## Worth knowing

- The finish wears any bevel under 7.5 wide black, as dashes, and smooths one that bends less than 17° into its neighbour. The covers' side bevel is 4 by 7 for both reasons.
- `trial.sh` shows how to try a brief's numbers on a throw-away script before Astra gets them. It found seven refusals in the first draft of 13b2. The trial of the final numbers (`v0.png`) still shows a few dark chips where the side bevel turns onto 563's upper slope: look there first.

## Then the closing round

1. **Pictures:** `AM24/view.py` puts all finished models together in any pose, counts pieces and triangles, and names what is only drawn. **Written, never run.** Fist: fingers 66, 84, 84, thumb 49, 2, 70. The angles for the view beside the picture are in `AM22/w2.json`.
2. **Clash check:** `models/arms/src/hand_sweeps.py` with the nine .blend files: the design's own motion checks on the finished meshes, and all five digits closing at once with the plates on. **Also never run.** With `quick` only the last.
3. One full round each of 14a and 14b on this base; triangles and file sizes; the sheet for the user.
4. **A question for that sheet:** the bronze quadrants show between the covers as orange strips at every knuckle (`AM24/18-hand.jpg`). In the approved picture the joints are dark.
