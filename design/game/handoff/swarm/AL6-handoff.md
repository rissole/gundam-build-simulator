# AL6 · Elbow lines and Forearm shells

## Done on swarm/arm-lines

- 35e2dd1bd adds Crimp to the verb check. b1b741bf2 exports the line and shell parts and seven moving flexible bodies.
- 6ef2b7728 implements both standalone stages, rows 174–199 and 200–210, with 26 and 11 pages. 7c3d3fbc8 winds the springs and checks first power and heel contact.
- 7b277a820 adds five player views per stage. 65e5f5a81 seats the jackets and guides the cutter and each groove separately.
- RVJ1 fix 249383ce4 covers the ram lifts, obstruction brake, Swap, tray order, support through locking and elbow wheel. RVJ2 follow-up 65bc7af8d clears the moving gear and adds the fixed rear beam sheave. Both hashes are in `$SWARM_SCRATCH/AL6/joint-fix-commit.txt`, RVJ1 first.
- The jib cannot reach the forks vertically. Each load pauses for a discrete change to the fixed guide. The inner sling transfers to the mast stay and the outer stays on the jib through the last lock.
- First oil takes the straight arm through 100° and back to 90°. Both drum shoes are pinned again. The cart is docked and locked, heel bearing, grip folded, mast head connected and coils off.
- Row 210 leaves the shield and open-backed cheeks on the rails, the gauntlet clamped with draw plates and eight screws. The hand and closing skirt come later.

## Pictures

- `$SWARM_SCRATCH/AL6/lines.jpg` compares the routed arm and bends to the drawing. The S turns contract with travel. Dark hoses separate less clearly than in the drawing and the wheel hides part of the near lower bend from the side.
- `$SWARM_SCRATCH/AL6/shells.jpg` compares the shield and cheeks with the accepted arm and AM28 hand context. The outline reads well. Screw heads are harder to distinguish and the wrist is still open.
- Isolated game meshes in Blender with flat light, before the last jacket and aiming refinements. These views do not establish in-game visibility or player approval.

## Evidence and limits

- Headless input passed arm_lines, arm_tail, arm_thread, arm_loop, arm_power and arm_shells, including partial reloads, wrong groove, short cut, powered sweep, heel and shell lifts. Stage contract, picker, parts ledger, review rules and inventory checks passed. Three existing long errors in assembly_state.gd remain warnings.
- lines_fit.py and lines_move.py passed. A scratch triangle sweep found no crossings between the seven flexible bodies and 334 installed arm pieces at each whole degree from 0 to 100. It excludes the two moving spring strips and the room. Jacket compression at seats and end relief accommodate the polygonal bores.
- Nine shell transfers sampled at 101 poses showed pickup and seating contacts. Ram tests arm_ram, arm_ram_repeat, arm_ram_guard and arm_pin passed after the follow-up. arm_bend passed on the first fix.
- At 101 poses per ram the scratch mesh checks found no load crossings with the jib, block, fall or surrounding mast gear. Tests check gear edges, rope surface samples, guide and sling endpoints. The change of reeving is instantaneous. No continuous collision proof, full rope wrap or rigging dynamics.
- Some fasteners and paired controls share a gesture. The cutter refuses early cuts. Oil follows the control sequence and ram geometry without a fluid simulation. Aimed inputs from staged feet do not prove continuous walking routes. No full suite or diagnostics.

## Next steps and questions

1. Review both isolated joint fixes together, then integrate the two standalone stages with AL7.
2. Next page is row 211, tray.1, Valve bed. Hoist AR-381 onto the bench with both drums and heel supported. AL7 owns this page.
3. Use the [playtest checklist](../../robot-workshop-playtest-checklist.md#al6--elbow-lines-and-forearm-shells) for exact loads and pages. Can the player follow the grooves and moving hoses from the controls, see heel contact and read shield engagement and remaining clamp screws?
