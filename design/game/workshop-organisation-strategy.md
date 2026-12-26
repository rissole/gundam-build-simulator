# Workshop organisation strategy

Status: required approach for the workshop resize and reorganise pass (user,
2026-12-22). The pass is queued until the build path is clear. In the
2026-12-22 playtest the user called the workshop "so cluttered and messy" and
asked for a strong agent to do a full resize and reorganise.

Goal: keep the workshop organised and spacious while the build sequence keeps
changing during playtests. Treat it like a factory floor. The layout is a fixed
grid of reserved zones, and the build sequence plugs into those zones without
reshaping them.

## Rules

1. **Each zone has a fixed footprint.**
   - Every subassembly (foot, legs, hip, and later torso and arms) gets one bay
     of a set size.
   - Walkways of about 1 m and the crane corridors are reserved; nothing may
     sit in them.
   - Equipment must fit inside its bay's footprint. A new rig is redesigned
     inside its bay and never spills into the hangar.
2. **Storage is central, and parts come to the work.**
   - One parts hall, sorted by part family and number (FA, LG, PV…).
   - Each bay has a small kit table holding only the parts for its current
     pages.
   - The guide cone that points at bins (playtest 2026-12-22) is what lets
     storage stay tidy and away from the bays.
   - New shelves join or reorganise existing storage, never a separate area
     ([organised storage](robot-workshop-playtest-checklist.md)).
3. **Use generic, adjustable fixtures where possible.**
   - Prefer a standard stand or jig with movable pads, retuned per part, over
     one-off rigs.
   - A rig earns a bespoke design only once its build step is settled. The
     queued rig model and feel pass happens then.
4. **Place everything relative to its bay.**
   - Every generator places equipment relative to its bay's origin, so moving
     or resizing a bay is a one-number change. That covers
     `author_workshop_blockout.py`, and also `author_hip_build.py` (STANDS,
     RACK, JIG, kit columns), the foot and leg authors and later chapters,
     because hip equipment is placed outside the blockout author today.
   - **Locked placements and fixed bin slots.** Placements are kept once made,
     so adding equipment moves nothing else. Bins get append-only family →
     slot assignments; today `kit_columns` (hip) and `foot_kit` chunk families,
     so one new family shifts every later bin.
   - Manual pages name stations ("Foot Bay kit table"), never positions, so
     steps can be reordered without moving anything.
5. **Automated guardrails catch clutter.** Each runs as a routine check:
   - walkway widths and overlaps, generalising the Foot Bay's `foot_bay_audit`
     to every bay;
   - crane trips: pickup, landing and seat spots clear
     (`crane_ride_clearance_test`);
   - every build target visible (the aim visibility tests);
   - **exception (user, 2026-12-26): the chest lift may add two islands,** its
     frame and its power pack; nothing else may, and it lapses with the lift
   - **new: clutter limits as counts that can only go down,** not an area
     budget. Walk-height equipment covers only ~14% of the floor, yet the
     2026-12-22 measure found ~101–109 separate islands and 34–58 gaps of
     0.05–0.75 m, too narrow to walk but not closed off. An area budget would
     pass today's mess. Use `foot_bay_audit`'s rule: a gap is closed (under
     0.05 m) or a walkway (at least 0.75 m). The runtime-built rigs and gantry
     need one headless collision-dump check; Python alone can't see them.

   Then fast iteration can't quietly make the workshop worse.
6. **Iterate through stages, not layout edits.**
   - The stage picker jumps straight to a build step.
   - Every layout change comes with a generated before/after top-down plan,
     like the Foot Bay image, so the user can approve moves at a glance.
   - Replaced equipment is removed immediately.
7. **One big resize pass, then keep it stable.**
   - The reorganise agent first sets the zone grid and the budgets, and shows
     them to the user on a page for approval
     ([visual decisions go on a page](workshop-state.md)).
   - After that, playtest changes only move things within their zone.

## First steps of the reorganise pass

1. Survey the current layout: bays, equipment footprints, walkways, crane
   corridors, storage. Produce a top-down plan image.
2. Propose the zone grid (bay sizes and origins, walkways, crane corridors,
   central parts hall, per-bay kit tables) and the clutter budgets, on a page
   with before/after plans. Wait for the user's yes.
3. Refactor `author_workshop_blockout.py` so all equipment is placed
   bay-relative, with no visible change. Then move bays and equipment to the
   approved grid.
4. Add the guardrails from rule 5 as routine checks.
5. Re-run every build stage and the crane and aim checks, and show the user
   the final before/after plan.

## Strategy review, 2026-12-22

Five agents each argued for one strategy: zone grid, layout built from data,
flow line, stage-scoped equipment, multiple halls. Four independently
recommended the same combination, adopted here as layers on the zone grid:

- **Frame:** the zone grid above. The heavy-module fixture (3.25, 13), the
  limb lane (x 14.1) and the gantry stay put, so most crane receivers don't
  move.
- **Limits:** gap and island counts that can only go down (rule 5).
- **Lock:** locked placements, fixed bin slots, and a layout check on every
  build (rule 4). Hold off a full auto-placement solver until hand placement
  proves to be the bottleneck.
- **Over time: rejected by the user 2026-12-22.** "I understand the concern
  but I think it's simpler to have everything present from the start." All
  equipment stays present in every stage. Equipment for later chapters (head
  stands, chest/core/backpack stores, pauldron stands) therefore needs a proper
  home in its zone, never in another bay's working area: the head stands leave
  the hip rig's surroundings. The hip walkway stays. The 4 crane pickups it
  blocks (backpack, head baseplate/top/crown) are fixed by ride-deck side and
  offset, or by moving their stores.
- **Placement:** material moves toward the gantry. Stores sit before the
  fixture they feed: the chest, core and backpack stores move southwest, saving
  about 23 m of backtracking and freeing about 125 m² by the gantry.
- **Future:** each later subassembly hands over at one pad. Separate halls only
  if the grid shows the full robot won't fit; they conflict with the storage
  rule.

**Biggest single clutter source:** the hip parts shelf line, 19 columns at
x −2.4 from z 4 to 30.2, a 26 m wall down the middle of the hangar.

**Known limits:**
- Central storage lengthens the foot build's walks unless the foot aisle sits
  nearest the Foot Bay.
- One shelf level may not hold the full robot (84.8 m of shelf face today).
- The 9 m arm cassette blocks a south cross-aisle.
- The leg bay is nearly full.

**User decisions, 2026-12-22:**
1. **One parts hall, well organised.** The hip kit shelf wall and the foot kit
   racks fold into a deepened central parts hall, sorted by family in build
   order, with the foot aisle nearest the Foot Bay and the hip aisle nearest
   the hip fixture.
2. **Everything present from the start** (no stage-scoped equipment).

Reports are in the session scratchpad and were not kept. This section is the
record.
