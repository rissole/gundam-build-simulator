# FR1 · Chest front and top

## Done

- The branch ended at the FR1 packet after HT2. The two older stopped checkpoints concern chamber frames and room layout. No unfinished armour diff was present.
- 33e951697 stocked both kits in the chest aisles and on returns of the existing skids. de6b82e7c and 273b42c3f corrected two gaps and the thin-sheet packing.
- The counts by part number agree with front.csv and top.csv. The front has 221 pieces across 72 numbers, despite 219 in the packet and armour.md. The top has 114 across 37.
- Nine stages, 44 pages, one commit per page. Right frame dc1d08613–cc9da98bd, right plates bcd030bb3–3ddc9b5c3, left 412375068–cf951c867.
- Tunnel 94494cd62 through Rain bar, joining 7ec015709–f9b059ab6. Top frame d95ff6858, roof 503ffa88b, collar 8cff622fe, nose ab79477ea–fd1c096f0.
- The left half takes seven pages because its two webs and post each need their own crane scope. Tall lifts, brows and the long front beam use the service crane. The tunnel floor is too wide for the trolley and takes the floor hoist.
- 63bded932 moved the push to the web’s exposed rear edge. Both outer stands roll 1.02 m in one drag. f7feae93b set the forks at 1.10 m, opened the flat stand underneath and spread the upper shelf sling.
- The 213-piece front waits on support:chest_front_stand at (−7.1, 1.57, 14.25). The 106-piece top waits on support:chest_top_stand at (−9.94, 1.32, 20.53). These are game frame origins.
- Slots and the armour_drive record keep completion and partial strokes. A single drag operates each group of cams or fasteners. Leads use the existing formed meshes with simple grips.
- 83a0d1db1 records all new pages, wording and nine open questions in the [playtest checklist](../../robot-workshop-playtest-checklist.md).

## Pictures and evidence

- $SWARM_SCRATCH/FR1/look.jpg compares the two design views with Blender renders of the exported front, rear and top before mounting. Colours approximate the game finishes.
- The openings, slope of the nose and octagonal collar read clearly. Raised rectangles on the cheeks, brow, chin and rear posts compete with the seams. The sill ribs, collar channels and nose grooves interrupt plain surfaces in the drawings. The accepted models stayed unchanged.
- Startup smoke passed 104 checks. The fresh room has 61 islands and 8 narrow gaps. With inserts and clamps it has 63 and 9. The rack case passed all nine checks for 79 numbers and 114 pieces.
- Front join input passed eight checks after a centre aim failed. The cue walk passed with one reload before the push. Initial fixture setup ran past the routine warning and hit the packet cap. The focused runs reused the saved boundary.
- Unproven in play are the crane and hoist approaches, every hand and tool reach, all shelf aims, a save mid-push or after the last screws, top progression and the in-game look. No player verdict yet.

## Next in order

1. Run the single line in $SWARM_SCRATCH/FR1/ask.txt on GitHub. Keep stage_sequence_test with the merge batch. Check the west web pickups, packed sheets, crane rider and work under the roof first.
2. Keep chest and power core before the head. Wait for the upright skeleton with cockpit in, lift down, front rail, rib threads, dock sockets on both top bands at X ±1.49, Y +0.915 and a clear crane approach. Coordinates from here use the design axes.
3. Fly the front on removable threaded eyes in all four hooks. Lower onto the rail, mating the copper pins over the last 20 mm. Keep the hook until the shoes bear. Through the open mouths fit four W-24 and H-24100 pairs.
4. Crane each finished intake by two box straps to an empty outer stand. Roll to the 12 mm rim, 10 mm clear behind, with 0.12 m flat surround and a straight 0.75 m approach. Push until four noses catch and the floating Ø52 plug mates at X ±1.514, Y +1.349, Z 13.673. See [intake](../../../torso/chest/parts/intake.md).
5. The CH-920 lug pairs, sill strikers and left Ø28 socket are already on the tunnel. Check the sloping rim, both Ø18.4 bores per plate, the 56 mm link offset, roller sweep and right inner threads. Bolt the fixed gear with four M8. Hang the hatch level by the upper bar through both hinge pins, rings and plug. Fit both link pins and rings. Prove support with slack before releasing, then close through both teeth. See [HT2](HT2-handoff.md).
6. Lower the top on removable ring pins. Guide all four lifting posts through the rings until the threaded feet bear on the shoulder lugs and the buffers meet the rail. Fit four W-16 and H-16120 pairs. Remove the sling. Both kits’ m1 and m2 remain for that run.

## Questions

- Keep grouped quarter turns and a single push for the pair once tried in play?
- Should a future appearance pass simplify the raised patches and grooves? The accepted models remain the default.
