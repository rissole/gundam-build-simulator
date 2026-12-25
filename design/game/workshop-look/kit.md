# The workshop kit

One set of assets for the whole hall, in the approved look. Every asset replaces something, and what it replaces goes in the same slice.

**Second version, 2026-12-25:** corrected from the first review of the running game's pictures and from the paintings, with storage sized and checked as block-outs. Numbers marked **m** are measured; every other "after" figure is an estimate.

Light, floor, wall colours, colour mapping and shadows belong to packet V4a. The PV shelf and the stray pieces belong to V4p. The plain grey stand-in parts (waist bearing, pauldrons, head, yaw parts) get the robot's own finish and broken edges from Integration, V4g; this kit gives them the stand that cradles them. It assumes all three.

## Rules

1. **One paint.** Every model uses the rig kit's palette names and is drawn with `rig_finish.gdshader` through `rig_kit.gd`: one surface, one shared material. Yellow only on what moves or warns.
2. **One slate: `#5D6A78`,** measured from the approved swatch in t1-style. It replaces the kit's `#58666B`, which is greener, and the platforms' `#586A80`, which is bluer. The palette is in one place, `platform_kit.gd` `ROLES.frame`; only the two platforms and the orientation room carry their own. Check it on screen together with V4a's colour mapping. The other paints stay as they are.
3. **One mesh a kind, repeated,** for each aisle or each moving part of the gantry. Nothing is built box by box.
4. **The dress never moves the works.** Solids, controls, reach and routes stay. Models stay inside today's solids or in free room the row names. Layout limits don't go up.
5. **Everything stands on something.** Column: base plate, gussets, four proud anchors. Beam: end plate and bolts. Sign: screws or a bracket.
6. **Lettering is on a thing:** card, plate, enamel sign or stencil.
7. **Words sit by their capitals.** The middle of the capitals goes on the middle of the plate, never the top of the text box. Capitals are 0.69 of the type size in both Sairas and 0.75 in B612. One line centred in its box is right to within 0.02 of the type size in all three. On two lines, leave equal room above the first line's capitals and below the last baseline.
8. **Approved words stay:** aisle headers, CHEST, BACKPACK, Foot kit, LEG CART, FOOT CRADLE.
9. **An empty stand goes.** A low stand is one piece of furniture, never loose posts, and one node with its solids. Once its part is fitted for good, it isn't there the next time a stage is loaded. Today about 25 bare posts are left standing round the finished robot.
10. **Good already, keep:** the orientation room's light, leg rig, foot rig, mobile platform, workbenches, real part pictures, coloured aisle lines, tall windows.

## Lettering

| Asset | Size, m | Where and how many | Replaces | Triangles | Made by |
| --- | --- | --- | --- | --- | --- |
| Typefaces ([files](fonts/)) | – | Saira Stencil One: stencils. Saira Condensed: plates, signs, cards. B612: screens and manual; it alone has arrows, tick and warning sign | Godot's Open Sans everywhere | – | Files unmodified, with licences |
| Screen theme | 4 sizes, 2 weights, near-solid deep slate | HUD, manual, menus | At least 12 sizes, see-through navy, mint | – | Integration |
| Drawn icons: tick, warning, arrows, chevrons, refresh | – | HUD, manual | Characters from fallback fonts | – | Script |
| Label card: 2 : 1 with picture, number and name below, 0.30, 0.20 or 0.16 wide; 3 : 1 with picture and number, 0.12 to 0.084 wide | as listed | 426 stocked places today, about 1,390 more later | 875 loose labels, 436 picture sprites | 2 | Script: one image sheet an aisle |
| Aisle sign, folded edge, 4 screws | 1.6 × 0.45 | 10 aisles, FASTENERS | Flat boards in five aisle colours | 180 | Script |
| Engraved plate, 2 screws | 0.30, 0.60, 0.90 wide | About 30: machines, crane rack uprights, bays on their own steel | 23 `sign_panel` boards, 9 rack boards in the air, 8 bay signs on sticks | 60 | Script |
| Stencil, lit, worn | up to 2.0 | 1 and 2 on the walls, gantry levels, aisle numbers on end panels, LEG CART, FOOT CRADLE | Unlit wall lettering, 02 GANTRY twice | 2 | Script |
| Aisle line, 0.12 wide | as today | 10, in the middle of each aisle | Stays: five colours tell the aisles apart from afar. Two change, since they look like the cues for "take this" and "done": foot from orange to deep slate `#39464B`, legs and drives from green to petrol `#3F8A94`. Hip blue, core red and head violet stay | – | Integration |
| Floor paint: border, hazard band, arrow | 0.10 lines | Seven bays, platform parking, crane landing | Corner ticks, 30 mm slabs with words | 2 | Script |

