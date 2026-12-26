# L6b handoff: the thigh pipes, hoses and harness are playable

Branch `swarm/L6b`. **Plays:** Left-leg construction, 67 pages (was 63): 36 "Feed manifold and outer hoses", 50 "Thigh pipes", 51 "Thigh harness",
52 "Inner hoses" (the one new ride), 54 "Hose ends and sensor leads". Five runs, 13 ends joined by hand.

## What was found
- **The knee cylinders hide the hose ends.** Rear up, from their own walkway at HIGH, the best point on the outer second end shows from 12 of 58 places, and from 1 once it is
  on. No aim point helps. Front up in the clamps, each shows from the floor under the knee from 414 to 548 of about 800 places, standing, and the leads from 182 and 225.
  So V07 is a floor page, after the front calf stays.
- **Loose ends are whole shells.** The first cut took every triangle in a box, with bits of hose and cable. `_shells` in `visual_models.gd` takes only closed shells lying
  wholly inside; pipe, hose and cable stay whole. Only the leads' plugs move, not their cables. `visual_models_test` checks it.
- **A loose end has 6 mm.** The two hoses of a pair cross 7.7 mm behind the first hose end, the harness 7.1 mm behind the outer second one, so the ends stand 6 mm back;
  the second hose nut slides down its hose's bend. `visual_models_test` keeps every loose end clear of its neighbours (`back` in the coupling's data).
- **Short sight lines lie.** Godot's `TriangleMesh.intersect_segment` misses small triangles when the line is a few centimetres long. Scale up first.
- The pipes and harness stuck 1.8 m out of their shelf into aisle 5; they now lie along it.

## How it works
- `scripts/line_couplings.gd`: nuts follow the hand wheels' gesture (`rig_controls.gd`), clockwise on. Until the mouse moves, the grip ring circles by itself.
  `front_up` ends wait for the leg as it lies when built; the rest wait for the leg rear up, as their run does. A nut half wound isn't saved: it loads undone.
- Stages work them too: `build_stages.gd` `_thigh_runs`, each end from its own walkway (`walkway` in the coupling's data). Tests get the runs from `cradle_trip`.
- The inner thigh plate waits for all 13, and names the first one open (`gate_refusal`).
- Tests: `thigh_lines_input_test`, `line_couplings_input_test`, `coupling_undo_input_test`, `hose_ends_input_test`, and the outer hoses in `manifold_input_test`.
- The trip up a walkway fetches past hand work done up there (`equipment.gd` `manual_by_hand()`): "Inner hoses" lit the lever, then sent the player back down for
  the hoses. Only pocket parts can wait behind such work: a nut can't be turned with the hands full.
- The cue walk (`tests/kit/manual_walk.gd`) joins the ends one at a time; the left leg is walked in five parts, split at pages 24, 44, 54 and 61.

## For L6c
- The cable guard (LG-230) covers the channel between the hose ends. Check they still show from the floor with it on (`worked` in `manifold_input_test.gd` counts the places).
- `thigh-channel` stays in `LATER` until the clamp blocks and guard are built.

## For Build Sequence
LG-501 and LG-503 are each two pipes as one lump, with their nuts; each hose pair is two hoses with fittings; the harness carries both leads. Real ones are single pipes
and hoses with separate union nuts, seals and bands. LG-503's lower ends are held by nothing until the crossovers (V11) and clamp blocks (V08).
