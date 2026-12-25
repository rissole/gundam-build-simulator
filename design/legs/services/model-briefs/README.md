# Leg service models: three Astra runs

**On hold** until Modelling has pointed its `Run` tool (`models/chest/src/`, on `swarm/M3`) at `design/legs/services/`, whose kit is the same. With that, a run starts from the exact solids and holes and only gives them form. A run reads this page and its own table, nothing else.

You are shaping the hydraulic, fuel and electric parts of a robot's leg, which a player builds in a browser game **from single pieces**: picks each up, turns it, fits it. Sizes, holes and places are fixed. Turn the plain solids into believable castings, turned parts and hoses.

## Every run

- **Axes,** millimetres: X to the leg's inner side, Y to the front, Z up, as in the accepted models. The loop has its own: z along it, zero at the block. Origins on the piece's own middle.
- **Exact:** walls of holes, seats, threads and every contact face in the table, within 0.5 mm. Break their outer edges by at most 1 mm.
- **The outside is accepted.** Where the table says "cut from", copy the finished mesh, cut it, close it, and shape only the new inner faces: no outside vertex moves more than 0.3 mm, finish and wear stay.
- **Yours:** everything else. Cut in as deep as the part stays strong; stand out only where the unit's script still ends with ALL CLEAR.
- **Every side:** the back of a part is seen when it is picked up. Free faces wider than 40 mm need form with a reason: a pocket between ribs, a raised machined pad round a hole, a step.
- **Small parts stay cheap.** A leg has several hundred. Round parts 24 sides from 20 mm, 16 below, 12 under 8 mm; springs 8 steps a turn, wire of 6 sides; threads as a plain cylinder with two fine grooves and a lead-in. Edges 3 to 5 mm on castings, 0.5 to 1 on small parts.
- **Look:** `design/legs/services/services-cutaway.jpg`, and the collections `block`, `channel` and `crossover` of `models/leg-3d03/thigh-services.blend`. Materials `K.*` from `models/kit/kit.blend`, `finish(mesh)` from `models/kit/src/finish.py`, `skin()` from `services_build.py`.
- **No** added bolts, rivets, text or empty holes. Shared screws, washers, set screws, plugs, rings, seals and balls (H-, W-, G-, R-, OR-, B-) are made without Astra: leave their holes.
- One script a run, `models/leg-3d03/src/services_RUN.py`; it writes `models/leg-3d03/services-RUN.blend` and `output/services-RUN.glb` and never saves over another file. At most two rounds of render, compare, fix. Blender in the foreground, `yield_time_ms` 600000, no polling. Checkpoint of 15 lines each round. Don't commit. End with at most 10 lines: files, checks, triangles, deviations.
- **Checks:** the tool's own (contacts, way in, bare flats, volume), then the finished pieces put together against the accepted mesh, inside and out.

Order: any. `flex` uses `block`'s LG-710, 711 and 712.

## Run 1, `block`: the service block

