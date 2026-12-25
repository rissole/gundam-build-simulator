# F8 handoff: items 1 to 4 done, 5 part done, 6 to do

Branch `swarm/F8`, from 3c3e86a9 (now on main). Nothing reviewed yet.

## Done, one commit each
1. **Undo to the trolley** (4f015ae1): `parts_trolley.gd` `taken`, `take_back()`. "Still there" means within 8 m of where the
   trolley stood when the part came off it. Saved; a save without it still loads.
2. **Backpack struts** (83dfce68): one rule in `author_manual_progress.py`. Only that page changed; `manual_order_test` expects no fault.
3. **Tracked twin** (`manual_progress.gd`, `pinned.owner`): tracked before either twin is picked up, the page goes to the one that is.
4. **Room for the trolley:** the arm rig stands 5 cm from the back wall and can't move back. Its rails lost 0.7 m at the front,
   where they stuck out 1.1 m past the arm's fingers. The way is 1.75 m, was 1.05. New keep-clear spot `trolley_way`.
5. **Slow tests, first step** (be7f68e7): `components.sync_all()`. A load made the whole robot's solids again for each nested
   build. The right-leg save loads in 3.2 s, was 15.9. Every staged test, and the player's load, gains.

## Next: slow tests
GitHub seconds, before (the packet) → at be7f68e7 (run 51734926384; runners differ by a third): leg_armour_input 157 → 97, leg_ride_dock
156 → 83, its right leg 106 → 83, shin_wiring_input 107 → 71, clamp_beams_return 148 → under 40 (31 here).
Still over 90: leg_armour_input 97, leg_rig_input 118, calf_armour_input 117, foot_rig_ghost 109, leg_save 106. Parts took 208, 172, 266, 277, 163 s.
Splits below are for the first; the others weren't profiled.
- **Splits:** `leg_armour_input_test` before `knee()` (34 of 85 s; other tests extend this file, so keep its functions there);
  `leg_ride_dock_test` after `ride_out()` (both legs), with the cart supplied at the bay; `shin_wiring_input_test` before the
  loop that shuts every latch.
- **Waste:** the tower's first hold runs to 41.8° (8 s): supply the middle. `holes_named()` (21 s) and `latch()` can use `rest(1)` for
  the frame between `stage_pose` and `look`.
- **The moving leg rig** costs about 24 ms a frame, 10 of them in `MotionSweep._cells`, worked out anew each frame for the same
  leg shapes. Keep them in `RigidGeometry`, which already knows when they change, and hand that over with the group. Don't
  key a cache on the array: some callers change theirs in place. This would help play too.
- **Balance:** `shard_of()` in `regression_support.py` deals cases out by name. Weigh them by measured seconds instead.
- Per-check times: print `Time.get_ticks_msec()` in `harness.gd` `record()`; don't commit it.

## Next: `workshop_surfaces_test` (coordinator, 2026-12-25)
It missed its 5 s limit by 47 ms on GitHub; 4.1 s here. Make `geometry_surface_audit.gd` faster with the same surfaces and limit. Ideas, not
measured: for each pair, keep only the triangles inside the boxes' shared part; reuse `_extract` for meshes that don't move between
the two poses. The planted duplicate must still be found; also plant one in the full scene, not only the pair.

## Then
The review job fails on the backpack strut page's reach (9 controls and parts no stand sees). The checklist has it open since
2026-12-23; it runs now because item 2 touches that page. Full GitHub run, `swarm-reviewer`, fixes, this file folded in and deleted. No new player text. The checklist's open item on the struts
(`manual_order_test`, 2026-12-25) and its narrow-gap question are answered by items 2 and 4.
Scratch files: the session's scratchpad is shared between agents and files get overwritten; use a folder of your own.
