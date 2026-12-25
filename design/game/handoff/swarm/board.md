# Swarm board

Written only by the coordinator, in the main checkout. Opened 2026-12-24.
Rules: [plan](../../christmas-swarm-plan.md). Worktrees: `.claude/worktrees/<packet>`, branch `swarm/<packet>`.

## Current shift

Coordinator replaces this block as work changes. Follow [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) after every restart or compaction.

- **Window:** 25 Dec 22:47 to 26 Dec 08:47 AEDT (user: 10 hours). Last limit reset 22:20; the next reset time isn't confirmed. **From 08:02: only reviews, merges and handoffs.** The user also wants the same discipline before any known reset.
- **Goal, keep through every compaction:** follow `design/game/christmas-swarm-plan.md` and this file, `design/game/handoff/swarm/board.md`. Finish before opening. Run `python3 models/tools/claude_run_stats.py` at each dispatch and report. Handoffs at 160k, stop near 200k.
- **Priority 1, F10: on main and pushed** (`b968167f`, 01:20, merge-11; review "merge" after two fixes, all runs green). Leftovers built at `8e527436` on `swarm/F10`, run 51800096556 (coordinator watches): full hip cylinder benches, the crane named in every rig's refusal, the look after save and load (left-leg walk now 9 cases). When green: a short review, then merge-12. Then an eighth lead: the proof on `810b4d78`, `run_review.py` table, docs, `ci_seconds`, and why diagnostic `backpack_preflight_test` hits a `spreader_points` script error. **L6b** has main merged in and one more wrong cue fixed (`1834b11b`); reviewed: "merge after fixes", one must-fix (STEP 50: take the hydraulic pipes first and their place never glows) and no pictures yet; a lead does both. **`swarm/merge-12`** (V1 worktree, pushed): L6b and F10's leftovers, the left leg's walk in 12 parts. F10's own run 51800096556 failed one case, `cue_pelvis` p0.7: after save and load the teleporter is lit, not the crane's magnets. The short review also says "merge after fixes": a script error when a build blocks a rig, and a crane load on its stand called "the crane". The eighth F10 lead (01:50) takes all three, then **pages whose second part, taken first, lights no place** (the walk never tries that order). merge-12's first run 51801198819: `cue_pelvis`, and `cylinder_bench_room_input_test` crashes at `coil_winder.gd:467` only with L6b merged in (with the eighth lead); stage check 51801198234 green. **F10's fixes for all of these are pushed, `e2ce7073`, run 51805238652** (also: a save in mid-hall put the player at the entrance; a later part taken first now lights its place on every page, walked in every stage). Follow-up, Workshop: L6b's shelf is too low for a finished hip cylinder, so with full benches it lies on clear floor; raise the shelf. **Both leads' fixes are merged in, `535f7ff8`, pushed: tests 51806347576 (one failure, a test's own code), stage check 51806346565 green, recheck "merge".** Its small points and the test are fixed in V1's local commits after `535f7ff8`; push them once 51806347576 ends, tests green on that push, then main. L6b's pictures judged by the coordinator: good. Look points for the playtest checklist with the merge: loose hose ends and half-wound nuts read only by their glow; three line ends stop over the knee until the crossovers (V11) come; the harness looks like a third pipe. To move main it needs: its test run and stage check green, both branches' fixes merged in, and a short recheck of each. Leads fill up in about 20 turns: give one or two cases each and say to grep.
- **Priority 2, workshop look.** The user, 2026-12-25: "for the blue, think more like a blue steel factory/warehouse, the screenshot provided is much too flat. definitely not the mid blue." **V4a** first version (`8e91733b`) went to the user 23:45, no answer yet; **look finished** at `af39de32` (pushed), judged good by the coordinator, final pictures sent to the user 00:45 (`scratchpad/V4a/final/`), no answer yet. Triangles 1.06M to 1.30M, draw calls slightly down. Clashes cleared at `9b52cd42` (main merged in): column lacing narrowed, `Panel B` moved. Run 51802006302 green but for the known reach checks; 51802006014 (every stage) going. **Reviewed: "merge after fixes"**, look right: yellow border lines outshine the amber cue, stale docs. All fixed at `b2db9712`, ribs now down to a 0.5 m kerb, dressing 94k to 62k triangles; every-stage sweep 51802006014 passed. Pictures judged by the coordinator 02:20: good, ribs and bay lines right, sent to the user. Tests 51804498251 green but for the known reach checks. **One must-fix left:** the foot pit's yellow edge and the old aisle line still bleach past the amber cue; a small lead is on it (`scratchpad/V4a/final3/`). Then a short recheck and the user's yes. Seen on the way: a rider can't fetch the right arm, the platform would hang outside the east wall and the game refuses; not from this branch, not started. **Main only after the user has seen it and not objected; ask once at the merge.** **V4p** done (`dcbcb92b`), in merge-10. **Then V4b.**
- **Crane teleporter, decided by the user, 2026-12-25:** "do a combo of A and C. a pad you stand on, with a waist-high rail and large operation button". Painted (`crane-teleporter-final.jpg`). Brief, placement and list of game changes: `C1-teleporter.md`, `C1-notes.md` in `design/game/workshop-look/model-briefs/` on `swarm/V3` (local). One 1.2 m pad at (7.4, 23.6). **Model built and committed** (`0586167b`, 15,754 triangles, every check passes, two rounds; picture sent to the user 00:45). Next: a game packet from the notes, after F10 and V4a; tune the glow there to amber, it reads yellow in Blender. Open with the user from the playtest: is one teleporter enough from the far end of the parts hall? **Astra and Blender:** Blender crashes inside Codex's sandbox and auto mode refuses Codex without it. So Astra writes the scripts in the sandbox, the coordinator reads them, runs Blender and the check, and resumes the thread with the output and sheet (`codex exec resume ID -c sandbox_mode='"workspace-write"'`). Works well. The user has been asked whether Codex may run without the sandbox; no answer yet.
- **Chest files:** CH5 finished at `55a0932d` (handoff `CH5-handoff.md` in its worktree, tip `88711959` local). GitHub run 51782410329 green. Reviewed at `88711959`: "merge after fixes" (two finished units over 60 kg moved by hand, the trolley's missing behaviour not said, `base.csv` contradicts itself). Closed at `d17a0ea3` (whole check passes, GitHub 51789256424 green); rechecked: "merge after fixes", the front ties (158 kg each) still go on by hand and the new `units` check misses units fitted on a plain build page. Both closed at `e7104c2a` (run 51796022221; the neck foot and the top's nose were too heavy by hand too). Rechecked: one must-fix, the 2.1 t neck tips off its foot when the crane lets go. **CH5 and A3 are one packet: `swarm/A3`, `f2dade84`, pushed** (run 51802579486). The neck stands on trestles; both heavy exemptions are gone; ring half's 22 mm move is clear. Reviewed: "merge after fixes". Neck, core frame, hub motor and merge hold, **so CH5's data is final and Astra's chest runs 11 and 18 are free.** The shoulder's handling isn't: lifted by its test ball the rod would snap, heavy units turned by hand. **Shoulder now on the planned socket stand, turned by hand wheel, lifted by three eyes (`49029c48`); a second lead (02:19) mends the turning-over check, the pages, then the full check.** It gives the shoulder one support that holds and turns it, then a full check and a short recheck. Needed later: a place in the hall for the trestles near the neck, models for trestles, straps and eyes. Then a merge batch. **New from CH5, not started:** `homes.csv` can't be regenerated, the plan is one rack slot short for the chest armour (Workshop lead); the hatch opener is far too weak at its true 368 kg and needs springs or two drives with a brake (Build Sequence, with a builder; `hatch.md`); `sockets.trial` has the player lift over 2 t by a handle (A3 half fixes it). Known: the parked ring half was moved 22 mm out, full chest check not rerun; `thumb` half done.
- **Workshop, not started:** the socket stand needs about 2.2 m width while turning, the plan has 1.6.
- **Astra: chest run 11, script written, in Blender round 1 (02:25), thread `01a2adc5-8df0-7440-a395-11a1e5da2837`** (17 sealed parts; thread id in `scratchpad/ch11.log`, last words `ch11-last.txt`). Each round: read `models/chest/src/chest_sealed_b.py` in the M3 worktree, run `python3 models/chest/src/run.py chest_sealed_b` from its root, view `models/chest/output/chest_sealed_b.jpg`, resume with `codex exec resume ID -c sandbox_mode='"workspace-write"'`; at most two rounds; then commit on `swarm/M3` (never push). **M3 is settled:** tree clean at `5ca8c6a6`, seat accepted, one tool set (`models/chest/src/`), `M3-handoff.md`. Next: 10 and 16 (redraw their start sheets first: `run.py chest_door_screens start`, `run.py chest_top_backs start`; not reviewed); 18 held, a Modelling lead must try the four forgings' new rows and rerun groups 1 to 5 and 7 on the new data. 6 and 5b wait for the shoulder. Storage models S1 and S2 (`07b5bd05`, `swarm/V3`) and the teleporter (`0586167b`) are unreviewed.
- **Paused earlier** (cut off 20:57 to 21:06 by the limit, work kept): A4 mast (dirty: `mast.py`, `mast_place.py`, two paintings), the rest of A3 (ring, elbow, thumb, palm), M7 (never push), C3 (`workshop_smoke_test` failed in run 51765534081), V3's C2 and G1 briefs. Not started and staying so: V4g, W5, T3, F7, L5 and later.
- **merge-10 is on main and pushed** (`07fb415c`, 00:08): V1, F10b (chest plugs, seen in pictures), V4p, part pictures, picture tool. Review: "merge". Main's own run: 51790003896. Follow-ups, small: a trolley parked on an empty rack's spot makes the crane hang the shin over it without refusing (`empty_stands.gd:75`); `look_shots.gd:180` counts skipped places as done, so a run with gaps is green.
- **With the user, no answer needed to go on:** V4a's first version, the hall and teleporter paintings. For the playtest checklist after merge-10: the hip cylinder parts are now 19 to 25 m from the workbenches (were 2 to 5). V4p follow-ups: the crane should refuse, naming the part, when a loose part blocks a rack's posts; the hip bearing's title board stays up at `complete`.

