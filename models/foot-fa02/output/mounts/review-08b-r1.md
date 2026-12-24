# Review 08b r1: FA-02 ankle mounts and stops (0a0e182, 129f65f, 2ba9e39)

Fresh reviewer, 2026-12-22. Snapshots: `git show 2ba9e39:` of `foot-fa02.blend` and `actuators.blend`. Renders are headless with square pixels. Scratch evidence is in `scratchpad/reviews/foot-08b/`: `sheet_m.png`, `sheet_e.png`, `author_sheet.png` and the `rc/` scripts. Units are mm, left foot, +X inner, +Y forward, +Z up, C (0, 0, 1000), H (0, 1340, 350).

**Verdict: the models are accepted at 4.** Two documentation fixes are required before 08b closes: a bearing rating in the spec, and stale build-step text and access directions. No model changes are needed.

| Part breakup (player) | Engineering / credibility | Kit finish | Match to spec | Installed fit / service | Game asset |
|---|---|---|---|---|---|
| 4 | 4 | 4 | 4 | 4 | 4 |

## Decisions asked

### 1. C's reversed pin: accept

**Brief layout fails.** With the head on the +axis side, the pin can't go in or come out at neutral pitch:
- The pin spans −54.5…+52.5 along the axis about the eye, so it has to travel about 101 to clear both ears.
- From the +axis ear face, rays at the head's r 24 meet FA-103 at **96.3**. Take off the 6 mm head and that leaves about 90 of travel.

**Reversed layout works.** I walked the pin set along −axis with the actuators *and the roll branch in place*:
- It reaches FA-606__002 at 173 mm.
- After 105 along −axis it leaves **−Y 1000 clear**.

So service doesn't even need the branch off, which is better than the NOTES claim.

**The new tap in the −axis ear is sound.** It leaves 5.7 mm of wall to the Ø40 bore and 60 mm to the solid edge. Astra's +axis tap is filled: a ray meets the solid face, then the inner face 24.2 mm on.

**Reject the relief pocket.** It would cut at least 15 mm into FA-103's inner wall to buy back 11 mm of travel, and gain nothing over the reversal.

**The manual must show the change** (fix 2 below): C's pin now goes in from the inner, lower side.

### 2. Roll eye misalignment: credible, but the spec must rate the bearing

**Measured misalignment.** The sweep gives base 3.106° and rod 7.348° at the roll extremes (pitch adds none).

**Why it matters.** This is built into the geometry, because roll turns D's pin axis against C's. It is not "small mounting misalignment" as actuators.md puts it. Common Ø40 radial spherical plain bearings tilt roughly 6–8°, so 7.3° is credible only with a stated rating.

**Tilt also uses up the ear play:**
- At ρ +10 the rod eye housing comes **0.42 mm** from D's ear.
- At ρ −10 the base eye housing comes **0.64 mm** from C's ear.
- That is out of a nominal 2 mm.

**Spec line to add:** FA-526-B, tilt at least ±8°, with an inner ring wider than the housing (or ear-face spacers) so the housing can't reach the ears.

**Model:** fine as it is. The sweep holds C's and D's pins to their housings at 2.3 / 5.0 mm, and the rigid FA-526 crossing its pin is hidden inside the eye.

### 3. M12 × 30 keeper screws in 25 mm ears: OK

- The washer is 2.5 mm and the keeper 10 mm, which leaves 17.5 mm of thread engaged. That is 1.46 d in steel, which is enough.
- The tips stop 6.6 (D), 7.2 (C) and 7.5 mm (E, F) inside the ears, so no screw reaches the eye gap.
- The 30 mm drills pass through the 25 mm ears. That is a through-tapped hole, which is acceptable.
- Optional: set the hole records' depth to the ear thickness, or mark them through, so that later tools don't assume a blind 30.

## Usual review

**Part breakup (4).**
- The families match the spec: FA-220-C/E/F, six FA-230 blocks (each with tongue, land, two M24 × 70 on 80, and a contact nose), FA-221-B ×4 and FA-222-B ×4 (round hole, r 24 head).
- Stops A, B, E and F hold the rear and forefoot; C and D hang under the ring ears.
- Each reads as a separate build step.

**Engineering / credibility (4).**
- **Stops.** All six are **0.500 mm** from their moving faces at their limit poses: A at φ +20, B at −20, C at ρ +10, D at −10, E at θ 0, F at θ 30. Each has material on the overtravel side. The nearest non-limit neighbours are A to the pitch hardware at 18.2 and stop A to C at 30.0.
- **Stop E under the axle is credible** (`sheet_e.png`):
  - It hangs under a new FA-102 ear and bolts up through the sole gap.
  - Its nose bears on FA-106's rear face 60–110 below H, which only moves back when θ < 0. The contact load runs into the tongue and the bolts in shear.
  - The short arm raises the contact force (roughly 2.7× the actuator force if the drive pushes into it), which the M24 pair and tongue can carry.
  - A stop behind the pad would have locked the toe flat, as the author found.