**Words dropped:** SERVICE CRANE and its live board, CORE GUIDE, PLATFORM PARKING, FRONT ↑, UP, DOWN, CALL, both lifts' floating heights. None is on the approved list.

## Storage

Sizes and check: [workshop.py](../../../models/workshop/workshop.py); block-outs: [rough.py](../../../models/workshop/rough.py); model runs: [model-briefs](model-briefs/README.md). They leave every clear size the [storage plan](../workshop-upper-body/plan.md) counts on, but for long-arm racks: 545 deep, not 560; the deepest part planned there is 543.

- **One opening everywhere,** 0.15 to 1.95 m above the floor. Rows of 150, 225, 300 and 450 and shelves every 450, 600 or 900 divide its 1.80 m, so lines run straight along an aisle. A shelf is 60 thick, so shelves lie at 0.21, 0.81 and 1.41 where they were at 0.40, 0.93 and 1.46, and the long ones at 0.21 and 1.11, not 0.35 and 1.15.
- **Posts are 50 wide and only 15 deep,** in front of an 8 mm wall. A bay keeps 0.79 clear behind them and 0.75 between them. Two planned strips, CH-139 and CH-330, go in at a slant.
- **Slate only.** The [parts trolley](../../../models/parts-trolley/output/sheet.jpg) is the standard. "Later" is today's plus the storage plan.

| Asset | Size, m | Today → later | Replaces | Triangles, block-out **m** / most | Run |
| --- | --- | --- | --- | --- | --- |
| Upright: post, wall between two bays, foot | 0.09 × 1.95 × 0.59 | about 170 → 330 | Sheet sides | 476 / 700 | S1 |
| Bay shell: plinth, back, cap | 0.80 × 2.10 × 0.60 | 164 bays → about 320 | `_unit` boxes | 104 / 180 | S1 |
| End panel | 0.585 wide; a 1.20 end takes two, each with its own aisle's number | rows' ends | Flat ends | 164 / 220 | S1 |
| Cabinet frame behind the fronts, four kinds. No runners: drawers don't open, but the room is there | 0.79 × 1.80 | 37 → about 72 | Nothing behind `c` and `d` fronts | 84 to 228 / 280 | S1 |
| Drawer front, pull, card holder: 450 × 1 (`d`), 300 × 2 (`c`), 225 × 3 and × 2 (`m`), 150 × 5 (`h`), three for the bank | rows by count across, 6 mm gaps | `d` 19, `c` 12 → 14, `m` 6 → 30, `h` 0 → 9 cabinets, and the bank | Cream boxes, 40 mm slits | 188 / 220 to 300 | S1 |
| Shelf: folded lip, mat, hooks | 0.40, 0.80, 1.60, 2.40 × 0.58 | 111 bays → about 150 | Bare boards | 164 to 224 / 350 | S1 |
| Card holder for a shelf's lip | three sizes | one a part number on shelves | Boards on the lip | 60 / 90 | S1 |
| Upright divider, rubber edge (`f g v w`) | 0.48, 0.80, 1.66 high | 0 → 36 bays | New | 80 to 116 / 180 | S2 |
| Retaining bar for tall and panel bays (`t T P`) | 0.35, 0.75, 1.55 | 14 → 45 | Parts standing loose | 56 / 140 | S2 |
| Long arm and its strip (`r R`) | 0.545 deep | 0 → 8 racks | PV-540, 541, 550, 551 through their shelves | 96 / 260, 344 / 460 | S2 |
| Saddle, two sizes | 60 and 200 mm bars | about 46 parts on edge or end | Nothing holds them | 100 / 160 | S2 |
| Low stand from pieces: foot, post and beam that stretch, end plate, flat head, head with a stop | any height and width; posts 0.12 | Waist bearing, pauldrons, head, thigh plates, chest, core, backpack, arm, foot | Bare posts, yellow blocks | about 3,500 for four posts and two beams | S2 |
| Strip light under each shelf, painted light, no lamp | 0.60 long | shelves over 0.8 m up | Black shelf backs | 12 | Script |
| Waiting rack | as today | 1 | 44 boxes, 23 yellow pads | from the rows above | Script; its bays are 1.72, not 1.60, so its shelves are cut to fit |

