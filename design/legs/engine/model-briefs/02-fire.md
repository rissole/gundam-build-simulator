# Run `engine_fire`: what burns

**State: done** (2026-12-26): all eleven parts pass, `models/leg-engine/engine_fire.blend`.

Read [the chest's shared page](../../../torso/chest/model-briefs/README.md), then [this engine's](README.md); with them this brief is complete. Size: about 30 steps. Eleven parts, 40 pieces an engine: the ring of fire, the sliding plug that opens and shuts it, the spring that shuts it alone.

**How they stand together,** from the head (low w) to the bell (high w): the rod guide in the middle of the bulkhead with a bush at each end; round it the injector ring with eighteen injectors, the copper inner wall standing on it; the spring round the guide, the plug on the spring, sliding in the copper wall on two rings; the plug's face with its nose cap bolted on. Twelve carbon bricks stand in the injector ring's groove, a hoop round them, the throat ring on top. The player sees all of it from the bell's side, in the open, at arm's length.

| LG- | Part | Copies | Finish | Size, mm | Triangles | Must stay | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 621 | Plug | 1 | Frame | 380 × 380 × 81 | 6000 | Skirt r 190, w 20 to 101; two ring grooves; hub seat w 72, nut seat w 88; the eight bolt holes at r 99 | **The largest piece here and the family's look: start with it.** Forged piston: a cup, its eight ribs 26 deep and 22 wide running from the bolts' bosses to the skirt. Give each rib drafted sides, a foot of 10 to 12 that swells into web and skirt, a trough 10 wide and 5 deep down its top. Between the ribs the web sinks 5 deep in fields with round corners; the skirt's lower lip has a lead-in of 3 |
| 604 | Injector ring | 1 | Steel | 568 × 568 × 34 | 7000 | w −110; eighteen threads at r 235; the bricks' groove r 255.5 to 281; twelve bolt seats at r 186; every Ø5 drilling | Turned and milled; the red block-out alone has 5,400 triangles, so few cuts and clear ones. Between copper wall and injectors a groove 12 wide and 6 deep (r 206.5 to 218.5), from it a spur 9 wide and 5 deep out between each two injectors to r 248: a sun with eighteen rays, a nozzle in every gap. Nothing under it and nothing in its outer flank: it seals there |
| 627 | Throat ring | 1 | Rubber | 566 × 566 × 56 | 3000 | Seat on the bricks w 62; shoulder w 95.8; nose r 197.6; the sharpest place r 188.6 at w 103 | Pressed carbon. Fire side (inside): one smooth swept throat, no form. Outside: twelve pockets 11 deep, w 70 to 88, between twelve pads 18° wide, each over the middle of a brick |
| 605 | Inner wall | 1 | Copper | 408 × 408 × 140 | 2400 | Bore r 197; flange w −84 to −78 | Outside: 36 flat-floored cooling flutes 12 wide and 3 deep, w −60 to 36, plain bands above and below. A lead-in of 3 at the top of the bore for the plug's rings |
| 623 | Plug face | 1 | Frame | 380 × 380 × 28 | 4000 | The sloping edge r 190 at w 101 to r 172 at w 119: smooth, it shuts the engine. Raised ring r 150 to 172 to w 129; the eight counterbores | Front, seen down the finished bell: the raised ring, a shallow step 3 deep between it and the bolt circle, a land round every bolt. Back: eight webs between the bosses, pockets 6 deep |
| 602 | Rod guide | 1 | Frame | 192 × 192 × 132 | 2400 | Spigot r 44; flange face w −110; bore r 40; six bolts at r 83 | Turned tube on a flange. The flange 5 lower between its bolts, from r 77 out, so six bolt pads stand. Two undercuts 3 deep round the tube, w −60 to −30 and −15 to −5. Nothing outside r 56 above w −98: the spring stands there |
| 625 | Carbon brick | 12 | Rubber | 146 × 139 × 58 | 700 | Feet w −84, top w 62; hoop groove w −12 to −6; its two sides touch the next bricks | Pressed carbon, matt. Fire side a chequer of fields 3 deep, two across and five high, w −74 to 54, lands of 7 between; on the back two such fields above the hoop. Its foot stays whole |
| 620 | Plug spring | 1 | Ochre | 180 × 146 × 146 | 1800 | Both ends, w −98 and 82 | One smooth coil of Ø14 wire on r 67.2 from angle 0, w −91, rising 166 in 5.5 turns; both ends ground 0.5 deep where they bear, the end turn up to 2 closer to its seat than the open coil. A tube swept along it, 8 sides, 20 lengths a turn |
| 624 | Nose cap | 1 | Steel | 92 × 92 × 23 | 900 | Stub r 40, 7 long; hollow r 35 | A turned dome r 46, w 119 to 134.5, a groove 2 deep at r 34 and a flat of r 12 on top. Four saw cuts 1.1 wide in the stub: it snaps in |
| 606 | Injector | 18 | Bronze | 34 × 29 × 25 | 400 | Thread r 10, seat w −84 | A hexagon, a turned waist 2 deep above it, a mouth with a cone in it. Eighteen stand side by side: one clear outline, one bevel |
| 603 | Guide bush | 2 | Bronze | 80 × 80 × 30 | 600 | r 39.9 outside, r 24.1 inside | Oil groove 1.5 deep round the bore, one round the outside, a lead-in of 2 at both ends |

## In this run

- **Relieve:** 621 and 623, the two faces that meet at w 101: sink their middles 3 to 6 deep between the bolts, keep the lands. Also 603, for its two oil grooves.
- **Paint `K.Steel`:** on 621 the hub's and nut's seats; on 623 the raised ring's top and the eight counterbores' floors. Nothing else.
- **`r.as_drawn`:** none. The four plain rings of these pages (622, 626, 631, 645) are made by a script and aren't in your sheet.
- **The spring** touches the guide's flange at w −98 and the plug at w 82, and its wire may not leave r 59.5 to 74.2.
- **Order:** 621 first and look at it from behind: from 2 m, is it a forged piston or a tin lid with strips? Then 623, 604, 627, which meet it in the finished throat; then the rest.
- Tried with rough cuts of these sizes, and passed: 621, 604, 627, 605, 623, 602, 625.

## Done

`r.finish()` prints PASS for all 11, in at most 2 rounds after the first full sheet. Report as the shared page says.
