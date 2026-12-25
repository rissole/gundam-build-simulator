# Upper body workshop
Build the chest on the west lift, then the core and boosters on the heavy module rig. Install the core work area first so it can use the existing chest.
Keep every part in view from arrival. Later slices extend the parts hall by 3.20 m beyond its deep aisles; the core's doesn't. Leave the gantry wall alone.
[Existing room](before.svg) · [Proposed room](after.svg) · [Sections](section.svg) · [Build order](stages.svg)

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

## Room for stock
There are 861 chest numbers for 3,578 pieces, 154 core numbers for 770 and 663 booster numbers for 4,304. The 1,633 distinct numbers have one home each. Shared parts count once in the table, with the chest first.
Use the 20 M3 lists without whole.csv, with four mounts and two each of sockets, sticks and intakes. BP3 storage already includes both engines. Its page counts times units agree. The loose pack weighs 13,804.88 kg, up to 221.22 kg each.
Take the largest of each sorted dimension across uses. Core boxes beyond the specified lengths and eight wound cable drums at 0.68 × 0.68 × 0.29 are estimates. Allow 24 extra pieces each for the six overlapping lower-body bank codes.

| Section | Used | With growth | Small | Medium | Large | Rack slot numbers | Floor numbers, hand / crane |
|---|---:|---:|---:|---:|---:|---:|---:|
| Chest including shared stock | 60 | 66 | 238 | 183 | 121 | 181 | 115 / 23 |
| Core, in the hall's own furniture | 23 | 23 | — | — | — | — | 0 / 0 |
| Boosters | 58 | 76 | 106 | 120 | 116 | 122 | 119 / 39 |
| Both arms and shoulders, estimated | 24 | 32 | — | — | — | — | — |
| Head, estimated | 10 | 13 | — | — | — | — | — |
| Total | 175 | 210 | — | — | — | — | 234 / 62 |

Estimate 360 arm and 150 head numbers at 15 per column. Round growth up once per section, 10% for the chest and 30% for boosters, arms and head. The core is already split.
At −21.65 the 25 pitches per side and three per end give 318. Keep 156 lower pitches. Even using end walls and beds, 210 exceeds 162 by 48. Each 0.80 m step adds 12. Four give 210 at −24.85, with none spare.
Turn the two hip end pitches onto 4E at 7.45–9.05. Carry the reserved ends of 1 and 5 to the new wall. Keep the side stock and all calf pickups, landing gaps and knee reservations. Retire the three old chest and pack columns on 5W at 5.85–8.25 as their loose stock arrives.
Give the arms 2E at 10.65–24.25 and 2W at 16.25–18.65, and four single columns. Give the head the rest of 2W and the end. Keep growth for arms behind both sides of 1, head on the end of 3, chest on 6E and its end, boosters on 4E, 5 and ends 4 and 6.
Racks are 0.60 deep on 4.05 centres, leaving 2.85 clear. The opening is 3.20 high. Bridge one to four pitches between 40 mm posts. No front crosses a post. The top pickup limit is 2.10 including a 60 mm plinth.
Clear drawer width × height × depth is 135 × 60 × 85, 270 × 120 × 170 or 540 × 250 × 350 mm. Leave 3 mm between pieces and 15% free height and capacity. Use the smallest drawer that fits the entire quantity.
Give each slot 30 mm all round. Stand long stock upright or along the aisle. Turn thin plate carriers to show 80 mm of broad face or show the whole face. Feed repeats to one marked pickup per number from separate stops on the same run. Pull high floor carriers down to picking height.

## Walks from stock
Aisles 1–6 run at x 10.175, 6.125, 2.075, −1.975, −6.025 and −10.075. E and W name the side. Returns are the longest in metres for each list, in order, via a 0.75 wide strip. Bold exceeds 35. Floor transfers and final fastening are separate.
| Face and depth | Lists | Main work edge | Return |
|---|---|---|---|
| 2E 4.25–7.45 | Core door | Bench 4 | **48.9** |
| 2W 8.25–16.25 | Coils, heart | Benches | **66.9** |
| 3W 8.25–15.45 | Shell, ring | Rig, bench 3 | **57.6, 73.8** |
| 6W 2.65–5.85, 5.85–9.05, 9.05–11.45 | Base, dock, skeleton | Lift, rear, lift | 30.35, **48.92, 41.37** |
| 6W 11.45–17.05, 17.05–20.25 | Cage, floor, wheels | Track | **48.45, 53.72, 54.56** |
| 6W 20.25–24.25 | Belly | Bench S | **64.56** |
| 6E 2.65–8.25 | Backs, front | Armour stand | **45.20, 45.02** |
| 6E 8.25–13.05 | Top, neck, mounts | Stand, S, S | **54.30, 42.28, 40.80** |
| 6E 13.05–14.65, 14.65–20.25 | Sockets, hatch, intake | S | **45.21, 56.70, 56.61** |
| 4W 8.25–13.85 | Seat, sticks, cockpit door, pedals, screens | S | **36.09**, 31.15, 34.97, 31.43, **35.73** |
| 3E 9.85–13.85, 13.85–19.45 | Pump, chamber, band, swivel, fan, fins | S | **53.50, 51.72, 42.07, 52.66, 55.52, 54.43** |
| 3E 19.45–24.25 | Gears, spine | Rig | **73.40, 73.57** |
| 3W 15.45–19.45, 19.45–24.25 | Bell, top frame | Turntable, rig | **92.09, 73.52** |
| 4E 9.05–14.65, 14.65–17.85, 17.85–21.85 | Beam, arms, thrust, nose | S, S, cart, low stand | **37.59, 37.62, 85.16, 92.82** |
| 4W 13.85–18.65, 18.65–24.25 | Lines, covers, shells | S, S, trestles | **45.47, 45.77, 89.79** |
| 2 as above | Arms, head | Cassette, rig | **71.70, 76.40** |

