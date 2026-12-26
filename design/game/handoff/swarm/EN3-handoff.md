# Calf engine pages handoff (EN3)

Resume from [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) and [Current shift](board.md#current-shift) in the main checkout.

Facts about the parts, shelves and frame: [EN1-handoff.md](EN1-handoff.md). Design: `design/legs/engine/README.md`.

- **In:** all of the design's pages: 203 pieces on 27 pages. Chapter and stage `leg_engine`, the last before `complete`. The chapter follows whichever of
  the two of each first piece the player takes (`twins` in `manual-chapters.json`, matched by definition).
- **Builds:** `leg_engine` (root LG-601, a bench's long hold) and three sub-assemblies on a stand of another bench, carried over and set in: `leg_engine_plug`
  (LG-621 and its two rings), `leg_engine_chamber` (LG-628 and its seal), `leg_engine_bell` (LG-642 to the collar bands). Two of each.
- **Two pages more than the design's 25:** "Plug rings" and "Chamber seal". The design puts those together loose first; in the game a ring can't be fitted
  round a part that is already in, so they are their own small builds. One change of order: a needle sleeve goes into its valve after the valve is on, from
  its open end (its bore lets it through), not before with nothing to hold it.
- **By hand:** LG-628 (67 kg) and LG-441 (58 kg) go in both hands (`CARRY` in `author_leg_engine.py`), for this prototype. Handling those two pieces and the assembled bell (165 kg) is still open.
- **Generator:** `game/workshop/tools/author_engine_build.py` (`--check`): `PAGES` (goal and picture side), `SUBS` and `FIRST` (sub-assemblies), `NEEDS` (what must
  be on first), `AIM` (where to look when a piece's middle is a hole), `MOVES` (pages worked on the crank). Pieces and order come from `engine-parts.json`.
- **Hold:** hung by its middle, the knob's side up, the bell's end to the player. Turn the engine on "Throttle rod", "Spring and plug" and
  "Belt" to face the stated end. Turn side on and use TILT for the chamber's twelve pins. Stay side on for "Open and shut". A load brings the bell's end back to the front (stand
  angles aren't saved); TURN or TILT then glows if the open step needs it.
- **Crank:** `scripts/engine_crank.gd`, for every definition with a `crank` (from `engine-parts.json` `throttle`: which pieces turn, swing and slide). The
  hand knob is dragged; its moves (`MOVES`) are the manual's objectives, saved with the angle. With the nut on (`nut`) the spring shuts it when let go. The
  head cover waits until that has been tried, since it shuts the knob in. Moving pieces are `render: separate`.
- **Solid shapes:** `engine-parts.json` `solids`, from the design's own shapes, on each slot. Rings are hollow (`"type": "ring"` in
  `solid_handling.gd`), so looks go through them, and half shells only have their own half (`arc`). Slices run together within 3 mm (`SMOOTH`): the finished
  engine has 2300 solids. In the hand a part is still one box.
- **A click's cost:** `workshop.gd` `refresh_assembly_collision()` now keeps the solids of pieces that haven't changed and makes many at once outside the physics
  world. Before that, a bolt on the finished engine froze the game for four seconds. `stale_solids()` (`tests/kit/save_roundtrip.gd`) compares with solids made afresh.
- **Stage fill:** `build_stages.gd` `fill_whole()` fills a build and sets in each sub-assembly as soon as it can.
- **Tests:** `leg_engine_bench_test`, `leg_engine_throttle_test`, `leg_engine_chamber_test`, `leg_engine_bell_test`, `leg_engine_head_test`: every place by real input;
  `tests/kit/leg_engine_bench.gd` builds any run of pages, the ones before supplied. `cue_leg_engine*`, `test_leg_engine_parts`, `leg_engine_storage_test`.
- **Pictures:** `engine-*` places in `tools/look_places.json`; `turned` there swings a bench's work round.
- **Outside EN3.** Keep EN4 paused. Build Sequence chose the ridden crane for both installations and a second engine supplied assembled in EN4. See the calf engine checkpoint in the main checkout. Both sets of loose stock and the current bench controls remain for EN3. Heavy transfers between benches are still open. The player chose look A.

## Review fixes in `swarm/EN3` (REV)

- On stand work the turn arc and the refusal now look for the direction that exposes the seat. They sample the view as the stand turns or tilts, ignoring held pieces. The arc prioritises the seat under the cursor. The spring aim point is on its winding. Actual placement still uses the normal sight, reach and carry checks.
- A build that meets its `ready` milestone no longer says “Unfinished” when lifted. The `prepared` milestone still works as before. The hardware H-24050 (eight screws on step 13) and LG-638 (six posts on step 26) now stacks in pockets. Step 14 describes taking twelve LG-625 bricks on one trolley. The trolley is optional.
- The manual audit found the first page previously asked the player to bolt down the guide before fitting the bushes. Its goal now matches the existing order. No changed part counts, prerequisites or page order.
- The coordinator owns the checklist, board, state, shared generator reconciliation and merge. Review this commit before merging. Player feedback and rendered presentation are outstanding.

### Look A

Only `fcc1f5c5` from `swarm/LK1` was cherry-picked as `1d9206c8`. Bright machined steel on the moving works, milled faces and lighter castings come from `author_leg_engine.py` and `robot_kit_finish.gd`. No lamps. The four changed GLBs (fire, head, shell, turned) match A byte for byte. Against the checkpoint `8a57d4e3`, 22 primitive material assignments changed and geometry, binary buffers and node transforms are identical. `test_leg_engine_parts` passed all six checks again, including regeneration.

### Evidence for independent review

- Batch 31 (`b12b9815`) is merged. The engine author uses the shared `glb_io.subset`, lathe and hardware origins. The regenerated engine parts and build agree with the new washer and nut frames. The N-36 nut centre stays in place as its local solid moves 14.5 mm and its frame moves back by the same distance. All engine GLBs still match look A byte for byte. The workshop layout also passed its generator check.
- `test_leg_engine_parts` passed all six checks after the merge, covering 406 pieces, 75 part numbers, generated files and the 27 pages. `leg_engine_arc_test` passed 88 checks in 19.2 s, including a click at all six seats. Side positions now check the sightline directly to save time. `orientation_test` passed 107 checks, including two hidden screw seats, a partial turn and one accessible seat.
- Before the batch 31 merge, `leg_engine_trolley_test` passed 57 checks. The trolley starts beside the shelf. The pickup positions are staged. The test loads all twelve bricks, pushes them to the benches and walks the first two over from the trolley to fit them by click. `manual_placement_guidance_test` passed 74 checks. The local data and text review passed before look A.
- The review scope includes the bench and crank pages, stand guidance and refusals on other builds, completed build labels, stackable hardware, shelf aiming, trolley pickup and the chosen finish. Read the pushed commit’s GitHub run for the routine suites, three `cue_leg_engine` walks and geometry before independent review. No rendered inspection or player test in this recovery pass.

### Independent review of e189d63d

- The knob screw now waits for the connecting rod pin, both retaining rings and both screws on its cap. The crank checks the linkage when turning. The spring nut still waits for the knob screw. The head cover now also requires every chamber pin.
- The spring returns the knob as soon as the nut is on. Step 17 only counts a turn and return once the throat ring, chamber and all twelve pins are fitted. Undoing a pin clears that test while preserving the first crank test. The supplier credits step 17 on the last chamber pin. The manual walker still makes the moves itself. Missing hardware uses the existing part-specific refusal before the existing instruction to try the knob. No new player text.
- `test_leg_engine_parts` passed seven tests including each omitted pin, ring, cap and cap screw. `leg_engine_interlock_test` passed 42 checks, including the early turns, undo, hand refit and retest. `leg_engine_chamber_test` passed 53 checks including saving after step 17. `cue_leg_engine_2` passed two checks. Local setup for this late stage rebuilt three fixtures in 64.9 s. The combined chamber and cue run took 122.4 s and raised the 60 s warning. The cue rerun with those fixtures passed in 29.9 s.

### Changes to player text for the coordinator

The existing “Unfinished” detail goes away for a completed `ready` build. For H-24050 and LG-638 the shelf prompt changes from “Carry” → “Take”. The following goals changed during review.

- Step 1, Rod guide — “Bolt the rod guide into the bulkhead, then press both guide bushes into the guide.” → “Fit the rod guide to the bulkhead, press in both guide bushes, then bolt down the guide.”
- Step 4, Throttle rod — “Turn the engine half round. Slide the throttle rod through both bushes, then lock the yoke on the rod with the spring ring.” → “Turn the engine until the injectors face away. Slide the throttle rod through both bushes, then lock the yoke on the rod with the spring ring.”
- Step 12, Spring and plug — “Turn the engine back. Stand the spring round the rod guide, set the plug over it and pull the plug down with the big nut.” → “Turn the engine until the injectors face you. Stand the spring round the rod guide, set the plug over it and pull the plug down with the big nut.”
- Step 14, Carbon lining — “Stand the twelve carbon bricks round the injectors, spring the hoop round them, then lay the throat ring on them.” → “Bring all twelve carbon bricks on the parts trolley. Stand the bricks round the injectors, fit the hoop and lay the throat ring on top.”
- Step 16, Chamber — “Set the chamber over the bricks. Turn the engine side on and roll it with TILT to drive the twelve pins in all round.” → “Set the chamber over the bricks. Turn the engine side on, then tilt the engine to drive in all twelve pins.”
- Step 17, Open and shut — “Roll the engine until the hand knob's side is up. Turn the knob to open the throat, then let go: the spring shuts it.” → “Tilt the engine until the hand knob is on top. Turn the hand knob to open the throat, then let go to close the throat.”
- Step 18, Retaining ring — “Turn the bell's end to you and slide the retaining ring onto the chamber.” → “Turn the chamber's open end towards you and slide the retaining ring onto the chamber.”
- Step 23, Belt — “Turn the engine half round. Spring the belt wire into the chamber's groove, then push the belt on over it.” → “Turn the engine until the crank faces you. Spring the belt wire into the chamber's groove, then push the belt on over it.”
