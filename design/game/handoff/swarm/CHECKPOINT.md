# Checkpoint, 2 January 2027

**The swarm runs again** (user, 31 December: resume from the checkpoint, decide implementation questions yourself, follow
the new test strategy in [TESTING.md](../../../../game/workshop/tests/TESTING.md)). **The chest and the power core are on main (batch 70), and so are the second
engine, head pages 70 to 98 and the chest delivery feedback (batch 71).**

## Active run, 2 January 08:17 AEDT

Read [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery). Codex uses the [five departments and weekly guard](../../../../.codex/swarm.md). The overnight scheduled job on the older remote main failed [group 5](https://github.com/rissole/gundam-build-simulator/actions/runs/53190779599/job/164722010308). The first second-chamber walk hit 180.3 seconds, including 156 seconds in play. The worker on `swarm/Tcue` owns the timing change.

BP4 starts at b5 on local main `7ef5a2e68`. The first 74 bell identities each occur once in the chapter slots or as the crane-delivered base. The five catalogues contain 1,086 distinct IDs. The offline registry covers 4,051 of 4,243. All 400 bell sources exist. Priority after the bell goes to G-01, N-20 and R-110 for the arms and spine. The later private handoffs are M22 and M24–25 for drives, M26 for the beam, M27 for lines, M29 with M33 for the fan and M30 with M31 for fins, neck and brow. Read by path on `swarm/M7` and keep private history separate. Carry over corrections at fixed identities, confirm current design datums, and check the left nose placement before flight. Trial one [coil](CABLES-task.md) before expanding cable work. The [arm join plan](ARM-join-plan.md) already maps the standalone build to row 434.

**08:43 AEDT.** Local main `ed2982406` includes the [look reference](../../../visual-design/turnaround/README.md#backpack-a) and the setup improvement. On Tcue, all 13 producers through the first bell wall passed. A later trip found booster_frame_second already saved and no setup job due. The local chamber baseline took 144.1 s, 25 objective rows, 11 reloads, three alternate orders. Keep the warning open.

- BP4 `af1d28048` uses the seven design/model inputs from `d36d5675d` and `2bd85c08f` copied locally, intentionally unstaged. Independent source audit in main verification/BP4/lead_audit.py, run with argument 6 from the candidate, reconciles all 122 through hoops and 1,134 stocked identities across the five catalogues. Early supplied wall and tubes trials passed 21 and 66 checks. In BP4 see verification/BP4/reviewer.md, lead-python.log (15 passed, chest parts 157 s), b6-data.log, and the setup logs. Guard the posts and folding shoes during strokes. Staging in progress, cue walks, input, carry, reload and review outstanding.
- In `.claude/worktrees/BPmodels` the candidate `swarm/BPjoin` at `0fb33165c` joins local main, BP4, model checker `1904388fb` and drawing `a2994d1cf`. The reviewer found all 12 rib paths clipping the large hoop. Regeneration changed only the offline approach vectors of 24 ribs. Both bell and registry generator comparisons passed. Keep the 1 mm relief until 4 mm from the seated height. Integrate the corrected BP4 branch here after testing. No changes to the table position for b5–6. Keep the staging evidence separate from player findings.
- The next table position depends on BProute and BP5. BPnose and BPhardware have design or model changes awaiting review and registry work. See [Current shift](board.md#current-shift). No publishing or rendered review.

**09:05 AEDT.** Local main `3b76b569a` includes reviewed Tcue `c706cf1e3`. The two second-chamber walks took 127.1 and 85.5 s locally. Same 35 chamber and 13 wall rows with 80 reach checks, 16 reloads and three alternate orders across the two chambers and wall. Nine chest cable jobs kept their obstacle lists with fewer trees, 20 tests in 85.3 s. The 60 s warnings remain. Evidence saved in main verification/Tcue. No new remote result.

- The candidate in BPmodels is `7dc0b60c8`. It includes BP4 handoff `5be24628f`, collision guard `195ebaf80`, revised BP5 cradle design `fc13a3b24`, corrected rib paths and Tcue. Independent audit repeated on the candidate. All 122 positions matched. No M2, M3 or M7 ancestry. Scan to `c6902bfd4` cleared 99 objects. Use main verification/tools/swarm-check-private.py again on the combined change.
- BP4 final staging from supplied turnover passed 132 checks. Four walks covered all 61 objective rows. The 21 new rows have all 48 placements ready. Tubes, hoops and aisle carry passed 20, 72 and 15 checks. Delivery reloaded. Earlier fittings, displaced table and driver passed 59, 30 and 29 checks in verification/BP4/cases-20270101T220058.682764Z. Three bell geometry reviews passed with core rack warnings. Shared checks and review reconciliation in progress. Player questions in the [checklist](../../robot-workshop-playtest-checklist.md#bell-cooling-tubes-2027-01-02). Incompatible earlier saves may be discarded.
- The old paired entry hit a guide by 1.193 mm at 29 mm. The new independently lifted saddles leave at least 1.994 mm at entry and 0.842 mm during rotation. BP5 verification/lead-entry.log. BPrig now uses BP5. BP7 in BProute builds through the lip. Cables1 trials LG-511 before other cable work.
- Offline BPhardware `cfeea7090` cleared all four cap motions and two engine descents with 9 mm minimum. Before stocking distinguish N-20 chest 16 mm from head 14 mm and W-20 booster 40 mm from chest 37 mm. Regenerate booster-rest.json from reconciled sources. The BPnose design `209885e3e` corrected the left placement, crown and cheek. The turning tip reaches 3.994 m outboard, beyond its 3.960 m final position. Model and registry review to follow.

**09:09 AEDT.** BP4 foot geometry passed 182 findings including 16 support checks after retry with a temporary profile. The first command could not copy its save into Godot's user folder. All six manual and stage cases and eight control and machine cases passed. For BP7 finish source edits before requesting the full set of stage boundaries together, including actuator and booster_bell if needed. The first 12 BP4 producers took 920 s. See verification/BP4/time-study/result.txt. The planner estimates 140 s saved by avoiding two replays. This does not remove the cold setup. Hardware combined on `swarm/BPframe` in BPhardware at `56e20b4b7`. Regeneration confirms 4,067 sources and 176 outstanding. Nose scan cleared 19 objects including three unpacked sources, review in progress. Keep the offline stock separate from the game until playable.

**09:26 AEDT. BP4 merged on local main `c43cd5d6b`.** Stages 146 and 147 add the cooling banks and hoops. See [playtest notes](../../robot-workshop-playtest-checklist.md#bell-cooling-tubes-2027-01-02). The save format may discard earlier saves due to the new inventory. Both engines still on their carts, the bell on its table, Backpack delivery and arm blocks retained, no fitted head. No remote update or rendered review.

- BP4 and BPstock cleared after `550c8759e`. The drawer expectation was 105 against 117 in play. Count one H-08025 per bank and three per lip segment. Hall passed 1,814 checks. Across iterations all 39 review cases, all 26 edit cases and six extra cases passed, 56 distinct. Step jumps and supplied saves are staging evidence. Review and 61-row table in main `game/workshop/verification/BP4/runs/BP4/reviewer.md`, log index in `lead-runs.json` alongside it. Source copies verified against the two input commits and released before BP4 became BPbed. Candidate scan cleared 96 objects. Main's 122-piece audit passed again. Keep core rack access and 60 s warnings open including nine cases over 60 s. No full run on this state.
- BP7 `063f74ecb` and `84d67bfd3` add Lower bell ring and Bell coolant. The 199-piece data through b11 matched 1,211 live booster identities in BProute. Check the walk, reload and access at each new boundary. Preserve the revised hall bill from main when reconciling. BPrig `f496e1401` moved the control clear of the rail. Verify the export in the BP7 study and use it on the attachment. BPbed designs the chamber-bed hardware with two independent saddles. The 200th piece goes on after turnover.
- BPnose cleared after the crown and lid screw corrections through `0ad8038f7`. Probe errors ≤0.00050 mm against the registered poses. The combined offline registry at `87cf1b62c` passed all 13 fields against the three contributing packets, all 4,243 identities and seven band tests. 176 missing pieces remain. BPdrive in BPnose is working on the swivel and cross shaft, with drivefit on BPframe in BPhardware. Keep both offline until the live build uses them.
- Cables1 `1d6a03f19` has two input orders tested. Review held it for the parked coil with the walkway down, storage transfers and preserving the previous reach standard. Keep the trial to LG-511. No other cable changes until play.

**09:50 AEDT.** In [Current shift](board.md#current-shift) the trees have been reassigned. No live Astra jobs. Read the [dispatch rules](../../christmas-swarm-plan.md#dispatch-and-recovery). The weekly guard read 50% at 09:47 AEDT. No new remote or player result.

- BP7join `cced3a7e3` includes BP7 through `e50157a01`, including the mallet interlock and the corrected seal wording. BProute is now on the same game and rig as BPmodels. See BProute verification/BP7 and bp7-lead, BPmodels verification/BP7join and main verification/BP7/coverage.py. First bell now has 199 slot allocations and five catalogues have 1,211 distinct IDs. Four supplied walks covered 34 objectives and 14 reloads. Six geometry stages passed. Worker fixturetime covers 22 earlier engine pages and two intake walks with supplied progress. Combined review, access and regressions still open. Keep timing and deck access warnings.
- BPrig `5081b2aaa` clears the moved far lamp. Both sides of the route passed the revised export check. BPbed `89a680246` passed the independent 7,200-pose roller check. BP12 includes both rigs. Workshop supplied two routes and the landing check at `8fa2a14f0`. In BP5, Integration owns the runtime, generated layout, chapter, tests and handoff. Verify the first actual turnover through sealing and one complete lap. Keep both carts and the compact delivery.
- BPdrive and BPframe offline. Two clamps needed barrel contact before the ears meet. Correct design and export together, then update the register and recheck. Cables1 raised both end orders on the walkway, recovered a dropped coil, maintained one installed end on reload and prevented returning connected cable to storage. Fresh review on the revised tip. Keep this one harness for player trial.

**10:03 AEDT.** The [board](board.md#current-shift) shows the five current assignments. Keep [the same safeguards](../../christmas-swarm-plan.md#dispatch-and-recovery). Weekly 46% at 10:02 AEDT. Local headless verification only.

- BPdrive approved offline through `5fee55647`. Both motors make contact over 20 faces. Clamp ears remain 0.6 mm apart. All 4,067 prior identities survive, four clamp poses changed and 46 missing pieces gained sources. All six new paths checked both hands. Earlier 15 Nm estimate replaced by the 20 Nm design target. The total is 4,113 of 4,243. See BPnose verification/lead-drivecheck.log, lead-clamp.log and review-20270102T095438. Scan of all 46 objects, including nine decompressed Blender files, passed. Keep the branch offline for the swing and spine integration. Worktree BPhardware now holds BP13.
- BP7join passes now cover all selected cases. Main verification/BP7/coverage.json indexes 48 logs, each archived byte for byte in verification/BP7/runs by worktree name. The earlier engines produced 132 seats over 22 pages and ten geometry stages. The two extra right intake walks each loaded a save. Supplied producer starts, no player or appearance verdict.
- BPbed review caught four internal clashes and an incorrect yoke check. Repair `8f8ed93ef` merged for testing into BP12 and BP13. Recheck 2.48 mm sleeve, 2 mm roof, 0.1 mm nose slide and both index pins. Follow the 14 mm unlatch before rotation, 15% of the stroke. The turnover test caught a grip readiness issue after the obstruction test passed. BP12 supplied turnover and seal, both engine carts retained. BP13 from `799d44759` has the two shared saddles and a second assembly using unique stock. Follow the 198-item exchange rule in BP5.
- Cables1 at `07892ba8f` resolved the three original blockers. Supplementary guidance and wrong-part tests still in progress. See Cables1 verification/Cables1/lean/plan.md for 33 outstanding cases of 44, including a guarded supplied setup for the two route checks. Keep timing warnings and play limits.

**10:05 AEDT. BP7 merged locally at `4644e7db9`.** The [four new stages](../../robot-workshop-playtest-checklist.md#lower-bell-ring-2027-01-02) bring the first build to 199 pieces and the live booster stock to 1,211. Foot F15 reached 16/18 samples. Twelve wedges and ten lip screw targets needed the mobile deck. Retain the 60 s warnings, including 98.8 s for chest data, and ten recurring walking warnings. The [review](../../review-process.md) table in main verification/BP7/runs/BProute/review-20270102T100022/objectives.md covers 171 objectives with 34 new. Changed gameplay matches the reviewed data. All 159 scanned objects were clean, including three unpacked Blender sources. No remote CI, rendered assessment or player feedback. Stock changes may invalidate earlier saves.

BPmodels has moved on to `swarm/BPswing`, combining the approved offline drives with the local game at `8c693eb06`. Verify the bench sequence and rig support for both swing arms. The earlier BP7 check remains in BProute. BP12 `7d7042b88` retained both carts and the proved first bell through a supplied compact delivery, save and reload at Left-arm delivery. Verify the grip correction and obstruction, then complete review. BP13 in BPhardware has 400 UIDs, 49 manual pages and 18 chapters in the generator at `5fa40250a`. Test exchange, both transfers, continuation and reload. See [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery).

**10:24 AEDT.** Main `ff70714ec` includes the BP7 notes. [Board](board.md#current-shift) and [dispatch](../../christmas-swarm-plan.md#dispatch-and-recovery). Weekly 40% at 10:17 AEDT. No publication, headless only. Five lanes remain active.

- BP12 `35f04421c` and BP13 `d12c91dcd` corrected the false green catch and held a partially extracted hook across a page change, save, reload and reboarding. The first run pinned an obsolete delivery key. Use the live step instead. The generic crane change broadened review to 76 stages with 209 page filters. Only the ridden crane needed the extra recall check. Its own target already handles vertical clearance. Scoped `e161045ed` restores the shared service crane file and rechecks the actual hazard. Record all warnings. BPbed final approved after five fixes. BP12 handoff and objective table in BP5.
- The Cables1 reviewer cleared one trial at `54c76538e` after 57 and 110 checks. Warnings fell from 98.1 to 64.2 s and 153.1 to 113.5 s, respectively. The combined validation branch BP12coil is in BP4. Main verification/BP12/coverage.py reconciles the two plans, 46 and 44 checks, 19 in common. Early evidence covers 50 of 71. The parts hall check at `142aaa862` found the neck seal at 1.977 m under a 1.95 m cap. Lower the shelf in BP12 and BP13. Recheck in both branches.
- BP13 Workshop `230ef0a0d` verified 60 routes. Separate second control must sweep loose cargo and riders parented to the shared platen. The reviewer identified a gap in that path. Two new cue walks and live left-side flight checks under BP13 verification. Use the verified supplied setups in BP4 verification/BP12coil/supplied2 and BPhardware verification/BP13/earlier on the appropriate candidate. Keep supplied results distinct from flown trips.
- BPswing checks 84 bench pieces and nine for hanging each arm, with the capped post staged high and the arm seated from 3 degrees open. BPbeam models and drawings at `d47642818` keep all 39 motion targets on each coil neutral at rest. Their 2,382,672 geometry bytes match the approved version. The two BP-740 leads were rerouted around a solid shell. Twenty-six source objects cleared the privacy check. The 270 s complete design table run timed out after writing the files. The scoped comparison passed. See BPbeam-interface.md in BPnose for existing thrust time and mass differences. Ten seals and retainers, shell prerequisites and final offline registration under review.

**10:50 AEDT.** Local main `1e5048dcc` includes the first turnover and one LG-511 trial, 200 bell pieces and 1,212 distinct booster IDs. Read [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery). Weekly 31% at 10:47. Nothing published. Player choices and test locations in the [checklist](../../robot-workshop-playtest-checklist.md#bell-turnover-2027-01-02).

- BP12 `13f97f0ba` and Cables1 `54c76538e` joined at `76f004e3f`. The BP-276 shelf is now 1.05 m. The revised pickup passed 35 checks. Five turnover pages covered 17 objectives and 16 reloads. The combined hall passed 1,831 checks. Individual successful results across iterations cover 71 distinct selections, 46 and 44 with 19 in common. Main game/workshop/verification/BP12/coverage.json locates the logs. Supplied starts prove setup only. Thirteen selected cases exceeded 60 s, up to 113.54 s for knee_harness_input_test. Scope remains LG-511 only. Both orders passed. All 11 thigh stands and 40 or 41 of 50 shin stands passed, depending on order.
- BP13 `78458b9c5` resolved the shared deck passenger issue. BProute `6ec2db3f3` reconciles both tests, turnover generator and shelf declaration. 400 distinct bell pieces, 1,412 live booster IDs. See BPhardware verification/BP13/finish.md and earlier/run-final, BProute verification/BP13join and review-20270102T104639, main verification/BP13/reviewer and reuse.md. Data and 15 generators passed. Nine second walks saw 92 objectives, including eight already satisfied, with 42 reloads and 143 sampled placements green. The nine geometry stages had no failures. Retain 12 wedge and ten lip screw positions on the mobile platform, walkability and timing warnings. Verify the changed first-hand continuation and combined tests before merging. Retain the second pickup and left-cradle tests separately.
- BPswing `b71913783` passed recheck for both workbenches, all 22 crane loads, fourth-shoe support and locked cap swing. Independent headless repeat on BP14 `232e2942c` in BPmodels verification/BP14/lead-swing-local.log. BP14 starts at the two Front beam trips and checks the locked roll before H-12025-A fastening. First setup found missing shelf cards. Use an isolated supplied BP13 finish with unstarted arm stock only.
- BPbeam `6a2b717e5` cleared offline, 4,133 seats. BP-736 mass still differs between mesh and handling data. BPfan `8e1698162` adds 74 seats with one identity per bent washer. Reviewer found the seated R-62 can slide out by 0.107 mm radial clearance. Repair under BPnose. The fan reviewer’s offline remote CI query was declined. Recheck test_leg_engine_parts with the explicit engine path. BPrings and BPfin use that earlier fan tip in BP5 and BP4. Keep private history out and join revised sources before registering the remaining 36. Preserve prior test evidence in these reused trees.

## Previous build, 2 January 2027 shortly after midnight AEDT

Start at [Current shift](board.md#current-shift). HC1 clears the old head and BP2 brings the first bell up to its tube plate. BP3 adds the wall. Game changes through `ed99e60a2` are on local main. The remote and web build are unchanged. No active jobs or extra worktrees. Stage jumps supply prior work. Incompatible older saves may be discarded by the existing loader. Keep the user's [chest feedback](../../robot-workshop-playtest-checklist.md#chest-delivery-played-by-the-user-2027-01-01). The user owns CD5 and the future head fitting sequence.

- Older checkouts had 23 placeholder head pages, two stages, five loads, 33 stock identities and ten trips. None belongs on the neck in this batch. HC1 reached complete with 113 stand pages, Robot finger, a bare neck and a successful finished save reload. HC1-only counts and the first pauldron positions are superseded. Keep the test of a low straight shortcut, the chest lift and the two covers, releases and actual manual transition.
- The first bell uses the low turntable and two annular loads. The original skid obstructed six spine pickups. Another site overlapped the rear armour. Use the generated skid centred at (1.70, 35.95) and the left pauldron store at (0.43, 31.80). The first cargo route on the current branch returns the loose load both at pickup and after landing. See [BP1](BP1-handoff.md) and [BP3](BP3-interface.md) for interfaces and remaining work.
- [Bell wall](BP3-interface.md) b3–4 adds twelve panels, their screws and twelve strips. One clamp holds the current panel. The driver accepts its pocket screw at the rim, runs it inside the closed wall, screws it home and retracts. The open clamp overrides the next pickup even if the player started on another page. The saved turntable always includes a driver field. Omitting the empty field broke mid-stroke restore.
- The next drawing is b5. Keep all twelve cooling banks and their twelve screws. Check that the foot and upper seal touch and test a real standing view of the screw between two installed banks before extending the manual. The three split hoops at b6 will need temporary support. Keep b12's mouth-down cradle separate from the turntable. The [arm join plan](ARM-join-plan.md) records the narrow mast clearance for arm delivery.
- **Correction in `ed99e60a2`.** After removal the last insert on the heavy module rig is the compact backpack. Late skull and bridge tests found 65 islands and 12 gaps. Four unattached jaws sat 140 mm off their beams. Fixed guides on both extended beams carry the backs throughout their 250 mm stroke. Overlap measures 520 mm shut and 270 mm open. Both tests passed after Godot reimport, 61 islands and eight gaps, within the unchanged 62/10. Fresh starts measure 56 plus two lift islands and eight gaps. Keep the earlier [clamp pad finding](../../robot-workshop-playtest-checklist.md#crane-loads-coming-down--2026-12-26) open.
- **Headless evidence.** BP3 made staged saves through Robot finger and complete. The fixture test supplies earlier work. It cannot establish uninterrupted play. Both bell cue walks covered 40 distinct objectives, with one boundary repeated and 12 reloads. The 29 driver checks include fetching the missing screw out of order and finishing a saved stroke. The table, crane and hand fittings passed 30, 52 and 59 checks. Manual order covered 414 rows around the new chapters. Geometry sampled the two new stages and Hub and baseplate. All 24 wall placements passed once the tool followed the alternating panel and fastener order. Ten existing warnings about walking surfaces remain on each sampled stage. The separate foot snapshot passed all 16 structure checks.
- **Results.** Across BP3 and its correction, 93 distinct cases passed, excluding fixture jobs. This covers all 68 edit cases, the 40 selected in combined review and the 27 selected for the correction, with overlap. See `game/workshop/verification/BP3/logs/bp3_checks.json` for the per-case index. After reimport the backpack struts, both pauldron rides and finished save reload passed 29, 59 and 42 checks. The main checkout imported and passed all seven repeat cases including the picker, manual and startup. The data and text review and 16 generator comparisons passed. The private scan flagged none of 236 inputs. Local automated verification only. No full-suite or sequence run for this revision.
- The first two reviews and their superseded failures are in `game/workshop/verification/HC1` and `BP2`. Use the top verdict in `BP3/reviewer.md`, including its 702-row objective table. The final guide tests restore existing BP3 saves in the corrected workshop. Expensive diagnostics, a rendered review and a player verdict remain outside this batch. Keep the 60-second warnings open on the cue walks, pauldron route, chamber screws, aisle walks and slow staging jobs. Earlier GitHub results below apply only to the commits named.

## Prior checkpoint (1 January, evening AEDT)

Main and origin/main are at `7e21bfeb7` (HS12) after `fb0024314` (CD7). Both passed review and CI. The worktrees are removed. The [next steps](board.md#next-agent) are plans only. The preceding player changes were `dd60d62c1`, after batch 71. Looking gives no refusal. E or a click gives the reason on the banner. Hand parts are fetched on their step again. Only pocket parts go on the shopping list. The user settled the corner covers. The handoff reports 92 local cases passing (110 jobs with setup). This shared change reached main before full verification under a one-off authorisation.

- Scheduled run 53103378453 passed on `4a4306d1f` (saves and 32 groups). Manual 53106515098 on `dd60d62c1` hit the 20-minute job limit after all 49 setup cases passed and 223 saves were cached. Attempt 2 passed setup and 28 of 32 groups. Groups 7 and 22 expected a visible reason (`connection_discovery_test`, `forgiving_aim_test`). Group 23 checked a refusal light before E (`core_clamps_input_test`). Group 28 expected no answer on E (`chest_storage_test`). Only the manual run includes the latest player feedback.
- CD7 changes the four tests only. The fixtures record raw captions, so use `targeting.refusal` for the withheld reason and verify the reply after input. First two passed in 53111200586 at `7f237266c`. Superseded branch run 53111476967 cancelled. All four on `fb0024314` in 53112149254, remaining review cases in 53112405842. All seven passed, fresh review clear. Full run 53112763204 passed 31 groups. Group 4 timed out on `chest_neck_carrier_input_test` after 155 s in play at the bottom plate. It passed alone in 53114910446 (156 checks, 83.9 s, performance warning open). Group 4 passed on retry at the same commit. Full run green. CD7 merged and its worktree removed.
- Scheduled runs have started. `tests.yml` requests 00:17 and 12:17 UTC (11:17 and 23:17 AEDT). GitHub created the first observed scheduled run at 06:54 UTC on 1 January.
- Four running-game pictures for pages 80–98 inspected in 53106979215 and 53111709820. See [HEAD-resume](HEAD-resume.md) for the mast sight line. Cables remain queued.

## Head pages 99 to 113

HS12 is on main. The [three new stages](../../robot-workshop-playtest-checklist.md#head-power-face-and-crest-2027-01-01) finish the stand build through the yoke on the bench. No fitting, no rendered review of these pages, no player verdict.

- First pass `5695731e7` failed the lower cheek screw and nut on both sides and the second yoke grip from the floor. Follow the cheek slope with the collision boxes and lift from the exposed lip of the yoke. Keep the global sight and reach rules. Runs 53119020820 and 53119024057 reproduced the grip and cheek failures.
- Run 53119002119 projected 834 s for staged saves against the 780 s budget. Now the late stand saves its intermediate pages as it builds, with the independent jobs retained for cached boundaries. The budget stays. Run 53120657362 passed. Local staging from the supplied bridge passed 50 checks.
- The first dispatch 53118906985 started no jobs. Split long lists of names. Check `run_review.py`'s actual selection after fixes and add the new cue walks explicitly. The head data lives in `assets/head/eye-build.json` and the reviewer's changed-page table can miss those pages.
- On `443332032`, all 88 distinct active objectives passed the local cue walks from supplied page starts. Direct input tests for Power, Shut the face and Yoke passed, including mid-grip restores. Scoped geometry checks passed with warnings about walking surfaces and platform access. The roof needs the mobile platform. The geometry sampler did not judge the two lids. The Roof cue walk passed.
- The fresh reviewer caught a separate problem. The manual could pin Power while locked and drop the current cue. On `7e21bfeb7` locked pages remain readable and keep the active step. The revised Power test passed 36 checks, including reading ahead by keyboard. All 15 generator checks passed. Fresh verdict to merge after CI. All thirteen affected runs passed.
- Affected GitHub runs on `443332032` were 53120657362, 53120711690, 53120714632, 53120717429, 53120720473, 53120723386, 53120726303, 53120729035, 53120731738, 53120734542 and 53120737124. Manual follow-ups on `7e21bfeb7` were 53121532107 and 53121534962.
- [Full 53123479958](https://github.com/rissole/gundam-build-simulator/actions/runs/53123479958) on `7e21bfeb7` passed all 1,610 cases across 32 groups and 49 setup jobs, 21:07 to 21:56 AEDT. Save setup took 862 s in the runner. The 780 s planning check passed but actual time exceeded that estimate. The 60 s warnings remain open, including manual order parts 3 and 7 at 178.3 s each. See `game/workshop/verification/HS12/reviewer.md` for independent review and the objective table.
- The user authorised the long run. [Stage sequence 53129503282](https://github.com/rissole/gundam-build-simulator/actions/runs/53129503282) passed all 333 checks on `7e21bfeb7` in 297.1 seconds (timing warning). This checks uninterrupted supplied progress up to the start of `core_shell`. Later stages are covered by staged saves in the routine run and the targeted head checks above.
- [Next agent](board.md#next-agent) takes out the old head block and its dependencies first. Keep the current stand in place and stop at page 113. The robot will put on its own head in a sequence the user will design. Backpack then arms is the proposed order. No new implementation in this handoff.

## Batch 71 (1 January, afternoon)

**Batch 71 is on main** (`a2cf28b1c`), with the chest delivery feedback in it. Its full run on GitHub is green: 53077976915 on that same
commit.

- Full run 53070348563 on `47a8cc54b`: three red cases in two of 32 parts, all from CD6's quiet rule, all mended: a finished copy's swap
  says its refusal at a glance again; the chest lift's Down says it when pressed.
- Fresh review of head pages 80 to 98 and the second engine: merge after fixes. Mended: the screw sweep said "Washer first" after a
  correct move (`engine_star_test`, which fails on the old script); either eye goes onto the bridge first (`head_bridge_93_either_test`);
  three goals name their work in order. The second engine's trip says "Finish the first engine" while its last studs are open. Four head pictures were inspected after this batch.
- The old `stage_sequence_test` passed 333 checks on the Mac but timed out on GitHub. The current version ends at the core boundary. See the HS12 run above.
- The worktrees BE2, HD7, HS1 and ST1 are removed. The arm modeller's renders and the lead's probe scripts, which git ignores, are kept in the
  main checkout's `game/workshop/verification/kept-2027-01-01/`.

**New: GitHub keeps the staged saves between runs** (user: yes, 1 January). Shown on GitHub with a short chain of five
saves (run 53046100606): cut off by its limit it kept the four whose jobs had passed, the rerun made the fifth, the next made none. All 49 passed and saved in 53106515098. Slow setup remains open, including `stage_fixtures_top` at 133 s. How it works:
[TESTING.md](../../../../game/workshop/tests/TESTING.md), "Staged-save fixtures". On main since batch 71. The gain is reruns and
changes to tests, tools and documents; any change to game code, layout or parts still makes all saves again, 14 to 18 of the 20 minutes.
If a full run meets the limit again, rerun its failed jobs: it carries on. The limit itself stays (AGENTS.md).

The helper scripts (`push.sh`, `reds.sh`, `wait-runs.sh`, `gh-test.sh`, `new-worktree.sh`, `astra-lead.sh`) are kept outside the project
in `~/.local/share/christmas-swarm/checkpoint-2027-01-01`. Three of them, `astra-*.sh` and `gh-test.sh`, name the old scratch folder: set it first.

## Where the chest is

On main: the chest and the core are the player's own build, and they go onto the robot. Backpack, both arms and head are still blocks;
they land on the built chest.

Shown before the merge, each by its own case or staged run on the Mac:

- Every crane load of every chest stage was judged for platform, rider and hanger. **That check missed the lift off the
  pickup and the load itself:** the game refused to lift or land the intakes, the cockpit door, the collar, the chest top, the
  hatch and both middle webs. Mended in `6f415ff2b`; the check judges the whole trip now. The left shoulder
  is judged too. The clear sides are in `tools/rider_sides.json`.
- **The whole build runs from the first stage to `complete`** on the merged code (45 save groups, 11 minutes, no failure). It is
  a staged run: most hand work is supplied, so it proves the order, the crane trips and the landings, not the player's hands.
- By real keys and mouse: the belly's pushes, the intakes' pushes, the rear lifting posts, both back plates by hoist, the
  strap that pulls the belly down, both service plugs, the core all the way in, its bolts and plug.

**Pages walked by the manual's own keys (31 December, night), on the branch at `36db73498`:**

- Astra (AC2): 136 of 136 pages in 26 stages, the front, top, hatch, belly, backs, cockpit and left shoulder; 25 were mended.
  Table: `AC2-handoff.md` on the branch. The coordinator (AC1): every page of the "on" stages and of Chest delivery, then core,
  backpack, both arms and pauldrons, and one crane page of each other chest stage.
- Real dead ends mended on the way: loads the crane refused to lift or land, bolts nobody could see, the hoist with no room at
  a shelf, a side plate whose arrows led 9 degrees short of upright, no way shown from the floor to the waist's ropes.
- Not walked since the join: the other pages of the stages from "Chest base" to "Screens". The full run walks them.

**Fresh saves:** `stage-fixtures/4c115b85e1cfe472`, all 45 groups pass, every crane load judged from the lift off to the seat.

**The full run** (GitHub 52966831892, on `8d939202e`): 1,369 of 1,511 cases pass, 142 fail.

- **72 ran into the 180 s limit, one cause:** every frame worked out every empty hole on a moving part in the whole hall, so all
  tests took 1.46 times as long and the game was slower for the player as well. Mended on the branch: aiming takes 9 ms a frame
  instead of 29 (main: 13.5), with the same list of holes in 54 views. Not yet shown on GitHub.
- **70 are real.** Four lanes mended them by cause (RD1 crane trips, RD2 the hall, RD3 cases about the old block, RD4 hand movements)
  and RD5 moved racks so that a player can walk to every number. All five are merged on the branch (`6e5708c2a`); each case passed in
  its lane, and nine hall checks pass on the merged code. Handoffs `RD1` to `RD5` are on the branch.
- Both RD1 and RD2 moved the intake stand; RD2's place is kept (west end of the chamber bed). The foot, cup and intake trips have to be
  judged again on it: the fresh saves and `trips_foot` do that.
- After the merge every crane load from the chest's roof to the finished chest was judged again; CH-922 and CH-932-A needed other rider
  sides (`rider_sides.json`), because RD1 moved the front's stand and RD2 the crossbar's rack.
- **The floor hoist at the roof's rack**, driven by keys, could take a plate but not turn with it: the ready-made head's two sides stood
  1.5 m before the rack. They stand north of the head's baseplate now, the crown 0.7 m further east (`author_head.py`). New cases
  `floor_hoist_roof_input_test` and `floor_hoist_slot_input_test`. A held turn on the spot now says why.
- **The hall is full:** 60 islands of 60 allowed. New equipment stands at a wall or joins what is there. This binds the second engine
  and the head's bench when they merge.
- **Known and left:** the ready-made arms' ring bolts and drives stand in the built shoulder. The arm the player builds replaces
  them; `shoulder_content_test` names exactly these.

## What to finish, in order

**Player feedback (user, 1 January), built, waits for the user to play it:** CD1 to CD4 and CD6 of the [chest delivery playtest](../../robot-workshop-playtest-checklist.md#chest-delivery-played-by-the-user-2027-01-01). CD5 waits for the user's design.

1. Backpack, both arms, pauldrons and head land on the built chest: done, merged (`SEATS1-handoff.md`). They are still blocks.
2. **Batch 70, done.** Full runs of the chest on GitHub: 142 red, 94, 12, then 1 (run 53026255526 on `fa0fb8397`, 1,514 pass). The last was
   `chest_beam_fixings_input_test`, out of time: it walked to spots with no view of the part. The hand cases ask a ray first now
   (`kit/bed_input.gd`, `3912025f2`), and all 145 cases that use the helper pass on the Mac. There was no fifth full run; main's own next one
   covers it.
3. **Batch 71, done:** the second engine and head pages 70 to 98, with the feedback above. After any merge regenerate in this
   order with `GODOT_BIN` set: `author_chest_build.py`, `author_workshop_blockout.py`, `author_leg_prototype.py`, and read their zone check:
   NEW is a fault. `push.sh` takes the worktree's NAME and scans for about nine minutes: check the remote commit before a run.
4. [HS12](HEAD-resume.md) stops at page 113. [Cables from a coil](CABLES-task.md) queued. Follow [Current shift](board.md#current-shift) before taking more work.

## Worth knowing

- A staged run places loads for the crane. `stage_fixtures.gd` now judges the platform for each one, fails on a load it
  never judged, and a load that stays behind is an error. `FIND_SIDES=file` writes a clear side for each blocked load.
- Looking at another crane route stows the magnets. A check that does it must give them back (`_back` in
  `crane_ride_check.gd`), or the next steps run with an empty hook and pass.
- To run one staged case without making new saves, set `GUNDAM_STAGE_FIXTURES` to a folder of saves and start the case
  with Godot. A case about a page the old saves never knew needs a fresh save from the stage before.

## Limits

Use the live probe before dispatch. On 1 January at 21:52 AEDT Claude had used 86% (stop at 90%, resets 4 January at 21:00 AEDT). Astra had 94% left (may run to 0%, resets 8 January at 18:27 AEDT). The modelling and workshop leads' temporary Astra-only rule ended on 1 January. Three unmerged lanes maximum. On the Mac run only the new pages' own checks, headless, each command under five minutes. Other checks run on GitHub. See [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery).