## Packets

| Packet | Owner | State | Commit | Blocked on |
| --- | --- | --- | --- | --- |
| L1 leg rig names the missing part | Integration | **on main** (batch 1) | `9a8e15c3` | |
| L1b rest of the calf by hand | Integration | on main (batch 3), both slices; facts for L3 in `L1b-handoff.md` | `8b582521` | |
| C1 crane names the part to fit first | Integration | written: `git revert 27bb3b49` brings it back. Blocked: touching `service_crane.gd` makes the review job check 15 stages, over its 20-minute limit, and the chest and backpack stages fail its reach checks on main too | `1a30b475` | those two stages fixed, or gone with F4 |
| F1 [upper-body interfaces](../../../torso/upper-body-interfaces.md) | Build Sequence | **on main** (batch 1) | `9a8e15c3` | |
| F2 chest concept sheets | Look | user: "Chest 1B", 3.8 m deep; belly plates A and vents A stand. Side views of the sheets are out of date | `f86154c5` | T1 |
| [T1](T1.md) chest at 3.8 m deep: shared numbers | Build Sequence | on main, recheck "merge": Y -1.50..+2.30, frame, cockpit, dock, shoulders and waist joint unmoved. Look's three pages, `final-assembly-plan.md` and the mannequin still say 2.85 m | `6a9ba3b4` | |
| [CH1](CH1.md) how the chest is built, rig and controls | Build Sequence | done; user: "Chest build 1A, 2A". Last fixes `53908b6e` are covered by CH2's review | `c72aab3b` | |
| [CH2](CH2.md) the chest from single pieces: frame, cockpit, seat, sticks, hatch and more | Build Sequence, with builders | designed: 20 sub-assemblies, 3,772 pieces, 843 part numbers, 476 pages, about 9.8 h. User, 2026-12-25: "Chest screens A". A fresh lead does power for intakes and hatch, bench stretches, the second review and the model runs | `b91ea538` | |
| [BP1](BP1.md) heroic backpack | Look | user: "Backpack A", tall boosters; back vents dropped | `c8af872d` | |
| [BP2](BP2.md) the tall boosters: fit, build, opening, controls | Build Sequence | done: no crossings, 59 states without a dead end; last fixes covered by BP3's review | `a49d194d` | |
| [BP3](BP3.md) the boosters from single pieces: engines, hinge frame, beam, tops | Build Sequence, with builders | designed: 4,304 pieces, 663 part numbers, 351 pages. **User, 2026-12-25: "Boosters yes, core B"**: build approved, and the core stays in sight between the bells, so the two core covers go. Last fixes in review, then the covers come out | `b8542895` | |
| F3 [space study](F3-space.md) | Workshop | **on main** (batch 1) | `9a8e15c3` | |
| F5 where the rest of the parts go | Workshop | closed: the user rejected refilling. Counts reused by F6 | `d44b95c0` | |
| [F6](F6.md) room for the whole robot from the start | Workshop | [design](F6-storage.md) on main: the hall goes 12.8 m deeper through its back wall. Slice 1 reviewed as sound; fixes to the later armour rows not rechecked: review them again with slices 3 and 4, on T1's and BP1's sizes | `d2c94b42` | |
| [F6b](F6b.md) aisles 1 and 5 go deep | Workshop | on main; full stage check green; two items to play (checklist) | `7062da78` | |
| M1 leg model repairs | Modelling | accepted, tests green, on main (batch 2) | `7ccc05a0` | |
| F4 which torso, arm and head stages survive | Integration | done, reviewed, its fixes not rechecked; read `F4-stages.md` | `dfa6d8b6` | |
| [S1](S1.md) shoulder centre 2.20 → 2.45 in five generators, one change | Integration | on main (batch 6). Left: 0.25 m in `shoulder-and-upper-arm.md` 338, 694-695 and `workshop-reorganise-plan.md` 95 | `33871ddd` | |
| [W1](W1.md) the workshop plan for the core, chest and boosters | **Astra**, for Workshop | round 3 reviewed: machines and storage accept with fixes, slice 1 (the core's place) back for a small redo, now W3. Hall growth can come in stages; the rest of the fixes wait for the chest's and backpack's final lists | `ea2fc650` | |
| W3 the core's place in the game | Workshop | on main: 23 columns, screw drawers, all 770 pieces in stock, waiting rack (23 places, `waiting_rack.gd`). Switch for builds: `CORE_STOCK` in `core_storage.py`. Reviewed "merge"; stage check green (run 51724408017). Next packet: clamps, yoke, bridge, crane trip, order gates, putting a piece on the rack | `7e74b2c4` | |
| TR1 a parts trolley | Workshop, Integration | on main, with Astra's model (F9) | `swarm/B1` | |
| F8 undo to the trolley, room for it, struts by input, faster loading and bolts, tests split | Integration | on main; stage check green (run 51747711888). The arm rig's own tests are diagnostics and weren't run after its rails were shortened | `75b32d80` | |
| F9 Astra's trolley in the game, "Invalid child assembly", last slow tests | Integration | on main; stage check green (run 51754887488). Next slowest tests: `rear_up_ride_test` 89 s, `foot_rig_refusals_test` 80 s | `467a2229` | |
| LK1 glass, screen glass, leather, motor green | Look | on main; list in `design/visual-design/chest-finishes.md` | `1dadcf18` | |
| [W2](W2.md) aisle 3 deep, with a shared hardware bank | Workshop | slice 1 on main, stage check green (run 51703476785). `robot_workshop_test`, `pitch_build_test` and `pockets_workshop_test` were edited but not run | `6596f883` | |
| P1 power core: concept sheets | Look | approved by the user, except the rear door (P3) | `87ef52ff` | P3 turn 1, then a door picture |
| P2 power core: build and controls | Build Sequence | approved by the user, except the rear door | on main | |
| [P3](P3.md) core with a hinged pressure door | Build Sequence, Modelling | on main | `224e0c83` | |
| [P4](P4.md) the core from single pieces: latch, heart, coils | Build Sequence, with builders | on main: 770 pieces, 154 part numbers, 87 pages; reviewer "Merge", "Launch all nine". User, 2026-12-25: "Core springs A", the latch's springs stay in sight | `224e0c83` | |
| M2 the core's nine models | Astra, Modelling accepted | on main, all nine; [for the game](../../../torso/core/for-the-game.md) | `d0551aca` (squashed) | |
| C-I1 the core's parts in the game | Integration | on main: 770 pieces with models, seats and order; not loaded in play yet. Stage check green (run 51713763820).  PC-228's countersinks, PC-252's flats, lighter PC-235 and PC-218 repaired (`swarm/M4`, `34f7eeba`) | `e2036fa9` | |
| C-I2 the coils, leads and earth cap, wound by hand | Integration | on main; new stage "Power core coils", 41 steps; stage check green (run 51752533692). Last commit (the stand under the reel) not reviewed | `6ba9ec4a` | |
| C-I3 the core's rig: clamps, yoke, bridge, crane pickup, order gates | Integration | paused: handoff on the branch; `workshop_smoke_test` fails at `fe4e76e4` | `swarm/C3` | |
| M3 the chest's models | Modelling writes briefs, Astra models | runs 1 to 5 and 7 (cockpit) made; run 7 being judged, 1 to 5 rebuilt with the newer tool, then the merge batch (goes before M7). Astra next: 9, 10, 16; 11 and 18 after CH5; 6 and 823, 839, 849 after A3's shoulder. Never push `swarm/M3` | `swarm/M3` | |
| BP5 the boosters from single pieces | Build Sequence | on main (squashed; never push `swarm/BP1`, its history has home paths): 4,243 pieces, 665 part numbers, 348 pages, 32 model groups in `design/torso/backpack/model-briefs/`. Every check passes. Next: briefs for groups 01, 02 and 11, then a look check | `28969ab8` | |
| CH3 one number, one shape | Build Sequence | on main: 3,850 pieces, 916 part numbers, 486 pages; `whole.py fit` passes | `1b984263` | |
| CH4 the core frame ("Core frame A"), arm motors, checks, numbers | Build Sequence | on main (squashed; never push `swarm/CH1`, its history has home paths; start new chest work from main): 21 sub-assemblies, 4,056 pieces, 973 part numbers, 509 pages. Core frame 210 pieces, 23 pages. Four must-fix findings fixed, fixes not re-reviewed. Open: crane with 259 kg more, hand room at the long clamp nut and sill wedge, `design/game/workshop-upper-body/plan.py` has old numbers and no core frame | `357b7102` | |
| A1 left arm's [direction](../../../arms/direction.md): how it's built, ranges for the robot fitting its own head | Build Sequence | on main. **User, 2026-12-25: "Arm C+B, 1A, 2A / mast is great design!"** Last fixes not rechecked | `2a868fbf` | |
| A2 left arm's [sheets](../../../visual-design/arm-sheets.md) | Look, Astra draws | on main; look C+B chosen. Before detailing: does the forearm clear the pauldron past 130° of bend; elbow rams at 0.26 fit the guard; fist 0.3 m wider | `0ef58167` | |
| A3 the arm from single pieces: turning shoulder and chest socket first, then motors, bone, roll ring, elbow, forearm, wrist, hand, pauldron, armour | Build Sequence, with builders | chest part being reconciled with CH5; the arm itself paused | `swarm/A3` | |
| A4 the mast: the arm's rig, capstan bar, glove, chain, oil buttons | Build Sequence (rig design) | paused; in the game after the workshop kit | `swarm/A4` | |
| W4 homes for the final chest, booster and leg engine lists; hall growth in slices | Workshop | plan on main (fixes after review not re-reviewed). **Before slice 4:** shorten the walks that grew (chest armour to its clamps 92 m there and back, trestles 95, engine cart 125, booster tops 102) | `c888b9c1` | |
| **V0–V4 the workshop looks like the approved pictures** ([packet](V0-look.md)): pictures of the running game, look reviews, one kit of assets | Workshop, Look, Integration | running, first priority; new shelves, rigs and equipment wait for it. All reviews in, also from real pictures. Astra has painted the hall (two views) and an aisle; drawers, three crane controls, gantry and lettering follow, then one page to the user | `swarm/V1`, `swarm/V3` | |
| V4a light and paint: **blue hall, not white (user, 2026-12-25)**, clear light, true paint colours, no haze; no new models | Integration | next after V4p; before and after go on the user's page (they liked the darker light on 2026-10-25). Render scale on Retina needs a frame-rate test in a window: ask the user | `swarm/V4a` | V1's pictures |
| V4p the hip cylinder's parts leave the Foot Bay wall for the hip aisles; the look-review thigh, other strays and empty posts go. **V4g after it:** the grey stand-in parts get kit paint | Workshop | running | `swarm/V4p` | |
| V4b lettering: typefaces, screens, signs on frames instead of floating | Integration | waits for V4a; **lettering approved by the user, 2026-12-25** | `swarm/V4b` | |
| S1, S2 storage models: shelving, cabinets, drawer fronts, holders (39 models) | Workshop writes briefs, Astra models | queued behind the paintings; briefs in `design/game/workshop-look/model-briefs/` on the branch | `swarm/V3` | |
| **F10a** foot STEP 3 and the ankle ring light up and can be done; refusals say what to do | Integration | on main; tests and stage check green (runs 51762717852, 51762717197) | `1bec8740` | |
| **F10 every step shows where to go:** a check on every page of whether something is lit and whether it can be done, run on GitHub for every branch; then L6b's pages | Integration | running. **Found: "Connect chest services" (stage Chest delivery) can't be done from anywhere on main**, so nobody gets past the chest; its fix comes first, in a commit of its own | `swarm/F10` | |
| W5 shelves for the leg engines ([brief](W5.md)) | Integration | ready; goes with L5, so the bays aren't built empty | | L5's models |
| CH5 the core frame at the depth of "Booster frame B" (CH-323, 343, 327), new numbers for the socket-head screws, 102 hand-carried numbers over 60 kg, cable count, old depths, two fixes for chest run 11 (CH-906-B, CH-659) | Build Sequence | core frame depth and the two fixes done (`d27f8139`, not reviewed); the rest being finished with A3 by one lead | `swarm/CH5` | |
| L2 turning the leg over | Integration | accepted, on main (batch 2); four small refusals go to L1b slice 2 | `a394415c` | |
| [L3](L3.md) engine cradle, front stays, first turnover in the build | Integration | **on main** (batch 4), tests and stage sequence green. Leg build tables updated to match | `b9659a3b` | |
| T2 the rear-up trip tests in half the time | Integration | on main (80 s and 61 s on GitHub) | `9e9f8582` | |
| T3 `stage_fixtures` (145 to 167 s) and `leg_turnover_input_test` (129 s) near the 180 s limit | Integration | not started; keep one case working the strokes at real speed | | T2 |
| F7 working out the aim costs about 14 to 16 ms a frame on the walkway deck beside the leg (busy Mac), nearly a whole 60 FPS frame | Integration | not started; measure on a quiet Mac first | | F6b |
| [L4](L4.md) knee cylinders on the bench, pinned into the leg | Integration | all three slices on main: four brackets, two cylinders of 49 pieces, pinned in; left leg 59 steps; `manual_order_test` walks the whole manual. Stage check green (run 51730386992) | `abcacb5d` | |
| L5a the leg's engines from single pieces | Build Sequence | design on main: 203 pieces, 75 part numbers, 25 pages (`design/legs/engine/`). Next: three Astra runs once the modelling tool reads that folder (M7), then L5 in the game. In play, watch page 15's view of the throat (fallback: a button once it's in the leg), the torque wrench on neighbouring pages, and triangles (118,000 an engine; drop what is shut in) | `6a3205ce` | |
| L6s the leg's services from single pieces | Build Sequence | design on main: 334 pieces, 120 part numbers, 38 pages a leg (`design/legs/services/`); fixes after review not re-reviewed. Three Astra runs after the engine's. In the game: a packet after L6b (manifolds go up bolted to cradle and beam, one ride fewer). Models must change: LG-363's blank port plug needs a bored stub; LG-500's hose port ring floats 1 mm off its body (elbow LG-757 joins it) | `e24dfe90` | models |
| M7 boosters' models, then the leg engine's briefs | Modelling | run 01 made. **User, 2026-12-25: "Booster frame B"**, the heavier one: being drawn; then BP-202, 208 and 209 again and the same depth for 02, 08, 09, 11 to 15 and 18. Shared screws in `models/hardware` (`1fe6c0f7`), with a light mesh for a screw driven home. Not reviewed yet. Leg engine's three runs not started (`M7-handoff.md` on the branch). Triangle budget about 1.25 million a backpack once closed, more with B | `swarm/M7` (never push) | |
| L6a service block, U-loop, manifolds | Integration | on main; left leg 63 steps; stage check green (run 51741656613). Each arrives as one lump: single-piece proposal for Build Sequence in `L6-handoff.md` | `c4cd6d35` | |
| L6b thigh pipes, hoses, harness | Integration | done, reviewed (its fixes not rechecked); held until F10's check covers its pages, then stage check and merge | `9ef462a8` | F10 |
| L5, L6c–L9 | Integration | waiting | | engine models, L6b, then the plan's order |

## Slots on this Mac

| Slot | Booked by |
| --- | --- |
| Blender (1) | M3, M7 (one heavy job each at a time) |
| Godot (one per packet; the user may be playing) | long runs go to GitHub |
| Astra (1) | V3's paintings, then storage S1 and S2, then chest 9, 10, 16, 11, 18 |

## Rulings

- **L2 before the calf** (2026-12-24): the outer shell and hatch need the leg clamps open, so the hip
  clamp must grip, and only L2 gives it a control. Its hand wheel comes from `turnover.md`; the user
  approved the chain and ring, not the wheel by name: list it in the first digest.
- **Workshop generator and layout files:** L2 is their only writer until it merges. F3 delivers a document, no layout edits.
- **`models/`:** M1 only. L1 reads the committed GLBs. M1 leaves the calf stays unchanged and
  touches nothing in `game/`; its new GLBs enter the game with L3, L4 and L6a.
- **Aisle 5:** the last empty back-wall column, the CH/BP drawer columns and the east mouth drawer
  column are kept for the power core (F3). L1 uses the Legs cabinet's empty drawers.
- **Document-only branches aren't pushed** for tests; they queue behind the game branches.
- **Astra sandbox off** is approved for all models (user, 2026-12-24): legs, core, torso, arms, head.
  Limits as told to the user: the coordinator launches, one job at a time, own worktree, writes only
  to its models folder, reviewed before main.
- **L1's fix** is made on `swarm/L1`; L2 merges it before its last push. At merge, add L1's old → new text to the
  playtest checklist and remove "Finish the leg first." from its line 2883.
- **Chest front ties** bolt at the top to a fixed rail above the cockpit opening (Z 14.88–15.04), and the collar is one
  ring. Used on the sheets; Build Sequence confirms the rail in the chest breakdown.
- **Batch 2 is on main** (2026-12-25): M1, L2, F2, F4, F5, P1, P2.
- **Core direction answered** (user, 2026-12-25): "the parts design is good", but the door sealing the core is a round hinged pressure door with a central-lever,
  multi-point latch, as on autoclaves, vacuum chambers and submarines ([P3](P3.md)). They didn't mention the clamps: A (turn aside) is my choice, as that rig is open.
- **Chest answered** (user, 2026-12-25): "Chest 1B", back to 3.8 m deep as in the approved picture; 2A and 3A stand because only 1B was named. "also i want the
  backpack to look more heroic powerful and exciting. it looks too small and low". S1, the chest build and the backpack wait for T1.
- **Cradle bolts answered** (user, 2026-12-25): "please go with whatever's simplest, i dont care". Four bolts as built; the shield comes on the cradle.
- **L3 to check when it resumes:** some head, core and backpack crane stops against LG-440's store (the clearance test skips them); old
  saves with shells already on; with the leg raised the tower button says "Drive the leg cart to the bay first." while the cart refuses.
- **L2 follow-ups:** the roll ring is a plain full circle, not the kit's arc the user approved: show it on a look page.
  `turnover.md` needs its new positions (ring worked from the left, wheel 0.24 m out of the aisle on a drive housing). L3: building
  is only allowed with the leg lowered and front up. The right leg's turnover hasn't been run.
- **Core breakdown must settle:** the heart's six pins, turning with the heart home, cut the rear ring's inner edge (its face is
  4 cm behind the heart's back, gap 1 cm): raise their hinges or dish the edge. One-piece pins can't fold flat, so they are a
  sleeve and a rod. Coil slot walls and ribs have no settled size. Leads cross the glow from a standing eye: check in rough play.
  Pins with one rod reach Ø0.70 at most if they fold flat, not Ø0.80. The ring's slots get no direct light from the heart, so they
  need their own glow. The three "identical" panels need different fixings. Guide and `core_checks.py` disagree on the nose cover.
- **Chest breakdown must settle:** the front rail overlaps the front lifting-shoe space by 0.06 m in height; the guide draws the
  front ties at Y 1.12–1.20, the specification has Y 1.05–1.12 and ends them at Z 14.65, below the rail.
- **Chest page pictures:** `design/torso/images/` ch01-assembled, -armour, -structure, -side-comparison, -waist-options and
  -vent-options. Vents B also covers the rear waist-bolt windows and latch roots. Both waist options look darker than built.
- **M1 review follow-ups:** before L6a, H05's U-loop lift is 0.33 m, not 0.26 (`build-checks/gen_leg_steps.py:267`,
  `build-steps.csv:37`). With the next leg packet: `robot-look/README.md:125,174-175` is out of date, and the manual draws the
  knee cap as a 200 × 320 plate where the model is a Ø300 disc (`author_leg_prototype.py:375,379`; try 300 × 300).
- **Core build in the game (F4):** when the prepared core's stand goes, add a gate so the backpack waits for the docked core;
  today only the waiting core in the crane order holds it back. The core can't start a new game on the rig, because the hip
  is there. The nose keeps a round solid, or it may jam in the dock. First slice: the nose alone, by hand, with everything
  else unchanged; then the whole core.
- **M1's leftovers:** `cradle-left.glb` enters with L3 (ring bolts are now LG-H24100__011…022), `service-block.glb` with
  L6a, where LG-255 must lift 0.33 m as it goes on (was 0.26). Refresh the spar in `thruster.blend` before any rebuild.
- **Core (P2, P1):** use F3 at `6c2a0d58`, not earlier commits. The rig's jaws are open to change
  ([user, 2026-12-25](../../christmas-swarm-plan.md#old-rigs-are-open-to-change)), but the hip build on that rig must keep
  working and feeling the same. Clamps A or B is still a question on the core page.

- **Backpack and door answered** (user, 2026-12-25): "Backpack A, drop vents. Remove the pad on the core door, make the lever chunkier more industrial."
  The coordinator reads the rest of the door as accepted. The pad was the crane's rear pickup, so P3 finds another.
- **Chest build answered** (user, 2026-12-25): "Chest build 1A, 2A", so the in-floor lift, its pit, the ride in and the second front rope row are approved. "make sure the chest frame and
  cockpit are constructed though - too boring if those are one piece. wasnt clear from the images if they are prefab pieces or built." **For every section:** big
  structures are built from parts, and each page says plainly what arrives ready-made.
- **Astra takes more work** (user, 2026-12-25): "we still have heaps of astra usage [...] consider offloading one departments tasks to it - maybe workshop design?" Workshop's layout design and equipment models go to Astra;
  a Claude agent writes the brief, reviews the result and builds it into the game. 2% of the week was used; no model run has been made in the swarm yet.
- **Detail** (user, 2026-12-25): "the whole point of this game is building a mecha from a single nut and bolt where possible. engines and jets should be subassemblies [...] the pitch actuator is a good example. we need high high detail in the
  build sequence. update it and authorise it to create more builders for subassemblies." Standard: [build detail](../../build-detail.md). Build Sequence may create up to four `swarm-subassembly-builder` agents at once.
  My packets' "few loose bolts" and step limits (CH1, BP2) no longer count. L5's leg engines get the same treatment before they are built.
- **Roles changed** (user, 2026-12-25): the Workshop lead [decides the layout](../../christmas-swarm-plan.md#the-workshop-lead-decides-the-layout)
  without the user; Build Sequence is also the rig designer and starts from the
  [control table](../../rig-redesign/controls.md#start-here-designing-a-rigs-controls). `swarm/L3` predates this: merge main in when it resumes.
- **Storage: refill rejected** (user, 2026-12-25). Everything stays present from the start; the Workshop lead makes it fit
  ([packet F6](F6.md)). F5's three options are all out: only its counts are still used. The question is off the core page.
- **Core controls against the new table** (2026-12-25): no control repeats in neighbouring steps; bolts come up four times, never
  back to back. The rig packet must still settle: Down turns the clamps over *and* squeezes, which breaks "a control never sets off a
  second mechanism" (clamps B avoids it); the lock ring pushes, then turns; and the push must not bring back the dropped tow grip.

## Carry forward

- Before chest equipment integration verify the F1 workshop and gantry clearances (5.98 m chest, 6.30 m opening) and F3 pauldron stand move against current plans.
- Keep the hip clamp hand wheel, turnover before calf and upper waist band choice in the next digest if still unreported. Verify arm travel for fitting the head against A1.

## Home paths in public files
Clean every new `.blend` with `models/tools/blend_clean.py` before its first commit, and scan pictures too: renders carry the source
path in hidden details. Never push `swarm/M2`; its history holds uncleaned files. The older `.blend` files were cleaned on main on
2026-12-25 (user: "clean the path but leave history"). 101 older pictures and text files
were cleaned the same day (user: "clean the current files i'm not too concerned"); history left alone.
