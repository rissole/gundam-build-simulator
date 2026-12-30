# AL13 · Powered wrist and hand transfers

Stopped at the packet context boundary. No ready signal. [Player checks and wording](../../robot-workshop-playtest-checklist.md#al13--floor-hoist-at-workbench-4)

## Done

- 73f03ad12 joined c4252a0a4. The hand starts with powered wrist, boot and returned hardware. b85ed5dbd checks the parked cart. 9c0b5136d joined AL12 b63351c1a.
- 0cda785e3 adds one strap, floor hoist controls, arrows, saved rigging, separate seat and release actions, manual changes and test helpers. The legs reach Workbench 4. No new stage.
- Walked by automated keyboard and mouse from stage defaults. Palm ended at 28 before the second merge. Fingers ended at 162 using Swap for three repeat kits, with four loaded trips and empty returns. The player sees all four fingers connected and tightened.
- Thumb and first grip reached operation 67. The thumb is attached, the bench is still in and Pull is next. Finger and thumb resumed from half down in fresh processes. The earlier in-transit reload predates the final guide changes.
- Stage contract passed. Sampled 101 positions per finger feed and cover slide against joined geometry. Observed only final contacts with AR-628 for fingers and AR-622/623/626 for covers. These samples exclude the hoist approach.

## Pictures

- `$SWARM_SCRATCH/AL11/grip.jpg` is the accepted glove view.
- `$SWARM_SCRATCH/AL13/compare.jpg` shows that view left and the first join right, open, halfway and closed. Framing holds. The dark boot loses its edge against the wrist and the pale elbow draws the eye. Headless projected meshes, before AL12 removed the split form. Final lighting and glove view unverified.

## Next steps in order

1. Resume **Thumb and first grip, STEP 13 OF 18, First grip** (palm.15), operation 67 Pull. In `$SWARM_SCRATCH/AL13`, grip.gd uses rerun.json with RESUME=1 and STAGE=arm_grip. The old walk aimed too near Workbench 4 at x 21.97, z 1.17. Try z 0.99 as edited. Approach the glove around the east end. Check all three bar walks, sweeps, covers and the final view. After 434 comes **435, shells.13, Hinge outriggers**.
2. Resolve the final guided lower. The strap tilts and changes length as the finger passes the post, with up to about 740 mm lateral offset. The receiving lane bypasses broad bench collision. Prove centred support and continuous clearance against driver, floor, jaws, moving head and rig, or change the approach. Recheck pickup height and stock overlap. The frozen head sample cannot settle thumb clearance.
3. Robot finger still uses hand carry. The uncommitted trial is saved only as `$SWARM_SCRATCH/AL13/shelf.patch`. It hooked at the bench but could not target release at the aisle 5 shelf. Resolve aim and route, then test storage, removal and cold restore including finger_plates.
4. Recheck empty return and parking guidance. Run the affected routine tests including the changed helpers. Check actual GitHub evidence for cases above 110 seconds and split where needed. No timing evidence here.
5. Repeat all three walked stages on the final join with no supplied progress, including cold reloads in motion, halfway down and within gestures. Only then write ready.txt.

## Questions

Can the shelf be reached from the aisle end with the existing rack and a clear line of sight to the strap? Keep the rack and accepted glove camera in place while checking.
