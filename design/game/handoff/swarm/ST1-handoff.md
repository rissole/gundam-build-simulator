# ST1 cockpit ride

## Done

- e2bf5fda9, 93b66c731, 8631dafc2 and 4188129d9 seat the pilot from the right window, drive both wheels with S/W, stop on release, look freely, sweep for obstructions and resume from saved travel. The last 5 cm compress the view as the mounts latch. The lift carries the cockpit after closure.
- 7ace54b10 fits and connects both sticks. a425f7f64 hangs and shuts the door, keeping the hook through the pins. c65bcb3e0 checks door ownership on reload.
- 3897b0709 connects both leads and opens the door. bbbd2e4cc fits four window panels. 03bb24724 and ddfa26988 fit the main screen and shut the door.
- 10ba5dea4 and a2b87bfa4 supply the installation hardware. 85ad7ba9c and d61aa1586 bring in the side plate lifts and four bolt prerequisite.
- Joined JN4 through 3cb96e786 at e8d5ade5d, including the crane and socket changes in 005640148. No accepted model edits.
- f923902f3 records all 29 pages and player questions in [the checklist](../../robot-workshop-playtest-checklist.md).

## Picture

- See `$SWARM_SCRATCH/ST1/compare.jpg` with the approved drawing on the left and the model poses on the right.
- The latched door hides the rails that the open front reveals in the drawing. The side windows give the moving view.
- The inner door has raised outlines. Shallow outlines and vertical grooves on the door and side plates and pad seams add detail absent from the drawing. No extra ribs added. The screens read darker navy and the clips brighter.
- This comparison shows static geometry. It cannot judge the seated view, prompts, spring movement or feel.

## Evidence and limits

- Headless import done. The ride input passed 13 checks including aim, reverse, release, look, partial state restore, latch, retention and exit. The first ride cue passed two checks.
- The supplied ride boundary passed 185 assertions but logged a nil hoist in armour_drive before d61aa1586 joined the wiring fix. The input and cue used that boundary. Rebuilding it from scratch remains unverified.
- Smoke found 9 gaps against 8, including a 0.65 m gap beside ArmourStripsSolid near (-7, 38.1). The layout audit flags pilot_door moving from foot to stores. Both limits stand.
- The initial stock check failed on fittings, crane order and clearing the hook. Changes followed, including a split between 723 bench and 39 installation fittings. A clean rerun is outstanding.
- Partial restore exercised cockpit state directly. Full disk saves, every obstruction and exit, natural reach through all steps, rig clearance, shelf aims and human play remain unproven. Springs and cables use simple travel.

## Next in order

1. Coordinate the gap and door route with JN4. Keep the rack, working clearances and audit limits intact until the route is resolved.
2. Rebuild the staged save with the joined hoist wiring. Run the outstanding checks listed in `$SWARM_SCRATCH/ST1/ask.txt` on GitHub, starting with stock, layout and smoke.
3. Use the checklist in page order for the player pass, especially crane release, side entry, latch feel and floor exits.

## Questions

- Does the side view convey the closing frame with the door shut? Kept the required latch and the accepted opaque door.
- Can the existing door transfer use a forward route between the fixed stations? Kept the required rack transfer and reported the audit failure.
