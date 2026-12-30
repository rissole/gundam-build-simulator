# AL3 · Roll ring on swarm/arm-ring

## Done

- Load **Roll ring** (`./play.command -- --stage=arm_ring`) after Arm bone. This standalone chapter has 28 steps. The robot keeps its delivery arms.
- 3c0cb17ea covers rows 63–73. Push the split pad cart under the three motors, build and park the pin, fit the bearing stack and withdraw the pad after all eight collar screws.
- ddac363d6 covers rows 74–78. Bolt on eight spokes, insert the bar from the hook, push from −20° to +60°, release the peg, pull to zero and return the bar.
- 5860da11c0028ff278153f9a747fd5d62813483c is the independent RVM1 fix. It restores carried fixtures, points at the aimed swap, projects bearing presses into the view, explains reconnecting and records one ordered tray on one vise. The hash is in `$SWARM_SCRATCH/AL3/fix-commit.txt`.
- f280d5378 covers rows 79–90. Press the bearing with the centre plug, lower six wound shoes, turn alternate magnets, spin and mesh the drive. Connect both leads, seal the box, lock the cap and raise the load. The ball stops at 4.50 m with the wheel pinned, lead hanging below and cart back in the bay.
- Regenerate with `blender -b -P game/workshop/tools/author_arm_ring.py` from the root. The tool profile is in `models/arms/centre_plug.py`. The export uses supplied meshes and design solids.

## Pictures

- `$SWARM_SCRATCH/AL3/post.jpg` compares the open joint and underside with ring-together.jpg. The teeth read clearly. The recessed screws are darker.
- `$SWARM_SCRATCH/AL3/walk.jpg` compares the centred and outward rim. The ochre sockets stand out. Dark spokes merge into the rim and the crop cuts off the grip.
- `$SWARM_SCRATCH/AL3/drive.jpg` shows the drive, cap, drift and rotor. Red and white pairs and copper joints read well. The housing is hard to separate from the bone.
- `$SWARM_SCRATCH/AL3/mast.jpg` shows both stops with the step and uprights, then the capped load at 4.50 m. These are Blender views of headless game meshes with approximate finishes.

## Evidence and limits

- Headless aimed input passed arm_ring_post 624, arm_ring_walk 372, arm_ring_drive 627 and arm_ring_cap 414 checks. Both flanks walked the arcs with live bar and player collision checks. Wrong direction, interrupted strokes, angle, plug, rotor, wire, locks and lift reloads were exercised. Later cases supply prefixes and most feet are staged.
- shoulder_resume reproduced all four findings before the fixes and passed 80 checks afterwards. Stage contract 13 and picker 162 passed. Four arm ledger tests, inventory and review rules passed. Three existing wording warnings remain outside the arm.
- ring.check() passed both kits, flange, sweep, teeth, drive, poles, plug, wiring and insertion checks. The game follows ordered trays. The pad and jig are simplified supports. Transfers, lead flex and pin drop are approximate. No structural proof, continuous delivery walk, all-mesh sweep, native lighting check, web export or player verdict.
- GitHub runs 52648255308, 52648255337 and 52648259549 passed on Arm bone at 37f33bfbc. They predate the fixes and ring. No push.

## Next in order

1. Take the isolated RVM1 commit to Arm bone. Check the [player items](../../robot-workshop-playtest-checklist.md#al3--roll-ring) in the game.
2. Continue at whole.csv row 91, jack, raise the split pad for the lower plate with eight driver paths free. Row 92 is elbow.1, Roll plate. Keep the pin down and the lead free.
3. Check actual driver access and lower bone clearance before powered travel with the peg parked.

## Questions

- Does the capstan change of direction read from either grip? Are the colour pairs and recessed screws clear in native lighting?
- Should later builds allow a choice among equivalent spoke and pole seats within each page? This build follows the ledger order.