| LG- | Part | Copies | Triangles | Finish | Contact faces | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 701 | Backbone | 1 | 2,200 | Frame | Front Y 532; two slots Y 525, 6 wide; 16 ways Ø6 with ring grooves; 8 plug holes Ø10 in the top and bottom edge; 8 threads Ø8 | Cut from LG-250-L, Y 490 to 532. Front: a machined land, 0.5 proud, round the holes; between lands shallow pockets, 6 deep, clear of the ways at X -132, -116, -44, -28 |
| 702 | Shut-off module | 1 | 1,600 | Frame | Back Y 532; bore Ø26 right through along X at Y 606, Z 8144; eight ways; two screw holes; click hole; cable slot | Cut from LG-250-L, Z 8118 to 8170. Its bore ends open flush in both sides |
| 703 | Shut-off slide | 1 | 1,200 | Chrome, ends Steel | Ø26; four grooves Ø17, 6.4 wide; two click grooves; two seal grooves; two slots 17.2 long | Ground spool: crisp lands, soft-edged slots. One end face has a single fine ring, the other two: which way it stands |
| 704 | Key plate | 2 | 200 | Steel | 6 thick; slot 22 wide, open to the back | Ground plate, two finger notches at the front edge |
| 705 | Dry-break module | 1 | 2,600 | Frame | Back Y 532; port Ø70 to Y 658; four valve holes; middle hole; thread Ø88 at Y 682; lug groove Y 676 to 682 | Cut from LG-250-L, Z 8176 to 8350. Port floor turned, a raised collar round each valve |
| 706 | Port ring | 1 | 900 | Steel | r 35 to 44, 8 thick; three slots 32° wide, centred at 90, 210, 330° | Bayonet ring as on a fire hose: lead-ins at the slots |
| 707 | Port lead | 1 | 1,800 | Contacts Ivory, cable Rubber | Contacts r 10 and r 9 to Y 662, five holes; ring groove; cable r 10 along the accepted run | Potted contact set; the cable outside the block is cut from the accepted one |
| 708 | Outlet module | 1 | 1,900 | Frame | Back Y 532; four pipe seats underneath: thread r 14.6, cone, bore r 10.4; gland hole with undercut | Cut from LG-250-L, Z 8030 to 8112. Underside: a turned face round each seat |
| 709 | Cable gland | 1 | 400 | Steel | r 15 and r 11; bore r 10.15; two ears | Knurled ring, a rubber lip where the cable leaves |
| 710 | Valve poppet | 8 | 260 | Bronze | Nose r 3.6; cone; body r 6.4 with two flats; stem r 3.2 | Turned, the cone polished |
| 711 | Valve spring | 8 | 400 | Yellow | Ø12.4 outside, 20 long | One coil, ends ground flat |
| 712 | Valve seat | 8 | 260 | Steel | Thread r 9; hole r 4.3; slot for a coin | Turned ring |
| 713 | Union nut | 4 | 420 | Steel | Thread r 14.4; bore r 10.3 | Outside as on LG-250-L: round, hexagon, neck |
| 714 | Bite ring | 4 | 120 | Bronze | r 10.1 inside; cone r 14 to 11.2 | Two fine teeth inside |
| 715 | Triple socket | 1 | 1,100 | Steel | Three bores r 10.25 along the runs; ring grooves; three M5 holes | Cut from LG-250-L, whole; inner bores new |
| 716 | Pipe socket | 2 | 450 | Steel | As one of LG-715's, in its bend | The same |
| 717 to 720 | Pressure, return, fuel, oxidiser pipe | 1 each | 900 | Steel | r 10, bore r 7.5; upper end Z 8056; lower end 22 before the socket's mouth | Cut from LG-250-L's tubes, hollow, both ends broken 1 |
| 721 | Click spring | 1 | 350 | Yellow | Ø7.6 outside, 41 long | One coil |

## Run 2, `manifolds`

| LG- | Part | Copies | Triangles | Finish | Contact faces | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 750 | Manifold body | 1 | 2,600 | Frame | Back Y -360.5; two chambers r 20, r 24.1, r 27.2 on X 0 at Z 6940 and 6825; four port holes; two elbow holes at X ±136, Z 6800; bolt seats Y -380 | Cut from LG-500. The way of the oil shows as rounded swellings on the back, inside the outline |
| 751 | Port seat | 4 | 260 | Steel | Rim r 14, 5 thick; thread r 12.4; mouth r 11, 10 deep; hole r 5 | Six notches inside the mouth for the spanner |
| 752 | Relief cone | 1 | 220 | Bronze | Cone r 3 to 9; stem r 5 | Turned, four grooves along the guide |
| 753 | Relief spring | 1 | 300 | Yellow | Ø18.6 outside, 18 long | One coil, ends flat |
| 754 | Damper piston | 1 | 300 | Chrome | r 19.8; seal groove r 16.4 | A cup, r 12, 6 deep, towards the springs |
| 755 | Cup spring | 7 | 120 | Yellow | r 6 to 17.5, 2.3 thick | A real shallow cone, 1.2 high: set turn about, the stack must show mouths and backs |
| 756 | Manifold cap | 2 | 260 | Steel | Rim r 27, 4.4 thick; thread r 24; hexagon hole 31 across | Face as on LG-500 |
| 757 | Port elbow | 2 | 500 | Steel | Foot thread r 8, seal groove; mouth r 14 at X ±145, Y -395, Z 6800 | A small forged elbow. New outside: LG-500 has a ring floating there |
| 765 | Feed body | 1 | 2,400 | Frame | Foot Z 4460.5; two trap holes r 10.05; four port holes; turret seat Z 4580 with two ring grooves; two screw holes from below | Cut from LG-505 below Z 4580, its two caps taken off |
| 766 | Flame trap | 2 | 200 | Bronze, matt | r 8 outside, r 5 inside, 22.4 high | Fused grains: a rough skin by the material, not by geometry |
| 767 | Trap cap | 2 | 200 | Steel | r 12; thread r 10; hexagon 12 | As on LG-505 |
| 768 | Turret | 1 | 1,100 | Frame | Foot Z 4580; three round holes; hollow underneath | Cut from LG-505 above Z 4580 |
| 769 | Turret lead | 1 | 500 | Ivory, cable Rubber | Two sockets r 10.4 | Two contact sets, five holes each, on a short bent cable |
| 770 | Hose seat | 2 | 240 | Steel | Rim r 12.8, 4 thick; thread r 11.6; mouth r 9.5 | As LG-751, smaller |
