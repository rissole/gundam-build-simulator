# F6: room for the whole robot, from the start

Design only; nothing was run in the game. Sums: [F6-storage.py](F6-storage.py). Part counts and armour areas are F3's and F5's estimates (±30%),
with the changes below. World metres: x east, z toward the gantry. "The back wall" is the wall behind the parts hall, at z -8.85.

**The design**
1. **The one parts hall gets deeper.** The back wall opens and all six aisles run on for 12.8 m under a low roof (7.2 → 20.0 m long). Today's
   shelves stay where they are at the front. Each new half belongs to one or two later sections, with its name over it.
2. **Big armour goes where the crane reaches:** the calf's on top of the hall's front shelving, where the first shells already stand; the rest in
   planned rows on the floor its section's ready-made delivery gives up.
3. **The core has no room of its own.** Its six columns come first in aisle 3's new half, straight ahead of the rig it is built on.

![Before, after and section](F6-plan.svg)

## 1. Room for everything at once

12 columns are free today; 16 more on each side of six aisles add 192: **204**.

| Section | Columns (+30%) | Running total, prototypes gone (+30%) | Home at the estimate | Home at +30% |
| --- | --- | --- | --- | --- |
| Leg drives: knee cylinders, engines (L4, L5) | 17 (23) | 17 (23) | aisle 1 | aisle 1 |
| Rest of both legs | 21 (28) | 38 (51) | aisle 5 | aisle 5 |
| Core, with its pressure door | 6 (8) | 44 (59) | aisle 3 | aisle 3 |
| Chest and cockpit | 44 (58) | 87 (116) | aisles 3, 4 | aisles 3, 4 |
| Backpack | 27 (36) | 112 (150) | aisles 4, 6 | aisles 4, 6 and one column in 5 |
| Both arms | 35 (46) | 135 (184) | aisle 2 | aisles 2, 1 |
| Head | 12 (16) | 138 (191) | aisle 6 | aisle 6 |

At the estimate 66 columns stay empty, 13 at +30%. 12.8 m is the shortest depth at which every section still finds a home at +30%.

**Assumed for the user's changes of 2026-12-25** (T1 and BP1 settle them; change the numbers at the top of the script and rerun):
- Chest 4.80 × 3.8 × 4.32 m: shelves and armour grow with its outer surface, by 18% (37 → 44 columns, 30 → 36 m²).
- Backpack 3.4 × 1.6 × 4.2 m (was 2.4 × 1.0 × 2.8): armour grows with its surface (8 → 18 m²), shelves by half (18 → 27).
- Core: one panel rack (2 columns) for the round door, 0.94 m at most.
- F3's leg parts too long for a shelf but light enough to carry (LG-452, LG-503-L, LG-510, LG-506-B) are now counted on shelves.

**Not yet broken down?** Its new half stands empty with its name over it. Its parts arrive when they are made, and the prototype stock goes then.

**Why not an upper storey.** Over the whole hall it holds 126 columns before the stair is cut in, 138 with today's free ones: just the estimate, and 53 short at
+30%. Its floor would also cover the tops where the calf shells and the engine cradle stand for the crane. Torso parts would be 11 to 12 m further away, over a stair.

## 2. Where each kind goes

- **Hand parts:** the one hall, one section to a place. Leg drives go in aisle 1, not the legs aisle, because they are built on the workbenches: 22 m away
  instead of 35 to 40.
- **Calf armour (crane):** two places on each of four shelving tops, each about 2.9 m long.

| Shelving between aisles | Front, z -2.75 | Back, z -6.0 |
| --- | --- | --- |
| 5 and 6 (x -8.05) | outer shell (built) | **LG-440 (-8.05, 2.82, -6.0)**, as `swarm/L3` has it |
| 4 and 5 (x -4.0) | inner shell (built) | both front plates LG-400, one above the other |
| 3 and 4 (x 0.05) | keep empty: the ride platforms land here | keep empty |
| 2 and 3 (x 4.1) | right inner shell | both shrouds LG-420, one above the other |
| 1 and 2 (x 8.15) | right outer shell | right engine cradle |

- **Front thigh plates LG-200:** upright on one frame at the east end of Leg parking, centres (21.84, 19.9) and (24.0, 19.9), 11 m from their hips. The frame
  closes up to the crane column's foot, so it adds no free-standing item.
- **Right calf hatches:** upright on aisle 5's new end wall.
- **Later armour:** 1.2 m deep rows, plates on edge (m², estimate; a row counts as 80% usable).

| Armour | Needs (+30%) | Rows give | Where |
| --- | --- | --- | --- |
| Chest and backpack | 53 (69) | 61, or 76 without the finished chest's stand | Assembly stores, grown east into the empty corner beside the gantry |
| Arms | 20 (26) | 32 | staging, once the cassette and right arm store go |
| Pauldrons | 14 (18) | 18 | Module stores, and the strip beside the parked leg rig |
| Head | 7 (9) | 10 | Module stores, where its five stores stand |

