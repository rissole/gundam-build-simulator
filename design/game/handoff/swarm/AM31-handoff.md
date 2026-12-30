# AM31 · Left arm at the packet context cutoff

## Done on swarm/arm-base

- 0b697cd04 merged c94de98c including 1a424c77. Regeneration and design checks agree on 520 numbers, 2,431 pieces and 496 pages.
- 7d09eb2f1 updated the 134 mm shoe moves and support changes. Thumb setting and ram transfer now fall on 490 and 494. Straight hand and first grip stay unloaded.
- All 11 hand_sweeps.py groups passed. Closure reached −697.0 mm against −701.5 mm. All finger pads touch the 160 mm bar with 1.54 mm thumb squeeze.
- hand_bench.py passed the A11 static fist case at 1,092.8 kg hand mass, 24.54 kN load, 92.7 MPa lip stress and 22.1 kN screw load. Straight loading would fail and remains forbidden.
- Use finger.FIST = (66, 88, 84) and thumb.FIST = (50, 2.5, 74) degrees. On the bar use thumb.GRIP = (35.18, 0, 30).
- models/arms/src/hand_meshes.py models() supplies models/arms/arms_<run>.blend. The bench reads models/arms/output/arms_<run>.glb.
  Runs in order are finger_bones, finger_ends, finger_armour, hand_grip, hand_armour, palm_plate, palm_cases, palm_frame, thumb, hand_drive.
  Saved models cover 214 pieces of 44 numbers, with drawings for the remainder. AM30 changed arms_finger_ends.py without rebuilding the accepted assets. Results use the saved hand.
- ccedee1fd regenerated the five pairs with the merged fist before the repairs below.
- 74a544fc8 checked swept faces for nearby loads and ties at 2 mm. AR-732 cleared hips and thighs on both routes by 274.671 mm despite 11.586 mm box overlap. whole_fit passed with 4,328 clear samples and 116 blocked combinations retained.
- fcc2501a0 seated the frame on 252, restored 726 and recorded approved plain folds in known.csv. Frame passed acceptance for 18 copies.
- 42048ac71 repaired upper edges and the gaiter bond. AR-723 still fails form at 0% against 5%.
- e41da3cf2 closed the gauntlet and cleared foil and screw contacts. Acceptance passed for 13 copies. AR-735 uses 5,160 of 5,200 triangles.
- 1472bd1e8 rebuilt AR-352 with five connected tails. lines_simple passed. b70eee709 passed axle acceptance and verified four 3.5 mm turns at each end.
- 1becf9c7e and 834ac9999 repaired wrist drive seats and edges. 8f40e8a87 rebuilt the neck and pivot and restored guide contacts. Both shape runs passed. Each ball slot passed 795 samples in drawing and model.
- 5ebdfadd9 restored motor 112 and 121 seats. 78fee19aa restored both ram jaw seats and built AR-526 as one hollow 3,880-triangle hose against its specified 4,000.

## Pictures and limits

- models/arms/output/hand-poses.jpg shows a more angular thumb and tip in HAND, less thumb crossover and ivory in HERO, a straighter thumb edge in SIDE, daylight inside BACK's curl and darker, lower plates in LEFT ARM.
- design/arms/parts/arm-comparison.jpg keeps the accepted silhouette, stripe and ochre frame. The intake looks flatter and the fist retains a gap. The open shoulder and segmented elbow await AF2. The elbow reference is older.
  Missing pieces and some provisional sets use drawings. Bent flex leads are omitted. This sheet cannot certify the later repairs.
- design/arms/parts/flight-cheek.png illustrates the false box hit. Sampled fit before later model changes does not prove continuous clearance.
- Inspect models/arms/output/arms_{shells_upper,wrist_drive,wrist_joint,motor_core,wrist_ram}.jpg as provisional. Packed texture fallback was logged. No in-game verification.
- The final hose soundness assignment now checks closure and folds explicitly. Syntax checked only after that edit. The prior run measured zero folds and a closed hose.

## Next in order

1. Resolve 723 under the plain-face decision below. Keep the 5% threshold and existing outline.
2. Reduce wrist drive 461 (4844/2140) and 469 (2576/1780) without losing screw contacts.
3. Reduce joint 470 (3798/1940), 471 (3200/2720), 472 (5002/2960) and 480 (5928/1500). A 1482-triangle boot hit the ball and moved 551/608 contacts up to 5.6 mm. Retained the six folds. Repeat the slot probe.
4. Finish motor edges 108/112/113/122/123 and budgets 108 (2616/560), 109 (320/260), 112 (916/820), 123 (954/920).
5. Reconcile 526 chord ends with bend rings (1.0 mm against 0.9), reduce 515 (4104/3480) and restore 518 (30/2505 points displaced up to 0.7 mm). Rerun ram shape and acceptance.
6. Verify finger ends against saved assets, flat orientations and manual order. Repeat the common checks and regenerate the comparison with final exports.
7. The optional per-number export inventory remains for the next run before game integration. Keep all five red sets provisional.

## Questions

- AR-723 is outside the approved table. Should its plain face qualify for a named exception? Left plain without an exception.
- Where briefs and export caps differ, which should govern future reductions? Kept the existing checks and rejected trials that damaged contacts.
