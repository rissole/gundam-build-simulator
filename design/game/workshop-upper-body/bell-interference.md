# BP7 · Clearance of the two bell builds

Run `python3 -B design/game/workshop-upper-body/bell-interference.py` from the checkout with the active BP7 layout and BP5 design. The calculation reads the layout, registered meshes, model collision nodes and [proposed second set](bell-placement.md). It checks the three active routes against their source and projects the same work for the second bell. There is no stock refill.

The script reads `models/rigs/bell-turnover` when present. For a separate BP5 checkout alongside BProute, run `python3 -B design/game/workshop-upper-body/bell-interference.py --rig ../BP5/models/rigs/bell-turnover`. It prints the GLB and manifest hashes and checks that neither changed during the sweep. Without either source it prints a warning and runs the earlier estimates only.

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

Straight swept boxes and angular envelopes are conservative. Platform turns subtract the maximum travel between a sample and the nearest checked orientation. External gaps include 1 mm margin. The shared 30 mm collision floor clears the boarding floor by 5 mm before margin. The visual hanger drops extend 65 mm below it at the standard 35 mm boarding height. Raising boarding to 101 mm would clear those mesh tips if the boarding step is rechecked.

Assume the bridge waits at the table, with 1.2 m from the pads to the beam. The provisional fallback used 60 mm square stiles, retracted blades and catches, a sector at Z 2.18 m and the specified 1.34 m turning envelope. Use the export for the deck, fork and inclined withdrawal checks. Internal bearing fits and intentional contact with load, table and cradle are separate BP5 checks.

Live stages still need pickup and guided seating, the trolley, platform and ramp, the actual rider view and control reach, both wing stops, obstruction and recovery, unfastened returns, retention and reload. Recheck the earlier rear trips and compact delivery in their own stages. No rendered review or player verdict.

[Current shift](../handoff/swarm/board.md#current-shift) · [Dispatch and recovery](../christmas-swarm-plan.md#dispatch-and-recovery)
