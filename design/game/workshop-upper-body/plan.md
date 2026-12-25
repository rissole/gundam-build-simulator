# Upper body workshop
Build the chest on the west lift, then the core and boosters on the heavy module rig. Install the core work area first so it can use the existing chest.
Keep every part in view from arrival. Extend the parts hall by 3.20 m beyond its deep aisles and leave the gantry wall alone.
[Existing room](before.svg) · [Proposed room](after.svg) · [Sections](section.svg) · [Build order](stages.svg)

## First playable slice after aisle 3
Positions are centres in metres, with x east and z toward the gantry. Heights use y. A depth in the parts hall means distance along negative z.
1. Open aisle 2 to depth 13.65. Turn its three back cabinets onto 2E at 8.25–10.65, in east-to-west order. Pin the foot stock on both sides. Leave all knee places in aisle 1 free for the legs.
2. Fit the door parts on 2E at x 7.55, depths 4.25–7.45. Put coils on 2W at x 4.70, 8.25–10.65, then the heart at 10.65–13.05. The glass pickup is at depth 10.86.
3. Fit shell and ring on 3W at x 0.65, depths 8.25–15.45. Both rails start at depth 9.10 by pickup centre. Take the bottom, sides and lid at 8.71, 9.59 and 11.91. The ring quarters are at 11.77.
4. Keep the aisle 3 bank at z −0.60. In x,y put H-12040 and H-12050 in the vacant large drawers at (3.809,0.28) and (4.391,0.28). Keep H-12030 at (3.663,1.33) and W-12 at (4.0275,1.435).
5. Centre the coil spindle, heart guide, ring nest and door nest on benches 1–4 at (21.9,4.4), (19.3,4.4), (19.3,1.75) and (21.9,1.75). Feed the glass from smaller z with 1.85 clear for 0.85. Leave each finished piece on its nest until needed.
6. Keep the heavy rig at (3.25,13), its galleries and steel pads. Reserve 0.24 square for the button at (4.15,12.20) and holds at (3.95,15.60), (3.65,15.25) and (4.55,12.15). The finished door waits upright at (4.42,16.76) and fits last.
7. Retire the core delivery at (−7,31.3). Wind, assemble, dock and return the yoke on the route below. Use the mounted prototype chest until its replacement arrives. Check its receiver against the new final stroke before enabling docking.
Under game/workshop change tools/author_workshop_blockout.py, tools/workshop_zones.py, tools/crane_routes.py, scripts/module_supports.gd, scripts/service_crane.gd and scripts/hangar_layout.gd. Add scripts/core_door_stand.gd. Regenerate assets/workshop-layout.json and update assets/manual-chapters.json, assets/build-stages.json and tests/parts_hall_test.gd.

## Room for stock
There are 861 chest numbers for 3,578 pieces, 154 core numbers for 770 and 663 booster numbers for 4,304. The 1,633 distinct numbers have one home each. Shared parts count once in the table, with the chest first.
Use the 20 M3 lists without whole.csv, with four mounts and two each of sockets, sticks and intakes. BP3 storage already includes both engines. Its page counts times units agree. The loose pack weighs 13,804.88 kg, up to 221.22 kg each.
Take the largest of each sorted dimension across uses. Core boxes beyond the specified lengths and eight wound cable drums at 0.68 × 0.68 × 0.29 are estimates. Allow 24 extra pieces each for the six overlapping lower-body bank codes.

| Section | Used | With growth | Small | Medium | Large | Rack slot numbers | Floor numbers, hand / crane |
|---|---:|---:|---:|---:|---:|---:|---:|
| Chest including shared stock | 60 | 66 | 238 | 183 | 121 | 181 | 115 / 23 |
| Core | 19 | 19 | 2 | 43 | 58 | 47 | 0 / 0 |
| Boosters | 58 | 76 | 106 | 120 | 116 | 122 | 119 / 39 |
| Both arms and shoulders, estimated | 24 | 32 | — | — | — | — | — |
| Head, estimated | 10 | 13 | — | — | — | — | — |
| Total | 171 | 206 | 346 | 346 | 295 | 350 | 234 / 62 |

