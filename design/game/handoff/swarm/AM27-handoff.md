# AM27 — left hand beside its picture

Local on `swarm/hand-models`, following AM25. No checkpoint after AM25. The packet was `b86ac897`.
Temporary work stayed under the worktree's ignored models/arms/work because the shared scratch directory is outside it.

## Done

- `0686e875` Thumb page 2 fits AR-541@1b flat on the workbench before pressing in AR-542@1b. Lower the motor half and worm together. Both lower parts travel together relative to the motor. A new bench test checks support and projection below the worktop.
- `256c6378` `f8d1bf04` `d6f9e945` AR-563/564 taper from 236 to 224 mm. Centres remain 280 apart, giving 44–56 mm gaps before bevels. The ivory faces sit inside dark flanks. AR-565 is 236 wide on all five tips.
- H-10040@1b and @2b on each finger need 100.5 + 9.5 + 8 = 118 mm per side. A uniform 224 would cost 6 mm of wall per side at both wells. Kept the seats and driver flats. No joints, screw positions or pads moved.
- `ecf284c5` Four AR-638 M12 heads in dished steel lands with dark rings. The two AR-639 end circles and two distal dots per ivory face are blind. The other two dots are working M10 wells. All six guard screws still enter through the legs.
- `7b93854a` `420e94bb` AR-639 now folds back under the knuckles and up behind the plate edges. No new parts. Palm design estimate 395 kg, up about 8 kg.
- `e9d4ac0b` `3bc496fb` Run `python3 -B models/arms/src/hand_compare.py` for the four pairs. HAND uses ar1_guides and varied curls on fixed axes. HERO, SIDE and BACK use AR-form's cameras and hanging transform. Equal scale per pair.
- Full model rounds and acceptance passed for finger armour (118 KB of 300) and hand armour (249 KB of 400). Thumb and palm design checks passed.

Full nine-model sweep passed with `blender -b --factory-startup --python-exit-code 1 --python models/arms/src/hand_sweeps.py --`.
Staged and simultaneous closure reached −0.7008 m against −0.7015 m. Both finger lengths held the bar with three pads. Bench support, thumb assembly, joint samples, palm mounting, guard entry and 60 palm seats and driver paths passed.

## Pictures and limits

- [Approved arm](../../../arms/images/arm-mix.jpg) and [comparison](../../../../models/arms/output/hand-poses.jpg). The dark borders separate the fingers in HAND. The model is still squarer, with longer exposed hinges and a less tucked thumb. HERO foreshortens the plates more. SIDE shows the rings best.
- [Covers](../../../../models/arms/output/arms_finger_armour.jpg) and [guard and plate](../../../../models/arms/output/arms_hand_armour.jpg). The guard hides the spacer gap. The crank holes, pivot clearances and brass gear edges remain visible. The heel post window and thumb plug route still show daylight in BACK and HERO. Filling them would change the posts and service access.
- In a direct 70 mm studio view from 3 m off AR-638, all four plate rings, two bar circles and four dots per ivory cover read separately. The M12 heads remain small inside the rings. The crank openings are larger than the dots.
- 199 finished pieces, 39 numbers, 244,456 installed triangles. Hardware, the straight wrist boot and ball and other unfinished parts use drawing solids. Bent views omit flexible leads AR-557/597. No forearm cuff in these hand runs.
- No continuous clearance, clamp strength, in-game controls or player judgement proven. The posed comparison is a visual reference.

## Next steps in order

1. The cart owner should check AR-639's new envelope, clamp moment, entry and withdrawal on both hands. Recheck the tapered covers on the finger post.
2. The ledger owner should regenerate whole.csv (thumb.2 order and finger quadrant description), whole-stock.csv and groups.csv. Keep 14 dark steel AR-548s. Refresh dimensions and masses for AR-563/564/565 and AR-639. In mm these are 435×236×148, 322×236×68, 248×236×53 and 1240×720×274 respectively. Stock counts stay fixed.
3. Integrate the page 2 bench sequence and check mirrored placement, grip and visibility with game lighting.

## Questions

Are the remaining post windows and exposed thumb drive acceptable in the assembled arm? Further closure would need review of access and movement beyond the existing covers.
