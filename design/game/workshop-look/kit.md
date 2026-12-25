# The workshop kit

One set of assets for the whole hall, in the approved look. Every asset replaces something, and what it replaces goes in the same slice.

**First version, 2026-12-25.** Written from the reviews of the code (V2a lettering, V2b storage, V2c consoles, V2d hall and gantry). Nobody has yet judged a picture of the running game, and the paintings aren't in. "After" figures are estimates.

Light, floor, wall colours, fog, colour mapping and shadows belong to packet V4a. The PV shelf and the stray pieces belong to V4p. This kit assumes both.

## Rules

1. **One paint.** Every model uses the rig kit's palette names and is drawn with `rig_finish.gdshader` through `rig_kit.gd`: one surface, one shared material. Yellow only on what moves or warns.
2. **One slate: `#5D6A78`,** measured from the approved swatch in t1-style. It replaces the kit's `#58666B`, which is greener, and the platforms' `#586A80`, which is bluer. The palette is in one place, `platform_kit.gd` `ROLES.frame`; only the two platforms and the orientation room carry their own. Check it on screen together with V4a's colour mapping. The other paints stay as they are.
3. **One mesh a kind, repeated,** for each aisle or each moving part of the gantry. Nothing is built box by box.
4. **The dress never moves the works.** Solids, controls, reach and routes stay. Models stay inside today's solids or in free room the row names. Layout limits don't go up.
5. **Everything stands on something.** Column: base plate, gussets, four proud anchors. Beam: end plate and bolts. Sign: screws or a bracket.
6. **Lettering is on a thing:** card, plate, enamel sign or stencil.
7. **Words sit by their capitals.** The middle of the capitals goes on the middle of the plate, never the top of the text box. Capitals are 0.69 of the type size in both Sairas and 0.75 in B612. One line centred in its box is right to within 0.02 of the type size in all three. On two lines, leave equal room above the first line's capitals and below the last baseline.
8. **Approved words stay:** aisle headers, CHEST, BACKPACK, Foot kit, LEG CART, FOOT CRADLE.

## Lettering

| Asset | Size, m | Where and how many | Replaces | Triangles | Made by |
| --- | --- | --- | --- | --- | --- |
| Typefaces ([files](../../../game/workshop/assets/fonts/)) | – | Saira Stencil One: stencils. Saira Condensed: plates, signs, cards. B612: screens and manual; it alone has arrows, tick and warning sign | Godot's Open Sans everywhere | – | Files unmodified, with licences |
| Screen theme | 4 sizes, 2 weights, near-solid deep slate | HUD, manual, menus | At least 12 sizes, see-through navy, mint | – | Integration |
| Drawn icons: tick, warning, arrows, chevrons, refresh | – | HUD, manual | Characters from fallback fonts | – | Script |
| Label card: picture and number, a name on the wide ones | 0.114, 0.20, 0.30 wide | 426 stocked places today, about 1,390 more later | 875 loose labels, 436 picture sprites | 2 | Script: one image sheet an aisle |
| Aisle sign, folded edge, 4 screws | 1.6 × 0.45 | 10 aisles, FASTENERS | Flat boards in five aisle colours | 180 | Script |
| Engraved plate, 2 screws | 0.30, 0.60, 0.90 wide | About 30: machines, crane rack uprights, bays on their own steel | 23 `sign_panel` boards, 9 rack boards in the air, 8 bay signs on sticks | 60 | Script |
| Stencil, lit, worn | up to 2.0 | 1 and 2 on the walls, gantry levels, aisle numbers on end panels, LEG CART, FOOT CRADLE | Unlit wall lettering, 02 GANTRY twice | 2 | Script |
| Floor paint: border, hazard band, arrow | 0.10 lines | Seven bays, platform parking, crane landing | Corner ticks, 30 mm slabs with words | 2 | Script |

**Words dropped:** SERVICE CRANE and its live board, CORE GUIDE, PLATFORM PARKING, FRONT ↑, UP, DOWN, CALL, both lifts' floating heights. None is on the approved list.

## Storage

One opening everywhere: 0.15 to 1.95 m above the floor. Rows of 150, 225, 300 and 450 divide its 1.80 m exactly, so lines run straight along an aisle. Slate only; an aisle is known by its number. The [parts trolley](../../../models/parts-trolley/output/sheet.jpg) is the standard for folds, slots and arms. Columns are 0.80 wide. "Later" is today's plus the [storage plan](../workshop-upper-body/plan.md).