Keep 130 chest hardware numbers in the first two pitches on each side of 6, with armour fittings east. Move W-24 and W-36 there from aisle 3. Four common core codes stay in the built bank. Pick each step's hardware together.
Local hardware returns fall from 45.8 to 25.08 at the lift, 55.3 to 37.30 at the dock, 36.3 to 20.76 at the track and 53.6 to 34.86 at the stand. S takes 21.46. Common bank returns there are 44.28, 54.28, 34.33, 55.64 and 20.11 respectively.
The core shell and ring share 7.2 m, longer than the 6 m aim. Keeping lower stock in place also costs longer walks to the benches. Booster walks use the busiest station on each list and include shared hardware. Plan trolley batches for the long runs.

## Floor changes and order
Keep the foot, leg, hip, cassette and gantry anchors. Move the left thigh frame from (−8.13,9.36) to (−10.05,3.15) and put its mate at (−8,3.15). Put front plates at (21.84,19.9) and (24,19.9). Keep the two shin, fork and spar rows at z 18.5–23.5.
Remove shoulders at (−5.5,5.5) and (−8.8,7.3), the five head stores around x −4.6 at z 8.33–15.34 and the chest stand at (−7,27.5) as their replacements arrive. Retire the right arm store at (23.4,−3.60) and pack stand at (−7,35) with their builds.
Keep x −11.6…−3.2, z 5.3…13 clear for the lift at (−7.4,10.4). The 5.98 × 3.8 body leaves 1.21 each side. Run the track to z 5.5. Assemble the 2.64 ties at the lift. Close the pit once the chest lands.
S stands at (−4.12,3.15) beyond spawn. Lay the backs, front and top lengthwise in clamps at (−8,14.6). Work the leads at (−6,16.95). All three stay under the 3 m corridor limit where it applies.
C0 holds front parts at x −11.30…−5.80 and the six long pack channels lie alongside at −5.80…−0.85, both z 24.40–25.70. C1 holds the other large chest parts at z 26.65–27.95. Put the 45 beam picks at z 37.05–38.05. Both span x −11.30…4.20.
Put 59 booster picks at x −11.48…4.02, z 28.85–30.60. P0 and P1 hold the other bulky parts at x 5.15…23.95, z 33.65–35.40 and 36.30–38.05. P1 takes the shells, noses, fins and top frames.
B0 and B1 span x −11.30…4.20 at z 32.40 and 35.20. B0 takes two engines, fans, fins, covers and noses. B1 takes eight shells and the bells on two cradles. Their east ends leave 2.80 and 2.89 m for parking tools.
After the legs leave, bring one stand at a time to z 18.86 in front of the service bed at (1.45,20.60). Use x −0.65 for the engine cart, 0.95 for bells, 2.90 for noses and −1 for trestles. Keep the mobile platform for high bell work.
Retract the core holds and leave x −0.75…7.25, z 9.5…16.4 clear above y 2.3. Seat the bell cradles on the hip arms, hang the frame, then tip the right top before the left. The cradles stay.
Join the entrance wreck on a low tray at x −13.77…−11.05 and z 16.78–17.98 with two tabs. Counting the leg stock gives 73 groups and 17 narrow pairs parked, 73 and 16 working, against 85 and 25. The outline beyond z 38.85 is only a possible later armour site.

