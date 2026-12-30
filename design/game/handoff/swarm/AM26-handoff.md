# AM26 · Left arm at the context cutoff

## Done on swarm/arm-base

- No commit titled “Checkpoint: the lead stopped here” found here. Reviewed e4c538ec. No game edits.
- 260f7e5a merged AR-27. Counted turns on the sheets with mesh profiles for the small ends.
  AR-152/261/382/390/395/433/449/453 show 6/4/4/(2 and 4)/7/5/3/4. All 28 shape checks passed.
- 39e80203 rebuilt and accepted 11 inherited sets before the later drawing changes. 222cdaaf passed both simple sets including the four-turn AR-168 and closed AR-253.
- aa1df0b7 merged the accepted AR-form. 206380c0 records the flight discrepancy.
- 42c9423f, 46131b9f and 3d4c67f8 updated briefs 12a–c, exports and bevel tools.
- 1cb60c75 gauntlet with covers 759/760, 603ee3f0 upper shells with ring 758 and shutter stripe.
- 837d36b7 split handed rails 722 and hinge feet 734. 3e99196e built all 18 frame copies. All three armour runs remain provisional.
- 7f78897c merged A12 c0d38ede. whole.py --write passed with 2,406 pieces and 515 stock numbers.
- 5a8602f8 fixed the 681 shelf. 07a3 passed run and acceptance for 12 copies. The folded form retains 683.
- 8916e34d added the slot probe, pump names and batch lists. eeed0578 added the hollow threaded axle and brief.
- 4cc7f495 wrist drive, 64a84a8a wrist joint, 6564a1cc motor core and d519c817 wrist ram are provisional.
  wrist_slots.py passed 795 samples per AR-472 slot in both drawing and model.
- 38e26836 passed nine scripted batches (shells, frame, tray, cooler, ram, wrist, wram, ring, motor).
  6923ce88 saved provisional lines_simple. AR-352 fails two checks.

## Pictures and limits

- 805574d2 [Four views](../../../arms/parts/arm-comparison.jpg) pair the painting with installed exports and design solids.
  Motor, wrist ram and line fittings use drawing geometry. Fist uses hand-models 58516e90 plus drawing fill, without flex leads.
  The folded forearm silhouette, ochre intake surround and red stripe read well. The intake lacks the painting's depth.
  The shoulder looks skeletal, elbow barrels visibly segmented and the darker fist has daylight through the curled fingers.
  The sheet includes provisional meshes and gives no assurance of complete coverage or fit.
- [Flight diagram](../../../arms/parts/flight-cheek.png) shows why whole_fit.py stays red on leg 4.
  Rotated AR-732 bounds overlap hips and thighs by 11.586 mm against the 2 mm limit.
  Swept face vertices suggest 86.765 mm clearance on both sides. Complete flight remains unproven.
- Closed upper barrels 723/724 against the gauntlet showed no crossing at 29 poses from 0° to 140° in 5° steps in drawings and finished meshes.
  Closest measured pair was 735 to 723 at 5.8 mm at 140°. Continuous motion and the full linkage remain unchecked.

## Next in order

1. Reproduce whole_fit.py and isolate the cheek sweep against the body. Keep the 2 mm threshold and accepted outline.
2. Repair 12a AR-735 folded faces, zero thickness and H16115 screw contact, then foil at 731/736/748.
   Restore 721's seat on 252 and 726's held points. Rerun all three sets for edge, budget and form failures. Keep plain faces plain.
3. Rebuild the open AR-352 sweep at source (3.1 mm off, one fold). Check lines_simple before using the export.
4. Resolve AR-257 kept points under the nuts at both threaded ends. Check the four 3.5 mm turns at each end.
5. Finish 08a edges and budgets at 463/466, then 08b contacts at 473/477 and boot topology (5,928 against 1,500). Repeat the slot probe.
6. Recheck motor 112/121 seats and budgets, then 09 wall, 518 and jaw contacts. AR-526 has a continuous bore and 3,104 triangles.
7. Independently verify flat orientations and manual order, rerun the common round on current drawings and regenerate the comparison with accepted exports.
   No limits were relaxed. Treat every red set's blend, GLB and sheet as work in progress.

## Questions

- Who can integrate hand-gears 1a424c77? It edits finger.py outside this lane, so remains unmerged.
- Does the bone box need a further correction beyond 23918e45?
- How should the 5% form rule apply to plain folded armour? Can AR-526 be judged as one hose instead of 96 rods, with the brief's 4,000 triangles versus the tool's 700?