- **`d` goes from three rows to four,** so each of its 19 cabinets gains an empty drawer. Drawer places move by up to 0.2 m: Integration reruns the aim tests.
- **The 23 parts too big for their shelves** move to long arms, panel bays and tall bays in the same slice.
- **The 158 placeholder pictures** become renders of the parts' models. A card with no picture yet shows its number large, never a tile.
- **Empty places** get the same front with an empty card holder, or a bay with its back.
- **Aiming, outline and glow** need one node for each drawer, and a repeated mesh has none. So each place keeps its node and its solid. **Decision for Integration:** outline and glow trace a plain box of the front's size, 25 thick, not the model: with pull and card holder in it a small front would be all outline. Integration proves one glowing drawer before the rest follow.
- **"Needed soon" lamps** hide the tops of the numbers today. They go beside the pull, never on the card.

## Crane and controls

| Asset | Where | Replaces | Triangles | Made by |
| --- | --- | --- | --- | --- |
| **Boarding point,** at most 1.2 × 1.2, turned to the rigs, aim point near 1.15 m | (7.8, 22.8) | Three plain boxes and two boards | about 3,000 | Astra. The user picks from the painting. Recommended: B, the cabinet with a working model of the crane: it shows what the press belongs to, and the gantry's stations already work that way |
| Landing spot 2.9 × 2.4 and floor duct to the gantry's foot | (9.40, 20.72), 34 of 44 trips; (8.42, 20.10), the other 10 | Nothing links console and crane | 300 | Script |
| Girder 37.8 m with end trucks; trolley with drum; hook block, spreader, magnets | Today's places; about 0.5 m is free above the bridge | Single boxes, square cables | 7,500 | Astra |
| Columns with feet, brackets, runway beams | 8 and 2 | Boxes on plain blocks | 900 a column | Script |
| `palm_button`, `lift_buttons` | 6 lift landings, 2 cars, mobile platform | 11 flat printed keys | in the kit | Kit |
| Rope post: davit, hook, reel | 12 stations | Tan cubes | 900 | Astra |
| Kit post, control and fixed plate | Heavy module panel | Slab post, floating sign | in the kit | Kit |
| `toggle_clamp` | 4 gantry hold-down hooks; approved, never built | 44-triangle handles | in the kit | Kit |
| Bench stand with hand wheel and dial | 10 stands | 20 bare discs, 40 blue strips | 1,200 | Astra |
| – | Core guide panel: 3 keys, 1 sign | Used by no page. Removed once its undo messages no longer name "Press Back" | – | – |

**Dress only, same presses:** lifts, leg, foot and hip rigs, gantry mushroom buttons. **Wait for their own redesign:** backpack hinge, arm rig clamps, pauldron brackets, hip lock pins.

## Gantry

Deck heights, leaves and way of working stay.

