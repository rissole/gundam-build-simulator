# HD7 · Head pages on the joined chest

Local branch `swarm/head-join` starts at `8d939202e`. Merge `146c7a4c9` preserves the chest runner and brings in `db94dc047`. Pages 99–113 and fitting the head to the robot remain outside this packet.

## Manual walks

Count each objective index once from successful headless cue walks. The walk checks live guidance and save restoration while supplying the intervening work. The [playtest checklist](../../robot-workshop-playtest-checklist.md#head-skull) keeps player findings separate and lists new chapter titles, goals, grip names, actions, cards and refusals. No HD7 wording changes beyond the merge.

| Page | Manual | Walked / objectives | Result | Repair or outstanding cause |
|---:|---|---:|---|---|
| 70 | Hoops | 6/6 | Pass | — |
| 71 | Bowl rings | 4/4 | Pass | — |
| 72 | Bowl, back | 0/10 | Pending | — |
| 73 | Bowl, sides | 0/10 | Pending | — |
| 74 | Bowl, front | 0/2 | Pending | — |
| 75 | Crest stud | 0/2 | Pending | — |
| 76 | Lower guard | 0/4 | Pending | — |
| 77 | Middle guard | 0/22 | Pending | HD-102 clears HD-112 |
| 78 | Upper guard | 0/6 | Pending | HD-101 clears HD-111 and HD-570 |
| 79 | Brow | 0/3 | Pending | — |
| 80 | Second camera foot | 18/18 | Pass | Shared cabinet stock |
| 81 | Saddle and glass | 17/17 | Pass | — |
| 82 | Iris and barrel | 13/13 | Pass | — |
| 83 | Focus slide | 13/13 | Pass | — |
| 84 | Housing and lamps | 13/13 | Pass | — |
| 85 | Second camera test | 1/12 | Pending | — |
| 86 | Ribs | 4/4 | Pass | Bridge drawers in aisle two |
| 87 | Camera pads and handles | 8/8 | Pass | — |
| 88 | Runners | 0/6 | Pending | — |
| 89 | Latches | 0/13 | Pending | — |
| 90 | Rubber mounts | 0/19 | Pending | — |
| 91 | Rear plug | 0/10 | Pending | — |
| 92 | Cables | 0/6 | Pending | — |
| 93 | Eyes on the bridge | 0/6 | Pending | — |
| 94 | Range finder on the bridge | 0/5 | Pending | — |
| 95 | Into the rails | 0/3 | Pending | — |
| 96 | Three plugs | 0/3 | Pending | — |
| 97 | Bridge home | 0/1 | Pending | — |
| 98 | Mast up | 0/1 | Pending | — |

## Evidence

- The chest already owns H-06010. The 35 additional drawer families use a vacant cabinet footprint in aisle two. The sign of each travel component describes the push axis in the book. The grip uses the actual travel vector.
- `504869b52` threads both folded ends around their hoops. Imported triangle intersections reproduced on both sides at 94.9–95.7% for HD-102 and 96.6–98.1% for HD-101. Resampling all six guards at 801 points each from 80% to handoff found no intersections with the previously installed frame or earlier pieces. Steel, automatic feed duration and player stroke endpoints are unchanged.
- `0412e6ce5` declares both drive names literally. The seven first-eye reference errors cleared. All five page checks, five head parts tests and six targeted runner contracts passed, including split coverage and CI timing projections.
- The supplied fixtures predate the 362 loose items, new seats and second drive. Scratch copies received the initial stock and the installed second camera root. The original snapshots and player save code received no fixture migration. From the range finder through the Robot finger boundary, stage fixtures passed 33 checks. The skull, bridge and camera recipe batches passed 29, 38 and 17 checks.
- Logs, route sampling and scratch saves are in `$SWARM_SCRATCH/HD7`. The default plan selected the diagnostic `stage_launch` for removed assets and rejected that name. Use named routine checks. The shipped text test flags the unchanged pelvis goal “From a front rope, pull the yellow strap until the belly locks down.” The verb follows the introductory phrase. Keep this separate from the new head text.

## Before main

Finish pending walks, guard inputs and branch checks. Separate rendered review, whole-suite verification and merge belong to the integration lead. No push.
