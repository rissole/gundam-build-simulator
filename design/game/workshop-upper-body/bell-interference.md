# BP13 · Clearance of the two bell builds

Run `python3 -B design/game/workshop-upper-body/bell-interference.py` from the checkout with the generated BP13 layout and BP5 attachment. The calculation reads the layout, registered meshes, model collision nodes and [stock for both builds](bell-placement.md). It checks all six ring flights and both turnovers against the generated tasks. The first sealed bell stays on its saddle through the second build.

The script reads `models/rigs/bell-turnover`. Use `--rig` to point to another export directory. It prints the GLB and manifest hashes and checks that neither changed during the sweep.

## Second build

The BP13 layout SHA-256 was `bdb050213c1f8231b61712014a11d7589715c64bfacbb527a15358f8f40275a4`. The bed in the game matched the revised source GLB, SHA-256 `ab1564e2980febeecca6797eebf21c964a9bc62d2f7a325144bdd2dbb204097e`. Both generated mouth poses matched the pinned bed. The second build uses the same table support and separate controller, rig and left saddle. The crane calls the new destination “Left cradle”.

The two second-row small loads travel with the rider south over the empty first pads. Keep the platform at the lowered right seal stop. The second neck passes the second upper ring by 68 mm. The second upper ring passes the neck pad by 43 mm. The lower ring rides with the deck to the north and the lowered platform at the table. For Swap the upper and lower stands must be empty after exchange. The two corresponding trips are omitted in play. The clearance study includes the longer hand-built path with both loads flown.

