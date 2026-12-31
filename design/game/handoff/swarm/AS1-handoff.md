# AS1 shoulder, back and tie installation

## Done

- b709d09fd lowers the completed frame. The chest stays on the lift through the cockpit ride and ties.
- d3427033f, 5fe27550a, c8bb5a0f7 and 452e3f363 fly the right shoulder on three eyes, seat both pins, secure four bolts and turn the plug home. Take-up withdraws the four stand screws automatically. The last tightening frees the hook.
- 7878e82d1 mirrors those four steps. 9a3d65068 corrects both rolls and moves the rider clear of the hip rig and stairs.
- a08bf0828 and 2f4892982 align the beds, pair the plates at their final spacing and lower them together onto the beam. The right plate carries the left.
- 5d77118b8 and 876e6b3b7 stock the existing tie parts in spare places and supply cards. Head stock keeps its places.
- d6d8eb1d3, 0d48cb80d and 18bb3623e build each tie on the stands after cockpit closure, fly and bolt each end, then turn both barrels and lock the nuts.
- 463bc5f12 and 7df534b67 clear spent equipment and lower empty stands for later starts.
- 02b321721 records the 16 steps in the playtest checklist. 5e66ced52 audits nested stock. 754ac7fcf handles replaced meshes in queued render work. c844a52d9 preserves pickup during shoulder cue setup.

## Picture

`$SWARM_SCRATCH/AS1/AS1.jpg` compares finished-back.jpg and sockets-together.jpg on the left with staged workshop geometry on the right. Colours are illustrative.
The back tapers around the empty core opening. Extra inset rectangles, vertical grooves and slots make the armour busier than the plain plates in the drawing.
Both ties flank the cockpit. The domes have raised panel edges, radial grooves, rim breaks and neck ribs absent from the smooth reference. Accepted meshes stayed unchanged.

## Evidence and gaps

- Five stage starts supplied. Fixture setup passed 141 checks. The stock and diagram case passed. Final startup smoke passed 110 checks.
- Headless cue cases passed for step 1 of each shoulder, back step 2 and tie step 2. The tie rerun was clean after the render fix.
- The walks supply attachment and skip open travel. Full rider and floor visibility, control reach, all saves, picker boundaries and room limits remain unproven. Later starts and the revised shoulder prefix still need coverage.
- Plug slack is procedural. Thread rotation shows winding without simulating tension. The picture shows the supplied seats, not the full flight.

## Next in order

1. Join the other chest pages at the stage prerequisites in chest_on_shoulders.py and build_stages.gd. Keep cockpit closure before the ties.
2. Replace the supplied handover with chest mounting and core installation before the head in the combined sequence.
3. Run the cases in `$SWARM_SCRATCH/AS1/ask.txt` on GitHub. Check the checklist from the rider and floor, especially withdrawal, side entry, hook release and both tie ends.

## Questions

- Should stand screws be individual actions? They currently withdraw under crane tension before side travel.
- Keep the crane for the ties? This follows direction.md and the packet where the skeleton notes mention the floor hoist.