Estimate 360 arm and 150 head numbers at 15 per column. Round growth up once per section, 10% for the chest and 30% for boosters, arms and head. The core is already split.
At −21.65 the 25 pitches per side and three per end give 318. Keep 156 lower pitches. Even using end walls and beds, 206 exceeds 162 by 44. Each 0.80 m step adds 12. Three steps leave eight short. Four give 210 at −24.85, leaving four spare.
Turn the two hip end pitches onto 4E at 7.45–9.05. Carry the reserved ends of 1 and 5 to the new wall. Keep the side stock and all calf pickups, landing gaps and knee reservations. Retire the three old chest and pack columns on 5W at 5.85–8.25 as their loose stock arrives.
Give the arms 2E at 10.65–24.25 and 2W at 13.05–18.65. Give the head the rest of 2W and the end. Keep growth for arms behind both sides of 1, head on the end of 3, chest on 6E and its end, boosters on 4E, 5 and ends 4 and 6.
Racks are 0.60 deep on 4.05 centres, leaving 2.85 clear. The opening is 3.20 high. Bridge one to four pitches between 40 mm posts. No front crosses a post. The top pickup limit is 2.10 including a 60 mm plinth.
Clear drawer width × height × depth is 135 × 60 × 85, 270 × 120 × 170 or 540 × 250 × 350 mm. Leave 3 mm between pieces and 15% free height and capacity. Use the smallest drawer that fits the entire quantity.
Give each slot 30 mm all round. Stand long stock upright or along the aisle. Turn thin plate carriers to show 80 mm of broad face or show the whole face. Feed repeats to one marked pickup per number from separate stops on the same run. Pull high floor carriers down to picking height.

## Walks from stock
Aisles 1–6 run at x 10.175, 6.125, 2.075, −1.975, −6.025 and −10.075. E and W name the side. Returns are the longest in metres for each list, in order, via a 0.75 wide strip. Bold exceeds 35. Floor transfers and final fastening are separate.
| Face and depth | Lists | Main work edge | Return |
|---|---|---|---|
| 2E 4.25–7.45 | Core door | Bench 4 | **49.69** |
| 2W 8.25–10.65, 10.65–13.05 | Coils, heart | Benches 1, 2 | **60.45, 60.34** |
| 3W 8.25–15.45 | Shell, ring | Rig, bench 3 | **55.95, 67.03** |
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
- Take the core axis from (3.25,1.30,13.255) to 1.44 then 18. Cross to x 13, go to z 28.80, lower to 13.35 and approach to 28.55. Ride 3.95 east and 2.15 forward. Galleries clear by 0.238 and the nose by 0.145. Return the yoke at 19 via z 18 to (8.4,20,18), clearing the chest by 0.250.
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
- Fit a tilting catch on the 0.90 × 0.55 × 1.30 post for the 0.80 × 0.25 × 0.80 door, and sliding guides on 0.90 × 0.65 × 0.35 bench nests.
- Give the 1.2 × 1.6 × 0.4 yoke two sliding pickups and a bridge lock.
- Fit pull-down carriers on the 3.5 high C beds and 4.2 high P beds, rolling toes on the 3.22 beam bed and 2.40 pack bed, and dividers on the 1.9 deep B beds.
- Fit locking wheels on a 1.4 square inverted engine cart rated for 1.1 t with the joint ring at 0.45. Add a 1.75 turntable and a 1.9 square four-post nose stand.
- Fold the trestles against the 6 × 1.2 service bed. Give its travelling hoist a 0.25 t allowance for chamber, fans and 60 kg armour. Confirm loads before rating.
- Fit four padded props, folding dogs and a latch runner on the 5.98 × 1.71 insert for the 3.04 high frame.
- Fit pivot feet on the 4.5 × 4.3 insert for two 1.9 wide top saddles. Give each 1.58 × 1.53 bell cradle three rollers and a lock.
- Fit sliding outriggers and folding rails to the 2.4 × 4.3 frame deck and 1.2 square rides. Keep the deck level through yaw.
- Give the rack frames drawer slides and numbered stops. Fit adjustable pads on the 1.25 × 2.76 × 2.96 thigh stands and 4.32 × 1 × 3 front frame.

Run `python3 design/game/workshop-upper-body/plan.py` to check and redraw. Use `--runs` for allocations and `--homes` for every stop. The boxes do not prove meshes, structural strength, reel bends, carrier travel, boarding, rope sweeps, final nesting, carrying turns, reach or comfort. No game or player trial was run.
