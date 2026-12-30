# SE5 · Pilot's seat and pedals on swarm/SE1

## Done

- 45bf73ce9 merged eab02bd20 once. Kept main's crane, ring catch, 12-way CI, timing table and manual walks. Both branches' stages, controls, checks, views and checklist entries remain.
- The shoulder beam now passes the chest off the lift. The picker and supplied starts run Ribs and spine → Shoulder beam → Pilot's seat → Pilot's pedals → Power core shell. The seat and pedals are stages 25 and 26.
- Moved R-20, OR-008, OR-020, P-03020 and D-06030 together to the next small drawers on aisle 6 west, clear of the camera drawers. N-08 and R-10 share the existing homes. Both sets of restraints were identical.
- Regenerated the 714-piece chest build, core, workshop, catalogue and lettering with two headless imports. No robot model or accepted machine redesign.
- 48530b871 saves partway through the slow belt pull and checks completed turns and the outstanding pull after loading.
- b4fcb6e0d split booster pickups from other shelf pickups after a timeout. Kept both distances, main's aim check and the original 45-frame ceiling. Both cases pass below 110 seconds.
- At the end the seat is on the floor by Workbench 2. The player has tested the buckle and stood up. The completed pedal tray rests in the cockpit rack.

## Pictures

- Inspect `$SWARM_SCRATCH/SE5/compare.jpg`. Left is the prior game reference, right is Blender using the merged game's visible assembly meshes, kit colours and player cameras. The upper pair shows the seat and the lower pair both pedals.
- The red webbing, buckle, tread spacing, paired springs and lead agree in shape. The isolated view loses the rim light against the dark frame and the springs look flatter. No hangar, HUD or live glow in the Blender views.
- All 18 seat and 4 pedal look places passed the headless standing check. The earlier gameplay sheet is `$SWARM_SCRATCH/SE3look/sheet.jpg`.

## Evidence and limits

- 59 distinct targeted cases plus three fixture jobs passed across serial runs, counting the final result for each. The routine budget warned. No limit increased. Logs in `$SWARM_SCRATCH/SE5/` include data, hands, cues, extra, drawtest, split and finalrules.
- Real input covered all 34 seat and 15 pedal pages in sections, interrupted belt and pedal strokes, core clamps, shoulder beam crane, booster valve and arm mast. All 18 cockpit cue walks passed.
- Layout, chest storage, parts, runner inventory, contract, picker, objectives, completion, manual walk, shelf aim and review rules passed. Startup had 62 islands including the lift's two and 8 narrow gaps. With inserts, 64 and 9. During clamp work, 62 and 8.
- Review against eab02bd20 at b4fcb6e0d passed data, text and 13 generator checks. Regressions ran separately. Geometry tier, full suite, continuous player playthrough and a fresh in-game render remain unproven. No push.

## Next steps

1. The next picker page is Power core shell, STEP 1 OF 30, “Keel rails” (`./play.command -- --stage=core_shell`). Installing the seat in the robot is outside these chapters.
2. Check the integration CI when available. Keep the existing [seat and pedal playtest questions](../../robot-workshop-playtest-checklist.md#pilots-seat-on-the-workbenches) open for player feedback.

## Questions

- The packet says before Chest delivery and after the supporting work. Chest delivery already precedes the chest base, mounts and skeleton. Preserved SE4's dependency on the completed skeleton, which now includes Shoulder beam. No blocking question.
