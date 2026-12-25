# Calf engine models: three Astra runs

**On hold** until Modelling has pointed its `Run` tool (`models/chest/src/`, on `swarm/M3`) at `design/legs/engine/engine.py`, whose kit is the same. With that, a run starts from the exact solids and holes and only gives them form. A run reads this page and its own table, nothing else.

You are shaping parts of a rocket engine 1.03 m long that a player builds in a browser game **from single pieces**: picks each up, turns it, fits it. Sizes, holes and places are fixed. Turn the plain solids into believable castings, turned parts and forgings.

## Every run

- **Axes,** millimetres in the tables: `s` to the leg's inner side, `t` up the leg, `w` out of the bell; r is the distance from the w axis. Unit 1's place in the leg is in `models/leg-3d03/src/thruster_build.py`. Origins: on the piece's own middle, not on the engine's axis.
- **Exact:** walls of holes, seats, threads and every contact face in the table, within 0.5 mm. Break their outer edges by at most 1 mm.
- **Yours:** everything else. Cut in as deep as the part stays strong; stand out at most 5 mm, and only where `engine.py` still ends with ALL CLEAR.
- **Large free faces need real form.** No flat or plain cylinder with an empty circle on it wider than 45% of the part's second longest side (never under 70 mm). Answer it with form that has a reason, and not the same one each time: a pocket between ribs with a boss round its hole, a raised machined pad, a step where two sections meet, a waist, a corner cut back to follow the load, a cored window. Pockets 8 to 14 deep on castings. A groove 2 deep reads as a scratch.
- **Every side:** the back of a part is seen when it is picked up. From arm's length two or three real features on each side.
- **How was it made?** Cast: even walls, ribs from seat to seat, draft, rounded inner corners. Turned: shoulders, undercuts, crisp faces. Forged: solid, a waist between heavy ends.
- **Look:** `models/leg-3d03/output/thruster.jpg` and `cradle.jpg`, view once each. Materials `K.*` from `models/kit/kit.blend`, `finish(mesh)` from `models/kit/src/finish.py`, `skin()` from `thruster_build.py`. Round parts 96 sides from 0.4 m, 48 from 0.1 m, 24 below. Edges 4 to 6 mm on castings, 1.5 to 3 on hand parts, 0.5 to 1 on small ones.
- **No** added bolts, rivets, text or empty holes. Shared screws, washers, nuts, dowels, spring rings, seals and bearings are made without Astra: leave their holes.
- One script a run, `models/leg-3d03/src/engine_RUN.py`; it writes `models/leg-3d03/engine-RUN.blend` and `output/engine-RUN.glb` and never saves over another file. At most two rounds of render, compare, fix. Blender in the foreground, `yield_time_ms` 600000, no polling. Checkpoint of 15 lines each round. Don't commit. End with at most 10 lines: files, checks, triangles, deviations.
- **Checks:** the tool's own (contacts, way in, bare flats, volume), then the finished pieces put together against the accepted `thruster-unit.glb`.

Order: run 1 first, since 2 and 3 sit in it.

## Run 1, `shell`: the outside

**The outer surface is accepted.** Cut these from the finished meshes in `models/leg-3d03/thruster.blend` (`unit_1`): copy, cut, close, then shape only the new inner sides. Outside, no vertex may move more than 0.3 mm, and finish and wear stay as they are.

