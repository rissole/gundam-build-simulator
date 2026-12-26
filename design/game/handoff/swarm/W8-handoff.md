# W8 handoff: homes for the chest's last 39 pieces, the floor hoist and the trestles

Branch `swarm/W8`. The places are `game/workshop/tools/chest_racks.py`; layout, steel, stock, cards and tests follow from it. W8c moved everything to clear the crane's rides (points 1 to 5 of the last version of this page).

## Places
Hall axes, x and z. One L in the assembly stores' west half, bolted end to end by flanges you see:

| Rack | x | z | Holds |
|---|---|---|---|
| B1 | -11.50 to -10.05 | 23.93 to 26.82 | hoist bay at its north end (CH-107 x2, CH-363), slots: CH-367-L, -R, 105 x2, 137 x2, 134, 364. Faces east |
| B2 | -11.65 to -10.05 | 26.84 to 30.27 | east CH-354, 355; behind them, from the west lane, CH-127, 241-L, -R |
| C | -11.65 to -10.05 | 30.29 to 33.17 | east CH-231 x2 (hoist), 101 x2; west 102 x2 |
| A | -11.65 to -4.20 | 33.19 to 34.18 | north CH-221, 227 x2, 211; south 356, 205-L, -R, 206-L, -R, 132 x2, 131 x4, 202 x2 |

- **Trestles:** against B1's back, x -12.54 to -11.54, z 24.0 to 25.3; 1.31 of lane to the wall.
- **Floor hoist's home: `FLOOR_HOIST = [-8.40, 24.63, 90]`** (the review moved it .40 east: at -8.80 its boom reached into B1) (hook to the west), nose .04 from B1 before its own bay: x -10.01 to -7.79, z 24.18 to 25.08. No automatic crane route crosses it. The chest module flown low and straight at 1.1 m would; the ride has to tell the rider to raise the crane, not tried. It makes no island. `swarm/FH1` sets it and tries it; this branch has no hoist.
- Every crane piece lies or stands as it is lifted, open above, its middle at x -11.52 or further east. Magnets go on the flat tops, no eyes on crane pieces (CH8 on `swarm/R1`; not finished there).

## What limits them
Measured in the running game with `crane.ride.routes`, all trips:
- Row A ends west of -4.2: the head top's rider comes down at x -4.01, z 32.5 to 34.9. East of x -7.33 the head sides' rider passes at 1.68.
- Modules flown low: the backpack crosses row A east of x -7.86 at 1.04 (`LOW_RIDES` keeps tall pieces out); the head's baseplate, x -4.9 at z 25, is why B1 left its old place.
- The chest's load comes down over x -9.92 to -4.08, z 26.38 to 28.83.
- The hoist needs 2.01 clear before each piece it takes (`chest_racks_test`).

## Islands and gaps

| | Islands | of them the chest lift's | Narrow gaps |
|---|---|---|---|
| Fresh boot, before this branch | 75 | 2 | 19 |
| Fresh boot | 67 | 2 | 10 |
| Core stage as it starts | 66 | 2 | 8 |

`layout_limits.json` is lowered to 65 plus the lift's 2. The core's inserts add 2: 68 of the 68 allowed, no room to spare. A part that waits on the open floor adds one: FH1's `FLOOR_HOIST_READY` place for CH-222 has to go.

## Shelves in aisle 6 the hoist must reach into: not started
From R1's `CH7-handoff.md` ("Storage, for the workshop lead", 2ea1c560). These are whole openings, not the air over the piece:

| Part | Now, high x wide | Needed |
|---|---|---|
| CH-201 | .37 x 1.54 | .52 high |
| CH-204 | .49 x .79 | .63 high |
| CH-222 | .49 x .79 | .74 high |
| CH-251 (straps, no eyes) | .285 x 2.35 | .57 high |
| CH-351, 352, 353 | 1.70 x .086 | .13 wide |

Not measured: CH-243 (hoist, one strap) and CH-214, 236, 244, 261 (crane now: their place must be open above, so the top tier or a floor rack). CH-129, 133, 135, 136 are carried by hand and stay on their shelves. Empty places in aisle 6 come first; no bay is added outside it.

What W8c found on paper, nothing changed:
- Aisle 6 has no empty bay: 16 columns west and east. Room comes from other shelves.
- CH-351, 352, 353 (`g`, .086 wide) fit the `f` bays (.142 wide): one slot there is empty; two more come free if two of CH-104, 106, 116, 157, 158 go into the `g` slots left behind (compare their widths).
- CH-201 fits a top tier of an `s` bay (.59). CH-204 and 222 need a bay of two tall tiers (.76): two `s` bays made so, with their later parts on the third and on CH-201's old level.
- CH-251 needs a tier of the `R` bay taken out above it.
- The hoist's parts must also lie eyes up; `core_storage.standing()` turns parts for looks. Wait for CH8's list of hoist parts before building it.

## Next
1. The reviewer. Runs 51896486770 (routine) and 51896486531 (stage sequence) passed; pictures: run 51896516848.
2. Aisle 6 (above), then FH1's hoist at its home.

## Not proven
- CH-231 on the hoist: its top is at 2.15, the hook ends at 2.75.
- Crane trips for the chest's own parts: none exist yet. The plan's booster rows B0, B1, P0, P1, BP must be planned again (`plan.py`).
- `chest-parts.json` has the old carry classes and weights: `swarm/I1` brings them.

## From the review
- Aiming straight at CH-241-L, CH-131's third and fourth blocks or CH-202's second shows no prompt; their cards work. Fix with the chest's first steps.
- The core stage has no room for one more island: the hoist must park with its hook low, joined to B1.
