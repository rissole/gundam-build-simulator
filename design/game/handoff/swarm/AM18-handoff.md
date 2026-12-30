# AM18: judging the left arm's Astra models

Branch `swarm/arm-briefs`, worktree `.claude/worktrees/AM12`. Not pushed. This page replaces AM16's. Scratch files: `AM18/` in the swarm's scratch folder, older ones in `AM16/` and `AM12/`. The coordinator launches the runs, each in worktree `AR-` and its brief's number, and sends each run's commit when it ends. No worktree of a run is touched before that.

## Runs

| Brief | RUN | Judged | Left plain | Triangles on the robot | To know when judging |
| --- | --- | --- | --- | --- | --- |
| 12b upper shells | `arms_shells_upper` | **Not judged**, `6b3a8f6a` | none | 30,334 | See Next, 2 |
| 07c pauldron drum | `arms_pauldron_drum` | **Accepted** (`43b1a506`) | none | 34,278 | The dark line on the hoops is the briefed V groove, the specks are scallops, ribs and holes: whole in plain clay, every mesh closed |
| 05b frame again | `arms_frame` | **Accepted but for 338 and 340** (`df3b95e7`): no thread to be seen, fix brief [05c](../../../arms/model-briefs/05c-threads.md) | none | 37,230 | 331's step passed here; AM14's check may still refuse it |
| 10 tray | `arms_tray` | **Not judged**, `fa19fe02` | none | 44,506 | See Next, 3. Narrow `RELIEVED`'s `'*'` for 381 once it passes |
| 12a gauntlet | `arms_gauntlet` | running | | | Never tried whole: 735, 733, 739's core. 740's flat may read 76 where 70 is the limit |
| 11b cooler core | `arms_cooler_core` | **Merged, look not settled** (`8e1cdf92`) | none | 31,080 | See Next, 1 |
| 07b pauldron frame | `arms_pauldron_frame` | running | | | The sink 20 in, the ribs 20 thick and the gusset are reckoned, not tried |
| 02b drum cap | `arms_elbow_forged` | **Accepted** (`f5dd71f7`) | none | 62,762 | Only `cap(o)`'s outline changed, and its `r.plain` line is gone |
| 11a pump | `arms_cooler_pump` | running | | | 436 and 437 were never tried |
| 07a3 cheek end | `arms_pauldron_skins` | not launched | | | Goes last. Waits for AM14's commit, see below |

## What each run is looked at for

1. **The check, run again here** after the merge: last line of `run.py RUN` and of `accept.py`, the parts it names LEFT, and nothing changed but the run's own files.
2. **The brief, point by point:** each shape it asks for is there, and each change the run reports is one the brief can bear.
3. **How it was made shows:** forged, cast, milled, turned or folded. Ribs run to what they carry, pockets leave a frame, bosses stand under bolts. No side is just the plain solid's, unless the brief wants it calm.
4. **Holes and seats:** every bolt has a flat seat or counterbore with metal round it; bores and mating faces are bare and clean.
5. **Edges:** breaks of one width that meet at the corners. No sliver, spike, dent in the shading, open back or doubled face.
6. **Metal:** dark casting, bare seats, ivory and ochre as in `arm-mix.jpg`; wear only on edges, in no ragged patch or dashed line.
7. **Together** with its neighbours (`whole_view.py`): even seams, nothing through anything else, no gap that shows emptiness, the same edge width as the finished parts.
8. **At the player's distance,** from where he fits it and from the ground: its outline and largest forms still say what it does.

Points 1 and 4 send a run back by themselves. In the rest a fault goes back when it shows from where the player stands.

**Start files** aren't in git: copy `models/arms/work/RUN/` from this worktree into the run's own. **Launch:** `astra-run.sh WORKTREE RUN design/arms/model-briefs/BRIEF.md 'models/arms/(src/RUN\.py|RUN\.blend1?|output/RUN\.(glb|jpg))$'`

## The check: what changed, and its proof

| Allowance | Passes | Planted fault, refused |
| --- | --- | --- |
| `ENDED` 433, 2.8 at X | 2.7 | 4.0 at X; 2.0 at Y, where nothing is allowed |
| `ENDED` 455, 6.8 behind, 4.6 in front | 6.5 and 4.3 | A rounded trailing edge, 7.0; a sharp nose, 5.6 |
| `STEPPED` 454, 7.1 | Scallops 7 deep | 8.5 deep |
| `STEPPED` 447, 3.6 | Barrel turned down 3.5 | 5 deep |
| `SQUARE` 672, two long edges | Both square, the rest broken | An inner edge 520 long; a flange's edge 204 long |

`ENDED` 454 and `STEPPED` 433 turned out not to be needed and are gone. 442 may have 2,400 triangles. **`r.leave` is proven in a full round:** three parts left plain, the runner passed, `accept.py` said "PASS, but 3 left plain"; a left part that is shaped afterwards is refused.

`RELIEVED` still lets 381 sink every seat (`'*'`): it moved none in the tries, so narrow it once a run of it passes.

## Next

1. **11b, one doubt: the blade 455.** Where the wing meets its root plate it ends in a pointed block, as in `look-AR-455-0.png`. Look at the whole fan: if the block shows between the blades, send it back for a root that flows into the wing. The rest of its sheet is good. 448's exception is one `r.plain` line in the run's own script; the check is untouched. Not looked at close up: 443's bosses and 449's ring grooves.
2. **12b.** Look at: 724's one relief behind the jaw; whether the shield's fields, 6 proud, show; the dark specks on the long edges of 750 and 752. They are not 07c's fault, which was none. A guess to test in plain clay: brief 12b asks for breaks of 4 and 5 there, and brief 07c says a facet under 8 between two bends wears black. Then one shared rule is wrong, not the parts.
3. **10.** 381's wing is cut back 16, not 22: measure the neighbour it was to clear. 395's thread should be bare steel, not worn ochre: the coordinator allows changing that material by hand, then the round again.
4. **05c waits for a yes:** two boxes in `design.GROOVED` (338: Y 178 to 205; 340: Y 192 to 205, each only round its thread) and 1,500 triangles for each. Then plant a fault: a groove beside the box must be refused.
5. **AM14 (`swarm/arm-base`, worktree `RV3`) changes the check itself.** Its last commit (`1223014f`) conflicts here in `shape.py` only; its uncommitted work also changes `arms.py` and `accept.py`, where `r.leave` stands. Keep `ENDED`, this branch's `STEPPED` boxes and `r.leave`, and its `known.csv`. Two rules it drops (folded sheet, low steps) then no longer excuse anything, so every run judged here needs its round again and may need rows in `known.csv`.
6. **07a3 is ready the moment that merge stands:** its brief is already written for `known.csv`. It needs one round of `arms_pauldron_skins` passed on the merged tree, nothing else.
7. 12a and 12b meet at full bend: the shield's fields (723, 6 proud) and the leaf's hood (735, 9 proud) leave about 4 at 140°. The check sees only the rest pose, so measure it when both are made.

**Tools** in `AM18/`: `bring.sh RUN KB COMMIT TITLE` merges a run, does its round and `accept.py`, and commits only if both pass. `close.sh` takes close-ups, with or without the metal, and counts open edges, empty faces and slivers. `together.sh` shows runs beside each other. Two close-up jobs were still queued for a slot: `11b-near.jpg` (reads `AR-11b`) and `12b-near.jpg` (reads `AR-12b`).