- **Keeper taps.** Walls are 5.7–5.8 mm on C and D, against 0.8 on A and B.
- **What holds it at 4.** The roll-bearing rating gap.

**Kit finish (4).**
- All mounts are K.Frame and all pins, keepers and fasteners are K.Steel (single slot, per face). There is no K.Bronze.
- COLOR_0, Detail and custom normals are present on all mounts and edited hosts (FA-102, FA-103, FA-200, FA-220-D).
- The renders read dark and machined, with recessed and visible steel heads.

**Match to spec (4).** The spec says 140 × 80 nominal flanges, 30 lands, M24 × 70 on 80 and 5 mm tongue recesses.

| Mount | Bolt positions (80 apart) |
|---|---|
| A/B | Y ±136/±216 |
| C/D | Y −46/+34 |
| E | Y 1288/1368 |
| F | Y 1200/1280 |

- Clevises: 25 mm ears around a 45 mm eye, Ø40 bores. FA-221-B Ø40, FA-222-B round Ø13 hole at r 32.
- Deviations, all justified and recorded:
  - C's pin is reversed;
  - the FA-103 stop taps moved X 440 → 418 with grown ears;
  - stop E moved under the axle, as the brief allowed.

**Installed fit / service (4).** All rerun on the snapshot:

| Check | Result |
|---|---|
| `ankle_sweep` | 861 pitch × roll poses plus toe travel, no failures. P 671.163–799.534, R 496.481–615.196, F 494.549–612.046. Mounts to shells ≥ 32.1 (E to the rear sole). |
| `ankle_hardware_check` | PASS: 38 washers seated (worst 0.13), screw tips ≥ 4.0 short of hole bottoms. |
| Eye-pin sets, armour off | C 710–1090 along −axis; D and F clear 1200; E −X 120 then +Z. |
| Roll actuator | −Y 80, then +Z 1060 to the calf shell; C then goes −Z 15 and −Y 1200. |
| Forefoot actuator, E and F | Each +Z 1200. |
| Pitch actuator with B | 528. |
| `foot_fix_check` | PASS: plate lift clear 500 at −20/0/+20 with the mounts and C's set; notch margin 40. |
| `wiring_check` | PASS: roll branch 37.0 to the ring with C and its set, 44.3 to the rear hardware and mounts; service pull 32/32. |

- Tool room beyond the upward bolt heads: the roll-stop, stop-E and C bolts are open below with the soles off. C's +Y bolt has 115 mm to stop A, which is enough for a 70 mm bolt and a socket, but tight.

**Game asset (4).**
- Ids: all 118 objects in core, mounts and hardware are unique and match `identity-map.csv` (glb, owner, partner seat and axis, all extras).
- The pending set is **closed**: only the leg-owned H-36090`__001–004` and W-36`__021–024` remain.
- Triangles: mounts 9 objects / 10,520 (C 2,170); hardware 104 instances / 31,440, with shared meshes per kind.

## Required fixes (documents only)

1. **actuators.md, FA-526-B:** rate the spherical plain bearings for at least ±8° tilt (roll rod 7.3°, base 3.1°), with an inner ring wider than the housing or ear spacers. Change "small mounting misalignments" for the roll eyes to this kinematic tilt.
2. **build-steps.csv / gen_foot_steps.py.** Several steps are stale against the 08b models:

   | Step | Current text or access | Change to |
   |---|---|---|
   | K07 (roll stops) | Access +Z, "through the empty ring opening" | −Z: the bolts go up into the ring ears from below |
   | K08 (C) | Access −Y | −Z then −Y: C hangs under the ring land, bolts up, and drops 15 off its key |
   | D03 | — | C's pin goes in from the inner, lower (−axis) side; D's from +axis |
   | H02 | "the lever the forefoot stops bear on" | Remove: F carries no lever |
   | H06 | "set against the lever on FA-220-F", access +Z | E bears on FA-106's lower rear face under the axle, bolts up through the sole gap (−Z); F bears on FA-106's pad at θ 30 |

## Optional

- Set the keeper hole records' depth to 25 (through) rather than 30.
- Animate the FA-526 inner ring to follow its pin. Purely visual, and hidden today.
- The 0.8 mm keeper walls on A and B from 08a are unchanged.
