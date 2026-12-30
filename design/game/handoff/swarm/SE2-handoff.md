# SE2 joined seat and pedals

## Done on swarm/SE1

- 68a1d99f7 and 1a9cde17c merged main at 1b9c56ef and PD1 at 7c2f30a6. Shared chest hardware, rebuilt catalogues and cards, kept main's case timings.
- 029df3434 moves the seat from Workbench 1 to the floor west of Workbench 2 before sitting. The seat faces down the hall. Its footprint stays within the bench depth with 71.5 mm to the bench. The engine stand rules out the east end of Workbench 1.
- The tray goes from stand C to the lower east bay in cockpit aisle 4. Later starts supply both at rest, freeing the work surfaces.
- b3fd3ffa8 removed Z undo. 6ff39a75a kept the separate Cockpit sign and 13 gates, covered the new aisle and fixed drawer aim, stock, targeting, completion and strap reach.
- 877399f0a curved the shoulder straps, hid the seated turn hint, added teal stroke directions and grouped repeated actions with free choice where possible.
- e8e6bfdc7 shared winding, the chamber mallet and swing, and guidance when a pocket is available while stock remains.
- 2773f68ee covered stage starts and tongue order, refined the curve and cap cues. e02df7bc8 reused printed chapters until bindings change.
- 22f312a69 blocks hand work with occupied hands and clears its cue. 93d5505d1 checks the aimed pickup outline and returning manual glow at Cross shaft.
- 66f260216 records both chapters in game/workshop/tests/seat-cues.md and updates the playtest checklist.

## Checks and pictures

All named cases passed across serial targeted runs, including reruns after fixes. No limits changed.
Some runs exceeded the routine warning budget. Manual order timed out twice before caching and passed in 158.6 s.
Booster, chest, engine and lettering data checks passed. Webbing passed all 13 reach checks including CH-721__003.
Continuous headless input completed all 34 seat pages (588 checks) and 15 pedal pages (347 checks).
Logs are in $SWARM_SCRATCH/SE2/play_seat.log and $SWARM_SCRATCH/SE2/play_pedals.log.

- $SWARM_SCRATCH/SE1look/sheet.jpg shows the old hall view and a downward locator over an upward pull.
- $SWARM_SCRATCH/SE1/zoom.jpg shows the sharp red roof over the old buckle.
- $SWARM_SCRATCH/PD1look/sheet.jpg shows how small the air screw is.
- $SWARM_SCRATCH/SE2/buckle-projection.jpg projects the new worn mesh. The buckle is clear. Straps narrow near the tongues but still look broad in the lower corners. This omits the room, lighting and HUD.

## Unproven

The harness positions feet and helps loads settle. Full walked routes, every swing and carry clearance, machine sweeps, the WS6 island budget and player feel remain unverified.
The projection cannot establish the hall sightline or chevron readability. No fresh game captures or single final revision CI run here.

## Next in order

1. Coordinator pushes and checks GitHub results.
2. Recapture with game/workshop/tools/look_places.json, especially shots/seat-{front,hall,buckle,web,tug,lock,pins}.png and shots/pedals-{puff,stomp,finished}.png.
3. Run one independent review of both chapters, then collect player feedback using the playtest checklist.

## Questions

Does the floor position preserve the long view and easy access around Workbench 2?
Can players read the upward tug beside the locator and carry the pedal pair comfortably to stand C?
