# Storage notes for the leads

The comparison for the user is [F5-storage.md](F5-storage.md). Sums: `F5-storage.py now`. Nothing here was run in the game.

## What L1b and L3 can use now, with no decision

Both fit aisle 5, and the core keeps the columns F3 gave it. L4 (8 columns) is the first packet that needs the user's answer.

- **Two large places are free after two small moves:** LG-155 to a drawer in the Legs cabinet, and LG-330 to an empty top shelf, lying flat or
  leaning (it is 0.61 m tall; 0.59 m is clear). They take LG-460-A and LG-460-B.
- **Three more need a third deck** on the bays of LG-265-L, LG-270-L and LG-140, for LG-461, LG-480 and LG-444. It doesn't exist yet: a steel top
  covers every unit at 2.05–2.10 m, and the unit is solid to there. Either raise the top and put a deck at 1.95 m, or put the deck on
  top at 2.10 m. No zone moves, but the accepted hall looks different, so tell the user. LG-480 is 2.09 m long and overhangs its bay.
- F3's "third decks for all four" doesn't work at 1.95 m: the other two bays hold 0.86 m plates on the upper deck.
- **L3's small parts:** LG-442 on the other empty top shelf, LG-505 in the Legs cabinet (8 drawers empty: 3 for the core's move, 2 here).
- **Big plates** (LG-482-L, LG-483-L, LG-410-L, LG-415-L, LG-400; then LG-440) go on the thigh plate stand, made longer to the south. A new
  stand would raise the layout limits.

**Check in the game:** taking a part from the third deck, and the longer plate stand under the crane trips and their ride platforms.

## If the user picks B

- Work out each aisle from "every part on its first list is fitted", never from "docked" or a saved flag. Aisles 4 to 6 also wait for the chest.
- Lock undo per part, not per assembly, and before the rigs' own undo (`workshop.gd` 678 and 684 run in the other order), or the player is
  told to close the leg clamps and then nothing happens. Pelvis manual pages 12 and 24 (taking a leg off) need a line for after the chest.
- A hidden shelf must also lose its collision and stop being offered (`part_storage.gd` `_bin`, `targeting.gd` 67). `parts_hall_test.gd` needs
  the second list.
- The core moves to the second round, so its four columns in aisle 5 go to the legs.
