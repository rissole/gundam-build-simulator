# DK1 · Core dock through page 8
Packet context stop. Continue on swarm/chest-dock with DK1-packet.md.
origin/main 8c0955ed1 was already included. Starting tip was the packet, with no dock checkpoint to recover.

## Done
- 3e01e83cb, d0cbf86ad, dbc0194f0 reserve and check 22 kinds beside the neck and shoulders.
  61 islands and 8 gaps, 63 and 9 with inserts. Keep S and the trestles at (-5.5, 19.685) free.
- Pages 1–4 in order are 991626c63, 2c46a3164, 002db5948, a90389df8.
- Pages 5–8 are e5b2b6f4c, 4119aa287, 910647d3b, 802dba5b5. Core dock cables opens in the picker.
- 41964b092 pictures, 0d9246e65 slack, 171a2ecf2 mobile deck access, c1744d50b views and checklist.
- Draft shoes, cradles, bows, rods and spacers are aefbdf5f3, b4d03d873, 67c69dda6, 5355b6c46, eb0db5de2.
  7e9b40644 keeps those recipes dormant. Regenerated assets match c1744d50b. Accepted source models unchanged.

## Picture and checks
- $SWARM_SCRATCH/DK1/cables.jpg compares software projections with dock-together.jpg.
  The bends, collar, yellow knob and loop read clearly. Lower runs crowd together and flat shading loses depth.
  The cage is absent. The projection cannot show teeth biting or player sightlines.
- Seven cable input cases including end saves and four cue cases passed across targeted local retries.
  Aim, deep aim, storage and layout passed. Final startup, picker, rules and picture checks passed.
  Some batches warned over budget. GitHub, partial saves, moving the deck and player feel remain unverified.
- Nine seated cables against 787 mesh sources showed fitting, clip and tooth contacts without beam or cable crossings.
  Motion, constant length while feeding and moving tool clearance remain unproven.
- test_chest_parts.py passed 18/19. test_the_neck_cables_way_stays_open counts CH-194__001 (8 samples)
  and CH-197__001 (2) in the empty pull path. Left red. The rigid six-direction check also stops on flexible feed.

## Next steps in order
1. Review tools/chest_cage.py against dock.md and dock.csv. For trials set STOCK dock to tubes in
   author_chest_parts.py. Run that generator, author_chest_build.py and author_workshop_blockout.py in order.
   Watch for stale chapter and crane entries when backing out trials. Keep the picker closed through page 16.
2. Test C1 pickups behind shoulder plates at x -5.065, z 27.61 and 28.87. Check both calls on Cradles,
   magnet seats, rider and fork clearance, withdrawal, pin retention, deck return and saves. No cage input proof yet.
   Direct vertical entry hit the floor. Samples every 50 mm from 2.60 m behind at 120 mm above the seats
   cleared both cradle paths. Verify the descent between ears and the whole moving rig.
3. Pages 14–16 need a bridge on the raised stands. Their 1.374 m gap exceeds the 1.1 m ring width.
   Try the upright ring at (-7.1, 1.43, 15.4) with source centre (0, 11.95, .99). See chest_beam.on_stands.
   The scratch ring-trial.patch is incomplete. Create the parent slot before declaring the crane load.
4. Page 17 brings the ring in from behind on the rods. Inspect CH-158 against CH-134 at Y 12.450
   and bows against CH-129 for coplanar contact. Hold until secured. Move the base handover after this page.
5. Regenerate pictures, audit stock and routes, run input, save and cue checks, add checklist and look places,
   compare cage projections and open Core dock cage only after the last page works.

## Questions
Should the empty neck pull path be checked immediately before page 1, with installed fit checked separately?
