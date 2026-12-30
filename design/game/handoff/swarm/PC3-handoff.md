# PC3 · Core delivery

## Done on swarm/core-build

- afe2ea69a merged main b68d15a03 with main’s restraints, ribs and washers. 1e2dd03fd removed old rib fixture registrations.
- 2492eaf80 added picture places and magnet stops. The coordinator’s 28c559a16 fixed the fixture runner.
- 1aac3e0a2 finished slice 5. Near panel, hooks, lid press and pads bring the build to 770 pieces across 54 builds.
- 843369e51 finished slice 6. The crane takes power_core off the saddles. Its door, captive bolts and illuminated heart stay in the blocky chest. The spare core, stand and trip are gone.
- The door can reopen when clear. Pickup and backpack require the lever locked. The backpack also needs the bolts and connection. Later starts supply the built core.
- Same dock axis and 470 mm radius. Nose at −650 mm, rear at 1280 mm, previously 1160 mm. The ride, guide and backpack closure sweep passed on the modelled solids.

## Pictures

- $SWARM_SCRATCH/PC3/closed.jpg — own Blender render. The seam almost disappears. The steel looks flatter and amber less transparent than the approved picture. Approximate materials, unchanged geometry.
- $SWARM_SCRATCH/PC3/game.jpg — workshop montage from 52639410554 before slice 5. The open door and three stops read well. The arrow masks part of the glow. The bench door reads edge-on. Adjusted that camera afterwards.
- Both branch picture jobs succeeded. The main comparisons failed because main lacks core_heart and core_door. No new closed or mounted game pictures were available.

## Checks

- core_recovery_test passed 44 checks in one stream from the last pad through screws, pickup, save and load at 12 m, flight, docking and release. It verifies slot identities and lights. It stages standing positions, advances the key handler between frames and keeps the rider on deck. No load jumps.
- core_crane_ends_test passed 17 checks including securing and connecting by commands and the backpack sweep. core_pages_lit_test passed 55 including clamp reload and both delivery pages.
- All six failures in GitHub run 52639410149 now pass locally by name. The track test is split with unchanged limits. Both glass cues, stage picker, manual objectives and crane ends passed.
- Shell input, clamps, gantry, ride clearance, placement, chest refusals, manual walk and completion also passed. The booster_bands boundary loaded. Cards, import, conflict scan and review with --no-regressions --no-geometry passed.
- The initial runner started concurrent cases before I switched to serial runs. No full suite, exhaustive walkway inspection or uninterrupted player build. Later stages beyond the tested boundary remain unverified.

## Next in order

1. Check the coordinator’s next GitHub run on 843369e51 or later.
2. Get branch pictures of core-closed, core-mounted and the revised core-door-bench. Check light and lever access against the playtest checklist.
3. At the packet context stop, the optional hand pass remains. Resume at Power core shell, STEP 4 OF 30 “Keyed plug” on core_shell. Give PC-210 its two-handed spin, then the end rim cramps, cradle wedges, rubber presses and red mark their own strokes. Include stage supply, undo, mid-motion reload and real input.
4. Early saves drop unused stock. Saves already moving or using the old supplied core have no conversion. Preserve player work if adding one.

## Questions

- Is the glow strong enough in the workshop once the pointer moves away?
- Should old supplied-core saves convert to a filled build or resume before core construction?
