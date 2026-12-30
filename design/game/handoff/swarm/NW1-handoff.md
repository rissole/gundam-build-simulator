# NW1 | Neck walls and Neck on

## Done on swarm/CP6-s8
- 91cbb01bd leads from the floor to the teleporter for high fasteners driven from above on crane-held chest work. Side pins stay on the floor.
- feb033585 holds the bed for every seated chest-lift load still attached. The foot and neck ask for fastening first, then release. The reverse crane guard already existed and is tested for both.
- 1b57acbb5 saves and validates guided lift progress. The half-turned foot loads in place and held Space finishes it upright. Sideways and down inputs ask to finish lifting.
- 15a4bc143 and 497ed3ce7 probe from the floor before accepting a deck stand in the shared cue walk. Let the manual process the pickup before checking the button glow and arrow.
- 5db355073 merged NK1 e9fc02adf. Regenerated the layout, retained both sets of stages and the crane release hook.
- e51e3b3d0 adds neck-front, neck-below and neck-earth, corrects neck-foot-on and neck-on. Floor, body room and sight rays checked for the three new views and neck-on.
- The branch started at the packet. The older checkpoint diffs concern the hand bench and chamber frames.

## Evidence
- Scratch under `$SWARM_SCRATCH/NW1/`. Whole headless runs from the two stage starts, no parts supplied inside either. Walks and some equipment travel between stations staged. The tests do not establish continuous walking routes.
- `wall.log` passed 324 checks. Tray then each plate from stock with the hoist, first four screws before unhook, remaining screws and plugs, cover turned crouched, seal, top key, bush and window.
- `buttons.log` passed 162 checks. Trolley, key, both flights by keys, E on controls, foot washers and screws from the deck, pins from the sides, release, pin screws and both strap screws from the floor. An empty trolley left south of the trestles blocks pickup with “Move the parts trolley”. Pushing west cleared it.
- Rows in both cue walks covered stock, places, reachable aim and controls. On the floor with washers the teleporter takes the arrow even with screws still to fetch. On deck the places take over. The strap trip points to screw stock while the strap place glows.
- `merged.log` passed 21 named cases including both shelf aims, smoke, guards, hoists, hands, cranes and axle. Its one failure was the premature cue probe. After 497ed3ce7, `final.log` passed both walks and crane_teleporter_test. Routine budget warning remains. No limits changed.
- Review rules passed with three existing long text warnings. Chest catalogue check passed. Layout was 61 islands and 8 narrow gaps fresh, 63 and 9 with inserts, 61 and 7 at either stage start.
- `sweep.log` covers 100 poses on the authored trip including corners and seat. Projecting all mesh vertices on world axes separated every pair at every sample. Conservative gaps about 862 mm to ribs, 955 mm to floors, 576 mm to lifting gear including brackets.

## Pictures
- `$SWARM_SCRATCH/NW1/review.jpg` compares software projections with design/torso/chest/parts/neck-together.jpg and design/torso/images/ch01-structure.jpg.
- `$SWARM_SCRATCH/NW1/walls.jpg` shows the forward spoke and key. Existing diagonal relief is busier than the plain walls in the drawing.
- `$SWARM_SCRATCH/NW1/front.jpg` shows a taller exposed neck and posts than the concept suggests. Shoulder shells are absent at this stage.
- `$SWARM_SCRATCH/NW1/below.jpg` shows the overhang. The dark underside cover is hard to pick out.
- `$SWARM_SCRATCH/NW1/strap.jpg` shows the copper strip bridging the rear joint and both screw heads. Pin ends look browner than the design yellow.
- Flat light and approximate GLB base colours, no game lighting or human playtest. No model changes. Old pose-only saves lack lift progress and were not migrated.

## Next
1. At the next requested in-game review use neck-done, neck-front, neck-below and neck-earth. Player questions remain in the playtest checklist.
2. Run the merge batch checks before release. No full suite or hosted CI run here.
3. Continue with CP6's dock shelf allocation before the Neck cable page.

## Questions
Keep the existing wall relief and low-contrast cover unless the in-game review calls for a change.