| Asset | Count | Replaces | Triangles | Made by |
| --- | --- | --- | --- | --- |
| Column foot: plate, gussets, proud anchors | 2 large, 4 small | Anchors in pockets; tall posts with no plate | 900 | Astra |
| Knee brace, one flanged plate | 2 | 8 stacked boxes | 300 | Astra |
| End plate with bolts, two sizes | about 60 joints | Nothing there | 200 | Astra |
| Deck edge beam, yellow nosing, toe board | up to 316 m round 32 decks | Bare 0.2 m slabs | 60 a metre | Script: one section, inside the slab's own outline, since leaves pass with 20 mm |
| Grating top and ribs below | 156 m² | Shader lines | 40 a m² | Script |
| Round rail with mid rail and clamps | 44 runs, 169 m | 80 mm square bars, 41 runs with one bar | 45 a metre | `platform_kit.gd` `rail_run` |
| Hinge knuckle with pin | 8 | Boxes | 500 | Astra |
| Bracing for the four 20 m posts | 4 | Posts 1:85 to 1:101, our rule is 1:25 | 400 a tier | Script |
| Lift mast: rack, guide, cable chain | 2 | Flat bars | 1,800 | Astra |
| Cable run with clips, junction box, lamp | about 120 m | Nothing there | 30 a metre | Script |

## Hall

All by script: 22 wall bays (panels, frame column, plinth), 6 trusses with gussets, 30 roof lamps, the hangar door with ribs. They replace 287 bare boxes. **Benches: repaint only.** They are among the best objects in the hall. Their 22,448 triangles each are a matter of cost, for later.

## Cost

| | Today | After, storage plan included |
| --- | --- | --- |
| Draw calls, furniture and lettering | about 3,120 of the hall's 3,440 (V2b) | about 130 |
| Draw calls, parts on open shelves | 320 | up to 960. Beyond 20 m an aisle's parts are joined into one mesh, about 350 in view |
| Meshes, gantry, lifts, ropes | 433 (V2d) | about 110 |
| Triangles | – | Storage 0.6 million as block-outs, 0.9 at the runs' limits, 0.1 to 0.15 in one aisle; gantry 60,000; hall and crane 45,000 |

Each slice measures its own before it merges, and may not lower the frame rate of the views it changes.

## Order

Each slice removes what it replaces and leaves the hall playable. Pictures before and after come from [cameras.json](cameras.json).

| Slice | What | Why here | Models |
| --- | --- | --- | --- |
| 0 | V4a light and floor, V4p strays, V4g finish on the grey stand-in parts | Running | none |
| 1 | **Lettering:** typefaces, screen theme, plates, signs, stencils. Every board in the air goes | Named first by the user, in every view | Script |
| 2 | **Crane boarding point,** landing spot and duct; **storage in aisle 2** beside it | One model, and the user calls today's a joke. Aisle 2 proves the glowing drawer | Astra C1, after the user's pick; S1 |
| 3 | **Gantry rails and deck edges** | Thin rails and bare slabs are the worst of it, and `rail_run` exists | Script |
| 4 | **The rest of the storage,** cards, bank, waiting rack | Largest surface at arm's length; new part numbers wait for it | S1, S2 |
| 5 | **Low stands** | The grey parts stand on bare posts at the spawn point | S2 |
| 6 | **Controls and crane:** lift keys, rope posts, bench stands, girder, trolley, hook block | | Astra C2 |
| 7 | **Gantry:** feet, braces, joints, hinges, masts | Tallest thing in the hall | Astra G1 |
| 8 | **Hall:** wall bays, trusses, columns, door, cable runs | V4a's paint carries it until then | Script |

What each slice's pictures must show before it merges: [V0-look.md](../handoff/swarm/V0-look.md).

W5, the leg engines' shelves, can follow slice 2 on the new furniture.

**Who.** Workshop: models, layout data, label sheets. Integration: `part_storage.gd`, `primitives.gd`, `gantry_dressing.gd`, `hangar_dressing.gd`, `service_crane.gd`, the screen files, and the tests the reviews name.
