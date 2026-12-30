# AM4 • Left arm: shells, wrist, wrist rams, shoulder motors

Recover from [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in main. Branch `swarm/AM4`, worktree `.claude/worktrees/AM4`, from `9fd13baf`. Not pushed. **No Astra run has started and no model exists yet, but the turned gaiter AR-747.**

**Waiting for the user: the launch.** On 29 December the lead's session refused to start `astra-run.sh` ("Undermining Oversight"). The coordinator put it to the user and said to hold it: no retry, no other wording, no other lane. Launch only after that answer.

**Ready to launch,** in this order:

| Brief | NAME | State |
| --- | --- | --- |
| [12a, the gauntlet's outside](../../../arms/model-briefs/12a-gauntlet.md) | `arms_gauntlet` | The fault test refuses a wrong AR-730 and AR-736. The corrected numbers were checked again |
| [12b, upper shells](../../../arms/model-briefs/12b-shells-upper.md) | `arms_shells_upper` | Tables applied. A fresh check gave 22 findings, all in; nobody has read the corrected text again. The fault test refuses a wrong AR-748, 746 and 752 |

The command for each is the launcher's, with the run's own `src/NAME.py`, `NAME.blend`, `output/NAME.glb` and `.jpg` as the only paths it may change. `start.jpg` and `facts.txt` stand in `models/arms/work/NAME/`, which git ignores: after a fresh checkout make them with `run.py NAME start`.

**Found out**

- AR-748 and AR-746 were off the design because their half rings were read as drawn, in 24 flats, 1.3 mm inside the circle. `models/tools/solids.py` now reads a true ring cut in half. AR-473 is drawn the same way.
- AR-747 is a turned piece: `gaiter` in `models/arms/src/arms_shells_upper.py` makes it, 8,208 triangles, and the check passes it.
- The raised fields of 12a and 12b, 9 proud, were run through the design's own motions with its own overlap test: leaves 0 to 44° open, the skirt's whole 580 rise, the elbow 0 to 140°, and 4,885 poses of shoulder, roll and lift. They touch nothing where the arm must be free. In 97 folded poses the design doesn't promise free, a field meets the body or legs; at 1 mm it is 95. Not in it: the opening tool, mast and cart grips, and how close the fields come. This proves the briefs' boxes: a finished model still needs the same look.
- On AR-752 the test's "moved 1 mm" prints NO: the part is refused, but for its hole's wall, not for its kept points.

**Drafts by helpers, not checked.** Read each, then a fresh number check: that found 14 and 22 faults in the first two.

| Brief | State |
| --- | --- |
| [12c](../../../arms/model-briefs/12c-shells-frame.md) carriers | [Its tables](../../../arms/model-briefs/12-design-draft.txt) are in `design.py` with 12b's. No start sheet or fault test yet |
| [08a](../../../arms/model-briefs/08a-wrist-drive.md) wrist drive | Apply [its tables](../../../arms/model-briefs/08-design-draft.txt) |
| [09](../../../arms/model-briefs/09-wrist-ram.md) wrist ram, [03a](../../../arms/model-briefs/03a-motor-body.md) and [03b](../../../arms/model-briefs/03b-motor-core.md) motor | Apply [their tables](../../../arms/model-briefs/03-09-design-draft.txt) |
| [08b](../../../arms/model-briefs/08b-wrist-joint.md) wrist joint | Leave it: Build Sequence is completing `wrist.py` (AR-472's slots, AR-480's inner face) |

**Settle before those runs**

- 03a and 03b: `swarm/A12` at `6fa06403` (not yet reviewed) defines the open face in `motor.md`: the 0.7 lip runs all round the closed face and on two 74° arcs of the open one. Read that page there before finishing 03a. The wrist ram and wrist drive kept their shapes: model the jaw as drawn.
- `parts.csv` and `groups.csv` list old sizes for some of AR-214, 216, 217, 218, 223 and 227. Leave that until the branches merge.
- Motor: put gear AR-105 in `arms_motor_core`, and give rod eye AR-146 to Astra in `arms_motor_body`: `groups.csv` calls it `script` only for a word in its name.
- By script, not Astra: AR-745, 749, 751, 753, 754 and the thin rings AR-513, 514, 523.
- AR-126's fins, 2.5 proud, haven't been through the pose sweep in `motor.py`. The thinner barrel AR-515 has no strength sum. How far the wrist forks reach toward AR-517's eye isn't in the sources.

**After each run:** `run.py NAME` again by yourself, `accept.py NAME KB`, then `run.py NAME look` beside `hero-gauntlet.jpg`, the turnaround, the chest armour and AM3's pauldron. A pass on numbers with a poor shape is a refusal. Commit each accepted run.

**Time:** a start sheet takes 5 to 9 minutes, a fault test 2, a single part 5 (the gaiter). Queue them before the brief is ready.
