# F6b handoff: aisles 1 and 5 are deep; four review fixes left

Code at `cb4bfb4b` on `swarm/F6b`, GitHub run green. The reviewer (range `14f2d965...cb4bfb4b`) says **merge after fixes**. None of the fixes below is started.

## Built
- `DEEP_AISLES` in `author_workshop_blockout.py`: each entry gives a deep aisle's name and its planned bays. The generator writes the room (`parts_hall.deep`), shelving, bins,
  walls, floor and roof. `workshop_zones.py`, `hangar_dressing.gd` and `layout_limits.gd` read that list.
- A planned family's place stands empty until its author's JSON lists it in `hall_bays` (`leg-armour.json` or `leg-wiring.json`). No author does yet.
- `_runs` puts the old end wall's bins first on the east side: 76 of 78 bins unmoved; FA-105 with FA-401-L, and LG-512, moved. `X` is the 2.4 m bay.
- Layout limits measured at 85 and 25, unchanged. The wall is now everything outside the rooms, so the old wall behind staging still counts.
- `deep_aisles_input_test.gd` walks both halves with a part; `parts_hall_test.gd` checks the shelving.

## Fix next (reviewer's numbers)
1. **LG-512 snags on the headers.** It is 2.47 m long and carried upright; the new header (`part_storage.gd` `_aisle`, solid, y 2.4 to 2.9, z -8.29) stops it, then it jumps to the hands. The front
   header at z -1.09 does the same and did before this branch. Simplest: make the header boards non-solid (drop the last `true` in `_aisle`'s board). Raising the new one leaves at most 0.3 m under the 3.2 m roof.
2. **The test misses it:** `deep_aisles_input_test.gd` must also fail when the carried part falls behind its `carry_target`, looking level. See it fail before fixing 1.
3. **Slice 2 can't only add to the list.** With all six aisles deep, neighbours' side walls stand inside each other's shelving and five front wall pieces have no width. Skip a side wall
   that a deep neighbour shares, and empty wall pieces; `_deep_aisle` in `hangar_dressing.gd` looks up both side walls by name, so make it take what exists. Until then the sentence
   "one entry in `DEEP_AISLES`" in `workshop-reorganise-plan.md` and the generator's comment are wrong.
4. **Empty runs read as blank wall:** 11.2 m on aisle 5 east, 8.8 and 6.4 m elsewhere, and both end walls show only a back sheet, plinth and top. Fill them with empty bays (all families `None`), and
   draw drawer fronts or decks in empty cabinets (`_column`, type `c`); `parts_hall_test.gd` `deep_aisles` skips cabinets today. Check the draw cost: each empty shelf column is five boxes.

Minor: the browser build draws at most 32 lights a frame and 8 spots a mesh; the foot stage has 30, four of them these lamps. Two lamps in each of four more aisles would be too many:
settle one lamp an aisle, or another way, before slice 2. "Leg drives" and "Legs" (new headers) need a line in the playtest checklist, which the coordinator writes.

## Settled
- **LG-440's ride platform doesn't touch the crane column:** 0.044 m clear by its collision rails, measured in the running game at the pickup. No route change. It is thin; moving the cradle 0.1 m
  toward the hall's front would give more, but that is L3's stand.
- The wall over each opening sits 1 mm inside its neighbours' faces: flush, `workshop_surfaces_test` finds a sliver.
- Lamp power was matched by a sum to the front aisles' average floor light (1.07); nobody has seen it.

## Then
Run `--only parts_hall_test deep_aisles_input_test workshop_surfaces_test workshop_smoke_test`, `run_review.py 14f2d965...HEAD`, push, green run, and a fresh reviewer with these findings and the fix diff.
Before and after plans from the real layouts: [F6b-plan.svg](F6b-plan.svg).

**Not proven:** look, light and feel (no renders), frame rate (not checked), the browser build, `stage_sequence_test`, and reach into the empty bays.
