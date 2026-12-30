# AM2 • Left arm models: forearm frame, tray, cooler, then the hand

Recover from [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in main. Branch `swarm/AM2`, worktree `.claude/worktrees/AM2`. Not pushed.

**Every Astra launch is on hold.** On 29 Dec the session's permission check refused the tray's launch. The coordinator has put it to the user as one decision for tray, frame, cooler and hand. **Launch none of them, and try none to see whether it passes, before the coordinator passes on what the user decided.** No run is going and no slot is held.

| Run | Brief | Numbers checked | State |
| --- | --- | --- | --- |
| `arms_tray` | [10](../../../arms/model-briefs/10-tray.md) | yes | First launch stopped itself after 41 s over a thin wall that is the design's own; brief corrected. **Nothing modelled** |
| `arms_frame` | [05](../../../arms/model-briefs/05-frame.md), then [05b](../../../arms/model-briefs/05b-frame-again.md) | yes | Five of nine kept (332, 333-I, 333-O, 337, 346). 05b mends 331, 345, 338, 340 |
| `arms_cooler_pump` | [11a](../../../arms/model-briefs/11a-cooler-pump.md) | yes | Ready |
| `arms_cooler_core` | [11b](../../../arms/model-briefs/11b-cooler-core.md) | yes | Ready: start sheet made, limits set (444 takes 1,640) |

Start sheets and `facts.txt` for all four are in `models/arms/work/RUN/` (not in git).

**Once the user has allowed it,** in this order, one at a time, everything else committed first:

1. `<scratch>/bin/astra-run.sh AM2 RUN BRIEF 'models/arms/(src/RUN\.py|RUN\.blend1?|output/RUN\.(glb|jpg))$'`
2. It must end in PASS: `SWARM_SLOT=<scratch>/bin/blender-slot python3 models/arms/src/run.py RUN`, then `python3 models/arms/src/accept.py RUN KB` (tray 1550, frame 2150, pump 1700, core 1350).
3. `run.py RUN look ...` and judge the shape beside the bone, the chest and [the approved arm](../../../arms/images/arm-mix.jpg). Passing numbers with a poor shape is a refusal. Commit, or write down why not.
4. Frame only: the five kept parts must come out unchanged. Compare with the first run's export, scratch `AM2/frame-run1/arms_frame.glb`.

**Then the hand** (fingers, thumb, palm): cleared for modelling on `swarm/A11` at `c3f6bbd3`. Ask the coordinator to have it merged here; its briefs aren't written. Edge bevels about 3 mm where the hand cart grips AR-621 and AR-638 and at the mouth of AR-564's recesses. After that a script run for the plain pieces: seals, pipes, bushes, dowels, packings, stops, poles, collars, springs, the sealed plugs.

**Proven.** The design passes the shape check and planted faults are refused: 331 and 337 earlier; 381, 387, 431, 439, 447 and 451 now (42 cases). The cuts listed in 10, 11a and 11b stay 6 or more from every oil bore on 381, 431, 443 and 451, and 4 or more on 439. A fresh check confirmed it on 29 Dec; the corrections it asked for (05b, 11a, 11b) are in but not seen again.

**Not proven.** Nothing of tray or cooler is shaped. The checks don't know the cart, the mast or a bent elbow.

**Lessons**

- **Walls the design already has stay as drawn.** A brief's smallest wall is for new cuts only. Measure the plain solids first and name the thin places. `models/arms/work/checks/` has `thinwalls.py` for that and `cuts.py` for cuts against bores and neighbours (not in git).
- Threads and splines: 0.5 deep, 0.35 on parts under 60. Look where a neighbour bears before turning a step.
- Lay bays out as one pattern with every edge given; "fields cut by ribs" came back as slivers.
- Start sheets take 5 to 17 minutes of Blender: make them ahead.
