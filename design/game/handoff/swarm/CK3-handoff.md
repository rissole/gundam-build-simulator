# CK3 cockpit cage and interior

## Done

- 8a1b2eb31 removes the older stroke conversion and marker. Stage recipes supply the work. The checkpoint commits in history concerned other lanes. The relevant cockpit changes were the drive strokes and the ear and floor fixes.
- 286bf8ca6 stocks aisle four. Shoulder stock fills C1, so the large panels use the opposite upright bays and the posts use the end wall. 2dae384c1 adds 55 cards and the imports.
- 016856d38 through bf827f16b add **Cockpit cage**, ten pages from corner feet to pressing the lens. The lamp lights and the fan keeps turning.
- a0acda96f through 14965f6fc add **Cockpit panels**, five pages through the lining, stick sockets and handles. Each stud turns on its own axis.
- dbb52a266 through 8505d0dfa add **Cockpit interior**, six pages for the tested pedal tray, floor plug, heel plate and seat. The rack visit and seat trial stay complete through pickup.
- 27c50d8b3 adds the lens input case, page cue cases and parts accounting. f9a4dc167 adds ring nut and grille turns, wider pickup and clearer diagrams.
- 0ead324ce records [each page and its question](../../robot-workshop-playtest-checklist.md#cockpit-cage-and-interior). Chest and power core remain before the head.

## Picture

- $SWARM_SCRATCH/CK3/cage.jpg shows the approved pair on the left, finished model in the middle and open frame on the right. Software projection of accepted meshes, without the floor.
- The silhouette and four bows agree. The model is darker. The lower side, upper band, front sill and lintel have stepped borders that read as raised panels. There are shallow parallel grooves across the roof and extra seams in the brown lining. No extra structural ribs stood out. The design explicitly omits the plug opening. Meshes unchanged.

## Evidence and limits

- CK2 later.gd passed 29 checks on the old parked floor before cage stock changed. All 16 rail, neck, turntable and cup hoist approaches cleared the floor rectangle over their final two metres. Minimum 4.84 m at CH-802-R. The cage lies inside that footprint. No proof of whole trips or overhead crane clearance.
- Generated layout passed with six known zone violations. The part-to-page check counted 173 cage pieces and 19 additional interior pieces. Smoke passed 102 checks before the final grip and diagram changes.
- Isolated headless input from wheel and floor recipes reached the lens through the side window, lit the cabin and kept the fan turning. A second isolated input reached the pedal plug through the door and seated it. Setup used supplied work.
- The full fixture build was stopped in the legs. The isolated lens cue found the control but failed its reload check, returning to F01 with earlier chapters unfinished. Full stage saves, shelf aim, picker, installed seat access, all page cues and player judgement remain unproven.
- Cables use one placement each. The pedal lead takes up slack along its length. No hand simulation for every screw or continuous sweep of the carried seat. No in-game visual inspection.
- Privacy scan before handoff flagged 0. No push.

## Next in order

1. Run the one-line list in $SWARM_SCRATCH/CK3/ask.txt on GitHub from fresh recipes. First check cue_cockpit_cage_10 at reload, then the later pages and stage boundaries.
2. Check full crane paths with the roof up, long shelf pickup, both carries through the door and the rear seat bolts using the linked checklist. Keep the chest lifts ahead of the cage.
3. Continue with sticks and door before the cockpit ride. Leave the screen installation until after the ride.

## Questions

- Is the 20-stud sequence comfortable? See Cockpit panels, STEP 3 OF 5 in the checklist. Kept all twenty.
- Should the extra panel borders and roof grooves get a separate art pass? The accepted models stay in place.
