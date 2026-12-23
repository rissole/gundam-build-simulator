# Platform kit: decks, rails, stairs, landings, lifts

For the per-rig designers. This is one standard taken from language B6, sized for the player's real
movement limits. Every deck in the demo is built from these modules. Use it with `language/language.md` B1–B9, which is binding: this file
adds dimensions, not a new style.

**Built 2026-12-23 (step 2B), awaiting playtest:** `game/workshop/scripts/platform_kit.gd` builds
D1, N, R1, R2, R3, S1, S3 and M from layout data: the hip galleries (`equipment.platforms` in
`hip-workshop.json`) and the leg rig walkways' stairs. Since the station look pass the walkways'
decks, rams, leaves and bars are drawn by `leg_station_look.gd` with this kit's pieces
(`workshop.rail.galleries`; collision records stay in `leg_cradle.gd`). Tests: `platform_kit_test` (routine: every stair's ramp ≤ 41° and flush,
rail heights and post spacing, a real-input walk up and down every stair, walking and sprinting,
and the walkway drop bars) and `rig_support_chain_test` (routine: every kit piece's `carried_by`
chain, and a floating-piece list that only shrinks, `tests/support_chain_known.json`).
Not built: the Blender fittings (clamps, elbows, cuffs, tread tiles, cleats, ram collars, hinged
bars and hoops are procedural boxes and tubes for now), L (no stair needs a landing), T (rejected,
C2), P (the foot pit, with the foot cradle's look pass) and F. Deviations, all footprint-driven:
the hip and leg stair rails end on a post at the stringer's toe instead of running 0.3 m past it (the module
zone and the table end there); treads are centred on the ramp line (within half a riser of the
walk); posts and tubes have no collision (kit rule 7); the leg stairs' inner rail is visual only
(S2/S3, narrower than 0.7 m).

## Player limits (measured)

These come from a scratch physics probe using the player's own settings: Jolt, a capsule
Ø0.52 × 1.7 m, gravity 14, walk 2.8 m/s and sprint 4.5 m/s, jump 5.2 m/s. Scripts are in
`work/physprobe/`. This was not a game walk.

| Fact | Value | Kit rule |
| --- | --- | --- |
| Steepest ramp walked (walk and sprint) | 44° | Every stair collider is a ramp of **41° or less** |
| Box steps | 0.12 m and 0.17 m block it; 0.08 m blocks it at sprint | **Never use solid steps.** Treads are visual only and sit over a hidden ramp |
| Highest ledge a running jump lands on | about 1.1 m (1.2 m fails) | A deck higher than 1.1 m needs a stair. Never rely on jumping |
| Jump apex | 0.97 m | A 1.10 m top rail holds the player |
| Gaps the capsule can't pass | toe board to mid rail 0.40 m, mid to top rail 0.50 m (crouched 1.0 m) | R1 rails contain the player; one collision slab per run is enough |

## Modules

