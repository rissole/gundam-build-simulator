# HP2 · Robot’s eye

## Done on swarm/eye

- a1f9ed50c merged fd6500ca4. The waist preview path handles the pump seals too.
- 6cf135f03 uses seat data for sources, counts first pieces and plans 78 drawer cells.
- 3d1d08c5a and ac7b79a81 corrected the design measurements. HD1 through bd8815d82 had the same geometry. No model files imported.
  HD-645 omitted a branch before measurement. HD-734 measured the uncut cone. HD-693 needs three installed routes for one stock cable. Limits unchanged.
- 3a8567350 and 3150a6376 handle bench choice, controls, short refusals, scroll zoom guidance, tracking, iris, pickup and shelf return. Checklist updated.
  All eight stands start occupied. Both bands span benches, pumps occupy E/F and chamber rings G/H.
  After the crown is retained and the crane clears, carry the lit ring to the floor by its bay. The closest free stand glows for the foot.
  Test from the rear cap or front. E lifts the eye and stops the drives. Click the open deck above HD-120 in aisle six. E takes it back.
- 719e83924 follows drive stops and shelf return in the walk and sets up the look places.

## Evidence and limits

- Continuous headless input from the real predecessor boundary passed 382 checks. No supplied parts. All 138 seats, reload on each of 16 pages, Test, carry, shelve and retrieve after reload.
  The harness moved between reachable stances. Walking every route with the load remains unproven.
- Cue walk through 9999 passed 91 objectives and 23 reloads. Geometry passed with 0 failures in 265 findings and 14 walk warnings.
  These runs preceded the tighter ring release guard. The final bench and chamber wedge tests passed with that guard.
- Red cases, eye tests and targeted shared regressions passed in serial batches of 14 and 19 including setup. Both batches warned above 60 seconds.
- f841a1e6e refreshed moving parts in the cached pickup glow. First look, storage and placement guidance passed again including both gaze stops.

## Pictures

Under `$SWARM_SCRATCH/HP2/`, ours.jpg compares the approved camera with seven software views from live headless mesh positions.
These approximate lighting, glass and outlines and omit the HUD. Native shader appearance remains unverified.

- eye-start.jpg shows the removable chamber ring. eye-lift.jpg shows the turned foot. Small fasteners are still hard to read.
- eye-running.jpg and eye-running-beside.jpg show the aim change without a blue square. The second crops the left rim.
- eye-wide.jpg and eye-narrow.jpg show the aperture closing to eight curved edges. The lit rim dominates the wide view.
- eye-shelf.jpg shows the unlit eye. The lens looks darker and less blue than approved, the casing paler and the support hard to see.

## Next in order

1. Coordinator to capture the seven matching look places in the game renderer. Check the halo, blade edges, shelf contact and pin arrows.
2. Play the checklist with continuous walking, including ring set-down, zoom for tiny parts, rear Test and shelf retrieval.
3. Run the full suite on GitHub before merging.

## Questions

- Keep the post-crown ring release and floor return? This leaves the bands and pumps in place.
- Keep vertical tracking by tipping the foot on the stand? The model has no independent barrel hinge. Both axes stop at 30 degrees.
