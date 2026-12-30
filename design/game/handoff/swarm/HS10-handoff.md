# HS10 · pages 80–98 · context stop after page 98

Implemented through Mast up. **Hold for clearance and four red checks.**
Merged 4d33b6f8c at 3ef0b012f, regenerated layout, lettering and pictures.
Second eye 80–85 in order, sharing the first drive and exports with a second set of 139 pieces
20052ec48 0b9998c73 3294e3436 096e2ea7a 20bd2bb83 23420a7b9.
Sensor bridge 86–98 in order, including the stage, stock, manual, checklist and picture places
127e411b3 0ecdae1ad 53fb9da97 89f73f032 53ee4ba70 00474dc89 27b347ad2
2425f0bad c0d7dbd14 a8ddd8921 9f9af3889 d090cb2dd eb5204b17.
Input splits c9b54b73c b8e44dc8b, stand restore, grips and bench alignment 5dc2896d4,
second stack turn setup 61e689a04. Accepted models and stand stay in place.

The player takes each finished instrument with E in the aisle and carries it in both hands
to the head bench. Lower and twist each camera. Pull and fold the finder above its pad.
Use one grip to drive the two-handed transfer from the adjacent bench, lift, slide to the
plug stop, seat three plugs, push through the detent to drop the catches and raise the mast.
The game allows the transfer but the path needs correction before release.

## Evidence in $SWARM_SCRATCH/HS10

- compare.jpg puts the references beside exported geometry. The glass is darker, the barrel
  more faceted and the trim less distinct. The plate has two large openings. Handles read well.
- bridge.jpg shows staged projections against bridge-together, folded finder, plugs, catch
  rotation and sensors in the roof opening. Both montages predate the last grip, jig and
  left cable correction. Judge geometry only. Live glow, sightlines and feel need play.
- path.log found HD-701 against HD-103-R at 13 of 57 carry samples, starting at the raised
  bench end before crossing. No sampled intersections with fixed head parts on lift (13),
  slide (47), plugs (13) or mast (31). This samples triangles with approximate flex.
  It cannot prove continuous clearance, individual hand paths or shader deformation.
- summary.txt records 48/48 new inputs and cues, 13/13 older head cases, 20/24 shared
  across serial runs. Saves, picker, stage contract, objectives, completion, manual order,
  deep aim, location writes and smoke passed. No migration added. Old saves across builds,
  GitHub case budget and player acceptance remain unverified.

## Next steps in order

1. Resolve the rib hit before using Into the rails. Check the bed pose and try drawing
   forward while low before lifting or crossing. Resample from rest including the grip.
   Keep the accepted frame and stand. Refresh projections and rerun affected inputs and cues.
2. core_parts_test reports all 139 second seats outside 0.5 mm. Trace the copy offset
   through the seat and model lookup before changing either.
3. shelf_aim_test reached every card but rejected the counts (head_stand 197).
   parts_hall_test misses HD-701/702/703/705/723 on supports, reports CH-804/806 too deep
   and H-06016 count 94. Reconcile physical addresses and merged stock. Keep aim limit 24.
4. runner_contracts failed test_cold_shards_include_fixture_waits (781.7 over 780).
   Rebalance with fixture dependencies, retain limits and repeat the named checks.

## Questions

Is the single grip for two hands on the short transfer acceptable once clear?
Should the finder fold at pickup instead of above the pad?