| ID | Module | Dimensions | Built from | Colour |
| --- | --- | --- | --- | --- |
| **D1** | Deck on posts | Plate 40 mm, top = walking height. C150 (150 × 75) edge beams both sides, deepened to at least span/20 where they span over 3 m (C200 up to 4 m, a 300 mm girder up to 6 m). C150 cross members at each post and at least every 1.2 m. Width at least 0.85 m one-way, 1.2 m two-way. SHS 100 posts under the edge beams, 2.4 m apart at most, each on a base plate 300 × 300 × 20 with 4 anchors on a 20 mm grout pad. Above 2 m: one X brace (flat 60 × 8) per 6 m on the outer face | Procedural | Deck `#465359` (gantry deck finish); frame and posts slate `#58666B`; plates deep slate `#39464B` |
| **D2** | Deck on brackets | As D1, but carried from a column or member on C150 brackets: a gusset only up to 0.5 m of cantilever, a 45° SHS 80 knee brace up to 1.2 m | Procedural | As D1 |
| **N** | Nosing | Solid yellow strip 50 mm on every open edge, work edge and tread | Procedural (trim strip) | `#F6AD22` |
| **R1** | Full rail | Ø48 top rail at 1.10 m, Ø48 mid rail at 0.55 m, toe board 150 × 8. Ø48 posts 1.5 m apart at most, each on a side clamp bolted to the edge beam (the walking surface stays clear). Graphite joint cuffs at the joins, as on the mobile platform | Tubes and toe board procedural; clamp, elbow, tee, end cap and cuff from Blender | **Ochre `#BB893B` on fixed decks; yellow `#F6AD22` on decks that move** (as the accepted lift car and mobile platform). Toe boards slate |
| **R2** | Work edge | The edge facing the robot within 0.3 m: toe board and nosing, no top rail. Where the deck is 2 m or more above the work (leg walkway at HIGH) add a knee rail at 0.50 m | Procedural | As R1 |
| **R3** | Stair rail | Both sides. Top rail 0.95 m above the nosing line and mid rail at 0.50 m. Runs 0.3 m past the bottom nosing with a downturn and joins the deck rail at the top. No toe board (the stringer does that job) | As R1 | As R1 |
| **S1** | Standard stair | Riser 0.17, going 0.30 (0.25–0.35 allowed), 32° at most, 0.9 m between stringers, 12 risers per flight at most | Stringers and ramp procedural; tread tile from Blender (MultiMesh) | Stringers slate, treads deck grey, yellow nosing |
| **S2** | Narrow stair | As S1, 0.55 m overall at the least (the player is 0.52). Only where a member blocks 0.9 m. Below 0.7 m, only the open side's rail has collision; the other rail is visual | As S1 | As S1 |
| **S3** | Steep stair | Riser 0.17, going 0.19 or more, 41° at most. Only on moving tables, where the run can't grow | As S1 | As S1 |
| | Stair build (all) | Two C200 stringers (C150 for S2/S3). Open 40 mm grating treads with nosing, **no risers**, so you can see through. Bottom: each stringer on a 200 × 150 × 15 foot plate with 2 anchors. Top: stringer cleats bolt to the deck or landing edge beam, top tread flush (within 10 mm). Collision: **one hidden ramp slab per flight, flush at both ends** (as the approved orientation stair). R3 on both sides | | |
| **L** | Landing | At every turn and every 12 risers, and at the head of a stair to a moving deck where there's room (where there isn't, the M stair-head bar does the job). Flight width × max(0.9, flight width); a switchback landing is two flights plus a 0.2 gap wide, 1.0 m deep. Built as D1 or carried by a T frame. R1 on open sides | Procedural | As D1 |
| **M** | Moving deck on telescopic rams | For decks the player rides up and down. Each support is a telescopic ram: base sleeve 0.4 × 0.4 slate on a base plate, two chromed stages with collars, and a hose pair down a short drag chain to the base. **The ram head ends under the deck and never pokes through.** The deck frame, its yellow rails, toe boards and nosing ride with it. Sliding leaf: a plate in guides under the deck, with nosing and toe board on its front edge at every height. **Stair head:** the stair meets the deck at its lowest working height. When the deck leaves that height, the deck's end bar closes (as today) and a yellow stair-head bar on the stair's top posts drops across (new, automatic). A stair never ends at air | Sleeves, stages and frame procedural; ram collar, hose ports and bars from Blender | Sleeve slate, stages machined steel `#B3B9BF`, deck as D1, rails yellow |
| **T** | Stair tower (over 4 m) | Switchback of S1 flights (12–13 risers each) on alternating sides, with a full-width landing after every flight. Four SHS 200 corner columns on base plates, X-braced on all four faces between landings; landings on C150 frames. 8.4 m takes 4 flights of 12 risers at 0.175 with 0.30 goings (30°) in a **2.6 × 5.3 m** footprint. The top landing joins the target deck through an opening in its rail | Procedural | As D1, ochre rails |
| **P** | Pit edge | Grating cover flush with the floor, with a slot where a member passes. Deep-slate coping angle 80 × 80 and a 100 mm black-and-yellow floor band around the pit (B2) | Procedural (band by shader stripe) | Coping deep slate |
| **F** | Ride-on footplate (P5) | 0.8 × 0.6 tread plate on the moving frame. **Top 0.08 m above the floor at most, or a 1:4 ramp lip** (the player can't step up 0.12 m). Yellow grab hoop at 1.0 m; the lever post bolts beside it | Plate procedural; hoop from Blender | Plate deck grey, hoop yellow |

Also in the kit's scope, but reference only:
- **Scissor deck:** the approved mobile platform, a GLB.
- **Personnel lift:** the accepted gantry lifts at 0.15 / 8.4 / 20.6 m. Use them for heights over 8 m and for carrying parts (their shelf holds extra parts). Don't rebuild either.

## Rules

1. **Every deck is carried to the floor:** deck → beam → post or ram → base plate → floor, or a
   bracket to a member that reaches the floor. Each piece declares `carried_by` for
   `rig_support_chain_test` (language B3).
2. **Every deck higher than 0.08 m has a stair or ramp.** A deck must never be reachable only by jumping
   or by the mobile platform.
3. **A stair never ends at air or a gap.** It ends at a deck or landing within 10 mm, or at a closed
   bar.
4. **Openings only at stair heads and landings.** No gates you operate; automatic bars only.
5. **Rails take the colour of what they ride on:** ochre on fixed structure, yellow on what moves.
6. **No signs on platforms.** The approved name "Walkway" lives on the lever prompt, not a stencil.
7. **Collision is simple:** a slab per deck, a slab per rail run (deck to 1.10 m), a ramp per flight.
   Visual tubes, treads and stringers have no collision.

## Procedural vs Blender split

- **Procedural, `platform_kit.gd`:**
  - Built from layout data, so it follows layout changes (coarse tolerances).
  - Uses `gantry_mesh.box` chamfers (12 mm on structure, 6 mm on rails, 2 mm on decks), the `gantry_finish.gdshader` roles (frame, rail, deck, metal, foundation) plus one new role, "moving" (yellow), and `hangar_surfaces.maps()`.
  - Static pieces are merged per material per rig. Each moving deck is one mesh group, and each ram stage is its own node.
  - It builds decks, frames, posts, base plates, braces, rail tubes (8 sides), toe boards, stringers, nosings, landings, ram sleeves and stages, pit coping and every collision slab and ramp. Treads, rail posts and bolts are MultiMesh.
- **Blender, Opus `models/platform-kit/build.py` → GLB, about 3k triangles in all:**
  - rail side clamp;
  - elbow, tee and end downturn;
  - graphite joint cuff;
  - tread tile (grating and nosing);
  - stringer cleat;
  - ram collar with hose ports;
  - drop bar with hinge;
  - grab hoop.

  Same material names as the gantry roles.
- **Astra:** nothing. Platforms are standard steelwork with no concept-matched hero members.

## Data (sketch, in each rig's layout block)

```json
"platforms": [
  {"id": "hip_gallery_w", "top": 1.2, "deck": [0.0, 0.9, 12.0, 14.6], "support": "posts",
   "edges": {"x-": "rail", "x+": "work", "z-": "rail", "z+": "rail"},
   "stairs": [{"edge": "x-", "at": 13.6, "width": 0.9, "going": 0.35, "class": "S1"}]},
  {"id": "walkway_l", "moving": {"equipment": "leg_rail", "field": "gallery_l"},
   "deck": "galleries", "rams": "galleries.towers", "rails": "yellow",
   "stairs": [{"from": "galleries.stair", "class": "S3", "head_bar": true}]}
]
```

A moving deck keeps its owner's geometry records, for example `leg_cradle._table`, so sweeps,
riding and `walk_surface` don't change. The kit only replaces the visuals and adds the bars.

## Budget per module (LOD0)

| Module | Triangles |
| --- | --- |
| D1 bay (2.4 m, with 2 posts and base plates) | about 750 |
| R1 run, per 1.5 m | 250 |
| S1 flight, 7–12 risers, with R3 both sides | 1,600–2,200 |
| L landing | 400 |
| M ram (one) | 450 |
| T tower for 8.4 m | about 12,000 |
| Draw calls per rig | 6–7 static (deck, slate, deep slate, rail, cuffs, nosing, steel) and 1–2 per moving deck |

## Tests

- **`platform_kit_test`** (routine, about 1 s, no workshop boot). It builds one of each module from data
  and checks:
  - each ramp is 41° or less and flush within 10 mm at both ends;
  - a capsule with the player's settings walks up each flight (as the probe does);
  - rails are at 1.10 / 0.55 m with posts 1.5 m apart at most;
  - every stair head meets a deck or landing, or a closed bar, in every state of a moving deck;
  - every piece's `carried_by` chain reaches the floor.
- **The real galleries' walkability is the user's playtest** (the user owns walking and reach).

## Who reuses what

| Rig | Modules |
| --- | --- |
| Foot jig and foot rig | **P** on the sole pit. **F** if the foot rig's drive becomes a ride-on lever (P5) |
| Leg rig | **M** for both walkways; **S2/S3** stairs with head bars; **F** on the leg cart if its drive lever rides the cart |
| Hip rig | **D1**, **R1/R2** for both side galleries; an **S1** stair for each gallery |
| Gantry corner | **T** beside the left lift, if the user says yes |
