# NW2 | Mounted neck and head

## Done on swarm/CP6-s8
- 57628b3bf merged 39ae66cd9. Regenerated layout and chest lettering. The picker keeps both neck pages and excludes head_arms from its count.
- 62861e7ce keeps both trolley bars lit and favours a visible grip in reach for the same operation. With neither in reach the nearer one wins.
- 18a69c69c lets nearby stock for the same trip take priority over the crane teleporter for high chest fasteners. Beside means within normal reach of the pickup point. No new page or player text.
- Both added checks failed before their fixes. The grip case uses a physics blocker. The foot case carries four washers from the screw drawer to the teleporter pad, staging the two positions.
- The branch tip on arrival was the packet. The older unfinished checkpoint concerned chamber frames.

## Evidence in $SWARM_SCRATCH/NW2/
- merge.log passed all 11 named cases including both shelf aims, parts hall, foot, neck, head and crown rides, picker, stage contract, runner_contracts and smoke. 1,217 occupied positions had no shared address or repeated family. All 135 head addresses were distinct.
- Smoke measured 61 islands and 8 narrow gaps fresh, 63 and 9 with core inserts.
- With the head stand and hoist activated early, neck box, foot, neck, head and crown rides cleared. Neck box measured 61/7, foot and mounted neck 62/7, crown 63/10.
- **Red** in crane_ride_head.log, combined layout only. Head starts with backpack inserts at 67/12 normally and 68/12 with the stand. Four 0.14 m gaps lie between backpack jaws and crossbeams. The extra check expects at most 65/10. No limits changed.
- insert.log shows 64/8 with baseplate or either side insert and 66/10 with top. The same measurements appear in the earlier head run.
- arrows.log passed all eight named cases. Neck walls, Neck on, booster rings and left arm covered 21, 22, 32 and 27 objectives with zero cue faults. Foot crane passed 87 checks, manual control guidance 96, manual objectives 647 and targeting candidates 20. Both serial runs warned about the routine budget.

## Picture and limits
- `$SWARM_SCRATCH/NW2/review.jpg` compares the merged neck meshes against neck-together.jpg and ch01-structure.jpg. The diagonal walls look busier, the exposed posts taller, and the underside cover is hard to distinguish. The copper strap spans the joint. No model edits.
- Software projections with approximate colours. No game lighting, human playtest, continuous replay of the original trolley approach, or full CI run. The head rides test delivery, not a finished head mounted on the neck.

## Next
1. Use 18a69c69c in ready.txt for the full run.
2. Review the backpack gaps and top insert count with the rig owner before changing hardware or staging.
3. At the next playtest repeat RVN1's east approach and washer pickup. If both bars are hidden from the same position the nearer bar can still be hidden.

## Questions
Does the insert limit apply to the inherited backpack setup at Head entry and the top insert with the stand active early? Kept the measurements and existing limits.
