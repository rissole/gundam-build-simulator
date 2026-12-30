# AM1 • Left arm models

Recover from [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in main. Branch `swarm/AM1`, worktree `.claude/worktrees/AM1`, from main at `e36e365f`. Not pushed.

**Done**

- [Run order, readiness and shared page](../../../arms/model-briefs/README.md), [every number and its maker](../../../arms/model-briefs/groups.csv).
- **Run 1, the bone's box: accepted, awaiting a fresh review.** Nine numbers, eleven pieces, 924 KB. [Brief 01](../../../arms/model-briefs/01-bone-box.md), [01b](../../../arms/model-briefs/01b-walls-and-foot-rib.md) for the walls and foot rib, [01c](../../../arms/model-briefs/01c-edges.md) for the outer edges. Script `models/arms/src/arms_bone_box.py`, sheet `models/arms/output/arms_bone_box.jpg`.
- **Run 2, the elbow's forgings: passes, cap AR-261 still too plain.** Six numbers, fifteen pieces, 1448 KB, awaiting the same fresh review. [Brief 02](../../../arms/model-briefs/02-elbow-forged.md), script `models/arms/src/arms_elbow_forged.py`, sheet `models/arms/output/arms_elbow_forged.jpg`. The brief asks for a dished cap and `arm-mix.jpg` shows concentric steps on it; the model is a flat disc with a boss. A short run 02b should cut one or two turned steps inside radius 165, within 1600 triangles (1248 used). It's the face everyone sees at the elbow.

| Run | Time | Steps | Tokens the run printed | Result |
| --- | --- | --- | --- | --- |
| 01 | 587 s | 31 | 70,757 | 6 of 9 kept. 155 failed the check; 153 and 158 passed it but showed scattered slots |
| 01b | 381 s | 18 | 44,817 | All nine pass, rebuilt by the lead with the same result. Inner faces of 153 and 158 kept flat behind the lifting lugs by `r.plain` |
| 01c | 367 s | – | 43,646 | All nine pass at the first round, rebuilt by the lead with the same result |
| 02 | 1653 s | – | 63,649 | 252, 255, 261, 254 pass. 259 failed on two faults of the drawing and the check, see Decisions; the lead mended both and rebuilt: all pass |

The weekly quota read 99 to 100% throughout. Expect 6 to 28 minutes a run and a correction run for about one in two.

**Accepting a run**

1. `run.py RUN` again, by yourself: it must end in PASS. It then leaves `work/RUN/passed.json`, and `accept.py` refuses without it or when anything it stood on has changed.
2. `accept.py RUN KB`, then `run.py RUN look` for the doubtful parts, beside `arm-mix.jpg`, `boosters_thrust_forged.jpg` and `models/chest/output/chest_base_mounts.jpg`.
3. A pass on numbers isn't a pass on looks: ask whether each part shows what it carries.

**Before each launch**

1. Status file under 15 minutes old, no checkpoint, pause or `PAUSE` file, over 35% left.
2. A fresh agent has checked the brief's numbers. Everything is committed.
3. `start.jpg` and `facts.txt` exist in `models/arms/work/RUN/` (`run.py RUN start`). A new run also needs its square edges named in `design.py`: print what is counted with `edges.py -- arms RUN` and see that it matches what the brief orders.
4. The coordinator's shared launcher checks the quota, takes an Astra slot and watches for stray changes. Blender waits for a slot through `SWARM_SLOT`. Don't edit this worktree while a run is on: the watch stops it.

**Square edges are checked** by `edges.py`: at most 35% of the outer edge a brief orders broken may stay square, as on the chest's finished mounts (0 to 39%). Proven on the bone before 01c: all nine parts refused, 89 to 100% square.

The user authorised Astra with its sandbox off on 29 December. Task text: "Read design/arms/model-briefs/NN.md and do that run."

**Next, in this order**

1. **[02b, the drum cap](../../../arms/model-briefs/02b-drum-cap.md): ready.** A fresh agent checked the numbers and found none wrong; its two small additions are in. The section was turned as a test: it passes `check` at 1,520 triangles with 40 sides. The broader flank it also allows is worked out, not tested. It needs no change to the tools and may start once the review of run 2 is in. Allowed paths: `models/arms/(src/arms_elbow_forged\.py|arms_elbow_forged\.blend|output/arms_elbow_forged\.(glb|jpg))`.
2. **[01d, the bone's ends](../../../arms/model-briefs/01d-bone-ends.md): a draft.** Once the review has let go of this worktree: `git apply design/game/handoff/swarm/AM1-design.patch`, commit, delete the patch, `run.py arms_bone_ends start`, view `start.jpg`, then one fresh number check. The patch changes `design.py`, so `accept.py` will ask for runs 1 and 2 again: run 2 comes anyway with 02b, run 1 needs `run.py arms_bone_box`.
3. **02c, the rest of the elbow: not begun.** Astra makes three: AR-251 roll plate (720 × 700 × 20, one field between each pair of the eight spoke seats), AR-257 hollow axle (1200 long, radius 80, bore 35, threaded ends of radius 79) and AR-263 line guide (hooks over the link's web, 1 off its face). All three pass the check as drawn. On the plate, eight tie-screw tips end 3.5 under the top face at X ±153, Y −235, −100, 55 and 220: no field there. It needs form on both faces: the flats are 252 wide on top and 233 below, 315 allowed. The axle is a seat almost all along, so its form is the threads and the ends. The patch names the run `arms_elbow_rest`.
4. **Scripted pieces: done, all pass, not reviewed.** 20 bone numbers (46 pieces), 6 elbow numbers (20) and the 43 missing screws, pins and rings (452). `models/arms/arms_{bone,elbow}_simple.blend`, `models/hardware/arms.blend`, with glb and sheet in the `output` folders. Rebuild: `batch.py -- SET`, `hardware.py -- arms`; `batch.py -- faults` proves the refusals. The batch also holds each part's extents to 1.5 mm of the design's and refuses a set that leaves out a number: the shared check passed a pin 3 mm short.
   - Weak, for the reviewer: AR-168's thread is 0.22 deep (deeper moves its seat), hardly visible; AR-173's barrel is all seat, so no thread; AR-176 reads as a plain block; AR-264 keeps sharp edges (breaking them folds faces).
   - Departures: no oil grooves in AR-162 and 256 (the design calls for oil bronze and no groove); AR-179 bends at radius 12 (wider runs into grommet 178); AR-260 keeps the drawn four spanner holes against `elbow.md`'s two (Build Sequence to settle). `groups.csv` still names Astra for AR-167.

**For Build Sequence: AR-184, the bone's cap, is drawn open in front.** Its hollow (`bone.py`, X 0.499, 0.042 long) runs through its own front disc at X 0.535 to 0.540. The patch closes it for the model by ending the hollow at X 0.535, where nothing else stands. The drawing still needs it.

**Lessons for the next briefs**

- Start a lead on one brief: reading the tools and shared pages alone took this one past 100k.
- A plate 16 thick can't take form 5 deep on both faces by turns: give it the same bays back to back, 6.5 outside and 3 inside, and list each bay's four edges. Check them against every hole first.
- `facts.txt` calls a face "room" though a screw tip ends 0.5 to 4.5 under it. List those tips in the brief.
- Name one repeated shape for small free areas. Left open, they come back as odd holes.

**Decisions**

- The elbow's parts may not stand out past the drawing at all, so the design's own sweep of the bend still holds for them. `TIGHT` in `design.py` enforces it.
- The motors stand as neighbours of the bone at the delivered 15°. Other poses are the design's check, so the bone's briefs limit what stands out there.
- One seat point of AR-158 lies 0.7 mm off the design's own solid. `arms.py` drops a stray like it and stops at more than two.
- The elbow's drums and caps are dark all over, as in the approved mix. The amber rings in `close-rams.jpg` belong to the option that wasn't chosen.
- The check doesn't know the mast or the cart. Seats for them are held by the briefs' words and by looking.
- **Drum AR-259 is solid where its drawing shuts in a hollow** (radius 107 to 130 round the bore, and behind the rim). Nobody can see it and it can't be cast shut. The block-out hides it from the check through hairline gaps. The drawing itself still has it: Build Sequence's to settle, 7 litres of metal.
- The drums roll on each other along their rims, and brief 02's groove runs through that line. `GROOVED` in `design.py` lets that one strip go, X 526 to 532, and nothing else.
