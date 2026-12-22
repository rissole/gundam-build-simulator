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
   - `author_workshop_blockout.py` places every piece of equipment relative to
     its bay's origin, so moving or resizing a bay is a one-number change.
   - Manual pages name stations ("Foot Bay kit table"), never positions, so
     steps can be reordered without moving anything.
5. **Automated guardrails catch clutter.** Each runs as a routine check:
   - walkway widths and overlaps, generalising the Foot Bay's `foot_bay_audit`
     to every bay;
   - crane trips: pickup, landing and seat spots clear
     (`crane_ride_clearance_test`);
   - every build target visible (the aim visibility tests);
   - **new: a per-bay clutter budget**, either a maximum equipment footprint or
     a minimum share of open floor.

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