Park the platform east again before lifting. Take the second bell west at pivot height 10 m, line up in Z and descend to (1.027999, 1.668702, 1.994017). The left fork leaves 38.49 mm to the intake stand on both descent and empty withdrawal. The right bell stays clear through the full pickup square, turn, approach and return. The second rider has at least 1.210 m to that parked bell during pickup. Both seals are within 1.308 m on the 1.40 m deck and the sight line clears the rail by at least 265 mm. See [handling](bell-placement.md#handling) for the two walks.

The same run checked 52 earlier and compact trips against the populated skid. Both compact Backpack flights cleared the occupied bed by 9.954 m. These are swept bounds and mesh measurements. No engine, rendered or player checks are implied.

## First turnover

The generated layout SHA-256 was `b8c04a3e8df21a35060ae77a863f90d4f4658042f899af696f2665acf0992289`. The two game rig GLBs matched the source exports. The turntable, six ring pads, chamber stools, existing rides and hand-authored restraints are unchanged. Distances use workshop metres with Y up.

1. Park the lowered platform at (10.30, .30) facing west. Leave by the east gate, turn south at X 12.50 and west at Z 1.65. Pass the empty foot rack on its west at X 9.25. Follow Z 3.43 west to the cradle. Stand at X .40 then 2.10 on Z 3.48. The walk from the ramp approach leaves 99 mm. Both engines must be off the bed. Finish every mallet stroke and park the mallet in its clip before raising the rails. The [bed check](../../../models/rigs/bell-bed/fit.md) includes all thirty stools and guides, clip and parked mallet. North and south rise clearances are 10 and 20.5 mm.
2. The rider boards at (8.25, 1.55, 20). The open attachment already hangs on the hook, with its pivot at (8.25, .95, 17.40) and the beam 2.80 above. Raise the beam to 7.50 before crossing to (7, 2.10). Centre within the 400 mm pickup circle at 1.25–1.50 above the final height, then descend vertically. The full capture square clears. Centred pickup leaves 20.65 mm between the dry bell and the open frame. The parked platform clears the fork by 180 mm. The hanger clears the future frame by 89 mm.
3. Lift the pivot to Y 10. Hold there through roll, yaw and rake. Travel west then north and descend vertically to (3.822063, 1.668665, 1.993701). In the generated route, the neck travels around the pivot during the turn. The layout test compares the actual loaded mouth to the bed GLB at all three axes, with a 0.002 mm position tolerance.
4. Open the jaws only once the dogs hold the load. Withdraw at the same tilt to pivot height 5.30 before returning the platform to the bed. Even an operator on the fully raised platform has at least 202 mm above their head. After [fitting the seal](bell-placement.md#handling) the south walk to the proof lap leaves 59 mm. The revolving envelope includes all 200 pieces, six extra millimetres at the seal and every angle. The first bell stays in place during the second flight. The compact backpack stays at least 9.954 m from the occupied bed throughout both loaded trips.

## Results

- All 52 rear and compact routes cleared the full skid. The closest was the spine foot rider at 120 mm. The compact backpack at pickup left 770 mm, the left and right pauldrons 779 and 2,899 mm. These checks concern the new stock and its supports only.
- Fly the empty beam at 7.5 m via the table and the west lane, reversing the three carry corners. All six approaches left at least 344 mm. Keep the gantry fronts stationary until the cable leaves their swing. The former diagonal from boarding toward (−3.2, 20) crossed the left wing near (5.04, 21.33). Loaded flight at 10 m and the unfastened return leave 29 mm to the plate under each pad. Other clearances under 100 mm are 57–84 mm to the adjacent plate, 79–84 mm to webs, 43–91 mm to neighbouring pads and 68 mm between the second neck and upper ring. Empty withdrawal clears by at least 214 mm.
- The BP-266 and BP-267 mesh holes each leave at least 0.27 mm around all 72 projected tube ends. The wall tongues clear the lower bore by 0.67 mm. These guided fits use the actual bearing surfaces. The load bears on its own pad, the neck bears on the table and the upper and lower rings seat on seals. The shared magnetic contact boxes overlap their own load by design. Backed feet, jaw and roller contacts follow [BP5](../rig-redesign/bell.md).
- With the trolley in aisle 5 and both engines parked, the drive out and back takes about 113 s at the nominal rates with a stop between strokes. The chassis including the control cap clears the leg rig by 64.8 mm, shelving by 91 mm, foot cradle rack by 91.6 mm and deployed cradles by 99 mm. The basket clears by 282 mm and the centred operator by 638.6 mm. Leaving the trolley at home obstructs the westward drive, with 379 mm overlap in the chassis sweep.
- Park east before each turnover. The hanger leaves 89 mm over the future frame. The first bell stays seated for the second build and return.

## Exported turnover rig

The sweep passed again with the revised pilot lamps in BP5 commit `5081b2aaa`. The SHA-256 hashes were `c56d977c0fed6f09bac60d882fd37fbddfaa3ee655c2a30780c52d83c08f3672` for `bell-turnover.glb` and `133111a1b20853141aabaa006df68849bc5ff0ce95884ca43fdede316c6e9a14` for `manifest.json`. Coordinates here are workshop metres relative to the gimbal pivot.

With all 199 parts through b11 seated, BP5's `fit.md` records clear sight to all four lamps at both eye heights with the jaws open and locked. The far lamp clears BP-275__005. The deck, fork and withdrawal gaps below stayed unchanged.

The first hub at (−0.55, 1.45, 1.88) put a grip inside the inboard rail collider. The raised hub at (−0.55, 2.05, 1.71) seats its strut 21 mm into the bridge at the centre section. The shared rail and other rides stay unchanged. The approaching deck clears the pins by 39 mm at the floor and 29 mm at the rail. The whole geared arc keeps that 29 mm rail gap. At eye heights 2.23 and 2.25 m, 558 rays to the three grips cleared the deck. The furthest grip was 0.858 m away. The near pickup throat, four pilot lenses and two near magnets were also clear of the deck. BP5's `fit.md` checks sight through the rig itself, grip projection, eight pad contacts and bearing travel.

| Gap in mm | Right | Left |
| --- | ---: | ---: |
| Loaded bell to saddle bases | 80.00 | 79.75 |
| Empty collar to saddle bases | 91.13 | 90.84 |
| Open bore to dry bell on inclined withdrawal, raw | 20.37 | 20.35 |
| Outer fork to dry bell on withdrawal | 64.36 | 63.91 |

The left fork passes the intake stand with 38.49 mm remaining on descent and empty withdrawal. The earlier estimate at the collar was 95.8 mm and missed this longer fork. Both keyed final axes match the cradles. Jaw entry, spread, locking and release use the swept bounds of all four exported poses. During the turn at 10 m, the sphere encloses the moving load, roll and rake. The outer fork has its own slew envelope.

## Limits and live checks

Straight swept boxes and angular envelopes are conservative. Platform turns subtract the maximum travel between a sample and the nearest checked orientation. External gaps include 1 mm margin. The starting height of 1.55 applies only to this attachment. The check assumes the hook carries the open frame and keeps the magnetic pads 1.20 below the beam. Internal bearing fits and intentional contact with load, table and cradle are separate BP5 and bed checks.

Live stages still need pickup and guided seating, the trolley, platform and ramp, the actual rider view and control reach, both wing stops, obstruction and recovery, unfastened returns, retention and reload. Recheck the earlier rear trips and compact delivery in their own stages. No rendered review or player verdict.

[Current shift](../handoff/swarm/board.md#current-shift) · [Dispatch and recovery](../christmas-swarm-plan.md#dispatch-and-recovery)