- **Finished chest and backpack** each keep a stand: 5.98 × 3.8 m at (-7, 27.5) and 3.4 × 1.8 m at (-7.15, 35.8). The backpack's can grow to 6.4 × 4.4 m if the
  two rows beside it stop at z 33.6, for 9 m².
- **Why no core room:** the finished core leaves by crane, which can't reach under the low roof, and its shelves are only six columns.

## 3. Getting there and back

- **One floor, no stairs.** A two-handed part is walked out along an aisle 2.85 m wide, as today.
- **Finding it:** the manual's cone over the bin, the section's colour on the floor strip, and a second aisle header where the new half starts. It shows under
  the first header from up to about 14 m in front of the shelving. That is one name per new half and no other new text.
- **Armour on top:** the crane ride from the console, as for the calf shells.

| One way, metres (2.8 m/s walking) | Mean | Farthest | Middle of that aisle today |
| --- | --- | --- | --- |
| Leg drives ↔ workbenches | 22 | 25 | 14 |
| Legs ↔ leg rig | 35 | 39 | 26 |
| Core / chest / backpack ↔ module rig | 21 / 27 / 30 | 22 / 32 / 33 | 16 / 16 / 17 |
| Arms ↔ limb bay | 27 | 31 | 15 |
| Head ↔ module rig | 20 | 22 | 22 |

The cost is about 4 s more each way than the middle of today's aisles.

## 4. What moves

- **Shelves:** only the 10 bins on today's six end walls, each to the first new places on its own aisle's east side. The other 68 stay.
- **Fixed points, rigs, gantry, today's crane trips and ride platforms:** none move. No trip goes further back than z -8.35.
- **Zones:** the parts hall grows back to z -21.65; Assembly stores grow east to x 4.5 (z 26.5 to 38.85) when the chest is built by hand.
- **Later, with their sections:** the pauldron stands and head stores go. F3's bin shuffle in aisle 5 for the core is no longer needed.
- **Free-standing items (limit 85):** the longer hall is still one item. In build order the rows never outnumber what goes, if the finished chest and backpack
  stands each get one foot frame, like the thigh plate stand's.
- **Code and tests to change:** `parts_hall()`, the wall and floor boxes and `INTERIOR` in the generators; the back wall in `hangar_dressing.gd`; `layout_limits.gd`
  (the interior is no longer a rectangle, and it must still see the old wall behind staging); `parts_hall_test` (section names). No stage starts on a moved spot.
- **Frame cost:** the room itself is a few dozen plain boxes and one shadowless lamp an aisle, since empty shelves draw only their frame. The parts cost the same wherever
  they stand, but nothing hides them behind a wall today. If a frame check shows a drop, let the wall and shelving hide what is behind them.

## 5. Build slices

1. **Aisles 1 and 5 go deep: room for L4 to L9.** 64 new columns for a need of 38 (51 at +30%). Each gets its own opening (4.05 m wide, 3.2 m high) and side walls,
   from a list of deep aisles that later slices only add to. Two bins move: FA-105 with FA-401-L, and LG-512.
2. **The other four aisles go deep,** with their names up: every section has its room. The side walls between them go; eight bins move.
3. **With L7 to L9:** the front thigh plate frame and the right leg's places on top. The right shells must cross at 7.7 m, not 7.1, to clear the foot clamp's portal.
4. **With each later section:** its ready-made delivery goes, its rows and foot frames come. Chest and backpack rows wait for T1 and BP1.

**How to build slice 1:** give a deep aisle's `back` face a new place on the east side, so no other bin shifts, and add each new half as its own entry in `sections`:
`_aisle` then draws its header and floor strip. L4 and L5 list their bins there.

**Positions, all from z -8.25 going back**

| Packet | Place | Bays: z, parts |
| --- | --- | --- |
| **L4** | aisle 1, west side (x 8.15 to 8.75) | large, to -9.85: LG-341, LG-343. Large, to -11.45: LG-346-A, LG-346-B. Large, to -13.05: LG-353. Shelves, to -13.85: LG-340, LG-345-A, LG-345-B. Cabinet, to -14.65: the 11 small types |
| L5 | the same side, then the east side | large, to -16.25: LG-451, LG-455-B. Panel, to -17.85: LG-441. Shelves, to -18.65: LG-450, LG-453, LG-455-A. East, large, -9.85 to -11.45: LG-452. East, cabinet, to -12.25: LG-454, LG-506-A |
| L3, L6 | aisle 5, west side (x -8.05 to -7.45) | large, to -9.85: LG-444. Long, to -12.25: LG-503-L, LG-510. Long, to -14.65: LG-506-B |

## Not proven

- Every part count after the legs, and all armour areas. Chest and backpack armour at +30% fits only if the finished chest's stand goes.
- Trips were swept as coarse boxes, without the landing at the rig. **LG-440's ride platform comes within about 0.05 m of the crane column at (-12.5, -7)**: L3 should check it.
- LG-200's ride platform and way in at the gantry (L8), and lifting the upper of two stacked plates.
- The look of long aisles under a low roof, light in the new half, and frame rate.
