# Review 08a r2: FA-02 ankle core after the r1 fixes (b69cb57)

Same reviewer as r1, 2026-12-22. Snapshots: `git show b69cb57:` of `foot-fa02.blend` and `actuators.blend`. Renders are headless with square pixels. Scratch evidence is in `scratchpad/reviews/foot-08a-r2/`: `sheet_r2.png`, the `c_*.png` renders and the `rc/` scripts. Units are mm, left foot, +X inner, +Y forward, +Z up.

**Verdict: accepted at 4.** All five r1 fixes are in and measured. The notch deviation (Y 170 rather than 220) is correct. Nothing must be fixed.

| Part breakup (player) | Engineering / credibility | Kit finish | Match to spec | Installed fit / service | Game asset |
|---|---|---|---|---|---|
| 4 | 4 | 4 | 4 | 4 | 4 |

## Fix by fix

1. **A's keeper (option a): done.**
   - The FA-103 port is Ø92: bore r 46.0 at X −655 and −630, chamfered to r 47 at the outer face.
   - The lug underside is at Z 460.2, which gives **33.8 mm of steel** under the bore and 20 mm over the rail.
   - B's tap is now at Z 1032, 32 above its axis. Only one Ø12.4 tap record remains, and the old hole is filled (the ray from the tap runs solid to Z 1090).
   - Both FA-222-A keepers reach **r 44.0**, the washer r 43.8 and the screw head r 42.1, against the r 46 port.
   - `ankle_hardware_check`: A's pin set goes −X 1200 clear with armour off, and so does B's.
   - The 0.8 mm tap-to-bore wall is now on both A and B (measured: 1025.8 against 1025.0 on B, 514.2 against 515.0 on A). It is recorded in NOTES under Open.
2. **B rides in with the actuator: done.**
   - K08 now holds only C. D02 carries B, its two M24 × 70 bolts and the 19 socket, with access +Z and −X. The notes describe the bench rod pin, the 160 mm slide, the 12 mm key drop and the base pin last through the port.
   - D01 now says the clevis hangs under the pad, eye at (−540, 850, 540), bolts up from below (−Z).
   - `ankle_hardware_check` walks the path: 0.74° tilt with a 7.7 mm slide, then +u 160, then +Z clear for 528 mm, stopping at the LG-410 calf shell at 538. This agrees with my r1 result.
3. **Upper plate: done, and the deviation is correct.**
   - The outer notch edge is X −590 up to Y 170 and **X −632 from Y 175 to 409** (ray scans), then the existing −700 relief.
   - My own lift test of FA-401-L against every ring-posed core and hardware part, over 0–500 mm:

     | Pitch | Closest part | Clearance |
     |---|---|---|
     | −20° | B's keeper screw H-12030__030 | 5.8 mm, at 430 mm of lift |
     | −20° | B | 9.8 mm |
     | 0° and +20° | FA-208 lands | 10.0 mm |
     | 0° and +20° | Cap heads | 10.7 mm |

   - The author's reason holds: at −20° B swings back to Y 180, so a notch starting at 220 would clip it.
   - The plate keeps an 81–98 mm strip outboard of the notch.
   - `foot_fix_check` now lifts past the actuator, B with its ring hardware, and the rear hardware: clear 500 mm at −20, 0 and +20°. PASS.
4. **FA-208: done.**
   - 30 mm lands reach X ±580 (bounds X 535…580, Y ±122) with Ø46 spot faces. The washers sit at 560…564 and the heads end at **±579.3**, which `c_pitch_joint` shows as recessed.
   - The cheek taps are 50 deep (present at X −505). Bolt tips stop 4 mm short, at 504 against a hole bottom at 500.
   - Edge to edge, the taps stay 32 mm from 07a's Ø22 holes and clear the counterbore.
5. **Materials: done.**
   - FA-204…207 are K.Steel.
   - The shared H-24070 mesh is all K.Steel per face (11,296 mm², one slot, 16 users).
   - No K.Bronze is left in the ankle collections.
   - Finish data (COLOR_0, Detail, custom normals) is intact on every edited part. FA-103 keeps its weighted-normal modifier, as in r1.

## Regression checks (rerun on the snapshot)

- `ankle_sweep`: 861 poses, no failures.
  - P 671.163–799.534 within 640–860; R 496.481–615.196 within 480–640.
  - Compared with r1, the only drops are rear-hardware gaps that were already 110 mm or more, which shrank by 3–8 mm as the FA-208 lands grew.
  - Upper plate to the rear hardware is still 30.4.
- `ankle_hardware_check`, `foot_fix_check` (pitch to the plate 15.0, to the cradle 10.5) and `wiring_check` (32/32, ring 37.0, shin plug 43.1): all PASS.
- Ids: all 57 match `identity-map.csv` (glb, owner, partner seat and axis, extras). Motion groups are unchanged and correct.
- Triangles: core 16,188 (A 1,720, B 1,704). Hardware 28,784 → **19,752**: bushings and washers 384 each, FA-208 1,838, FA-209 1,292, FA-222-A 288.

## Scores

- **Part breakup (4):** the slotted keeper is gone, and B joining the actuator sub-assembly is a natural build beat.
- **Engineering / credibility (4):** service now works on the foot, and the caps are recessed as specified. The 0.8 mm hidden tap wall stays as a recorded compromise.
- **Kit finish (4):** dark ankle, steel fasteners, no bronze.
- **Match to spec (4):** FA-208 now matches "recessed heads"; the roll counterbores were approved in r1.
- **Installed fit / service (4):** every path is clear and every check passes.
- **Game asset (4):** ids clean, hardware down by 9k triangles.

## Must-fix

None.

## Optional

- The 0.8 mm keeper-tap wall (A and B): a Ø100 port with taps at r36 gives 4.8 mm, but needs A's ear extended about 10 mm down. Untested.
- D's keeper tap Ø12 → Ø12.4 in 08b, and run the same seat and removal walk for the roll actuator (D03, C/D).
- D02 still lists K08 as a prerequisite. That is harmless, now that K08 is only clevis C.