| LG- | Part | Triangles | Cut from | Contact faces | Shape inside |
| --- | --- | --- | --- | --- | --- |
| 601 | Bulkhead | 9,000 | LG-451, w −165 to −42, with a new front to −173 | Front deck w −173, r 187.5; skirt bore r 297.7, w −110 to −42; injector seat w −110, r 174 to 284; middle bore r 44.2 to w −122; two channels r 210 to 230 and 240 to 262, 16 deep; seal grooves; all holes in `engine.py` | The part everything stands on. The deck between the seats: pockets and ribs running from the posts to the middle, 12 deep; valve and stand feet on raised pads |
| 628 | Chamber | 8,000 | LG-451, w −42 to 139.5 | Lip r 285 to 297.5, w −106 to −42; bore r 286; end wall w 96; bore r 198 to w 120; socket r 206; twelve Ø12 holes at w −54; wire groove w −40.2 to −36.8, floor r 308.5 | Lip and end wall as machined lands; cast ribs along the bore between them, no nearer than r 284 |
| 629 | Belt | 1,200 | LG-451, w −65 to −35, r 318 | Bore r 312.2; groove r 314, w −41 to −36 | A lead-in at the front edge |
| 639 | Head cover | 5,000 | LG-451, w −320 to −165 | Bore r 188; rim w −165; six bosses r 20 to w −300 with Ø16.6 holes, Ø24.6 to w −310; valve flat t 214.9 with four Ø12, two Ø26.6 (Ø34.6, 8 deep) and one Ø18.4 hole | Inside of a cast pot: ribs between the bosses. The six modelled screw heads go; real ones take their place |
| 642 | Bronze liner | 5,000 | LG-452's inner face and lip | Inner face and lip as accepted; back face 5 mm behind; lip's shoulder w 670 | Back: turned rings where the blankets end, w 200 and 520 |
| 644 | Bell shell | 5,000 | LG-452's outer face, half, cut at s 0 | Outer face as accepted; inside as in `engine.py`; flange w 140.5 to 152.5, spigot r 205 | Along one seam a tongue 3 thick and 4 high, along the other its groove, so the same part fits itself turned half round: only where the wall is 9 or more (measure it), a plain butt elsewhere. The wall is 5.4 at its thinnest: no pockets |
| 643 | Heat blanket | 1,500 | new | Between liner and shell, 5 thick, w 200 to 520 | Quilted ceramic felt: stitched fields, a bound edge, two tapes; soft, matt, pale |
| 454 | Valve block | 1,500 | LG-454, whole | Two Ø18 holes at s ±32, w −260 and one Ø18.4 at s 0, w −205, from t 215.5 to the ports | Nothing else changes |

**Paint:** as LG-451 and LG-452. New inner faces `K.Frame`, machined lands `K.Steel`.

## Run 2, `fire`: what burns

| LG- | Part | Copies | Triangles | Finish | Contact faces | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 602 | Rod guide | 1 | 2,500 | Frame | Spigot r 44; flange face w −110; bore r 40; six holes at r 83 | Turned tube with two steps on a flange with scallops between the bolts. The spring needs r 59 to 73 from w −98 up: nothing of the guide there |
| 603 | Guide bush | 2 | 600 | Bronze | r 39.9 outside, 24.1 inside | Oil groove inside, lead-in outside |
| 604 | Injector ring | 1 | 5,000 | Steel | w −110; eighteen M20 threads at r 235; groove r 255.5 to 281 for the bricks; twelve Ø10.6 at r 186 | Turned ring: a raised collar round each injector, scallops between. Two Ø5 drillings lead from the channels (r 222 and 249 at its front) into every injector hole |
| 605 | Inner wall | 1 | 2,500 | Copper | Bore r 197, w −78 to 56; flange w −84 to −78 | Outside: long cooling flutes 3 deep, plain at both ends. A lead-in of 3 at the top of the bore for the plug's rings |
| 606 | Injector | 18 | 450 | Bronze | Thread r 10, seat w −84 | Hexagon, a turned waist, a swirl mouth with six slots |
| 620 | Plug spring | 1 | 1,800 | Yellow | Wire Ø14 on r 66, w −98 to 82 | One smooth coil, both ends ground flat |
| 621 | Plug | 1 | 5,000 | Dark | Skirt r 190; two ring grooves w 23.8 to 32.2 and 37.8 to 46.2, r 186.5; face w 101; hub seat w 72; nut seat w 88; eight M24 at r 99 | Piston: a cup with eight ribs from hub to skirt, tying in the bolt bosses |
| 622 | Plug ring | 2 | 500 | Rubber | r 186.7 to 196.7, 8 wide | A stepped split, like a piston ring |
| 623 | Plug face | 1 | 4,000 | Frame, raised ring Steel | Cone r 190 at w 101 to r 172 at w 119 is the shut-off: smooth. Raised ring r 150 to 172 to w 129 and all of w 119 as on LG-451 | Back: shallow webs between the eight bosses |
| 624 | Nose cap | 1 | 900 | Steel | Stub r 40, 7 long | The accepted dome, r 46 to w 134.5; a hollow for the nut |
| 625 | Carbon brick | 12 | 500 | Dark, matt | r 256 to 280, 29.8°, w −84 to 62; hoop groove w −12 to −6 | Pressed carbon: tongue and groove 4 deep along the sides, a chequer of shallow fields on the fire side |
| 626 | Hoop | 1 | 500 | Steel | r 277.3 to 283 | A split with a hook |
| 627 | Throat ring | 1 | 3,000 | Dark, matt | Seat on the bricks w 62; shoulder w 95.8; nose r 197.6; sharpest place r 188.6 at w 103 | Smooth swept throat on the fire side; back with pockets between twelve pads over the bricks |
| 631 | Belt wire | 1 | 300 | Yellow | Ø3, r 310.3 to 313.3 at rest | A gap of 12, so it can close into its groove |
| 645 | Joint ring | 1 | 500 | Copper | r 198.5 to 205.5, 6 thick | One crush groove outside |

