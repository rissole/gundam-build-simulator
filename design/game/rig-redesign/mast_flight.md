# A5 • Both arms from the mast to the shoulder

27 December 2026 · Workshop design study. Continue [A4](mast.md#how-the-arm-leaves) at the old upend point. Keep the current arm rig in play until both replacements can make the trip. The mast sends the arm up straight, already hanging by its shoulder. Skip the old 90° upend.

## Which way the load faces

The [arm drawings](../../arms/shoulder-and-upper-arm.md#datums-and-boundary) use `e` outwards, `f` forward, `t` down the arm. Here `h = −t`. Measure from the centre of the ball in metres. Write `s = −1` for left and `+1` for right. At the mast, the right arm’s outer face is on the chain side, west in the hall. In the final pose it faces east. The front of **both** arms has to change from world +Z to −Z.

| Station | Payload offset in world X, height, Z | Rider centre from ball |
| --- | --- | --- |
| A4 pickup through (14.10, 15.00, 9.90) | (−s e, h, f) | (−2.70, −2.12, 0) |
| After the half turn | (s e, h, −f) | (s 3.15, −2.12, 0) |
| After tilting out 15° | (s (e cos 15° − h sin 15°), h cos 15° + e sin 15°, −f) | Unchanged, level |

The `mast.py` and `mast_place.py` reports now use those hands. The two pickup geometries have stayed the same. The flight check takes the marked front toe on each mast, turns it into world coordinates and checks its side against the named task, actual shoulder and ride.

## The change at the old upend point

1. Brake at (14.10, 15.00, 9.90). Start with both tongs locked, shoes live, stays tensioned, and the elbow, wrist, motors and fingers restrained. Extend the rider west by 450 mm first. The edge facing the load is then 2.32 m from the hook. Keep the rider’s own view.
2. Extend the head of the upright by 600 mm. The beam now occupies h 2.10 to 2.28, with the pitch bearing at e 0, f 0, h 2.28. The hook rises while the crossarms, ball and deck hold their heights. Pay out the deck posts. The original low beam would strike the cup crown and chest armour on the way in.
3. **Left** already has the upright on its outboard side. **Right** needs to transfer the four sliding heads between two sides of the same yoke. Keep the original upright at e −1.35. Extend the overhead beam to e +1.43. Lower a telescopic upright at e +1.35 and extend the low rail along f from −1.10 to +1.18. Its moving sections travel above or outside the arm. Carry this second standard nested under the west hanger inside A4’s pickup envelope.
4. Run in four opposing tongues at h −0.66 to −0.56. Lock them **before** backing the old tongues out. Each pair nests in a common head, sharing 35 mm in each tong head and 80 mm in each stay head. Keep the load on the original locks until all four new locks prove closed. The legs, toes, stay drums and shoes never leave the arm. Retract the old crossarms, draw in that rail, lift its upright and retract that end of the top beam to e −0.12. Stow the redundant standard in the overhead carriage. Use keyed telescopes and brakes throughout. Detailed retracted packing and strength still need design.
5. Turn the hanging frame 180° about the vertical through the ball. The left deck stays west on its own bearing. The right deck travels with the turn to the east. No rider transfer in midair. Lock yaw before tilting. Pitch the whole restrained arm and its yoke **15° out**, compensating with the trolley so the ball stays at the station. Lock pitch before travelling.

At 15° the pitch bearing is 590 mm inboard and 2.202 m above the ball. The cable seat is 3.06 m above the ball. Relative to the bearing, the ride needs offset 3.740 outwards, `deck_y` −4.322 and `hook_above` 0.858. Drive those offsets from the angle during the turn and tilt. The platform floor stays 2.12 m below the ball on both sides. The current right trip uses −1.72 relative to its old beam. A single fixed ride offset cannot represent this whole journey.

## Ridden approach

Use the existing [ride controls](../../../game/workshop/README.md#equipment-controls). Open the lower gantry before pickup, including the folding rear deck. Finish the backpack, shut it and keep it neutral. Clear the target shoulder’s CH-825 cap, three CH-837 pins and matching R-40 clips. Keep the CH-841 halves on the peg and free their four M24 fasteners from the rim before fitting them. Use the A3b travel setting on each motor, with the upper eye at t 0.660, 20 mm short of its pin. Hold the eyes there through the approach.

| Input | Travel of the ball, world X, height, Z |
| --- | --- |
| Teleporter, E on Operate, WASD and C | Board, approach the mast, lower the folded yoke. Keep the teleporter usable at a stopped load. |
| Blue magnet switch, then mast jaw handle | Engage the A4 grip and check all four seats. Open the jaws only after the grip takes the load. |
| Held Space | Follow the A4 drop, advance and rise. Release to stop. |
| WASD, then held lift at the station | Fly west then forward to (14.10, 15.00, 9.90). Run the guided change of side, turn and tilt there. Keep the two index locks separate from normal travel. |
| Steel upper gantry switch | Open before advancing across Z 23.40 to 24.60. The vertical cable crosses the leaves even though the load passes below them. |
| C, then WASD | Lower to (14.10, 14.708504, 9.90). Advance to Z 19.50 first. Traverse to X 10.257534 left or 15.742466 right, then advance 6.50 to Z 26. |
| Held C in the receiver guide | Travel 1.13 along the arm towards the socket. Rise 1.091496 and move 0.292466 inboard to (10.55 or 15.45, 15.80, 26). Keep the 15° lock. |

Keep manual flight, the capture zones and held guide strokes. E or Q leaves Operate. A blocked motion waits with a reason and resumes only when clear. The folded gantries and the player’s own controls remain physical. The current `lift_through` index, old cassette pads and unloaded beam placement need replacing for the mast. Preserve the last five authored arm positions. The route calculation uses the shoulder frame above, with the original task’s 75°, ±90° receiver orientation as a cross-check.

## The seat and the return

The [ride rule](../workshop-state.md) puts magnet release before retention. [A4](mast.md#how-the-arm-leaves) keeps the tongs through all four bolts. Give each grip its own job.

- Add an upstanding heel to each A4 toe. At full load it occupies e 0.115 to 0.150, |f| 0.330 to 0.340, t 0.835 to 0.860. It stops at the outer end of AR-169 and travels with the toe, nested in the leg at full retraction. The two 35 × 90 mm toe bearings under the lugs support the arm. Opposed heels resist twist. Hold the seated frame positively with the two carriage cams locked against the cup, pitch and yaw braked and the trolley stopped. Require this mechanical seat before permitting release of the magnets. The nominal sphere is centred with liner clearance. The check assumes a locked joint at this pose. Take-up, preload and retention under load need engineering.
- On the platform’s blue switch, drop magnetic force and reel both shoes up 6.04 m. Leave the tie bar, end seats, cuff holders and motor restraints on the arm. Retract the two unloaded stay extensions, slide the front stay head from f 1.13 to 0.81 and shorten the front rail to f 0.86. Keep both tongs loaded. The rider can close the upper gantry at Z 26. The yoke clears its plan band by 70 mm after the existing 150 mm approach allowance.
- Use the outer front rope, X 9.30 left or 16.70 right, Z 24.75, feet at 13.42. Keep the next ropes inboard clear of this job. They descend into the chest. Reserve 550 mm radial entry for each half and a Ø100 × 300 mm tool space below each bolt. **The ring hoist still needs a path from the peg.** All four heads are in reach, but the neck hides the rear inboard head. Provide a reachable offset tool or another verified working position for that head before writing the manual.
- Only after both halves, four washers and all four bolts are secure, clear the rope and tools, reopen the upper gantry and restore the sleeve positions. Unlock the tongs with their own grip control. Lower the toes 10 mm, slide out 380 mm and fold the extensions. Back away on the same 1.13 m axis, then return to Z 19.50 before traversing. Reverse the empty changeover at the station for the next pickup.
- Follow [arm direction](../../arms/direction.md) for motor buttons, pinning, services and the pauldron. Use the motor drive to close the last 20 mm at the eyes. Remove the tie seats and both cuff pins and holders before pulling the bar axially. Keep the replacement rig available to return tools.

At every interruption brake the moving joint, keep the last proven support and save the pose, hand, phase, stroke fractions, individual catches, restraint states, magnets and retention count. In a partial transfer the old tongues stay locked until the entire second set catches. In a partial insertion keep all four lifting paths. During winding or with zero to three bolts keep both tongs locked. Resume the unfinished stroke from rest. A blocked release or a reload must never substitute an empty hook for a supported arm.

## Numerical evidence and review

Run `python3 -B design/game/rig-redesign/mast_flight.py` from the project root after the two [A4 checks](mast.md#checks-and-next-review). This is a design calculation. The loads use A4 envelopes, the gantry uses workshop solids, and the [closed backpack](../../torso/upper-body-interfaces.md#backpack-room), lower robot, head and opposite arm use planning bounds. The approach tests transformed GLB triangles from both chest manifests. Check motor-to-fork fit on the axial stroke with A3b’s detailed motor check separately.

| Check | Result for this design |
| --- | --- |
| Transfer and turn | 41 slide positions per head, 4.030 m swept deck radius, 215 mm between radius of yoke and inner deck edge, 2.270 m to the upper wing |
| Both travel corridors with both fronts open | 250 mm to the hip apron including a separate overhead cable check. The rear stay arm has only 10 mm to the closed booster planning envelope. |
| Chest and release | 5,199 mesh primitives considered. Box sweeps have 2 mm test padding. The Ø676 mm ball clears the closest CH-821 liner triangle by 6.348 mm. The original low beam fails the same approach. |
| Grip and return | Over 40 mm from heel sweep to A4 motor envelopes. After folding, 230 mm to the retained load on withdrawal. |
| Ride | Stand 0.25 out and 0.30 along platform local +Z. Maximum eye-to-cap distance 1.284 m. Rays past the rail and panel to the lower ball and the rim clear at the start, halfway and end of insertion on both hands. |
| Rope | 130 mm to the shortened yoke. Furthest bolt head 2.173 m from the eye. Reach alone does not prove tool access. |

Recheck the 10 mm margin with the finished boosters, actual arm, motor restraints, hoses, rigid hook carriage and physical slides. Verify player access between the stopped platform and the rope. At integration, use aimed inputs on both hands, board again at a halted load, try premature release and stop, save and reload during each transfer, indexing, seating and withdrawal stroke. Verify all four bolts and the rear tool, inspect real camera sight, swept collisions, refusals and cues. No runtime, rendered or player verdict is implied.