## Crane routes and smallest gaps
Sweep load boxes, a 0.18 line and decks 1.72 below the load, 2.30 for the chest. Stop at a 0.10 boarding sill on low picks. Local hoists raise loose stock to riding height. Open upper leaves, pull the four rear booms back to z 30.22 and stow ropes.
Use front rope stops at x 11.9 and 14.1 on z 23.05 and centre stops on z 29.45 and 30.05 with feet at y 14.30 on the first. Leave the head off.
- Carry stock at y 7 via x −6 to the lift or across z 13 to the rig. Beams clear the lift by 0.150, channels clear C0 by 0.105, other pack pieces clear the left walkway by 0.194 and finished groups clear galleries by 0.590. S and armour travel at 6 with 0.550 to the lift.
- Raise the chest to 13.10, cross to x 13 and run to z 26. Seat at 12.70 with the rider 3.95 east. The waist clears by 0.950 outside the seat.
- Take the core axis from (3.25,1.30,13.255) to 1.44 then 18. Cross to x 13, go to z 28.80, lower to 13.35 and approach to 28.55. Ride 3.95 east and 2.15 forward. Galleries clear by 0.238 and the nose by 0.145. The yoke's way home is in the first slice.
- Carry the bells at 17.20 via x 13 to z 29.25 and lower to 10.97. Shift the rider 3.85 west and 2.25 forward. The chest clears by 0.180.
- Carry the frame at 17.20 to z 28.50, lower to 12.10 and approach to 28.46. Start the deck 4.4 west and 4.1 aft, then slide it to 0.35 forward above the galleries. The frame clears the chest by 0.105.
- Tip at x 4.55 then 1.95 about z 10.85 and turn ±48°. The rig clears by 0.220. Raise the foot to an estimated 16.04. Ride 2.65 forward until clear, then 3.5 forward. Hold the deck at x 8.6 during the traverse to avoid the chest. This needs up to 7.1 m lateral travel.
- Run at x 8.6 to z 29.7 for the right, then x 14.9, z 29.45, x 15.4, z 28.2, x 15.7 and z 27.8. Take the left to z 27.8 then x 10.3. Lower both 0.41. The approach clears by 0.115. Fit 40 mm of crown trim after landing and recess the waist 30 mm to raise local 0.08 and 0.09 gaps to 0.12. These are modelling targets.

## Next playable slices
Use the same layout, manual and stage assets as the core slice for each addition. Keep old stock until its replacement can be used.
2. Finish the aisles and thigh stands and pick a plate. Change the blockout, zones, hall test, scripts/hangar_dressing.gd, tests/kit/layout_limits.gd and crane routes.
3. Seat and key a beam and recover the lift. Add scripts/chest_lift.gd and change scripts/crane_route.gd, service crane and zones.
4. Roll in the cockpit, clamp armour and land the chest. Change the lift, module supports, routes and service crane.
5. Build both engines, deliver bells and hang the frame. Add scripts/booster_insert.gd and change module supports, zones and routes.
6. Tip, turn, seat and remove both tops. Check the slide and empty returns in the insert, routes and service crane.

## Equipment to model
- Give the 3.3 × 2.6 × 3.5 pit telescoping rams, four pads, a sliding cover and a 1 m raised head.
- Hang a 0.16 × 0.10 × 0.28 pendant from a folding 1.8 arm and fit a retracting stop to the 1.2 × 3.6 × 0.10 track.
- Fit four padded clamps that hold each plate during screw work on the 5.3 × 1.6 × 2.9 stand.
- Fit fingers and a folding 1.6 × 0.8 bench to the 1.6 × 2.8 × 2.4 socket stand. Give the 5.3 × 1.1 × 2.1 lead bed removable drums.
- The core's waiting rack, 3.44 × 0.65 × 2.05, two bays, with a padded trough for each of its 23 places (plain boxes stand there now).
- The tall bay's rail and toe stop, and the reel shelf.
- Give the 1.2 × 1.6 × 0.4 yoke two sliding pickups and a bridge lock.
- Fit pull-down carriers on the 3.5 high C beds and 4.2 high P beds, rolling toes on the 3.22 beam bed and 2.40 pack bed, and dividers on the 1.9 deep B beds.
- Fit locking wheels on a 1.4 square inverted engine cart rated for 1.1 t with the joint ring at 0.45. Add a 1.75 turntable and a 1.9 square four-post nose stand.
- Fold the trestles against the 6 × 1.2 service bed. Give its travelling hoist a 0.25 t allowance for chamber, fans and 60 kg armour. Confirm loads before rating.
- Fit four padded props, folding dogs and a latch runner on the 5.98 × 1.71 insert for the 3.04 high frame.
- Fit pivot feet on the 4.5 × 4.3 insert for two 1.9 wide top saddles. Give each 1.58 × 1.53 bell cradle three rollers and a lock.
- Fit sliding outriggers and folding rails to the 2.4 × 4.3 frame deck and 1.2 square rides. Keep the deck level through yaw.
- Give the rack frames drawer slides and numbered stops. Fit adjustable pads on the 1.25 × 2.76 × 2.96 thigh stands and 4.32 × 1 × 3 front frame.

Run `python3 design/game/workshop-upper-body/plan.py` to check and redraw. Use `--runs` for allocations and `--homes` for every stop. The boxes do not prove meshes, structural strength, reel bends, carrier travel, boarding, rope sweeps, final nesting, carrying turns, reach or comfort. No game or player trial was run.