| Asset | Size, m | Today → later | Replaces | Triangles | Made by |
| --- | --- | --- | --- | --- | --- |
| Slotted upright, base plate, bolts | 0.06 × 2.10 × 0.60 | about 170 → 330 | Sheet sides | 420 | Astra |
| Bay shell: plinth, back, top cap | 0.80 | 164 bays → about 320 | `_unit` boxes | 90 | Astra |
| End panel, folded edge | 0.60, 1.20 | rows' ends | Flat ends | 60 | Astra |
| Cabinet body with runners | 0.80 × 1.80 | 37 → about 72 | Nothing behind `c` and `d` fronts | 160 | Astra |
| Drawer front, pull, card holder: 450 × 1 (`d`), 300 × 2 (`c`), 225 × 3 and × 2 (`m`), 150 × 5 (`h`) | rows by count across | `d` 19, `c` 12 → 14, `m` 6 → 30, `h` 0 → 9 cabinets, and the bank | Cream boxes, 40 mm slits | 140 to 220 | Astra |
| Shelf deck, folded lip, mat, card holder | 0.80, 1.60 × 0.56 | 111 bays → about 150 | Bare boards | 180 | Astra |
| Upright divider, rubber edge (`f g v w`) | 0.48, 0.82, 1.70 high | 0 → 36 bays | New | 60 | Astra |
| Retaining bar for tall and panel bays (`t T P`) | 0.40, 0.80, 1.60 | 14 → 45 | Parts standing loose | 80 | Astra |
| Long arm (`r R`) | 0.56 deep | 0 → 8 racks | PV-540, 541, 550, 551 through their shelves | 160 | The trolley's arm |
| Saddle, two sizes | 60 and 200 mm bars | about 46 parts on edge or end | Nothing holds them | 90 | Astra |
| Low stand: posts, beam, pads | 0.6 to 2.4 wide | Head, pauldrons, thigh plates, chest, core, backpack, foot | Bare posts, five kinds | 380 | Astra |
| Waiting rack | as today | 1 | 44 boxes, 23 yellow pads | from the rows above | Script |

- **`d` goes from three rows to four,** so each of its 19 cabinets gains an empty drawer. Drawer places move by up to 0.2 m: Integration reruns the aim tests.
- **The 23 parts too big for their shelves** move to long arms, panel bays and tall bays in the same slice.
- **The 158 placeholder pictures** become renders of the parts' models. A card with no picture yet shows its number large, never a tile.
- **Empty places** get the same front with an empty card holder, or a bay with its back.
- **Aiming, outline and glow** need one node for each drawer, and a repeated mesh has none. So each place keeps its node, its solid and the shared mesh as the outline's source. Integration proves one glowing drawer before the rest follow.

## Crane and controls

| Asset | Where | Replaces | Triangles | Made by |
| --- | --- | --- | --- | --- |
| **Boarding point,** at most 1.2 × 1.2, turned to the rigs, aim point near 1.15 m | (7.8, 22.8) | Three plain boxes and two boards | about 3,000 | Astra. The user picks from the painting; I recommend B, the cabinet with a working model of the crane: it shows what the press belongs to, and the gantry's stations already work that way |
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
| Deck edge beam, yellow nosing, toe board | up to 316 m round 32 decks | Bare 0.2 m slabs | 60 a metre | Astra |
| Grating top and ribs below | 156 m² | Shader lines | 40 a m² | Script |
| Round rail with mid rail and clamps | 44 runs, 169 m | 80 mm square bars, 41 runs with one bar | 45 a metre | `platform_kit.gd` `rail_run` |
| Hinge knuckle with pin | 8 | Boxes | 500 | Astra |
| Bracing for the four 20 m posts | 4 | Posts 1:85 to 1:101, our rule is 1:25 | 400 a tier | Script |
| Lift mast: rack, guide, cable chain | 2 | Flat bars | 1,800 | Astra |
| Cable run with clips, junction box, lamp | about 120 m | Nothing there | 30 a metre | Script |

## Hall

All by script: 22 wall bays (panels, frame column, plinth), 6 trusses with gussets, 30 roof lamps, the hangar door with ribs. They replace 287 bare boxes. Benches: repaint now, and bring 22,448 triangles each under 6,000; judge the shape from pictures.

## Cost

| | Today | After, storage plan included |
| --- | --- | --- |
| Draw calls, furniture and lettering | about 3,120 of the hall's 3,440 (V2b) | about 130 |
| Draw calls, parts on open shelves | 320 | up to 960. Beyond 20 m an aisle's parts are joined into one mesh, about 350 in view |
| Meshes, gantry, lifts, ropes | 433 (V2d) | about 110 |
| Triangles | – | Storage 0.6 million, 0.1 in one aisle; gantry 60,000; hall and crane 45,000 |

Each slice measures its own before it merges, and may not lower the frame rate of the views it changes.

## Order

Each slice removes what it replaces and leaves the hall playable. Pictures before and after come from [cameras.json](cameras.json).

| Slice | What | Why here | Models |
| --- | --- | --- | --- |
| 0 | V4a light and floor, V4p strays | Running | none |
| 1 | **Lettering:** typefaces, screen theme, plates, signs, stencils. Every board in the air goes | Named first by the user, in every view, no Astra | Script |
| 2 | **Storage:** aisle 2 first, then the rest, with cards | Largest surface at arm's length; new part numbers wait for it | Astra S1: upright, shell, body, fronts, deck, end panel. S2: divider, bar, saddle, low stand |
| 3 | **Crane and controls:** boarding point first, then lift keys, girder, trolley | Needs the user's pick | Astra C1, C2 |
| 4 | **Gantry:** rails and deck edges, then feet, braces, joints, masts | Tallest thing in the hall | Astra G1 |
| 5 | **Stands and benches** | After V4p has moved the pieces | from S2 |
| 6 | **Hall:** wall bays, trusses, columns, door, cable runs | V4a's paint carries it until then | Script |

W5, the leg engines' shelves, can follow slice 2 on the new furniture.

**Who.** Workshop: models, layout data, label sheets. Integration: `part_storage.gd`, `primitives.gd`, `gantry_dressing.gd`, `hangar_dressing.gd`, `service_crane.gd`, the screen files, and the tests the reviews name.
