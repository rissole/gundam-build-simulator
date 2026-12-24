# Review 08a r1: FA-02 ankle core (Astra f27828d + Opus 6e5e760)

Fresh reviewer, 2026-12-22. Snapshots: `git show 6e5e760:` of `foot-fa02.blend` and `actuators.blend`. Renders are headless EEVEE with square pixels. Scratch evidence is in `scratchpad/reviews/foot-08a/`: the `c_*.png` renders and the `rc/` scripts. Units are mm, left foot, +X inner, +Y forward, +Z up, C (0, 0, 1000).

**Verdict: fixes first.** The ring, the adapter, the clevises and both pin stacks are well built, match the spec, and sweep clean over 861 poses. Service fails in three places: A's keeper can't come off, the pitch actuator can't be seated or removed while B is bolted, and the upper plate's lift hits B. Two material slips also need correcting.

| Part breakup (player) | Engineering / credibility | Kit finish | Match to spec | Installed fit / service | Game asset |
|---|---|---|---|---|---|
| 4 | 3 | 3 | 4 | 2 | 4 |

## Decisions asked

### 1. A's keeper: take (a)

**Option (b) has no path.** I tested the unit of A, its pin set and the pitch actuator, with B's pin out and A's bolts out:

| Moves tried | Result |
|---|---|
| −Y, rod at neutral | The rod-eye hardware H-12040__004 hits B after 20 mm |
| Rod retracted 77 mm (to the 640 limit), −Y 150 | Clear |
| Then +Z | The rod-end cap FA-511 hits B after 10 mm |
| −Y 200 | FA-510 hits FA-103 at 160 mm |
| ±10° swing about A's pin, then −Y | Blocked by B or FA-103 at 45–80 mm |
| +Z with A's pin still in | FA-103 at 16° |

Making (b) work would mean unbolting B as well. That turns removal into a three-part bundle whose first moves conflict: A has to go −Y under the pad, and B has to go +Z off its 10 mm key.

**The actuator needs B unbolted in either option** (new finding, see fix 2). With both pins out and B bolted, nothing I tried got it out:
- neutral pose, rod at 0 and −77, swings of ±6 and ±10° about A, legs along +u then +Z;
- ankle pitch φ −10 and −20, then lifting.

All were blocked by B, A or FA-103. φ +20 can't even be reached, because B meets the rod eye.

With B unbolted and riding on the rod eye, a path clears:
1. Tilt 0.74° about the base eye and slide 7.7 mm along +u, so that B rises 12 mm off its key with no Y motion.
2. Move +u 160.
3. Lift +Z. This is clear for 538 mm of rise, then B meets the LG-410 calf outer shell.

That route needs pin A out on the foot, so it needs the port. That is option (a).

**Option (a), as built and checked:**
- **Port size.** The keeper set reaches r 55 today (FA-222__001 55.0, washer 43.8, screw head 42.1), against the Ø76 bore's r 38. With a round-hole keeper and both taps at 32, the reach is r 44, which clears a Ø92 port by 2 mm radially.
- **Ligament.** The ligament under the bore drops from 34 to 26 mm. Grow the in-plane lug from r72 to r80 to restore 34 mm. That leaves 20.0 mm to the FA-100 rail top (measured), and the lug stays flush with both longeron faces, so no X clearance changes.
- **Keeper.** Moving B's tap from 41 to 32 lets FA-222-A use a round hole and removes the slot, which existed only to serve both offsets.
- **Known compromise.** A tap at 32 leaves **0.8 mm** of wall to the Ø50 pin bore (measured Z 514.2 against 515.0) and 5.8 mm to A's lower ear edge. Option (a) copies the 0.8 mm onto B. It is hidden, but it isn't credible steel, so record it in NOTES.
- **Untested alternative.** A Ø100 port with taps at r36 would give a 4.8 mm wall, but needs A's ear extended about 10 mm down.

### 2. Roll span: confirmed

| Quantity | My measurement (actuators.blend) | Author's figure |
|---|---|---|
| Required span, ρ +10…−10 | 496.48–615.20 | same |
| Closed hard stop | 479.6, 78 mm retract (nut FA-517__002 to W-12__1007/1008) | same |
| Open hard stop | 667.6, 110 mm extend (H-12040__1005/1006 to FA-529__003/FA-519__002) | 666.9; I stepped in 1 mm |

- The usable range is 480–640 per the spec, which leaves margins of 16.5 / 24.8.
- My rerun of `ankle_sweep.py` shows R 496.481–615.196 within 480–640 and P 671.163–799.534 within 640–860: 861 poses, no failures, matching `sweep.txt`.
- Roll span depends on ρ only, because both eyes pitch together.

### 3. Edits outside the brief

- **FA-200 roll-boss counterbores Ø134 × 15: approve.** In section, the counterbore runs Y ±360…375 inside the 200-wide boss, leaving a 33 mm wall. The head shoulder bears at ±360, as the spec intends, and it matches the counterbored pitch heads. That is better than trimming Astra's boss.
- **Keeper taps Ø12 → Ø12.4: approve.** It is a modelling clearance for the 24-sided bore, and D needs the same in 08b. Note that it takes A's wall from 1.0 to 0.8, as above.
- **FA-208 heads proud to X ±589.3: reject.**
  - The spec says the caps use "30 mm mounting land … with recessed heads". FA-209 has that, FA-208 does not.
  - When the upper plate lifts, it passes the four heads at **0.7 mm** (the notch face is at X ±590, measured at 240 mm of lift).
  - Build the author's spot-faced 30 lands: heads at ±579.3, lobes r85–133, which clear the r78 pin head.

