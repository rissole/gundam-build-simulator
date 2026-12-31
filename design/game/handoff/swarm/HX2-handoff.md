# HX2 · Hatch and core frame sides

## Done

- 939179aa4 fitted boxes to the sloping skins and hatch, oriented the hold, exposed screw heads and raised the front bearers.
- 206d99729 cleared socket timbers once both halves leave. 527aaf78e kept the fitted sheet profile so the lower bar stays reachable.
- 063a10d30 separated strap readiness from seat fasteners. 7896c1460 picked up the bands directly and raised the rider hanger at the lower seat.
- dae25992f allows aligned contact on the last straight descent. Both seats share trestles and the higher pickup is closer all the way down.
- 3b2647e31 registered commands and reconstructed rear support in manual checks. df32fe3ef registered the trip and set up crane checks with a strapped frame and rider view.
- 0f724c2c8 exposed supplied stages to review and clarified the strap instruction.
- ae1418fc4 put wires in a drawer, shelved rigid pipes, labelled the common pin CH-879-F and set lean stops from actual surfaces.
- No new pages or accepted mesh changes. No unfinished HX checkpoint was evident on the joined branch.

## Five lines for builders

1. Mark the insertion face and outward normal on the design before placing the slot.
2. Compose design, part, hold and bench transforms including the turn. Point the normal towards the worker or up.
3. Fit boxes in the panel plane. Keep the rake loose and mounted or the empty wedge blocks the ray.
4. Aim at the exposed head and check the ray standing and crouching on the allowed side.
5. Clear retired supports, then check input and cues on both hands and after the turn.

## Pictures and evidence

- `$SWARM_SCRATCH/HX2/look.jpg` compares approved hatch views with fresh renders. Hooks and roller read clearly. Raised patches compete with the cleaner seams of the reference.
- `$SWARM_SCRATCH/HX2/frame.jpg` compares the core export with the design. Windows stay open. Cream reads lighter and hidden edges show through the projection.
- These static views do not show the moving rig or player view.
- Input and cue passed on chest_frame_sides 1–4 and 6–9. Cues passed on hatch_frame 1, 3, 4, 5, 7 and hatch_works 4. Bolts from behind reached all eight objectives.
- chest_storage_test passed 677 checks and workshop_smoke_test passed 105. Booster authoring ran last and left no diff. It still reports 79 missing numbers. Blockout reports six known zone violations.

## Next, in order

1. Run `$SWARM_SCRATCH/HX2/ask.txt` on GitHub. Check crane controls, clearance and trips first, then kept state, manual order, stock, shelf aims and data. These broader results are open.
2. Review geometry at hatch_frame and intake_left_filter. Check the landing and rider sightline in play before accepting presentation.
3. Reconcile other JOIN findings with their lane, including CH-337-B-L/R numbering. Run stage_sequence_test with the merge batch.

## Questions

- Should the design catalogue adopt CH-879-F too? Kept original link IDs for saves, animation and mesh lookup.
- Do the raised patches need a later art pass? Left accepted models alone.
