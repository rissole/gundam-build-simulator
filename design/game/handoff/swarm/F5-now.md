# Storage notes for the leads

The comparison for the user is [F5-storage.md](F5-storage.md). Sums: `F5-storage.py now`. Nothing here was run in the game.

## What L1b and L3 can use now, with no decision

Both fit aisle 5, and the core keeps the columns F3 gave it. L4 (8 columns) is the first packet that needs the user's answer.

- **The two large shelf places** (LG-155 to a drawer, LG-330 to a top shelf) are used: LG-460-B and the hinge pins LG-461.
- **Two more need a third deck** on the bays of LG-265-L, LG-270-L and LG-140, for LG-480 and LG-444, unless LG-480 takes its [end bay](L1b-handoff.md). It doesn't exist yet: a steel top
  covers every unit at 2.05–2.10 m, and the unit is solid to there. Either raise the top and put a deck at 1.95 m, or put the deck on
  top at 2.10 m. No zone moves, but the accepted hall looks different, so tell the user. LG-480 is 2.09 m long and overhangs its bay.
- F3's "third decks for all four" doesn't work at 1.95 m: the other two bays hold 0.86 m plates on the upper deck.
- **L3's small parts:** LG-442 on the other empty top shelf, LG-505 in the Legs cabinet (8 drawers empty: 3 for the core's move, 2 here).
- **Big plates and tall parts** don't go on the thigh plate stand: the head's ride platforms stop there. The calf shells and front plate go on top of the
  shelving, the tall stays on its front ends ([places](L1b-handoff.md)). LG-440 has no place yet.

**Check in the game:** taking a part from the third deck.

## If the user picks B

- Work out each aisle from "every part on its first list is fitted", never from "docked" or a saved flag. Aisles 4 to 6 also wait for the chest.
- Lock undo per part, not per assembly, and before the rigs' own undo (`workshop.gd` 678 and 684 run in the other order), or the player is
  told to close the leg clamps and then nothing happens. Pelvis manual pages 12 and 24 (taking a leg off) need a line for after the chest.
- A hidden shelf must also lose its collision and stop being offered (`part_storage.gd` `_bin`, `targeting.gd` 67). `parts_hall_test.gd` needs
  the second list.
- The core moves to the second round, so its four columns in aisle 5 go to the legs.
