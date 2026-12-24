# F6b handoff: aisles 1 and 5 are deep

Finished on `swarm/F6b`, with main merged in. The four review fixes and the light count are done.

## How it works
- `DEEP_AISLES` in `author_workshop_blockout.py`: each entry gives a deep aisle's name and its planned bays. The generator writes the room (`parts_hall.deep`), shelving, bins,
  walls, floor and roof. `workshop_zones.py`, `hangar_dressing.gd` and `layout_limits.gd` read that list.
- A planned family's place stands empty until its author's JSON lists it in `hall_bays` (`leg-armour.json` or `leg-wiring.json`). No author does yet. What a side has left,
  and the end wall, is filled with empty bays, drawn as one mesh an aisle and colour (`part_storage.gd` `_empty_bay`).
- **Slice 2 is one entry an aisle.** `test_workshop_layout.py` builds all six deep; a scratch copy with all six passed in the game too. Neighbours share no wall, and only the bins on
  the four old end walls move. `parts_hall_test.gd` and `deep_aisles_input_test.gd` name today's two aisles, so they need the new names.
- **Aisle signs hang at 3.4 to 3.9 m** and the deep roof at 3.4 m (`CARRY_CLEAR`), so LG-512 passes upright. The hall's 3.2 m height rule still holds for stock and shelving; only the signs
  are exempt. The wall lettering behind them went from 3.8 to 6.0 m.
- **Lamps:** the browser draws 32 spots a frame and 8 on a mesh, and counts all-round lamps apart with the same limits. The hall uses 26 spots, so a deep aisle has two all-round lamps: 4 now, 12 with six.

## Settled
- **LG-440's ride platform doesn't touch the crane column:** 0.044 m clear by its collision rails, measured in the running game at the pickup. No route change.
- The wall over each opening sits 1 mm inside its neighbours' faces: flush, `workshop_surfaces_test` finds a sliver.
- Lamp power was matched by a sum to the front aisles' average floor light; nobody has seen it.

## Not proven
Look, light and feel (no renders), frame rate, the browser build, `stage_sequence_test`, reach into the empty bays, and the crane's free flight past the raised signs (the pickups clear them by
0.83 m). A few long parts besides LG-512 still touch a sign or the roof when carried looking up 30 degrees or more. "Leg drives" and "Legs" need a line in the playtest checklist.
Plan drawing from before the empty bays: [F6b-plan.svg](F6b-plan.svg).