## Run 3, `head`: what moves

| LG- | Part | Copies | Triangles | Finish | Contact faces | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 607 | Throttle rod | 1 | 2,000 | Chrome, fork Steel | r 24, w −185 to 72; thread r 18; fork slot 17 wide, pin Ø12 at w −207; ring groove r 20.6, w −194.8 to −192.9 | Ground rod; the fork forged and rounded round its pin |
| 608 | Yoke | 1 | 1,500 | Steel | Bore r 22.5; two M10 at s ±32, t 96; 8 thick | Forged Y: a rib along each arm on the crank's side, 3 high, clear of the valves (3 mm when open) |
| 609 | Crank stand | 2 | 2,000 | Frame | Feet w −173; half seats r 21 and 17; holes, one for the stop dowel | Cast bridge: windows, ribs from the seat to both feet |
| 610, 614 | Connecting rod, cap | 1 each | 1,500, 700 | Steel | Pin Ø12; half bore r 9; joint; two screw seats | Forged I-section, as in a car engine |
| 611 | Connecting rod pin | 1 | 250 | Chrome | Ø12, 42 long | Two ring grooves, drilled hollow |
| 612 | Crankshaft | 1 | 2,500 | Steel, journals Chrome | Journals r 10; pin r 9, 12 off centre; flat for the motor | Webs with a counterweight's shape inside r 22 |
| 613 | Bearing cap | 2 | 600 | Frame | Half seats; joint w −266; screw seats w −280 | Arched cap with a rib |
| 615 | Hand knob | 1 | 900 | Yellow | r 30, bore r 10; curved slot in its back, 5.5 deep, as in `engine.py` | Scalloped rim, an arrow cut 1.5 deep |
| 616 | Metering valve | 2 | 2,500 | Frame, faces Steel | Foot w −173; mouth Ø26.4 at t 150; needle bore; two screws right through | Cast body on a hollow leg: the flow's path shows as a rounded swelling |
| 617 | Needle sleeve | 2 | 200 | Dark | r 8, 5.05 inside | Two fine grooves |
| 618 | Needle | 2 | 500 | Bronze | Stem r 5; cone; M10 | Tapered flutes below the cone, a screwdriver slot |
| 619 | Valve plug | 2 | 350 | Steel | Thread r 15 | Hexagon with a washer face |
| 630 | Throttle motor | 1 | 2,000 | MotorGreen | Face t −37; bore r 10 with a flat; two holes and one for the dowel | Sealed gear motor: fins round the can, a terminal lid |
| 632 | Igniter | 2 | 700 | Ivory, hexagon Steel | Thread r 8; nose r 5 | Ribbed ceramic, a hooked spark tip |
| 633 | Igniter box | 1 | 900 | MotorGreen | Foot w −173; two holes | Moulded box: cooling ribs, four plug collars where the loom ends |
| 634, 641 | Contact post, plug | 1 each | 400, 500 | Ivory | Socket r 4.2; plug r 9 and r 4 | Moulded connector; three rings along the plug |
| 635 | Loom | 1 | 3,000 | Ochre, plugs Dark | Five ends as in `engine.py` | Smooth cables along the drawn line, sleeves at the plugs, three ties |
| 638 | Cover post | 6 | 350 | Steel | w −300 and −173; threads r 8 | Hexagon with a turned waist |
| 640 | Feed pipe | 2 | 500 | Copper | Flange r 17, 7.9 thick, a seal groove in its face; r 13; seal groove | Turned pipe with a bead before the groove |
