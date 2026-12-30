# IN1 · Chest intakes

## Done
- Started at 8e3cca864 on 4d33b6f8c. The tip added the packet alone. No unfinished intake checkpoint appeared on this branch.
- 8c9830e79 stocks the accepted meshes, mostly opposite cockpit stock in aisle four. Shared hardware keeps its drawers. No new floor area.
- c720bfbc3 through 43a6f054f are 28 page commits, one per mirrored pair. Both cartridges use 150 pieces. The second skips most gestures and keeps every fastener.
- ab6f5f74d adds the long hold on Workbench 2, cards, controls, motion, saves, tests and six picker starts after Shoulder cup. Chapters end with the vane test, fan spin and dispatch.
- 60a844339 and d4d90ccec move aim points out of shipping boxes, separate the ring grip and add hand arrows, four look places and inventory checks.
- 431e26b22 and 79dbfa431 supply earlier pages for individual cue cases and remove redundant pose updates. 7fab9c2ca records [player checks](../../robot-workshop-playtest-checklist.md#chest-intakes-2026-12-31).
- Send moves the cartridge directly to a dedicated deck at the back of aisle four. The completed parts project up to 0.23 m beyond the shelf into the blind end. Both builds stay on their decks across saves. This frees the bench for later work.
- 059ec43ab locates the second motor by its shaft and bolt axes. The drawer now slides with its mesh, paper and wire.

## Pictures
- `$SWARM_SCRATCH/IN1/compare.jpg` places the approved exploded and complete views beside four software projections from the game meshes. Three vanes, seven blades, the mirrored guard and cable, and the ochre outline read clearly during assembly. The finished front loses separation between vanes and filter. The ochre is brighter and the rear fasteners less distinct.
- The four in-game camera entries are intake-vanes, intake-fan, intake-filter and intake-left. No rendered HUD review or human playtest.

## Evidence and limits
- Across targeted runs all 18 real-input sections, 56 individual cue walks and 19 chest source tests passed. The three slower cue cases passed under the local target after the redraw change. Routine batches warned over budget. GitHub time is unverified.
- Pedal and shoulder motor input and cue samples, roundtrip, player place, picker, stage and runner contracts, objectives, completion, seven manual order cases, core parts, both shelf aims, chest storage and racks, model location writes and smoke passed. Layout reported six existing zone findings. No full suite or changes to baseline faults.
- Logs under `$SWARM_SCRATCH/IN1/` include storage, batch, cues and final. The batch runner contract failure was fixed and rerun. The runner used one job with its verification output redirected to scratch.
- Input tests supply travel and earlier pages. The tests advance the fan's coast with physics calls. No continuous route, mass handling, physical tool contact or chest installation is proved. The picker retains its template behavior. Only complete chapters were listed.
- The generator reported existing model/design box differences on CH-862 (24.6 mm) and CH-879-B (20.2 mm). Source models unchanged.
- Mesh check remains red. The 300 intake jobs reported 22 findings in ten groups. After the pose correction all 19 left motor, link and wiring jobs passed, clearing four findings in three groups. Left vane and both filter input cases, chest sources, core parts and smoke passed again.
- Remaining findings from that sweep are the three left drawer inserts crossing the rim by up to 14 mm, twelve coil contacts and both strap contacts near 1 mm, and a hidden CH-860__002. The game uses a reachable aim point at the opening. The design specifies rear loading followed by a combined slide, but the mesh check tries the slide on separate inserts. The squeeze table names only the right drawer. No limits changed. See `$SWARM_SCRATCH/IN1/assembly`, `motor_final` and `fit_checks`.

## Next steps
1. Review the drawer loading path and the spring sightline with the design and model owners. Resolve the coil and strap fits before treating the geometry as clear.
2. Rebuild the generated chest, layout and lettering after joining parallel chest work. Keep Workbench 2 and both waiting decks clear. Run the named checks and the linked playtest.
3. When the chest front exists, take each intake by crane to the empty rolling stand, engage the catches and plug, then tighten both bolts through the mouth. Chest and core precede the head.

## Questions
- Is the direct Send handoff to the waiting decks acceptable until the physical crane transfer exists?
- Should the two inserts and wire have separate rear approaches in the design data before the drawer slides?
