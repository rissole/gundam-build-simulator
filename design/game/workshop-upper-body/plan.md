# Upper body workshop
Where the chest, the boosters and the leg engines are kept and built. The user's rule: everything stands in the workshop from the start, and "the main thing is day to day parts are neat and organised".
[Today](before.svg) · [Planned](after.svg) · [Build order](stages.svg) · [Every part's home](homes.csv)

`python3 design/game/workshop-upper-body/plan.py` checks everything and redraws. It reads the design's own lists, so it fails when they change. After a change to a list, run `measure_lists.py` first (ten minutes). Options: `--jobs`, `--slice "leg engines"`.
Metres; x east, z toward the gantry. Aisle 6W is the west side of aisle 6, 6B its end wall.

**In short**
- Aisles 4 and 6 go as deep as the other four, and the chest fills them and the free half of aisle 3.
- The boosters get two new aisles, 8 and 9, behind the staging area. The workbenches are 39 m there and back from them on average, 51 at the longest; the older plan had 53 to 56 at the longest.
- The leg engines fit in the bays aisles 1 and 5 already have. That is the first slice.
- Aisle 7, beside 8, is kept for the arms. The head takes over the bays its ready-made parts leave.

## What there is to store
| | Part numbers | Pieces | Columns of 0.80 m |
|---|---:|---:|---:|
| Chest, core frame included | 1,033 | 4,471 | 91 |
| Boosters | 665 | 4,243 | 75 |
| Four leg engines | 75 | 812 | 30 |

Many screws are shared, so these are 1,718 different numbers: 1,450 on new shelves, 43 in the hardware bank and 225 on the floor (372 pieces). Of those on the floor 74 numbers are for the crane; the rest are large plates and rings. Sizes and weights are measured from each part's own solids: the smallest box round it, or the coil for a cable. An independent sample of six thin parts agreed within 6%.
- **Screws.** What two sections share goes in the bank at aisle 3's mouth while its drawers last; four numbers don't fit and go with their section. One section's own screws are at the mouth of its first aisle.
- **Small parts:** whatever is under 150 mm has a drawer of its own. Plates stand in upright slots, bars lie on long arms, and one place holds one part number.
- **Heavy parts:** whatever weighs over 25 kg stands low, its floor under 0.75 m.
- **Order:** a sub-assembly's parts stand in the order of its pages within each kind of shelf. One page can still need two or three kinds, sometimes in two aisles; the trolley is for that.
- **New plain furniture,** each one unit repeated: 60 small drawers (`h`), six half shelves (`k`), upright slots full height (`f`, `g` for thin plates) or in tiers (`w`, `v`), four long shelves (`l`), nine or five long arms (`r`, `R`). Clear sizes are in [lists.py](lists.py).

| Job | Where | Columns | There and back, mean (longest) | Older plan, longest |
|---|---|---:|---|---|
| Chest screws | 6W | 3 | lift 41 (43), bench 34 (37) | 25 to 37 |
| Chest frame | 6W, 6B, 6E | 26.5 | lift 53 (65), dock 62 (76) | 30 to 49 |
| Cockpit | 4W, 4E | 25 | bench 31 (49), lift and track 58 (74) | 36 to 55 |
| Chest armour, sockets, intakes | 6E, 3E, 3W, 4E, 4B | 29 | bench 50 (58), clamps 84 (92) | 41 to 65 |
| Booster screws | 8E | 5 | workbench 29 (34), rig 72 (72) | none |
| Booster frame | 2E, 2W | 14.5 | rig 56 (68), workbench 57 (69) | 73 |
| Booster engines | 8E, 8B, 8W | 25 | workbench 38 (51), turntable 78 (87), cart 117 (125) | 53, 92, 85 |
| Booster tops | 8W, 9 | 29.5 | workbench 39 (51), trestles 82 (95), rig 86 (102) | 56, 90, 74 |
| Leg engines | 1W, 1E, 1B; two bulky numbers in 5W | 30 | workbench 58 (64), from aisle 5 88 (92) | not counted |

The older plan's figures are its own, on Astra's tighter shelves and older lists. **Some walks got longer:** the chest's, because its parts need 84 columns, not 66, and the boosters' to the cart, the trestles and the rig. With every trip by hand the chest is 53 km of walking, the boosters 58 and the leg engines 10, so the trolley matters.

## First playable slice after aisle 3: the core's place
Points 1 to 7 are in the game (W3b): shelves, bank drawers and rack come from [core_storage.py](../../../game/workshop/tools/core_storage.py), and the core's parts are stocked there. Points 8 and 9 and the order gates aren't built.
Checked by [core_slice.py](core_slice.py), which reads the same tables, the finished models' sizes, the hall's data and the crane's own positions, and by [clear_ways.py](clear_ways.py), which measures the ways past the rack and the walks. Every part's pickup is in [core-homes.csv](core-homes.csv). Metres; a depth is z negative. The hall doesn't grow for this slice.
1. **Aisle 2 opens** to −21.65 like 1, 3 and 5: one `DEEP_AISLES` entry, `foot_2`. Its three back cabinets lead the new east side, 8.25–10.65, by the generator's own rule.
2. **The core takes 23 columns** of the hall's own furniture. Doors at 2E 4.25–7.45. On 2W, coils 8.25–10.65, small coil and heart parts 10.65–12.25, heart 12.25–16.25. Shell and ring on 3W 8.25–15.45. An aisle is one job: bench parts in 2, shell in 3. Both windings come off one reel a coil, on one shelf.
3. **Two new pieces of shelving:** a tall bay, one or half a column wide, for skins, rails, glass and rods standing on end; and a cabinet of 21 small drawers over two wide ones, for the core's 100 small numbers. Its drawers are aimed at by their fronts, like the bank's.
4. **All ten kinds of screw the core uses in more than one place are in the bank** at aisle 3's mouth (PC-506, the door's own, is beside the door's parts): four are there, six take empty medium drawers. No bin moves. Longest return is 42 to the benches and 28 to the rig, against 71 before.
5. **No nests or fixtures.** All four benches wind a coil at once. The heart and the door hang in a long hold; the heart's glass needs 0.85 clear ahead of the hold.
6. **One waiting rack** halfway between the benches and the rig, 0.65 × 3.44 × 2.05 at (8.38, 7.90), facing east: 23 places. Each place is sized from the finished models and is that piece's home. Gantry-end bay, from the floor: heart, near panel, far panel, lid. Hall-end bay: door and four coils; four ring quarters, front contact, nose cover; nose, four leads, earth cap, two pads. Beside the rig it met the left spar's crane task and the later bell and nose carts; at (8.38, 5.75) it stood where the crane's platform steps off after the foot's trips; against the hip socket stand it covered that stand's hand wheel.
7. **Parking for a parts trolley,** 2 × 1: (20.60, 7.20) by the benches and (6.60, 16.08) by the rig; its home is x 7.35 to 8.95, z −1.05 to −0.05. All three are kept clear, and it can turn anywhere on the way between them (2.41 at the narrowest).
8. **The rig stays at (3.25, 13).** Button post at (4.15, 12.20); stands (3.95, 15.60), (3.65, 15.25) and (4.55, 12.15) stay clear.
9. **The core's crane trip** ends where the game's does: guide entry (13, 13.35, 28.20), then the 2.2 m slide to (13, 13.35, 26), which is the chest's seat plus the dock's own offset. The yoke lets go with its seat at z 27.245, y 13.895, slides 0.14 back, rises to 19 and goes home. Smallest gaps: 0.055 from its ropes to the chest's rear beam until it has slid back, then 0.136.

**Order gates** the game needs with this slice, for Game Integration:
- The prepared core and its stand at (−7, 31.3) go only when the built core replaces them.
- Then the backpack's trip waits for the docked core: "Fit the power core first." Today only the waiting core holds it back.
- A new game can't start with the core on the rig, because the hip is there. A core stage starts after the pelvis has left the rig, with the core's parts still on their shelves.
- The core's trip waits for the clamps up and aside, and for the chest locked on the gantry.

## The hall grows in slices
Each one can be played when it is in. Old stock stays until its replacement can be used.
1. **The leg engines' shelves.** No building: bays in aisles 1 and 5 that are empty today. [Packet](../handoff/swarm/W5.md).
2. **Aisles 4 and 6 go deep,** to −21.65: two entries in `DEEP_AISLES`. The two bins on 4's end wall and six on 6's turn onto the east sides. The chest's screws, frame and cockpit get their shelves.
3. **The chest's place.** The lift (−7.4, 10.4) needs x −11.6 to −3.2, z 5.3 to 13. **That ground is free in the game (W7):**
   - The ready-made head and shoulders stand behind the gantry, x −1.9 to 2.9, z 28.7 to 35.9, between the torso stores and the left lift: right pauldron (−1.3, 29.35), left pauldron (−0.9, 31.45), the baseplate close against it (0.43, 31.45), sides back to back (−0.7, 33.5), top (2.0, 33.6), crown (1.3, 36.3). The spots first planned, x 10.4 to 19.2, stood in front of the robot's way out.
   - Each piece rises straight up and goes round the left lift's west side: x −2.5 for the head at 6 m, −1.9 and −4.6 for the left and right pauldron at 18.7 m. The head's ride platforms hang 5.25 west, the pauldrons' 3.65 west (left) and east (right). All seven trips are ridden in the tests.
   - The left leg's thigh plate stand is at (−9.28, 3.15), west of the outer calf stay's end bay (x −8.05), so the player walks straight out with the stay. The right leg's needs a new place when those plates come: (−10.05, 3.15) overlaps this one, and (−8.0, 3.15) shuts that bay in. The front plates go at z 19.9.
   - In: socket stand S, armour clamps, lead bed, rows C0, C1 and CH.
4. **The chest's armour shelves** in aisles 3 and 4, and the ready-made chest goes when the built one lands.
5. **Aisles 8 and 9 open behind staging,** at x 18.275 and 22.325, z −8.85 to −21.65, with the booster engines and tops, stand E at (−0.9, 2.4), the engine cart, the service bed and rows BP, B0, B1, P0 and P1. The ways out are at x 17.4, between the arm cassette and the foot store, and x 21.65, past the ready-made right arm, which stands in front of part of aisle 9 until slice 7.
   **Two things to settle first:** rows BP, B0 and B1 east of x −2.3 want the ground of the ready-made head and shoulders, and P0 and P1 cross the robot's way out (x 8.5 to 17.5). Either the rows give up that length or the stock in them is used up in time.
6. **The booster frame's shelves** in aisle 2, the bell cradles, the frame's and tops' inserts and their crane rides. The ready-made backpack goes.
7. **Arms and head.** Aisle 7 opens and 7 to 9 run on to −27.25. The arm cassette and the ready-made right arm give up their floor.

## Room for the arms and head
**Estimates,** from the density above, 10.1 part numbers a column.
- **Shelves:** the arms and shoulders at 800 numbers (the boosters, also a mirrored pair, plus a fifth for the hands) need 80 columns; there are 81 with slice 7. The head at 290 numbers, as many as the cockpit, needs 29; there are 40 once its ready-made parts have gone.
- **Large pieces on the floor,** the arms at a fifth more than the boosters: 15 m of row by hand and 22 m for the crane. Rows P0 and P1 have 25 m free, C0 and C1 5 m, and the places of the arm cassette and the ready-made right arm 10 m. It fits with 2 m to spare.
- **At 30% more** the arms need 104 columns, so aisles 7 to 9 go on to −30.45, and 49 m of row where there are 40. Then the back wall behind the gantry moves out by 3 m for one more row.

## Crane, lift, stands and benches
- **Machines wait under the floor** until their stage, and sink again after it: socket stand, armour clamps, lead bed, service bed, turntable stand and whatever comes later. Empty machines may be out of sight, parts never ([floor budget](floor-budget.md)).
- **259 kg more for the core frame is nothing to the crane:** by the volumes of its parts the chest weighs about 38 t, so it is 0.7%. That is a high figure, because hollow parts drawn solid count as solid. No rated load for the crane, lift, stand or gantry was found in the design or the game, and no code checks one. Rate the crane, the lift and the waist seat at 50 t when they are modelled.
- **Weights the stands carry:** shoulder socket 2.3 t each, chest front 5.1 t, top 4.0 t, back plates 0.7 t each, engine 1.1 t without its bell, nose 0.6 t. The heaviest single piece is 0.8 t.
- **For Build Sequence:** 102 part numbers marked as carried by hand weigh over 60 kg by their volume, up to 367 kg (CH-932-A). Shelves put the heavy ones low; whether a hand or a hoist takes them is that lead's choice.
- **Full size on the floor:** lift 3.3 × 2.6 with a 1.2 × 3.6 track, socket stand 1.6 × 2.8 × 2.4 with a folding bench, armour clamps 5.3 × 1.6 × 2.9, lead bed 5.3 × 1.1 × 2.1, engine cart 1.4 square, turntable 1.75, nose stand 1.9 square, trestles 1.0 × 1.8, service bed 6 × 1.2.
- **Booster bench work** uses the four workbenches, free by then. Turntable, nose stand and trestles take turns at E: the older plan's spot at the service bed was twice as far. The cart stays at the service bed, for its hoist.
- **Socket stand S** stands at (-0.975, 5.65), 2.2 wide, the width it needs while it turns, in the free strip between the west walkway and the hip's stands. At its first spot only 1.8 was free.
- **Trestles Q** (30 Dec, instead of N at x -4.62 to -3.62, z 1.5 to 4.1): under the crane between rack B1 and the floor stands, on the ground the leg members' frame has left. The pair at x -4.8 to -3.8, z 18.9 to 20.6, the two timbers west of them at x -7.6 to -6.4, z 19.1 to 20.5. They wait at the back of rack B1; the player carries them over for the neck and they stay there to the end. **Taken: no later machine, lane or trip may need that ground.** They never stand in the head stand's room ([its page](head-stand-floor.md)). The booster stand E moved 1.0 north, to (-0.9, 2.4), for its turntable and nose stand.
- **Floor hoist:** home at (-3.9, 13.5), 0.75 clear all round.
- **Aisle 6 for the generator,** bay by bay, with what the first chest stage takes: [aisle-6.json](aisle-6.json), written by `plan.py`.
  Changed by hand since (30 Dec): the band floors, CH-244, lie on the front end of chest rack A, where the crane gets them, and the four lifting posts, CH-261, behind them; the two upper pads, CH-236, lie in the posts' old bay (6E, z -13.05, bottom deck), not in a drawer, so the trolley can take them. `plan.py` doesn't know that; the racks as built are in `game/workshop/tools/chest_racks.py`.
- The walks in the table above are from before the chest's last lists and these moves; `plan.py` prints today's.

**Smallest gaps** on the crane's trips: chest 0.950, core 0.234, bells 0.180, frame 0.105, tops 0.115 (tipping 0.220), chest beams 0.150, booster pieces 0.574, long channels 0.105, a nose from E 0.850. Local gaps of 0.08 at the crown and 0.09 at the engine's waist need 40 and 30 mm of trim: a target for Modelling. The rope stops, boom positions and ride decks are in `plan.py`.
**Limits kept:** 76 free-standing items when planned (limit 85 then; V4p took two away and lowered it to 80) and at most 18 narrow gaps (25), aisles 8 and 9, stand E and the engine cart included.

## Not proven
Nothing here was run in the game. Boxes, not models: carrying turns, reach, comfort, how 60 drawers look, light in the new aisles, frame rate, rope swing. The stands' strength. Which booster stand a page uses is read from the list's own words. A new game with old stock and new shelves side by side is counted, not tried.