## Usual review

**Part breakup (4).**
- The families match parts.md: FA-200/201, FA-220-A/B/D, pins 202/203, bushings 204/205, thrust washers 206/207, caps 208/209, eye pins 221-A and keepers 222-A.
- Each is a readable build step, and BA01 bench steps are set on the adapter, D and FA-205.
- The slotted keeper is the one hack, and option (a) removes it.

**Engineering / credibility (3).**
- The pitch stack (120/150 bushing, 10 mm washer gap, 25 mm head in a counterbore, keyed cap) and the roll stack read like a real trunnion.
- The bolt pairs below the axis are justified by the FA-103 overhang.
- Clevis A hanging under the pad with bolts upward is believable in `c_clevA_in`.
- It loses a point for:
  - the 0.8 mm tap wall;
  - the proud pitch-cap heads;
  - an actuator that can't be seated with its clevises bolted.

**Kit finish (3).**
- Every mesh carries finish data (COLOR_0, Detail, custom normals), the chamfers and pockets read well, and the ankle reads dark.
- Slip 1: K.Bronze on FA-204, 205, 206 and 207. The thrust-washer rings show from above through the ring opening (`c_core_q`, `c_core_only`), against the no-visible-bronze rule that the 07c fix applied.
- Slip 2: the shared `H-24070` mesh has its head faces in K.Frame: 3,796 of 11,296 mm², per-face. This dates from 09La (16 users), and it makes A's, B's and D's bolt heads dark (`c_clevA_in`). Fasteners must be K.Steel.

**Match to spec (4).**
- Measured bounds match the spec and brief: the pitch and roll stacks (X/Y positions and sizes), the eye pins (Ø50, X −470…−606), the ears (35 mm around a 60 mm eye), the ring outline and the adapter flange and key.
- The roll bosses deviate (±375 against ±360), and the counterbores resolve it.
- The FA-208 heads deviate from "recessed".

**Installed fit / service (2).**
- `ankle_hardware_check` PASS, `foot_fix_check` PASS (plate lift at +20: clear 500 mm) and `wiring_check` PASS (32/32, ring 37.0, shin plug 43.1), all rerun on the snapshot.
- Failures:
  - A's keeper (decision 1).
  - The actuator seat and removal path with B bolted (fix 2).
  - The upper-plate lift: FA-401-L lifted +Z overlaps B's outer ear, eye pin FA-221__002 at 270 mm, keeper at 320 and screw at 340. The overlap region is X −626…−590 over Y 268–320 (`c_plate_lift300`). `foot_fix_check` tests the lift only against the pitch actuator.
  - The FA-208 heads at 0.7 mm.
- The B and D eye pins pull −X clear with armour off, A slides −Y 150 then lifts, and the ring and adapter lift as units with their bushings.

**Game asset (4).**
- Core: 16,108 tris. Hardware: 28,784 tris in 52 instances on 15 meshes, with identical copies sharing meshes.
- Ids: all 57 match `identity-map.csv`. That covers the glb column, owners, bolt/washer partner seat and axis, and every required extra.
- The other 52 map rows that point at these GLBs belong to 08b and later passes.
- Motion groups are right: A, the pitch pins, washers and caps, and FA-221__001 are rear; B, the roll pins, FA-204/207/209 and FA-221__002 are ring; D and FA-205 are adapter.
- Later, for FPS: the eight hidden bushings and washers carry 1,024 tris each (8.2k in total), and the caps carry 2.3k / 2.7k each.

## Required fixes

1. **A's keeper (option a).**
   - Open the port Ø76 → Ø92 and grow the lug r72 → r80 (34 mm under the bore, 20 mm over the rail).
   - Move B's keeper tap 41 → 32 and give FA-222-A a round hole.
   - Record the 0.8 mm tap-to-bore wall in NOTES.
2. **Pitch actuator seat and removal.**
   - Move FA-220-B and its two bolts out of K08 into D02: the rod pin and keeper go in on the bench, B is bolted to the ring on the foot, and A's pin goes in last through the port.
   - The path is the B key lift (0.74° tilt and 7.7 mm slide), then +u 160, then +Z. Add it to `ankle_hardware_check`.
3. **Upper plate.**
   - Extend FA-401-L's X −625 notch step back to Y 220, opened to X ≤ −632, so that B's ear, pin head, keeper and screw clear its lift.
   - Add B and its pin set to `foot_fix_check`'s plate-lift test.
4. **FA-208.** Build the spot-faced 30 lands (heads at ±579.3) in place of the proud heads.
5. **Materials.**
   - Set FA-204, 205, 206 and 207 to K.Steel.
   - Set the head faces of the shared `H-24070` mesh to K.Steel.

Optional:
- D's keeper tap Ø12 → Ø12.4 (08b).
- build-steps D01 still gives the eye at (−540, 800, 480) and access −X. Change these to (−540, 850, 540) and bolts up from below.
- NOTES says all parts carry `holes`, but the pins carry none. That is harmless.
- Trim the hidden bushings and washers to 12–24 sides, and the caps to about 600 tris.
