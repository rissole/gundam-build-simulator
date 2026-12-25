# Workshop reorganise plan

Status: **built on a branch, awaiting the user's approval of the before/after
plan** (2026-12-22). Step 1 (survey) and the guardrails are below; the result
is in [Reorganise (built)](#reorganise-built). It follows the
[organisation strategy](workshop-organisation-strategy.md) and its two user
decisions: one parts hall, and everything present from the start.

## Guardrails (built)

Built before anything moves (organisation strategy rules 4 and 5); the
[workshop README](../../game/workshop/README.md#equipment-controls) says how to
run them.

- **Zone check** (`tools/workshop_zones.py`, inside the blockout and hip
  generators and `test_workshop_layout`): zones, keep-clear aisles, the
  boarding strip by the console, crane corridors, flow rank, and gaps between
  units, from the generated data. Today's violations sit in its `KNOWN` list,
  which only shrinks.
- **Layout limits** (`tests/kit/layout_limits.gd`, in `workshop_smoke_test`):
  islands and narrow gaps in the running game, at or under
  `tests/layout_limits.json`. It shares the smoke test's fresh boot, so it
  costs no extra boot (the smoke case stays near 3 s).
- **Fixed bin slots:** `FOOT_KIT_SLOTS` and `HIP_KIT_SLOTS`, append-only.

**Measuring method.** The survey (raster, below) found 72–74 islands and 63–73
gaps; the strategy review (rectangle union) found 101–109 and 34–58. The
guardrail uses exact shape rectangles, no raster:
- obstacles are the plan bounds of every enabled collision shape of a body in
  the walk band (0.05–1.8 m), clipped to the hangar interior;
- islands join where shapes are under 0.05 m apart, and one body's shapes are
  always one island;
- a narrow gap is a pair of neighbouring islands, or an island and the wall,
  0.05–0.75 m apart. Neighbouring means no third island is nearer to both, so
  a row of six barrels counts five gaps, not fifteen.

Why this one: it is `foot_bay_audit`'s rule applied pairwise, it has no grid
resolution to argue about, the same code runs in Python and GDScript, and
every failure names both sides of the gap. The raster method merged things
within 0.1 m and dropped small loads, and the review counted every pair of
islands within 0.75 m, including pairs with a third island between them.

**Baseline (fresh boot, 2026-12-22): 103 islands, 58 narrow gaps.** By stage,
with the same method: `hip_frame` 103 / 57, `left_leg_build` 107 / 57,
`right_leg_build` 101 / 49, `complete` 115 / 50.

## Reorganise (built)

Zone grid (`tools/workshop_zones.py` `ZONES`, `AISLES`, `ANCHORS`; every
author places its equipment from a zone anchor):

| Zone | Holds |
|---|---|
| Parts hall (north wall, x −12.1…12.2) | six 2.85 m aisles in build order from the Foot Bay end: 1–2 foot, 3–4 hip, 5 limbs and torso, 6 head; the hardware bank between aisles 2 and 3 (W2, 2026-12-25). Aisles 1, 3 and 5 are deep (F6b and W2, 2026-12-25): the back wall opens and their shelving runs on 12.8 m, to z −21.65, under a 3.4 m roof, for leg drives (1) and the rest of the legs (5); aisle 3's new half has no planned parts and no sign yet. **Hardware bank:** a 1.2 × 0.45 m cabinet on the mouth of that divider, in place of the fasteners cap, with 4 large, 20 medium and 48 small drawers. Every fastener fetched for more than one section has its one home there (`HARDWARE` in `author_workshop_blockout.py`, append-only); a fastener one section fetches stays beside that section's parts. Its depth stops at the hall front's keep-clear walkway. Making another aisle deep is one entry in `DEEP_AISLES` (`author_workshop_blockout.py`; `test_workshop_layout.py` builds all six): neighbours share no wall, only the bins on that aisle's old end wall move, and its places stand as empty bays until a part's author lists it in `hall_bays`. The aisle signs hang at 3.4–3.9 m so the longest hand part (LG-512) passes under them upright; stock and shelving stay under 3.2 m. **Lamps:** the browser draws at most 32 spots a frame and 8 on a mesh, and the same again of all-round lamps, counted apart. The hall's roof beams take 26 spots, so each deep aisle has two all-round lamps: 6 in the hall today, 12 with all six deep |
| Staging (north-east) | arm cassette, right arm store, right foot store and pallet rest |
| Foot Bay | foot jig, cradle rack, kit table, Workbenches 1–4 (two closed pairs east of the jig) |
| Module stores (west of the Heavy Module Bay) | both pauldron stands, the five head stores in one line |
| Heavy Module Bay | hip rig, galleries, socket stands, heavy-part rack, cylinder jig with its cart and barrel rack |
| Limb Bay, leg parking | leg rig (unchanged) |
| Structural stock | leg member racks (unchanged) |
| Assembly stores (west of the Final Assembly Bay) | chest, core and backpack stores (unchanged place), thigh look-review display |
| Final Assembly Bay | gantry, lifts, bay towers (unchanged) |

Keep-clear walkways of at least 1 m: in front of the hall, in front of
staging, the west spine beside the Heavy Module Bay, the middle spine and the
walkway in front of the Final Assembly Bay. A 2 m square around the hangar
spawn (−6, 3.4) stays clear too.

**Moves.**
- The foot's frame-up kit (15 Foot Bay racks) and the hip rig's kit (the 26 m
  kit line) fold into the hall: each kit fills its aisles' run from the start
  and the hall's own stock from the end, so a family joining or leaving moves
  no other bin. The foot kit's large parts lie along their bays instead of
  sticking out into the aisle; the two 2.1 m rails and the 2.1 m sole plate
  overhang their 1.6 m bays' ends.
- Workbenches 1–4 into the Foot Bay; the bench builds' homes follow.
- Arm cassette, right arm store, right foot store and pallet rest into
  staging; the right foot's and empty pallet's platform hangs west of the
  beam.
- Head stores away from the hip rig; pauldron stands from the hall front.
- Cylinder jig, cart and barrel rack a walkway apart; mobile platform off the
  crane's boarding spot; table lever closed on the tailstock. The supports
  panel moved 5 cm toward the hip gallery, which closes the gap in the zone
  check's footprints, but the game still measures 0.08 m between them (its
  runtime collision differs): still a narrow gap.
- Crane platforms: from a head store west of the load; from the rig to the
  robot (backpack, head baseplate, top, crown) south of the rig, off the hip
  gallery's east deck.
- Signs: torso stores read CHEST and BACKPACK; hall headers renumbered
  (awaiting approval in the
  [playtest checklist](robot-workshop-playtest-checklist.md#workshop-reorganise--2026-12-22)).

**Not moved, and why.**
- Chest, core and backpack stores: the module stores beside the rig can't
  take them. The chest module is 5.98 m wide, 3.80 m deep and 4.32 m tall, the orientation
  balcony overhangs the zone's north-west corner (the stage sequence stalled
  lifting the chest under it), and the hangar spawn (−6, 3.4) stands in the
  zone. Their zone is now a stores zone, so no trip runs to a lower rank.
- Thigh look-review display: its removal condition ("when the thigh is
  integrated into the build") is not met; the armour is visual only.
- Workbench 1: the right foot's supplied heel pads and pitch actuator use
  its stands (`supplied_progress.gd`).

**Before → after** (fresh boot unless named; same methods as the survey and
the guardrails):

| Measure | Before | After |
|---|---|---|
| Islands / narrow gaps, fresh | 103 / 58 | 97 / 38 |
| `hip_frame` | 103 / 57 | 97 / 37 |
| `left_leg_build` | 107 / 57 | 101 / 38 |
| `right_leg_build` | 101 / 49 | 95 / 30 |
| `complete` | 115 / 50 | 110 / 36 |
| Zone check `KNOWN` | 54 | 6 (fixed structure and the empty pallet's return) |
| Crane ride clearance `KNOWN` | 11 | 2 (the arm pickups; the right shin is judged in its own stage) |
| Foot kit table → foot kit parts | 15.2 / 18.0 m | 8.7 / 10.9 m |
| Foot kit table → Workbench 3 | 17.0 m (22.4 on 1 m walkways) | 11.4 m |
| Hall foot aisle → foot kit table | 23.2 m | 7.3 m |
| Hip kit → hip rig front | 5.4 m | 17.1 m (one parts hall) |
| Hip kit → cylinder jig | 28.6 m | 25.3 m |
| Leg member racks → crane boarding | 32.5 m | 18.3 m |
| Entry stair → hall foot aisle | 21.2 m | 32.5 m |

Walks: the survey's grid method (0.1 m grid, walk band, 0.27 m player radius);
its "before" figures reproduce the survey's exactly.

Checked: routine suite (90 cases) on the final layout. `stage_sequence_test`
ran once, before the store correction: every stage through `right_leg_dock`
completed and it stopped at `chest` (the balcony, above). After the fix each
stage from `chest` to `head_sensors` completed from its boundary (scratch
probes, not committed); `stage_sequence_test` has not been rerun.

## Survey

### How it was measured

- **Source:** the running game, not the authoring scripts, because the rigs,
  hall shelving and gantry are built at runtime. A scratch harness script
  booted each stage headless and dumped the world box of every collision shape,
  with its owning equipment id, script and node path. The script lives outside
  the project and runs with
  `./play.command --headless --script <absolute path>`, so the clutter
  guardrail in strategy rule 5 can use the same method.
- **Stages:** `foot`, `hip_frame`, `hip_cylinders_a`, `left_leg_build`,
  `right_leg_build` and `complete`. The plan below shows `right_leg_build`, the
  busiest demo stage.
- **What counts:**
  - Walk band: shapes from 0.05 to 1.8 m above the floor. Gantry decks are
    elevated; the plan only outlines them.
  - Footprint: the union of a unit's shapes over all six stages, rasterised
    at 0.1 m.
  - Bays: the layout's `workshop.bays`. The Final Assembly Bay has no bounds
    in the layout, so it is drawn as x 3.2…22.8, z ≥ 22.3.
  - Coordinates: hangar metres, x east, z toward the gantry. The interior is
    x −13.85…25.85, z −8.85…38.85.
- **Slots:** clusters of medial floor cells between two obstacles, at least
  0.4 m long.
  - *Tight* slots are 0.54–1.0 m wide: the player gets through, but not on a
    1 m walkway.
  - *Dead* slots are under 0.54 m: they look like gaps but the player can't
    pass.
- **Walks:** shortest paths for the player (radius 0.27 m), compared with
  shortest paths that keep a 1 m walkway (0.5 m clearance).
- **Not kept:** the full machine-readable inventory (`inventory.json`, one
  entry per unit with footprint, bay, stages and flags) and the scripts live in
  the session scratchpad. This section is the record.

![Top-down plan of today's workshop with the problems numbered](workshop-reorganise-today.png)

### Headline numbers

- **Floor:** the hangar is 1,893 m².
  - Equipment covers 270 m² of the walk band (14%), or 305 m² (16%) with parts
    and loads at rest.
  - 90 m² of that equipment stands outside every bay.
  - 42% of the floor (≈795 m²) belongs to no bay.
- **Counts for the clutter limits (rule 5), by this method:**

  | Stage | Islands | Gaps 0.05–0.75 m |
  | --- | --- | --- |
  | `foot` | 72 | 71 |
  | `hip_frame` | 73 | 73 |
  | `left_leg_build` | 73 | 65 |
  | `right_leg_build` | 74 | 63 |

  Islands are 8-connected obstacle groups at 0.1 m, with walls excluded and
  loads included. The strategy review measured these differently and got
  101–109 islands and 34–58 gaps. The guardrail should fix one method and
  record its baseline.
- **Slots (`right_leg_build`):** 40 tight (34 m of slot in total) and 50 dead
  (49 m). The Heavy Module Bay has 25 of them (10 tight, 15 dead).
- **Crane:** the 15 demo trips (foot, hip, legs) carry loads 259 m in total.

**Bays in `right_leg_build`** (open 1 m = floor a 1 m disc can reach):

| Bay | Bounds x, z | Area | Equipment | Open 1 m |
| --- | --- | --- | --- | --- |
| Foot Bay | 8.85…24.95, 1.15…7.7 | 107 m² | 26% | 74% |
| Heavy Module Bay (hip) | −2.25…8.75, 6…18 | 134 m² | 26% | 71% |
| Limb Bay (legs) | 10.6…17.6, 7.8…20.8 | 93 m² | 23% | 76% |
| Leg parking | 20…24, 8…20.5 | 52 m² | 0% | 100% |
| Structural stock | −11.25…−2.25, 17.5…23.5 | 56 m² | 24% | 70% |
| Stock (parts hall + benches) | −11.5…8.75, −8.85…0.65 | 193 m² | 25% | 75% |
| Arm parking | 11.9…16.3, −8.45…1.05 | 43 m² | 35% | 59% |
| Final Assembly (drawn) | 3.2…22.8, 22.3…38.85 | 327 m² | 14% | 86% |

Inside its bounds no bay is full: 59–100% of each bay's floor is open on a
1 m disc. The workshop reads as cluttered because of where things stand
relative to each other: lines across bays, equipment outside bays, scattered
storage and mixed scope. Density is not the cause. Leg parking is empty in
every stage dumped except `complete`, where the leg rig parks (the dock
stages were not dumped).

### Clutter problems, ranked

The numbers match the plan.

1. **The Foot Bay is cut in two.**
   - A line of equipment runs north–south at x 13–17, from the back wall to
     the Limb Bay: the arm cassette's 9 m rails (z −8.2…0.8), the foot jig with
     its clamp beams, and the leg rig's tailstock portal and table stick
     (z 6.8…7.6).
   - Walking from the kit table to the kit racks or Workbench 3 takes 11–18 m
     through gaps under 1 m: north of the jig head, between the head and the
     clamp beams, and past the tailstock.
   - Keeping a 1 m walkway, the same walks are 41–44 m, round the whole leg
     rig.
   - Table lever ↔ right gallery stair: 5 m past the tailstock leg, or 49 m
     keeping a 1 m walkway.
2. **Foot parts are in two places,** the hall's foot aisle (x −10.9…−8.1) and
   the 15 foot kit racks in the Foot Bay. They are a 34–39 m walk apart.
3. **Hip parts are in three places:**
   - the hall's Hip & legs aisle;
   - the 26 m hip kit line (19 columns at x −2.4…−1.8, z 4.0…30.2), a 15 m
     walk from the hall;
   - the cylinder jig cart (4 columns at z 20.5…21.1), a 35 m walk from the
     hall.

   The kit line is the single biggest obstacle: a wall down the middle of the
   hangar, leaving a 0.37 m dead slot along the structural stock.
4. **Hip equipment stands outside its bay.** The heavy-part rack
   (z 3.9…4.9), the cylinder jig with its barrel rack and cart (z 18.5…21.1)
   and 63% of the kit line lie outside the Heavy Module Bay (z 6…18).
5. **Later-scope stores stand inside the hip bay.**
   - Five head stores ring the hip rig (x 0.3…5.8, z 9.9…17.5). Ten slots
     touch them, and they sit under 8 of the 15 demo trips.
   - The user has decided that the head stands leave the hip rig's
     surroundings ([strategy](workshop-organisation-strategy.md)).
6. **Bays abut, with no walkways between them.**
   - The Foot Bay touches the Limb, Heavy Module, Arm parking and Stock bays
     with gaps of 0.1 m. No walkway or seam is reserved anywhere.
   - The leg rig's tailstock portal (6.4 m tall), turnover box and table
     stick stand inside the Foot Bay. Its tower boxes stand in Final Assembly.
7. **The right arm store runs through the benches.**
   - The store cuts 0.11–0.16 m into Workbenches 3 and 4.
   - The stored arm (y 1.0–2.1 m) hangs over both benches to the Foot Bay's
     edge (z 1.15), leaving a 0.2 m dead slot at the kit racks.
8. **The benches are scattered.**
   - Workbench 2, where the pitch actuator is built, is an 18.5 m walk from
     the foot kit table.
   - Workbenches 3–4 stand outside the Foot Bay (z −0.3…0.5).
   - Workbench 1 has no build.
9. **Right-foot staging has no bay.** The right foot store and the empty
   pallet rest sit on the old Foot Bay floor (x −10.3…−6.0, z 10.4…13.9). The
   crane trips to and from the foot rig run 29 and 31 m across the hangar.
10. **No crane corridor is reserved.**
    - Every demo trip clears the equipment under it only by height: loads are
      carried 5–6.5 m up, over equipment up to 2.6 m tall.
    - The six leg-member trips cross the hip bay diagonally (18–26 m each),
      over the rig, the kit line, the cylinder jig and the parked mobile
      platform.
    - The right foot and empty pallet trips cross the hangar's width (table
      below).
11. **Leftovers:**
    - The look-review thigh display (5.3 m², 3.4 m tall, at the west wall,
      z 31–33). Its code says to remove it when the thigh is integrated; the
      armour has been on the docked leg as visual-only since 2026-12-21.
    - Two sentence signs at the torso stores, "PREPARED CHEST / CRANE TO EMPTY
      HEAVY MODULE RIG" and "PREPARED BACKPACK / TWO-END CRANE TO HEAVY MODULE
      RIG". They break the player-text rule.
    - The crane console, which now only teleports the player to the ride platform.

**Hard overlaps are few.** Only three walk-band overlaps exist between
different units:
- the right arm store with Workbench 4 (0.16 × 0.73 × 0.11 m);
- the right arm store with Workbench 3 (0.16 × 0.35 × 0.06 m);
- a right-lift post with a gantry foot (0.1 × 0.3 × 0.15 m).

Above the walk band, a gantry deck support touches the right lift's header at
20 m. Every other contact is a part or load resting on its support.

### Inventory

Stages: F foot (4 stages), H hip (frame, waist, armour, delivery), L legs
(build and dock, both sides), C hip cylinders, O orientation, later = torso,
arms or head. Footprints are bounding boxes; the floor area is the union of
the unit's shapes. Leg rig entries include its parked position from
`complete` (x 19.4…24.6). "Under n demo trips" means the unit lies under a
carry corridor and is not at that trip's source or destination.

| Unit | Footprint x, z (m) | Floor m² | Top m | Stages | Flags |
| --- | --- | --- | --- | --- | --- |
| **Foot Bay** | | | | | |
| Ankle cradle rack (C01 source) | 9.1…10.1, 2.4…2.8 | 0.4 | 0.3 | F | 1 tight, 1 dead slot |
| Foot jig (head, clamp beams, pit) | 13.3…14.9, 1.2…6.2 | 3.1 | 1.5 | F | part of the line across the bay |
| Foot jig panel | 16.4…16.6, 3.0…4.8 | 0.6 | 1.5 | F | under 2 demo trips |
| Foot kit racks (15 columns) | 17.6…25.0, 1.3…7.7 | 12.6 | 1.9 | F | split storage, 3 tight, 2 dead, under 2 demo trips |
| Foot kit table | 11.2…12.2, 2.2…5.4 | 3.3 | 0.8 | F | 1 tight, under 3 demo trips |
| FOOT RIG panel + sole support (foot carrier) | 11.2…14.8, 5.0…7.1 | 2.8 | 1.2 | F L | 1 tight, 2 dead |
| Workbench 3 | 18.2…20.8, −0.3…0.5 | 2.4 | 0.8 | F | outside bay, overlaps right arm store, 2 tight |
| Workbench 4 | 21.4…24.0, −0.3…0.5 | 2.4 | 0.8 | F | outside bay, overlaps right arm store, 2 tight |
| **Heavy Module Bay (hip)** | | | | | |
| Heavy module rig (fixture + jaws) | 1.8…4.7, 12.3…15.7 | 6.6 | 2.2 | H later | 8 tight, 10 dead, under 3 demo trips |
| Hip rig side galleries + stair | −2.0…6.5, 12.0…14.6 | 7.2 | 1.2 | H | 3 tight, 4 dead, under 4 demo trips |
| Socket turnover stands L/R | −0.1…6.7, 8.3…8.9 | 3.4 | 1.1 | H | |
| Module supports panel | −0.3…−0.1, 11.7…12.3 | 0.2 | 1.3 | H later | 1 tight, 1 dead |
| Heavy-part rack (bearing, yoke, cradle) | 0.9…6.2, 3.9…4.9 | 3.5 | 0.4 | H | outside bay, under 3 demo trips |
| Hip kit line (19 columns) | −2.4…−1.8, 4.0…30.2 | 17.5 | 1.8 | H | outside bay (63%), split storage, 26 m long, under 7 demo trips |
| Cylinder jig (bed + wheel) | −0.8…2.5, 18.5…20.1 | 5.6 | 0.8 | C | outside bay, 2 dead, under 6 demo trips |
| Cylinder barrel rack | 3.7…5.1, 18.5…20.5 (authored; no collision shape, barrels at x 3.9…4.7) | — | 0.9 | C | outside bay |
| Cylinder jig kit cart (4 columns) | −0.6…3.4, 20.5…21.1 | 2.9 | 1.5 | C | outside bay, split storage, 0.41 m dead slot to the jig, 3.6 m long |
| Head part stores ×5 | 0.3…5.8, 9.9…17.5 | 0.6 | 0.8 | later | later scope in a demo bay, 4 tight, 6 dead, under 8 demo trips |
| **Limb Bay (legs)** | | | | | |
| Leg rig transfer table, bogie, strongbacks | 11.5…16.7 (parked 19.4…24.6), 10.6…15.7 | 17.0 | 2.5 | L | moves between lanes; parked, overhangs leg parking by 0.6 m |
| Leg rig galleries L/R + stairs | 11.1…17.1, 9.6…18.1 | 31.1 | 2.6 | L | 0.21 m dead slots to the table on both sides, under 7 demo trips |
| Tailstock portal | 12.3…15.9, 6.8…7.6 | 0.5 | 6.4 | L | in the Foot Bay |
| Headstock cross-track | 17.4…18.6, 19.3…20.6 | 1.6 | 2.9 | L | 78% outside the Limb Bay |
| Leg rig controls (turnover box, stick, bogie box) | 11.0…18.0, 6.8…18.4 | 1.3 | 1.4 | L | stick in the Foot Bay |
| Sole pallet #1 | 13.1…15.2, 2.8…9.5 | 6.8 | 4.9 | L | travels foot rig → tailstock → foot rig |
| **Structural stock** | | | | | |
| Leg member racks (shin, fork, spar ×2) | −10.6…−2.9, 18.9…22.2 | 1.1 | 1.8 | L | 5 tight, 5 dead; 0.37 m dead slot to the hip kit line |
| **Stock (parts hall + benches)** | | | | | |
| Parts hall (5 aisles + fasteners cap) | −11.5…8.3, −8.8…−3.7 | 40.2 | 2.9 | F H L C later | split storage (FA and PV families also elsewhere) |
| Workbench 1 | −11.4…−8.8, −0.3…0.5 | 2.4 | 0.8 | — | unused |
| Workbench 2 | −7.8…−5.2, −0.3…0.5 | 2.4 | 0.8 | F | pitch actuator, far from the foot jig |
| Pauldron stands L/R | −0.9…4.9, −0.6…0.6 | 0.5 | 0.8 | later | later scope in front of the hall |
| **Arm parking** | | | | | |
| Arm cassette, 9 m rails, pedestals | 13.1…15.1, −8.2…0.8 | 6.9 | 1.1 | later | part of the line across the Foot Bay; floor pads run on into the Limb Bay (z 11.1…16.1); 9 dead slots along the rails |
| **Final Assembly** | | | | | |
| Gantry (columns, crosshead, braces) | 8.1…17.9, 30.8…32.9 | 5.6 | 11.4 | H L later | |
| Gantry wings, leaves, decks (8.4 / 20.6 m) | elevated, 5.1…22.8, 23.1…31.1 | 0.3 | 22.3 | H L later | |
| Leg bay towers L/R | 5.9…20.1, 26.1…29.1 | 19.4 | 7.4 | L | |
| Left access lift | 0.4…4.4, 22.3…25.8 | 9.3 | 22.0 | H L later | 75% outside the drawn bay |
| Right access lift | 17.8…22.1, 29.3…32.7 | 9.6 | 21.8 | H L later | touches the gantry foot and a deck support |
| Crane console | 7.5…8.1, 22.5…23.1 | 0.5 | 1.0 | all | only teleports to the platform |
| Mobile platform (parked) | 5.9…7.5, 17.5…21.1 | 6.0 | 1.5 | L later | no bay, under 6 demo trips |
| **No bay** | | | | | |
| Right foot store + pallet #2 | −8.1…−6.0, 10.4…13.9 | 6.0 | 1.3 | L | 29 m crane trip |
| Empty pallet rest | −10.3…−8.9, 10.8…13.6 | 0.6 | 0.3 | L | 31 m crane trip |
| Right arm store | 20.3…21.7, −5.1…−0.1 | 1.8 | 1.0 | later | cuts into Workbenches 3–4; the stored arm reaches z 1.15 |
| Chest store | −8.0…−6.0, 26.9…28.1 | 0.6 | 0.8 | later | sentence sign |
| Core store | −7.4…−6.6, 30.8…32.2 | 0.6 | 1.0 | later | |
| Backpack store | −8.2…−5.8, 35.1…37.7 | 1.1 | 1.0 | later | sentence sign |
| Look-review thigh display | −13.1…−10.9, 30.9…33.1 | 5.3 | 3.4 | — | temporary, 0.8 m slot to the wall |
| **Hangar** | | | | | |
| Crane runway columns ×8 (x −12.5 and 25.3; z −7, 1, 19, 37) | 0.8 m bases | 6.5 | 23.2 | — | 4 tight slots (beside the hall, Workbench 1 and the wreck) |
| Orientation balcony + stair (entrance) | −13.7…−11.8, 8.8…15.2 (deck elevated) | 8.3 | 6.1 | O | |
| FAB-1 wreck + manual case | −13.8…−11.4, 16.8…18.0 | 1.6 | 1.8 | O | 0.69 m slot to the column |

### Storage for the demo parts

The foot, hip and leg parts sit in 13 places:

| Place | Where | Holds |
| --- | --- | --- |
| Parts hall, foot aisle | x −10.9…−8.1, z −8.85…−4.05 | FA heel and fitting drawers, pitch actuator drawers and shelves, harness |
| Parts hall, Hip & legs aisle | x −6.9…−3.9 | PV-120, PV-130, PV-P60220, PV-H fasteners, LG parts and fasteners |
| Fasteners end cap | x −8.1…−6.9, z −4.05…−3.7 | W-12, W-24, H-12030, H-12050 |
| Foot kit racks | Foot Bay, x 17.6…25.0 | 8 large-part bays, 7 drawer cabinets (FA) |
| Foot kit table | Foot Bay | the ring, forefoot rail and adapter |
| Ankle cradle rack | Foot Bay | FA-103-L (C01) |
| Hip kit line | x −2.4, z 4.0…30.2 | 19 PV columns (rig parts and armour) |
| Cylinder jig cart | z 20.5…21.1 | 4 PV-20x columns |
| Barrel rack | beside the cylinder jig | six PV-201 barrels |
| Heavy-part rack | z 4.4 | PV-300, PV-310, PV-320 |
| Socket stands | z 8.6 | PV-110-L/R |
| Leg member racks | structural stock | shins, forks, spars |
| Right foot store, pallet rest | old Foot Bay floor | right foot on pallet #2; empty pallet #1 |

Each part code lives in one place, but each family is spread out: FA across 3
places in 2 areas, PV across 6 places. The user decided on 2026-12-22 that
the hip kit line and the foot kit racks fold into one deepened central parts
hall.

### Crane trips in the demo

| Trip | Carry m | Carry y m | From → to (x, z) | Flies over |
| --- | --- | --- | --- | --- |
| foot_cradle (C01) | 7.2 | 5.1 | (9.6, 2.2) → (14.1, 4.9) | foot kit table, heavy-part rack |
| socket_l | 4.8 | 5.2 | (1.1, 8.6) → (2.2, 13) | — |
| socket_r | 4.8 | 5.2 | (5.5, 8.6) → (4.4, 13) | head stores |
| hip_bearing | 10.4 | 5.2 | (1.4, 4.4) → (3.3, 13) | — |
| hip_yaw | 8.6 | 5.2 | (3.3, 4.4) → (3.3, 13) | — |
| hip_lean | 11.1 | 5.2 | (5.7, 4.4) → (3.3, 13) | — |
| pelvis (hip delivery) | 22.8 | 11.9 | (3.3, 13) → (13, 26) | leg galleries, leg table, hip galleries, head stores |
| shin | 25.7 | 6.5 | (−10.5, 18.5) → (14.1, 10.8) | leg galleries and table, hip rig, kit line, mobile platform, hip galleries, head stores, cylinder jig |
| fork | 21.9 | 6.5 | (−7.5, 18.5) → (14.1, 14.5) | leg galleries, hip rig, kit line, mobile platform, jig cart, head stores, cylinder jig |
| spar | 18.8 | 6.5 | (−4.5, 18.5) → (14.1, 15.3) | leg galleries, kit line, mobile platform, head stores, cylinder jig |
| right_foot | 28.8 | 5.8 | (−7, 12.3) → (14.1, 4.6) | foot kit racks, kit line, jig panel, kit table, heavy-part rack |
| empty_pallet | 31.4 | 5.0 | (14.1, 5.3) → (−9.6, 13) | foot kit racks, kit line, jig panel, hip galleries, kit table, heavy-part rack |
| right_shin | 24.5 | 6.5 | (−9, 19.2) → (14.1, 10.8) | as shin, plus the jig cart |
| right_fork | 20.6 | 6.5 | (−6, 19.2) → (14.1, 14.5) | as fork |
| right_spar | 17.5 | 6.5 | (−3, 19.2) → (14.1, 15.3) | as spar |

"Flies over" counts a 2 m band under the load and a 1.6 m band under the
ride deck, but not the trip's own source and destination.
`crane_ride_clearance_test` and its siblings pass all of these.

The hip trips are short (5–11 m) and stay between the heavy-part rack
(z 4.4) and the fixture (z 13).
The long ones are the leg members (six trips from structural stock across the
hip bay) and the right foot and pallet (from the Foot Bay to the old Foot Bay
floor).

### Walkways and slots

- **Main walks:**
  - Entry ↔ parts hall, hall ↔ foot kit table, hall ↔ hip rig, kit line ↔
    hip rig and heavy-part rack ↔ hip rig all keep a 1 m walkway, at most 4%
    longer.
  - The worst failures are in the Foot Bay and at the leg rig (problem 1):
    kit table ↔ kit racks and kit table ↔ Workbench 3 go from 11–18 m to
    41–44 m, and table lever ↔ right gallery stair from 5 to 49 m.
  - Smaller detours: hip kit line ↔ cylinder jig 28 → 35 m, hip rig front ↔
    crane boarding 12 → 17 m, leg member racks ↔ crane boarding 33 → 40 m.
- **Longest dead slots** (look like a gap, can't pass):
  - cylinder jig ↔ its cart: 0.41 m wide, 3.6 m long;
  - hip kit line ↔ leg member racks: 0.37 m, 2.4 m;
  - along the arm cassette rails: 0.2 m, up to 2.3 m;
  - leg galleries ↔ transfer table: 0.21 m, 1.6 m, both sides;
  - right lift ↔ gantry: 0.37 m, 1.6 m;
  - foot kit racks ↔ the stored right arm: 0.23 m, 1.5 m;
  - head stores ↔ hip galleries and rig: 0.23–0.43 m, up to 1.4 m.
- **Longest tight slots** (passable, under 1 m):
  - the arm cassette rail end ↔ the back wall: 0.71 m, 2.9 m;
  - look-review thigh ↔ the west wall: 0.8 m, 2.9 m;
  - heavy-part rack: 0.66 m, 1.9 m;
  - bay towers ↔ right lift: 0.63 m, 1.9 m;
  - parts hall ↔ crane column: 0.66 m, 1.7 m;
  - between the leg member racks: 0.66–0.77 m;
  - head stores ↔ hip rig or mobile platform: 0.74–0.8 m.

### Fixed points

The [strategy review](workshop-organisation-strategy.md) kept these in place. Since 2026-12-25 the
swarm's Workshop lead may move them too ([authority](christmas-swarm-plan.md#the-workshop-lead-decides-the-layout)):

- the heavy-module fixture at (3.25, 13);
- the limb lane at x 14.1, with the leg rig, lying axis and table;
- the gantry and the robot at (13, 26);
- the crane runways and columns, the lifts, the orientation stair and the
  hangar shell.

Everything else on this list can move. Redesigning an accepted mechanism
still needs the user's yes, except rigs used only after the legs and waist
([open since 2026-12-25](christmas-swarm-plan.md#old-rigs-are-open-to-change)).
